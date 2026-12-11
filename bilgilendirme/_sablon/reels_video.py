#!/usr/bin/env python3
"""Altın Emlak Göktürk — Cumartesi bilgilendirme Reels'i (video çekimleri + seslendirme + kelime vurgulu altyazı).

Reels, carousel görsellerinden DEĞİL, konuya uygun video çekimlerinden (stok/özgün) oluşturulur.

Kullanım:
  python3 reels_video.py <reels_sahneler.json> <cikti.mp4> [--ses seslendirme.mp3 [--kelimeler kelimeler.json]] [--seslendirme-yaz]
  --kelimeler: whisper.cpp kelime zamanları (önerilir; altyazı vurgusu konuşmaya birebir oturur)

reels_sahneler.json:
  {
    "etiket": "TAPU KONTROLÜ",
    "uyari": "Bilgilendirme amaçlıdır; hukuki danışmanlık yerine geçmez.",
    "sahneler": [
      {"metin": "Paragraf (seslendirmede okunan metin).", "video": "klipler/01.mp4",
       "ekran": "01 · Tapu kaydı", "arama": "stok video arama ifadesi (bilgi amaçlı)"}
    ]
  }
  - Her sahne = seslendirmede bir paragraf. Son sahne kapanış kartıyla gösterilir.
  - Altyazıda farklı yazılıp farklı okunacak ifade: {6306|altı bin üç yüz altı}  → ekranda "6306", seste okunuşu.
  - --seslendirme-yaz: HeyGen'e yapıştırılacak düz metni (okunuşlarla) <cikti>.txt olarak yazar.
  - --ses verilmezse zamanlama tahminidir (önizleme). Ses verilirse paragraf/cümle sınırları sessizliklerden,
    kelime zamanları hece uzunluğuna göre cümle içinde dağıtılarak bulunur.
"""
import json, os, re, subprocess, sys, unicodedata
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

KOK = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
GOLD = (243, 189, 72)
INK = (17, 17, 18)
WHITE = (255, 255, 255)
TEL, SITE = "0532 464 75 19", "altinemlakgokturk.com"
CAP_Y = 1190          # altyazı bloğunun üst sınırı (Instagram arayüzü altta ~320 px kaplar)
SESLI = "aeıioöuüAEIİOÖUÜâîû"


def F(w, s):
    ad = {"m": "500Medium", "sb": "600SemiBold", "b": "700Bold", "xb": "800ExtraBold", "bl": "900Black"}[w]
    return ImageFont.truetype(os.path.join(KOK, "fonts", f"Montserrat_{ad}.ttf"), s)


def logo(h, koyu=True):
    im = Image.open(os.path.join(KOK, "logo", f"yatay-logo-{'koyu' if koyu else 'acik'}-zemin.png")).convert("RGBA")
    im = im.crop(im.getbbox())
    return im.resize((round(im.width * h / im.height), h), Image.LANCZOS)


# ---------- metin → kelimeler ----------
def kelimeler(par):
    """[(ekran_kelimesi, okunus, cumle_sonu_mu)]"""
    par = unicodedata.normalize("NFC", par)
    out = []
    for m in re.finditer(r"(\S*?)\{([^|}]+)\|([^}]+)\}(\S*)|(\S+)", par):
        if m.group(5):
            ek = ok = m.group(5)
        else:
            ek, ok = m.group(1) + m.group(2) + m.group(4), m.group(1) + m.group(3) + m.group(4)
        out.append([ek, ok, bool(re.search(r"[.?!]\W*$", ek))])
    return out


def okunus(par):
    return " ".join(k[1] for k in kelimeler(par))


def agirlik(s):
    return max(1, sum(c in SESLI for c in s)) + (0.6 if re.search(r"[,;:]$", s) else 0)


def cumleler(ws):
    out, cur = [], []
    for w in ws:
        cur.append(w)
        if w[2]:
            out.append(cur); cur = []
    if cur:
        out.append(cur)
    return out


# ---------- zamanlama ----------
def ses_suresi(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True)
    return float(r.stdout.strip())


