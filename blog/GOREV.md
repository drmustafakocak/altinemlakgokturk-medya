# Haftalık blog yazısı ve Salı hikâyesi: görev talimatı (altinemlakgokturk.com)

Kullanıcı Dr. Mustafa Koçak. Her mesaj, bildirim ve seçenek Türkçe. Açık onayı olmadan ne sitede ne Instagram'da yayın yapılır. Kalıcı bir istek gelirse bu dosyayı güncelle ve push et.

## Düzen
- Depo: `drmustafakocak/altinemlakgokturk-medya`, dal `main`, klasör `blog/`. Başlangıç: `add_repo` (push), `git clone --depth 1` (uzun zaman aşımı).
- `yazilar/<slug>.json` yazı, `kapak/<slug>.jpg` 1200x630 kapak, `hikaye/<slug>.jpg` 1080x1920 hikâye, `konular.json` geçmiş.
- `liste.json` canlı sitede yayında olanlar; `taslak.json` yalnızca test.altinemlakgokturk.com'da görünenler. Bu iki dosyayı elle değil `_sablon/blog.py` ile değiştir.
- Site depoyu 10 dakikada bir, bir ziyaret geldiğinde okur. GitHub önbelleği de 5 dakika sürebilir. Bilgisayarın açık olması gerekmez, Hostinger'a girilmez.
- Yalnızca `blog/` klasörüne yaz. Diğer klasörlere, dallara ve diğer sitelerin görevlerine dokunma.

## Pazartesi: konu, onay, yazı, yayın
1. `konular.json` ve `yazilar/` ile yayındaki yazıları oku. Kategoriler: `satici`, `alici`, `mevzuat`, `bolge` (Göktürk, Kemerburgaz, Arnavutköy, Yenişehir, Vadi), `piyasa`. Son dört yazıda geçmeyen kategorilere öncelik ver.
2. Web araması yap: gündem, arama sorguları, yeni mevzuat. Birbirinden farklı 3 konu öner. Her biri için başlık, ana anahtar kelime, neden bu hafta, okura faydası (birer cümle). Aynı arama niyetini hedefleyen eski yazı varsa yenisini önerme, onu güncellemeyi öner.
3. SendUserMessage ile konuları göster, AskUserQuestion ile seçtir (3 konu + "Bu hafta yazma"), PushNotification gönder: "Bu haftanın blog konusu onayınızı bekliyor". Yanıt gelmezse dur, hiçbir şey yayımlama.
4. Seçilen konuyu araştır ve yaz. Kaynak: Resmî Gazete, mevzuat.gov.tr, TKGM, GİB, Ticaret Bakanlığı, TÜİK, TCMB, AFAD, İBB, ilçe belediyeleri. Her rakam, tarih ve kural iki kaynakla doğrulanır; "bekleniyor" haberleri kesin bilgi gibi yazılmaz.
5. `python3 blog/_sablon/blog.py kapak <slug>`; kapağı ve hikâyeyi Read ile gör. Sonra `taslak <slug>`, commit, push.
6. Onaya sun: yazının tam metnini ve kapağı SendUserFile ile gönder, LinkedIn metnini de göster, test adresini yaz (`https://test.altinemlakgokturk.com/tr/blog/<slug>`), kaynakları ve emin olmadığın noktaları belirt. AskUserQuestion: Yayımla / Değişiklik var / Yayımlama. PushNotification gönder. Konu onayı yayın onayı değildir. Kullanıcı konu seçerken "yazınca doğrudan yayımla" derse o hafta için bu adımı atla.
7. Onaydan sonra `python3 blog/_sablon/blog.py yayinla <slug>`, `konular.json` içine tarih ve slug ekle, commit, push. 5-15 dakika içinde `https://www.altinemlakgokturk.com/tr/blog/<slug>` adresini WebFetch ile iki üç kez aç ve göründüğünü doğrula. Bağlantıyı kullanıcıya gönder. Doğrulayamadıysan "yayında" deme, durumu olduğu gibi söyle.

