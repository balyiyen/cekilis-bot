<p align="right"><b>🇹🇷 Türkçe</b> · <a href="README.en.md">🇬🇧 English</a></p>

<p align="center">
  <img src="docs/kapak.jpg" alt="Gece sarayı" width="100%">
</p>

<h1 align="center">Telegram Çekiliş Botu</h1>

<p align="center"><i>Katılım da kura da DM'deki butonlarla.</i></p>

<p align="center">
  <img alt="" src="https://img.shields.io/badge/Python%203-kutuphane%20yok-c9a24a?style=flat-square">
  <a href="https://t.me/cekilisbotu"><img alt="Telegram Kanalı" src="https://img.shields.io/badge/Telegram-Kanal%C4%B1-26A5E4?logo=telegram&logoColor=white&style=flat-square"></a>
  <img alt="" src="https://img.shields.io/badge/TR%20%2F%20EN-2b2620?style=flat-square">
</p>

<p align="center"><img src="docs/ayrac.svg" alt="" width="360"></p>

Python 3 ile yazılmış, **harici kütüphane gerektirmeyen** Telegram çekiliş botu. Kurulumu basit: token'ı yaz, sahip ID'sini ekle, çalıştır.

> Kaynak koddan başka bir şey yok: token, kişisel veri ve sunucu ayarları depoda bulunmaz.

## Özellikler

