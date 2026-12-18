# Cumartesi Bilgilendirme Serisi — görev talimatı (Altın Emlak Göktürk)

> **HASHTAG KURALI (18 Aralık 2026, Dr. Mustafa Koçak):** Instagram açıklamalarında EN FAZLA 5 hashtag kullanılır (Instagram 5'ten fazlasını kabul etmiyor). Post, carousel, reels ve hikâye dahil tüm paylaşımlarda geçerlidir; yayından önce hashtag sayısını kontrol et.

> **SERİ DURDURULDU (18 Aralık 2026, Dr. Mustafa Koçak):** "Bundan sonra Cumartesi günleri tavsiyede bulunma." Perşembe, Cuma ve Cumartesi zamanlanmış görevleri duraklatıldı. Kullanıcı açıkça yeniden başlatmadıkça konu önerme, taslak hazırlama veya yayın yapma.

> **HESAP KİLİDİ (zorunlu):** Composio'da birden fazla Instagram hesabı bağlı ve varsayılan hesaba güvenme. Her Instagram aracını `account: "instagram_demob-trout"` (alias altinemlakgokturk; 12.12.2026 itibarıyla geçerli — eski `instagram_idic-ladder` ve `instagram_shlu-ekron` artık listede yok) ile çağır. Hesap kimliği yine değişmişse `COMPOSIO_MANAGE_CONNECTIONS` list ile username `altinemlakgokturk` / id `28885078894525477` olan bağlantıyı bul. Yayından önce aynı account ile `INSTAGRAM_GET_USER_INFO` ("me") çalıştır; username `altinemlakgokturk` ve id `28885078894525477` değilse YAYINLAMA, dur ve kullanıcıya bildir. API çağrılarında ig_user_id = `28885078894525477` (17841479910444886 eski/yanlış kimliktir, kullanma).

Bu dosya üç zamanlanmış görevin (Perşembe / Cuma / Cumartesi) ortak talimatıdır. Kullanıcı Dr. Mustafa Koçak; onunla Türkçe konuş. Kalıcı bir istek gelirse bu dosyayı güncelle.

## Amaç
Her hafta Cumartesi 10:00'da altinemlakgokturk Instagram hesabında 1 bilgilendirme paylaşımı (carousel ya da Reels). Konu, haftalık internet taramasıyla seçilen **en güncel ve en ilgi çekici** gelişmedir. Onaysız hiçbir şey yayınlanmaz.

## Akış
| Gün | Görev | Ne olur |
|---|---|---|
| Perşembe 13:17 | Konu önerisi | İnternet taraması → 3 konu önerisi → kullanıcı seçer |
| Cuma 10:23 | Taslak + onay | Seçilen konu doğrulanır, carousel/Reels + hikâye + açıklama üretilir, onaya sunulur |
| Cumartesi 09:48 | Yayın | Onaylı içerik 10:00'da yayınlanır; onay yoksa son kez sorulur |

## Sabitler
- Depo (kanonik kayıt): `drmustafakocak/altinemlakgokturk-medya`, klasör `bilgilendirme/`.
  - `_sablon/bilgi_post.py` (üretici), `_sablon/fonts`, `_sablon/logo`
  - `gecmis.json` (işlenen konular — tekrar önleme)
  - Haftalık klasör: `bilgilendirme/<CUMARTESİ YYYY-AA-GG>/` → `icerik.json`, `durum.json`, `oneriler.json`, `instagram_jpg/*.jpg`, `reels.mp4` (varsa)
- `durum.json`: `{"asama": "konu_onerildi" | "konu_secildi" | "taslak_onay_bekliyor" | "onaylandi" | "yayinlandi" | "atlandi", "konu": "...", "format": "carousel"|"reels", "not": "...", "permalink": "..."}`
- Bilgisayardaki klasör (erişilebilirse): `/Users/mustafkocak/Documents/CLAUDE/Altın Emlak Göktürk/04_ICERIKLER/Cumartesi Bilgilendirme/<YYYY-AA-GG> - <kısa konu>/` (PNG'ler, story.png, aciklama.txt, reels.mp4). Bilgisayar kapalıysa atla; depo yeterli.
- Instagram: Composio, account `instagram_demob-trout`. ig_user_id'yi her seferinde `INSTAGRAM_GET_USER_INFO` ("me") ile al.
- Ofis tel 0532 464 75 19, mail gokturk@altinemlak.com.tr, site altinemlakgokturk.com (şablonda sabit).
- Başlangıç: `add_repo("drmustafakocak","altinemlakgokturk-medya", access "push")`, `git clone --depth 1 https://github.com/drmustafakocak/altinemlakgokturk-medya /home/claude/medya` (uzun zaman aşımı). Commit: user.name drmustafakocak; oturumun git ek satırlarını ekle; `git -c push.negotiate=true push`.

## Konu kuralları
- Kategoriler (dönüşümlü olsun, aynı kategori art arda 3 haftayı geçmesin): **Hukuki** (kira, tapu, miras, tahliye, sözleşme), **Vergi/Finans** (emlak vergisi, tapu harcı, kira geliri beyanı, konut kredisi), **Teknik** (deprem, iskân, aidat, yapı denetimi, enerji kimlik), **Mal sahibi–kiracı**, **Göktürk–Kemerburgaz ve çevresi** (ulaşım, imar, projeler, sosyal yaşam), **Genel** (herkesi ilgilendiren pratik bilgiler).
- Öncelik: son 7–10 günün gelişmesi + önümüzdeki 1–3 haftada son tarihi/yürürlüğü olan konular (ör. ay başı kira artış oranı, vergi taksitleri, yürürlüğe giren düzenleme). Haber yoksa kalıcı değeri yüksek bir "nasıl yapılır" konusu.
- `gecmis.json`'daki konuları son 8 haftada tekrar etme (yeni gelişme varsa güncelleme olarak işlenebilir).
- Siyasi, tartışmalı, kişileri/kurumları hedef alan konulardan; asayiş haberlerinden ve Göktürk'teki imar/proje uyuşmazlıklarında taraf tutmaktan kaçın.
- Kaynak: Resmî Gazete, mevzuat.gov.tr, TÜİK, GİB, TKGM, Ticaret/Çevre Bakanlığı, İBB/Eyüpsultan Belediyesi öncelikli; haber siteleri yalnızca destekleyici. Rakam, tarih, oran ve kuralı en az iki kaynakla doğrula. Doğrulanamayan bilgi içeriğe girmez. Uydurma istatistik/örnek yok; temsilî grafik kullanılırsa "temsilîdir" yazılır.
- Hukuki/vergi/finans içeriklerinde son sayfada ve açıklamada "Bilgilendirme amaçlıdır; hukuki/mali danışmanlık yerine geçmez." uyarısı ve kaynak satırı.
- Dil: profesyonel, anlaşılır, samimi; klişe yok ("kaçırılmayacak fırsat", "hayallerinizdeki ev", "hemen arayın" kullanma). İlk cümle konuya özel bir kanca.

## FORMAT seçimi
> **KALICI KARAR (11 Aralık 2026, Dr. Mustafa Koçak):** Bundan sonra Cumartesi paylaşımları **Reels** olur (carousel yalnızca kullanıcı isterse). Reels **seslendirmeli** hazırlanır:
> - Seslendirme: HeyGen, **Chrome tarayıcı üzerinden** (kullanıcının HeyGen web hesabı), ses kimliği `1b57fb88c283435aa7fbe5939c990716` ("Dr. Mustafa Koçak" klon sesi). Avatar videosu değil, yalnızca ses (TTS) üretilir.
> - **Kredi tasarrufu:** Metni önce depoda kesinleştir; HeyGen'de tek seferde, tek ses dosyası üret. Deneme/yeniden üretim yapma; gerekirse yalnızca hatalı cümleyi yeniden üret.
> - **Doğal ses:** Konuşma dili, kısa cümleler, virgüllerle nefes yerleri; rakam ve tarihleri okunuşuyla yaz ("altı bin üç yüz altı"). Robotik/okuma tonu olmasın. Metin ~100–125 kelime (~40–45 sn); her paragraf bir sahne (sayfa sayısı = paragraf sayısı).
> - **Reels yazılı görsellerden (carousel sayfalarından) DEĞİL, konuyla uyumlu VİDEO çekimlerinden oluşturulur** (11.12.2026 kalıcı istek). Her sahne için konuya uygun dikey (9:16) çekim: lisansı uygun ücretsiz stok (ör. Pexels, Chrome üzerinden indirilir; kullanıcı 11.12.2026'da ücretsiz stoku onayladı) ya da kullanıcının kendi Göktürk–Kemerburgaz çekimleri. Kişi yüzü öne çıkan, marka/logo görünen, başka emlak firmasına ait ya da tanınabilir özel mülk içeren çekim kullanma. `bilgi_post.py --reels` (görsel slayt) artık yayın için kullanılmaz; carousel sayfaları yalnızca kapak/hikâye görseli içindir.
> - **Altyazı:** Seslendirme metni altyazı olarak ekranda; cümle (2 satıra kadar, ~6 kelimelik parçalar) görünür, **o an söylenen kelime #F3BD48 sarı** ile vurgulanır. Montserrat ExtraBold, beyaz + siyah kontur, Instagram arayüzünün üstünde (alttan ~320 px boş).
> - Üretim: `S/reels_sahneler.json` (sahne başına `metin` = seslendirme paragrafı, `ekran` etiketi, `video` = `klipler/NN.mp4`, `arama` = çekim tarifi). Ekranda farklı/okunuşta farklı ifade: `{6306|altı bin üç yüz altı}`. HeyGen'e yapıştırılacak metin: `python3 _sablon/reels_video.py S/reels_sahneler.json out/x.mp4 --seslendirme-yaz` → `out/x.txt` (= `S/seslendirme.txt`). Ses gelince: `python3 _sablon/reels_video.py S/reels_sahneler.json S/reels.mp4 --ses S/seslendirme.mp3` (paragraf/cümle sınırları sessizliklerden, kelime vurgusu hece süresine göre). Son sahne logo + telefon + site + uyarı kartıyla biter.
> - **Ses tonu (11.12.2026 kalıcı geri bildirim):** Seslendirme duygulu ve enerjik olmalı. HeyGen Yaratıcı Stüdyo → Ses → HeyGen Voice, ses "Mustafa · Dr. Mustafa Koçak", Ses ayarları → Ton **Excited**. Metinde tırnak işareti kullanma (soru tonlamasını bozuyor); marka adını tek başına cümle yapma ("Altın Emlak Göktürk." kelime kelime vurgulu okunuyor) — cümle içinde kullan ("Altın Emlak Göktürk olarak, ...").
> - **Altyazı senkronu:** Ses gelince kelime zamanlarını whisper.cpp ile çıkar (`pip install pywhispercpp`; model `ggml-base.bin`, bilgisayarda `Altın Emlak Göktürk/_araclar/whisper-base.bin`; Hugging Face yalnızca Chrome'dan indirilebiliyor) → `S/kelimeler.json` ([{t0,t1,w}]). Sonra `reels_video.py ... --ses S/seslendirme.mp3 --kelimeler S/kelimeler.json`. Kelimeler sessizlikle ayrılmış konuşma parçalarına atanır, sınırlar noktalamaya göre düzeltilir.
> - **Arka plan müziği (11.12.2026 kalıcı istek):** Sesi bastırmayan, enerjik, hareketli bir fon müziği eklenir. `python3 _sablon/muzik_uret.py <süre_sn> S/muzik.wav` (telifsiz, yerel üretim) → `reels_video.py ... --muzik S/muzik.wav` (müzik konuşmanın ~15 dB altında, konuşurken ayrıca kısılır).
> - **Seslendirmede tarih/ayrıntı:** Seslendirmede düzenlemenin tarihini söyleme ("Şubat ayındaki" gibi); tarih yalnızca açıklama/kaynak satırında kalır. Terim öbekleri ("aile konutu şerhi") tek nefeste okunmalı; HeyGen ara verirse yalnızca o cümleyi yeniden üret ya da sessizliği kırparak düzelt.
> - **Çekim seçimi (12.12.2026 kalıcı istek):** Türkiye'de kullanılmayan yabancı para (euro, dolar) görünen çekim kullanma; sallantılı/amatör görünen çekim yerine sabit ya da dron çekimi seç; anlamsız eşleşme (ör. ipotek için hesap makinesi) kullanma.
> - Önce seslendirme metnini kullanıcıya onaylat; onaydan sonra HeyGen'de sesi üret (kredi kuralı).
> - Chrome araçları bu oturumda yoksa (bulut çalışması): sessiz reels + seslendirme metnini hazırla, kullanıcıya bildir; Chrome erişimi için görevin masaüstü uygulamasında "Require this computer" açık olmalı. HeyGen API (Composio) cüzdan bakiyesi 0 olduğundan kullanıcı açıkça istemedikçe API ile üretme.
- (11.12.2026'dan önce varsayılan) **carousel** (kapak + 4–7 madde + son sayfa; en fazla 10). Adım adım/çok maddeli, rakam ve tarih içeren konular.
- **Reels**: tek ve çarpıcı mesaj, hesaplama örneği, "biliyor muydunuz" türü konular. Reels de aynı icerik.json'dan `--reels` ile üretilir (sayfalar sahne olur, ~30–40 sn, sessiz; kullanıcı isterse uygulamada müzik ekleyebilir). Reels haftalarında madde sayısını 4–5'te tut.

## 1) PERŞEMBE — konu önerisi
1. Cumartesi tarihi S = bu haftanın cumartesisi. `bilgilendirme/S/durum.json` varsa ve aşaması `konu_secildi` veya ötesindeyse: sessizce bitir.
2. WebSearch ile tarama (en az 8–10 arama, kategorilere yayılmış; tarih ifadesi olarak bu ay/yıl). WebFetch ile ana kaynakları oku.
3. En iyi 3 konuyu seç; her biri için: başlık, kategori, neden şimdi (tarih/son tarih), önerilen format, 2 doğrulayıcı kaynak. `bilgilendirme/S/oneriler.json` ve `durum.json` (`konu_onerildi`) yaz, push.
4. SendUserMessage ile 3 öneriyi kısaca göster; AskUserQuestion: "Bu Cumartesi hangi konu?" seçenekler = 3 konu (ilki önerilen) + "Bu hafta paylaşma". Format değişikliği yanıttan anlaşılırsa uygula. PushNotification: "Cumartesi bilgilendirme konusu seçiminizi bekliyor".
5. Yanıt gelirse `durum.json` → `konu_secildi` (ya da `atlandi`), push. Yanıt gelmezse bir şey yapma (Cuma görevi 1. öneriyle devam eder).

## 2) CUMA — taslak ve onay
1. `durum.json` `atlandi` ise sessizce bitir. `taslak_onay_bekliyor` ise (taslak önceden hazırlanmış): içerikteki tarih/kural hâlâ geçerli mi kısaca doğrula, değiştiyse düzelt; sonra 5. adımdan devam et. `onaylandi` ise: içerikteki kritik tarih/oran/kural hâlâ geçerli mi hızlıca doğrula; geçerliyse sessizce bitir. Değiştiyse içeriği düzelt, `durum.json`'u `taslak_onay_bekliyor` yap ve 5. adımdan devam ederek yeniden onay iste.
2. Konu: `konu_secildi` ise seçilen; değilse oneriler.json'daki 1.; o da yoksa Perşembe 2–3. adımlarını kendin yap.
3. Konuyu derinlemesine araştır ve doğrula (yukarıdaki kaynak kuralları). `bilgilendirme/S/icerik.json` yaz (örnek: `2026-11-21/icerik.json`; alanlar `_sablon/bilgi_post.py` başında). Grafik tipleri: akis, takvim (+cizgi), liste, oran, buyuk, kontrol. Açıklama ≤ 2200 karakter: kanca, kısa özet, maddeler, CTA (telefon + site), kaynak + uyarı, en fazla 5 hashtag (ör. #göktürk #kemerburgaz #altinemlakgokturk + konuya özel; toplam 5'i geçmez).
4. `cd /home/claude/medya/bilgilendirme && python3 _sablon/bilgi_post.py S/icerik.json /home/claude/out [--reels]`. stderr'deki "taşıyor" uyarısı varsa metni kısalt, yeniden üret. Read ile TÜM sayfaları ve story.png'yi kontrol et (taşma, yazım, Türkçe karakter, rakam doğruluğu). Reels ise birkaç kare çıkarıp bak.
5. `out/instagram_jpg/*` ve varsa `reels.mp4`'ü `bilgilendirme/S/` altına kopyala, commit + push; `durum.json` → `taslak_onay_bekliyor`. Bilgisayar klasörüne erişilebiliyorsa PNG'ler, story.png, aciklama.txt, reels.mp4'ü device_commit_files ile yaz (önce /mnt/user-data/outputs/ altına kopyala).
6. Onaya sun: SendUserFile (kapak, tüm sayfalar ya da reels.mp4 + story.png), SendUserMessage ile açıklama metninin tamamı + kaynak linkleri + belirsizlikler. AskUserQuestion: "Cumartesi 10:00'da bu haliyle yayınlayayım mı?" → Onaylıyorum / Değişiklik var / Bu hafta paylaşma. PushNotification: "Cumartesi bilgilendirme taslağı onayınızı bekliyor".
7. Onay → `durum.json` `onaylandi`, push; "Cumartesi 10:00'da yayınlanacak" de. Değişiklik → uygula, 4'ten tekrar. Paylaşma → `atlandi`. Kalıcı istek → bu dosyaya yaz.

## 3) CUMARTESİ — yayın
1. `durum.json` `yayinlandi`/`atlandi` ise sessizce bitir. Klasör yoksa: "Bu hafta hazır bilgilendirme içeriği yok" diye bildir ve bitir.
2. `taslak_onay_bekliyor` ise: görselleri/açıklamayı tekrar gönder, açık onay iste (AskUserQuestion), PushNotification. Onay gelmezse YAYINLAMA.
3. Onaylı içerikte saat 10:00'ı bekle (önceyse), sonra Composio ile yayınla (görsel adresleri commit hash'li raw GitHub: `https://raw.githubusercontent.com/drmustafakocak/altinemlakgokturk-medya/<HASH>/bilgilendirme/S/instagram_jpg/<dosya>`; curl ile 200 doğrula):
   - Carousel: her sayfa için `INSTAGRAM_POST_IG_USER_MEDIA` {ig_user_id, image_url, is_carousel_item: true} → `INSTAGRAM_POST_IG_USER_MEDIA` {media_type "CAROUSEL", children: sıralı id'ler, caption} (ya da `INSTAGRAM_CREATE_CAROUSEL_CONTAINER`) → `INSTAGRAM_POST_IG_USER_MEDIA_PUBLISH`.
   - Reels: `INSTAGRAM_POST_IG_USER_MEDIA` {video_url (raw mp4), media_type "REELS", caption, share_to_feed: true, cover_url: instagram_jpg/01.jpg} → `..._PUBLISH` (max_wait_seconds 240).
   - Hikâye: `INSTAGRAM_POST_IG_USER_MEDIA` {image_url: story.jpg, media_type "STORIES"} → publish. Hikâye başarısız olursa post'u etkilemez; story.png'yi kullanıcıya gönder.
4. `INSTAGRAM_GET_IG_MEDIA` ile permalink al. `durum.json` → `yayinlandi` + permalink; `gecmis.json`'a {tarih, konu, kategori, format, permalink} ekle; push. SendUserMessage + PushNotification ile linki bildir.
5. Hata: bir kez yeniden dene; olmazsa yayını zorlamadan hatayı açıkla.
