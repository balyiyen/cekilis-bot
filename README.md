[🇹🇷 Türkçe](README.md) · [🇬🇧 English](README.en.md)

# Telegram Çekiliş Botu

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
- **📩 Sonuç DM'i:** çekiliş sonuçlanınca başlatan kişiye DM paneli gelir; kazananı onaylar veya "✅ Çekilişi Tamamla" ile kapatır (gruptaki sonuç mesajı butonları da çalışmaya devam eder).
- **📣 Kanal duyuruları:** yeni sürüm çıktığında bot, kanala **kısa ve öz** bir duyuru paylaşır; her sürümün kendi kapak görseli (`assets/duyuru/v<surum>.jpg`) kullanılır, sürüm notlarına mesaj içindeki gömme bağlantıdan gidilir (ayrı buton yok). Bot sahibi `🔧 Bot Yönetimi → 📣 Duyuruyu yenile (sil+gönder)` ile eski postu silip güncel görselle yeniden gönderebilir.
- **📦 Kargo bilgisi toplama (isteğe bağlı):** çekiliş bitince bot sahibe DM'den "Kazananın kargo bilgisi alınsın mı?" diye sorar; "Evet" derse onaylanan kazanandan ad soyad, açık adres ve telefon bilgisini DM'den toplar (bilgiler kopyalanabilir biçimde gelir). Bilgiler gelince sahip, kargo sitesindeki bilgilerin ekran görüntüsünü gönderir (`📋 Çekilişlerim` → çekiliş ekranındaki `📷` butonundan her an ulaşılabilir); bot görseli önce sahibe **önizleme** olarak gösterip onay ister, onaylanınca kazanana gider. Kazanan "sorun var / yok" der, sorun varsa düzeltip görsel tekrar gönderilir. Kazanan yanıt vermezse sahip `⏭ Onayı bekleme` ile kargo adımına geçebilir; kazanan kargo verilene kadar sonradan da yanıtlayabilir. Kargo adımlarına (`📦 Hazırlanıyor`, `🚚 Kargoya Verildi`) çekiliş detayındaki `📦 … · kargo işlemleri` butonundan her an ulaşılabilir. DM kapalıysa kazanana gruptan yönlendirme yapılır. Organizatör DM'den "Hazırlanıyor / Kargoya verildi / Hatırlat" yönetir. Kargo takip bilgisi kazanana gönderildikten sonra bot, kazananın **katıldığı grupta** çekiliş mesajını yanıtlayarak kargo firmasını ve "kargoya verilmiştir" bilgisini paylaşır (çoklu grupta katılımın yapıldığı grup kaydedilir; farklı gruptan katıldıysa panelde `📍 Katıldığı grup` satırı çıkar).
- **🏆 Kişisel kazananlar listesi:** onaylanan kazananlar @kullanıcıadı ve kazandığı çekilişin bağlantısıyla listeye eklenir; elle eklerken bağlantı isteğe bağlı sorulur; Telegram dışı bağlantıda onay istenir.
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

💬 [Telegram](https://t.me/yeb_dbm)

Bu proje vibecoding ile geliştirilmiştir.