## Yazı biçimi (`yazilar/<slug>.json`)
Örnek olarak mevcut yazılardan birini aç. Alanlar:
- `slug` kısa, Türkçe karaktersiz, yılsız. Yayındaki slug asla değiştirilmez.
- `baslik` (H1), `seo_baslik` (en çok 62 karakter), `aciklama` (110-160), `kisa_cevap` (120-420, soruya doğrudan yanıt), `kategori`, `tarih` ve `guncelleme` (GG.AA.YYYY)
- `icerik` HTML: yalnızca p, h2, h3, ul, ol, li, strong, em, a, table, tr, td, th. En az 4 H2, başlıkların çoğu gerçek arama sorusu. En az bir tablo veya kontrol listesi, en az 2 site içi bağlantı (`/tr/bolge/gokturk`, `/tr/evinizi-satin`, `/tr/hesaplama`, `/tr/hizmet/alim-danismanligi`, ilgili yazılar). Üçüncü H2'den önce sayfa kendiliğinden çağrı kutusu koyar; metne ayrıca telefon veya reklam kutusu ekleme.
- `sss` 3-5 soru ve cevap, `kaynak` [ad, https adresi] listesi
- `linkedin`: LinkedIn gönderi metni, düz metin, 450-1300 karakter. Instagram'dan ayrı bir metindir: sektörel bakış, mülk sahibinin veya alıcının karşılaştığı somut bir sorun, 2-4 maddelik özet, sonda doğal bir soru veya davet. Bağlantı yazma (site sona ekler). En fazla 5 hashtag, abartı ve satış dili yok. Yazıyla birlikte onaya sunulur.
- `kapak`: `baslik` kısa başlık, `maddeler` tam 4 kısa madde

## Yazım kuralları
- Tek yazı tek arama niyeti. Anahtar kelime başlıkta, ilk paragrafta ve bir H2'de doğal geçer; doldurma yapılmaz.
- Açık, samimi, profesyonel dil. Kısa cümleler. Uzun tire yok. "Günümüzde", "önem arz etmektedir", "kaçırılmayacak fırsat", "hayallerinizdeki ev" yok.
- Uydurma fiyat, metrekare, oran, istatistik, müşteri yorumu veya mevzuat yok. Değer artışı, kira getirisi veya satış süresi vaadi yok.
- Site adı verilecekse yalnızca üst segment: Mesa Kemerburgaz Evleri, Prive Kemer, İstanbul İstanbul Evleri, Arketip Evleri. Life İstanbul, Pruva ve benzerleri öne çıkarılmaz.
- Ofis adına yazılır ("ofisimiz", "ekibimiz"). Ofis telefonu 0532 464 75 19.
- mustafakocak.net yazılarını kopyalama; aynı konu işlenecekse Göktürk ve çevresine özgü farklı bir açı seç.

## Salı: Instagram hikâyesi ve LinkedIn (25 Aralık 2026 kararı)
Hikâyeyi ve LinkedIn gönderisini Ahmet Koçak paylaşır; Instagram'a veya LinkedIn'e bu görevlerden paylaşım yapılmaz.
- Site, salı 11.00'den sonraki ilk ziyarette Ahmet Bey'e kendiliğinden e-posta gönderir: hikâye görseli, LinkedIn metni ve kapağı (hesap: linkedin.com/in/altinemlakgokturk), yazının bağlantısı ve iki kanal için yapılacaklar. Koşul: yazının `tarih` alanı son 7 gün içinde ve yazı canlıda. Ayrıca onay istenmez; yazının yayın onayı yeterlidir.
- Alıcı sitenin panelinden değişir: Yönetim, Ayarlar. E-posta adresini bu herkese açık depoya yazma.
- Bu nedenle yayımlarken `hikaye/<slug>.jpg` mutlaka depoda olmalı ve `tarih` yayın günü olmalı.
- Salı 12.11 görevi yalnızca denetler: siteyi bir kez açar, `/durum` içindeki `hikaye` kaydına bakar. Yeni yazı varken gönderim olmadıysa kullanıcıya görselleri, LinkedIn metnini ve bağlantıyı gönderir.
