# Değişiklik Günlüğü

Tarihler yayın/dağıtım tarihidir.

## v3.04 - 2026-12-31
- **⏰ Kargo linki sonrası hatırlatma arası:** Tamamlanmayan çekiliş hatırlatması gönderilirken kargo takip linki kazanana son 24 saat içinde gönderilmişse o günün hatırlatması atlanır; ertesi gün hatırlatma aynı saatte kaldığı yerden devam eder.
- Kontrol: `kargolandi` olan ve `kargo_link` taşıyan geçerli kargo kaydının `kargo_ts` zamanı 24 saatten yeniyse gün atlanır. İptal kayıtlar, linki olmayan veya eski kayıtlar etkilenmez. Atlanan gün `hatirlatma.json` içinde kapatılır, ertesi gün tekrar denenir.
- Bu sürüm (tur: duzeltme) kanala otomatik duyuru göndermez.

## v3.03 - 2026-12-30
- **💾 Kargo mesaj ID'leri saklanır:** Kargo bilgisi kazanana gönderilirken kazananın `Hediyeniz kargoya verildi.` mesajının ve çekiliş sahibine giden `Kazanana kargo mesajı gönderildi` özetinin chat/message ID'leri kargo kaydına yazılır.
- **✏️ Kargo mesajını güncelle:** `Kargo İşlemleri` alt panelinde ve kargo işlemleri panelinde `✏️ … · kargo mesajını güncelle` butonu çıkar; basılınca kazanan mesajı ve sahip özeti güncel gömme linkli biçimle düzenlenir (foto mesajlarında caption güncellenir, grup yedeğindeki etiket korunur). Silinmiş veya 48 saatten eski mesajlar düzenlenemezse uyarı verilir.
- Eski (ID'si saklanmamış) kayıtlar için buton görünmez; bundan sonraki kargo gönderimleri düzenlenebilir.
- Bu sürüm (tur: duzeltme) kanala otomatik duyuru göndermez.

## v3.02 - 2026-12-30
- **🔗 Kargo takip linki firma adına gömüldü:** `Kazanana kargo mesajı gönderildi` özetinde `🚚 Kargo: Hepsijet https://...` yerine yalnızca firma adı görünür; firma adına tıklayınca takip sayfası açılır. Aynı görünüm kazanana giden `Hediyeniz kargoya verildi` mesajındaki `Kargo takip` satırında da geçerlidir (firma adı boşsa link görünür).
- Bu sürüm (tur: duzeltme) kanala otomatik duyuru göndermez.

## v3.01 - 2026-12-30
- **📦 Kargo Teslim Ettim butonu:** `Kargo İşlemleri` alt panelindeki `📦 Kargo Teslim Ettim` butonu artık yalnızca kargo bilgisi kazanana gönderildikten sonra görünür; kargo gönderilmeden önce gizlenir. Eski mesajlardaki buton da kargo gönderilmeden çalışmaz, uyarı verir.
- **⌨️ /kargoteslim komutu:** Grupta kanıt mesajına yanıt olarak `/kargoteslim` yazma akışı bu şarta bakmadan eskisi gibi çalışır.
- Bu sürüm (tur: duzeltme) kanala otomatik duyuru göndermez.

## v3.00 - 2026-12-30
- **🗂️ Kategorili çekiliş detayı:** `📋 Çekiliş Detayı` ekranındaki uzun buton listesi iki kategoriye ayrıldı: `📦 Kargo İşlemleri` ve `🎁 Çekiliş İşlemleri`. Ekran artık daha düzenli, kategori olmayan çekilişte ilgili buton gizlenir.
- **📦 Kargo İşlemleri alt paneli:** `📦 Kargo Teslim Ettim`, kazanan kargo işlemleri (`krg:kpanel:`), barkod gönder (`krg:barkod:`) ve hatırlatma (`krg:hatirlat:`) butonları tek ekranda; kargo durum satırları ve son hatırlatma bilgisi de burada.
- **🎁 Çekiliş İşlemleri alt paneli:** aktif çekilişte `✏️ Düzenle`, `➕ Grup Ekle`, `⏹ Çekilişi Bitir`; sonuçlanmışta onaylama (`🏆 Asıl` / `🎖️ Yedek`), `✅ Çekilişi Tamamla`, `🔄 Yeniden Kura`, `🛑 Çekilişi İptal Et` ve `🔗 Gruba Git`.
- **⬅️ Geri:** Her alt panelin en altındaki `⬅️ Geri` çekiliş detayı ekranına döner; detay ekranının `⬅️ Geri` butonu çekiliş listesine döner. Yeni butonlar ve paneller 🇬🇧 English çevirisine eklendi.
- Bu sürüm (tur: duzeltme) kanala otomatik duyuru göndermez.

## v2.99 - 2026-12-30
- **🏷️ Barkod / adres onayı adımı:** kargo bilgileri hazır olduktan sonra (bot formu dışında da olabilir) sahip kargo barkodu/etiketi görselini yükler, önizler ve onaylayıp kazanana gönderir. Kazanan adresini ✅ Sorun yok veya 🏠 Adreste hata var butonuyla yanıtlar.
- **🏠 Adres hatası döngüsü:** kazanan yeni adresini yazar, isteğe bağlı açıklama ve fotoğraf ekler; bildirim sahibe iletilir, sahip düzeltilmiş barkodla tekrar dener. Eski adres hatası alanları yeni gönderimde temizlenir.
- **🔗 Opsiyonel takip linki:** barkod adımında takip linki eklenebilir, değiştirilebilir veya kaldırılabilir. 🚚 Kargoya Verildi akışında firma girilince bu link önerilir (⏭️ Bu linkle devam) ya da yeni link yazılabilir.
- **🔄 Durum etiketleri:** çekiliş detayı ve kargo işlemlerinde ⏳ Barkod onayı, ✅ Barkod onaylandı, 🏠 Adres hatası · Yeni barkod etiketleri görünür; kargolanan kayıtta adım kapanır.
- Bu sürüm (	ur: ozellik) kanala otomatik duyuru gönderir.

## v2.98 - 2026-12-29
- **📅 Yılbaşı kapatma ekranı sadeleştirildi:** “Bu uygulama her yıl aynı tarihlerde tekrarlanır.” cümlesi kaldırıldı. Tarih aralığı, etkilenmeyen işlemler ve 20 Ocak'ta açılış bilgisi aynen duruyor.
- Bu sürüm (`tur: duzeltme`) kanala otomatik duyuru göndermez.

## v2.97 - 2026-12-29
- **📋 Kullanım rehberi sadeleştirildi:** tek parça uzun metin yerine **9 kısa madde** ve her madde için **açılır alıntı** (`blockquote expandable`) kullanıldı. Başlığa dokununca o maddenin tüm ayrıntısı açılıyor.
- **Kısa özet:** başlangıç, yeni çekiliş, çekilişlerim, kazananlarım, gruplarım & yetki, bot durumu, gruptaki butonlar, ayet/söz önerisi, bildirimler & bot yönetimi.
- İngilizce rehber çevirisi de aynı yapıya güncellendi; metin belirgin şekilde kısaldı.
- Bu sürüm (`tur: duzeltme`) kanala otomatik duyuru göndermez.

## v2.96 - 2026-12-29
- **📖 “Yılbaşında neden kapalıyız?” açıklaması eklendi:** kapatma ekranındaki ana buton artık uzun Diyanet metnine gitmek yerine **kısa, maddeli ve net** bir açıklama paneli açıyor (neden kapalıyız, haramlar, hadis, mevcut çekilişlerin etkilenmemesi, 20 Ocak'ta açılış).
- **📄 Kaynak bağlantıları güncellendi:** Diyanet'in güncel yılbaşı hutbesi (`icerik/51481`, 25 Aralık 2026 “Muhasebe”) ilgili paragrafı vurgulayacak şekilde bağlandı; hadis açıklaması kaynağı korundu. Kaynaklar açıklama panelinin altında sunuluyor.
- Grupta `/cekilis` yanıtındaki buton kısa ve net bir uyarı gösterir; DM'de panel aynı mesaj düzenlenerek açılır, `⬅️ Geri` kapatma ekranına döner.
- Bu sürüm (`tur: duzeltme`) kanala otomatik duyuru göndermez.

## v2.95 - 2026-12-29
- **📅 Yılbaşı kapatma açıklaması netleştirildi:** ana açıklama artık kapatmanın **24 Aralık – 19 Ocak** aralığında ve her yıl aynı tarihlerde uygulandığını, mevcut çekilişlerin (katılım, kazanan onayı, yeniden kura, kargo) etkilenmediğini ve yeni çekilişlerin **20 Ocak'tan itibaren** açılacağını açıkça yazıyor.
- Buton yönlendirmesi güncellendi: gerekçe ve Diyanet açıklaması için alttaki butonlara işaret edilir.
- Bu sürüm (`tur: duzeltme`) kanala otomatik duyuru göndermez.

## v2.94 - 2026-12-29
- **📄 Yedek açıklama bağlantısı güncellendi:** yılbaşı kapatma ekranındaki `📄 Yedek açıklama` butonu artık `diyanethaber.com.tr/20-aralik-2024-cuma-hutbesi` sayfasında **“Kim bir kavme benzerse o da onlardandır.”** ifadesini doğrudan vurgulayan bağlantıya gidiyor.
- Bu sürüm (`tur: duzeltme`) kanala otomatik duyuru göndermez.

## v2.93 - 2026-12-28
- **📊 Bot Durumu paneli:** panel artık yılbaşı dönemi kapatmasını gösteriyor (`📅 Yeni çekilişler: Kapalı (yılbaşı dönemi · 24 Aralık – 19 Ocak)`); kapatma yokken `Açık ✅` yazar. Bakım modu bilgisi ayrıca görünmeye devam eder.
- **Her aşama ayrı satır:** `🟢 Aktif çekiliş`, `⏳ Onay bekleyen`, `📦 Paket hazırlanıyor`, `🚚 Kargo teslim bekleniyor` sayıları panelde tek tek listelenir; çekiliş aşamaları `cekilis_asama` üzerinden hesaplanır.
- **✅ Tamamlanan çekiliş sayacı düzeltildi:** artık başlatılan toplam çekiliş (`toplam_cekilis`) yerine yalnızca komple tamamlanmış kayıtlar (`tamamlandi`, `kargo_teslim` veya `arsiv`) sayılır; tamamlanan çekilişler devam eden/bekleyen listeden ve "Çekilişleri Listele" sayısından düşer.
- Bu sürüm (`tur: duzeltme`) kanala otomatik duyuru göndermez.

## v2.92 - 2026-12-24
- **📣 Kanal duyurusu düzeni:** duyuru mesajındaki **🤖 Botu Aç** butonu kaldırıldı; botun kullanıcı adı (`@kullaniciadi`) artık duyuru metninin **en altında** yazıyor. 💬 Destek Grubu butonu korunur.
- Elle `📣 Duyuruyu yenile (sil+gönder)` önceki duyuruyu silip yeni biçimle yeniden paylaşır.
- Bu sürüm (`tur: duzeltme`) kanala otomatik duyuru göndermez.

## v2.91 - 2026-12-24
- **📅 Yılbaşı dönemi kapatması (yeni özellik duyurusu):** bot kanalına (`@cekilisbotu`) yılbaşı kapatmasını anlatan sürüm duyurusu gönderildi (`tur: ozellik`). Duyuru; 24 Aralık – 19 Ocak kesintisiz kapatma, mevcut çekilişlerin etkilenmemesi ve Diyanet açıklaması butonunu özetler.
- İşlevsel değişiklik yok; içerik v2.90 ile aynıdır.

## v2.90 - 2026-12-24
- **📅 Yılbaşı kapatması tek parça:** ayrık pencereler yerine kesintisiz tek aralık uygulanır: her yıl **24 Aralık 00:00 – 19 Ocak 23:59** (Türkiye saati, iki uç dahil) yeni çekiliş açma kapalıdır. Aradaki normal günlerde 20–23 Aralık, 20 Ocak ve sonrası açıktır; mevcut çekilişlerin katılım/onay/kargo akışı etkilenmez.
- Kapatma ekranındaki açıklama metni güncellendi (`24 Aralık – 19 Ocak arasında kesintisiz`).
- Bu sürüm (`tur: duzeltme`) kanala otomatik duyuru göndermez.

## v2.89 - 2026-12-24
- DM ana menüdeki yinelenen **💬 Telegram** butonu kaldırıldı; **💬 Destek Grubuna Katıl** butonu yerinde kaldı. Diğer menü butonları değişmedi.
- Bu sürüm (`tur: duzeltme`) kanala otomatik duyuru göndermez.

## v2.88 - 2026-12-24
- **📅 Yılbaşı döneminde yeni çekilişler kapalı:** her yıl tekrarlayan sabit günlerde (Türkiye saati) yeni çekiliş başlatma geçici olarak kapatıldı: **24–25 Aralık** (Noel + arife), **31 Aralık–1 Ocak** (yılbaşı), **6–7 Ocak** (Epifani + Ortodoks Noel), **19 Ocak** (Ortodoks Epifani). Toplam 7 gün/yıl; kameri hesap yok, Gregoryen tarihler her yıl aynı.
- Kapatma yalnızca yeni çekiliş açmayı engeller; mevcut çekilişlerin katılım, kazanan onayı, yeniden kura ve kargo akışları normal çalışır. `➕ Yeni Çekiliş`, DM `/çekiliş` ve grup `/cekilis` denemeleri kapatma ekranını açar; sihirbaz açıkken pencereye girilirse "Başlat" da engellenir.
- Kapatma ekranında **📖 Diyanet açıklaması** (`diyanet.gov.tr/icerik/50707`) ve **📄 Yedek açıklama** (`diyanethaber.com.tr/20-aralik-2024-cuma-hutbesi`) butonları bulunur; kapanmadan önce DM duyurusu gönderilmez.
- Saat dilimi `Europe/Istanbul` ile hesaplanır (tz veritabanı yoksa kalıcı UTC+3'e düşer). Ortodoks günleri Jülyen kaynaklıdır; 2100'e kadar sabit, sonrasında 1 gün kayar.
- Bu sürüm (`tur: genel`) kanala otomatik duyuru göndermez.

## v2.87 - 2026-12-24
- **🔔 Çekiliş detayında kargo hatırlatma butonu:** `📋 Çekilişlerim → çekiliş detayı` ekranında kargo bilgisi `⏳ Bilgi bekleniyor` durumundaki her kazanan için `🔔 <ad> · Hatırlat` butonu eklendi. Buton, mevcut manuel hatırlatmayı (60 dakika aralık sınırıyla) tetikler.
- **🕒 Son hatırlatma durumu:** butonun üstündeki satırda son hatırlatma denemesinin zamanı ve sonucu görünür (`—`, `✅ Başarılı`, `⚠️ Başarısız`).
- Başarısız hatırlatma denemeleri de kaydedilir (`son_hatirlatma_ts`, `son_hatirlatma_ok`, `son_hatirlatma_yer`, `son_hatirlatma_manuel`); otomatik hatırlatma aralığı son denemeye göre hesaplanır ve başarısız deneme sonsuz döngüde tekrarlanmaz. Eski kayıtlardaki `son_hatirlatma` alanı başarılı hatırlatma olarak okunmaya devam eder.
- Bu sürüm (`tur: duzeltme`) kanala otomatik duyuru göndermez.

## v2.86 - 2026-12-19
- **📣 Kanal duyurusu kuralı:** bot Telegram kanalına artık yalnızca **yeni özellik** sürümlerinde otomatik duyuru gönderiyor (`SURUM_DUYURU["tur"] == "ozellik"`). Hata düzeltmesi (`duzeltme`), bakım (`bakim`) ve genel (`genel`) sürümlerde otomatik paylaşım yapılmıyor; `duyuru.json` elle değiştirmeye gerek kalmıyor.
  - `duyuru_gonder(zorla=False)` tür `ozellik` değilse kanala hiçbir istek göndermez ve `duyuru.json`'ı değiştirmez; `duyuru_otomatik_baslat()` da bu türlerde arka plan görevini başlatmaz.
  - Bot sahibinin `🔧 Bot Yönetimi → 📣 Duyuruyu yenile` (zorla) butonu türden bağımsız çalışmaya devam eder.
  - Bu sürüm (`tur: genel`) kendisi de otomatik duyuru yapmaz.

## v2.85 - 2026-12-19
- **🛑 İptal edilen çekilişin kargo işlemleri de iptal ediliyor:** çekiliş iptal edilince (`iptal_onayla` / `iptal_kesin`) o çekilişe ait tüm kargo kayıtları `iptal` olarak işaretlenir; bekleyen kargo adımları, hatırlatmalar ve eski panel/bağlantılar durdurulur. Önceden `iptal_kesin` dalında kargo kayıtları iptal edilmediği için iptal edilen çekilişin kazananına "📦 Kargo bilgilerinizi hâlâ bekliyoruz" hatırlatması gidebiliyor, eski kargo DM bağlantısı ve butonları form açmaya devam ediyordu.
  - Kargo kayıtlarında `durum="iptal"`, `iptal_ts`, `iptal_neden` alanları tutulur; bekleyen firma/link/görsel girişleri ve kontrol adımları kapatılır.
  - Kaydı kalmamış (iptal edilmiş/silinmiş) çekilişlerin yetim kargo kayıtları periyodik süpürücüyle (`kargo_cekilis_iptal_tara`) otomatik iptal edilir; bu, geçmişte kalan yetim kayıtları da temizler.
  - İptal edilen çekilişte kazana kargo bilgisi sorulmaz, kargo hatırlatması/görsel kontrolü gönderilmez; eski DM bağlantısı veya buton kullanılırsa "🛑 Bu çekiliş iptal edildi; kargo bilgisi istenmiyor." / "🛑 Bu çekiliş iptal edildi; kargo işlemi yapılamaz." bilgisi verilir.
  - Geçerli (aktif veya sonuçlanmış) çekilişlerde kargo akışı ve hatırlatmaları değişmeden çalışmaya devam eder.

## v2.84 - 2026-12-18
- **🧹 Silme davranışı düzeltildi:** grupta yalnızca teslim onay mesajı ("✅ Kargo teslim kaydedildi.") kalıcı. Çekiliş seçimi için yazılan "📩 … DM'inize liste gönderildi." yönlendirmesi eskisi gibi 20 saniye sonra siliniyor; tekrar komut yönlendirmesi 30 saniye sonra siliniyor. Başka bir silme davranışı değişmedi.

## v2.83 - 2026-12-18
- **📢 Kargo teslimi grup mesajları kalıcı:** teslim kaydedilince grupta yazılan "✅ Kargo teslim kaydedildi." ve "📩 … DM'inize liste gönderildi." mesajları artık silinmiyor; diğer grup üyeleri de görüyor.
- **📩 Tekrar `/kargoteslim` kullanımı:** teslimi zaten kaydedilmiş bir mesaj veya çekiliş için komut tekrar kullanılırsa seçim paneli açılmıyor; bot komutu kullanana DM'den çekiliş adı, teslim zamanı ve kanıt bağlantısını içeren bilgi mesajı gönderiyor ("Aynı çekiliş için teslim tekrar kaydedilmez.").
- Grup üzerinden kullanıldığında gruba kısa bir yönlendirme yazılıyor ("📩 Bu çekilişin teslim bilgisi DM'inize gönderildi." / DM kapalıysa uyarı) ve bu mesaj otomatik olarak **30 saniye sonra** siliniyor; DM'de kullanımda gruba yönlendirme gönderilmiyor.
- Eşleşme; çekilişin bot mesajları (panel, sonuç, kazanan duyurusu), teslim kanıtı mesajı ve kanıt bağlantısı üzerinden yapılıyor; birden çok eşleşmede en son teslim alınıyor.

## v2.82 - 2026-12-18
- **🎯 Kargo teslimi artık doğru çekilişe kaydediliyor:** aynı sahibin birden çok çekilişi aynı gruplarda yayınlanmış olsa bile teslim, yanlış çekilişe işaretlenmiyor.
  - **Grup `/kargoteslim` akışı:** bot kanıt mesajını ve bağlantısını kaydeder, çekilişi başlatana DM'den **hangi çekiliş** olduğunu sorar. Listede kanıt mesajıyla ilişkili çekiliş (yanıtlanan bot mesajı: panel, sonuç, kazanan duyurusu) en üstte `📌` ile gösterilir.
  - Çekiliş seçilince onay paneli açılır; **kargo takip bilgisi gönderilmemişse** panel `⚠️ Kargo takip bilgilerini göndermediniz. Teslimi onaylıyor musunuz?` uyarısını ve `⚠️ Evet, Yine de Teslim Edildi` butonunu gösterir.
  - DM'den `📦 Kargo Teslim Ettim` akışında da takip bilgisi yoksa aynı uyarı ve onay butonu görünür.
  - Seçim yalnızca teslim edilebilecek çekilişleri listeler (onay bekleyen asıl kazanan yok, en az bir onaylı kazanan var, teslim/arşiv işaretli değil).
  - **Kazanan teslim fotoğrafı ipucu:** kazanan, teslim fotoğrafını grupta çekilişin bot mesajına yanıtla paylaşırsa sahibin `📋 Çekilişlerim` listesinde ve `/kargoteslim` seçim panelinde o çekiliş en üstte `📌` ile öne çıkar (7 gün).
  - Bekleyen seçim/onay 24 saat geçerli; bot yeniden başlasa bile kaybolmaz (`kargo_teslim_bekleyen.json`, `kanit_onerileri.json`).

## v2.81 - 2026-12-18
- **🎖 Yedek kazanan onayı teslimi engellemiyor:** asıl kazanan onaylandıktan sonra yedek (rezerv) kazanan onaylanmamış olsa bile kargo teslimi ve `✅ Çekilişi Tamamla` yapılabiliyor. Önceden yedek kazanan da "onay bekleyen" sayıldığı için `/kargoteslim` ve DM'deki `📦 Kargo Teslim Ettim` "Önce tüm kazananları onaylamalısınız" hatasıyla engelleniyordu.
  - Teslim ve tamamlama kapıları artık yalnızca onay bekleyen **asıl** kazanan (`asil`) veya hiç onaylı kazanan olmaması durumunda engelliyor; onaylı kazanan yoksa "Onaylanmış kazanan bulunmuyor." uyarısı veriliyor.
  - Çekiliş aşaması (`⏳ Onay Bekliyor`), bot durumu "Onay bekleyen" sayısı, günlük hatırlatma, çekiliş detayı ve sonuç paneli yedek kazananı onay bekleme saymıyor.
  - Yedek kazanan kalmış olsa da çekiliş detayında `✅ Çekilişi Tamamla` ve `📦 Kargo Teslim Ettim` butonları görünür; yedek kazanmayı onaylama butonu isteğe bağlı olarak durmaya devam eder.
  - Mevcut kayıtlar (asıl kazananı onaylanmış, yedeği bekleyen çekilişler) ek işlem gerektirmeden düzeltilir.

## v2.80 - 2026-12-18
- **📦 Kargo teslimi artık kanıtla kaydediliyor:** teslim işlemi yalnızca teslimi kanıtlayan mesajın bağlantısıyla tamamlanır; kanıt yoksa işlem yapılmaz ve yönlendirici uyarı verilir.
  - **DM akışı:** `📦 Kargo Teslim Ettim` → kanıt mesaj bağlantısını isteyen panel → bağlantı gelince onay paneli (`🔗 Kanıt: Mesaja git`, ön izleme kapalı) → `✅ Evet, Teslim Edildi`.
  - **Grup akışı:** teslimi kanıtlayan mesaja **yanıt** olarak `/kargoteslim` yazılır (veya `/kargoteslim <t.me bağlantısı>`). Başarıda kanıt mesajına ve komut mesajına ✅ tepkisi eklenir, komuta yanıt olarak "✅ Kargo teslim kaydedildi." gönderilir.
  - Forum konu bağlantıları (`t.me/c/<sohbet>/<konu>/<mesaj>`) desteklenir.
  - Kanıt bağlantısı veya sohbet/mesaj kimliği çekiliş kaydına yazılır; özet DM'inde ve arşivdeki çekiliş detayında `🔗 Kargo teslim kanıtı` olarak görünür.
  - `/kargoteslim` grupta artık DM yönlendirmesine takılmaz; DM'de yine çekilişler paneline yönlendirilir.
- **⏳ Onay önceliği:** onay bekleyen kazanan varken başka kazananın kargosu yola çıkmış olsa bile durum `Onay Bekliyor` görünür (`cekilis_asama()`).

## v2.79 — 2026-12-17
- **🏷 Çekiliş durumları gerçek aşamayı gösteriyor:** çekiliş listeleri artık tek tip "Sonuçlandı / Onay Bekliyor" yerine aşamayı yazar (`cekilis_asama()`):
  - `⏳ Onay Bekliyor` — kazanan henüz onaylanmadı.
  - `📦 Paket Hazırlanıyor` — kazanan onaylandı, kargo takip bilgisi verilmedi.
  - `🚚 Kargo Teslim Bekleniyor` — kargo takip bilgisi (tüm kazananlara) gönderildi.
  - `✅ Sonuçlandı` — kargo adımı yok ve çekiliş tamamlandı.
  - `📦 Kargo Teslim Edildi` — kargo teslim/arşiv işaretlendi.
- Aynı aşama bilgisi bot sahibinin çekiliş listesinde, `📋 Çekilişlerim` listesindeki işarette, çekiliş detayındaki durum satırında ve günlük hatırlatma mesajında kullanılır.
- `📊 Bot Durumu` ekranındaki "Onay bekleyen" sayısı artık yalnızca gerçekten onay bekleyenleri sayar.
- Çekiliş detayında "kazananları onaylayın" uyarısı yalnızca onay bekleyen kazanan varken gösterilir.

## v2.78 — 2026-12-17
- **🚚 Çekiliş detayında kargo takip linki:** kargoya verilen kazananın detay satırındaki `🚚 Kargoda` yazısı artık kargo takip linkine gömülüdür (`<a href="...">🚚 Kargoda</a>`); tıklanınca takip sayfası açılır.
- Çekiliş detay panelinde bağlantı ön izlemesi kapatıldı (`link_preview_options.is_disabled`); gömme grup ve kargo bağlantıları görünür kalır, ön izleme kartı çıkmaz.
- Takip linki kaydı olmayan kargo kayıtlarında satır eskisi gibi düz metin kalır.

## v2.77 — 2026-12-17
- **🏆 Kazananlar listesinde bağlantı ön izlemesi kapatıldı:** kişisel kazananlar listesindeki gömme `t.me` bağlantısı tıklanabilir kalır, ancak Telegram'ın otomatik bağlantı ön izlemesi artık çıkmaz (`link_preview_options.is_disabled`).
- `dm_panel()` ve `e_msg()` fonksiyonları `onizleme_kapali` parametresini destekler; böylece hem yeni gönderilen hem düzenlenen mesajda ön izleme kapatılabilir.
- Kapsam yalnızca kazananlar listesi: diğer panel ve mesajlarda ön izleme davranışı değişmedi.

## v2.76 — 2026-12-17
- **⏰ Tamamlanmayan çekiliş hatırlatması:** sonucu açıklanmış ama tamamlanmamış (kazanan onayı / kargo / arşiv adımı bitmemiş) çekilişler için sahibine günde **bir kez** DM hatırlatması gönderilir.
- Hatırlatma, çekilişin **başlatıldığı saatte** gider (bot o saatte kapalıysa aynı gün ilk fırsatta).
- Mesajda tek işlem butonu `📋 Detay`; kazanan onayı, kargo, yeniden kura ve iptal işlemleri mevcut çekiliş detay panelinden yapılır. En altta `⬅️ Geri`.
- Çekiliş tamamlanınca, arşivlenince veya iptal edilince hatırlatma kendiliğinden durur; günde en fazla 5 hatırlatma gönderilir.
- Çekiliş kaydına başlangıç zamanı (`baslangic`) eklendi; hatırlatma saati buradan hesaplanır.

## v2.75 — 2026-12-17
- **📦 Kargo adımı akışa bağlandı:** sihirbazdaki kargo bilgisi sorusu (Açık / Kapalı) önceden hiçbir butondan çağrılmıyordu, yani kullanıcıya sorulmuyordu. Artık katılım şartı adımından sonra geliyor.
- Yeni akış: **katılım şartı → 📦 kargo → 🚪 sonradan gelenler → özet**.
- `⬅️ Geri` butonları yeni sıraya göre düzenlendi: kargo → katılım şartı, sonradan gelenler → kargo, özet → sonradan gelenler.
- Kargo butonlarındaki gereksiz durum ifadesi sadeleştirildi.

## v2.74 — 2026-12-17
- **🚪 Sonradan gelenler kararı:** sihirbazda katılım şartı adımından sonra "Sonradan gelenler katılsın mı?" sorusu geliyor; `✅ Evet` (varsayılan) veya `🚫 Hayır` seçilir.
- **✅ Evet:** çekiliş başladıktan sonra gruba katılanlar normal katılımcılarla **aynı havuzda karışık** çekilir.
- **🚫 Hayır:** sonradan gelenler ayrı listede tutulur ve kurada en sonda değerlendirilir. Sıra: çekiliş anında grupta olanlar → katılım sorusunu yanıtlamayanlar → sonradan gelenler → daha önce kazananlar. Yeniden kurada da aynı sıra korunur.
- Sonradan gelenlerin sayısı **yalnızca çekiliş sahibinin ekranında** görünür (kurulum özeti, çekiliş detayı, sonuç DM'i); grup panelinde ekstra satır yoktur, katılımcı sayısı toplam olarak yazılır.
- Ayar yalnızca çekiliş başlatılırken sorulur; eski ve aktif kayıtlar "Evet" gibi davranır.

## v2.73 — 2026-12-16
- **🌱 Söz alanı dışarıya kapatıldı:** çekiliş mesajının altındaki söz satırına artık serbest metin yazılamıyor. Yalnızca botta kayıtlı ayet/hadis/özdeyişlerden seçim yapılabiliyor; düzenleme ekranına yazılan alakasız metin (örn. doğrulama uyarısı) reddediliyor ve kayıtlı söz aranıyor.
- Söz, kayıt oluşturulurken ve panel/sonuç metni hazırlanırken yeniden doğrulanıyor; liste dışı değer yazılmıyor (eski bozuk kayıtlar da temiz görünüyor).
- **🏆 Sonuçta kazanan etiketi:** sonuçlanan ana çekiliş mesajında ve sonuç mesajında kazanan/yedek adları profile tıklanabilir etiket (`tg://user`) olarak yazılıyor.
- Söz arama adımı ve öneri akışı değişmedi; öneriler yine bot sahibinin onayından geçiyor.

## v2.72 — 2026-12-15
- **Katılımın yapıldığı grup kaydediliyor:** bot artık her katılımcının hangi gruptan/kanaldan katıldığını saklıyor (`join_cid`). Çoklu gruba yayınlanan çekilişte kazananın kargo bildirimi doğru gruba gider.
- **Kargo çıkınca gruba haber:** kargo takip linki kazanana gönderildikten sonra bot, kazananın katıldığı grupta **çekiliş mesajını yanıtlayarak** `🚚 Kargo bilgilendirmesi` mesajı paylaşır: kazanan etiketi, kargo firması ve "Hediyeniz kargoya verilmiştir." satırı. Kişisel bilgi (adres/telefon) gruba yazılmaz.
- Grup/çekiliş mesajı bulunamazsa duyuru sessizce atlanır, hata log'a düşer; sahibe giden kargo bilgi DM'inde `📍 Gruba bildirim:` satırıyla sonuç (`✅ çekiliş mesajı yanıtlandı` / `⚠️ gönderilemedi`) bildirilir.
- Şart uyarısı DM'den gelip "✅ Üyeliği Kontrol Et" ile katılım tamamlanırsa da "Katıl"a basılan grup korunur.
- Kargo işlemleri panelinde farklı gruptan katılım varsa `📍 Katıldığı grup` satırı gösterilir.

## v2.71 — 2026-12-15
- **Çekiliş detayından kalıcı kargo erişimi:** `📋 Çekilişlerim → çekiliş` ekranında kazanan başına `📦 … · kargo işlemleri` butonu eklendi. Botun DM mesajları silinse de `📦 Hazırlanıyor`, `🚚 Kargoya Verildi`, `🔔 Hatırlat` butonları buradan açılıyor.
- Kargo işlemleri panelinde kazananın ad/adres/telefon özeti ve mevcut durumu görünüyor.

## v2.70 — 2026-12-15
- **Kazananın onayı beklenmeden kargo adımına geçiş:** “Bilgi görseli kazanana gönderildi” mesajında `⏭ Onayı bekleme · kargoya geç` butonu var; çekiliş detayında (`📋 Çekilişlerim → çekiliş`) kazanan başına `🚚 … · onayı bekleme` butonu bulunuyor. Kazanan mesajı görmese/yanıtlamasa da sahip `📦 Hazırlanıyor` / `🚚 Kargoya Verildi` adımına geçebiliyor.
- `⏭ Fotoğrafsız devam` mesajından sonra da kargo butonları geliyor (artık butonsuz kalmıyor).
- **Geç gelen yanıtlar kabul edilir:** kazanan kargo verilene kadar (`kargolandi`) “✅ Sorun yok / ⚠️ Sorun var” butonlarını kullanabilir; onaysız geçilmiş olsa bile yanıtı işlenir ve sahibe haber verilir.
- Kargo verildikten sonra gelen yanıtlar sessizce yutulmaz: onay “kargo verildikten sonra geldi” notuyla kaydedilir, sorun bildirimi “bu kazana kargo verilmişti” satırıyla sahibe iletilir.
- Onaysız geçildiğinde 24 saatlik hatırlatma gönderilmez; iptal/geçersiz kılınmış kayıtta kazanan butonları çalışmaz.

## v2.69 — 2026-12-15
- **Görsel kazanana doğrudan gitmiyor:** çekiliş sahibi ekran görüntüsünü gönderdiğinde bot önce aynı görseli ve metni **önizleme** olarak sahibe gösteriyor; `✅ Kazanana Gönder`, `🔄 Görseli Değiştir`, `✖️ Vazgeç` butonları çıkıyor. Onay verilmeden kazanana hiçbir şey iletilmiyor.
- Önizlemedeki caption, kazananın göreceği metinle **birebir aynı** (yanlış metin/kırpılmış açıklama riski yok).
- Çoklu kazananda görsel seçildikten sonra da önizleme adımı uygulanıyor.
- `✖️ Vazgeç` görseli siler, kaydı “görsel bekleniyor” durumuna döndürür; kargo akışı kaldığı yerden devam eder.

## v2.68 — 2026-12-15
- **Kargo görseli artık her yerden gönderilebilir:** `📋 Çekilişlerim → çekiliş` ekranında kazanan başına `📷 … · kargo görseli` butonu var; `📨 Kargo bilgisi geldi` mesajında da `📷 Kargo görselini gönder` butonu bulunuyor. Botun DM'i silinse/kaçsa bile adım kaybolmuyor.
- **Görsel her an kabul edilir:** çekiliş sahibi kargo kaydı `tamam` olduğu sürece (kargo verilmeden) ekran görüntüsünü istediği an gönderebilir; bot görseli otomatik kazanana iletir. Daha önce yalnızca belirli bir bekleme durumunda çalışıyordu.
- **Çoklu kazananda seçim:** birden fazla kazanana görsel gönderilecekse bot “🤔 Bu görsel hangi kazanana ait?” diye sorup seçtirir (görsel 1 saat saklanır).
- Kargo verilmiş kayda görsel gönderilirse sessizce yutulmaz: “📦 Bu kazanana kargo verildi; ekran görüntüsüne gerek yok.” bilgisi verilir.
- `⏭ Fotoğrafsız devam` artık yalnızca bilgiler tamamlandıktan sonra kullanılabilir.

## v2.67 — 2026-12-15
- **Kargoya vermeden kazanana kontrol ettirme:** kazanan kargo bilgilerini kaydedince, ~1 dakika sonra sahibe DM'den "📷 Kargo sitesine girdiğin bilgilerin ekran görüntüsünü gönder" isteği gidiyor.
- Sahip görseli gönderince kazanan şunu görüyor: görsel + **"🔍 Bilgilerde sorun var mı?"** → `✅ Sorun yok` / `⚠️ Sorun var`.
- **Sorun yok:** sahibe "✅ Kazanan bilgileri onayladı" DM'i + `📦 Hazırlanıyor` / `🚚 Kargoya Verildi` butonları.
- **Sorun var:** kazanan sorunu yazar ve/veya fotoğraf ekler (ikisi de opsiyonel; hiçbir şey yazmadan gönderirse "bir şey yazmadan mı gönderelim?" onayı istenir). Mesaj sahibe fotoğraflı DM olarak gider, sahip düzeltip yeni görsel gönderince döngü tekrarlanır.
- Adım **opsiyonel**: `⏭ Fotoğrafsız devam` ile atlanabilir. Kazanan 24 saat yanıt vermezse bir kez hatırlatma yapılır.
- Çoklu kazananda her kazanan kendi görselini onaylar.
- **Veri kaybı düzeltmesi:** sonuçlanan çekiliş kayıtları arka plan iş parçacıkları yüzünden ezilebiliyordu; dosya güncellemeleri artık kilit altında taze kopya üzerinden yapılıyor.

## v2.66 — 2026-12-14
- **Kargo adımı kurulumdan kalktı:** çekiliş oluşturma sihirbazında artık "kargo bilgisi toplansın mı?" adımı yok. Karar çekiliş bitince veriliyor.
- **Bitişte DM sorusu:** çekiliş süresi dolunca veya elle bitirilince sahibe DM'den "📦 Kazananın kargo bilgisi alınsın mı?" sorusu gidiyor (`📦 Evet, bilgileri topla` / `➖ Hayır, gerek yok`).
- **Evet derse:** onaylanan kazanana kargo formu otomatik gönderilir. Sahip karar vermeden onaylanan kazananlar bekletilir; "Evet" denince form onlara da gider.
- **Kopyalanabilir bilgiler:** sahibe giden özette ad soyad, adres ve telefon `<code>` biçiminde geliyor; Telegram'da tek dokunuşla kopyalanabiliyor.
- Sahibe DM ulaşamazsa soru kaydı kilitlenmiyor (kargo akışı beklemede kalmıyor).

## v2.65 — 2026-12-14
- **Kargo formu gönderildiğinde sahibe bilgi:** kazanan onaylanınca kargo bilgi formu kazanana DM'den gittiğinde çekiliş sahibine de "📨 Kazanana kargo bilgi formu gönderildi" mesajı gider (kazanan + çekiliş bilgisiyle).
- Önceden bu bilgi yalnızca kazanana ulaşılamadığında gönderiliyordu; artık DM açıkken de geliyor.
- Kazanan bilgileri tamamlayıp **✅ Kaydet**'e basınca sahibe giden "📦 Kargo bilgisi geldi" özeti değişmedi.

## v2.64 — 2026-12-14
- **Sonuç mesajı sadeleşti:** "Onay butonlarını sadece çekilişi başlatan kişi kullanabilir" ve "Kazanan onayı ... yapılır" gibi gereksiz bilgi satırları kaldırıldı. Mesajda kazananlar, yedekler, toplam katılımcı ve (varsa) sponsor kalıyor.
- **Çift sonuç mesajı engellendi:** süre dolumu ile "⏹ Çekilişi Bitir" aynı ana denk gelirse çekiliş bir kez sonuçlandırılıyor; aynı gruba iki kez sonuç mesajı gitmiyor.
- Onay butonları değişmedi: gruptaki sonuç mesajında ve DM panelinde çalışmaya devam ediyor.

## v2.63 — 2026-12-14
- **Sonuçlanınca sahibe DM paneli:** süre dolduğunda veya "⏹ Bitir" ile sonuçlandırıldığında çekilişi başlatan kişiye DM'den özet panel gider (çekiliş adı, grup, kazananlar).
- **DM'den kazanan onayı:** panelde `🏆 Asıl Kazananı Onayla` / `🎖️ Yedek Kazananı Onayla` butonları var; gruptaki sonuç mesajı butonları da çalışmaya devam eder.
- **✅ Çekilişi Tamamla butonu:** onaylanacak kazanan kalmadıysa tek dokunuşla çekiliş kapatılır.
- **🔄 Yeniden kuradan sonra** da aynı DM paneli gönderilir.
- Onay/tamamla butonları yalnızca DM'de ve yalnızca çekiliş sahibi için çalışır; gruptan basılırsa reddedilir.
- "Sonuç Mesajına Git" bağlantısı panelle birlikte gelir.

## v2.62 — 2026-12-13
- **Çoklu grupta katılım sorusu yalnızca tıklanan gruba gidiyor:** çekiliş birden fazla grupta yayınlansa da kişi hangi grupta **🎁 Katıl** butonuna bastıysa soru orada soruluyor; ana gruba (veya diğer gruplara) taşınmıyor.
- **DM önceliği korunuyor:** özel mesaj gönderilebiliyorsa soru her zaman DM'den gider; yalnızca DM kapalıysa gruba düşer.
- **Katılım şartı uyarısı da aynı grupta:** üyelik uyarısı tıklanan gruba gönderilir ve silinirken de o sohbetten silinir (önceden ana grup hedefleniyordu).
- **"DM'de Yanıtla" bağlantısı çoklu grupta düzeltildi:** yan gruptaki bağlantı artık çekiliş kaydını doğru çözüyor (önceden "bağlantı geçersiz" diyebiliyordu).
- Başarılı katılım bildirimi de kişinin tıkladığı grupta kalıyor.

## v2.61 — 2026-12-13
- **Tekrar "🎁 Katıl" basınca soru mesajı birikmiyor:** aynı kişi katıl butonuna üst üste bastığında gruptaki **önceki katılım sorusu süre beklenmeden silinir**, yalnızca son mesaj kalır.
- Gruptaki katılım sorusu artık kişi başına kayıtta tutuluyor (`soru_grup_mesajlari`); mesaj yanıtlanınca veya 180 sn dolunca kendiliğinden siliniyor, çekiliş bitince bekleyen sorular topluca kaldırılıyor.
- Silinen mesaj için ikinci kez silme isteği atılmıyor (log gürültüsü ve gereksiz API çağrısı yok).
- Aynı davranış DM'deki soru ve "DM'den yanıtla" bilgi mesajı için zaten vardı; artık gruptaki soru için de geçerli.

## v2.60 — 2026-12-13
- Biten çekiliş paneli artık `🛑 Bu çekiliş sona erdi.` yerine **`🎉 Bu çekiliş sonuçlandı.`** yazıyor (sonuçlanan, kazananı onaylanan ve yeniden kura çekilen çekilişlerde).
- Katılım şartı bilgilendirmesi de aynı ifadeyle güncellendi: `ℹ️ Çekiliş sonuçlandı; üyelik şartı kontrolü kapatıldı.` (TR/EN çevirisi dahil).
- Sadece metin değişikliği; ekran/düğme düzeni aynı kaldı.

## v2.59 — 2026-12-13
- **Kazanan botu başlatmadıysa grup üzerinden yönlendirme:** DM gönderilemediğinde bot kazananı grupta etiketler, "DM'de başlatmadınız" açıklamasını yazar ve **📨 Bilgilerimi Gönder** butonuyla doğrudan botun DM'ine yönlendirir (link `?start=<token>` ile kişiye özel).
- **Sahibe canlı takip DM'i:** "⚠️ Kazanana DM'den ulaşılamadı, gruba yönlendirdim" (👥 Gruba Git butonlu) → kazanan butona basınca "✅ Kazanan bota özelden başladı" → bilgiler gelince mevcut "kargo bilgisi geldi" DM'i. Tekrar `/start` yazarsa ikinci bildirim gitmez.
- **Çekiliş detay panelinde kargo durumu:** kazanan başına tek satır (`⏳ Bilgi bekleniyor`, `📨 DM'de başladı`, `⚠️ DM kapalı, gruba yönlendirildi`, `✍️ Bilgi giriliyor (2/4)`, `✅ Bilgiler alındı`, `📦 Hazırlanıyor`, `🚚 Kargoda`).
- Kargo kaydına `dm_acik_basladi`, `gruba_yonlendirildi`, `grup_mid`, `dm_basladi` alanları eklendi; grup mesajının linki buton olarak veriliyor.
- Sürüm duyurusu görseli gerçek ekran görüntülerinden üretildi (`assets/duyuru/v2.59.jpg`, gruptaki mesaj + sahibe giden DM).

## v2.58 — 2026-12-13
- **Kargo bildirimi tamamlandı:** Kazanana kargo mesajı gittiğinde çekilişi düzenleyene giden DM'de çekiliş (tıklanabilir), kazanan, mesaj özeti, kargo firması/linki ve iletim yeri (DM / grup) yer alıyor. Bağlantı önizlemesi kapatıldı: DM kısa ve tek ekranda okunuyor.
- Kazanan adı zaten `@kullanıcıadı` ise parantez içinde ikinci kez yazılmıyor (`@skull_8 (@skull_8)` → `@skull_8`).
- Sürüm duyurusu görseli gerçek DM ekran görüntüsünden üretildi (`assets/duyuru/v2.58.jpg`).

## v2.57 — 2026-12-13
- **Düzeltme — kargo akışı grup yedeğinde çöküyordu:** `kargo_akis_baslat`, `_kargo_kazanan_mesaj` ve `_kargo_hatirlatma_gonder` içinde çağrılan `kullanici_etiket()` hiç tanımlanmamıştı (v2.32'den beri). Kazananın DM'i kapalıysa grup mesajı `NameError` ile düşüyor, kargo bilgi isteği hiç gönderilmiyordu. Fonksiyon eklendi: `@kullanıcıadı → ad → ID` tıklanabilir etiket.
- Kargo hatırlatmalarının grup yedeği de aynı düzeltmeden yararlanıyor.

## v2.56 — 2026-12-13
- **Kargo mesajı bildirimi:** Kazanana “hazırlanıyor” veya “kargoya verildi” mesajı gönderildiğinde çekilişi düzenleyene de özet DM gider: çekiliş, kazanan, kargo firması/linki ve iletim yeri (DM / grup). Mesaj iletilemezse (DM kapalı, grup hatası) uyarı DM'i gelir.
- **Hız:** Telegram API bağlantıları artık yeniden kullanılıyor (küçük bağlantı havuzu). Router'da her istek yeni TLS bağlantısı kuruyordu; istek başına ~700 ms yerine ~80 ms. Sihirbaz adımları ve sohbet listeleri belirgin şekilde hızlandı.
- Grup adları `gruplar.json` önbelleğinden okunuyor; aynı sohbet için tekrar `getChat` çağrılmıyor.
- Dil dosyası (`dil.json`) mtime kontrollü önbelleğe alındı; her mesajda diskten okunmuyor.

## v2.55 — 2026-12-13
- **Söz önerisinde “Öneren” satırı tıklanabilir oldu:** ID yerine `@kullanıcıadı` gösteriliyor ve profile bağlantı veriyor (`tg://user?id=...`).
- Kullanıcı adı yoksa adı, o da yoksa ID'si yazılır; her durumda bağlantı çalışır.
- Öneri kaydında `uname` ve `isim` alanları saklanıyor (ileride panel/duyuru için).
- EN çeviri anahtarı yeni biçime uyarlandı.

## v2.54 — 2026-12-12
- **Katılım sorusu emojisi değişti:** 🎚 (mikser sürgüsü) yerine ❓ kullanılıyor. Emoji küçük boyutta haç/artı gibi görünüyordu.
- Kapsam: soru mesajı başlığı (`soru_metni`), sihirbazın “Katılım sorusu eklemek ister misiniz?” ve “Katılım sorusu:” panelleri, `Aktif Çekilişlerim` listesindeki `Soru:` satırı ve EN çevirileri.
- Soru metni, seçenekler ve katılım akışı değişmedi.

## v2.53 — 2026-12-12
- **Grup mesajı sadeleşti:** Çekiliş panelinden `🎚 Katılım Sorusu: ...` satırı ve `⬇️ Katılmak için butona bas!` satırı kaldırıldı. Soru davranışı değişmedi: katılımcıya `🎁 Katıl` sonrası DM'den, DM kapalıysa grupta geçici mesajla sorulmaya devam ediyor.
- Sihirbaz önizlemesinde bilgi notu: `❓ Katılım sorusu, katılırken ayrıca sorulacak.`
- Kullanılmayan iki çeviri anahtarı temizlendi.

## v2.52 — 2026-12-12
- **Sohbet listelerinde kanal/grup ayrımı:** Buton etiketlerinde kanallar **📣**, gruplar **👥** emojisiyle gösterilir. Hedef seçimi, `👥 Gruplarım`, şart ekleme ve sonradan grup ekleme listelerinde geçerli.
- Yeni `sohbet_emoji()` / `sohbet_turu()` yardımcıları: sohbet türü `gruplar_db` içinde `tur` alanında önbelleklenir; `grup_kaydet()` türü de kaydeder, gelen mesajlardan (chat.type) otomatik doldurulur.
- Hedef seçimi panelinde kısa açıklama satırı: `📣 kanal, 👥 grup demektir.`

## v2.51 — 2026-12-11
- **Acil düzeltme — açılışta çökme:** v2.50'de yeni fonksiyonlar eklenirken `last_id, c_data = 0, v_yukle(DATA_FILE)` satırı yanlışlıkla silinmişti; bot açılışta `NameError: name 'c_data' is not defined` ile duruyordu. Satır geri eklendi.
- Test paketine regresyon denetimi eklendi: tam kaynakta modül düzeyinde `c_data` ataması ve iki iptal dalında da temizlik bildirimi aranıyor.

## v2.50 — 2026-12-11
- **İptal sonrası temizlik butonu:** Çekiliş iptal edilince DM'e `🗑 Bu çekilişin mesajlarını sil` butonu gelir. Butona basınca o çekilişin grup(lar)daki panel, sonuç ve kazanan duyurusu mesajları silinir; DM'de `✅ Silinen / ⚠️ Silinemeyen` sayısı raporlanır. Kayıt `iptal_temizlik.json` içinde 7 gün tutulur, `itemp:` butonu yalnızca çekilişi iptal edene çalışır.
- **Sonradan grup/kanal ekleme:** Başlamış çekilişe DM'den sonradan grup eklenebiliyor (`📋 Çekilişlerim → çekiliş → ➕ Grup Ekle`). Panel seçilen sohbette de yayınlanır; katılımcı havuzu ve bitiş süresi değişmez. Listede yalnızca botun **yönetici** olduğu ve yetkinizin bulunduğu sohbetler görünür; fotoğraflı çekilişlerde `copyMessage` kullanılır.
- **Gömme bağlantı düzeltmesi:** Kullanıcının gönderdiği mesajdaki satır içi bağlantı/kalın/eğik biçimler artık `entities` üzerinden HTML'e çevriliyor; çekiliş mesajı linki kaybetmiyor. `/cekilis` ile yanıtlanan mesajda da `caption_entities` korunuyor.
- Yeni yardımcılar: `cekilis_panel_yayinla()`, `cekilis_grup_ekle_panel()`, `cekilis_grup_ekle_uygula()`, `iptal_temizlik_hazirla()`, `iptal_temizlik_sil()`, `iptal_bildirim_gonder()`.

## v2.49 — 2026-12-11
- **Düzeltme — restart'ta takılı kalan grup uyarısı:** Şart uyarısını silmek için açılan `time.sleep(60)` thread'i deploy/restart ile birlikte ölüyordu; mesaj grupta kalıyordu. Silme kaydı artık `veri.json` içinde (`sart_bildirimleri: {uid: {mid, ts, cid}}`) tutuluyor.
- Yeni `sart_supurucu()` thread'i bot açılışında bir kez, sonra her 10 sn'de bir süresi geçmiş uyarıları siler. Böylece deploy sırasında gönderilen uyarı en geç ~70 sn içinde silinir; açılışta eski (düz mid) artıklar da temizlenir.
- `sart_bildirim_gecikmeli_sil()` kaldırıldı; hem gönderim hem "Üyeliği Kontrol Et" yolunda tek `sart_bildirim_ekle()` kuyruğu kullanılıyor.

## v2.48 — 2026-12-11
- **Grup çekiliş mesajı sadeleşti:** `🔒 Katılım şartı: ...` satırı artık mesajda yazılmıyor. Şart sağlanmazsa kişiye öncelikle **DM'den butonlu uyarı** gider (`➕ Kanal` + `✅ Üyeliği Kontrol Et`); DM kapalıysa grupta etiketli uyarı 1 dk görünür. Şart sağlanmışsa katılım normal işler.
- `🎯 Katılım Hedefi: 0/25 kişi (son 25 kişi)` → `🎯 Katılım Hedefi: 0/25 kişi` (parantezli kısım kaldırıldı).
- Katılım hedefi belirlenmiş çekilişlerde `👥 Katılımcı: N kişi` satırı yazılmıyor (sayı hedef satırında). Hedefsiz çekilişlerde katılımcı satırı eskisi gibi duruyor.

## v2.47 — 2026-12-11
- **Çoklu grup detayı:** Çekiliş birden fazla grupta yayınlandıysa `📋 Çekilişlerim → çekiliş` ekranında artık tek `🔗 Gruba Git` butonu yok; grup adları **gömme (satır içi) bağlantı** olarak listeleniyor. Her ad, o gruptaki çekiliş/sonuç mesajını açar.
- Bağlantı alınamazsa (özel grup, bot erişimi yok) ad düz metin olarak gösterilir.
- Tek grupta yayınlanan çekilişlerde görünüm ve `🔗 Gruba Git` butonu aynı kaldı.
- Yeni yardımcı: `cekilis_grup_linkleri()` — sohbet adı + mesaj bağlantısı üretir; `result_msgs` / `msgs` / `result_msg_id` sırasıyla dener.

## v2.46 — 2026-12-11
- **DM'de tek geri butonu:** Tüm DM panellerinde en alttaki buton artık her zaman `⬅️ Geri`. `⬅️ Ana Menü`, `⬅️ Menü`, `⬅️ Çekilişlerim`, `⬅️ Gruplarım`, `⬅️ Devam et`, `❌ Vazgeç`, `❌ Hayır, geri dön` gibi farklı adlar kaldırıldı (hedef ekran aynı kaldı).
- Onay ekranlarında (bitir / yeniden kura / kargo teslimi / iptal) işlem butonu üstte kalıyor, en alta ayrıca `⬅️ Geri` satırı eklendi.
- Çekiliş önizlemesinde `⬅️ Geri` tek başına en alt satıra taşındı; "Gruba Gönder" ve "İptal" butonları üstte.
- Ana menüde geri butonu yok (kök ekran); gruptaki butonlar değişmedi.

## v2.45 — 2026-12-11
- **Şart menüsünde filtre:** `🔒 Katılım şartı` adımında artık yalnızca **botun yönetici olduğu** kanal/gruplar buton olarak listelenir. Yönetici olmadığı sohbetler seçilemiyordu, o yüzden hiç gösterilmiyor; panelde kaç sohbetin gizlendiği `🚫` satırıyla yazıyor.
- Yönetici durumu 10 dakika önbelleklenir (`ADMIN_CACHE`), panel her açılışta aynı sohbetler için tekrar API çağrısı yapmaz; en fazla 20 sohbet sorgulanır.
- `✍️ Elle gir (@kullanıcıadı / ID)` akışı ve "bot yönetici değilse şart eklenmez" kuralı aynı kaldı.

## v2.44 — 2026-12-11
- **Disk bekçisi:** router'da boş alan 10 MB'ın altına düşünce bot sahibine günde en fazla bir kez DM gönderir; boş alan `🔧 Bot Yönetimi` panelinde `💾` satırı olarak görünür. Amaç: kalıcı alan dolup cihazın RAM üzerinden (fabrika ayarındaymış gibi) açılmasını önceden haber vermek.
- **Log devri:** `hata.log` 1 MB'ı geçince `hata.log.1`'e devredilir; log sürekli büyüyüp disk doldurmaz.
- **Otomatik temizlik:** açılışta eski `cekilis.py.bak-*` dosyalarından yalnızca en yeni 3'ü bırakılır.
- Deploy (`araclar/deploy.ps1`) yedeği PC'ye indirir, router'da 3 yedek kalır; boş alan 5 MB altındaysa yükleme yapılmaz.

## v2.43 — 2026-12-10
- **Katılım şartı listeden seçiliyor:** `➕ Kanal/Grup Ekle` artık önce botun gördüğü ve sizin kayıtlı olduğunuz kanal/grupları buton olarak listeliyor; tek dokunuşla şart ekleniyor. `✍️ Elle gir` ile @kullanıcıadı / ID girişi de duruyor.
- **Yönetici şartı netleştirildi:** üyelik sorgusu yalnızca bot yöneticiyken garanti edildiği için metinler "yönetici olmalı, üye olması yetmez" diyor.
- Sihirbazda liste panelindeyken elle yazılan bilgi de kabul ediliyor.

## v2.42 — 2026-12-10
- **Duyuru artık yenilenebiliyor:** `🔧 Bot Yönetimi → 📣 Duyuruyu yenile (sil+gönder)` yeni gönderi başarıyla gittikten sonra eski kanal postunu siler ve görsel adresine cache-buster ekler; GitHub raw'daki görsel güncellendiğinde önbelleğe takılmaz.
- **Gerçek ekran görüntüsü hattı:** `araclar/dm_ss.py` (Playwright + Telegram Web) bot DM'ini gerçek istemcide açıp yakalar; oturum depo dışında tutulur.
- `araclar/duyuru_birlestir.py` çizilmiş "önce" paneli ile gerçek SS'i tek 1200x630 görselde birleştirir.
- Görselde buton etiketlerindeki emoji kutucuk olarak çiziliyordu; artık temizleniyor.

## v2.41 — 2026-12-10
- **Duyuru görselleri artık değişikliği gösteriyor:** görsel, `SURUM_DUYURU["gorsel"]` içindeki `once` / `sonra` panellerinden çiziliyor; eklenen veya düzeltilen arayüz birebir görünüyor. Eklenen buton yeşil, kaldırılan/eski buton kırmızı çerçeveleniyor, değişen cümle renkleniyor.
- Tanım yoksa sürüme özel metin kartı üretilmeye devam ediyor; stok veya alakasız görsel kullanılmıyor.
- `araclar/duyuru_gorsel_dogrula.py` önce/sonra kartını da doğruluyor (panel taşması, buton satırı sınırı).

## v2.40 — 2026-12-09
- **Söz adımı "Atla" metni düzeltildi:** "Atla derseniz eski rastgele söz sırası kullanılır." cümlesi "Atlarsanız rastgele söz eklenir." olarak değiştirildi (TR/EN).

## v2.39 — 2026-12-09
- **Kanal duyurusu referans metne uyarlandı:** duyuru artık `🚀 Yeni sürüm` satırı, kısa başlık, tek cümle özet, yalnızca gerekli kısa maddeler ve gömme sürüm notları bağlantısından oluşuyor.
- Madde sayısı iş sayısına göre değişiyor; ayrıntılar sürüm notlarında kalıyor, başlık tekrarı ve kapanış satırı yok.
- `araclar/duyuru_gorsel_dogrula.py` artık sürümü ve kart içeriğini `SURUM` / `SURUM_DUYURU` sabitlerinden okuyor; elle sürüm güncellemesi gerekmiyor.

## v2.38 — 2026-12-09
- **Kanal duyuruları kısaldı:** duyuru artık `🚀 Yeni sürüm`, tek satır başlık, kısa özet, en fazla birkaç madde ve gömme sürüm notları bağlantısından oluşuyor; boş satır, alt bilgi ve gereksiz uzun metin yok.
- **`📦 Sürüm Notları` butonu kaldırıldı:** sürüm notlarına mesaj içindeki gömme bağlantıdan gidiliyor.
- **Her sürüme özel kapak görseli:** duyuru görseli artık `assets/duyuru/v<surum>.jpg`; sürümün başlığını, özetini ve maddelerini taşıyan 1200x630 kart otomatik üretiliyor (`araclar/duyuru_gorsel.py`). Aynı görsel tekrar kullanılmıyor.
- Görsel üretilemezse duyuru metin olarak gönderilmeye devam ediyor.

## v2.37 — 2026-12-09
- **"Hedeflere dön" butonu düzeltildi:** çekiliş sihirbazında ikinci grup/kanal eklerken butona basıldığında hiçbir tepki vermiyordu; `wiz:hedef` callback'i işlenmiyordu, artık seçilen hedef listesine geri dönüyor.
- Elle grup/kanal girişi ekleme modunda (`grup_manuel_ekle`) hata olursa doğru ekrana (hedef listesi) dönülüyor; daha önce ana menüye atıyordu.
- Çoklu grup/kanal seçiminde ikinci hedef ekleme akışı düzeltildi.
- Tüm sihirbaz callback'leri handler eşleşmesi açısından tarandı; başka ölü buton bulunmadı.

## v2.36 — 2026-12-09
- **İngilizce arayüz tam çevrildi:** dil seçimi artık yalnızca butonları değil menüleri, sihirbaz adımlarını, panelleri, grup mesajlarını, hata ve uyarı metinlerini de kapsıyor.
- Karışık dil sorunu giderildi: Türkçe seçiliyken arayüz tamamen Türkçe, İngilizce seçiliyken tamamen İngilizce.
- Süre gösterimleri (g/s/dk/sn → d/h/m/s) ve kişi sayıları seçilen dile göre yazılıyor.
- Kargo, iptal, yeniden kura, bakım ve bildirim panelleri de çevrildi.

## v2.35 — 2026-12-06
- **Telegram dışı bağlantı uyarısı:** manuel kazanan eklerken `t.me` mesaj bağlantısı olmayan bir adres gönderilirse bot "Bu bir Telegram mesaj bağlantısı değil" uyarısı verir.
- `✅ Yine de Ekle` ile harici bağlantı da kaydedilebilir; `⏭️ Atla` ile geçilir.
- Geçerli `t.me` bağlantısı doğrudan kaydedilir ve çekiliş adı otomatik bulunur.

## v2.34 — 2026-12-06
- **Manuel kazanan eklemede isteğe bağlı bağlantı:** `@kullanıcıadı` yazarak eklenen kazanana kazanan mesajı bağlantısı sorulur; `⏭️ Atla` ile geçilebilir.
- Geçersiz bağlantıda uyarı verilir ve akış devam eder; bağlantıdan çekiliş adı otomatik bulunur.
- Katılımcılardan seçilerek eklenen kişide bağlantı, seçilen çekilişten otomatik gelir.

## v2.33 — 2026-12-06
- **Kişisel kazananlar listesinde çekiliş bağlantısı:** her kazananın yanında kazandığı çekilişin adı tıklanabilir bağlantı olarak görünür.
- Bağlantı, kazanan onaylandığı anda kaydedilir; eski düz metin kayıtlar bozulmadan çalışmaya devam eder.
- Elle eklenen kişiler bağlantısız kaydedilir; DM `/kazananlarim` çıktısı da aynı biçimi kullanır.

## v2.32 — 2026-12-05
- **Kargo bilgisi toplama (isteğe bağlı):** çekiliş kurulumuna `📦 Kargo bilgisi topla` adımı eklendi (Açık/Kapalı).
- **Kazanan onayı sonrası otomatik akış:** kazanan onaylanınca bot kazandan ad soyad, açık adres, telefon ve isteğe bağlı not ister.
- **DM öncelikli:** DM açıksa sorular doğrudan DM'den sorulur; DM kapalıysa grupta yalnız kazanana ait butonla bota yönlendirilir.
- **Çoklu kazanan:** tek onayda aynı türdeki tüm kazananlar onaylanır; mesajlar arası rastgele bekleme (5/10/15/30/45 sn) uygulanır.
- **Organizatör paneli (DM):** her kazanan için ayrı özet + `📦 Hazırlanıyor`, `🚚 Kargoya Verildi`, `🔔 Hatırlat`, `⏱ Hatırlatma aralığı` butonları.
- **Kargoya verildi:** firma adı + takip linki (zorunlu) + isteğe bağlı barkod görseli; kazanana tek tıklanabilir gömme link gider. Aynı mesaj tekrar gönderilmez.
- **Hatırlatma:** varsayılan 2 saat, çekilişe özel ayarlanabilir. 1. hatırlatma DM (gerekirse grup), 2. hatırlatma DM+grup, sonrası DM (gerekirse grup). Kazanan cevap verince durur; manuel hatırlatma 60 dk sınırı.
- **Yeniden kura / teslim:** yeniden kurada eski kazananın kargo akışı geçersiz olur; `📦 Kargo Teslim Ettim` sonrası kargo bilgileri silinir.
- Veriler router'da `kargo.json` içinde tutulur; grupta gösterilmez, depoya girmez.

## v2.31 — 2026-12-03
- **Kanal duyurusunda sürüm notları bağlantısı:** duyuruya o sürümün GitHub sayfasına giden gömme bağlantı ve `📦 Sürüm Notları` butonu eklendi.
- Her deploy'da `vX.YY` etiketiyle GitHub Release otomatik oluşturulur (`araclar/deploy.ps1`); duyuru linki her zaman geçerli bir sayfaya gider.
- Release notları `CHANGELOG.md` ilgili sürüm bölümünden üretilir.

## v2.30 — 2026-12-02
- **Kanala otomatik sürüm duyurusu:** bot açılışında yeni sürümü bir kez, `🔧 Bot Yönetimi → 📣 Sürüm duyurusu gönder` ile elle tekrar gönderir.
- Duyuru: görsel + özellik başlığı + kısa maddeler + `🤖 Botu Aç` butonu; Telegram kanalı `@cekilisbotu` (kanal `DATA_DIR/duyuru_kanal.txt` ile değiştirilebilir).
- Aynı sürüm iki kez gönderilmez; gönderim başarısız olursa bot sahiplerine DM ile sebep bildirilir.
- Duyuru durumu `duyuru.json` dosyasında tutulur.

## v2.29 — 2026-12-02
- **DM'den çekiliş bildirimleri eklendi:** ana menüde `🔔 Bildirimler` butonu; abonelik aç/kapat.
- Bildirim açıkken yeni çekiliş başlatıldığında abonelere DM'den duyuru gider (ad, kazanan sayısı, bitiş, sponsor, `🔗 Çekilişe Git`).
- Belirleyen kişi kendi çekilişi için bildirim almaz; engelleyen (botu bloklayan) kullanıcılar listeden otomatik düşer.
- Duyuru arka planda ve yavaşlatılmış gönderimle yapılır; ana döngü bloklanmaz.
- Tercih `bildirim.json` dosyasında saklanır; TR/EN çevirileri eklendi.
- Önizleme görseli ve README güncellendi.

## v2.28 — 2026-12-02
- Söz/ayet arama ekranındaki örnekler artık **botta gerçekten kayıtlı** sözlerden üretiliyor (`soz_ornekler` / `soz_ornek_metni` / `soz_ara_panel_metni`).
- Kayıtta olmayan örnek (ör. `bakara 255`) kaldırıldı; örnekler her zaman aramada eşleşen kaynaklardan seçilir.
- Aynı düzeltme aktif çekiliş düzenlemesindeki söz alanına da uygulandı.
- "Yazarak ara" butonundaki örnek `Nisâ 34` olarak düzeltildi (kayıtlı).

## v2.27 — 2026-12-01
- Aktif çekilişe **`✏️ Düzenle`** butonu eklendi; düzenleme DM'den butonlarla yapılır.
- Düzenlenebilir alanlar: bitiş süresi (+30 dk / +1 saat / +3 saat / +1 gün / +7 gün veya tarih), asıl kazanan, yedek kazanan, katılım hedefi, söz/ayet ve sponsor.
- Değişiklik her gruptaki çekiliş panelini anında günceller.
- Sadece çekilişi başlatan kişi düzenleyebilir; katılım hedefi mevcut katılımcı sayısının altına düşürülemez, asıl+yedek hedefi aşamaz.
- GitHub deposuna DM arayüzü önizleme görseli eklendi (`assets/arayuz-onizleme.jpg`).

## v2.26 — 2026-12-01
- Söz/ayet/hadis/özdeyiş seçim menüsü sayfalandı: sayfa başına 10 kayıt, `⬅️ Önceki` / `Sonraki ➡️` butonlarıyla geçiş.
- Menüde `Sayfa 1/3 • Toplam 25 kayıt` bilgisi gösteriliyor; tek sayfada gezinme satırı gizli.
- Sayfadaki seçim, tüm listedeki gerçek kaydı seçiyor; sayfa taşması son sayfaya sabitleniyor.
- Yeni buton ve sayfa metinleri TR/EN çeviri katmanına eklendi.

## v2.25 — 2026-12-01
- Söz/ayet arama adımındaki `⬅️ Geri` butonu düzeltildi; `wiz:soz` callback'i için eksik yönlendirme eklendi.
- Aynı düzeltme kategori listesindeki "Söz seçimine dön" ve onay ekranındaki "Hayır, geri dön" butonlarını da kapsıyor.

## v2.24 — 2026-11-30
- DM ana menüsünün en üstüne 🇹🇷 Türkçe / 🇬🇧 English dil seçici eklendi; tercih kullanıcı bazında saklanıyor.
- Görünür mesajlar ve butonlar merkezi çeviri katmanıyla İngilizce'ye çevriliyor.
- Menünün en altına 💬 Telegram bağlantı butonu eklendi.
- GitHub sayfası: üstte dil seçici, altta Telegram butonu, sade kurulum ve ölçülü emoji kullanımı.

## v2.23 — 2026-11-29
- Bot token'ı kaynak koddan kaldırıldı; `TELEGRAM_BOT_TOKEN` ortam değişkeninden veya `bot_token.txt` dosyasından okunuyor.
- Bot sahibi Telegram ID'si sabit kod olmaktan çıkıp `sahipler.json` yapılandırmasına taşındı.
- Açık kaynak yayını için temiz kaynak hâle getirildi.

## v2.22 — 2026-11-29
- Kanal çekilişleri ve tek çekilişi birden fazla grup/kanala butonlu mesaj olarak yayınlama; ortak katılımcı havuzu.
- Çekiliş mesajındaki iki ayırıcı çizginin üstündeki/altındaki boş satırlar kaldırıldı.
- Sihirbazda seçilebilir ayet / hadis / özdeyiş adımı; yazılan metin kayıtlı sözle eşleşirse onay sorulur; atlama seçeneği.
- `💡 Ayet / Söz Öner` menüsü: metin → kaynak akışı, bot sahibine onay/red, kullanıcıya DM sonucu.
- DM'de çekiliş mesajının önizlemesi; `🎁 Katıl` önizlemede etkisiz, `✅ Gruba Gönder` ile başlatılır.

## v2.21 — 2026-11-24
- Katılım şartı: en fazla 5 kanal/grup, bot yönetici zorunluluğu, DM/grup uyarısı, `✅ Üyeliği Kontrol Et` butonu, panel/sonuç/arşiv/kargo özetlerinde gösterim.

## v2.0 – v2.20 — 2026-11
- DM sihirbazı ve buton panelleri.
- Katılım sorusu, birincil seçenek ve kademeli kura; soru butonlarının kişiye özel kilitlenmesi.
- Zorunlu süre; limit yalnızca süreyle birlikte kullanılabilir.
- Sponsor satırı, özel metin/fotoğraf, fotoğrafsız metin istemi.
- Aktif çekiliş listesi, pasif üyelik takibi, spam/tekrar katılım önleme.
- Kazanan onayı, yeniden kura, iptal, kargo teslimi ve arşiv.
- Yetki yönetimi paneli, bakım modu, durum ve istatistik panelleri.
- `/start` dışındaki komutlar DM butonlarına yönlendirilir; eski handler'lar güvenlik ağı olarak korunur.