def konusma_parcalari(p):
    r = subprocess.run(["ffmpeg", "-i", p, "-af", "silencedetect=noise=-38dB:d=0.18", "-f", "null", "-"], capture_output=True, text=True)
    T = ses_suresi(p)
    ss = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r.stderr)]
    se = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
    seg, t = [], 0.0
    for a, b in zip(ss, se + [T] * (len(ss) - len(se))):
        if a > t + 0.05:
            seg.append([t, a])
        t = b
    if t < T - 0.05:
        seg.append([t, T])
    return seg, T


def bol(segs, n):
    """Konuşma parçalarını en uzun n-1 boşluktan n gruba ayırır."""
    if n <= 1 or len(segs) <= 1:
        return [segs]
    gaps = sorted(range(len(segs) - 1), key=lambda i: segs[i + 1][0] - segs[i][1], reverse=True)[: n - 1]
    out, cur = [], []
    for i, s in enumerate(segs):
        cur.append(s)
        if i in gaps:
            out.append(cur); cur = []
    out.append(cur)
    while len(out) < n:  # yeterli boşluk yoksa en uzun grubu ikiye böl
        k = max(range(len(out)), key=lambda i: out[i][-1][1] - out[i][0][0])
        g = out[k]; a, b = g[0][0], g[-1][1]; m = (a + b) / 2
        out[k:k + 1] = [[[a, m]], [[m, b]]]
    return out


def dp_bol(segs, agirliklar, lam=1.5):
    """Konuşma parçalarını len(agirliklar) gruba ayırır: uzun sessizlikleri tercih eder, grup süresinin
    metin ağırlığından beklenen süreden sapmasını cezalandırır (dinamik programlama)."""
    n = len(agirliklar)
    if n <= 1 or len(segs) < n:
        return bol(segs, n)
    import math
    span = segs[-1][1] - segs[0][0]; tw = sum(agirliklar)
    pred = [span * w / tw for w in agirliklar]
    m = len(segs)
    INF = float("inf")
    # best[k][j]: ilk k grup, k. grup segs[j-1] ile bitiyor (j parça kullanıldı)
    best = [[INF] * (m + 1) for _ in range(n + 1)]; geri = [[0] * (m + 1) for _ in range(n + 1)]
    best[0][0] = 0.0
    for k in range(1, n + 1):
        for j in range(k, m - (n - k) + 1):
            for i in range(k - 1, j):
                if best[k - 1][i] == INF:
                    continue
                dur = segs[j - 1][1] - segs[i][0]
                c = best[k - 1][i] + lam * math.log(max(dur, 0.05) / pred[k - 1]) ** 2
                if j < m:
                    c -= segs[j][0] - segs[j - 1][1]
                if c < best[k][j]:
                    best[k][j] = c; geri[k][j] = i
    out, j = [], m
    for k in range(n, 0, -1):
        i = geri[k][j]; out.append(segs[i:j]); j = i
    return out[::-1]


def dagit(words, segs):
    """Kelimeleri (ağırlığa göre) konuşma parçalarının sesli süresine yayar → [(bas, son)]."""
    tot = sum(b - a for a, b in segs)
    wsum = sum(agirlik(w[1]) for w in words)
    out, acc = [], 0.0

    def zaman(x):  # sesli süre ekseninde x → gerçek zaman
        for a, b in segs:
            if x <= b - a:
                return a + x
            x -= b - a
        return segs[-1][1]
    for w in words:
        d = tot * agirlik(w[1]) / wsum
        out.append((zaman(acc), zaman(acc + d)))
        acc += d
    return out


def _norm(t):
    t = unicodedata.normalize("NFC", t).replace("İ", "i").replace("I", "ı").lower()
    t = t.replace("â", "a").replace("î", "i").replace("û", "u")
    return re.sub(r"[^a-zçğıöşü0-9]", "", t)


