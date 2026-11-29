# Telegram Çekiliş Botu

Python 3 ile yazılmış, **harici kütüphane gerektirmeyen** (yalnızca standart kütüphane) bir Telegram çekiliş botu. Uzun sorgulama (long polling) kullanır; web sunucusu veya veritabanı gerekmez.

> Bu depo yalnızca kaynak kodu içerir. Bot token'ı, sahip kimlikleri, geçmiş çekiliş/katılımcı verileri ve sunucu ayarları **depoda yoktur**.

## Özellikler

- Tek komut: `/start`. Diğer tüm işlemler DM'deki butonlarla yapılır.
- Sihirbazla çekiliş kurulumu: grup/kanal seçimi, asıl/yedek kazanan sayısı, zorunlu süre, isteğe bağlı katılım limiti.
- **Bir çekilişi birden fazla gruba/kanala yayınlama**: katılımcı havuzu ortaktır, her sohbette ayrı butonlu panel bulunur.
- Katılım sorusu: özel soru metni, seçenekler ve "birincil" seçenek; kura önceliği buna göre belirlenir. Birincil havuz yetersizse diğer seçeneklerden tamamlanır.
- Zorunlu üyelik şartı: en fazla 5 kanal/grup; botun o sohbette yönetici olması gerekir. Üyelik `getChatMember` ile kontrol edilir.
- Ayet / hadis / özdeyiş seçimi (isteğe bağlı): butonlarla veya yazarak arama (`nisa 34` gibi); onay sorulur. Atlanırsa rastgele söz sırası kullanılır.
- Ayet/söz önerisi menüsü: öneri bot sahibine onaya gider, sonuç öneren kişiye DM'den bildirilir.
- Özel metin veya fotoğraf içeren çekiliş mesajı, DM'de gruba gönderilecek hâliyle önizlenir.
- Kazanan/yedek onayı, yeniden kura, iptal, kargo teslimi, kişisel kazanan listesi, yetki yönetimi, bakım modu, durum/istatistik panelleri.
- Yalnızca çekilişi başlatan kişi listeleri görebilir, kazanan onaylayabilir, yeniden kura çekebilir ve kargo teslimi yapabilir.

## Kurulum

1. [@BotFather](https://t.me/BotFather) ile bir bot oluşturun ve token'ı alın.
2. Token'ı **kaynak koda yazmayın**. İki yoldan birini kullanın:
   - Ortam değişkeni: `TELEGRAM_BOT_TOKEN`
   - Gizli dosya: `bot_token.txt` (ilk satırda token). İzinleri `600` yapın.
   
   Farklı bir dosya yolu için `TELEGRAM_BOT_TOKEN_FILE` ortam değişkeni kullanılabilir.
3. Bot sahibinin Telegram ID'sini içeren `sahipler.json` oluşturun:

   ```json
   {"idler": ["123456789"]}
   ```

   (`bot_token.txt.example` ve `sahipler.json.example` örnek dosyalardır.)
4. Botu çekiliş yapılacak gruba/kanala ekleyin. Kanallarda botun **yönetici** olması gerekir.
5. Çalıştırın:

   ```bash
   python3 cekilis.py
   ```

Veri dosyaları (`veri.json`, `son_uclar.json`, `gruplar.json`, vb.) ilk çalıştırmada otomatik oluşturulur. Bunlar kişisel veri içerdiğinden depoya eklenmez.

## Kullanım

Botun özel mesajına `/start` yazın; ana menüden butonlarla ilerleyin:

`➕ Yeni Çekiliş` · `📋 Çekilişlerim` · `🏆 Kazananlarım` · `👥 Gruplarım` · `🛡 Yetki Yönetimi` · `📊 Bot Durumu` · `💡 Ayet / Söz Öner`

Grupta kullanılan butonlar: `🎁 Katıl`, katılım sorusu seçenekleri, kazanan/yedek onayı, yeniden kura ve iptal onayı. Kişiye özel butonlar hedef kullanıcı ID'siyle kilitlidir.

## Güvenlik

- Token ve sahip ID'leri ortam değişkeninden veya `.gitignore` ile dışlanan yerel dosyalardan okunur.
- Bu depoda gerçek token, gerçek kullanıcı/kazanan verisi, sunucu IP'si veya SSH bilgisi bulunmaz.
- Botu paylaşımlı bir sunucuda çalıştırıyorsanız `bot_token.txt` ve `sahipler.json` izinlerini `600` yapın.

## Sürüm geçmişi

Ayrıntılar için [CHANGELOG.md](CHANGELOG.md) dosyasına bakın.

## Lisans

MIT — bkz. [LICENSE](LICENSE).
