#!/usr/bin/env python3
"""Altın Emlak Göktürk blog aracı.
  python3 blog/_sablon/blog.py kapak <slug>    kapak (1200x630) ve hikâye (1080x1920) görsellerini üretir
  python3 blog/_sablon/blog.py denetle <slug>  alan, uzunluk ve biçim denetimi
  python3 blog/_sablon/blog.py taslak <slug>   yalnızca test.altinemlakgokturk.com'da gösterir
  python3 blog/_sablon/blog.py yayinla <slug>  canlı sitede yayımlar (yalnızca açık onaydan sonra)
  python3 blog/_sablon/blog.py kaldir <slug>   listeden çıkarır
Yayın için ardından commit + push gerekir; site depoyu 10 dakikada bir denetler."""
import sys, os, json, re, hashlib
from html.parser import HTMLParser
from PIL import Image, ImageDraw, ImageFont
K = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KAT = {'satici': 'Satıcılar için', 'alici': 'Alıcılar için', 'mevzuat': 'Mevzuat', 'bolge': 'Bölge rehberi', 'piyasa': 'Piyasa'}
ALTIN, KOYU, SARI = (243, 189, 72), (33, 36, 41), (251, 244, 226)
RENK = {'satici': ((42, 45, 51), (255, 255, 255), (243, 189, 72), (56, 60, 67), 'koyu'), 'mevzuat': ((238, 239, 240), KOYU, (138, 94, 12), (255, 255, 255), 'acik')}
VAR = (SARI, KOYU, (138, 94, 12), (255, 255, 255), 'acik')
def f(ad, b): return ImageFont.truetype(f'{K}/_sablon/fonts/Montserrat_{ad}.ttf', b)
B, S, M = '700Bold', '600SemiBold', '500Medium'
def sar(d, t, font, w):
    s = ['']
    for k in t.split():
        n = (s[-1] + ' ' + k).strip()
        if s[-1] and d.textlength(n, font=font) > w: s.append(k)
        else: s[-1] = n
    return s
def sigdir(d, t, ad, w, h, buyuk, kucuk, ara=1.18):
    for p in range(buyuk, kucuk - 1, -2):
        ft = f(ad, p); s = sar(d, t, ft, w)
        if len(s) * p * ara <= h and max(d.textlength(x, font=ft) for x in s) <= w: return ft, s, p * ara
    sys.exit(f'TAŞIYOR: "{t}" kısaltılmalı')
def yaz(d, x, y, t, ad, w, h, buyuk, kucuk, renk, ara=1.18):
    ft, s, a = sigdir(d, t, ad, w, h, buyuk, kucuk, ara)
    for i, k in enumerate(s): d.text((x, y + i * a), k, font=ft, fill=renk)
    return y + len(s) * a
def logo(im, tur, x, y, w):
    l = Image.open(f'{K}/_sablon/logo/yatay-logo-{tur}-zemin.png').convert('RGBA'); l = l.crop(l.getchannel('A').getbbox())
    l = l.resize((w, round(l.height * w / l.width)), Image.LANCZOS); im.paste(l, (x, y - l.height), l)
def kapak(b):
    z, y1, v, kart, lg = RENK.get(b['kategori'], VAR)
    im = Image.new('RGB', (1200, 630), z); d = ImageDraw.Draw(im)
    d.rounded_rectangle((64, 71, 106, 76), 2, fill=ALTIN)
    d.text((120, 58), KAT[b['kategori']], font=f(S, 25), fill=v)
    yaz(d, 64, 118, b['kapak']['baslik'], B, 560, 350, 64, 38, y1)
    logo(im, lg, 64, 574, 250)
    m = b['kapak']['maddeler'][:4]; h = 108; a = 16; top = (630 - len(m) * h - (len(m) - 1) * a) // 2
    for i, t in enumerate(m):
        y = top + i * (h + a); d.rounded_rectangle((692, y, 1136, y + h), 18, fill=kart)
        d.ellipse((714, y + 31, 760, y + 77), fill=ALTIN)
        d.text((737, y + 54), str(i + 1), font=f(B, 23), fill=KOYU, anchor='mm')
        ft, s, ar = sigdir(d, t, S, 340, 68, 26, 19, 1.24)
        for n, k in enumerate(s): d.text((780, y + h / 2 + (n - (len(s) - 1) / 2) * ar), k, font=ft, fill=y1, anchor='lm')
    im.save(f"{K}/kapak/{b['slug']}.jpg", quality=90, optimize=True); return im