def hizala(pars, kel_json, segs):
    """Konuşma tanıma (whisper) kelime zamanlarını metindeki kelimelere harf düzeyinde eşler,
    sessizliklere göre düzeltir → her paragraf için [(bas, son)]."""
    import difflib
    wk = [k for k in json.load(open(kel_json, encoding="utf-8")) if _norm(k["w"])]
    # whisper karakter dizisi ve her karakterin zamanı
    hs, ht = [], []
    for k in wk:
        n = _norm(k["w"]); d = (k["t1"] - k["t0"]) / max(1, len(n))
        for j, ch in enumerate(n):
            hs.append(ch); ht.append(k["t0"] + j * d)
    # metin karakter dizisi
    words = [w for ws in pars for w in ws]
    ms, wpos = [], []
    for w in words:
        n = _norm(w[1]); wpos.append((len(ms), len(ms) + max(1, len(n)))); ms.extend(n or "_")
    sm = difflib.SequenceMatcher(None, "".join(ms), "".join(hs), autojunk=False)
    m2h = [None] * len(ms)
    for a, b, n in sm.get_matching_blocks():
        for i in range(n):
            m2h[a + i] = b + i
    # eşleşmeyen karakterlere komşulardan doğrusal zaman ver
    zt = [ht[h] if h is not None else None for h in m2h]
    bil = [i for i, z in enumerate(zt) if z is not None]
    for i in range(len(zt)):
        if zt[i] is None:
            sol = max([b for b in bil if b < i], default=None); sag = min([b for b in bil if b > i], default=None)
            if sol is None: zt[i] = zt[sag]
            elif sag is None: zt[i] = zt[sol]
            else: zt[i] = zt[sol] + (zt[sag] - zt[sol]) * (i - sol) / (sag - sol)
    bas = [zt[a] for a, b in wpos]
    son = [zt[b - 1] for a, b in wpos]
    # her kelimeyi (whisper zamanının ortasına göre) bir konuşma parçasına ata; parçalar sessizlikle ayrılır,
    # kelimeler parça içinde hece ağırlığıyla yayılır → sınırlar gerçek sessizliklere oturur
    def parca_bul(t):
        en, ed = 0, 1e9
        for j, (a, b) in enumerate(segs):
            d = 0 if a <= t <= b else min(abs(t - a), abs(t - b))
            if d < ed:
                en, ed = j, d
        return en
    # kelimeleri konuşma parçalarına DP ile ata: whisper zamanına yakınlık + noktalama sınırı + süre uyumu
    import math
    merk = [(x + y) / 2 for x, y in zip(bas, son)]
    W = [agirlik(w[1]) for w in words]
    nok = [bool(re.search(r"[.,;:?!]\W*$", w[0])) for w in words]
    hiz = sum(b - a for a, b in segs) / sum(W)
    n, m = len(words), len(segs)
    pre = [0.0]
    for x in W:
        pre.append(pre[-1] + x)
    INF = float("inf")
    D = [[INF] * (n + 1) for _ in range(m + 1)]; G = [[0] * (n + 1) for _ in range(m + 1)]
    D[0][0] = 0.0
    for j in range(1, m + 1):
        a, b = segs[j - 1]; dur = b - a
        for e in range(0, n + 1):
            for st in range(max(0, e - 40), e + 1):
                if D[j - 1][st] == INF:
                    continue
                if st == e:  # boş parça (nefes/klik olabilir)
                    c = 0.0 if dur < 0.25 else 3.0 + 4 * dur
                else:
                    beklenen = (pre[e] - pre[st]) * hiz
                    c = 2.0 * math.log(dur / beklenen) ** 2
                    c += sum(max(0, a - merk[i], merk[i] - b) for i in range(st, e)) * 1.5
                    if e < n and not nok[e - 1]:
                        c += 2.5
                v = D[j - 1][st] + c
                if v < D[j][e]:
                    D[j][e] = v; G[j][e] = st
    atama = [0] * n
    e = n
    for j in range(m, 0, -1):
        st = G[j][e]
        for i in range(st, e):
            atama[i] = j - 1
        e = st
    zaman = [None] * len(words)
    i = 0
    while i < len(words):
        j = i
        while j < len(words) and atama[j] == atama[i]:
            j += 1
        for k, z in zip(range(i, j), dagit(words[i:j], [segs[atama[i]]])):
            zaman[k] = z
        i = j
    out, k = [], 0
    for ws in pars:
        out.append(zaman[k:k + len(ws)]); k += len(ws)
    return out