- `/start` yeterli; diğer her şey DM'deki butonlarla yapılır.
- Üstte 🇹🇷 Türkçe / 🇬🇧 English dil seçici; tercih kullanıcıya göre saklanır.
- Bir çekilişi birden fazla gruba/kanala yayınlama; ortak katılımcı havuzu.
- Katılım sorusu, birincil seçenek ve kademeli kura.
- **🚪 Sonradan gelenler:** sihirbazda "Sonradan gelenler katılsın mı?" diye sorulur. `Evet` seçilirse çekiliş başladıktan sonra gruba katılanlar normal katılımcılarla eşit sayılır; `Hayır` seçilirse ayrı listede tutulup kurada en sonda (daha önce kazananlardan hemen önce) değerlendirilir. Sayı yalnızca sahibin ekranında görünür.
- Ayet / hadis / özdeyiş seçimi (sayfalı liste) ve öneri menüsü; söz satırına serbest metin yazılamaz, yalnızca botun kendi listesinden seçilir.
- Sonuçlanan çekiliş mesajında kazananlar profile tıklanabilir etiketle (`tg://user`) gösterilir.
- **Aktif çekilişi DM'den düzenleme:** süre, kazanan sayısı, katılım hedefi, söz ve sponsor.
- **➕ Sonradan grup ekleme:** başlamış çekilişe DM'den yeni grup/kanal eklenebilir (`📋 Çekilişlerim → çekiliş → ➕ Grup Ekle`); katılımcı havuzu ve bitiş süresi değişmez.
- **🗑 İptal sonrası temizlik:** çekiliş iptal edilince DM'de `🗑 Bu çekilişin mesajlarını sil` butonu çıkar; botun o çekilişe ait panel, sonuç ve kazanan duyurusu mesajlarını grup(lar)dan siler.
- **🔔 Çekiliş bildirimleri:** DM'den aç/kapat; yeni çekiliş başlayınca abonelere otomatik DM bilgisi.
- **📅 Yılbaşı dönemi kapatması:** her yıl 24 Aralık – 19 Ocak arasında kesintisiz (Türkiye saatiyle) yeni çekiliş açılamaz; mevcut çekilişlerin katılım, onay ve kargo akışı normal devam eder. Kapatma sırasında Diyanet açıklamasına ve yedek açıklamaya giden butonlar gösterilir.
- **📩 Sonuç DM'i:** çekiliş sonuçlanınca başlatan kişiye DM paneli gelir; kazananı onaylar veya "✅ Çekilişi Tamamla" ile kapatır (gruptaki sonuç mesajı butonları da çalışmaya devam eder).
- **📣 Kanal duyuruları:** bot kanala yalnızca **yeni özellik** sürümlerinde **kısa ve öz** bir duyuru paylaşır (hata düzeltmesi, bakım ve genel sürümlerde otomatik paylaşım yapılmaz); her sürümün kendi kapak görseli (`assets/duyuru/v<surum>.jpg`) kullanılır, sürüm notlarına mesaj içindeki gömme bağlantıdan gidilir (ayrı buton yok). Bot sahibi `🔧 Bot Yönetimi → 📣 Duyuruyu yenile (sil+gönder)` ile eski postu silip güncel görselle yeniden gönderebilir.
- **📦 Kargo bilgisi toplama (isteğe bağlı):** çekiliş bitince bot sahibe DM'den "Kazananın kargo bilgisi alınsın mı?" diye sorar; "Evet" derse onaylanan kazanandan ad soyad, açık adres ve telefon bilgisini DM'den toplar (bilgiler kopyalanabilir biçimde gelir). Bilgiler gelince sahip, kargo sitesindeki bilgilerin ekran görüntüsünü gönderir (`📋 Çekilişlerim` → çekiliş ekranındaki `📷` butonundan her an ulaşılabilir); bot görseli önce sahibe **önizleme** olarak gösterip onay ister, onaylanınca kazanana gider. Kazanan "sorun var / yok" der, sorun varsa düzeltip görsel tekrar gönderilir. Kazanan yanıt vermezse sahip `⏭ Onayı bekleme` ile kargo adımına geçebilir; kazanan kargo verilene kadar sonradan da yanıtlayabilir. Kargo adımlarına (`📦 Hazırlanıyor`, `🚚 Kargoya Verildi`) çekiliş detayındaki `📦 … · kargo işlemleri` butonundan her an ulaşılabilir. DM kapalıysa kazanana gruptan yönlendirme yapılır. Organizatör DM'den "Hazırlanıyor / Kargoya verildi / Hatırlat" yönetir. Kargo takip bilgisi kazanana gönderildikten sonra bot, kazananın **katıldığı grupta** çekiliş mesajını yanıtlayarak kargo firmasını ve "kargoya verilmiştir" bilgisini paylaşır (çoklu grupta katılımın yapıldığı grup kaydedilir; farklı gruptan katıldıysa panelde `📍 Katıldığı grup` satırı çıkar). Çekiliş detayında kargoya verilen kazananın `🚚 Kargoda` yazısı kargo takip linkine gömülüdür (tıklanabilir, ön izleme kapalı). Kargo teslimi (`📦 Kargo Teslim Ettim` veya grupta teslimi kanıtlayan mesaja yanıt olarak `/kargoteslim`) yalnızca teslimi kanıtlayan mesaj bağlantısıyla kaydedilir. Grupta `/kargoteslim` yazılınca bot kanıtı ve bağlantısını kaydedip çekilişi başlatana DM'den **hangi çekiliş** olduğunu sorar (kanıt mesajıyla ilişkili çekiliş en üstte `📌` ile); çekiliş seçilince onay paneli açılır, kargo takip bilgisi gönderilmemişse `⚠️ Kargo takip bilgilerini göndermediniz. Teslimi onaylıyor musunuz?` uyarısı ve `⚠️ Evet, Yine de Teslim Edildi` butonu gelir. Onaylanınca kanıt ve komut mesajına ✅ tepkisi eklenir, "Kargo teslim kaydedildi" yanıtı verilir; bu yanıt grupta kalıcıdır (silinmez), diğer üyeler de görür. Çekiliş seçimi için yazılan "DM'inize liste gönderildi" yönlendirmesi 20 saniye sonra silinir. Teslimi zaten kaydedilmiş bir mesaj/çekiliş için `/kargoteslim` tekrar kullanılırsa bot seçim açmaz; komutu kullanana DM'den bilgi verir, grupta kısa bir yönlendirme yazıp 30 saniye sonra siler. Kazanan teslim fotoğrafını grupta çekilişin bot mesajına yanıtla paylaşırsa sahibin `📋 Çekilişlerim` listesinde o çekiliş en üstte öne çıkar. Kanıt bağlantısı özet DM'inde ve arşivdeki çekiliş detayında `🔗 Kargo teslim kanıtı` olarak görünür. Asıl kazanan onaylandıysa yedek (rezerv) kazanan bekliyor olsa bile kargo teslimi ve çekilişi tamamlama yapılabilir. Çekiliş iptal edilince o çekilişin kargo kayıtları da iptal edilir; kazana kargo bilgisi sorulmaz/hatırlatma gitmez, eski kargo bağlantısı ve butonları çalışmaz. Çekiliş detayında kargo bilgisi beklenen her kazanan için `🔔 … · Hatırlat` butonu ve butondan önce son hatırlatmanın saati/sonucu (`✅ Başarılı` / `⚠️ Başarısız`) görünür. `📦 Kargo Teslim Ettim` butonu kargo bilgisi kazanana gönderildikten sonra görünür; grupta `/kargoteslim` komutu bu şarta bakmadan çalışır. Kargo mesajları gönderilirken mesaj ID'leri saklanır; `Kargo İşlemleri` panelindeki `✏️ … · kargo mesajını güncelle` butonuyla kazanan mesajı ve sahip özeti güncel biçimde yeniden düzenlenebilir.
- **🏷️ Barkod / adres onayı:** kargo öncesi sahip barkod/etiket görselini önizleyip kazanana gönderir; kazanan adresini tek tıkla onaylar ya da hatalıysa yeni adres, açıklama ve fotoğraf gönderir. Takip linki bu adımda isteğe bağlıdır; girilirse 🚚 Kargoya Verildi adımında önerilir.
- **🗂️ Kategorili çekiliş detayı:** `📋 Çekiliş Detayı` ekranındaki uzun buton listesi iki kategoriye ayrıldı: `📦 Kargo İşlemleri` (kargo teslimi, kazanan kargo işlemleri, barkod ve hatırlatma) ve `🎁 Çekiliş İşlemleri` (kazanan onayı, tamamlama, yeniden kura, düzenleme, grup ekleme, bitirme, iptal, gruba git). Alt panellerden `⬅️ Geri` ile detay ekranına dönülür.
— **⏰ Tamamlanmayan çekiliş hatırlatması:** sonucu açıklanıp hâlâ tamamlanmamış (kazanan onayı / kargo / arşiv bitmemiş) çekilişler için sahibine günde bir kez, çekilişi başlattığı saatte DM hatırlatması gelir; mesajdaki `📋 Detay` butonuyla onaylama, kargo, yeniden kura ve iptal işlemlerine ulaşılır. Kargo takip linki kazanana son 24 saat içinde gönderildiyse o gün hatırlatma atlanır, ertesi gün aynı saatte devam eder.
- **🏷 Gerçek aşama etiketleri:** çekiliş listeleri ve detay ekranı her çekilişin aşamasını yazar: `⏳ Onay Bekliyor` (asıl kazanan onaylanmadı; yedek kazanan engellemez), `📦 Paket Hazırlanıyor` (onaylandı, kargo takip bilgisi verilmedi), `🚚 Kargo Teslim Bekleniyor` (takip bilgisi gönderildi), `✅ Sonuçlandı`, `📦 Kargo Teslim Edildi`.
- **🏆 Kişisel kazananlar listesi:** onaylanan kazananlar @kullanıcıadı ve kazandığı çekilişin bağlantısıyla listeye eklenir; elle eklerken bağlantı isteğe bağlı sorulur; Telegram dışı bağlantıda onay istenir. Listede bağlantı (gömme link) tıklanabilir kalır, ancak Telegram'ın otomatik **ön izlemesi kapatılmıştır** (`link_preview_options.is_disabled`).
- Kazanan onayı, yeniden kura, iptal, kargo teslimi, yetki ve bakım modu.