def hikaye(b, kp):
    im = Image.new('RGB', (1080, 1920), (246, 246, 244)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((80, 292, 140, 300), 3, fill=ALTIN)
    yaz(d, 80, 324, 'Yeni blog yazımız websitemizde', B, 920, 190, 74, 60, KOYU)
    k = kp.resize((920, 483), Image.LANCZOS); m = Image.new('L', (920, 483), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 919, 482), 28, fill=255); im.paste(k, (80, 560), m)
    y = yaz(d, 80, 1090, b['baslik'], S, 920, 150, 44, 32, KOYU, 1.28)
    # 1300-1440 arası bağlantı çıkartması için boş alan
    d.rounded_rectangle((80, 1292, 1000, 1436), 28, fill=ALTIN)
    d.text((540, 1338), 'Yazının tamamı', font=f(M, 30), fill=KOYU, anchor='mm')
    d.text((540, 1388), 'altinemlakgokturk.com/yeni-yazi', font=f(B, 40), fill=KOYU, anchor='mm')
    logo(im, 'acik', 80, 1560, 300)
    d.text((1000, 1530), '0532 464 75 19', font=f(S, 32), fill=KOYU, anchor='rm')
    im.save(f"{K}/hikaye/{b['slug']}.jpg", quality=90, optimize=True)
class P(HTMLParser):
    IZIN = {'p', 'h2', 'h3', 'ul', 'ol', 'li', 'strong', 'em', 'a', 'table', 'tr', 'td', 'th', 'br'}
    def __init__(s): super().__init__(); s.y = []; s.h = []; s.t = []; s.n = 0; s.ic = 0
    def handle_starttag(s, t, a):
        if t not in s.IZIN: s.h.append(f'izin verilmeyen etiket <{t}>')
        if t == 'h2': s.n += 1
        if t == 'a' and dict(a).get('href', '').startswith('/'): s.ic += 1
        if t != 'br': s.y.append(t)
    def handle_endtag(s, t):
        if not s.y or s.y.pop() != t: s.h.append(f'kapanmayan etiket </{t}>')
    def handle_data(s, x): s.t.append(x)
def denetle(b):
    h = []
    for k in ('slug', 'baslik', 'seo_baslik', 'aciklama', 'kisa_cevap', 'kategori', 'tarih', 'guncelleme', 'icerik', 'sss', 'kaynak', 'kapak', 'linkedin'):
        if not b.get(k): h.append(f'eksik alan: {k}')
    if h: return h
    if not re.fullmatch(r'[a-z0-9-]{3,120}', b['slug']): h.append('slug biçimi')
    if b['kategori'] not in KAT: h.append('kategori: ' + ', '.join(KAT))
    if len(b['seo_baslik']) > 62: h.append(f"seo_baslik {len(b['seo_baslik'])} karakter (en çok 62)")
    if not 110 <= len(b['aciklama']) <= 160: h.append(f"aciklama {len(b['aciklama'])} karakter (110-160)")
    if not 120 <= len(b['kisa_cevap']) <= 420: h.append(f"kisa_cevap {len(b['kisa_cevap'])} karakter (120-420)")
    for k in ('tarih', 'guncelleme'):
        if not re.fullmatch(r'\d\d\.\d\d\.\d{4}', b[k]): h.append(k + ' GG.AA.YYYY olmalı')
    if not 450 <= len(b['linkedin']) <= 1300: h.append(f"linkedin {len(b['linkedin'])} karakter (450-1300)")
    if 'http' in b['linkedin']: h.append('linkedin metnine bağlantı yazma; site kendisi ekler')
    if b['linkedin'].count('#') > 5: h.append('linkedin en fazla 5 hashtag')
    p = P(); p.feed(b['icerik']); h += p.h; n = len((' '.join(p.t) + ' ' + b['kisa_cevap'] + ' ' + ' '.join(x + ' ' + y for x, y in b['sss'])).split())
    if n < 520: h.append(f'metin {n} kelime (sorular dahil en az 520; doldurma cümleyle değil, eksik konuyla tamamla)')
    if p.n < 4: h.append('en az 4 H2 gerekli')
    if p.ic < 2: h.append('en az 2 site içi bağlantı gerekli')
    if len(b['sss']) < 3: h.append('en az 3 soru gerekli')
    if re.search('[—–]', json.dumps(b, ensure_ascii=False)): h.append('uzun tire kullanılmış')
    print(b['slug'][:60], n, 'kelime'); return h
def liste(ad, slug, ekle):
    y = f'{K}/{ad}.json'; l = json.load(open(y)) if os.path.exists(y) else {'yazilar': []}
    l['yazilar'] = [x for x in l['yazilar'] if x['slug'] != slug]
    if ekle:
        s = hashlib.md5(open(f'{K}/yazilar/{slug}.json', 'rb').read() + open(f'{K}/kapak/{slug}.jpg', 'rb').read()).hexdigest()[:12]
        l['yazilar'].insert(0, {'slug': slug, 'surum': s})
    json.dump(l, open(y, 'w'), ensure_ascii=False, indent=1)
if __name__ == '__main__':
    if len(sys.argv) != 3: sys.exit(__doc__)
    is_, slug = sys.argv[1:]; b = json.load(open(f'{K}/yazilar/{slug}.json'))
    if is_ == 'kaldir': liste('liste', slug, False); liste('taslak', slug, False); sys.exit()
    h = denetle(b)
    if h: sys.exit('DÜZELTİLMELİ:\n- ' + '\n- '.join(h))
    if is_ == 'kapak': hikaye(b, kapak(b))
    elif is_ == 'taslak': liste('taslak', slug, True)
    elif is_ == 'yayinla': liste('liste', slug, True); liste('taslak', slug, False)