def zamanla(sahneler, ses, kel=None):
    pars = [kelimeler(s["metin"]) for s in sahneler]
    sonuc = []  # her sahne: (bas, son, [(kelime, bas, son)], cumle_listesi)
    if ses and kel:
        segs, T = konusma_parcalari(ses)
        for ws, zs in zip(pars, hizala(pars, kel, segs)):
            sonuc.append([ws, zs, cumleler(ws)])
    elif ses:
        segs, T = konusma_parcalari(ses)
        gruplar = dp_bol(segs, [sum(agirlik(w[1]) for w in ws) for ws in pars])
        for ws, g in zip(pars, gruplar):
            cs = cumleler(ws)
            # cümleler sessizliklere oturtulur; cümle süreleri beklenenden çok saparsa (cümle sonunda duraksama yoksa)
            # kelimeler paragrafın tüm sesli süresine hece ağırlığıyla yayılır
            cw = [sum(agirlik(w[1]) for w in c) for c in cs]
            cg = dp_bol(g, cw) if len(cs) > 1 else [g]
            gs = sum(b - a for a, b in g); oran = []
            for c, gg, w in zip(cs, cg, cw):
                beklenen = gs * w / sum(cw)
                oran.append(sum(b - a for a, b in gg) / beklenen if gg and beklenen else 0)
            if all(0.55 <= o <= 1.8 for o in oran):
                zs = []
                for c, gg in zip(cs, cg):
                    zs += dagit(c, gg)
            else:
                zs = dagit(ws, g)
            sonuc.append([ws, zs, cs])
    else:
        t = 0.4; T = None
        for ws in pars:
            zs = []
            for c in cumleler(ws):
                for w in c:
                    d = agirlik(w[1]) / 6.8
                    zs.append((t, t + d)); t += d
                t += 0.35
            sonuc.append([ws, zs, cumleler(ws)])
            t += 0.35
    # sahne sınırları: bir sonraki sahnenin ilk kelimesinden hemen önce kes
    bas = [0.0]
    for i in range(1, len(sonuc)):
        prev_end = sonuc[i - 1][1][-1][1]
        nxt = sonuc[i][1][0][0]
        bas.append((prev_end + nxt) / 2)
    son_t = (T if T else sonuc[-1][1][-1][1]) + 1.2
    bit = bas[1:] + [son_t]
    return [(bas[i], bit[i], sonuc[i]) for i in range(len(sonuc))], son_t


# ---------- çizim ----------
def satirlara(d, ws, f, maxw):
    lines, cur, cw = [], [], 0
    sp = d.textlength(" ", font=f)
    for w in ws:
        ww = d.textlength(w[0], font=f)
        if cur and cw + sp + ww > maxw:
            lines.append(cur); cur, cw = [], 0
        cw += (sp if cur else 0) + ww; cur.append(w)
    if cur:
        lines.append(cur)
    return lines