## Ekran görüntüsü

![Telegram DM arayüzü önizlemesi](assets/arayuz-onizleme.jpg)

## Kurulum

1. [@BotFather](https://t.me/BotFather) ile botunu oluştur, token'ı al.
2. Token'ı `bot_token.txt` dosyasına yaz veya `TELEGRAM_BOT_TOKEN` ortam değişkenini tanımla.
3. `sahipler.json` içine kendi Telegram ID'ni yaz:
   ```json
   {"idler": ["123456789"]}
   ```
4. Çalıştır:
   ```bash
   python3 cekilis.py
   ```

Botu gruba ekle; kanal kullanacaksan botu yönetici yap. Veri dosyaları otomatik oluşur.

Ayrıntılar ve sürüm geçmişi: [CHANGELOG.md](CHANGELOG.md) · [Web sayfası](index.html)

<p align="center"><img src="docs/ayrac.svg" alt="" width="360"></p>

<p align="center">
  <b>balyiyen</b> · <a href="https://t.me/yeb_dbm">Telegram</a> · <a href="https://github.com/balyiyen?tab=repositories">Diğer araçlar</a>
</p>

<p align="center"><sub>Vibecoding ile geliştirildi.</sub></p>

<p align="center"><sub>Kapak fotoğrafı: Topkapı Sarayı Harem — <a href="https://commons.wikimedia.org/wiki/File:Topkapi_Palace_Harem_Interior_Rococo_Room.jpg">Emirrnk1</a>, <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a></sub></p>
