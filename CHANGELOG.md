# Değişiklik Günlüğü

Tarihler yayın/dağıtım tarihidir.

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