def parcala(cumle, d, f, maxw, hedef=6):
    """Cümleyi dengeli ekran parçalarına böler: parça başına ~hedef kelime, en çok 2 satır; virgülden bölmeyi tercih eder."""
    L = len(cumle)
    n = max(1, -(-L // hedef))
    while True:
        bounds, start = [], 0
        for k in range(1, n):
            ideal = round(L * k / n)
            # ideal sınıra yakın en doğal kesim: virgülden sonra iyi; "ya | da", "bir | ..." gibi bağları koparma
            def puan(c):
                if not (start < c < L):
                    return -99
                once, sonra = cumle[c - 1][0].lower(), cumle[c][0].lower().strip('"')
                p = -abs(c - ideal)
                if once.endswith((",", ";", ":")):
                    p += 3
                if once in ("ya", "ve", "ile", "veya", "bir", "bu", "şu", "en", "çok", "hem"):
                    p -= 4
                if sonra.rstrip(",.?!;") in ("da", "de", "mı", "mi", "mu", "mü", "ki"):
                    p -= 4
                return p
            ideal = max((ideal - 2, ideal - 1, ideal, ideal + 1, ideal + 2), key=lambda c: (puan(c), -abs(c - ideal)))
            ideal = max(start + 1, min(ideal, L - (n - k)))
            bounds.append(ideal); start = ideal
        parts, s0 = [], 0
        for bb in bounds + [L]:
            parts.append(cumle[s0:bb]); s0 = bb
        if all(len(satirlara(d, p, f, maxw)) <= 2 for p in parts) or n >= L:
            return parts
        n += 1


_CACHE = {}


def altyazi(img, parca, aktif):
    # anahtar içerikten üretilir (id() yeniden kullanılabildiği için önceki sahnenin altyazısı dönebiliyordu)
    ai = next((i for i, w in enumerate(parca) if w is aktif), -1)
    k = (tuple(w[0] for w in parca), ai)
    if k not in _CACHE:
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        _altyazi(lay, parca, aktif)
        _CACHE[k] = lay
    img.alpha_composite(_CACHE[k])


def _altyazi(img, parca, aktif):
    d = ImageDraw.Draw(img)
    f = F("xb", 60)
    maxw = W - 2 * 90
    lines = satirlara(d, parca, f, maxw)
    lh = 84
    y = CAP_Y + (2 - len(lines)) * lh / 2
    # yumuşak gölge katmanı
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    for li, ln in enumerate(lines):
        txt = " ".join(w[0] for w in ln)
        x = (W - d.textlength(txt, font=f)) / 2
        sd.text((x, y + li * lh + 4), txt, font=f, fill=(0, 0, 0, 200), stroke_width=10, stroke_fill=(0, 0, 0, 200))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    d = ImageDraw.Draw(img)
    sp = d.textlength(" ", font=f)
    for li, ln in enumerate(lines):
        txt = " ".join(w[0] for w in ln)
        x = (W - d.textlength(txt, font=f)) / 2
        for w in ln:
            on = w is aktif
            d.text((x, y + li * lh), w[0], font=f, fill=GOLD if on else WHITE, stroke_width=5, stroke_fill=INK)
            x += d.textlength(w[0], font=f) + sp


def ust_bant(img, etiket, ekran):
    d = ImageDraw.Draw(img)
    lg = logo(64)
    img.alpha_composite(lg, (72, 150))
    if ekran:
        f = F("xb", 34)
        tw = d.textlength(ekran, font=f)
        d.rounded_rectangle((72, 260, 72 + tw + 52, 322), radius=10, fill=GOLD)
        d.text((72 + 26, 291), ekran, font=f, fill=INK, anchor="lm")


def kapanis_karti(img, uyari, a):
    """a: 0→1 görünürlük"""
    ov = Image.new("RGBA", img.size, (17, 17, 18, int(175 * a)))
    img.alpha_composite(ov)
    if a < 0.05:
        return
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    lg = logo(120)
    lay.alpha_composite(lg, ((W - lg.width) // 2, 470))
    d.text((W / 2, 700), TEL, font=F("bl", 92), fill=GOLD, anchor="mm")
    d.text((W / 2, 790), SITE, font=F("sb", 40), fill=WHITE, anchor="mm")
    if uyari:
        d.text((W / 2, 870), uyari, font=F("m", 26), fill=(205, 205, 205), anchor="mm")
    lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(lay)


def klip_kareleri(yol, sure, i):
    n = int(round(sure * FPS)) + 2
    if yol and os.path.exists(yol):
        cmd = ["ffmpeg", "-v", "error", "-stream_loop", "-1", "-i", yol, "-t", f"{sure + 0.2:.2f}", "-an", "-vf",
               f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},eq=brightness=-0.05:saturation=0.9",
               "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
        p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
        last = None
        for _ in range(n):
            b = p.stdout.read(W * H * 3)
            if len(b) < W * H * 3:
                break
            last = Image.frombuffer("RGB", (W, H), b)
            yield last
        p.stdout.close(); p.wait()
        while last is not None and _ < n:
            _ += 1; yield last
    else:  # yer tutucu: video gelene kadar önizleme amaçlı hareketli zemin
        base = np.zeros((H, W, 3), np.uint8)
        yy = np.linspace(0, 1, H)[:, None]
        for k in range(n):
            t = k / FPS
            g = (28 + 22 * np.sin(yy * 3 + t * 0.6 + i)).astype(np.uint8)
            base[..., 0] = g; base[..., 1] = (g * 0.92).astype(np.uint8); base[..., 2] = (g * 0.8).astype(np.uint8)
            im = Image.fromarray(base)
            d = ImageDraw.Draw(im)
            d.text((W / 2, 760), "VİDEO ÇEKİMİ BURAYA", font=F("xb", 44), fill=(90, 80, 60), anchor="mm")
            yield im


def alt_karartma():
    g = Image.new("L", (1, H), 0)
    for y in range(H):
        v = 0
        if y > 1000:
            v = min(170, int((y - 1000) / 520 * 170))
        if y < 420:
            v = max(v, int((420 - y) / 420 * 120))
        g.putpixel((0, y), v)
    a = g.resize((W, H))
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 255)); ov.putalpha(a)
    return ov


def main():
    cfg = json.load(open(sys.argv[1], encoding="utf-8"))
    out = sys.argv[2]
    ses = sys.argv[sys.argv.index("--ses") + 1] if "--ses" in sys.argv else None
    kok = os.path.dirname(os.path.abspath(sys.argv[1]))
    sh = cfg["sahneler"]
    if "--seslendirme-yaz" in sys.argv:
        open(os.path.splitext(out)[0] + ".txt", "w", encoding="utf-8").write("\n\n".join(okunus(s["metin"]) for s in sh) + "\n")
    kel = sys.argv[sys.argv.index("--kelimeler") + 1] if "--kelimeler" in sys.argv else None
    plan, T = zamanla(sh, ses, kel)
    kar = alt_karartma()
    tmp = out + ".sessiz.mp4"
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    d0 = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    fcap = F("xb", 60)
    zaman_list = []
    for si, (a, b, (ws, zs, cs)) in enumerate(plan):
        s = sh[si]
        # ekran parçaları ve zamanları
        parcalar = []
        idx = {id(w): k for k, w in enumerate(ws)}
        for c in cs:
            for p in parcala(c, d0, fcap, W - 180):
                parcalar.append((p, zs[idx[id(p[0])]][0], zs[idx[id(p[-1])]][1]))
        zaman_list.append({"sahne": si + 1, "bas": round(a, 2), "son": round(b, 2)})
        son_sahne = si == len(plan) - 1
        video = os.path.join(kok, s["video"]) if s.get("video") else None
        for k, fr in enumerate(klip_kareleri(video, b - a, si)):
            t = a + k / FPS
            if t >= b:
                break
            # yakınlaşma
            z = 1.0 + 0.04 * (k / FPS) / max(1, b - a)
            if z > 1:
                cw, ch = W / z, H / z
                fr = fr.resize((W, H), Image.BICUBIC, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2))
            img = fr.convert("RGBA")
            img.alpha_composite(kar)
            if son_sahne:
                kapanis_karti(img, cfg.get("uyari"), min(1, max(0, (t - a) / 0.6)))
            ust_bant(img, cfg.get("etiket"), None if son_sahne else s.get("ekran"))
            # aktif parça: başlamış son parça (bir sonraki başlayana kadar ekranda kalır)
            cur = None
            for p, pa, pb in parcalar:
                if t >= pa - 0.08:
                    cur = (p, pa, pb)
            if cur:
                aktif = None
                for w in cur[0]:
                    wa, wb = zs[idx[id(w)]]
                    if wa - 0.04 <= t < wb + 0.02:
                        aktif = w
                altyazi(img, cur[0], aktif)
            ff.stdin.write(img.convert("RGB").tobytes())
    ff.stdin.close(); ff.wait()
    if ses:
        muzik = sys.argv[sys.argv.index("--muzik") + 1] if "--muzik" in sys.argv else None
        if muzik:  # arka plan müziği: konuşmanın ~15 dB altında, konuşurken ayrıca kısılır (sidechain)
            fc = ("[1:a]aformat=sample_rates=44100:channel_layouts=stereo,apad,asplit=2[v][sc];"
                  "[2:a]volume=-13dB[m];[m][sc]sidechaincompress=threshold=0.02:ratio=4:attack=20:release=400[md];"
                  "[v][md]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-i", ses, "-stream_loop", "-1", "-i", muzik,
                            "-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                            "-shortest", "-movflags", "+faststart", out], check=True)
        else:
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-i", ses, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                            "-af", "apad", "-shortest", "-movflags", "+faststart", out], check=True)
    else:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-c:v", "copy",
                        "-c:a", "aac", "-shortest", "-movflags", "+faststart", out], check=True)
    os.remove(tmp)
    json.dump(zaman_list, open(os.path.splitext(out)[0] + "_zamanlar.json", "w"), indent=1)
    print(f"reels: {T:.1f} sn, {len(plan)} sahne{' (tahmini zamanlama, ses yok)' if not ses else ''}")


if __name__ == "__main__":
    main()
