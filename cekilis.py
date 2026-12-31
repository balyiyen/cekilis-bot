# -*- coding: utf-8 -*-
# Çekiliş Botu - OpenWrt / Python 3 (sadece standart kütüphane)
# Telegram Bot API üzerinden uzun sorgulama (long polling)

import urllib.request
import http.client

import math
import urllib.error
import json
import time
import random
import os
import glob
import threading
import re
import html
import traceback
from datetime import datetime, timezone, timedelta

DATA_DIR = '/root/botlar'
DATA_FILE = DATA_DIR + '/veri.json'
AUTH_FILE = DATA_DIR + '/yetkililer.json'
AYAR_FILE = DATA_DIR + '/ayarlar.json'
WIN_FILE = DATA_DIR + '/kazananlar.json'
SONUC_FILE = DATA_DIR + '/son_uclar.json'
SOZ_FILE = DATA_DIR + '/soz_takip.json'
LOG_FILE = DATA_DIR + '/hata.log'
BAKIM_FILE = DATA_DIR + '/bakim.json'
SAHIP_FILE = DATA_DIR + '/sahipler.json'
STATS_FILE = DATA_DIR + '/istatistik.json'
HATIRLATMA_FILE = DATA_DIR + '/hatirlatma.json'
GRUP_FILE = DATA_DIR + '/gruplar.json'
WIZ_FILE = DATA_DIR + '/sihirbaz.json'
UYE_FILE = DATA_DIR + '/uyegruplar.json'
ONERI_FILE = DATA_DIR + '/oneriler.json'
NOTIFY_FILE = DATA_DIR + '/bildirim.json'
DUYURU_FILE = DATA_DIR + '/duyuru.json'
KARGO_FILE = DATA_DIR + '/kargo.json'
KARGO_GORSEL_FILE = DATA_DIR + '/kargo_gorsel.json'
KARGO_TESLIM_FILE = DATA_DIR + '/kargo_teslim_bekleyen.json'
KANIT_ONERI_FILE = DATA_DIR + '/kanit_onerileri.json'
IPTAL_FILE = DATA_DIR + '/iptal_temizlik.json'

# Token kaynak koda asla yazilmaz. Sirasiyla ortam degiskeni, belirtilen
# gizli dosya veya veri dizinindeki bot_token.txt okunur (izin 600 olmalidir).
def _token_al():
    t = (os.environ.get("TELEGRAM_BOT_TOKEN") or "").strip()
    if t:
        return t
    yol = (os.environ.get("TELEGRAM_BOT_TOKEN_FILE") or "").strip()
    if not yol:
        yol = os.path.join(DATA_DIR, "bot_token.txt")
    try:
        with open(yol, encoding="utf-8") as f:
            return f.read().strip()
    except Exception:
        return ""

TOKEN = _token_al()
URL = "https://api.telegram.org/bot" + TOKEN + "/"

SURUM = "3.04"
BAKIM_OTO_CIKIS = 900   # Bakım modu: 15 dk hiçbir yönetici işlemi olmazsa otomatik kapanır
KURA_BEKLEME = 60       # Yeniden kura: iki çekim arası en az 60 saniye
BASLANGIC = time.time()

# ── Sürüm duyurusu (Telegram kanalı) ─────────────────────────────
# Her yeni sürümde bu sözlük güncellenir; bot açılışta yalnızca
# tur="ozellik" olan sürümler için kanala bir kez otomatik duyuru gönderir.
# tur="duzeltme"/"bakim"/"genel" sürümlerinde otomatik paylaşım yapılmaz.
# Kanal adresi DATA_DIR/duyuru_kanal.txt ile değiştirilebilir.
GITHUB_REPO = "balyiyen/cekilis-bot"
DUYURU_KANAL = "@cekilisbotu"
# Kanal duyurusunda kullanılacak görsel. Boş bırakılırsa assets/duyuru/v<surum>.jpg
# adresi otomatik kullanılır (araclar/duyuru_gorsel.py ile üretilir).
DUYURU_GORSEL = ""
DUYURU_OTOMATIK_TURLER = ("ozellik",)
SURUM_DUYURU = {
    "baslik": "⏰ Kargo linki gönderilince hatırlatma bir gün ara verir",
    "ozet": "Tamamlanmayan çekiliş hatırlatması gönderilirken kargo takip linki "
            "kazanana gönderilmişse o gün hatırlatma atlanır; bir gün sonra "
            "hatırlatma kaldığı yerden devam eder.",
    "maddeler": [
        "📦 Kargo takip linki kazanana gönderildiyse 24 saat hatırlatma yok",
        "⏰ Süre dolunca günlük hatırlatma aynı saatte devam eder",
    ],
    "tur": "duzeltme",
}

# ── Yılbaşı dönemi: yeni çekiliş kapatması (v2.88, tek parça v2.90) ──
# Her yıl tekrarlayan sabit Gregoryen aralık (Türkiye saati, UTC+3):
# 24 Aralık 00:00 – 19 Ocak 23:59 (dahil), yani 24 Aralık'tan 19 Ocak
# sonuna kadar kesintisiz kapalı. Yıl sınırını aşan tek parça; kameri hesap yok.
YENI_YIL_KAPALI_BASLANGIC = (12, 24)   # 24 Aralık 00:00 (dahil)
YENI_YIL_KAPALI_BITIS = (1, 19)        # 19 Ocak 23:59 (dahil)
# Diyanet'in güncel yılbaşı hutbesi (25 Aralık 2026, "Muhasebe"); bağlantı
# yılbaşı paragrafını doğrudan vurgular. Her yıl yeni hutbenin ID'siyle güncellenir.
YENI_YIL_DIYANET_LINK = "https://www.diyanet.gov.tr/icerik/51481#:~:text=Yeni%20bir%20miladi%20y%C4%B1l%C4%B1n%20arefesindeyiz."
YENI_YIL_DIYANET_YEDEK_LINK = "https://www.diyanethaber.com.tr/20-aralik-2024-cuma-hutbesi#:~:text=%E2%80%9CKim%20bir%20kavme%20benzerse%20o%20da%20onlardand%C4%B1r.%E2%80%9D"
YENI_YIL_KAPALI_METIN = (
    "📅 <b>Yeni çekilişler şu anda kapalı</b>\n\n"
    "Yılbaşı dönemi nedeniyle <b>24 Aralık – 19 Ocak</b> tarihleri arasında yeni çekiliş "
    "başlatılamıyor.\n\n"
    "✅ <b>Mevcut çekilişleriniz etkilenmez:</b> katılım, kazanan onayı, yeniden kura ve "
    "kargo işlemleri normal şekilde devam eder.\n\n"
    "📌 <b>20 Ocak'tan itibaren</b> yeni çekiliş başlatabilirsiniz.\n\n"
    "Nedenini kısaca okumak için aşağıdaki butona bakabilirsiniz."
)
# v2.96: "Yılbaşında neden kapalıyız?" — kısa, net ve vurgulu açıklama.
YENI_YIL_NEDEN_METIN = (
    "📖 <b>Yılbaşında neden kapalıyız?</b>\n\n"
    "<b>Kısa ve net:</b> 24 Aralık – 19 Ocak arasında yeni çekiliş açmıyoruz.\n\n"
    "<b>Neden?</b>\n"
    "• Yılbaşı, Hristiyanlara ait bir kutlamadır; Müslümanın bu günü kutlaması doğru değildir.\n"
    "• Bu dönemde <b>alkol, kumar, piyango ve şans oyunları</b> özendirilir; bunlar dinimizde <b>haramdır</b>.\n"
    "• Peygamber Efendimiz (s.a.v.): <b>“Kim bir kavme benzerse o da onlardandır.”</b> (Ebû Dâvûd)\n\n"
    "✅ Mevcut çekilişleriniz etkilenmez; katılım, kazanan onayı ve kargo normal devam eder.\n\n"
    "📌 <b>20 Ocak'tan itibaren</b> yeni çekilişler yeniden açılır."
)


def _tr_simdi(simdi=None):
    """Verilen zaman damgasını Türkiye saatine (Europe/Istanbul) çevirir."""
    ts = time.time() if simdi is None else float(simdi)
    try:
        from zoneinfo import ZoneInfo
        return datetime.fromtimestamp(ts, ZoneInfo("Europe/Istanbul"))
    except Exception:
        # OpenWrt'de tz veritabanı yoksa: Türkiye 2016'dan beri kalıcı UTC+3.
        return datetime.fromtimestamp(ts, timezone(timedelta(hours=3)))


def yeni_yil_kapali_mi(simdi=None):
    """Yeni çekiliş açma bu anda kapalı mı? (Türkiye saati, v2.88/v2.90)

    Tek parça aralık: 24 Aralık 00:00 – 19 Ocak 23:59 (dahil)."""
    t = _tr_simdi(simdi)
    ay_gun = (t.month, t.day)
    return ay_gun >= YENI_YIL_KAPALI_BASLANGIC or ay_gun <= YENI_YIL_KAPALI_BITIS


def yeni_yil_kapali_metni():
    return YENI_YIL_KAPALI_METIN


def yeni_yil_neden_metni():
    return YENI_YIL_NEDEN_METIN


def yeni_yil_kapali_mup(geri=True):
    satirlar = [
        [{"text": "📖 Yılbaşında neden kapalıyız?", "callback_data": "yyil:neden"}],
    ]
    if geri:
        satirlar.append([{"text": "⬅️ Geri", "callback_data": "panel:menu"}])
    return {"inline_keyboard": satirlar}


def yeni_yil_neden_mup():
    return {"inline_keyboard": [
        [{"text": "📄 Diyanet hutbesi (25 Aralık 2026)", "url": YENI_YIL_DIYANET_LINK}],
        [{"text": "📄 Hadis açıklaması (Diyanet Haber)", "url": YENI_YIL_DIYANET_YEDEK_LINK}],
        [{"text": "⬅️ Geri", "callback_data": "yyil:panel"}],
    ]}


def yeni_yil_callback(cb, cid, uid):
    """Yılbaşı kapatma ekranı: 'Yılbaşında neden kapalıyız?' açıklaması ve geri dönüş."""
    data = cb.get("data", "")
    mid = (cb.get("message") or {}).get("message_id")

    def cevap(text=None, alert=False):
        threading.Thread(target=api, args=("answerCallbackQuery", {
            "callback_query_id": cb["id"], "text": text or "",
            "show_alert": alert})).start()

    if int(cid) <= 0:
        # Grupta: kısa, net cevap; ayrıntılı açıklama DM'dedir.
        cevap("📖 24 Aralık – 19 Ocak arasında yeni çekiliş açmıyoruz: Bu dönemde yılbaşı "
              "kutlamaları ve alkol, kumar, piyango gibi haramlar özendiriliyor.", True)
        return
    if data == "yyil:neden":
        dm_panel(uid, yeni_yil_neden_metni(), yeni_yil_neden_mup(), mid)
        cevap()
        return
    if data == "yyil:panel":
        dm_panel(uid, yeni_yil_kapali_metni(), yeni_yil_kapali_mup(), mid)
        cevap()
        return

# Bakım modunda çalışmaya devam eden komutlar (yeni çekiliş/onay gibi
# işlemler engellenir, sadece bilgi ve bakım yönetimi komutları serbesttir).
BAKIM_SERBEST_KOMUTLAR = (
    "/durum", "/bakimac", "/bakimkapat",
    "/help", "/yardim", "/komutbilgi", "/start",
    "/aktifcekilislerim", "/kazananlarim", "/grupekle"
)
GRUP_LINK = "https://t.me/cekilisbotsohbet"
HELP_SILME_SURESI = 60

# Dosya kayıtları için kilit (thread güvenliği / bozulma önleme)
FILE_LOCK = threading.RLock()

# Veritabanı dizinini oluştur (OpenWrt'de /root/botlar yoksa)
try:
    os.makedirs(DATA_DIR, exist_ok=True)
except Exception:
    pass

SOZLER = [
    "Mallarını Allah yolunda harcayanların durumu, yedi başak bitiren ve her başakta yüz tane bulunan bir tohum gibidir. Allah dilediğine kat kat verir. (Bakara, 261)",
    "Sevdiğiniz şeylerden Allah yolunda harcamadıkça gerçek iyiliğe asla erişemezsiniz. (Âl-i İmrân, 92)",
    "Siz hayıra ne harcarsanız, Allah onun yerine başkasını verir. (Sebe, 39)",
    "Eğer şükrederseniz, size olan nimetimi kesinlikle artırırım. (İbrâhim, 7)",
    "Kim zerre miktarı bir hayır işlerse, onun mükafatını görecektir. (Zilzâl, 7)",
    "İyilik ediniz; şüphesiz Allah iyilik edenleri sever. (Bakara, 195)",
    "Güzel bir söz ve bağışlama, peşinden eziyet gelen bir sadakadan daha hayırlıdır. (Bakara, 263)",
    "Kendileri ihtiyaç içinde olsalar bile başkalarını kendi nefislerine tercih ederler. (Haşr, 9)",
    "Şüphesiz Allah, adaleti, iyilik yapmayı ve yakınlara yardım etmeyi emreder. (Nahl, 90)",
    "Onlar bollukta ve darlıkta Allah yolunda harcayanlar, öfkelerini yenenler ve insanları affedenlerdir. (Âl-i İmrân, 134)",
    "Şüphesiz Allah, işini en güzel ve sağlam yapanları (muhsinleri) sever. (Âl-i İmrân, 148)",
    "Kim güzel bir işe aracılık ederse, o işten kendisine bir nasip (sevap payı) olur... (Nisâ, 85)",
    "Hediyeleşin ki, birbirinize olan sevginiz ve muhabbetiniz artsın. (Hz. Muhammed s.a.v. / Buhârî)",
    "İnsanların en hayırlısı, insanlara faydalı olandır. (Hz. Muhammed s.a.v. / Beyhakî)",
    "Yarım hurma ile de olsa (sadaka vererek) cehennem ateşinden korununuz. Şayet bunu da bulamazsanız güzel (hoş) bir sözle korununuz. (Buhârî, Zekât 10; Müslim, Zekât 68)",
    "Kim bir müslümanın dünya sıkıntılarından birini giderirse, Allah da onun sıkıntılarından birini giderir. (Hz. Muhammed s.a.v. / Müslim)",
    "Sadaka vermekle mal eksilmez. (Hz. Muhammed s.a.v. / Müslim)",
    "Müslümanın, müslüman kardeşine vereceği en güzel hediye, hikmetli bir sözdür. (Hz. Muhammed s.a.v. / İbn Mâce)",
    "Kardeşine gülümsemen senin için bir sadakadır. (Hz. Muhammed s.a.v. / Tirmizî)",
    "Veren el, alan elden daima üstündür. (Hz. Muhammed s.a.v. / Buhârî)",
    "Mümin müminin aynasıdır; onda bir ayıp gördüğünde onu düzeltir. (Hz. Muhammed s.a.v. / Ebu Davud)",
    "Allah, sizden birinizin yaptığı işi en güzel ve sağlam şekilde yapmasını sever. (Hz. Muhammed s.a.v. / Taberânî)"
]

# Seçim menüsündeki ek ayetler; rastgele söz sırasını (SOZLER) etkilemez.
AYET_EK = [
    "Allah'ın ayetlerini inkâr edenler, peygamberleri haksız yere öldürenler ve insanlar arasında adaleti gözetmeyenler var ya; onlara acı bir azap müjdele. (Nisâ, 134)",
    "Ey iman edenler! Allah'a karşı gelmekten sakının ve Allah'ın ipine (Kur'an'a) sımsıkı sarılın. (Âl-i İmrân, 103)",
    "Erkekler kadınların koruyup kollayıcılarıdır. Allah bazınızı bazınıza üstün kılmıştır... (Nisâ, 34)",
    "Rabbin, sadece kendisine ibadet etmenizi, anne ve babaya da iyi davranmanızı emretti. (İsrâ, 23)"
]

# Özdeyişler rastgele söz sırasına (SOZLER) karışmaz; yalnızca söz seçim
# menüsünde ve öneri listesinde görünür.
OZDEYISLER = [
    "Bir milletin uyanışı, fertlerinin kendi kendini sorumlu tutmasıyla başlar. (Atatürk)",
    "Dünyada her şey için, medeniyet için, hayat için, muvaffakiyet için en hakiki yol, çalışmaktır. (Atatürk)",
    "İki şeyin kıymetini bilmezsin: biri gençliğin, biri de arkadaşın. (Atatürk)",
    "Bir insanın karakteri, kimse görmüyorken ne yaptığıyla belli olur.",
    "Sabrın sonu selamettir; acele işe şeytan karışır. (Özdeyiş)",
    "Küçük adımlar, büyük mesafeleri alır. (Özdeyiş)"
]

SOZ_KATEGORI_ETIKET = {"ayet": "📖 Ayet", "hadis": "📜 Hadis", "ozdeyis": "✨ Özdeyiş"}

_SOZ_HARITA = str.maketrans({
    "ç": "c", "Ç": "c", "ğ": "g", "Ğ": "g", "ı": "i", "İ": "i",
    "ö": "o", "Ö": "o", "ş": "s", "Ş": "s", "ü": "u", "Ü": "u",
    "â": "a", "Â": "a", "î": "i", "Î": "i", "û": "u", "Û": "u"
})


def _soz_normal(s):
    s = str(s or "").translate(_SOZ_HARITA).lower()
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return " ".join(s.split())


def soz_kaynak_bul(metin):
    """Metnin sonundaki '(Kaynak)' bölümünü döndürür."""
    m = re.search(r"\(([^()]*)\)\s*$", str(metin or ""))
    return m.group(1).strip() if m else ""


def soz_kategori_bul(metin):
    """Sözü ayet / hadis / özdeyiş olarak sınıflandırır."""
    m = str(metin or "")
    kaynak = soz_kaynak_bul(m)
    if "hz. muhammed" in m.lower():
        return "hadis"
    if kaynak and re.search(r"^(?:[A-Za-zÂ-ÿİıŞşĞğÜüÖöÇç' -]+),\s*\d+\s*$", kaynak):
        return "ayet"
    if any(k in m for k in ("Buhârî", "Buhari", "Müslim", "Tirmizî", "Tirmizi",
                            "Ebu Davud", "İbn Mâce", "İbn Mace", "Beyhakî", "Beyhaki",
                            "Taberânî", "Taberani", "Nesâî", "Nesai")):
        return "hadis"
    return "ozdeyis"


def soz_kayitlari():
    """Yerleşik sözler + onaylanmış öneriler."""
    kayitlar = []
    for m in SOZLER:
        kayitlar.append({"metin": m, "kategori": soz_kategori_bul(m),
                         "kaynak": soz_kaynak_bul(m)})
    for m in AYET_EK:
        kayitlar.append({"metin": m, "kategori": "ayet",
                         "kaynak": soz_kaynak_bul(m)})
    for m in OZDEYISLER:
        kayitlar.append({"metin": m, "kategori": "ozdeyis",
                         "kaynak": soz_kaynak_bul(m)})
    db = v_yukle(ONERI_FILE)
    for o in (db.get("onaylanan") or []):
        if not isinstance(o, dict):
            continue
        metin = (o.get("metin") or "").strip()
        if not metin:
            continue
        kayitlar.append({"metin": metin,
                         "kategori": o.get("kategori") or soz_kategori_bul(metin),
                         "kaynak": o.get("kaynak") or soz_kaynak_bul(metin)})
    return kayitlar


def soz_ornekler(adet=2):
    """Kayıtlı sözlerden, aramada gerçekten eşleşecek örnek sorgular üretir.
    Böylece arayüzde yazılan örnekler her zaman botta bulunan kayıtlardır."""
    bulunan = []
    for k in soz_kayitlari():
        kaynak = str(k.get("kaynak") or "")
        if not re.search(r",\s*\d+\s*$", kaynak):
            continue
        gosterim = " ".join(kaynak.replace(",", " ").split())
        norm = _soz_normal(gosterim)
        if norm and norm not in (n for n, _ in bulunan):
            bulunan.append((norm, gosterim))
    # Kısa ve okunur örnekler önce gelsin (ör. "Sebe 39" yerine "Âl-i İmrân 134")
    bulunan.sort(key=lambda p: (len(p[0].split()), len(p[0])))
    ornekler = []
    for norm, gosterim in bulunan:
        if not soz_ara(gosterim):
            continue
        ornekler.append(gosterim)
        if len(ornekler) >= adet:
            break
    return ornekler


def soz_ornek_metni(adet=2):
    """Örnek sorguları <code> biçiminde döndürür; kayıt yoksa boş dize."""
    return ", ".join(f"<code>{html_t(o)}</code>" for o in soz_ornekler(adet))


def soz_ara_panel_metni():
    """'Yazarak ara' ekranının metni; örnekler kayıtlı sözlerden üretilir."""
    orn = soz_ornek_metni(2)
    return ("✍️ <b>Söz / ayet ara</b>\n\n"
            + (f"Örnek: {orn} veya " if orn else "Örnek: ")
            + "sözün bir parçasını yazın. Eşleşirse onayınız sorulur.")


def soz_guvenli(metin):
    """Metni botun kayıtlı söz listesiyle eşleştirir (v2.73).

    Yalnızca listedeki ayet/hadis/özdeyiş kabul edilir; serbest metin
    (çekiliş sahibinin yazdığı duyuru/uyarı vb.) yok sayılır ve boş döner.
    Böylece çekiliş mesajındaki 🌱 satırına dışarıdan metin sokulamaz."""
    m = _soz_normal(metin)
    if not m:
        return ""
    for k in soz_kayitlari():
        if _soz_normal(k.get("metin")) == m:
            return k.get("metin")
    return ""


def soz_satiri(kayit):
    """🌱 söz satırı. Yalnızca botun kayıtlı sözleri yazılır (enjeksiyona kapalı)."""
    m = soz_guvenli((kayit or {}).get("soz"))
    return f"\n🌱 <i>\"{m}\"</i>" if m else ""


def soz_ara(sorgu):
    """Yazılan metin/kaynakla en iyi eşleşen söz kaydını döndürür (yoksa None)."""
    q = _soz_normal(sorgu)
    if not q:
        return None
    parcalar = [p for p in q.split() if len(p) >= 2 or p.isdigit()]
    if not parcalar:
        return None
    en_iyi, en_yuksek = None, 0
    for k in soz_kayitlari():
        kaynak = _soz_normal(k.get("kaynak", ""))
        hedef = _soz_normal(k["metin"] + " " + k.get("kaynak", ""))
        belirteçler = set(hedef.split())
        puan = 0
        for p in parcalar:
            if p in belirteçler:
                puan += 4 if p in kaynak.split() else 3
            elif p in kaynak:
                puan += 2
            elif any(p in b for b in belirteçler):
                puan += 1
            else:
                puan = 0
                break
        if puan > en_yuksek:
            en_yuksek, en_iyi = puan, k
    return en_iyi


def soz_kisa(metin, uzunluk=48):
    m = " ".join(str(metin or "").split())
    return m if len(m) <= uzunluk else m[:uzunluk - 1] + "…"


# ─────────────────────────────────────────────────────────────
# ÇOKLU GRUP / KANAL YARDIMCILARI
# ─────────────────────────────────────────────────────────────

def cekilis_cidleri(d, varsayilan=None):
    """Çekilişin yayınlandığı tüm sohbetleri (grup/kanal) döndürür."""
    out = []
    for c in ((d or {}).get("cids") or []):
        c = str(c)
        if c and c not in out:
            out.append(c)
    if not out:
        ana = str(((d or {}).get("ana") or varsayilan or "") or "")
        if ana:
            out.append(ana)
    return out


def cekilis_mesaj_id(d, chat):
    """Bir sohbetteki çekiliş panelinin mesaj ID'si."""
    chat = str(chat)
    msgs = (d or {}).get("msgs") or {}
    mid = msgs.get(chat)
    if mid:
        return mid
    if not msgs and not (d or {}).get("cids") and not (d or {}).get("ana"):
        # Eski tek-grup kayıtları
        return (d or {}).get("msg_id")
    if chat == str((d or {}).get("ana") or ""):
        return (d or {}).get("msg_id")
    return None


def cekilis_ana(cid, data=None):
    """(ana_cid, ana_kayit): çoklu grupta yan kaydı ana kayda bağlar."""
    cid = str(cid)
    d = data if isinstance(data, dict) else c_data.get(cid)
    if not d:
        return cid, None
    ana = str(d.get("ana") or cid)
    if ana != cid:
        ad = c_data.get(ana)
        if ad:
            return ana, ad
        return cid, d
    return cid, d

def cekilis_bul(chat, mid=None):
    """Bir sohbetteki Katıl panelinden çekiliş kaydını bulur.
    Çoklu grupta c_data yalnızca ana kaydı tutar; diğer gruplar msgs üzerinden eşleşir."""
    chat = str(chat)
    for c, d in list(c_data.items()):
        if d.get("bitti"):
            continue
        if chat == str(c) or chat in (d.get("cids") or []):
            if mid is None or str(cekilis_mesaj_id(d, chat) or "") == str(mid):
                return str(c), d
    return None, None


def katilim_sayisi(d):
    if not d:
        return 0
    return (len(d.get("users", {})) + len(d.get("yeni_users", {}))
            + len(d.get("eski_users", {})))


def cekilis_grup_adi(d, ayrac=", "):
    adlar = []
    for c in cekilis_cidleri(d):
        ad = (gruplar_db.get(c) or {}).get("ad") if isinstance(gruplar_db, dict) else None
        ad = ad or grup_adi_al(c)
        if ad and ad not in adlar:
            adlar.append(ad)
    if not adlar:
        return "—"
    if len(adlar) > 3:
        return ayrac.join(adlar[:3]) + f" +{len(adlar) - 3}"
    return ayrac.join(adlar)


def cekilis_grup_linkleri(d, cid=None):
    """Çekilişin yayınlandığı sohbetleri [(cid, ad, link), ...] olarak döndürür.
    link, o sohbetteki çekiliş/sonuç mesajına giden herkese açık bağlantıdır;
    alınamazsa None."""
    d = d or {}
    cid = str(cid or (d.get("ana") or "") or "")
    sonuc_msgs = d.get("result_msgs")
    if not isinstance(sonuc_msgs, dict):
        sonuc_msgs = {}
    cikti = []
    for c in cekilis_cidleri(d, cid):
        ad = None
        if isinstance(gruplar_db, dict):
            ad = (gruplar_db.get(c) or {}).get("ad")
        if not ad:
            ad = grup_adi_al(c)
        mid = (sonuc_msgs.get(c)
               or (d.get("result_msg_id") if c == cid else None)
               or cekilis_mesaj_id(d, c))
        cikti.append((c, ad or c, mesaj_linki(c, mid) if mid else None))
    return cikti


def panelleri_guncelle(d, k_say=None, varsayilan=None):
    """Tüm gruplardaki 'Katıl' butonunda katılımcı sayısını günceller."""
    if not d:
        return
    k_say = katilim_sayisi(d) if k_say is None else k_say
    mup = {"inline_keyboard": [[{"text": f"🎁 Katıl  •  {k_say} Kişi",
                                 "callback_data": "katil"}]]}
    for ch in cekilis_cidleri(d, varsayilan or d.get("ana")):
        mid = cekilis_mesaj_id(d, ch)
        if not mid:
            continue
        try:
            api("editMessageReplyMarkup", {"chat_id": ch, "message_id": mid,
                                           "reply_markup": mup})
        except Exception:
            pass


def panelleri_yenile(d, varsayilan=None):
    """Tüm gruplardaki çekiliş panelini güncel metin ve butonlarla düzenler."""
    if not d:
        return
    metin = metin_hazirla(d)
    k_say = katilim_sayisi(d)
    mup = {"inline_keyboard": [[{"text": f"🎁 Katıl  •  {k_say} Kişi",
                                 "callback_data": "katil"}]]}
    for ch in cekilis_cidleri(d, varsayilan or d.get("ana")):
        mid = cekilis_mesaj_id(d, ch)
        if not mid:
            continue
        try:
            e_msg(ch, mid, metin, mup=mup, is_photo=d.get("is_photo", False))
        except Exception:
            pass


def panelleri_sonlandir(d, metin, varsayilan=None):
    """Tüm gruplardaki paneli verilen metne çevirir (butonları kaldırır)."""
    for ch in cekilis_cidleri(d, varsayilan or d.get("ana")):
        mid = cekilis_mesaj_id(d, ch)
        if not mid:
            continue
        try:
            e_msg(ch, mid, metin, mup={}, is_photo=d.get("is_photo", False))
        except Exception:
            pass


def cekilis_kayitlarini_sil(d, ana=None):
    """Çoklu gruptaki tüm geçici kayıtları siler."""
    cidler = cekilis_cidleri(d, ana)
    if ana:
        cidler.append(str(ana))
    for c in set(cidler):
        c_data.pop(str(c), None)


def cekilis_panel_yayinla(d, hedef):
    """Var olan bir çekilişin panelini başka bir sohbete de yayınlar.
    Katılımcı havuzu ortak kalır; mesaj ID'si döner (başarısızsa None)."""
    if not d:
        return None
    hedef = str(hedef)
    metin = metin_hazirla(d)
    mup = {"inline_keyboard": [[{"text": f"🎁 Katıl  •  {katilim_sayisi(d)} Kişi",
                                 "callback_data": "katil"}]]}
    try:
        if d.get("is_photo") and int(d.get("org_mid") or 0):
            r = api("copyMessage", {
                "chat_id": hedef,
                "from_chat_id": str(d.get("org_from") or hedef),
                "message_id": int(d.get("org_mid")),
                "caption": metin,
                "parse_mode": "HTML",
                "reply_markup": mup,
            })
        else:
            r = s_msg(hedef, metin, mup=mup)
    except Exception as _e:
        hata_logla(f"cekilis_panel_yayinla hata ({hedef}): {_e}")
        return None
    if r and r.get("ok"):
        sonuc = r.get("result")
        if isinstance(sonuc, dict):
            return sonuc.get("message_id") or None
    return None


LOG_MAX_BAYT = 1000000   # hata.log bu boyutu geçince hata.log.1'e devredilir (tek yedek)

def hata_logla(msg):
    try:
        # Disk dolunca bot tamamen susmasın: log büyüyünce devret.
        if os.path.exists(LOG_FILE) and os.path.getsize(LOG_FILE) > LOG_MAX_BAYT:
            try:
                os.replace(LOG_FILE, LOG_FILE + '.1')
            except Exception:
                os.remove(LOG_FILE)
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {msg}\n")
    except Exception:
        pass

def internet_bekle():
    if not TOKEN:
        raise SystemExit("HATA: TELEGRAM_BOT_TOKEN veya bot_token.txt gerekli.")
    while True:
        try:
            urllib.request.urlopen('https://api.telegram.org', timeout=7)
            break
        except Exception:
            time.sleep(10)

def v_yukle(p):
    if os.path.exists(p):
        try:
            with FILE_LOCK:
                with open(p, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            hata_logla(f"Dosya yükleme hatası ({p}): {e}")
    return {}

def v_kaydet(p, v):
    try:
        with FILE_LOCK:
            tmp = p + '.tmp'
            with open(tmp, 'w', encoding='utf-8') as f:
                json.dump(v, f, ensure_ascii=False)
            os.replace(tmp, p)
    except Exception as e:
        hata_logla(f"Dosya kaydetme hatası ({p}): {e}")

def veri_guncelle(p, fn):
    """Dosyayı kilit altında oku, fn(dict) ile değiştir, kaydet.
    Arka plan iş parçacıkları aynı dosyaya yazarken kayıt kaybını önler."""
    with FILE_LOCK:
        d = v_yukle(p)
        try:
            sonuc = fn(d)
        except Exception as e:
            hata_logla(f"veri_guncelle hata ({p}): {e}")
            return None
        v_kaydet(p, d)
        return sonuc

# ── API bağlantı havuzu (v2.56) ──────────────────────────────────
# Router'da her yeni TLS bağlantısı ~700 ms sürüyor; bağlantı yeniden
# kullanılınca istek başına süre ~80 ms'ye iniyor. Bu yüzden HTTPS
# bağlantıları küçük bir havuzda tutulup sırayla yeniden kullanılır.
API_ZAMAN_ASIMI = 15        # saniye (getUpdates 10 sn bekler)
API_HAVUZ_BOYUT = 6         # aynı anda açık tutulabilecek bağlantı
API_HAVUZ_BOSTA = 45        # saniye; daha uzun boşta kalan bağlantı kapatılır
_API_HAVUZ = []
_API_HAVUZ_KILIT = threading.Lock()

def _api_yeni_baglanti():
    return http.client.HTTPSConnection("api.telegram.org", timeout=API_ZAMAN_ASIMI)

def _api_baglanti_al():
    """Havuzdan boşta bağlantı alır; yoksa yenisini açar.
    Dönüş: (bağlantı, havuzdan_mi)"""
    simdi = time.time()
    with _API_HAVUZ_KILIT:
        while _API_HAVUZ:
            bag, son = _API_HAVUZ.pop()
            if simdi - son <= API_HAVUZ_BOSTA:
                return bag, True
            try:
                bag.close()
            except Exception:
                pass
    return _api_yeni_baglanti(), False

def _api_baglanti_birak(bag):
    if bag is None:
        return
    with _API_HAVUZ_KILIT:
        if len(_API_HAVUZ) < API_HAVUZ_BOYUT:
            _API_HAVUZ.append((bag, time.time()))
            return
    try:
        bag.close()
    except Exception:
        pass

def api(m, v=None):
    if v:
        v = {k: v[k] for k in v if v[k] is not None}
    govde = json.dumps(v, ensure_ascii=False).encode('utf-8') if v else b"{}"
    for deneme in (1, 2):
        bag, havuzdan = _api_baglanti_al()
        try:
            bag.request("POST", "/bot%s/%s" % (TOKEN, m), body=govde,
                        headers={"Content-Type": "application/json"})
            yanit = bag.getresponse()
            durum, ham = yanit.status, yanit.read()
            kapat = bool(getattr(yanit, "will_close", False))
        except Exception as e:
            try:
                bag.close()
            except Exception:
                pass
            # Havuzdan gelen bağlantıyı sunucu kapatmış olabilir; bir kez taze
            # bağlantıyla tekrar dene. Taze bağlantıda hata kalıcıdır.
            if havuzdan and deneme == 1:
                continue
            if m != "deleteMessage":
                hata_logla(f"API İstek Hatası [{m}]: {e}")
            return None
        if kapat:
            try:
                bag.close()
            except Exception:
                pass
        else:
            _api_baglanti_birak(bag)
        try:
            veri = json.loads(ham.decode('utf-8'))
        except Exception:
            if m != "deleteMessage":
                hata_logla(f"API Yanıt Hatası [{m}]: HTTP {durum}")
            return None
        if durum >= 400 and m != "deleteMessage":
            hata_logla(f"API HTTP Hatası [{m}]: {veri}")
        return veri
    return None

def komutlari_tanimla():
    komutlar = [
        {"command": "start", "description": "Botu başlat / ana menüyü aç"}
    ]
    api("setMyCommands", {"commands": komutlar})

def yardim_gonder(cid):
    link = GRUP_LINK
    metin = (
        "🤖 <b>Çekiliş Botu — Yardım</b>\n\n"
        "📋 Kullanım rehberi: DM'de <b>❓ Nasıl Kullanılır?</b> butonu.\n\n"
        "💬 Soru, hata bildirimi ve öneriler için destek grubumuza katılabilirsin:"
    )
    if link.startswith("http"):
        mup = {"inline_keyboard": [[{"text": "💬 Destek Grubuna Katıl", "url": link}]]}
        r = s_msg(cid, metin, mup=mup)
        if r and r.get("ok"):
            return r
        return s_msg(cid, metin + f"\n\n🔗 {link}")
    return s_msg(cid, metin)

def komut_bilgi_metni():
    return (
        "📋 <b>KULLANIM REHBERİ</b>\n"
        "<i>Bir maddeye dokun; ayrıntısı açılsın.</i>\n"
        "\n"
        "<blockquote expandable><b>🚀 Başlangıç</b>\n"
        "Bota özelden <code>/start</code> yaz; ana menü açılır.\n"
        "Sonrası hep butonlarla: komut yazmana gerek yok.</blockquote>\n"
        "\n"
        "<blockquote expandable><b>➕ Yeni Çekiliş</b>\n"
        "Hedef grup/kanal → kazanan sayısı → süre → önizleme → başlat.\n"
        "Süre zorunlu; soru, söz, sponsor ve katılım şartı isteğe bağlıdır.\n"
        "Birden fazla gruba açarsan <b>katılımcı havuzu ortaktır</b>.\n"
        "Grup listede yoksa <b>👥 Gruplarım → ➕ Grup Ekle</b> ya da <b>✍️ Elle grup/kanal gir</b>.</blockquote>\n"
        "\n"
        "<blockquote expandable><b>📋 Çekilişlerim</b>\n"
        "Çekilişe dokun: <b>⏹ Bitir</b>, <b>🛑 İptal</b>, <b>🔄 Yeniden Kura</b>, <b>📦 Kargo Teslim Ettim</b>.\n"
        "Kazanan onayı gruptaki sonuç mesajından ya da DM paneline gelir.</blockquote>\n"
        "\n"
        "<blockquote expandable><b>🏆 Kazananlarım</b>\n"
        "Onaylanan kazananlar otomatik eklenir.\n"
        "<b>➕ Kişi Ekle</b> / <b>➖ Kişi Çıkar</b> ile listeyi düzeltebilirsin.\n"
        "Buradaki kişiler sonraki çekilişlerde <b>en sonda</b> değerlendirilir.</blockquote>\n"
        "\n"
        "<blockquote expandable><b>👥 Gruplarım &amp; 🛡 Yetki Yönetimi</b>\n"
        "👥 Gruplarım: ortak gruplarını ve grup ID'lerini gösterir; <b>➕ Grup Ekle</b> ile yeni grup/kanal ekleyebilirsin.\n"
        "🛡 Yetki: <b>🔒 Yetki Modunu Aç</b> ile o grupta sadece yetkililer çekiliş başlatır.\n"
        "<b>➕ Yetkili Ekle</b> / <b>➖ Yetkili Çıkar</b> ile listeyi yönet; grup yöneticileri her zaman yetkilidir.</blockquote>\n"
        "\n"
        "<blockquote expandable><b>📊 Bot Durumu</b>\n"
        "Sürüm, bakım durumu, aktif çekilişler ve onay bekleyenler tek ekranda.</blockquote>\n"
        "\n"
        "<blockquote expandable><b>🎁 Gruptaki Butonlar</b>\n"
        "<b>🎁 Katıl</b> → çekilişe katılım.\n"
        "Katılım sorusu seçenekleri → yanıtlama.\n"
        "Sonuç mesajında <b>Asıl/Yedek Kazananı Onayla</b>; ayrıca yeniden kura ve iptal onayları.</blockquote>\n"
        "\n"
        "<blockquote expandable><b>💡 Ayet / Söz Öner</b>\n"
        "Ayet, hadis veya özdeyiş önerisi gönder.\n"
        "Bot sahibi onaylarsa listeye eklenir; sana DM'den haber verilir.</blockquote>\n"
        "\n"
        "<blockquote expandable><b>🔔 Bildirimler &amp; 🔧 Bot Yönetimi</b>\n"
        "<b>🔔 Bildirimler</b>: yeni çekilişleri DM'den haber almayı aç/kapat.\n"
        "<b>🔧 Bot Yönetimi</b> (bot sahibi): bakım aç/kapat.</blockquote>"
    )

# ─────────────────────────────────────────────────────────────
# ÇOK DİLLİ ARAYÜZ (TR / EN) — merkezi çeviri katmanı
# ─────────────────────────────────────────────────────────────
DIL_FILE = DATA_DIR + '/dil.json'
DIL_VARSAYIL = "tr"
DIL_AKTIF = [DIL_VARSAYIL]
TELEGRAM_LINK = "https://t.me/yeb_dbm"

DIL_SOZLUK = {
    "en": {
        "🤖 <b>Çekiliş Botu</b>": "🤖 <b>Giveaway Bot</b>",
        "Tüm işlemler butonlarla yapılır; komut yazmanıza gerek yok.": "Everything works with buttons; no commands needed.",
        "Aşağıdan bir işlem seçin.": "Choose an option below.",
        "➕ Yeni Çekiliş": "➕ New Giveaway",
        "📋 Çekilişlerim": "📋 My Giveaways",
        "🏆 Kazananlarım": "🏆 My Winners",
        "Kazandığı çekilişin bağlantısı, kullanıcı adının yanında tıklanabilir olarak görünür.":
            "The giveaway link appears next to the username and is clickable.",
        "🔗 <b>Kazanan mesajı bağlantısı (isteğe bağlı)</b>":
            "🔗 <b>Winner message link (optional)</b>",
        "Kazandığı çekilişin mesaj bağlantısını gönderebilirsiniz.":
            "You can send the message link of the giveaway they won.",
        "Örnek: <code>https://t.me/grupadi/123</code>":
            "Example: <code>https://t.me/groupname/123</code>",
        "Bağlantı, kazananın adının yanında tıklanabilir olarak görünür.":
            "The link appears next to the winner's name and is clickable.",
        "⚠️ Geçerli bir bağlantı gönderin.": "⚠️ Send a valid link.",
        "İstemiyorsanız <b>⏭️ Atla</b> butonuna basın.":
            "If you don't want to, press <b>⏭️ Skip</b>.",
        "✅ Bağlantı kaydedildi.": "✅ Link saved.",
        "⏭️ Bağlantı atlandı.": "⏭️ Link skipped.",
        "⚠️ <b>Bu bir Telegram mesaj bağlantısı değil.</b>":
            "⚠️ <b>This is not a Telegram message link.</b>",
        "Yine de bu bağlantıyı eklemek istiyor musunuz?":
            "Do you still want to add this link?",
        "✅ Yine de Ekle": "✅ Add Anyway",
        "✅ Bağlantı eklendi.": "✅ Link added.",
        "⚠️ Bağlantı eklenemedi.": "⚠️ Link could not be added.",
        "👥 Gruplarım": "👥 My Groups",
        "🛡 Yetki Yönetimi": "🛡 Permissions",
        "📊 Bot Durumu": "📊 Bot Status",
        "❓ Nasıl Kullanılır?": "❓ How to Use",
        "💡 Ayet / Söz Öner": "💡 Suggest a Verse",
        "🔧 Bot Yönetimi": "🔧 Bot Admin",
        "💬 Destek Grubuna Katıl": "💬 Join Support Group",
        "💬 Telegram": "💬 Telegram",
        "⬅️ Ana Menü": "⬅️ Main Menu",
        "✏️ Düzenle": "✏️ Edit",
        "⬅️ Detay": "⬅️ Details",
        "⏱ Bitişi değiştir": "⏱ Change end time",
        "🎯 Katılım hedefi": "🎯 Participation target",
        "🌱 Söz / ayet": "🌱 Verse / quote",
        "✍️ Tarih gir": "✍️ Enter date",
        "+30 dk": "+30 min",
        "+1 saat": "+1 hour",
        "+3 saat": "+3 hours",
        "+1 gün": "+1 day",
        "+7 gün": "+7 days",
        "🎯 <b>Katılım hedefi:</b>": "🎯 <b>Participation target:</b>",
        "🌱 <b>Söz:</b>": "🌱 <b>Verse:</b>",
        "Değiştirmek istediğiniz alanı seçin.": "Choose the field to change.",
        "⬅️ Geri": "⬅️ Back",
        "⬅️ Hedeflere dön": "⬅️ Back to targets",
        "❌ İptal": "❌ Cancel",
        "❌ Kurulumu İptal Et": "❌ Cancel Setup",
        "✅ Gruba Gönder": "✅ Send to Group",
        "✅ Devam Et": "✅ Continue",
        "➕ Başka grup/kanal ekle": "➕ Add another group/channel",
        "✍️ Elle grup/kanal gir": "✍️ Enter group/channel manually",
        "🔄 Yenile": "🔄 Refresh",
        "✍️ Yazarak ara (örn. Nisâ 34)": "✍️ Search by text (e.g. Nisâ 34)",
        "➡️ Atla (rastgele söz)": "➡️ Skip (random verse)",
        "🗑 Seçimi kaldır": "🗑 Clear selection",
        "📖 Ayet": "📖 Verse",
        "📜 Hadis": "📜 Hadith",
        "✨ Özdeyiş": "✨ Quote",
        "💡 Bu kategoriye öneri gönder": "💡 Suggest for this category",
        "⬅️ Söz seçimine dön": "⬅️ Back to verse selection",
        "⬅️ Önceki": "⬅️ Previous",
        "Sonraki ➡️": "Next ➡️",
        "📖 Ayet <b>seçin</b>": "📖 Choose a verse",
        "📜 Hadis <b>seçin</b>": "📜 Choose a hadith",
        "✨ Özdeyiş <b>seçin</b>": "✨ Choose a quote",
        "Bir söz seçtiğinizde son onayınız sorulur.": "You will confirm your choice next.",
        "✅ Evet, bu olsun": "✅ Yes, use this",
        "❌ Hayır, geri dön": "❌ No, go back",
        "✅ Evet": "✅ Yes",
        "❌ Hayır": "❌ No",
        "✅ Evet, soru ekle": "✅ Yes, add a question",
        "➡️ Hayır, sorusuz devam": "➡️ No, continue without",
        "➕ Seçenek Ekle": "➕ Add option",
        "✅ Seçenekleri Bitir": "✅ Finish options",
        "✏️ Soru metnini değiştir": "✏️ Change question text",
        "✅ Şartlarla devam": "✅ Continue with requirements",
        "➡️ Şartsız devam": "➡️ Continue without requirements",
        "➕ Kanal/Grup Ekle": "➕ Add channel/group",
        "✅ Üyeliği Kontrol Et": "✅ Check membership",
        "✅ Bu sponsorla devam": "✅ Continue with this sponsor",
        "✏️ Sponsoru değiştir": "✏️ Change sponsor",
        "🗑 Sponsoru kaldır": "🗑 Remove sponsor",
        "➕ Sponsor ekle": "➕ Add sponsor",
        "➡️ Sponsorsuz devam": "➡️ Continue without sponsor",
        "📄 Varsayılan panel": "📄 Default panel",
        "✍️ Özel metin / fotoğraf gönder": "✍️ Send custom text/photo",
        "🖼 <b>Çekiliş mesajı</b>": "🖼 <b>Giveaway message</b>",
        "🎟️ <b>ÇEKİLİŞ BAŞLADI!</b>": "🎟️ <b>GIVEAWAY STARTED!</b>",
        "🎊 <b>ÇEKİLİŞ SONUÇLANDI!</b> 🎊": "🎊 <b>GIVEAWAY ENDED!</b> 🎊",
        "🏆 <b>KAZANAN ADAYLARI:</b>": "🏆 <b>WINNERS:</b>",
        "🎖 <b>YEDEK ADAYLARI:</b>": "🎖 <b>RESERVES:</b>",
        "👥 Toplam Katılımcı:": "👥 Total participants:",
        "🏆 Asıl Kazananı Onayla": "🏆 Approve Winner",
        "🎖️ Yedek Kazananı Onayla": "🎖️ Approve Reserve",
        "👤 <b>Düzenleyen:</b>": "👤 <b>Organizer:</b>",
        "🤝 <b>Sponsor:</b>": "🤝 <b>Sponsor:</b>",
        "👥 <b>Katılımcı:</b>": "👥 <b>Participants:</b>",
        "🏆 <b>Asıl:</b>": "🏆 <b>Winners:</b>",
        "🎖 <b>Yedek:</b>": "🎖 <b>Reserves:</b>",
        "⏳ <b>Kalan Süre:</b>": "⏳ <b>Time left:</b>",
        "🔒 <b>Katılım şartı:</b>": "🔒 <b>Join requirement:</b>",
        "❓ <i>Katılım sorusu, katılırken ayrıca sorulacak.</i>":
            "❓ <i>The entry question will be asked when joining.</i>",
        "✅ <b>Çekiliş başlatıldı!</b>": "✅ <b>Giveaway started!</b>",
        "📣 Yayınlandığı yerler:": "📣 Published in:",
        "🎁 Katılımcılar herhangi bir gruptaki panelden katılabilir.": "🎁 Members can join from any group panel.",
        "ℹ️ <i>Onay butonlarını sadece çekilişi başlatan kişi kullanabilir.</i>": "ℹ️ <i>Only the organizer can use approval buttons.</i>",
        "ℹ️ <i>Kazanan onayı gruptaki sonuç mesajından veya DM'ye gelen panelden yapılır.</i>": "ℹ️ <i>Approve winners from the group result message or the panel sent to your DM.</i>",
        "✅ Çekilişe başarıyla katıldın! 🎉": "✅ You joined the giveaway! 🎉",
        "⚠️ Zaten Kayıtlısın!": "⚠️ Already registered!",
        "⚠️ Bu çekiliş sona ermiş!": "⚠️ This giveaway has ended!",
        "⚠️ Zaten kayıtlısın; cevap değiştirilemez.": "⚠️ Already registered; answer cannot be changed.",
        "🚫 Bu çekilişi düzenleyen kişi çekilişe katılamaz!": "🚫 The organizer cannot join their own giveaway!",
        "❌ Çekilişe katılmak için kullanıcı adınızın olması zorunludur. @username": "❌ A @username is required to join.",
        "🏠 <b>Hangi grup veya kanalda çekiliş yapmak istiyorsunuz?</b>": "🏠 <b>Where should the giveaway be published?</b>",
        "🎯 <b>Çekiliş yayınlanacak yerler</b>": "🎯 <b>Publication targets</b>",
        "🏆 <b>Asıl kazanan sayısı kaç olsun?</b>": "🏆 <b>How many main winners?</b>",
        "🎖 <b>Yedek kazanan sayısı kaç olsun?</b>": "🎖 <b>How many reserves?</b>",
        "⏱ <b>Süre zorunlu</b>": "⏱ <b>Duration is required</b>",
        "❓ <b>Katılım sorusu eklemek ister misiniz?</b>": "❓ <b>Add an entry question?</b>",
        "🤝 <b>Sponsor eklemek ister misiniz?</b>": "🤝 <b>Add a sponsor?</b>",
        "🔒 <b>Katılım şartı eklemek ister misiniz?</b>": "🔒 <b>Add a join requirement?</b>",
        "🌱 <b>Çekilişe bir ayet / hadis / özdeyiş eklemek isterseniz?</b>": "🌱 <b>Add a verse / hadith / quote?</b>",
        "❓ Bu <b>buton ile seçtiğiniz söz/ayet/hadis</b> doğru mu?": "❓ Is this <b>selected text/verse/hadith</b> correct?",
        "❓ Bu <b>yazarak seçtiğiniz söz/ayet/hadis</b> doğru mu?": "❓ Is this <b>searched text/verse/hadith</b> correct?",
        "✅ <b>Öneri Ayetiniz eklenmiştir.</b>": "✅ <b>Your suggested verse was added.</b>",
        "❌ <b>Öneri Ayetiniz eklenmemiştir.</b>": "❌ <b>Your suggested verse was not added.</b>",
        "📋 <b>Çekiliş Detayı</b>": "📋 <b>Giveaway details</b>",
        "⏳ <b>Durum:</b> Devam ediyor": "⏳ <b>Status:</b> Ongoing",
        "🕒 <b>Bitiş:</b>": "🕒 <b>Ends:</b>",
        "🕒 <b>Bitiş:</b> Manuel": "🕒 <b>Ends:</b> Manual",
        "🏆 <b>Onaylanan kazanan:</b>": "🏆 <b>Approved winners:</b>",
        "🛑 Çekilişi İptal Et": "🛑 Cancel giveaway",
        "⏹ Çekilişi Bitir": "⏹ End giveaway",
        "🔄 Yeniden Kura": "🔄 Redraw",
        "✅ Çekilişi Tamamla": "✅ Complete Giveaway",
        "📦 Kargo Teslim Ettim": "📦 Mark as delivered",
        "🔗 Çekilişe Git": "🔗 Open giveaway",
        "🔗 Gruba Git": "🔗 Open group",
        "📋 Aktif Çekilişlerim": "📋 My active giveaways",
        "✅ Kurulum iptal edildi.": "✅ Setup cancelled.",
        "❌ Kurulum iptal edildi.": "❌ Setup cancelled.",
        "İptal edildi.": "Cancelled.",
        "⚠️ Kurulum bulunamadı. /start yazıp yeniden başlayın.": "⚠️ Setup not found. Send /start to begin.",
        "✅ Çekiliş başarıyla iptal edildi!": "✅ Giveaway cancelled!",
        "🚫 Bu çekilişi yalnızca başlatan kişi iptal edebilir.": "🚫 Only the organizer can cancel this giveaway.",
        "✅ Çekiliş başlatıldı!": "✅ Giveaway started!",
        "👥 <b>Grup:</b>": "👥 <b>Group:</b>",
        "👥 <b>Gruplar:</b>": "👥 <b>Groups:</b>",
        "🔔 Bildirimler": "🔔 Notifications",
        "🔔 <b>Çekiliş bildirimleri</b>": "🔔 <b>Giveaway notifications</b>",
        "🔔 <b>Açık</b> — yeni çekilişler başladığında DM'den haber alırsınız.":
            "🔔 <b>On</b> — you'll be notified in DM when new giveaways start.",
        "🔕 <b>Kapalı</b> — yeni çekiliş bildirimleri gönderilmiyor.":
            "🔕 <b>Off</b> — new giveaway notifications are not sent.",
        "Bildirim açıkken botun yayınladığı her yeni çekiliş için DM'den ":
            "While notifications are on, you get a DM for every new giveaway ",
        "kısa bir bilgi alırsınız. İstediğiniz zaman kapatabilirsiniz; ":
            "the bot publishes. You can turn it off anytime; ",
        "tercihiniz hatırlanır.": "your preference is remembered.",
        "🔔 Bildirimleri aç": "🔔 Turn on notifications",
        "🔕 Bildirimleri kapat": "🔕 Turn off notifications",
        "🔔 Bildirimler açıldı.": "🔔 Notifications turned on.",
        "🔕 Bildirimler kapatıldı.": "🔕 Notifications turned off.",
        "🔔 <b>Yeni çekiliş başladı!</b>": "🔔 <b>A new giveaway has started!</b>",
        "🏆 <b>Kazanan:</b>": "🏆 <b>Winners:</b>",
        "⏱ <b>Bitiş:</b>": "⏱ <b>Ends:</b>",
        "⏱ <b>Bitiş:</b> Manuel": "⏱ <b>Ends:</b> Manual",
        "Katılmak için gruptaki çekiliş mesajını kullanın.":
            "Use the giveaway message in the group to join.",
        # ── v2.32 kargo bilgisi toplama ──
        "📦 <b>Kargo bilgisi topla</b>": "📦 <b>Collect shipping info</b>",
        "Kazananlardan ad soyad, açık adres ve telefon bilgisi toplamak ister misiniz?":
            "Do you want to collect full name, address and phone from winners?",
        "Bilgiler yalnızca size (organizatöre) DM ile iletilir; grupta görünmez.":
            "The information is sent only to you (the organizer) by DM; it never appears in the group.",
        "✅ Açık": "✅ On",
        "⭕ Kapalı": "⭕ Off",
        "➡️ Devam": "➡️ Continue",
        "📦 <b>Kargo bilgileri</b>": "📦 <b>Shipping details</b>",
        "Hediyenizi kargoya verebilmemiz için birkaç bilgiye ihtiyacımız var.":
            "We need a few details to ship your gift.",
        "Bu bilgiler yalnızca çekilişi düzenleyene iletilir.":
            "This information is shared only with the giveaway organizer.",
        "1/4 · <b>Ad Soyad</b>": "1/4 · <b>Full name</b>",
        "2/4 · <b>Açık adres</b>": "2/4 · <b>Full address</b>",
        "<i>Mahalle, cadde/sokak, no, kat, daire, ilçe, il</i>":
            "<i>Neighborhood, street, no, floor, flat, district, city</i>",
        "3/4 · <b>Telefon</b>": "3/4 · <b>Phone</b>",
        "Örnek: <code>543 ___ __ __</code>": "Example: <code>543 ___ __ __</code>",
        "4/4 · <b>Not</b> (isteğe bağlı)": "4/4 · <b>Note</b> (optional)",
        "Eklemek istediğiniz bir not varsa yazın, yoksa <b>⏭️ Atla</b> butonuna basın.":
            "Write a note if you have one, or press <b>⏭️ Skip</b>.",
        "⏭️ Atla": "⏭️ Skip",
        "✅ Yine de Gönder": "✅ Send anyway",
        "✅ Kaydet": "✅ Save",
        "⚠️ Lütfen en az 2 karakterlik bir ad soyad yazın.":
            "⚠️ Please enter a full name with at least 2 characters.",
        "⚠️ Lütfen daha açık bir adres yazın.": "⚠️ Please enter a more complete address.",
        "⚠️ Telefon numarası en az 10 rakam olmalı. Örnek: 543 123 45 67":
            "⚠️ The phone number must have at least 10 digits. Example: 543 123 45 67",
        "⚠️ Telefon numarası geçersiz görünüyor.": "⚠️ The phone number looks invalid.",
        "Bu numarayı yine de göndermek için aşağıdaki butona basabilir veya düzeltebilirsiniz.":
            "You can press the button below to send it anyway or edit it.",
        "📦 <b>Kargo bilgileriniz</b>": "📦 <b>Your shipping details</b>",
        "👤 <b>Ad Soyad:</b>": "👤 <b>Full name:</b>",
        "🏠 <b>Adres:</b>": "🏠 <b>Address:</b>",
        "📞 <b>Telefon:</b>": "📞 <b>Phone:</b>",
        "📝 <b>Not:</b>": "📝 <b>Note:</b>",
        "Bilgiler doğruysa <b>✅ Kaydet</b> butonuna basın.":
            "If the details are correct, press <b>✅ Save</b>.",
        "✅ <b>Bilgileriniz kaydedildi.</b>": "✅ <b>Your details have been saved.</b>",
        "Bilgilerinizi güncellemek için ✏️ Düzenle butonunu kullanabilirsiniz.":
            "You can use the ✏️ Edit button to update your details.",
        "📦 Kargo bilgileriniz için özelden yazdık. Aşağıdaki butondan bota gidip bilgilerinizi iletebilirsiniz.":
            "We messaged you privately for your shipping details. Use the button below to open the bot and share them.",
        "📨 Bilgilerimi Gönder": "📨 Send my details",
        "🔄 Yeniden kura çekildi, eski kazananlar geçersizdir.":
            "🔄 The giveaway was redrawn; previous winners are no longer valid.",
        "⚠️ Bu bağlantı artık geçerli değil.": "⚠️ This link is no longer valid.",
        "⚠️ Bu bağlantı size ait değil.": "⚠️ This link does not belong to you.",
        "✅ Bilgileriniz zaten kaydedildi.": "✅ Your details are already saved.",
        "📦 <b>Kargo bilgisi geldi</b>": "📦 <b>Shipping details received</b>",
        "🎁 <b>Çekiliş:</b>": "🎁 <b>Giveaway:</b>",
        "📦 Hazırlanıyor": "📦 Preparing",
        "🚚 Kargoya Verildi": "🚚 Shipped",
        "🔔 Hatırlat": "🔔 Remind",
        "⏱ Hatırlatma aralığı": "⏱ Reminder interval",
        "📦 <b>Hediyeniz kargoya verilmek üzere hazırlanıyor.</b>":
            "📦 <b>Your gift is being prepared for shipping.</b>",
        "📦 <b>Hediyeniz kargoya verildi.</b>": "📦 <b>Your gift has been shipped.</b>",
        "Kargo takip:": "Tracking:",
        "✍️ <b>Kargo firma adını yazın</b>": "✍️ <b>Enter the courier company name</b>",
        "Örnek: <code>HepsiJet</code>": "Example: <code>HepsiJet</code>",
        "✍️ <b>Kargo takip linkini yazın</b>": "✍️ <b>Enter the tracking link</b>",
        "Link <code>http</code> ile başlamalıdır. Örnek: <code>https://...</code>":
            "The link must start with <code>http</code>. Example: <code>https://...</code>",
        "🖼 <b>Kargo barkodu görseli gönderin</b>": "🖼 <b>Send the shipping label image</b>",
        "Görsel göndermek istemiyorsanız aşağıdaki butona basın.":
            "If you don't want to send an image, press the button below.",
        "⏭️ Görseli Atla": "⏭️ Skip image",
        "⚠️ Lütfen geçerli bir takip linki (http...) yazın.":
            "⚠️ Please enter a valid tracking link (http...).",
        "✅ Bilgi kazanan kişiye iletildi.": "✅ The information was sent to the winner.",
        "ℹ️ Bu mesaj zaten gönderildi; tekrar gönderilmedi.":
            "ℹ️ This message was already sent; it was not sent again.",
        "🔔 Hatırlatma gönderildi.": "🔔 Reminder sent.",
        "⏳ Manuel hatırlatma için 60 dakika dolmadı.":
            "⏳ 60 minutes have not passed for a manual reminder.",
        "⏱ <b>Hatırlatma aralığı</b>": "⏱ <b>Reminder interval</b>",
        "Kazanan hiç yanıt vermezse bu aralıkla hatırlatılır.":
            "If the winner never replies, they are reminded at this interval.",
        "30 dakika": "30 minutes",
        "1 saat": "1 hour",
        "2 saat": "2 hours",
        "6 saat": "6 hours",
        "12 saat": "12 hours",
        "24 saat": "24 hours",
        "✍️ Özel": "✍️ Custom",
        "⏱ Hatırlatma aralığı ayarlandı.": "⏱ Reminder interval updated.",
        "⚠️ Aralık en az 5 dakika olmalı.": "⚠️ The interval must be at least 5 minutes.",
        "⏱ <b>Özel hatırlatma aralığı</b>": "⏱ <b>Custom reminder interval</b>",
        "Dakika cinsinden yazın (en az 5).": "Enter in minutes (at least 5).",
        "📦 Kargo bilgilerinizi hâlâ bekliyoruz.": "📦 We are still waiting for your shipping details.",
        "Bilgilerinizi bota özelden iletebilirsiniz.": "You can send your details to the bot privately.",
        "✅ Kargo teslim edildi olarak işaretlendi.": "✅ Marked as delivered.",
        "🚫 Bu işlem sadece çekilişi başlatan kişiye aittir!":
            "🚫 Only the giveaway organizer can do this!",
        "⚠️ Kargo kaydı bulunamadı.": "⚠️ Shipping record not found.",
        "🔄 Bu çekiliş iptal edildi / yeniden kura çekildi; buton geçersiz.":
            "🔄 This giveaway was cancelled / redrawn; the button is no longer valid.",
        "🛑 Bu çekiliş iptal edildi; kargo bilgisi istenmiyor.":
            "🛑 This giveaway was cancelled; shipping details are no longer requested.",
        "🛑 Bu çekiliş iptal edildi; kargo işlemi yapılamaz.":
            "🛑 This giveaway was cancelled; shipping actions are not available.",
    },
}

# Arayüz geneli ek çeviriler (v2.36, çevrimdışı denetimle doğrulandı).
DIL_SOZLUK["en"].update({
    "🤖 <b>Çekiliş Botu</b>":
        "🤖 <b>Giveaway Bot</b>",
    "🏆 <b>Kişisel Kazananlar Listem</b>":
        "🏆 <b>My Winners List</b>",
    "Buradaki kişiler sonraki çekilişlerde <b>en sonda</b> değerlendirilir. Onaylanan kazananlar otomatik eklenir; buradan elle düzeltebilirsiniz.":
        "People in this list are considered <b>last</b> in future giveaways. Approved winners are added automatically; you can edit the list manually here.",
    "Kazandığı çekilişin bağlantısı, kullanıcı adının yanında tıklanabilir olarak görünür.":
        "The link of the giveaway they won appears clickable next to the username.",
    "➕ Kişi Ekle":
        "➕ Add Person",
    "➖ Kişi Çıkar":
        "➖ Remove Person",
    "➕ <b>Kazanan listesine kişi ekle</b>":
        "➕ <b>Add a person to the winners list</b>",
    "Nasıl eklemek istersiniz?":
        "How would you like to add?",
    "✍️ @kullanıcıadı yaz":
        "✍️ Type @username",
    "🎯 Katılımcılardan seç":
        "🎯 Pick from participants",
    "➖ <b>Listeden çıkarılacak kişiyi seçin:</b>":
        "➖ <b>Select the person to remove from the list:</b>",
    "⚠️ Katılımcı listesi bulunan sonuçlanmış çekiliş yok.":
        "⚠️ No finished giveaway with a participant list.",
    "Bunun yerine <b>@kullanıcıadı yaz</b> seçeneğini kullanabilirsiniz.":
        "You can use the <b>Type @username</b> option instead.",
    "📋 <b>Çekilişlerim</b>":
        "📋 <b>My Giveaways</b>",
    "Bir çekilişe dokunarak bitirebilir, iptal edebilir, yeniden kura çekebilir veya kargo teslimi yapabilirsiniz.":
        "Tap a giveaway to finish it, cancel it, redraw winners or mark shipping as delivered.",
    "Aktif çekilişlerde <b>✏️ Düzenle</b> ile süre, kazanan sayısı, katılım hedefi, söz ve sponsor değiştirilebilir.":
        "For active giveaways, <b>✏️ Edit</b> lets you change the duration, winner count, entry goal, quote and sponsor.",
    "👥 <b>Gruplarım</b>":
        "👥 <b>My Groups</b>",
    "Botun gördüğü ve sizin kayıtlı olduğunuz gruplar listelenir.":
        "Groups the bot can see and you are registered in are listed.",
    "Görünmeyen bir grubu <b>➕ Grup Ekle</b> ile ekleyebilirsiniz (grup ID'si, @kullanıcıadı veya t.me bağlantısı).":
        "You can add a hidden group with <b>➕ Add Group</b> (group ID, @username or t.me link).",
    "➕ Grup Ekle":
        "➕ Add Group",
    "🔕 <b>Kapalı</b> — yeni çekiliş bildirimleri gönderilmiyor.":
        "🔕 <b>Off</b> — new giveaway notifications are not sent.",
    "Bildirim açıkken botun yayınladığı her yeni çekiliş için DM'den kısa bir bilgi alırsınız. İstediğiniz zaman kapatabilirsiniz; tercihiniz hatırlanır.":
        "While notifications are on, you get a short DM for every new giveaway the bot publishes. You can turn it off anytime; your preference is remembered.",
    "🛡 <b>Yetki Yönetimi</b>":
        "🛡 <b>Permission Management</b>",
    "Yetki modu <b>açık</b> olan grupta yalnızca yetkili listesindekiler çekiliş başlatabilir. Grup yöneticileri her zaman yetkilidir.":
        "In groups where permission mode is <b>on</b>, only people on the authorized list can start giveaways. Group admins are always authorized.",
    "Yönetmek istediğiniz grubu seçin:":
        "Select the group you want to manage:",
    "📊 <b>BOT DURUMU</b>":
        "📊 <b>BOT STATUS</b>",
    "🟢 Ortak gruplarınızdaki aktif çekiliş: ":
        "🟢 Active giveaways in your shared groups: ",
    "<i>Detaylar ve mesaj bağlantıları için aşağıdaki butona basın.</i>":
        "<i>Press the button below for details and message links.</i>",
    "⏳ Onay bekleyen: ":
        "⏳ Pending approval: ",
    "📦 Paket hazırlanıyor: ":
        "📦 Preparing package: ",
    "🚚 Kargo teslim bekleniyor: ":
        "🚚 Waiting for delivery: ",
    "🟢 Aktif çekiliş: ":
        "🟢 Active giveaways: ",
    "✅ Tamamlanan çekiliş: ":
        "✅ Completed giveaways: ",
    "👥 Toplam katılım: ":
        "👥 Total entries: ",
    "📅 Yeni çekilişler: <b>Açık</b> ✅":
        "📅 New giveaways: <b>Open</b> ✅",
    "📅 Yeni çekilişler: <b>Kapalı</b> (yılbaşı dönemi · 24 Aralık – 19 Ocak)":
        "📅 New giveaways: <b>Closed</b> (holiday season · 24 December – 19 January)",
    "📋 Çekilişleri Listele":
        "📋 List Giveaways",
    "🚫 Bu menü sadece bot yöneticisine aittir.":
        "🚫 This menu is only for the bot owner.",
    "⚠️ Çekiliş bulunamadı.":
        "⚠️ Giveaway not found.",
    "👥 <b>Grup:</b> ":
        "👥 <b>Group:</b> ",
    "🔒 <b>Katılım şartı:</b> ":
        "🔒 <b>Join requirement:</b> ",
    "⬅️ Çekilişlerim":
        "⬅️ My Giveaways",
    "✏️ <b>Aktif çekilişi düzenle</b>":
        "✏️ <b>Edit active giveaway</b>",
    "🌱 <b>Söz:</b> ":
        "🌱 <b>Quote:</b> ",
    "⏱ <b>Bitişi değiştir</b>":
        "⏱ <b>Change the end time</b>",
    "Mevcut bitiş: <b>Manuel (süre sınırı yok)</b>":
        "Current end: <b>Manual (no time limit)</b>",
    "Süre eklemek için bir butona basın veya yeni bitiş tarihini girin.":
        "Press a button to add a duration, or enter a new end date.",
    "📌 ✅ Çekiliş başlatabilirsiniz":
        "📌 ✅ You can start a giveaway",
    "⬅️ Gruplarım":
        "⬅️ My Groups",
    "🔧 <b>Yetki modu:</b> ":
        "🔧 <b>Permission mode:</b> ",
    "AÇIK 🔒":
        "ON 🔒",
    "KAPALI 🔓":
        "OFF 🔓",
    "<i>Yetki modu kapalıyken grup üyeleri çekiliş başlatabilir.</i>":
        "<i>When permission mode is off, group members can start giveaways.</i>",
    "🔓 Yetki Modunu Kapat":
        "🔓 Turn Permission Mode Off",
    "🔒 Yetki Modunu Aç":
        "🔒 Turn Permission Mode On",
    "➕ Yetkili Ekle":
        "➕ Add Authorized",
    "➖ Yetkili Çıkar":
        "➖ Remove Authorized",
    "➖ <b>Yetkili çıkar — ":
        "➖ <b>Remove admin — ",
    "Yetkisini kaldırmak istediğiniz kişiyi seçin:":
        "Select the person whose permission you want to remove:",
    "Botla ortak olduğunuz sohbetler listelenir. Görünmeyen bir grup/kanal için <b>Elle grup/kanal gir</b> seçeneğini kullanabilirsiniz.":
        "Chats you share with the bot are listed. For a hidden group/channel, use the <b>Enter group/channel manually</b> option.",
    "🔒 <i>(yetkiniz yok)</i> yazan sohbetlerde çekiliş başlatma yetkiniz bulunmuyor.":
        "In chats marked 🔒 <i>(no permission)</i>, you are not allowed to start giveaways.",
    "⏳ yazan sohbetlerde zaten aktif bir çekiliş var.":
        "Chats marked ⏳ already have an active giveaway.",
    "📣 Kanallarda botun <b>yönetici</b> ve mesaj gönderme yetkisi olması gerekir.":
        "In channels, the bot must be an <b>admin</b> with permission to send messages.",
    "📣 kanal, 👥 grup demektir.":
        "📣 means channel, 👥 means group.",
    "Aynı çekilişi birden çok gruba/kanala yayınlayabilirsiniz; katılımcı havuzu ortaktır.":
        "You can publish the same giveaway to multiple groups/channels; the participant pool is shared.",
    "⚠️ Ortak sohbet bulunamadı; ID, @kullanıcıadı veya t.me bağlantısı girebilirsiniz.":
        "⚠️ No shared chat found; you can enter an ID, @username or t.me link.",
    "Birden fazla grup/kanal seçebilirsiniz. Katılımcılar hangi gruptan katılırsa katılsın <b>aynı çekilişe</b> katılmış olur.":
        "You can select multiple groups/channels. No matter which group they join from, participants enter <b>the same giveaway</b>.",
    "👥 Grup: <b>":
        "👥 Group: <b>",
    "⬅️ Back (Grup Seç)":
        "⬅️ Back (Select Group)",
    "🏆 Asıl: ":
        "🏆 Main: ",
    "(Yedek yok)":
        "(no reserve)",
    "Çekilişin sonsuza kadar sürmemesi için bir süre seçmelisiniz. İsterseniz katılım limiti de ekleyebilirsiniz; hangisi önce dolarsa çekiliş o zaman biter.":
        "You must choose a duration so the giveaway does not run forever. You can also add an entry limit; the giveaway ends when either one is reached first.",
    "⏱ Dakika":
        "⏱ Minutes",
    "🕘 Saat":
        "🕘 Hours",
    "📅 Tarih & Saat":
        "📅 Date & Time",
    "⏱ + 🎯 Süre ve limit":
        "⏱ + 🎯 Duration and limit",
    "⏱ <b>Süre türünü seçin</b>":
        "⏱ <b>Choose the duration type</b>",
    "Süre dolunca veya limit dolunca çekiliş biter.":
        "The giveaway ends when the duration runs out or the limit is reached.",
    "⏱ <b>Kaç dakika sürsün?</b>":
        "⏱ <b>How many minutes?</b>",
    "🕘 <b>Kaç saat sürsün?</b>":
        "🕘 <b>How many hours?</b>",
    "🎯 <b>Katılım limiti kaç kişi olsun?</b>":
        "🎯 <b>What should the entry limit be?</b>",
    "Limit en az asıl + yedek sayısı kadar olmalı (en az <b>1</b>).":
        "The limit must be at least the number of main + reserve winners (minimum <b>1</b>).",
    "Örneğin VDSL/fiber gibi bir altyapı sorusu sorabilirsiniz. Birincil seçeneği işaretleyenler kura havuzunda öncelikli olur.":
        "For example, you can ask about the connection type (VDSL/fiber). Those who pick the primary option get priority in the draw pool.",
    "❓ <b>Katılım sorusu:</b>":
        "❓ <b>Entry question:</b>",
    "<b>Seçenekler:</b>":
        "<b>Options:</b>",
    "(henüz yok)":
        "(none yet)",
    "En az 2 seçenek ekleyin. Buton metinleri kısa olmalı.":
        "Add at least 2 options. Button texts should be short.",
    "⭐ <b>Hangi seçenek birincil hedef?</b>":
        "⭐ <b>Which option is the primary target?</b>",
    "Bu seçeneği işaretleyenler kura havuzunda önce değerlendirilir. Yeterli kişi yoksa kalan kazananlar diğer seçeneklerden tamamlanır.":
        "Those who pick this option are evaluated first in the draw pool. If there are not enough, the remaining winners are completed from the other options.",
    "⬅️ Seçeneklere dön":
        "⬅️ Back to options",
    "🧮 <b>Kura sırası</b>":
        "🧮 <b>Draw order</b>",
    "Birincil seçeneği işaretleyenler her zaman ilk sırada, daha önce kazanmış olanlar ise her zaman en sonda yer alır.":
        "Those who pick the primary option always come first, and those who have won before always come last.",
    "Peki <b>diğer seçenekleri seçenler</b> ile <b>hiç yanıt vermeyenler</b> arasındaki sıra ne olsun?":
        "What about the order between those who pick <b>other options</b> and those who <b>did not answer at all</b>?",
    "↔️ Diğer cevaplar önce":
        "↔️ Other answers first",
    "❔ Cevapsızlar önce":
        "❔ Unanswered first",
    "🚪 <b>Sonradan gelenler</b>":
        "🚪 <b>Late joiners</b>",
    "Sonradan gelenler katılsın mı?":
        "Should late joiners be able to enter?",
    "✅ <b>Evet</b> — sonradan gelenler normal katılımcı gibi kuraya girer.":
        "✅ <b>Yes</b> — late joiners enter the draw like normal participants.",
    "🚫 <b>Hayır</b> — sonradan gelenler en sonda değerlendirilir.":
        "🚫 <b>No</b> — late joiners are evaluated last.",
    "✅ Evet — katılabilir":
        "✅ Yes — can enter",
    "🚫 Hayır — katılmasın (en sonda)":
        "🚫 No — not allowed (evaluated last)",
    "Sonradan gelenler katılabilir.":
        "Late joiners can enter.",
    "Sonradan gelenler en sonda değerlendirilecek.":
        "Late joiners will be evaluated last.",
    "🚪 <b>Sonradan gelenler:</b> ":
        "🚪 <b>Late joiners:</b> ",
    "⏰ <b>Çekiliş hatırlatması</b>":
        "⏰ <b>Giveaway reminder</b>",
    "🏁 <b>Durum:</b> Sonuç açıklandı — henüz tamamlanmadı":
        "🏁 <b>Status:</b> Results announced — not completed yet",
    "🏆 <b>Onay bekleyen:</b> ":
        "🏆 <b>Awaiting approval:</b> ",
    "📦 <b>Kargo:</b> teslim bekliyor":
        "📦 <b>Shipping:</b> waiting for delivery",
    "📋 <b>Detay</b> butonundan kazananları onaylayabilir, kargo adımını yürütebilir, yeniden kura çekebilir veya çekilişi iptal edebilirsiniz.":
        "Use the 📋 <b>Details</b> button to approve winners, run the shipping step, redraw or cancel the giveaway.",
    "<i>Bu hatırlatma günde bir kez, çekilişi başlattığınız saatte gönderilir.</i>":
        "<i>This reminder is sent once a day, at the hour you started the giveaway.</i>",
    "📋 Detay":
        "📋 Details",
    "<b>Durum:</b> ":
        "<b>Status:</b> ",
    "Kargo Teslim Edildi":
        "Delivered",
    "Kargo Teslim Bekleniyor":
        "Awaiting delivery",
    "Paket Hazırlanıyor":
        "Package being prepared",
    "👣 <b>Sonradan gelen:</b> ":
        "👣 <b>Late joiners:</b> ",
    "⬅️ Birincil seçeneğe dön":
        "⬅️ Back to primary option",
    "🌱 <b>Çekilişe bir ayet / hadis / özdeyiş eklemek ister misiniz?</b>":
        "🌱 <b>Do you want to add a verse / hadith / quote to the giveaway?</b>",
    "Butonlardan seçebilir veya metin yazarak arayabilirsiniz. Yazdığınız metin kayıtlı bir sözle eşleşirse onayınız istenir. Atlarsanız rastgele söz eklenir.":
        "You can pick from the buttons or search by typing. If the text you type matches a saved quote, your confirmation is requested. If you skip, a random quote will be added.",
    "Varsayılan paneli kullanabilir veya bu DM'de özel bir metin/fotoğraf gönderebilirsiniz. Gönderdiğiniz içerik gruba çekiliş mesajı olarak aktarılır.":
        "You can use the default panel or send a custom text/photo in this DM. What you send is forwarded to the group as the giveaway message.",
    "🤝 <b>Sponsor eklemek ister misiniz?</b>":
        "🤝 <b>Do you want to add a sponsor?</b>",
    "Sponsor; ödülü sağlayan kişi veya kurumdur. Çekiliş mesajında <b>Düzenleyen</b> satırının hemen altında görünür. Çekilişi yine siz başlatır ve yönetirsiniz.":
        "A sponsor is the person or organization providing the prize. It appears right below the <b>Organizer</b> line in the giveaway message. You still start and manage the giveaway.",
    "İsim, @kullanıcı adı veya bağlantı yazabilirsiniz. Sponsor zorunlu değildir.":
        "You can enter a name, @username or link. A sponsor is optional.",
    "Katılımcıların üye olması gereken kanal/gruplar (en fazla 5).":
        "Channels/groups participants must join (maximum 5).",
    "⚠️ Botun o kanal/grupta <b>yönetici</b> olması gerekir; değilse üyelik kontrol edilemez ve şart eklenmez.":
        "⚠️ The bot must be an <b>admin</b> in that channel/group; otherwise membership cannot be checked and the requirement is not added.",
    "<b>Şartlar:</b>":
        "<b>Requirements:</b>",
    "<i>(şart yok)</i>":
        "<i>(no requirements)</i>",
    "⭕ <b>Kapalı</b> — kargo bilgisi istenmeyecek.":
        "⭕ <b>Off</b> — shipping info will not be requested.",
    "👤 <b>Düzenleyen:</b> ":
        "👤 <b>Organizer:</b> ",
    "🌱 Söz <b>seçin</b>":
        "🌱 <b>Choose</b> a quote",
    "(Bu kategoride kayıt yok)":
        "(No entries in this category)",
    "Onaylarsanız çekiliş mesajında görünür.":
        "If you confirm, it will appear in the giveaway message.",
    "💡 <b>Hangi kategoriye öneri göndermek istersiniz?</b>":
        "💡 <b>Which category do you want to send a suggestion to?</b>",
    "Öneriniz bot sahibine iletilir; onaylanırsa sözler listesine eklenir ve size DM'den bilgi verilir.":
        "Your suggestion is sent to the bot owner; if approved, it is added to the quotes list and you are informed via DM.",
    "🔒 <b>Katılım şartı</b>":
        "🔒 <b>Join requirement</b>",
    "Çekilişe katılmak için şu kanal/gruplara üye olmalısın:":
        "To join the giveaway, you must be a member of these channels/groups:",
    "Katıldıktan sonra <b>✅ Üyeliği Kontrol Et</b> butonuna bas.":
        "After joining, press the <b>✅ Check Membership</b> button.",
    "🔒 <b>Katılım şartı:</b> şu kanal/gruplara katılmalısın:":
        "🔒 <b>Join requirement:</b> you must join these channels/groups:",
    "<i>Katıldıktan sonra '✅ Üyeliği Kontrol Et' butonuna bas.</i>":
        "<i>After joining, press the '✅ Check Membership' button.</i>",
    "🚀 <b>Yeni sürüm: v":
        "🚀 <b>New version: v",
    "<b>🔗 Telegram dışı bağlantı için onay</b>":
        "<b>🔗 Confirm non-Telegram link</b>",
    "Manuel kazanan eklerken Telegram mesajı olmayan bir bağlantı gönderilirse bot uyarıyor.":
        "When adding a winner manually, the bot warns if the link is not a Telegram message link.",
    "• t.me mesaj bağlantısı olmayan adreslerde \"Bu bir Telegram mesaj bağlantısı değil\" uyarısı çıkar":
        "• For addresses that are not t.me message links, a \"This is not a Telegram message link\" warning appears",
    "• ✅ Yine de Ekle ile harici bağlantı da kaydedilebilir, ⏭️ Atla ile geçilir":
        "• ✅ Add Anyway lets you save an external link, ⏭️ Skip passes it",
    "• Geçerli t.me bağlantısı doğrudan kaydedilir, çekiliş adı otomatik bulunur":
        "• A valid t.me link is saved directly and the giveaway name is found automatically",
    "• Bağlantı, kazananın @kullanıcıadının yanında tıklanabilir olarak görünür":
        "• The link appears clickable next to the winner's @username",
    "Sürüm notları ve değişiklikler":
        "Release notes and changes",
    "🤖 Çekilişleri butonlarla yönetin.":
        "🤖 Manage giveaways with buttons.",
    "Tahmini açılış: ":
        "Estimated opening: ",
    "🎁 <b>Çekiliş:</b> ":
        "🎁 <b>Giveaway:</b> ",
    "🔧 Durum: Normal ✅":
        "🔧 Status: Normal ✅",
    "🔧 Durum: <b>BAKIMDA</b> (kalan ":
        "🔧 Status: <b>UNDER MAINTENANCE</b> (remaining ",
    "(oto kapanmaya ":
        "(auto-close in ",
    "📦 <b>Durum:</b> Kargo teslim edildi (arşiv)":
        "📦 <b>Status:</b> Shipping delivered (archive)",
    "✅ <b>Durum:</b> Sonuçlandı":
        "✅ <b>Status:</b> Finished",
    "🔔 <b>Durum:</b> Kazanan onayı bekliyor":
        "🔔 <b>Status:</b> Waiting for winner approval",
    "📌 Durum: ":
        "📌 Status: ",
    "Limitsiz":
        "Unlimited",
    "👥 <b>Yetkililer:</b>":
        "👥 <b>Authorized users:</b>",
    "Yetkililer:":
        "Authorized users:",
    "🔧 Durum: <b>BAKIMDA</b> (":
        "🔧 Status: <b>UNDER MAINTENANCE</b> (",
    "(kalan ":
        "(remaining ",
    "🎯 <b>Katılım Hedefi:</b>":
        "🎯 <b>Entry Goal:</b>",
    "Katılım Hedefi:":
        "Entry Goal:",
    "(Grup Seç)":
        "(Select Group)",
    "Grup Seç)":
        "Select Group)",
    "Çekilişe katılmak için bir seçenek seç:":
        "Choose an option to join the giveaway:",
    ", çekilişe katılmak için soruyu DM'den yanıtlaman gerekiyor.":
        ", you need to answer the question in DM to join the giveaway.",
    " çekilişe başarıyla katıldınız! 🎉":
        " you have successfully joined the giveaway! 🎉",
    "Sohbeti temiz tutmak için komutları kullandıktan sonra lütfen silelim.":
        "To keep the chat clean, please delete messages after using the commands.",
    "ℹ️ Çekiliş sonuçlandı; üyelik şartı kontrolü kapatıldı.":
        "ℹ️ The giveaway has concluded; the membership requirement check was turned off.",
    "Aktif / İşlem Bekleyen Çekilişleriniz (":
        "Your Active / Pending Giveaways (",
    " Adet):":
        " total):",
    "(Süresi Doldu - Onay Bekliyor 🔔)":
        "(Expired - Awaiting Approval 🔔)",
    "Onaylanacak Asıl: ":
        "Main winners to approve: ",
    "Çekiliş Paneline Git":
        "Go to Giveaway Panel",
    " çekilişi kazanmıştır. Hayırlı olsun inşallah! 🤲":
        " has won the giveaway. Congratulations! 🤲",
    "✍️ <b>Sponsor bilgisini yazın</b>\n\nÖrnek: <code>Ahmet Yılmaz</code>, <code>@ahmet</code> veya <code>t.me/ornek</code>\n\nYazdığınız metin çekiliş mesajında <b>Sponsor</b> satırında olduğu gibi görünür (otomatik bağlantıya çevrilmez).":
        "✍️ <b>Enter the sponsor info</b>\n\nExample: <code>John Doe</code>, <code>@john</code> or <code>t.me/example</code>\n\nYour text appears as-is in the <b>Sponsor</b> line of the giveaway message (not converted to a link).",
    "✍️ <b>Grup/kanal bilgisini gönderin</b>\n\nGrup/kanal ID'si (örn. <code>-1001234567890</code>), @kullanıcıadı veya <code>t.me/...</code> bağlantısı yazabilirsiniz.":
        "✍️ <b>Send the group/channel info</b>\n\nYou can enter the group/channel ID (e.g. <code>-1001234567890</code>), a @username or a <code>t.me/...</code> link.",
    "ℹ️ <b>Bu komutu çekiliş başlatmak istediğiniz grubun içinde yazın.</b>\n\nGruba gidip <code>/grupekle</code> yazdığınızda grup otomatik olarak listeye eklenir.":
        "ℹ️ <b>Send this command inside the group where you want to start the giveaway.</b>\n\nWhen you go to the group and send <code>/grupekle</code>, the group is added to the list automatically.",
    "✍️ <b>Şart kanal/grup bilgisini gönderin</b>\n\n@kullanıcıadı, grup/kanal ID'si veya <code>t.me/...</code> bağlantısı.\n⚠️ Botun orada yönetici olması gerekir; üye olması yetmez.":
        "✍️ <b>Send the requirement channel/group info</b>\n\n@username, group/channel ID or <code>t.me/...</code> link.\n⚠️ The bot must be an admin there; being a member is not enough.",
    "✍️ <b>Grup bilgisini gönderin</b>\n\nGrup ID'si (örn. <code>-1001234567890</code>), @kullanıcıadı veya <code>t.me/...</code> bağlantısı yazabilirsiniz.":
        "✍️ <b>Send the group info</b>\n\nYou can enter the group ID (e.g. <code>-1001234567890</code>), a @username or a <code>t.me/...</code> link.",
    "🤖 <b>Botu özelden kullanın.</b>\n\nTüm işlemler DM'deki butonlarla yapılır: çekiliş oluşturma, iptal, yeniden kura, kazanan listesi ve daha fazlası.":
        "🤖 <b>Use the bot in private.</b>\n\nEverything works with buttons in DM: creating giveaways, cancelling, redraws, winner lists and more.",
    "🛑 <b>SON ONAY (2/2)</b>\n\nOnaylanmış kazananlar geçersiz sayılacak, kısa duyurular kaldırılacak ve kura baştan çekilecek.\n\nBu işlem geri alınamaz.":
        "🛑 <b>FINAL CONFIRMATION (2/2)</b>\n\nApproved winners will be invalidated, short announcements will be removed and the draw will be done again from scratch.\n\nThis action cannot be undone.",
    "✍️ <b>Fotoğraf için metin girin</b>\n\nGönderdiğiniz fotoğrafın altında görünecek metni yazın. Metni gönderdikten sonra kurulum özetine geçilecek.":
        "✍️ <b>Enter the caption for the photo</b>\n\nWrite the text that will appear below the photo you sent. After sending it, you will continue to the setup summary.",
    "⏳ <b>Zaman makinesi mi icat ettin?</b>\nEksi (-) değerli çekiliş yapamıyoruz maalesef, lütfen ileri bir zaman veya pozitif bir sayı gir! 🏎️💨":
        "⏳ <b>Did you invent a time machine?</b>\nWe cannot run a giveaway in negative (-) time, please enter a future time or a positive number! 🏎️💨",
    "⚠️ <b>Grup bulunamadı.</b>\n\nGrup ID'si (örn. <code>-1001234567890</code>), @kullanıcıadı veya <code>t.me/...</code> bağlantısı gönderin.":
        "⚠️ <b>Group not found.</b>\n\nSend the group ID (e.g. <code>-1001234567890</code>), a @username or a <code>t.me/...</code> link.",
    "✅ <b>Öneriniz bot sahibine iletildi.</b>\n\nİncelendikten sonra sonuç size DM'den bildirilecek. Onaylanırsa öneri sözü listeye eklenir.":
        "✅ <b>Your suggestion was sent to the bot owner.</b>\n\nYou will be notified via DM after it is reviewed. If approved, the suggested quote is added to the list.",
    "⚠️ <b>YENİDEN KURA (1/2)</b>\n\nBu çekiliş yeniden çekilecek.\nOnaylanmış kazananlar geçersiz sayılacak.\n\nDevam etmek istiyor musun?":
        "⚠️ <b>REDRAW (1/2)</b>\n\nThis giveaway will be drawn again.\nApproved winners will be invalidated.\n\nDo you want to continue?",
    "🔄 <b>Yeniden kura</b>\n\nAynı katılımcı havuzundan yeniden çekilecek. Onaylanmış kazananlar geçersiz sayılacak. Devam edilsin mi?":
        "🔄 <b>Redraw</b>\n\nThe draw will be repeated from the same participant pool. Approved winners will be invalidated. Continue?",
    "✍️ <b>Çekiliş mesajı için metin veya fotoğraf gönderin.</b>\n\nGönderdiğiniz içerik grupta çekiliş mesajı olarak kullanılacak.":
        "✍️ <b>Send text or a photo for the giveaway message.</b>\n\nWhat you send will be used as the giveaway message in the group.",
    "📦 <b>Kargo teslimi</b>\n\nÇekiliş <b>teslim edildi</b> olarak işaretlenecek ve aktif listeden düşecek. Onaylıyor musunuz?":
        "📦 <b>Shipping delivery</b>\n\nThe giveaway will be marked as <b>delivered</b> and removed from the active list. Do you confirm?",
    "📚 <b>Şimdi kaynağı yazın</b>\n\nÖrnek: <code>Nisa 34</code>, <code>Buhari</code> veya özdeyiş için <code>Atatürk</code>.":
        "📚 <b>Now enter the source</b>\n\nExample: <code>An-Nisa 34</code>, <code>Bukhari</code> or <code>Atatürk</code> for a quote.",
    "🕵️‍♂️ <b>Hooop, yavaş gel Neo!</b>\nAraya sıkıştırdığın o terminal komutlarını gördüm. Başka kapıya hacker bey! 😂☕":
        "🕵️‍♂️ <b>Whoa, easy there Neo!</b>\nI saw those terminal commands you slipped in. Try another door, Mr. Hacker! 😂☕",
    "🕒 <b>Yeni bitiş zamanını yazın</b>\n\nBiçim: <code>GG.AA.YYYY SS:DD</code>\nÖrnek: <code>25.05.2027 14:00</code>":
        "🕒 <b>Enter the new end time</b>\n\nFormat: <code>DD.MM.YYYY HH:MM</code>\nExample: <code>25.05.2027 14:00</code>",
    "⏹ <b>Çekilişi bitirmek üzeresiniz.</b>\n\nKura hemen çekilecek ve kazananlar açıklanacak. Onaylıyor musunuz?":
        "⏹ <b>You are about to end the giveaway.</b>\n\nThe draw will be held immediately and the winners announced. Do you confirm?",
    "✍️ <b>Yeni seçenek metnini yazın</b>\n\nÖrnek: <code>VDSL</code>, <code>Fiber</code>, <code>Diğer</code>":
        "✍️ <b>Enter the new option text</b>\n\nExample: <code>VDSL</code>, <code>Fiber</code>, <code>Other</code>",
    "✍️ <b>Önerilecek sözün metnini yazın</b>\n\nArdından kaynağını (örn. <code>Nisa 34</code>) gireceksiniz.":
        "✍️ <b>Enter the text of the quote to suggest</b>\n\nThen you will enter its source (e.g. <code>An-Nisa 34</code>).",
    "🎯 <b>Katılım limiti kaç kişi olsun?</b>\n\nLimit en az asıl + yedek sayısı kadar olmalı (en az <b>":
        "🎯 <b>How many entries should the limit be?</b>\n\nThe limit must be at least the number of main + reserve winners (minimum <b>",
    "✍️ <b>Kazanan listesine eklenecek kişinin @kullanıcıadını yazın.</b>\n\nÖrnek: <code>@ahmet</code>":
        "✍️ <b>Enter the @username of the person to add to the winners list.</b>\n\nExample: <code>@john</code>",
    "🚫 <b>Çekilişi iptal etmeye yetkiniz yok!</b> Sadece başlatan kişi veya adminler iptal edebilir.":
        "🚫 <b>You are not authorized to cancel the giveaway!</b> Only the organizer or admins can cancel it.",
    "⚠️ <b>Kişisel listenizi görebilmek için önce beni özelden (DM) başlatmanız gerekmektedir!</b>":
        "⚠️ <b>To see your personal list, you must first start me in private (DM)!</b>",
    "⚠️ <b>Çekiliş oluşturulamadı.</b>\nBotun grupta mesaj gönderme yetkisi olduğundan emin olun.":
        "⚠️ <b>The giveaway could not be created.</b>\nMake sure the bot has permission to send messages in the group.",
    "⚠️ <b>Rehberi gönderebilmem için önce beni özelden (DM) başlatmanız gerekmektedir!</b>":
        "⚠️ <b>To receive the guide, you must first start me in private (DM)!</b>",
    "❌ <b>Hiç katılımcı olmadığı için çekiliş iptal edildi. Mesajlar temizleniyor...</b>":
        "❌ <b>The giveaway was cancelled because there were no participants. Cleaning up messages...</b>",
    "\n\nBotun bu kanalda <b>yönetici</b> ve mesaj gönderme yetkisi olduğundan emin olun.":
        "\n\nMake sure the bot is an <b>admin</b> in this channel and has permission to send messages.",
    "✅ Bu çekilişe zaten katılmışsın. Kura sonucunu grup panelinden takip edebilirsin.":
        "✅ You have already joined this giveaway. You can follow the result from the group panel.",
    "✍️ <b>Katılım sorusunu yazın</b>\n\nÖrnek: <i>Hangi altyapıyı kullanıyorsunuz?</i>":
        "✍️ <b>Enter the entry question</b>\n\nExample: <i>Which connection type do you use?</i>",
    "ℹ️ <b>Bu komut kaldırıldı.</b>\nYetki yönetimi artık DM'deki menüden yapılıyor.":
        "ℹ️ <b>This command has been removed.</b>\nPermission management is now done from the DM menu.",
    "⚠️ Kazanan kişiye mesaj iletilemedi (DM kapalı ve grup gönderimi başarısız).":
        "⚠️ The message could not be delivered to the winner (DM closed and group delivery failed).",
    "⚠️ <b>Şu anda iptal edilecek aktif veya geçmiş bir çekiliş bulunmuyor!</b>":
        "⚠️ <b>There is no active or past giveaway to cancel right now!</b>",
    "⚠️ Lütfen <b>@kullanıcıadı</b> biçiminde yazın.\nÖrnek: <code>@ahmet</code>":
        "⚠️ Please write in <b>@username</b> format.\nExample: <code>@john</code>",
    "⚠️ Lütfen bir görsel gönderin veya <b>⏭️ Görseli Atla</b> butonuna basın.":
        "⚠️ Please send an image or press the <b>⏭️ Skip Image</b> button.",
    "\n\n⚠️ <i>Fotoğraf önizlemesi gösterilemedi; çekilişte kullanılacak.</i>":
        "\n\n⚠️ <i>The photo preview could not be shown; it will be used in the giveaway.</i>",
    "⚠️ Bu grupta onaylanacak Asıl Kazanan kalmadı veya aktif çekiliş yok.":
        "⚠️ No main winners left to approve in this group, or there is no active giveaway.",
    "⚠️ <b>Durumu gönderebilmem için önce bana özelden (DM) başlayın.</b>":
        "⚠️ <b>To receive the status, first start me in private (DM).</b>",
    "\n\n📦 Kargo bilgileriniz için lütfen bota özelden mesaj yazın: /start":
        "\n\n📦 For your shipping info, please message the bot in private: /start",
    "📅 <b>Tarih ve saat girin</b>\n\nÖrnek: <code>25.05.2027 14:00</code>":
        "📅 <b>Enter the date and time</b>\n\nExample: <code>25.05.2027 14:00</code>",
    "📦 Kargo teslim edildiği için bu çekilişte yeniden kura çekilemez.":
        "📦 The shipping was marked as delivered, so this giveaway cannot be redrawn.",
    "🚫 <b>Yeniden kurayı sadece çekilişi başlatan kişi çekebilir!</b>":
        "🚫 <b>Only the giveaway organizer can trigger a redraw!</b>",
    "⚠️ Bu çekiliş için katılımcı kaydı yok, yeniden kura çekilemez.":
        "⚠️ There is no participant record for this giveaway, so it cannot be redrawn.",
    "🚫 <b>Bu işlemi sadece çekilişi başlatan kişi yapabilir!</b>":
        "🚫 <b>Only the giveaway organizer can do this!</b>",
    "</b> adlı kullanıcı Kişisel Kazananlar listenizden silindi.":
        "</b> has been removed from your Personal Winners list.",
    "⚠️ Lütfen bir mesaja yanıt verin veya @kullaniciadi girin.":
        "⚠️ Please reply to a message or enter an @username.",
    "1/4 · <b>Ad Soyad</b>\nLütfen adınızı ve soyadınızı yazın.":
        "1/4 · <b>Full Name</b>\nPlease enter your first and last name.",
    "⚠️ <b>Sürüm duyurusu gönderilemedi.</b>\n\n🔖 Sürüm: <b>v":
        "⚠️ <b>The version announcement could not be sent.</b>\n\n🔖 Version: <b>v",
    "🚫 Bu çekilişi yalnızca başlatan kişi düzenleyebilir.":
        "🚫 Only the organizer can edit this giveaway.",
    "✍️ <b>Önerilecek sözün metnini yazın</b>\n\nKategori: ":
        "✍️ <b>Enter the text of the quote to suggest</b>\n\nCategory: ",
    "✅ Kişisel Kazananlar listeniz DM'den gönderilmiştir.":
        "✅ Your Personal Winners list has been sent via DM.",
    "🚫 <b>Bu alanda çekiliş başlatma yetkiniz yoktur!</b>":
        "🚫 <b>You are not authorized to start a giveaway here!</b>",
    "</b> zaten Kişisel Kazananlar Listenizde bulunuyor!":
        "</b> is already in your Personal Winners list!",
    "🔓 <b>Bakım modu otomatik kapatıldı.</b>\n📌 Sebep: ":
        "🔓 <b>Maintenance mode was turned off automatically.</b>\n📌 Reason: ",
    "🚫 <b>Bu komut sadece bot yöneticisine aittir!</b>":
        "🚫 <b>This command is only for the bot owner!</b>",
    "🚫 <b>Bu çekilişi sonlandırmaya yetkiniz yok!</b>":
        "🚫 <b>You are not authorized to end this giveaway!</b>",
    "✅ Detaylı rehber özel mesajınıza (DM) iletildi.":
        "✅ The detailed guide was sent to your private messages (DM).",
    "⚠️ Bu grupta onaylanacak Yedek Kazanan kalmadı.":
        "⚠️ No reserve winners left to approve in this group.",
    "🚫 <b>Bu işlemi yapmak için yetkiniz yoktur!</b>":
        "🚫 <b>You are not authorized to do this!</b>",
    "\n\n<i>Tekrar deneyin veya menüden vazgeçin.</i>":
        "\n\n<i>Try again or go back from the menu.</i>",
    "✍️ <b>Yedek kazanan sayısını yazın</b> (0-50):":
        "✍️ <b>Enter the number of reserve winners</b> (0-50):",
    "</b> Kişisel Kazananlar listenizde bulunamadı.":
        "</b> was not found in your Personal Winners list.",
    "✍️ <b>Asıl kazanan sayısını yazın</b> (1-50):":
        "✍️ <b>Enter the number of main winners</b> (1-50):",
    "⚠️ Bu çekiliş bağlantısı artık geçerli değil.":
        "⚠️ This giveaway link is no longer valid.",
    "⚠️ Asıl / yedek sayı geçerli bir rakam değil!":
        "⚠️ The main / reserve count is not a valid number!",
    "⚠️ Bu grupta sonuçlanmış çekiliş bulunamadı.":
        "⚠️ No finished giveaway found in this group.",
    "⏱ <b>Bitişi değiştir</b>\n\nMevcut bitiş: <b>":
        "⏱ <b>Change the end</b>\n\nCurrent end: <b>",
    "</b>, Kişisel Kazananlar listenize eklendi.":
        "</b>, added to your Personal Winners list.",
    "⚠️ Kargo firma adı veya takip linki eksik.":
        "⚠️ The shipping company name or tracking link is missing.",
    "⚠️ Asıl ve yedek sayıları negatif olamaz!":
        "⚠️ Main and reserve counts cannot be negative!",
    "🔧 <b>Bot Yönetimi</b>\n\n🔖 Sürüm: <b>":
        "🔧 <b>Bot Management</b>\n\n🔖 Version: <b>",
    "✏️ <b>Düzenlenecek alanı seçin:</b>":
        "✏️ <b>Select the field to edit:</b>",
    "⚠️ <b>Aktif çekiliş bulunamadı.</b>":
        "⚠️ <b>No active giveaway found.</b>",
    "✍️ <b>Yeni soru metnini yazın:</b>":
        "✍️ <b>Enter the new question text:</b>",
    "📭 Gösterilecek çekiliş bulunmuyor.":
        "📭 There is no giveaway to show.",
    "⚠️ Lütfen kargo firma adını yazın.":
        "⚠️ Please enter the shipping company name.",
    "\n\nArdından kaynağını gireceksiniz.":
        "\n\nThen you will enter its source.",
    "🛡 Yetki yönetimi için DM'e geçin:":
        "🛡 Go to DM for permission management:",
    "⏱ Hatırlatma aralığı ayarlandı: ":
        "⏱ Reminder interval set: ",
    "✍️ <b>Katılım limiti</b> (en az ":
        "✍️ <b>Entry limit</b> (at least ",
    "✅ Zaten bu çekilişe kayıtlısın.":
        "✅ You are already registered for this giveaway.",
    "✍️ <b>Kaç dakika?</b> (1-10080)":
        "✍️ <b>How many minutes?</b> (1-10080)",
    "✅ Bot durumu DM'den gönderildi.":
        "✅ Bot status was sent via DM.",
    "⚠️ Aktif çekiliş bulunamadı.":
        "⚠️ No active giveaway found.",
    "🚫 Bu çekiliş size ait değil.":
        "🚫 This giveaway does not belong to you.",
    "💡 <b>Yeni söz önerisi</b> (":
        "💡 <b>New quote suggestion</b> (",
    "✍️ <b>Kaç saat?</b> (1-720)":
        "✍️ <b>How many hours?</b> (1-720)",
    "</b> çekilişi iptal edildi.":
        "</b> giveaway was cancelled.",
    "📭 Kazanan listesi boş.":
        "📭 The winners list is empty.",
    "Varsayılan panele dön":
        "Back to default panel",
    "⚠️ Aktif çekiliş var!":
        "⚠️ There is an active giveaway!",
    "⏳ Yeniden kura için ":
        "⏳ For a redraw ",
    "👤 Öneren: ":
        "👤 Suggested by: ",
    " <b>seçin</b>":
        " <b>choose</b>",
    "🌱 Söz":
        "🌱 Quote",
    "<b>Grup:</b> ":
        "<b>Group:</b> ",
    "<b>Onaylanacak Asıl:</b>":
        "<b>Main winners to approve:</b>",
    "🏆 <b>Onaylanacak Asıl:</b>":
        "🏆 <b>Main winners to approve:</b>",
    "<b>Yedek:</b>":
        "<b>Reserves:</b>",
    "🔒 Önce şarttaki kanal/gruplara katıl, sonra 'Üyeliği Kontrol Et'e bas.":
        "🔒 First join the channels/groups in the requirement, then press 'Check Membership'.",
    "❓ Katılım sorusu gönderildi. Lütfen yanıtla.":
        "❓ The entry question was sent. Please answer it.",
    "⚠️ Katılım sorusu gönderilemedi. Lütfen tekrar dene.":
        "⚠️ The entry question could not be sent. Please try again.",
    "📋 Liste gönderiliyor...":
        "📋 Sending the list...",
    "Dil değiştirildi.":
        "Language changed.",
    "⛔ Bu soru başka bir katılımcıya ait. Kendi çekiliş panelinden '🎁 Katıl' butonuna basın.":
        "⛔ This question belongs to another participant. Press '🎁 Join' on your own giveaway panel.",
    "⚠️ Geçersiz seçenek!":
        "⚠️ Invalid option!",
    "⚠️ Çekilişi düzenleyen kişi çekilişe katılamaz!":
        "⚠️ The organizer cannot join their own giveaway!",
    "❌ Katılmak için kullanıcı adınız olmalı (@username).":
        "❌ You need a username (@username) to join.",
    "⚠️ Kayıt yapılamadı.":
        "⚠️ Registration failed.",
    "✅ Çekilişe katıldın! (":
        "✅ You joined the giveaway! (",
    "⚠️ Bu çekiliş artık mevcut değil.":
        "⚠️ This giveaway no longer exists.",
    "✅ Seçildi.":
        "✅ Selected.",
    "⚠️ İptal edilecek aktif veya onay bekleyen işlem bulunamadı!":
        "⚠️ No active or pending operation to cancel was found!",
    "🚫 Bu işlemi onaylamaya yetkiniz yok!":
        "🚫 You are not authorized to confirm this action!",
    "⚠️ İşlem süresi doldu veya geçersiz!":
        "⚠️ The operation timed out or is invalid!",
    "Lütfen son onayı verin.":
        "Please give the final confirmation.",
    "⚠️ İptal edilecek kayıt bulunamadı!":
        "⚠️ No record to cancel was found!",
    "❌ İptal işlemi vazgeçildi.":
        "❌ The cancel operation was abandoned.",
    "⚠️ Bu grupta aktif sonuç verisi bulunamadı!":
        "⚠️ No active result data was found in this group!",
    " kazanan onaylandı. İşleniyor...":
        " winner approved. Processing...",
    "⚠️ Bu grupta çekiliş kaydı bulunamadı!":
        "⚠️ No giveaway record was found in this group!",
    "\nArdından kaynağını gireceksiniz.":
        "\nThen you will enter its source.",
    "✍️ <b>Söz / ayet ara</b>\n\n":
        "✍️ <b>Search quote / verse</b>\n\n",
    "Örnek: ":
        "Example: ",
    "sözün bir parçasını yazın. Eşleşirse onayınız sorulur.":
        "type part of the quote. If it matches, you will be asked to confirm.",
    "🎁 Katıl  •  ":
        "🎁 Join  •  ",
    " Kişi":
        " People",
    "🤖 <b>Çekiliş Botu — Yardım</b>\n\n📋 Kullanım rehberi: DM'de <b>❓ Nasıl Kullanılır?</b> butonu.\n\n💬 Soru, hata bildirimi ve öneriler için destek grubumuza katılabilirsin:":
        "🤖 <b>Giveaway Bot — Help</b>\n\n📋 Usage guide: the <b>❓ How to Use?</b> button in DM.\n\n💬 Join our support group for questions, bug reports and suggestions:",
    "📋 <b>KULLANIM REHBERİ</b>\n<i>Bir maddeye dokun; ayrıntısı açılsın.</i>\n\n<blockquote expandable><b>🚀 Başlangıç</b>\nBota özelden <code>/start</code> yaz; ana menü açılır.\nSonrası hep butonlarla: komut yazmana gerek yok.</blockquote>\n\n<blockquote expandable><b>➕ Yeni Çekiliş</b>\nHedef grup/kanal → kazanan sayısı → süre → önizleme → başlat.\nSüre zorunlu; soru, söz, sponsor ve katılım şartı isteğe bağlıdır.\nBirden fazla gruba açarsan <b>katılımcı havuzu ortaktır</b>.\nGrup listede yoksa <b>👥 Gruplarım → ➕ Grup Ekle</b> ya da <b>✍️ Elle grup/kanal gir</b>.</blockquote>\n\n<blockquote expandable><b>📋 Çekilişlerim</b>\nÇekilişe dokun: <b>⏹ Bitir</b>, <b>🛑 İptal</b>, <b>🔄 Yeniden Kura</b>, <b>📦 Kargo Teslim Ettim</b>.\nKazanan onayı gruptaki sonuç mesajından ya da DM paneline gelir.</blockquote>\n\n<blockquote expandable><b>🏆 Kazananlarım</b>\nOnaylanan kazananlar otomatik eklenir.\n<b>➕ Kişi Ekle</b> / <b>➖ Kişi Çıkar</b> ile listeyi düzeltebilirsin.\nBuradaki kişiler sonraki çekilişlerde <b>en sonda</b> değerlendirilir.</blockquote>\n\n<blockquote expandable><b>👥 Gruplarım &amp; 🛡 Yetki Yönetimi</b>\n👥 Gruplarım: ortak gruplarını ve grup ID'lerini gösterir; <b>➕ Grup Ekle</b> ile yeni grup/kanal ekleyebilirsin.\n🛡 Yetki: <b>🔒 Yetki Modunu Aç</b> ile o grupta sadece yetkililer çekiliş başlatır.\n<b>➕ Yetkili Ekle</b> / <b>➖ Yetkili Çıkar</b> ile listeyi yönet; grup yöneticileri her zaman yetkilidir.</blockquote>\n\n<blockquote expandable><b>📊 Bot Durumu</b>\nSürüm, bakım durumu, aktif çekilişler ve onay bekleyenler tek ekranda.</blockquote>\n\n<blockquote expandable><b>🎁 Gruptaki Butonlar</b>\n<b>🎁 Katıl</b> → çekilişe katılım.\nKatılım sorusu seçenekleri → yanıtlama.\nSonuç mesajında <b>Asıl/Yedek Kazananı Onayla</b>; ayrıca yeniden kura ve iptal onayları.</blockquote>\n\n<blockquote expandable><b>💡 Ayet / Söz Öner</b>\nAyet, hadis veya özdeyiş önerisi gönder.\nBot sahibi onaylarsa listeye eklenir; sana DM'den haber verilir.</blockquote>\n\n<blockquote expandable><b>🔔 Bildirimler &amp; 🔧 Bot Yönetimi</b>\n<b>🔔 Bildirimler</b>: yeni çekilişleri DM'den haber almayı aç/kapat.\n<b>🔧 Bot Yönetimi</b> (bot sahibi): bakım aç/kapat.</blockquote>":
        "📋 <b>USAGE GUIDE</b>\n<i>Tap an item to expand it.</i>\n\n<blockquote expandable><b>🚀 Getting Started</b>\nSend <code>/start</code> to the bot privately; the main menu opens.\nAfter that it's all buttons: no commands needed.</blockquote>\n\n<blockquote expandable><b>➕ New Giveaway</b>\nTarget group/channel → winner count → duration → preview → start.\nDuration is required; question, quote, sponsor and join requirement are optional.\nIf you post to multiple groups, <b>the participant pool is shared</b>.\nIf your group isn't listed: <b>👥 My Groups → ➕ Add Group</b> or <b>✍️ Enter group/channel manually</b>.</blockquote>\n\n<blockquote expandable><b>📋 My Giveaways</b>\nTap a giveaway: <b>⏹ Finish</b>, <b>🛑 Cancel</b>, <b>🔄 Redraw</b>, <b>📦 Shipping Delivered</b>.\nWinner approval comes from the group result message or the DM panel.</blockquote>\n\n<blockquote expandable><b>🏆 My Winners</b>\nApproved winners are added automatically.\nFix the list with <b>➕ Add Person</b> / <b>➖ Remove Person</b>.\nPeople here are evaluated <b>last</b> in future giveaways.</blockquote>\n\n<blockquote expandable><b>👥 My Groups &amp; 🛡 Permissions</b>\n👥 My Groups: shows your shared groups and group IDs; add a new group/channel with <b>➕ Add Group</b>.\n🛡 Permissions: <b>🔒 Turn Permission Mode On</b> lets only authorized people start giveaways in that group.\nManage the list with <b>➕ Add Authorized</b> / <b>➖ Remove Authorized</b>; group admins are always authorized.</blockquote>\n\n<blockquote expandable><b>📊 Bot Status</b>\nVersion, maintenance status, active giveaways and pending approvals in one screen.</blockquote>\n\n<blockquote expandable><b>🎁 Group Buttons</b>\n<b>🎁 Join</b> → join the giveaway.\nEntry question options → answering.\n<b>Approve Main/Reserve Winner</b> on the result message; plus redraw and cancel confirmations.</blockquote>\n\n<blockquote expandable><b>💡 Suggest Verse / Quote</b>\nSend a verse, hadith or quote suggestion.\nIf the bot owner approves it, it's added to the list and you're notified via DM.</blockquote>\n\n<blockquote expandable><b>🔔 Notifications &amp; 🔧 Bot Management</b>\n<b>🔔 Notifications</b>: turn DM alerts for new giveaways on/off.\n<b>🔧 Bot Management</b> (bot owner): turn maintenance on/off.</blockquote>",
    "Özel Mesaj (DM)":
        "Direct Message (DM)",
    "<i>💬 Bot Özel Mesajında (DM) Başlatıldı</i>":
        "<i>💬 Started in the Bot's Private Message (DM)</i>",
    "\">Çekiliş Mesajına Git</a>":
        "\">Go to the Giveaway Message</a>",
    "<i>🔗 Mesaj bağlantısı bulunamadı</i>":
        "<i>🔗 Message link not found</i>",
    "Manuel Bitiş":
        "Manual End",
    "\n  ⏳ <b>Bitiş:</b> ":
        "\n  ⏳ <b>End:</b> ",
    "\n  🛑 <b>İptal:</b> DM → 📋 Çekilişlerim → bu çekiliş → İptal":
        "\n  🛑 <b>Cancel:</b> DM → 📋 My Giveaways → this giveaway → Cancel",
    "✅ <b>Sonuçlandı / Açıklandı</b>":
        "✅ <b>Finished / Announced</b>",
    "  🏆 <b>Tüm Kazananlar Onaylandı</b>":
        "  🏆 <b>All Winners Approved</b>",
    "Süresi Doldu - Onay Bekliyor 🔔":
        "Expired - Awaiting Approval 🔔",
    "📭 Size ait aktif veya onay bekleyen çekiliş bulunmuyor.":
        "📭 You have no active or pending giveaways.",
    "⚠️ Özel davet bağlantısıyla üyelik kontrol edilemez.\n@kullanıcıadı veya grup/kanal ID'si girin.":
        "⚠️ Membership cannot be checked with a private invite link.\nEnter a @username or group/channel ID.",
    "⚠️ Kanal/grup bulunamadı. @kullanıcıadı, ID veya t.me bağlantısı girin.":
        "⚠️ Channel/group not found. Enter a @username, ID or t.me link.",
    "🔒 <b>Şart olarak eklenecek kanal/grup</b>\n\nListeden seçin veya elle <code>@kullanıcıadı</code> / ID girin.\n⚠️ Botun o kanal/grupta <b>yönetici</b> olması gerekir; üye olması yetmez (üyelik sorgusu yalnızca yöneticiyken garanti edilir).":
        "🔒 <b>Channel/group to add as a requirement</b>\n\nPick one from the list or enter <code>@username</code> / ID manually.\n⚠️ The bot must be an <b>admin</b> in that channel/group; being a member is not enough (membership checks are only guaranteed for admins).",
    "✍️ Elle gir (@kullanıcıadı / ID)":
        "✍️ Enter manually (@username / ID)",
    "✅ Şart eklendi.":
        "✅ Requirement added.",
    "ℹ️ Bu kanal/grup zaten şart listesinde.":
        "ℹ️ This channel/group is already in the requirement list.",
    "⚠️ En fazla 5 kanal/grup ekleyebilirsiniz.":
        "⚠️ You can add at most 5 channels/groups.",
    "⚠️ Botun orada yönetici olması gerekir; üye olması yetmez.":
        "⚠️ The bot must be an admin there; being a member is not enough.",
    "📌 Yalnızca botun yönetici olduğu sohbetler listelenir.":
        "📌 Only chats where the bot is an admin are listed.",
    "🚫 Yönetici olmadığı sohbet sayısı: ":
        "🚫 Chats where the bot is not an admin: ",
    " (listelenmedi)":
        " (not listed)",
    "ℹ️ Listelenecek sohbet yok. Botu gruba/kanala yönetici olarak ekleyip tekrar deneyin veya elle girin.":
        "ℹ️ No chat to list. Add the bot as an admin in the group/channel and try again, or enter it manually.",
    "</b>: bot bu kanal/grupta yönetici değil.\nÜyelik kontrolü için botu yönetici yapıp tekrar ekleyin. Şart eklenmedi.":
        "</b>: the bot is not an admin in this channel/group.\nMake the bot an admin for the membership check and add the requirement again. Requirement not added.",
    "</b> için katılım bağlantısı bulunamadı.\n@kullanıcıadı olan bir kanal/grup girin.":
        "</b> has no join link.\nEnter a channel/group that has a @username.",
    "</b> (yaklaşık ":
        "</b> (approx. ",
    "En geç <b>":
        "At the latest <b>",
    "</b> itibarıyla otomatik açılacak (yaklaşık ":
        "</b> it opens automatically (approx. ",
    "🔧 <b>Bot şu anda bakımda.</b>\nGüncelleme çalışması yapılıyor; bu sırada yeni çekiliş başlatılamaz ve işlemler geçici olarak durduruldu.\n⏳ ":
        "🔧 <b>The bot is under maintenance.</b>\nAn update is in progress; new giveaways cannot be started and operations are temporarily paused.\n⏳ ",
    "\n✅ Aktif çekilişler etkilenmez, katılım devam eder.":
        "\n✅ Active giveaways are not affected; joining continues.",
    "\n✅ Aktif çekilişler etkilenmez, katılım devam eder.\n\n<i>🧹 Bu mesaj 1 dakika sonra silinecek.</i>":
        "\n✅ Active giveaways are not affected; joining continues.\n\n<i>🧹 This message will be deleted in 1 minute.</i>",
    "🔖 Sürüm: <b>":
        "🔖 Version: <b>",
    "✅ <b>Sonuçlandı</b>":
        "✅ <b>Finished</b>",
    " asıl / ":
        " main / ",
    "📋 <b>BOTUN YAPTIĞI TÜM ÇEKİLİŞLER</b>":
        "📋 <b>ALL GIVEAWAYS THE BOT HAS RUN</b>",
    "📋 <b>ORTAK GRUPLARINIZDAKİ ÇEKİLİŞLER</b>":
        "📋 <b>GIVEAWAYS IN YOUR SHARED GROUPS</b>",
    "⚠️ Bu grupta sonuçlanmış çekiliş kaydı bulunamadı.":
        "⚠️ No finished giveaway record was found in this group.",
    "📦 Bu çekiliş için kargo teslimi zaten işaretlenmiş.":
        "📦 Shipping delivery is already marked for this giveaway.",
    "⚠️ Önce tüm kazananları onaylamalısınız. Onay bekleyen: ":
        "⚠️ You must approve all winners first. Pending approval: ",
    "⚠️ Onaylanmış kazanan bulunmuyor.":
        "⚠️ There are no approved winners.",
    "📦 <b>KARGO TESLİM ÖZETİ</b>":
        "📦 <b>SHIPPING DELIVERY SUMMARY</b>",
    " kişi":
        " people",
    "✅ <b>Kargo teslim edildi olarak işaretlendi.</b>":
        "✅ <b>Marked as shipping delivered.</b>",
    "🎟️ <b>ÇEKİLİŞ PANELİ</b>":
        "🎟️ <b>GIVEAWAY PANEL</b>",
    "✅ Yeniden kura çekildi (":
        "✅ Redraw completed (",
    ". kez). Yeni sonuç mesajı gönderildi.":
        ". time). New result message sent.",
    "\n📅 <b>Bitiş Zamanı:</b> ":
        "\n📅 <b>End Time:</b> ",
    "\n⌛ <b>Süre Doldu!</b>":
        "\n⌛ <b>Time is up!</b>",
    "\n🎯 <b>Katılım Hedefi:</b> ":
        "\n🎯 <b>Entry Goal:</b> ",
    " kişi)":
        " people)",
    " kişi\n🏆 <b>Asıl:</b> ":
        " people\n🏆 <b>Main:</b> ",
    "\n\n🛑 <b>İptal Edildi (Katılımcı Yok). Birazdan silinecek...</b>":
        "\n\n🛑 <b>Cancelled (No Participants). Deleting shortly...</b>",
    "🛑 <b>İptal Edildi. Birazdan silinecek...</b>":
        "🛑 <b>Cancelled. Deleting shortly...</b>",
    "\n\n🎉 <b>Bu çekiliş sonuçlandı.</b>":
        "\n\n🎉 <b>This giveaway has concluded.</b>",
    "Katılım sorusu":
        "Entry question",
    "➡️ İptal İşlemine Devam Et (1/2)":
        "➡️ Continue with Cancellation (1/2)",
    "❌ Vazgeç":
        "❌ Abandon",
    "⚠️ <b>DİKKAT: Bu çekilişte kazananlar onaylanmıştır!</b>\n\nİptal etmek istediğinize emin misiniz? Devam etmek için aşağıdaki butona tıklayın:":
        "⚠️ <b>WARNING: Winners have been approved in this giveaway!</b>\n\nAre you sure you want to cancel? Click the button below to continue:",
    "🛑 Evet, Çekilişi İptal Et":
        "🛑 Yes, Cancel the Giveaway",
    "⚠️ <b>DİKKAT! Çekilişi İPTAL etmek üzeresiniz!</b>\n\nEğer bu işlemi tamamlarsanız çekiliş sonlandırılacaktır.\n\nOnaylamak için lütfen aşağıdaki butona tıklayın:":
        "⚠️ <b>WARNING! You are about to CANCEL the giveaway!</b>\n\nIf you complete this action the giveaway will be ended.\n\nPlease click the button below to confirm:",
    "\n\n<i>🧹 Sohbeti temiz tutmak için bu mesaj birazdan otomatik silinecektir.</i>":
        "\n\n<i>🧹 To keep the chat clean, this message will be deleted automatically shortly.</i>",
    "📋 <b>İPTAL EDİLECEK ÇEKİLİŞİ SEÇİN</b>\n\n":
        "📋 <b>SELECT THE GIVEAWAY TO CANCEL</b>\n\n",
    "\n\nAşağıdaki butonlardan birini seçerek normal iptal adımlarına devam edebilirsiniz.":
        "\n\nYou can continue with the normal cancellation steps by choosing one of the buttons below.",
    "\n\n<i>İlk ":
        "\n\n<i>First ",
    " çekiliş gösteriliyor (toplam ":
        " giveaways are shown (total ",
    "\n\n⚠️ Yöneticisi olduğunuz ortak grup bulunamadı.\nGruba <code>/start</code> yazıp tekrar deneyin.":
        "\n\n⚠️ No shared group where you are an admin was found.\nSend <code>/start</code> in the group and try again.",
    "<i>(henüz yetkili yok)</i>":
        "<i>(no authorized user yet)</i>",
    "</b>\n\nYetki vermek istediğiniz kullanıcının <b>@kullanıcıadını</b> yazın.\nÖrnek: <code>@ahmet</code>":
        "</b>\n\nEnter the <b>@username</b> of the user you want to authorize.\nExample: <code>@john</code>",
    "Duyuru içeriği tanımlı değil.":
        "Announcement content is not defined.",
    " duyurusu zaten gönderildi.":
        " announcement was already sent.",
    " duyurusu kanala gönderildi.":
        " announcement was sent to the channel.",
    "⚠️ Duyuru gönderilemedi: ":
        "⚠️ The announcement could not be sent: ",
    "🏆 Asıl kazanan (":
        "🏆 Main winner (",
    " kişi\n":
        " people\n",
    "⚠️ Asıl kazanan sayısı 1 ile 50 arasında olmalı.":
        "⚠️ The number of main winners must be between 1 and 50.",
    "⚠️ Asıl + yedek (":
        "⚠️ Main + reserve (",
    ") katılım hedefini (":
        ") cannot exceed the entry goal (",
    ") aşamaz.":
        ").",
    "✅ Asıl kazanan sayısı <b>":
        "✅ The number of main winners was updated to <b>",
    "</b> olarak güncellendi.":
        "</b>.",
    "⚠️ Yedek kazanan sayısı 0 ile 50 arasında olmalı.":
        "⚠️ The number of reserve winners must be between 0 and 50.",
    "✅ Yedek kazanan sayısı <b>":
        "✅ The number of reserve winners was updated to <b>",
    "⚠️ Katılım hedefi 0 veya daha büyük bir sayı olmalı.":
        "⚠️ The entry goal must be 0 or a greater number.",
    "⚠️ Katılım hedefi en az <b>":
        "⚠️ The entry goal must be at least <b>",
    "</b> olmalı.":
        "</b>.",
    "⚠️ Şu an <b>":
        "⚠️ There are currently <b>",
    "</b> katılımcı var; hedef bundan küçük olamaz.":
        "</b> participants; the goal cannot be less than this.",
    "✅ Katılım hedefi kaldırıldı (limitsiz).":
        "✅ Entry goal removed (unlimited).",
    "✅ Katılım hedefi <b>":
        "✅ Entry goal updated to <b>",
    "</b> kişi olarak güncellendi.":
        "</b> people.",
    "✅ Söz / ayet kaldırıldı.":
        "✅ Quote / verse removed.",
    "⚠️ Söz metni en fazla 400 karakter olabilir.":
        "⚠️ The quote text can be at most 400 characters.",
    "✅ Söz / ayet güncellendi.":
        "✅ Quote / verse updated.",
    "✅ Sponsor kaldırıldı.":
        "✅ Sponsor removed.",
    "✅ Sponsor güncellendi.":
        "✅ Sponsor updated.",
    "⚠️ Süre 1 ile 43200 dakika (30 gün) arasında olmalı.":
        "⚠️ Duration must be between 1 and 43200 minutes (30 days).",
    "✅ Bitiş <b>":
        "✅ End time extended by <b>",
    " dakika</b> uzatıldı. Yeni bitiş: ":
        " minutes</b>. New end: ",
    "⚠️ Geçersiz tarih. Gelecekte bir tarih girin: <code>25.05.2027 14:00</code>":
        "⚠️ Invalid date. Enter a future date: <code>25.05.2027 14:00</code>",
    "✅ Bitiş: <b>":
        "✅ End: <b>",
    "Manuel (süre sınırı yok)":
        "Manual (no time limit)",
    "🏆 <b>Asıl kazanan sayısı</b>":
        "🏆 <b>Number of main winners</b>",
    "1 ile 50 arasında bir sayı yazın. Örnek: <code>3</code>":
        "Enter a number between 1 and 50. Example: <code>3</code>",
    "🎖 <b>Yedek kazanan sayısı</b>":
        "🎖 <b>Number of reserve winners</b>",
    "0 ile 50 arasında bir sayı yazın. Örnek: <code>2</code>":
        "Enter a number between 0 and 50. Example: <code>2</code>",
    "🎯 <b>Katılım hedefi</b>":
        "🎯 <b>Entry goal</b>",
    "Bir sayı yazın. <code>0</code> yazarsanız limit kaldırılır.":
        "Enter a number. If you enter <code>0</code>, the limit is removed.",
    "🌱 <b>Söz / ayet</b>":
        "🌱 <b>Quote / verse</b>",
    "Söz metnini veya aramasını yazın":
        "Type the quote text or search for it",
    " (örn. ":
        " (e.g. ",
    ".\nKaldırmak için <code>sil</code> yazın.":
        ".\nTo remove it, type <code>sil</code>.",
    "Sponsor metnini yazın (en fazla 80 karakter).\nKaldırmak için <code>sil</code> yazın.":
        "Type the sponsor text (max 80 characters).\nTo remove it, type <code>sil</code>.",
    "\n\n📭 Size ait aktif veya onay bekleyen çekiliş bulunmuyor.":
        "\n\n📭 You have no active or pending giveaways.",
    "<i>(liste boş)</i>":
        "<i>(list is empty)</i>",
    "🎯 <b>Hangi çekilişin katılımcılarından seçmek istersiniz?</b>":
        "🎯 <b>Which giveaway's participants do you want to pick from?</b>",
    "</b>\n\nListeye eklemek istediğiniz kişiye dokunun:":
        "</b>\n\nTap the person you want to add to the list:",
    "⚠️ Bu çekilişte katılımcı kaydı yok.":
        "⚠️ There is no participant record in this giveaway.",
    "\n\n📭 Henüz grup bulunamadı.":
        "\n\n📭 No groups found yet.",
    "✅ Çekiliş başlatabilirsiniz":
        "✅ You can start a giveaway",
    "\n\n⚠️ Bot bu grupta değil veya siz üye görünmüyorsunuz.":
        "\n\n⚠️ The bot is not in this group or you do not appear to be a member.",
    "🔧 Bakımda":
        "🔧 In maintenance",
    "🔧 15 dk Bakım":
        "🔧 15 min Maintenance",
    "🔓 Bakımı Kapat":
        "🔓 Turn Off Maintenance",
    "📣 Sürüm duyurusu gönder":
        "📣 Send version announcement",
    "📣 Duyuruyu yenile (sil+gönder)":
        "📣 Resend announcement (delete+send)",
    "📣 Son kanal duyurusu":
        "📣 Last channel announcement",
    "💾 Boş alan: ":
        "💾 Free space: ",
    "💾 <b>Router diski azalıyor</b>":
        "💾 <b>Router disk is running low</b>",
    "Boş alan: <b>":
        "Free space: <b>",
    " (eşik ":
        " (threshold ",
    "Disk tamamen dolarsa cihaz yeniden başlatıldığında fabrika ayarında açılır.":
        "If the disk fills up completely, the device boots to factory defaults after a restart.",
    "Çözüm: PC'den <code>araclar/deploy.ps1</code> çalıştırın; ":
        "Fix: run <code>araclar/deploy.ps1</code> from the PC; ",
    "eski yedekleri kendisi budar.":
        "it prunes old backups automatically.",
    "henüz yok":
        "none yet",
    "✅ Evet, Yeniden Çek":
        "✅ Yes, Redraw",
    "Çekilişler artık DM'deki ➕ Yeni Çekiliş butonuyla başlatılıyor.":
        "Giveaways are now started with the ➕ New Giveaway button in DM.",
    "Çekiliş listeniz DM'deki 📋 Çekilişlerim menüsünde.":
        "Your giveaway list is in the 📋 My Giveaways menu in DM.",
    "İptal: DM → 📋 Çekilişlerim → çekiliş → 🛑 Çekilişi İptal Et.":
        "Cancel: DM → 📋 My Giveaways → giveaway → 🛑 Cancel Giveaway.",
    "Bitirme: DM → 📋 Çekilişlerim → çekiliş → ⏹ Çekilişi Bitir.":
        "Finish: DM → 📋 My Giveaways → giveaway → ⏹ Finish Giveaway.",
    "Yeniden kura: DM → 📋 Çekilişlerim → çekiliş → 🔄 Yeniden Kura.":
        "Redraw: DM → 📋 My Giveaways → giveaway → 🔄 Redraw.",
    "Kargo teslimi: Grupta kanıt mesajına yanıt olarak /kargoteslim yazın veya DM → 📋 Çekilişlerim → çekiliş → 📦 Kargo Teslim Ettim.":
        "Shipping delivery: Reply to the proof message in the group with /kargoteslim, or DM → 📋 My Giveaways → giveaway → 📦 Shipping Delivered.",
    "Kazanan listeniz DM'deki 🏆 Kazananlarım menüsünde.":
        "Your winners list is in the 🏆 My Winners menu in DM.",
    "Kişi ekleme: DM → 🏆 Kazananlarım → ➕ Kişi Ekle.":
        "Add person: DM → 🏆 My Winners → ➕ Add Person.",
    "Kişi çıkarma: DM → 🏆 Kazananlarım → ➖ Kişi Çıkar.":
        "Remove person: DM → 🏆 My Winners → ➖ Remove Person.",
    "Bot durumu DM'deki 📊 Bot Durumu menüsünde.":
        "Bot status is in the 📊 Bot Status menu in DM.",
    "Yetki yönetimi DM'deki 🛡 Yetki Yönetimi menüsünde.":
        "Permission management is in the 🛡 Permission Management menu in DM.",
    "Bakım yönetimi DM'deki 🔧 Bot Yönetimi menüsünde (bot sahibi).":
        "Maintenance management is in the 🔧 Bot Management menu in DM (bot owner).",
    "Kazanan onayı gruptaki sonuç mesajının butonlarıyla yapılır.":
        "Winner approval is done with the buttons on the result message in the group.",
    "Yedek kazanan onayı gruptaki sonuç mesajının butonlarıyla yapılır.":
        "Reserve winner approval is done with the buttons on the result message in the group.",
    "Kullanım rehberi DM'de: ❓ Nasıl Kullanılır?":
        "Usage guide in DM: ❓ How to Use?",
    "🤖 DM'de Aç":
        "🤖 Open in DM",
    "Kurulum bulunamadı.":
        "Setup not found.",
    "Grup/kanal ID'si negatif sayı olmalıdır.":
        "Group/channel ID must be a negative number.",
    "Geçersiz grup/kanal.":
        "Invalid group/channel.",
    "Grup/kanal bulunamadı veya bot orada değil.":
        "Group/channel not found or the bot is not there.",
    "Bu sohbette zaten aktif bir çekiliş var.":
        "There is already an active giveaway in this chat.",
    "Bu sohbet zaten seçili.":
        "This chat is already selected.",
    "En fazla 10 grup/kanal seçebilirsiniz.":
        "You can select at most 10 groups/channels.",
    "Bot bu kanalda yönetici değil; mesaj gönderemez.":
        "The bot is not an admin in this channel; it cannot send messages.",
    "Bu sohbette çekiliş başlatma yetkiniz yok.":
        "You are not authorized to start a giveaway in this chat.",
    "✅ <b>Seçilen söz:</b> ":
        "✅ <b>Selected quote:</b> ",
    "\n\nBaşka bir söz seçmek için kategorilerden devam edebilirsiniz.":
        "\n\nYou can keep browsing the categories to choose another quote.",
    " kayıt":
        " records",
    "Bu <b>yazarak seçtiğiniz söz/ayet/hadis</b> doğru mu?":
        "Is this <b>the quote/verse/hadith you chose by typing</b> correct?",
    "Bu <b>buton ile seçtiğiniz söz/ayet/hadis</b> doğru mu?":
        "Is this <b>the quote/verse/hadith you chose with the button</b> correct?",
    "✅ <b>Öneri Ayetiniz eklenmiştir.</b>\nTeşekkürler!":
        "✅ <b>Your suggested verse has been added.</b>\nThank you!",
    "✅ Öneri onaylandı ve listeye eklendi.":
        "✅ The suggestion was approved and added to the list.",
    "❌ <b>Öneri Ayetiniz eklenmemiştir.</b>\nTeşekkürler!":
        "❌ <b>Your suggested verse was not added.</b>\nThank you!",
    "❌ Öneri reddedildi.":
        "❌ The suggestion was rejected.",
    "🤝 <b>Seçilen sponsor:</b> ":
        "🤝 <b>Selected sponsor:</b> ",
    "✅ <b>Açık</b> — kazananlardan kargo bilgisi toplanacak.":
        "✅ <b>On</b> — shipping info will be collected from the winners.",
    "⬅️ Menü":
        "⬅️ Menu",
    "🔧 Bot bakımda. Bilgilendirme DM'den gönderildi.":
        "🔧 The bot is in maintenance. The notification was sent via DM.",
    "🔧 Bot bakımda. Bilgilendirme gruba yazıldı.":
        "🔧 The bot is in maintenance. The notification was posted in the group.",
    "\n\n🛑 <b>Bu çekiliş yönetici tarafından İPTAL EDİLDİ.</b>":
        "\n\n🛑 <b>This giveaway was CANCELLED by the organizer.</b>",
    "🛑 KESİNLİKLE İPTAL ET (2/2)":
        "🛑 DEFINITELY CANCEL (2/2)",
    "⚠️ <b>SON UYARI: Bu çekilişte kazananlar onaylanmış olmasına rağmen iptal etmek üzeresiniz!</b>\n\nBu işlem geri alınamaz. Onaylamak için aşağıdaki butona tıklayın:":
        "⚠️ <b>FINAL WARNING: You are about to cancel even though winners have been approved in this giveaway!</b>\n\nThis action cannot be undone. Click the button below to confirm:",
    "\n\n🛑 <b>Bu çekiliş kazananlar onaylanmış olsa bile yönetici tarafından İPTAL EDİLDİ.</b>":
        "\n\n🛑 <b>This giveaway was CANCELLED by the organizer even though winners were approved.</b>",
    "⚠️ Bu grupta onaylanacak Asıl Kazanan kalmadı.":
        "⚠️ No main winner left to approve in this group.",
    "🔄 KESİN ONAY: Yeniden Çek (2/2)":
        "🔄 FINAL CONFIRMATION: Redraw (2/2)",
    "🎉 Bu grupta çekiliş başlatabilirsiniz. DM'de <b>➕ Yeni Çekiliş</b> butonuyla başlayın.":
        "🎉 You can start a giveaway in this group. Start it with the <b>➕ New Giveaway</b> button in DM.",
    "⚠️ Bu grupta çekiliş başlatma yetkiniz görünmüyor. Grup yöneticisinden bot üzerinden yetki isteyebilirsiniz. Grup yine de listeye eklendi.":
        "⚠️ You do not appear to be authorized to start a giveaway in this group. You can ask the group admin for permission via the bot. The group was added to the list anyway.",
    "✅ <b>Grup kaydedildi.</b> Devamı DM'den: ":
        "✅ <b>Group saved.</b> Continue in DM: ",
    "\">bota özelden yazın</a>":
        "\">message the bot privately</a>",
    "bota özelden yazın":
        "message the bot privately",
    "✅ <b>Grup kaydedildi.</b> DM'den bilgilendirme için ":
        "✅ <b>Group saved.</b> For DM notifications ",
    "\">önce bota özelden başlayın</a>":
        "\">first start the bot privately</a>",
    "önce bota özelden /start yazın":
        "first send /start to the bot privately",
    "🔧 <b>Bakım modu açıldı.</b>\n⏳ Süre: ":
        "🔧 <b>Maintenance mode enabled.</b>\n⏳ Duration: ",
    " dakika (sonra otomatik kapanır)":
        " minutes (turns off automatically afterwards)",
    "🔧 <b>Bakım modu açıldı.</b>\n⏳ 15 dakika işlem olmazsa otomatik kapanır.":
        "🔧 <b>Maintenance mode enabled.</b>\n⏳ Turns off automatically if there is no activity for 15 minutes.",
    "🔓 <b>Bakım modu kapatıldı.</b> Bot normal çalışıyor.":
        "🔓 <b>Maintenance mode turned off.</b> The bot is running normally.",
    "🤖 <b>Çekiliş Botu'na hoş geldiniz!</b>\n\nAşağıdaki butonlarla çekilişi saniyeler içinde, komut yazmadan oluşturabilirsiniz.":
        "🤖 <b>Welcome to the Giveaway Bot!</b>\n\nWith the buttons below you can create a giveaway in seconds without typing any commands.",
    "🤖 DM'de Menüyü Aç":
        "🤖 Open the Menu in DM",
    "\n📨 Özet DM olarak gönderildi ve çekiliş aktif listenizden kaldırıldı.":
        "\n📨 The summary was sent via DM and the giveaway was removed from your active list.",
    "\n⚠️ Özet DM gönderilemedi. Botu özelden başlatıp tekrar deneyin.\n<i>Çekiliş yine de aktif listenizden kaldırıldı.</i>":
        "\n⚠️ The summary could not be sent via DM. Start the bot privately and try again.\n<i>The giveaway was still removed from your active list.</i>",
    "📭 Kişisel Kazananlar Listeniz şu an boş.":
        "📭 Your Personal Winners List is currently empty.",
    "📋 <b>Kişisel Kazananlar Listeniz:</b>\n\n":
        "📋 <b>Your Personal Winners List:</b>\n\n",
    "📩 <b>Katılım limitli çekiliş için DM zorunlu!</b>\n\nKatılım limitli çekilişlerde sizi günde bir kez hatırlatabilmem için önce bota özelden <b>/start</b> yazmanız gerekiyor.\n":
        "📩 <b>DM is required for giveaways with an entry limit!</b>\n\nTo be able to remind you once a day for giveaways with an entry limit, you first need to send <b>/start</b> to the bot privately.\n",
    "Ardından <code>/cekilis</code> komutunu tekrar gönderin.":
        "Then send the <code>/cekilis</code> command again.",
    "Çekiliş":
        "Giveaway",
    "Yönetici":
        "Administrator",
    " Adet)":
        " total)",
    "Onay Bekliyor":
        "Pending Approval",
    "Onay bekliyor":
        "Pending approval",
    " yedek)":
        " reserve)",
    # ── v2.50: iptal temizliği + sonradan grup ekleme ──
    "🗑 Bu çekilişin mesajlarını sil":
        "🗑 Delete this giveaway's messages",
    "🗑 Bu çekilişle ilgili bot mesajları (":
        "🗑 Bot messages for this giveaway (",
    " adet) grup(lar)dan silinebilir.":
        " messages) can be deleted from the group(s).",
    "🗑 <b>Temizlik tamamlandı</b>":
        "🗑 <b>Cleanup complete</b>",
    "✅ Silinen mesaj: ":
        "✅ Messages deleted: ",
    "⚠️ Silinemeyen: ":
        "⚠️ Could not delete: ",
    "Telegram, botun iki günden eski mesajlarını silmesine izin vermez; bu mesajları elle silebilirsiniz.":
        "Telegram does not let bots delete their messages older than two days; you can delete them manually.",
    "ℹ️ Bu çekilişle ilgili silinecek mesaj kaydı yok.":
        "ℹ️ No message record to delete for this giveaway.",
    "⚠️ Silinecek mesaj kaydı bulunamadı.":
        "⚠️ No message record found to delete.",
    "🚫 Bu mesajları yalnızca çekilişi iptal eden kişi silebilir.":
        "🚫 Only the person who cancelled the giveaway can delete these messages.",
    "➕ <b>Sonradan grup/kanal ekle</b>":
        "➕ <b>Add a group/channel later</b>",
    "Listeden bir sohbet seçin; çekiliş paneli orada da yayınlanır ve katılımcı havuzu ortak kalır. Yalnızca botun <b>yönetici</b> olduğu ve yetkinizin bulunduğu sohbetler listelenir.":
        "Pick a chat from the list; the giveaway panel is published there too and the participant pool stays shared. Only chats where the bot is an <b>admin</b> and you have permission are listed.",
    "Mevcut katılımcılar ve bitiş süresi değişmez.":
        "Existing participants and the end time do not change.",
    "⚠️ Eklenebilecek sohbet bulunamadı. Botu gruba ekleyip yönetici yaptıktan sonra <b>🔄 Yenile</b> ile tekrar deneyin.":
        "⚠️ No chat available to add. Add the bot to the group and make it an admin, then try again with <b>🔄 Refresh</b>.",
    "⚠️ Bu sohbet çekilişe zaten ekli.":
        "⚠️ This chat is already in the giveaway.",
    "🚫 Bu sohbette çekiliş yayınlama yetkiniz yok.":
        "🚫 You are not allowed to publish a giveaway in this chat.",
    "🚫 Bot bu sohbette yönetici değil; panele katılım butonu eklenemez.":
        "🚫 The bot is not an admin in this chat; the join button cannot be added to the panel.",
    "⚠️ Panel gönderilemedi. Botun mesaj gönderme yetkisi olduğundan emin olun.":
        "⚠️ The panel could not be sent. Make sure the bot is allowed to send messages.",
    " çekilişe eklendi. Panel orada yayınlandı.":
        " added to the giveaway. The panel was published there.",
    # ── v2.80: kargo teslimi kanıt akışı ──
    "Mesaja git":
        "Go to message",
    "Onaylıyor musunuz?":
        "Do you confirm?",
    "✅ Evet, Teslim Edildi":
        "✅ Yes, Delivered",
    "✅ <b>Kargo teslim kaydedildi.</b>":
        "✅ <b>Delivery recorded.</b>",
    "✅ Kargo teslim kaydedildi.":
        "✅ Delivery recorded.",
    "📦 <b>Kargo teslim kanıtı:</b> ":
        "📦 <b>Shipping delivery proof:</b> ",
    "🔗 <b>Kargo teslim kanıtı:</b> ":
        "🔗 <b>Shipping delivery proof:</b> ",
    "🔗 <b>Kanıt:</b> ":
        "🔗 <b>Proof:</b> ",
    "📦 <b>Kargo teslimi</b>\n\n"
    "Teslimi kanıtlayan mesajın bağlantısını gönderin.\n"
    "Örnek: <code>https://t.me/grupadi/123</code>\n"
    "Grup içindeyseniz kanıt mesajına <b>yanıt</b> olarak "
    "<code>/kargoteslim</code> yazabilirsiniz.":
        "📦 <b>Shipping delivery</b>\n\n"
        "Send the link of the message proving the delivery.\n"
        "Example: <code>https://t.me/groupname/123</code>\n"
        "If you are in the group, you can reply to the proof message with "
        "<code>/kargoteslim</code>.",
    "📦 <b>Kargo teslimi</b>\n\n"
    "Teslimi kanıtlayan mesajın bağlantısını gönderin.\n"
    "Örnek: <code>https://t.me/grupadi/123</code>":
        "📦 <b>Shipping delivery</b>\n\n"
        "Send the link of the message proving the delivery.\n"
        "Example: <code>https://t.me/groupname/123</code>",
    "📦 <b>Kargo teslimi — onay</b>\n\n"
    "Çekiliş <b>teslim edildi</b> olarak işaretlenecek, kanıt "
    "bağlantısı kaydedilecek ve aktif listeden düşecek.\n\n":
        "📦 <b>Shipping delivery — confirm</b>\n\n"
        "The giveaway will be marked as <b>delivered</b>, the proof "
        "link will be saved and it will be removed from the active list.\n\n",
    "⚠️ <b>Kargo teslimi için kanıt mesajı gerekli.</b>\n\n"
    "Grupta teslimi kanıtlayan mesaja <b>yanıt</b> olarak "
    "<code>/kargoteslim</code> yazın veya DM'de mesaj "
    "bağlantısını gönderin.":
        "⚠️ <b>A proof message is required for shipping delivery.</b>\n\n"
        "In the group, reply to the message proving the delivery with "
        "<code>/kargoteslim</code>, or send the message link in DM.",
    "⚠️ <b>Kargo teslimi için kanıt mesajı gerekli.</b>\n\n"
    "Teslimi kanıtlayan mesaja <b>yanıt</b> olarak "
    "<code>/kargoteslim</code> yazın.":
        "⚠️ <b>A proof message is required for shipping delivery.</b>\n\n"
        "Reply to the message proving the delivery with "
        "<code>/kargoteslim</code>.",
    "⚠️ Geçerli bir Telegram mesaj bağlantısı gönderin.\n"
    "Örnek: <code>https://t.me/grupadi/123</code>\n"
    "İstemiyorsanız <b>⬅️ Geri</b> butonuna basın.":
        "⚠️ Send a valid Telegram message link.\n"
        "Example: <code>https://t.me/groupname/123</code>\n"
        "If you do not want to, press <b>⬅️ Back</b>.",
    "⚠️ Önce kanıt mesajı bağlantısını gönderin.":
        "⚠️ Send the proof message link first.",
    "⚠️ Önce tüm kazananları onaylamalısınız.":
        "⚠️ You must approve all winners first.",
    "⚠️ Özet DM gönderilemedi. Botu özelden başlatıp tekrar deneyin.":
        "⚠️ The summary could not be sent via DM. Start the bot privately and try again.",
    "  ✅ <b>Onaylanan Kazanan:</b> ":
        "  ✅ <b>Approved Winner:</b> ",
    "\nℹ️ <i>Onaylanacak asıl kazanan kalmadı; çekilişi tamamlayabilirsiniz.</i>":
        "\nℹ️ <i>No main winners left to approve; you can complete the giveaway.</i>",
    # ── v2.82: kargo teslimi çekiliş seçimi + takip bilgisi uyarısı ──
    "📦 <b>Kargo teslimi — hangi çekiliş?</b>\n\n":
        "📦 <b>Shipping delivery — which giveaway?</b>\n\n",
    "Bu teslim hangi çekilişe ait? Aşağıdan seçin.\n":
        "Which giveaway does this delivery belong to? Choose below.\n",
    "<i>Kanıt mesajı hangi çekilişle ilgiliyse o çekiliş en üstte işaretlenir.</i>":
        "<i>The giveaway related to the proof message is marked at the top.</i>",
    "\n⚠️ <b>Kargo takip bilgilerini göndermediniz.</b>\n"
    "Teslimi yine de onaylıyor musunuz?\n\n":
        "\n⚠️ <b>You did not send the shipping tracking information.</b>\n"
        "Do you still confirm the delivery?\n\n",
    "⚠️ Evet, Yine de Teslim Edildi":
        "⚠️ Yes, Deliver Anyway",
    "⚠️ Seçim süresi doldu. Grupta /kargoteslim komutunu tekrar yazın.":
        "⚠️ The selection expired. Send /kargoteslim in the group again.",
    "⚠️ Onay süresi doldu. Grupta /kargoteslim komutunu tekrar yazın.":
        "⚠️ The confirmation expired. Send /kargoteslim in the group again.",
    "📩 Bu teslimin hangi çekilişe ait olduğunu seçmek için DM'inize liste gönderildi.":
        "📩 A list was sent to your DM to choose which giveaway this delivery belongs to.",
    "⚠️ Bu grupta size ait, teslim bekleyen çekiliş bulunamadı.\n"
    "Teslim edilecek çekilişin kazananı onaylanmış olmalı.":
        "⚠️ No pending delivery giveaway of yours was found in this group.\n"
        "The winner of the giveaway to be delivered must be approved.",
    "⚠️ Çekiliş seçimi gönderilemedi. Önce bota özelden /start yazıp tekrar deneyin.":
        "⚠️ The giveaway selection could not be sent. Send /start to the bot privately and try again.",
    "⚠️ <b>Kanıt mesajının bağlantısı alınamadı.</b>\n\n"
    "Mesajın herkese açık bir grupta/kanalda olduğundan emin olun veya "
    "bağlantıyı komutla birlikte gönderin.":
        "⚠️ <b>Could not get the link of the proof message.</b>\n\n"
        "Make sure the message is in a public group/channel or send the link together with the command.",
    "📌 <i>Kazananın paylaştığı teslim fotoğrafıyla ilişkili çekiliş en üstte gösteriliyor.</i>":
        "📌 <i>The giveaway related to the delivery photo shared by the winner is shown at the top.</i>",
    # ── v2.83: tekrar teslim komutu bilgisi ──
    "📦 <b>Bu çekilişin kargo teslimi zaten kaydedilmiş.</b>":
        "📦 <b>The shipping delivery of this giveaway is already recorded.</b>",
    "🕒 <b>Teslim:</b> ":
        "🕒 <b>Delivery:</b> ",
    "ℹ️ Aynı çekiliş için teslim tekrar kaydedilmez.":
        "ℹ️ Delivery is not recorded again for the same giveaway.",
    "📩 Bu çekilişin teslim bilgisi DM'inize gönderildi.":
        "📩 The delivery info of this giveaway was sent to your DM.",
    "⚠️ Teslim bilgisi DM'den gönderilemedi. Botu özelden başlatıp tekrar deneyin.":
        "⚠️ The delivery info could not be sent via DM. Start the bot privately and try again.",
})

# ── v2.99: barkod / adres onayı adımı ──
DIL_SOZLUK["en"].update({
    "🏷️ Barkod gönder (adres onayı)": "🏷️ Send barcode (address confirmation)",
    "🏠 Adres hatası · Yeni barkod": "🏠 Address error · New barcode",
    "✅ Barkod onaylandı · Yenile": "✅ Barcode approved · Resend",
    "⏳ Barkod onayı · Yenile": "⏳ Barcode approval · Resend",
    " · adres hatası · yeni barkod": " · address error · new barcode",
    " · barkod onaylandı": " · barcode approved",
    " · barkod onayı bekleniyor": " · awaiting barcode approval",
    " · barkod gönder": " · send barcode",
    " · kargo işlemleri": " · shipping actions",
    "🏷️ Yeni barkod gönder": "🏷️ Send new barcode",
    "✅ Kazanana Gönder": "✅ Send to Winner",
    "🔗 Takip linki ekle": "🔗 Add tracking link",
    "🔗 Takip linkini değiştir": "🔗 Change tracking link",
    "🗑 Takip linkini kaldır": "🗑 Remove tracking link",
    "🔄 Görseli Değiştir": "🔄 Change Image",
    "✖️ Vazgeç": "✖️ Cancel",
    "✅ Sorun yok": "✅ No problem",
    "🏠 Adreste hata var": "🏠 Address is wrong",
    "📨 Gönder": "📨 Send",
    "✏️ Adresi Değiştir": "✏️ Change Address",
    "⏭️ Bu linkle devam": "⏭️ Use this link",
    "🏷️ <b>Kargo barkodunu gönderin</b>\n\n"
    "Kazananın adresini kontrol etmesi için barkod/etiket görselini buraya gönderin. "
    "Görselle birlikte kısa bir açıklama da yazabilirsiniz.\n"
    "Görsel önce size önizleme olarak gösterilir; onaylamadan kazanana gitmez.\n"
    "Takip linkini bu adımda eklemek isteğe bağlıdır; eklemezseniz sonraki adımda gönderebilirsiniz.":
        "🏷️ <b>Send the shipping barcode</b>\n\n"
        "Send the barcode/label image here so the winner can check their address. "
        "You can add a short caption together with the image.\n"
        "The image is first shown to you as a preview; it is not sent to the winner until you approve.\n"
        "Adding a tracking link in this step is optional; if you skip it, you can send it in the next step.",
    "🔗 <b>Takip linkini yazın</b>\n"
    "Link <code>http</code> ile başlamalıdır. Örnek: <code>https://...</code>\n"
    "İstemiyorsanız <b>⬅️ Geri</b> ile önizlemeye dönebilirsiniz.":
        "🔗 <b>Enter the tracking link</b>\n"
        "The link must start with <code>http</code>. Example: <code>https://...</code>\n"
        "If you do not want to, use <b>⬅️ Back</b> to return to the preview.",
    "🏷️ <b>Adresiniz doğru mu?</b>\n"
    "Adres doğruysa <b>✅ Sorun yok</b>, hata varsa <b>🏠 Adreste hata var</b> butonuna basın.":
        "🏷️ <b>Is your address correct?</b>\n"
        "If the address is correct press <b>✅ No problem</b>; if there is a mistake press <b>🏠 Address is wrong</b>.",
    "🔗 <b>Kargo takip:</b>": "🔗 <b>Tracking:</b>",
    "📤 <b>Barkod önizlemesi</b>": "📤 <b>Barcode preview</b>",
    "🖼 <b>Önizleme</b>": "🖼 <b>Preview</b>",
    # v3.00: çekiliş detayı kategori butonları / alt paneller
    "📦 Kargo İşlemleri": "📦 Shipping Actions",
    "🎁 Çekiliş İşlemleri": "🎁 Giveaway Actions",
    "📦 <b>Kargo İşlemleri</b>": "📦 <b>Shipping Actions</b>",
    "🎁 <b>Çekiliş İşlemleri</b>": "🎁 <b>Giveaway Actions</b>",
    "ℹ️ Şu an bekleyen kargo işlemi yok.": "ℹ️ There are no pending shipping actions right now.",
    "📦 Önce kargo bilgisini kazanana gönderin.": "📦 First send the shipping info to the winner.",
    # v3.03: kargo mesajlarını güncelleme
    "✏️ Kargo mesajını güncelle": "✏️ Update shipping message",
    " · kargo mesajını güncelle": " · update shipping message",
    "✅ Kargo mesajları güncellendi.": "✅ Shipping messages updated.",
    "⚠️ Mesajlar güncellenemedi (silinmiş veya 48 saatten eski olabilir).":
        "⚠️ Messages could not be updated (they may be deleted or older than 48 hours).",
    "⚠️ Bazı mesajlar güncellenemedi (silinmiş veya 48 saatten eski olabilir).":
        "⚠️ Some messages could not be updated (they may be deleted or older than 48 hours).",
    "ℹ️ Önce kargo bilgisi kazanana gönderilmeli.":
        "ℹ️ First send the shipping info to the winner.",
    "ℹ️ Bu kayıtta saklanmış kargo mesajı yok (eski kayıt).":
        "ℹ️ No saved shipping message for this record (old record).",
    "🔗 <b>Takip linki:</b>": "🔗 <b>Tracking link:</b>",
    "<i>(yok)</i>": "<i>(none)</i>",
    "Onaylıyorsan <b>✅ Kazanana Gönder</b>'e bas.":
        "If you approve, press <b>✅ Send to Winner</b>.",
    "⚠️ Barkod görseli bulunamadı; görseli tekrar gönderin.":
        "⚠️ Barcode image not found; send the image again.",
    "⚠️ Kazanana DM'den ulaşamadım; barkodu tekrar göndermeyi deneyebilirsin.":
        "⚠️ I could not reach the winner via DM; you can try sending the barcode again.",
    "Barkod kazanana gönderilemedi": "Barcode could not be sent to winner",
    "Barkod kazanana gönderildi": "Barcode sent to winner",
    "⏳ Kazanan adresini kontrol edip yanıt verecek.":
        "⏳ The winner will check the address and respond.",
    "Sorun bildirirse haber vereceğim.": "I will notify you if they report a problem.",
    "📷 Yeni kargo barkodu görselini gönderin.\n"
    "Görselle birlikte açıklama da yazabilirsiniz.":
        "📷 Send the new shipping barcode image.\n"
        "You can also add a caption.",
    "⚠️ Önce barkod görselini gönderin.": "⚠️ Send the barcode image first.",
    "✖️ <b>Barkod gönderimi vazgeçildi.</b>": "✖️ <b>Barcode sending cancelled.</b>",
    "Takip linki kaldırıldı.": "Tracking link removed.",
    "📦 Bu kişi kargolandı; barkod adımı kapandı.":
        "📦 This person has been shipped; the barcode step is closed.",
    "⚠️ Bu kayıt için barkod gönderilemez.":
        "⚠️ Barcode cannot be sent for this record.",
    "✅ <b>Barkod kazanana gönderildi.</b>\n"
    "Kazanan adresini kontrol edip yanıt verecek.":
        "✅ <b>Barcode sent to the winner.</b>\n"
        "The winner will check the address and respond.",
    "⚠️ Kazanana ulaşamadım": "⚠️ Could not reach the winner",
    "Gönderildi ✅": "Sent ✅",
    "🏠 <b>Kazanan adreste hata bildirdi</b>":
        "🏠 <b>The winner reported an address error</b>",
    "📦 <i>Bu kazanana kargo verilmişti; yine de adres hatası bildirdi.</i>":
        "📦 <i>This winner had already been shipped; they still reported an address error.</i>",
    "🏠 <b>Yeni adres:</b>": "🏠 <b>New address:</b>",
    "<i>(yazmadı)</i>": "<i>(not provided)</i>",
    "💬 <b>Açıklama:</b>": "💬 <b>Explanation:</b>",
    "<i>(açıklama yok)</i>": "<i>(no explanation)</i>",
    "Düzeltip yeni barkodu bota gönder; kazanana tekrar ileteyim.":
        "Fix it and send the new barcode to the bot; I will forward it to the winner.",
    "📨 Adres hatası bildiriminiz çekilişi düzenleyene iletildi.\n"
    "Düzeltilmiş barkod tekrar gönderilecek; bir şey yapmanıza gerek yok.":
        "📨 Your address error report was sent to the organizer.\n"
        "A corrected barcode will be sent again; you do not need to do anything.",
    "✅ <b>Adresinizi onayladınız.</b>": "✅ <b>You approved your address.</b>",
    "Kargo zaten yola çıkmıştı; bilginiz olsun.":
        "The shipment had already left; just so you know.",
    "Kargonuz hazırlanıyor.": "Your shipment is being prepared.",
    "Kazanan adresi onayladı": "Winner approved the address",
    "✅ Sorun bildirmedi; kargoya verebilirsin.":
        "✅ No problem reported; you can ship it.",
    "📦 Kargo verildikten sonra geldi; yapılacak bir şey yok.":
        "📦 It arrived after shipping; no action needed.",
    "⚠️ Bu barkod artık güncel değil.":
        "⚠️ This barcode is no longer current.",
    "✅ Zaten onayladınız.": "✅ You have already approved.",
    "✅ Adresi zaten onayladınız.": "✅ You have already approved the address.",
    "Yeni adresinizi yazın.": "Please type your new address.",
    "🏠 <b>Adres hatası bildirimi</b>\n\n"
    "Yeni adresinizi yazın.":
        "🏠 <b>Address error report</b>\n\n"
        "Please type your new address.",
    "✅ <b>Adres hatası bildiriminiz gönderildi.</b>\n"
    "Düzeltilmiş barkod tekrar gönderilecek.":
        "✅ <b>Your address error report has been sent.</b>\n"
        "A corrected barcode will be sent again.",
    "✅ Bu bildirim zaten gönderildi.":
        "✅ This report has already been sent.",
    "⚠️ Önce yeni adresinizi yazın.": "⚠️ Please type your new address first.",
    "Bildirildi ✅": "Reported ✅",
    "⚠️ Bu adım artık güncel değil.": "⚠️ This step is no longer current.",
    "✅ Yeni adresiniz kaydedildi.\n\n"
    "Ek açıklama yazabilir veya fotoğraf ekleyebilirsiniz (ikisi de isteğe bağlı).\n"
    "Hazır olduğunuzda <b>📨 Gönder</b> butonuna basın.":
        "✅ Your new address has been saved.\n\n"
        "You can add an explanation or a photo (both optional).\n"
        "When ready, press <b>📨 Send</b>.",
    "📝 Açıklama eklendi. İsterseniz fotoğraf da ekleyebilirsiniz.\n"
    "Hazır olduğunuzda <b>📨 Gönder</b> butonuna basın.":
        "📝 Explanation added. You can also add a photo if you like.\n"
        "When ready, press <b>📨 Send</b>.",
    "🖼 Fotoğraf eklendi. İsterseniz metin de yazabilirsiniz.\n"
    "Hazır olduğunuzda <b>📨 Gönder</b> butonuna basın.":
        "🖼 Photo added. You can also type a note if you like.\n"
        "When ready, press <b>📨 Send</b>.",
    "🏠 Lütfen önce yeni adresinizi yazın; ardından fotoğraf ekleyebilirsiniz.":
        "🏠 Please type your new address first; then you can add a photo.",
    "🏷️ Lütfen barkod/etiket görselini gönderin.":
        "🏷️ Please send the barcode/label image.",
    "⚠️ Lütfen kargo barkodunun görselini gönderin.":
        "⚠️ Please send the shipping barcode image.",
    "⚠️ Önce takip linkini yazın.": "⚠️ Please enter the tracking link first.",
    "Mevcut link: <code>": "Current link: <code>",
    "</code>\nDeğiştirmek için yeni linki yazın veya aşağıdaki butonla devam edin.":
        "</code>\nType a new link to change it or press the button below to continue.",
    "⚠️ Bu işlem size ait değil.": "⚠️ This action is not yours.",
    "Teşekkürler! ✅": "Thank you! ✅",
    "Vazgeçildi.": "Cancelled.",
    "⚠️ Lütfen bir görsel gönderin veya metin yazın.":
        "⚠️ Please send an image or type a message.",
    "🛑 Bu çekiliş iptal edildi; kargo işlemi yapılamaz.":
        "🛑 This giveaway was cancelled; shipping cannot be processed.",
})
# Kalıp tabanlı çeviriler (içinde sayı/değişken olan mesajlar).
DIL_KALIPLAR = [
    (re.compile(r"🏆 Asıl kazanan \((\d+)\)"), r"🏆 Main winners (\1)"),
    (re.compile(r"🎖 Yedek \((\d+)\)"), r"🎖 Reserves (\1)"),
    (re.compile(r"Sayfa (\d+)/(\d+) • Toplam (\d+) kayıt"), r"Page \1/\2 • Total \3 records"),
    (re.compile(r"🎁\s*Katıl\s*•\s*(\d+)\s*Kişi"), r"🎁 Join • \1 People"),
    (re.compile(r"(\d+)\s*kişi"), r"\1 people"),
    (re.compile(r"Kalan Süre:"), "Time left:"),
    (re.compile(r"🔖 Sürüm: <b>([\d.]+)</b>"), r"🔖 Version: <b>\1</b>"),
    (re.compile(r"⏱ Çalışma: (.+)"), r"⏱ Uptime: \1"),
    (re.compile(r"(\d+) saat"), r"\1 hours"),
    (re.compile(r"\(yaklaşık (.+?) sonra\)"), r"(approx. \1 later)"),
    (re.compile(r"(\d+)g (\d+)s (\d+)dk"), r"\1d \2h \3m"),
    (re.compile(r"(\d+)dk\b"), r"\1m"),
    (re.compile(r"(\d+)s\b"), r"\1h"),
    (re.compile(r"(\d+)sn\b"), r"\1s"),
    (re.compile(r"(\d+)g\b"), r"\1d"),
]

_DIL_CACHE = {"mt": None, "v": {}}

def dil_yukle():
    try:
        mt = os.path.getmtime(DIL_FILE)
    except OSError:
        return {}
    if _DIL_CACHE["mt"] == mt:
        return _DIL_CACHE["v"]
    try:
        with open(DIL_FILE, encoding="utf-8") as f:
            v = json.load(f)
        v = v if isinstance(v, dict) else {}
    except Exception:
        return {}
    _DIL_CACHE["mt"] = mt
    _DIL_CACHE["v"] = v
    return v

def dil_al(uid):
    v = dil_yukle().get(str(uid))
    return v if v in ("tr", "en") else DIL_VARSAYIL

def dil_kaydet(uid, dil):
    if dil not in ("tr", "en"):
        return
    v = dil_yukle()
    v[str(uid)] = dil
    try:
        with open(DIL_FILE, "w", encoding="utf-8") as f:
            json.dump(v, f, ensure_ascii=False)
    except Exception:
        pass

def _hedef_dil(cid):
    cid = str(cid)
    try:
        if int(cid) > 0:
            return dil_al(cid)
    except Exception:
        pass
    kayit = None
    try:
        kayit = globals().get("c_data", {}).get(cid)
        if not kayit:
            kayit = v_yukle(SONUC_FILE).get(cid)
    except Exception:
        pass
    return dil_al((kayit or {}).get("owner", ""))

def cevir_tek(txt, dil):
    if not txt or dil == "tr":
        return txt
    if not isinstance(txt, str):
        return txt
    sozluk = DIL_SOZLUK.get(dil, {})
    for rx, yen in DIL_KALIPLAR:
        txt = rx.sub(yen, txt)
    for tr, en in sorted(sozluk.items(), key=lambda x: -len(x[0])):
        txt = txt.replace(tr, en)
    return txt

def cevir_metin(cid, txt):
    return cevir_tek(txt, _hedef_dil(cid))

def cevir_mup(cid, mup):
    if not mup:
        return mup
    dil = _hedef_dil(cid)
    if dil == "tr":
        return mup
    out = json.loads(json.dumps(mup, ensure_ascii=False))
    for satir in out.get("inline_keyboard", []):
        for btn in satir:
            # Dil butonları ve bağlantılar olduğu gibi kalır.
            if str(btn.get("callback_data", "")).startswith("lang:"):
                continue
            if "text" in btn:
                btn["text"] = cevir_tek(btn["text"], dil)
    return out

_api_original = api

def api(m, v=None):
    if m == "answerCallbackQuery" and isinstance(v, dict) and v.get("text"):
        v = dict(v)
        v["text"] = cevir_tek(v["text"], DIL_AKTIF[0])
    return _api_original(m, v)


def s_msg(cid, txt, mup=None, rep=None, onizleme_kapali=False):
    txt = cevir_metin(cid, txt)
    mup = cevir_mup(cid, mup)
    ek = {'link_preview_options': {'is_disabled': True}} if onizleme_kapali else {}
    res = api("sendMessage", {'chat_id': cid, 'text': txt, 'reply_markup': mup, 'parse_mode': 'HTML', 'reply_to_message_id': rep, **ek})
    if res and res.get("ok"):
        return res

    plain_txt = txt.replace('<b>','').replace('</b>','').replace('<i>','').replace('</i>','').replace('<code>','').replace('</code>','')
    plain_txt = re.sub(r'<a href="([^"]+)">([^<]+)</a>', r'\2 (\1)', plain_txt)
    return api("sendMessage", {'chat_id': cid, 'text': plain_txt, 'reply_markup': mup, 'reply_to_message_id': rep})

def e_msg(cid, mid, txt, mup=None, is_photo=False, onizleme_kapali=False):
    metot = "editMessageCaption" if is_photo else "editMessageText"
    param = "caption" if is_photo else "text"

    # mup=None ise reply_markup hiç gönderilmez; mevcut butonlar korunur.
    # Butonları kaldırmak için çağıran taraf mup={} göndermelidir.
    payload = {'chat_id': cid, 'message_id': mid, param: cevir_metin(cid, txt), 'parse_mode': 'HTML'}
    if mup is not None:
        payload['reply_markup'] = cevir_mup(cid, mup)
    # v2.77: gömme bağlantının ön izlemesini kapat (caption'da ön izleme yok).
    if onizleme_kapali and not is_photo:
        payload['link_preview_options'] = {'is_disabled': True}
    return api(metot, payload)

def d_msg(cid, mid):
    if int(cid) < 0 and mid:
        return api("deleteMessage", {'chat_id': cid, 'message_id': mid})
    return None

def gecikmeli_sil(cid, mid, sure=15):
    if int(cid) > 0:
        return
    time.sleep(sure)
    d_msg(cid, mid)

def her_yerde_gecikmeli_sil(cid, mid, sure=60):
    time.sleep(sure)
    api("deleteMessage", {'chat_id': cid, 'message_id': mid})

def uyari_msg(cid, mid, txt, sure=15):
    if int(cid) < 0:
        txt += "\n\n<i>🧹 Sohbeti temiz tutmak için komutları kullandıktan sonra lütfen silelim.</i>"
    r = s_msg(cid, txt)
    if r and r.get("ok"):
        threading.Thread(target=gecikmeli_sil, args=(cid, r['result']['message_id'], sure)).start()
    if int(cid) < 0:
        threading.Thread(target=gecikmeli_sil, args=(cid, mid, sure)).start()

def tepki_ekle(cid, mid, emoji="✅"):
    """Bir mesaja emoji tepkisi ekler (v2.80).

    Botun tepki yetkisi yoksa veya mesaj silinmişse sessizce False döner."""
    if not mid:
        return False
    try:
        r = api("setMessageReaction", {
            "chat_id": str(cid), "message_id": int(mid),
            "reaction": [{"type": "emoji", "emoji": emoji}]})
        return bool(r and r.get("ok"))
    except Exception:
        return False

def admin_mi(cid, uid):
    if int(cid) > 0:
        return True
    # Parametreleri POST gövdesinde gönder (daha güvenilir)
    r = api("getChatMember", {"chat_id": cid, "user_id": uid})
    return r and r.get("ok") and r["result"].get("status") in ["creator", "administrator"]

def html_t(t):
    return str(t).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

def html_ozellik(t):
    """HTML özniteliği (href vb.) için kaçırma."""
    return html_t(t).replace('"', '&quot;')

def _u16_indeks(metin, ofset):
    """Telegram entity offset'i UTF-16 birimidir; Python dilim indeksine çevirir.
    Emoji gibi astral karakterler iki birim sayıldığı için gerekli."""
    if ofset <= 0:
        return 0
    birim = 0
    for i, ch in enumerate(metin):
        if birim >= ofset:
            return i
        birim += 2 if ord(ch) > 0xFFFF else 1
    return len(metin)

# Telegram entity tipi -> (açılış, kapanış). Bağlantı türleri ayrıca ele alınır.
_BICIM_ETIKETLERI = {
    "bold": ("<b>", "</b>"),
    "italic": ("<i>", "</i>"),
    "underline": ("<u>", "</u>"),
    "strikethrough": ("<s>", "</s>"),
    "code": ("<code>", "</code>"),
    "pre": ("<pre>", "</pre>"),
    "spoiler": ("<tg-spoiler>", "</tg-spoiler>"),
    "blockquote": ("<blockquote>", "</blockquote>"),
    "expandable_blockquote": ("<blockquote expandable>", "</blockquote>"),
}

def entities_html(metin, entities):
    """Mesaj entity'lerini (kalın, eğik, gömme bağlantı, kod...) koruyarak HTML üretir.
    Kullanıcı metni kaçırılır; yalnızca burada üretilen etiketler HTML kalır."""
    metin = metin or ""
    if not metin:
        return ""
    olaylar = []
    for e in (entities or []):
        if not isinstance(e, dict):
            continue
        tip = e.get("type")
        if tip == "text_link" and e.get("url"):
            ac, kapa = f'<a href="{html_ozellik(e["url"])}">', "</a>"
        elif tip == "text_mention" and isinstance(e.get("user"), dict) and e["user"].get("id"):
            ac, kapa = f'<a href="tg://user?id={html_ozellik(e["user"]["id"])}">', "</a>"
        else:
            ac, kapa = _BICIM_ETIKETLERI.get(tip, (None, None))
        if not ac:
            continue
        bas = _u16_indeks(metin, int(e.get("offset") or 0))
        son = _u16_indeks(metin, int(e.get("offset") or 0) + int(e.get("length") or 0))
        if son <= bas:
            continue
        # Aynı konumda: kapanışlar (0) önce, açılışlar dıştan içe (uzun önce).
        olaylar.append((bas, 1, bas - son, ac, kapa))
        olaylar.append((son, 0, son - bas, ac, kapa))
    if not olaylar:
        return html_t(metin)
    olaylar.sort(key=lambda x: (x[0], x[1], x[2]))
    parcalar, yigin, konum = [], [], 0
    for poz, tur, _, ac, kapa in olaylar:
        if poz > konum:
            parcalar.append(html_t(metin[konum:poz]))
            konum = poz
        if tur == 1:
            parcalar.append(ac)
            yigin.append(kapa)
        elif kapa in yigin:
            while yigin:
                c = yigin.pop()
                parcalar.append(c)
                if c == kapa:
                    break
    parcalar.append(html_t(metin[konum:]))
    while yigin:
        parcalar.append(yigin.pop())
    return "".join(parcalar)

def mesaj_metni_html(m, metin_alani="text", entity_alani="entities"):
    """Telegram mesaj sözlüğünden (metin + entity) güvenli HTML çıkarır."""
    return entities_html((m or {}).get(metin_alani) or "",
                         (m or {}).get(entity_alani) or [])

def sayiyi_emojiye_cevir(sayi):
    emoji_dict = {
        '0': '0️⃣', '1': '1️⃣', '2': '2️⃣', '3': '3️⃣', '4': '4️⃣',
        '5': '5️⃣', '6': '6️⃣', '7': '7️⃣', '8': '8️⃣', '9': '9️⃣'
    }
    return "".join(emoji_dict.get(c, c) for c in str(sayi))

def grup_adi_al(chat_id):
    if int(chat_id) > 0:
        return "Özel Mesaj (DM)"
    kayit = gruplar_db.get(str(chat_id)) if isinstance(gruplar_db, dict) else None
    ad = (kayit or {}).get("ad")
    if ad:
        return ad
    res = api("getChat", {"chat_id": chat_id})
    if res and res.get("ok"):
        baslik = res["result"].get("title", str(chat_id))
        grup_kaydet(chat_id, baslik)
        return baslik
    return str(chat_id)

# Botun yönetici olduğu sohbetler kısa süre önbellekte tutulur; sihirbaz
# ekranı her açılışta aynı sohbetler için tekrar API çağrısı yapmaz.
ADMIN_CACHE = {}
ADMIN_CACHE_TTL = 600

def bot_yonetici_mi(cid, ttl=None):
    """Bot bu kanal/grupta yönetici mi? Sorgulanamazsa False (güvenli taraf)."""
    cid_s = str(cid)
    try:
        if int(cid_s) >= 0:
            return False
    except Exception:
        return False
    simdi = time.time()
    onbellek = ADMIN_CACHE.get(cid_s)
    if onbellek and simdi - onbellek[0] < (ttl or ADMIN_CACHE_TTL):
        return onbellek[1]
    sonuc = False
    try:
        bot_id = bot_kendi_id()
        r = api("getChatMember", {"chat_id": cid_s, "user_id": bot_id}) if bot_id else None
        sonuc = bool(r and r.get("ok") and
                     (r.get("result") or {}).get("status") in ("creator", "administrator"))
    except Exception as e:
        hata_logla(f"Yönetici sorgusu hatası ({cid_s}): {e}")
    ADMIN_CACHE[cid_s] = (simdi, sonuc)
    return sonuc


def grup_kaydet(cid, ad=None, tur=None):
    """Botun gördüğü grupları, DM sihirbazında listelemek için saklar."""
    try:
        cid_s = str(cid)
        if int(cid_s) > 0:
            return
        now = time.time()
        eski = gruplar_db.get(cid_s) if isinstance(gruplar_db, dict) else None
        eski_tur = (eski or {}).get("tur") or ""
        if not tur:
            tur = eski_tur
        if not ad:
            ad = (eski or {}).get("ad")
        if not ad:
            ad = grup_adi_al(cid_s)
        if ((not eski) or eski.get("ad") != ad or eski_tur != tur
                or now - float(eski.get("son", 0)) > 3600):
            yeni = {"ad": ad, "son": now}
            if tur:
                yeni["tur"] = tur
            gruplar_db[cid_s] = yeni
            v_kaydet(GRUP_FILE, gruplar_db)
    except Exception:
        pass


def sohbet_turu(cid):
    """Sohbetin Telegram türü: 'channel', 'supergroup', 'group' vb.
    Sonuç gruplar_db içinde önbelleğe alınır (tür nadiren değişir)."""
    cid = str(cid)
    kayit = gruplar_db.get(cid) if isinstance(gruplar_db, dict) else None
    tur = (kayit or {}).get("tur")
    if tur:
        return tur
    try:
        r = api("getChat", {"chat_id": cid})
    except Exception:
        r = None
    if r and r.get("ok"):
        bilgi = r.get("result") or {}
        tur = bilgi.get("type") or ""
        if tur:
            grup_kaydet(cid, bilgi.get("title"), tur)
        return tur
    return ""


def sohbet_emoji(cid):
    """Liste butonlarında kanal/grup ayrımı: kanal 📣, grup 👥."""
    return "📣" if sohbet_turu(cid) == "channel" else "👥"

def uye_durumu(cid, uid):
    """Kullanıcının gruptaki durumunu döndürür (creator/administrator/member/...)."""
    try:
        r = api("getChatMember", {"chat_id": cid, "user_id": uid})
        if r and r.get("ok"):
            return r["result"].get("status", "")
    except Exception:
        pass
    return ""

def uyelik_kaydet(cid, uid):
    """Kullanıcının grupta görüldüğünü kaydeder (bot admin değilken yedek kaynak)."""
    try:
        cid_s, uid_s = str(cid), str(uid)
        if int(cid_s) >= 0:
            return
        now = time.time()
        u = uyegruplar_db.get(uid_s)
        if not isinstance(u, dict):
            u = {}
            uyegruplar_db[uid_s] = u
        if now - float(u.get(cid_s, 0) or 0) < 3600:
            return
        u[cid_s] = now
        sinir = now - 90 * 86400
        for g in list(u.keys()):
            if float(u.get(g, 0) or 0) < sinir:
                del u[g]
        v_kaydet(UYE_FILE, uyegruplar_db)
    except Exception:
        pass

def kayitli_uye(uid, cid):
    """Kullanıcı bu grupta daha önce görüldü mü? (90 gün içinde)"""
    try:
        u = uyegruplar_db.get(str(uid))
        if not isinstance(u, dict):
            return False
        ts = float(u.get(str(cid), 0) or 0)
        return ts > 0 and (time.time() - ts) < 90 * 86400
    except Exception:
        return False

def grup_erisim_bilgi(cid, uid, uname=None):
    """Grubun DM listesinde gösterilip gösterilmeyeceğini ve yetki durumunu döndürür.
    Dönüş: (goster, yetkili) — goster: kullanıcı botla ortak grupta mı?
    yetkili: kullanıcı bu grupta çekiliş başlatabilir mi?
    - Yönetici/sahip: her zaman yetkili.
    - /yetki modu kapalı: grup üyesi yetkili.
    - /yetki modu açık: yalnızca yetki listesindekiler yetkili.
    """
    try:
        if int(cid) > 0:
            return False, True
    except Exception:
        return False, False
    durum = uye_durumu(cid, uid)
    g_yetkililer = yetkililer.get(str(cid), {})
    listede = bool(uname and isinstance(g_yetkililer, dict)
                   and uname.lower() in g_yetkililer)
    if durum in ("left", "kicked"):
        return False, False
    uye_mi = durum in ("creator", "administrator", "member", "restricted")
    if not uye_mi:
        # Bot yönetici değilse Telegram üyelik sorgusuna izin vermeyebilir
        # (CHAT_ADMIN_REQUIRED). Bu durumda pasif üyelik kaydına güven.
        if not (kayitli_uye(uid, cid) or listede):
            return False, False
    if durum in ("creator", "administrator"):
        return True, True
    if not ayarlar.get(str(cid), False):
        return True, True
    return True, listede

def grup_yetkisi_var(cid, uid, uname=None):
    """Çekiliş başlatma yetkisi: yönetici, yetkili veya yetki açık grupta üye."""
    _, yetkili = grup_erisim_bilgi(cid, uid, uname)
    return yetkili

def mesaj_linki(cid, mid):
    """Bir mesajın herkese açık Telegram bağlantısını üretir (mümkünse)."""
    try:
        if not mid:
            return None
        cid_s = str(cid)
        if int(cid_s) > 0:
            return None
        res = api("getChat", {"chat_id": cid_s})
        if res and res.get("ok"):
            uname = res["result"].get("username")
            if uname:
                return f"https://t.me/{uname}/{mid}"
        if cid_s.startswith("-100"):
            return f"https://t.me/c/{cid_s[4:]}/{mid}"
    except Exception:
        pass
    return None

def cekilis_adi_al(kayit, cid):
    """Çekilişin görünen adını bulur: özel metnin ilk satırı, yoksa grup adı."""
    txt = kayit.get("org_txt") or ""
    if txt:
        ilk = re.split(r"<br\s*/?>|\n", txt, maxsplit=1)[0]
        ilk = re.sub(r"<[^>]+>", "", ilk)
        ilk = html.unescape(ilk).strip()
        if ilk:
            return ilk[:100]
    return grup_adi_al(cid)

# Kişisel kazananlar listesi (WIN_FILE) kayıtları:
#   {"ad": "@kullanıcıadı", "link": "https://t.me/...", "cekilis": "Çekiliş Adı"}
# Eski sürümlerde değer düz metindi; kzl_kayit() ikisini de okur.
_KZL_LINKLER = {}


def kzl_link(cid, mid):
    """Çekiliş mesajının bağlantısı (kısa süreli önbellekle)."""
    if not mid:
        return ""
    anahtar = (str(cid), str(mid))
    if anahtar not in _KZL_LINKLER:
        if len(_KZL_LINKLER) > 400:
            _KZL_LINKLER.clear()
        _KZL_LINKLER[anahtar] = mesaj_linki(cid, mid) or ""
    return _KZL_LINKLER[anahtar]


def kzl_kayit(v):
    """Kazanan listesi kaydını sözlüğe çevirir (eski düz metin kayıtlarıyla uyumlu)."""
    if isinstance(v, dict):
        return {"ad": str(v.get("ad") or ""),
                "link": str(v.get("link") or ""),
                "cekilis": str(v.get("cekilis") or "")}
    return {"ad": str(v or ""), "link": "", "cekilis": ""}


def kzl_ad(v):
    return kzl_kayit(v)["ad"]


def kzl_olustur(cid, d, ad):
    """Onaylanan kazanan için, kazandığı çekilişin bağlantısını taşıyan kayıt."""
    d = d or {}
    return {"ad": str(ad or ""),
            "link": kzl_link(cid, d.get("msg_id") or d.get("result_msg_id")),
            "cekilis": cekilis_adi_al(d, cid)}


def kzl_satir(v):
    """Liste satırı: @kullanıcıadı  <a href="...">Çekiliş Adı</a>"""
    k = kzl_kayit(v)
    ad = html_t(k["ad"])
    if not k["link"]:
        return ad
    return (f'{ad}  <a href="{html.escape(k["link"], quote=True)}">'
            f'{html_t(k["cekilis"] or "Çekiliş")}</a>')


_KZL_LINK_RX = re.compile(r't\.me/(?:c/)?[A-Za-z0-9_]+/\d+', re.I)
_KZL_URL_RX = re.compile(r'https?://[^\s<>"\']+', re.I)
_TG_MESAJ_RX = re.compile(
    r'(?:https?://)?(?:www\.)?t\.me/(?:c/(\d+)|([A-Za-z0-9_]+))/(\d+)(?:/(\d+))?',
    re.I)


def kzl_link_duzelt(txt):
    """Kullanıcının yazdığı metinden t.me bağlantısını çıkarır (yoksa "")."""
    m = _KZL_LINK_RX.search(str(txt or ""))
    return ("https://" + m.group(0).rstrip("/")) if m else ""


def kargo_kanit_coz(txt):
    """Kanıt metnindeki Telegram mesaj bağlantısını çözer (v2.80).

    Dönüş: (link, sohbet, mesaj_id). Özel grup/kanal bağlantısı
    (t.me/c/...) sohbet ID'sine çevrilir; genel bağlantıda @kullanıcıadı
    döner. Geçerli bir mesaj bağlantısı yoksa ("", None, None)."""
    ham = str(txt or "")
    m = _TG_MESAJ_RX.search(ham)
    if not m:
        return "", None, None
    sohbet = ("-100" + m.group(1)) if m.group(1) else ("@" + m.group(2))
    try:
        # Forum konularında bağlantı t.me/c/<sohbet>/<konu>/<mesaj> biçimindedir.
        mesaj = int(m.group(4) or m.group(3))
    except Exception:
        return "", None, None
    parca = ham[m.start():m.end()]
    link = "https://t.me/" + parca[parca.lower().find("t.me/") + 5:]
    return link.rstrip("/"), sohbet, mesaj


# ─────────────────────────────────────────────────────────────
# Kargo teslimi: çekiliş eşleştirme, seçim ve onay (v2.82)
# ─────────────────────────────────────────────────────────────
KANIT_ONERI_SURESI = 7 * 24 * 3600       # kazanan fotoğrafı ipucu 7 gün
KARGO_TESLIM_BEKLEYEN_SURESI = 24 * 3600  # yarım kalan teslim seçimi 24 saat


def cekilis_mesaj_eslesir(d, chat, mid):
    """Mesaj, çekilişin bot mesajlarından biri mi? (v2.82)

    Çekiliş paneli, sonuç mesajı, kazanan duyurusu ve teslim kanıtı
    mesajları eşleştirilir."""
    try:
        chat = str(chat)
        mid = str(mid)
    except Exception:
        return False
    if not chat or not mid or mid in ("0", "None"):
        return False
    d = d or {}
    ana = str(d.get("ana") or "")
    if str((d.get("msgs") or {}).get(chat) or "") == mid:
        return True
    if chat == ana and str(d.get("msg_id") or "") == mid:
        return True
    if str((d.get("result_msgs") or {}).get(chat) or "") == mid:
        return True
    if chat == ana and str(d.get("result_msg_id") or "") == mid:
        return True
    duy = d.get("duyuru_msg_ids")
    if isinstance(duy, dict):
        midler = duy.get(chat) or []
        if isinstance(midler, list) and any(str(x) == mid for x in midler):
            return True
    elif isinstance(duy, list) and chat == ana:
        if any(str(x) == mid for x in duy):
            return True
    if str(d.get("kargo_msg_id") or "") == mid:
        return True
    return False


def cekilisleri_mesajdan_bul(chat, mid, owner=None):
    """Bir mesajın ait olduğu sonuçlanmış çekiliş ID'lerini döndürür (v2.82)."""
    out = []
    for cid, d in v_yukle(SONUC_FILE).items():
        if not isinstance(d, dict):
            continue
        if owner is not None and str(d.get("owner")) != str(owner):
            continue
        if str(chat) not in cekilis_cidleri(d, cid):
            continue
        if cekilis_mesaj_eslesir(d, chat, mid):
            out.append(str(cid))
    return out


def cekilis_mesajindan_bul(chat, mid, owner=None):
    """Tek eşleşme varsa çekiliş ID'si, yoksa None (v2.82)."""
    eslesen = cekilisleri_mesajdan_bul(chat, mid, owner=owner)
    return eslesen[0] if len(eslesen) == 1 else None


def kanit_oneri_kaydet(owner, cid, chat, mid, link=""):
    """Kazananın teslim fotoğrafını hangi çekiliş için paylaştığını saklar."""
    if not owner or not cid:
        return False
    simdi = int(time.time())

    def _fn(db):
        for uid in list(db):
            kayit = db.get(uid)
            if (not isinstance(kayit, dict)
                    or simdi - int(kayit.get("ts") or 0) > KANIT_ONERI_SURESI):
                db.pop(uid, None)
        db[str(owner)] = {"cid": str(cid), "chat": str(chat),
                          "mid": int(mid or 0), "link": str(link or ""),
                          "ts": simdi}
        return True

    return bool(veri_guncelle(KANIT_ONERI_FILE, _fn))


def kanit_oneri_al(owner):
    db = v_yukle(KANIT_ONERI_FILE)
    if not isinstance(db, dict):
        return None
    k = db.get(str(owner))
    if not isinstance(k, dict):
        return None
    if time.time() - float(k.get("ts") or 0) > KANIT_ONERI_SURESI:
        def _sil(v):
            v.pop(str(owner), None)
        veri_guncelle(KANIT_ONERI_FILE, _sil)
        return None
    return k


def kanit_oneri_sil(owner, cid=None):
    db = v_yukle(KANIT_ONERI_FILE)
    if not isinstance(db, dict) or str(owner) not in db:
        return
    k = db.get(str(owner))
    if cid is None or (isinstance(k, dict) and str(k.get("cid")) == str(cid)):
        def _sil(v):
            v.pop(str(owner), None)
        veri_guncelle(KANIT_ONERI_FILE, _sil)


def kanit_oneri_mid_bul(owner, chat, mid, link=""):
    """Kanıt mesajı daha önce fotoğraf ipucu olarak kaydedildiyse cid döner."""
    k = kanit_oneri_al(owner)
    if not k:
        return None
    try:
        if int(k.get("mid") or 0) != int(mid or 0):
            return None
    except Exception:
        return None
    if chat and k.get("chat") and str(k.get("chat")) != str(chat):
        return None
    _k_link = str(k.get("link") or "")
    if link and _k_link and str(link) != _k_link:
        return None
    return str(k.get("cid") or "") or None


def teslim_bekleyen_kaydet(owner, k):
    """Grupta başlatılan teslim seçimini dosyaya yazar (yeniden başlatmaya dayanır)."""
    simdi = time.time()

    def _fn(db):
        for uid in list(db):
            kayit = db.get(uid)
            if (not isinstance(kayit, dict)
                    or simdi - float(kayit.get("ts") or 0) > KARGO_TESLIM_BEKLEYEN_SURESI):
                db.pop(uid, None)
        yeni = dict(k)
        yeni["ts"] = simdi
        db[str(owner)] = yeni
        return True

    return bool(veri_guncelle(KARGO_TESLIM_FILE, _fn))


def teslim_bekleyen_al(owner, tur=None):
    db = v_yukle(KARGO_TESLIM_FILE)
    if not isinstance(db, dict):
        return None
    k = db.get(str(owner))
    if not isinstance(k, dict):
        return None
    if time.time() - float(k.get("ts") or 0) > KARGO_TESLIM_BEKLEYEN_SURESI:
        def _sil(v):
            v.pop(str(owner), None)
        veri_guncelle(KARGO_TESLIM_FILE, _sil)
        return None
    if tur and k.get("tur") != tur:
        return None
    return k


def teslim_bekleyen_sil(owner):
    db = v_yukle(KARGO_TESLIM_FILE)
    if isinstance(db, dict) and str(owner) in db:
        def _sil(v):
            v.pop(str(owner), None)
        veri_guncelle(KARGO_TESLIM_FILE, _sil)


def kargo_teslim_fotograf_ipucu(m, cid):
    """Kazanan teslim fotoğrafını çekiliş mesajına yanıtla paylaştıysa
    sahibi için 'öne çıkan çekiliş' ipucu kaydeder (v2.82)."""
    try:
        if int(cid) > 0:
            return False
    except Exception:
        return False
    foto = bool(m.get("photo"))
    if not foto and m.get("document"):
        foto = str((m.get("document") or {}).get("mime_type", "")).startswith("image/")
    if not foto:
        return False
    kaynak = m.get("from") or {}
    uid = str(kaynak.get("id") or "")
    rep = (m.get("reply_to_message") or {}).get("message_id")
    if not uid or not rep:
        return False
    for gid in cekilisleri_mesajdan_bul(cid, rep):
        d = (v_yukle(SONUC_FILE) or {}).get(gid) or {}
        if d.get("kargo_teslim") or d.get("arsiv"):
            continue
        onayli = {str(x) for x in (d.get("onaylanan_idler") or [])}
        adlar = {str(x).lower() for x in (d.get("onaylananlar") or [])}
        uname = str(kaynak.get("username") or "").lower()
        if uid not in onayli and (not uname or f"@{uname}" not in adlar):
            continue
        link = mesaj_linki(cid, m.get("message_id")) or ""
        kanit_oneri_kaydet(d.get("owner"), gid, cid, m.get("message_id"), link)
        return True
    return False


def kzl_harici_link(txt):
    """Metindeki http(s) bağlantısını döndürür (Telegram mesaj linki olmasa da)."""
    m = _KZL_URL_RX.search(str(txt or ""))
    return m.group(0).rstrip(".,);") if m else ""


def kzl_link_kaydet(uid, kid, link):
    """Kazanan kaydına bağlantıyı yazar; çekiliş adı yoksa bulmayı dener."""
    liste = k_db.get(str(uid))
    if not isinstance(liste, dict) or kid not in liste:
        return False
    kayit = kzl_kayit(liste[kid])
    kayit["link"] = str(link or "")
    if not kayit.get("cekilis"):
        kayit["cekilis"] = kzl_link_adi(kayit["link"])
    liste[kid] = kayit
    v_kaydet(WIN_FILE, k_db)
    return True


def kzl_link_adi(link):
    """Bağlantıdan çekiliş adını bulmayı dener (bulamazsa grup adı / "")."""
    try:
        m = re.match(r'https://t\.me/(?:c/(\d+)|([A-Za-z0-9_]+))/(\d+)', link or "", re.I)
        if not m:
            return ""
        ic, uname, mid = m.group(1), m.group(2), str(int(m.group(3)))
        cid = ("-100" + ic) if ic else ""
        if uname:
            r = api("getChat", {"chat_id": "@" + uname})
            if r and r.get("ok"):
                cid = str((r.get("result") or {}).get("id") or cid)
        if not cid:
            return ""
        for kaynak in (v_yukle(SONUC_FILE), globals().get("c_data") or {}):
            d = (kaynak or {}).get(cid) if isinstance(kaynak, dict) else None
            if not isinstance(d, dict):
                continue
            mids = {str(d.get("msg_id")), str(d.get("result_msg_id"))}
            mids.update(str(x) for x in (d.get("result_msgs") or {}).values())
            if mid in mids:
                return cekilis_adi_al(d, cid)
        r = api("getChat", {"chat_id": cid})
        if r and r.get("ok"):
            return (r.get("result") or {}).get("title") or ""
    except Exception:
        pass
    return ""


def aktif_cekilisleri_gonder(sid):
    try:
        aktifler = []

        # c_data'nın anlık kopyası alınır. Ana döngü bu sırada kayıt ekleyip
        # silse bile "dictionary changed size during iteration" hatası oluşmaz.
        # Ayrıca bu fonksiyon artık veri dosyalarına YAZMAZ; böylece başka
        # kullanıcıların çekilişleri veya taze onaylar kaybolmaz.
        c_snapshot = dict(c_data)

        for c_id, d in c_snapshot.items():
            # Sonlandırılmakta olan çekilişi aktif gibi gösterme.
            if d.get("bitti"):
                continue
            if str(d.get("owner")) != str(sid):
                continue

            clean_cid = str(c_id)
            msg_id = d.get("msg_id", 0)
            k_say = len(d.get("users", {})) + len(d.get("yeni_users", {})) + len(d.get("eski_users", {}))

            if int(clean_cid) > 0:
                link_html = "<i>💬 Bot Özel Mesajında (DM) Başlatıldı</i>"
            elif msg_id:
                link_target = clean_cid[4:] if clean_cid.startswith("-100") else clean_cid
                link = f"https://t.me/c/{link_target}/{msg_id}"
                link_html = f"<a href=\"{link}\">Çekiliş Mesajına Git</a>"
            else:
                link_html = "<i>🔗 Mesaj bağlantısı bulunamadı</i>"

            bitis_parcalari = []
            if d.get("end", 0) > 0:
                bitis_parcalari.append(datetime.fromtimestamp(d["end"]).strftime("%d.%m.%Y %H:%M"))
            if d.get("limit", 0) > 0:
                bitis_parcalari.append(f"Katılım hedefi: {k_say}/{int(d['limit'])} kişi")
            bitis_str = " | ".join(bitis_parcalari) if bitis_parcalari else "Manuel Bitiş"

            kayit_satiri = (
                f"• <b>Grup:</b> {html_t(grup_adi_al(clean_cid))} (Devam Ediyor ⏳)\n"
                f"  👥 <b>Katılımcı:</b> {k_say} kişi{sponsor_satiri(d, '  ')}\n"
                f"  ⏳ <b>Bitiş:</b> {html_t(bitis_str)}\n"
                f"  🔗 {link_html}"
            )
            if d.get("soru") and d["soru"].get("metin"):
                kayit_satiri += f"\n  ❓ <b>Soru:</b> {html_t(d['soru']['metin'])}"
            if not d.get("end", 0):
                kayit_satiri += ("\n  🛑 <b>İptal:</b> DM → 📋 Çekilişlerim → "
                                 "bu çekiliş → İptal")
            aktifler.append(kayit_satiri)

        sonuclar_db = v_yukle(SONUC_FILE)
        for c_id, d in sonuclar_db.items():
            if str(d.get("owner")) != str(sid):
                continue
            # Kargo teslim edilmiş (arşivlenmiş) çekilişler listede görünmez.
            if d.get("kargo_teslim") or d.get("arsiv"):
                continue

            clean_cid = str(c_id)
            msg_id = d.get("msg_id", 0)
            res_mid = d.get("result_msg_id", 0)
            hedef_mid = res_mid if res_mid else msg_id

            if int(clean_cid) > 0:
                link_html = "<i>💬 Bot Özel Mesajında (DM) Başlatıldı</i>"
            elif hedef_mid:
                link_target = clean_cid[4:] if clean_cid.startswith("-100") else clean_cid
                link = f"https://t.me/c/{link_target}/{hedef_mid}"
                link_html = f"<a href=\"{link}\">Çekiliş Paneline Git</a>"
            else:
                link_html = "<i>🔗 Mesaj bağlantısı bulunamadı</i>"

            # v2.81: durum tek yerden (cekilis_asama); yedek kazanan
            # "Onay Bekliyor" göstermez.
            _em, _lb = cekilis_asama(clean_cid, d)
            durum_str = f"{_em} <b>{_lb}</b>"
            if d.get("asil"):
                detay_str = (f"  🏆 <b>Onaylanacak Asıl:</b> {len(d.get('asil', []))} | "
                             f"🎖 <b>Yedek:</b> {len(d.get('yedek', []))}")
            else:
                _onayli = d.get("onaylanan_idler") or d.get("onaylananlar") or []
                detay_str = f"  ✅ <b>Onaylanan Kazanan:</b> {len(_onayli)} kişi"

            aktifler.append(
                f"• <b>Grup:</b> {html_t(grup_adi_al(clean_cid))} ({durum_str})\n"
                f"{detay_str}{sponsor_satiri(d, '  ')}\n"
                f"  🔗 {link_html}"
            )

        if aktifler:
            sayi_str = sayiyi_emojiye_cevir(len(aktifler))
            msg_text = f"📋 <b>Aktif / İşlem Bekleyen Çekilişleriniz ({sayi_str} Adet):</b>\n\n" + "\n\n".join(aktifler)
        else:
            msg_text = "📭 Size ait aktif veya onay bekleyen çekiliş bulunmuyor."

        s_msg(str(sid), msg_text)
    except Exception as e:
        hata_logla(f"aktif_cekilisleri_gonder hata: {e}\n{traceback.format_exc()}")

# ─────────────────────────────────────────────────────────────
# SÜRESİZ ÇEKİLİŞ DM ZORUNLULUĞU / GÜNLÜK HATIRLATMA
# ─────────────────────────────────────────────────────────────

_BOT_UNAME = {"v": ""}

def bot_kullanici_adi():
    """Botun @kullanıcıadını (getMe) önbellekli olarak döndürür."""
    if _BOT_UNAME["v"]:
        return _BOT_UNAME["v"]
    try:
        me = api("getMe")
        if me and me.get("ok"):
            uname = (me.get("result") or {}).get("username")
            if uname:
                _BOT_UNAME["v"] = uname
                return uname
    except Exception:
        pass
    return ""

def bot_dm_linki():
    """Botun özel sohbet bağlantısını döndürür (getMe üzerinden)."""
    uname = bot_kullanici_adi()
    if uname:
        return f"https://t.me/{uname}?start=dm"
    return None

def dm_erisilebilir_mi(uid):
    """Botun kullanıcıya özelden yazıp yazamayacağını sessizce test eder.
    Kullanıcı botu DM'den başlatmamışsa Telegram 'chat not found' döndürür.
    Mesaj göndermez; sadece 'yazıyor' durumunu dener."""
    r = api("sendChatAction", {"chat_id": str(uid), "action": "typing"})
    return bool(r and r.get("ok"))

_BOT_ID = {"v": ""}

def bot_kendi_id():
    """Botun kendi kullanıcı ID'si (getMe, önbellekli)."""
    if _BOT_ID["v"]:
        return _BOT_ID["v"]
    try:
        me = api("getMe")
        if me and me.get("ok"):
            bid = (me.get("result") or {}).get("id")
            if bid:
                _BOT_ID["v"] = str(bid)
                return _BOT_ID["v"]
    except Exception:
        pass
    return ""

# ─────────────────────────────────────────────────────────────
# KATILIM ŞARTI: ZORUNLU KANAL/GRUP ÜYELİĞİ
# ─────────────────────────────────────────────────────────────

def sart_uye_mi(gid, uid):
    """Kişi kanalda/grupta üye mi? Sorgulanamıyorsa (bot yönetici değilse)
    engelleme yapılmaz, üye sayılır."""
    try:
        r = api("getChatMember", {"chat_id": str(gid), "user_id": str(uid)})
        if r and r.get("ok"):
            return (r.get("result") or {}).get("status") in (
                "creator", "administrator", "member", "restricted")
    except Exception:
        pass
    return True

def sart_eksikler(d, uid):
    return [s for s in (d.get("sartlar") or []) if not sart_uye_mi(s.get("id"), uid)]

def sart_mup(cid, uid, eksik):
    satirlar = []
    for s in eksik:
        link = s.get("link")
        if link:
            satirlar.append([{"text": f"➕ {s.get('ad', s.get('id'))}"[:60], "url": link}])
    satirlar.append([{"text": "✅ Üyeliği Kontrol Et",
                      "callback_data": f"sart:{cid}:{uid}"}])
    return {"inline_keyboard": satirlar}

def sart_metni(eksik, dm=True):
    liste = "\n".join([f"• {html_t(s.get('ad', s.get('id')))}" for s in eksik])
    if dm:
        return ("🔒 <b>Katılım şartı</b>\n\nÇekilişe katılmak için şu kanal/gruplara "
                "üye olmalısın:\n" + liste +
                "\n\nKatıldıktan sonra <b>✅ Üyeliği Kontrol Et</b> butonuna bas.")
    return ("🔒 <b>Katılım şartı:</b> şu kanal/gruplara katılmalısın:\n" + liste +
            "\n\n<i>Katıldıktan sonra '✅ Üyeliği Kontrol Et' butonuna bas.</i>")

def sart_bildirim_sil(cid, d, uid):
    bil = d.get("sart_bildirimleri") or {}
    kayit = bil.pop(str(uid), None)
    if not kayit:
        return
    # Çoklu grupta uyarı hangi sohbete gönderildiyse oradan silinir.
    _c, mid = _bildirim_yeri(kayit, cid)
    if mid:
        try:
            d_msg(str(_c), mid)
        except Exception:
            pass
        v_kaydet(DATA_FILE, c_data)

# Grup uyarısı kaç saniye sonra silinir. Kuyruk veri.json'da tutulur; böylece
# bot yeniden başlasa da (deploy/crash) uyarı silinmeden kalmaz.
SART_BILDIRIM_SURE = 60
SART_SUPUR_ARALIK = 10

def sart_bildirim_ekle(cid, d, uid, mid):
    """Grup uyarısını silme kuyruğuna ekler (restart'a dayanıklı)."""
    if not mid:
        return
    d.setdefault("sart_bildirimleri", {})[str(uid)] = {
        "mid": mid, "ts": time.time(), "cid": str(cid)}
    v_kaydet(DATA_FILE, c_data)

def sart_supur():
    """Süresi geçmiş grup uyarılarını siler. Eski (düz mid) kayıtları da
    temizler; açılışta bir kez çalıştığı için restart artıkları da gider."""
    simdi = time.time()
    degisti = False
    for ana, kayit in list((c_data or {}).items()):
        if not isinstance(kayit, dict):
            continue
        bil = kayit.get("sart_bildirimleri")
        if not isinstance(bil, dict):
            continue
        for uid in list(bil.keys()):
            bil_uid = bil[uid]
            if isinstance(bil_uid, dict):
                mid = bil_uid.get("mid")
                ts = float(bil_uid.get("ts") or 0)
                cid = bil_uid.get("cid") or kayit.get("ana") or ana
            else:  # eski kayıt biçimi: düz mesaj ID'si
                mid, ts, cid = bil_uid, 0, kayit.get("ana") or ana
            if simdi - ts < SART_BILDIRIM_SURE:
                continue
            if mid:
                try:
                    d_msg(str(cid), mid)
                except Exception:
                    pass
            bil.pop(uid, None)
            degisti = True
    if degisti:
        v_kaydet(DATA_FILE, c_data)

def sart_supurucu():
    while True:
        try:
            sart_supur()
        except Exception as e:
            hata_logla(f"sart_supur hata: {e}")
        time.sleep(SART_SUPUR_ARALIK)

def sart_dm_guncelle(cid, d, uid, metin):
    mid = (d.get("sart_dm_mesajlari") or {}).pop(str(uid), None)
    if mid:
        try:
            e_msg(str(uid), mid, metin, mup={})
        except Exception:
            pass
        v_kaydet(DATA_FILE, c_data)

def sart_bildirimlerini_temizle(cid, d):
    for uid in list((d.get("sart_bildirimleri") or {}).keys()):
        sart_bildirim_sil(cid, d, uid)
    for uid in list((d.get("sart_dm_mesajlari") or {}).keys()):
        sart_dm_guncelle(cid, d, uid, "ℹ️ Çekiliş sonuçlandı; üyelik şartı kontrolü kapatıldı.")

def sart_bildirim_gonder(cid, uid, d, un, eksik, gonder_cid=None):
    """Üyelik uyarısı: önce DM (kalıcı), DM kapalıysa grupta etiketli (1 dk).

    cid: çekiliş kaydının anahtarı (butonlar buradan çözülür).
    gonder_cid: uyarının gönderileceği sohbet; çoklu grupta kişinin tıkladığı grup."""
    uid_s = str(uid)
    gonder = str(gonder_cid or cid)
    # v2.72: "Katıl"a basılan grubu hatırla. Kişi şartı tamamlayıp
    # "Üyeliği Kontrol Et"e bastığında katılımın grubu bu olur.
    try:
        if int(gonder) < 0:
            d.setdefault("join_bekle", {})[uid_s] = gonder
            v_kaydet(DATA_FILE, c_data)
    except Exception:
        pass
    sart_bildirim_sil(cid, d, uid_s)
    mup = sart_mup(cid, uid_s, eksik)
    if dm_erisilebilir_mi(uid):
        eski = (d.get("sart_dm_mesajlari") or {}).pop(uid_s, None)
        if eski:
            try:
                api("deleteMessage", {"chat_id": uid_s, "message_id": eski})
            except Exception:
                pass
        r = s_msg(uid_s, sart_metni(eksik, True), mup=mup)
        if r and r.get("ok"):
            mid = (r.get("result") or {}).get("message_id")
            if mid:
                d.setdefault("sart_dm_mesajlari", {})[uid_s] = mid
                v_kaydet(DATA_FILE, c_data)
            return "dm"
    r2 = s_msg(gonder, f"{un} " + sart_metni(eksik, False), mup=mup)
    if r2 and r2.get("ok"):
        mid = (r2.get("result") or {}).get("message_id")
        if mid:
            sart_bildirim_ekle(gonder, d, uid_s, mid)
        return "grup"
    return None

def sart_engel_mi(cid, uid, d, un, cb=None, gonder_cid=None):
    """Şart eksikse bildirimi gönderir ve True döner (katılım engellenir)."""
    eksik = sart_eksikler(d, uid)
    if not eksik:
        sart_bildirim_sil(cid, d, uid)
        return False
    sart_bildirim_gonder(cid, uid, d, un, eksik, gonder_cid=gonder_cid)
    if cb:
        threading.Thread(target=api, args=("answerCallbackQuery", {
            "callback_query_id": cb["id"],
            "text": "🔒 Önce şarttaki kanal/gruplara katıl, sonra 'Üyeliği Kontrol Et'e bas.",
            "show_alert": True})).start()
    return True

def sart_coz(param):
    """Şart kanal/grubunu çözer; bot yönetici değilse şart eklenmez.
    Dönüş: (sart_dict, hata_mesaji)"""
    p = (param or "").strip()
    if not p:
        return None, "⚠️ Bir kanal/grup bilgisi girin."
    if p.startswith(("https://t.me/+", "t.me/+", "https://t.me/joinchat/", "t.me/joinchat/")):
        return None, ("⚠️ Özel davet bağlantısıyla üyelik kontrol edilemez.\n"
                      "@kullanıcıadı veya grup/kanal ID'si girin.")
    gid, ad = grup_coz(p)
    if not gid:
        return None, "⚠️ Kanal/grup bulunamadı. @kullanıcıadı, ID veya t.me bağlantısı girin."
    bot_id = bot_kendi_id()
    r = api("getChatMember", {"chat_id": gid, "user_id": bot_id}) if bot_id else None
    if not (r and r.get("ok") and (r.get("result") or {}).get("status")
            in ("creator", "administrator")):
        return None, (f"⚠️ <b>{html_t(ad)}</b>: bot bu kanal/grupta yönetici değil.\n"
                      "Üyelik kontrolü için botu yönetici yapıp tekrar ekleyin. Şart eklenmedi.")
    ch = api("getChat", {"chat_id": gid})
    res = (ch or {}).get("result") or {}
    uname = res.get("username")
    link = f"https://t.me/{uname}" if uname else res.get("invite_link")
    if not link:
        return None, (f"⚠️ <b>{html_t(ad)}</b> için katılım bağlantısı bulunamadı.\n"
                      "@kullanıcıadı olan bir kanal/grup girin.")
    return {"id": str(gid), "ad": ad, "link": link}, None

def katilim_basarili_bildir(gcid, uid, d, un):
    """Başarılı katılım bildirimi: DM varsa DM'den, yoksa gruptan @etiketli mesaj.
    DM mesajları asla silinmez; grup mesajı kısa süre sonra silinir."""
    uid_s = str(uid)
    gosterim = un if str(un).startswith("@") else f"@{un}"
    basari_txt = f"✅ {html_t(gosterim)} çekilişe başarıyla katıldınız! 🎉"
    # Varsa sart DM mesajını güncelle (DM silinmez).
    sart_dm_mid = (d.get("sart_dm_mesajlari") or {}).get(uid_s)
    if sart_dm_mid:
        r = e_msg(uid_s, sart_dm_mid, basari_txt, mup={})
        if r and r.get("ok"):
            d.setdefault("sart_dm_mesajlari", {})[uid_s] = sart_dm_mid
            v_kaydet(DATA_FILE, c_data)
            return
        # Güncellenemediyse referansı bırakma, yeni DM dene.
        try:
            (d.get("sart_dm_mesajlari") or {}).pop(uid_s, None)
        except Exception:
            pass
    if dm_erisilebilir_mi(uid):
        r = s_msg(uid_s, basari_txt)
        if r and r.get("ok"):
            return
    r2 = s_msg(str(gcid), basari_txt)
    if r2 and r2.get("ok"):
        mid = (r2.get("result") or {}).get("message_id")
        if mid:
            threading.Thread(target=gecikmeli_sil, args=(str(gcid), mid, 60)).start()


def katilim_tamamla(cid, uid, d, un, cb, secid=None, bildirim_cid=None):
    """Şartlar tamamlandıktan sonra katılımı sonuçlandırır (soru veya kayıt).

    bildirim_cid: kişinin 'Katıl'a bastığı sohbet. Çoklu grup çekilişinde soru
    ve bildirim yalnızca o gruba gider (ana gruba değil)."""
    ana, d = cekilis_ana(cid, d)
    if not d:
        return
    gonder = str(bildirim_cid or cid)
    un_clean = un.replace('<', '').replace('>', '')
    soru = d.get("soru") or {}
    if soru.get("secenekler") and not secid:
        yer = katilim_sorusu_gonder(gonder, uid, d, un, panel_cid=ana)
        threading.Thread(target=api, args=("answerCallbackQuery", {
            "callback_query_id": cb["id"],
            "text": ("❓ Katılım sorusu gönderildi. Lütfen yanıtla." if yer
                     else "⚠️ Katılım sorusu gönderilemedi. Lütfen tekrar dene."),
            "show_alert": not bool(yer)})).start()
        return
    # v2.72: katılımın yapıldığı sohbet. Şart uyarısı DM'den geldiyse bildirim
    # cid'i özel sohbet olur; kayıt için çekiliş sohbeti (cid) esas alınır.
    try:
        _join = str(cid) if int(str(cid)) < 0 else str(gonder)
    except Exception:
        _join = str(gonder)
    k_say = katilimci_ekle(ana, uid, un_clean, secid, kaynak_cid=_join)
    threading.Thread(target=api, args=("answerCallbackQuery", {
        "callback_query_id": cb["id"],
        "text": "✅ Çekilişe başarıyla katıldın! 🎉", "show_alert": False})).start()
    katilim_basarili_bildir(gonder, uid, d, un_clean)
    limit = int(d.get("limit", 0) or 0)
    if limit and k_say >= limit:
        bitir(ana, d)
        cekilis_kayitlarini_sil(d, ana)
        v_kaydet(DATA_FILE, c_data)
        return
    panelleri_guncelle(d, k_say, ana)

def sart_callback(cb, cid, uid):
    data = cb.get("data", "")

    def cevap(t=None, a=False):
        threading.Thread(target=api, args=("answerCallbackQuery", {
            "callback_query_id": cb["id"], "text": t or "", "show_alert": a})).start()

    try:
        _, gcid, hedef = data.split(":", 2)
    except Exception:
        cevap()
        return
    if uid != hedef:
        cevap("⛔ Bu kontrol başka bir katılımcıya ait.", True)
        return
    d = c_data.get(gcid)
    if not d or d.get("bitti"):
        cevap("⚠️ Bu çekiliş sona ermiş!", True)
        try:
            d_msg(cid, cb["message"]["message_id"])
        except Exception:
            pass
        return
    if (uid in d.get("users", {}) or uid in d.get("yeni_users", {})
            or uid in d.get("eski_users", {})):
        cevap("⚠️ Zaten kayıtlısın!")
        sart_bildirim_sil(gcid, d, uid)
        sart_dm_guncelle(gcid, d, uid, "✅ Zaten bu çekilişe kayıtlısın.")
        return
    eksik = sart_eksikler(d, uid)
    if eksik:
        mup = sart_mup(gcid, uid, eksik)
        if int(cid) > 0:
            e_msg(cid, cb["message"]["message_id"], sart_metni(eksik, True), mup=mup)
        else:
            _un = f"@{cb['from'].get('username')}" if cb["from"].get("username") else ""
            e_msg(cid, cb["message"]["message_id"],
                  f"{_un} " + sart_metni(eksik, False), mup=mup)
            sart_bildirim_ekle(cid, d, uid, cb["message"]["message_id"])
        adlar = ", ".join(str(s.get("ad", s.get("id"))) for s in eksik)
        cevap(f"🔒 Hâlâ üye değilsin: {adlar}", True)
        return
    sart_bildirim_sil(gcid, d, uid)
    uname = cb["from"].get("username")
    if not uname:
        cevap("❌ Katılmak için @kullanıcıadın olmalı.", True)
        return
    katilim_tamamla(gcid, uid, d, f"@{uname}", cb, bildirim_cid=cid)


def hatirlatma_db_yukle():
    db = v_yukle(HATIRLATMA_FILE)
    if not isinstance(db, dict):
        db = {}
    if not isinstance(db.get("programlar"), dict):
        db["programlar"] = {}
    if not isinstance(db.get("son_gonderim"), dict):
        db["son_gonderim"] = {}
    return db

def hatirlatma_ekle(cid, uid, baslangic=None):
    """Süresiz çekilişi günlük hatırlatma programına ekler.
    Oluşturma anında aktif liste zaten DM'den gönderildiği için o gün
    tekrar gönderilmez; hatırlatma ertesi gün aynı saatte başlar."""
    b = baslangic or datetime.now()
    db = hatirlatma_db_yukle()
    db["programlar"][str(cid)] = {
        "owner": str(uid),
        "saat": int(b.hour),
        "dakika": int(b.minute),
        "baslangic": int(time.time())
    }
    db["son_gonderim"][str(uid)] = b.strftime("%Y-%m-%d")
    v_kaydet(HATIRLATMA_FILE, db)

def hatirlatma_sil(cid):
    db = hatirlatma_db_yukle()
    degisti = False
    if str(cid) in db["programlar"]:
        del db["programlar"][str(cid)]
        degisti = True
    # v2.76: tamamlanmayan çekiliş hatırlatma programından da düşür.
    _tk = db.get("tamamlanmayan")
    if isinstance(_tk, dict) and str(cid) in _tk:
        del _tk[str(cid)]
        degisti = True
    if degisti:
        v_kaydet(HATIRLATMA_FILE, db)

def gunluk_hatirlatma_kontrol(simdi=None):
    """Süresiz çekiliş sahiplerine günde en fazla bir kez, çekilişi
    başlattıkları saatte aktif çekiliş listesini DM'den gönderir."""
    simdi = simdi or datetime.now()
    db = hatirlatma_db_yukle()
    programlar = db["programlar"]
    son = db["son_gonderim"]
    bugun = simdi.strftime("%Y-%m-%d")
    degisti = False

    for cid in list(programlar.keys()):
        p = programlar.get(cid) or {}
        # Çekiliş artık aktif değilse programdan düşür.
        if cid not in c_data or c_data[cid].get("bitti"):
            del programlar[cid]
            degisti = True
            continue

        uid = str(p.get("owner", ""))
        if not uid or son.get(uid) == bugun:
            continue
        # Başlatıldığı saatten önce gönderme; bot kapalı kaldıysa
        # aynı gün içinde ilk fırsatta gönder.
        if int(simdi.hour) < int(p.get("saat", 0)):
            continue

        try:
            aktif_cekilisleri_gonder(uid)
            son[uid] = bugun
            degisti = True
        except Exception as e:
            hata_logla(f"gunluk_hatirlatma_kontrol hata: {e}")

    # Eski günlerin kayıtlarını temizle (dosya şişmesin).
    for uid in list(son.keys()):
        if son[uid] != bugun:
            del son[uid]
            degisti = True

    if degisti:
        v_kaydet(HATIRLATMA_FILE, db)

# ─────────────────────────────────────────────────────────────
# TAMAMLANMAYAN ÇEKİLİŞLER İÇİN GÜNLÜK DM HATIRLATMASI (v2.76)
# ─────────────────────────────────────────────────────────────

TAMAMLANMAYAN_GUNLUK_MAKS = 5   # bir sahibe günde en fazla kaç hatırlatma
TAMAMLANMAYAN_KARGO_ARA_SN = 24 * 60 * 60   # v3.04: kargo linki sonrası 1 gün ara


def _tamamlanmayan_kargo_linki_gonderildi_mi(cid, simdi=None):
    """v3.04: Kargo takip linki kazanana son 1 gün içinde gönderildiyse True.

    `kargolandi` olan ve takip linki bulunan geçerli bir kargo kaydının
    `kargo_ts` zamanı 24 saatten yeniyse günlük hatırlatma o gün atlanır;
    bir gün sonra kaldığı yerden devam eder."""
    if isinstance(simdi, datetime):
        simdi_ts = simdi.timestamp()
    else:
        try:
            simdi_ts = float(simdi) if simdi is not None else time.time()
        except Exception:
            simdi_ts = time.time()
    try:
        db = _kargo_db()
    except Exception:
        return False
    for v in db.values():
        if not isinstance(v, dict):
            continue
        if str(v.get("cid")) != str(cid):
            continue
        if v.get("durum") == "iptal" or not v.get("kargolandi"):
            continue
        if not str(v.get("kargo_link") or "").strip():
            continue
        try:
            ts = float(v.get("kargo_ts") or 0)
        except Exception:
            ts = 0
        if ts > 0 and 0 <= (simdi_ts - ts) < TAMAMLANMAYAN_KARGO_ARA_SN:
            return True
    return False


def tamamlanmayan_db(db=None):
    """HATIRLATMA_FILE içindeki 'tamamlanmayan' bölümünü döndürür/temizler."""
    db = db if db is not None else hatirlatma_db_yukle()
    if not isinstance(db.get("tamamlanmayan"), dict):
        db["tamamlanmayan"] = {}
    return db


def tamamlanmayan_cekilisler(uid=None):
    """Sonuçlanmış ama tamamlanmamış çekilişler: [(cid, kayit), ...].

    Tamamlanmış (tamamlandi) veya arşivlenmiş (kargo_teslim/arsiv) kayıtlar
    birikme yapmadığı için hatırlatmaya dahil edilmez."""
    liste = []
    for cid, d in (v_yukle(SONUC_FILE) or {}).items():
        if not isinstance(d, dict):
            continue
        cid = str(cid)
        if d.get("tamamlandi") or d.get("kargo_teslim") or d.get("arsiv"):
            continue
        owner = str(d.get("owner") or "")
        if not owner:
            continue
        if uid is not None and owner != str(uid):
            continue
        liste.append((cid, d))
    return liste


def _hatirlatma_saati(d, varsayilan):
    """Çekilişin başlatıldığı saat (yoksa bitiş saati, o da yoksa varsayılan)."""
    for _alan in ("baslangic", "end"):
        try:
            _ts = float(d.get(_alan) or 0)
        except Exception:
            _ts = 0
        if _ts > 0:
            return datetime.fromtimestamp(_ts).hour
    return int(varsayilan)


def tamamlanmayan_hatirlat_gonder(uid, cid, d):
    """Tek çekiliş için hatırlatma DM'i gönderir. Dönüş: True/False."""
    cid = str(cid)
    asil = list(d.get("asil") or [])
    _em, _lb = cekilis_asama(cid, d)
    satirlar = ["⏰ <b>Çekiliş hatırlatması</b>",
                f"\n🎁 <b>{html_t(cekilis_adi_al(d, cid))}</b>",
                f"👥 <b>Grup:</b> {html_t(grup_adi_al(cid))}",
                f"{_em} <b>Durum:</b> {html_t(_lb)}"]
    if asil:
        satirlar.append(f"🏆 <b>Onay bekleyen:</b> {len(asil)} kişi")
    satirlar.append("\n📋 <b>Detay</b> butonundan kazananları onaylayabilir, kargo "
                    "adımını yürütebilir, yeniden kura çekebilir veya çekilişi "
                    "iptal edebilirsiniz.")
    satirlar.append("<i>Bu hatırlatma günde bir kez, çekilişi başlattığınız "
                    "saatte gönderilir.</i>")
    mup = {"inline_keyboard": [
        [{"text": "📋 Detay", "callback_data": f"cdet:{cid}"}],
        [{"text": "⬅️ Geri", "callback_data": "panel:cekilisler"}],
    ]}
    r = s_msg(str(uid), "\n".join(satirlar), mup=mup)
    return bool(r and r.get("ok"))


def tamamlanmayan_hatirlat_kontrol(simdi=None):
    """Tamamlanmayan çekilişlerin sahibine günde en fazla bir kez, çekilişi
    başlattığı saatte DM hatırlatması gönderir (v2.76)."""
    simdi = simdi or datetime.now()
    bugun = simdi.strftime("%Y-%m-%d")
    db = tamamlanmayan_db()
    kayitlar = db["tamamlanmayan"]
    bekleyenler = {cid: (str(d.get("owner") or ""), d)
                   for cid, d in tamamlanmayan_cekilisler()}
    degisti = False

    for cid in list(kayitlar.keys()):
        if cid not in bekleyenler:
            del kayitlar[cid]
            degisti = True

    gonderilen = {}
    for cid, (uid, d) in bekleyenler.items():
        p = kayitlar.get(cid)
        if not isinstance(p, dict):
            # İlk kez görülüyor: saat, çekilişin başladığı saat olarak sabitlenir.
            p = {"owner": uid, "saat": _hatirlatma_saati(d, simdi.hour), "son": ""}
            kayitlar[cid] = p
            degisti = True
        if str(p.get("owner")) != uid:
            p["owner"] = uid
            degisti = True
        if p.get("son") == bugun:
            continue
        if int(simdi.hour) < int(p.get("saat", 0)):
            continue
        # v3.04: kargo takip linki kazanana gönderildiyse bir gün ara ver;
        # ertesi gün hatırlatma kaldığı yerden devam eder.
        if _tamamlanmayan_kargo_linki_gonderildi_mi(cid, simdi):
            p["son"] = bugun
            degisti = True
            continue
        if gonderilen.get(uid, 0) >= TAMAMLANMAYAN_GUNLUK_MAKS:
            continue
        try:
            # Gönderim başarısız olsa da (bot engellenmiş vb.) günü kapat:
            # aksi hâlde her döngüde tekrar denenip API'yi yorar.
            okundu = tamamlanmayan_hatirlat_gonder(uid, cid, d)
            p["son"] = bugun
            degisti = True
            if okundu:
                gonderilen[uid] = gonderilen.get(uid, 0) + 1
        except Exception as e:
            p["son"] = bugun
            degisti = True
            hata_logla(f"tamamlanmayan_hatirlat_kontrol hata ({cid}): {e}")

    if degisti:
        v_kaydet(HATIRLATMA_FILE, db)

# ─────────────────────────────────────────────────────────────
# BOT YÖNETİCİSİ / BAKIM MODU / İSTATİSTİK / DURUM
# ─────────────────────────────────────────────────────────────

def sahipler():
    v = v_yukle(SAHIP_FILE)
    if isinstance(v, list):
        return [str(x) for x in v]
    if isinstance(v, dict):
        return [str(x) for x in v.get("idler", [])]
    return []  # sahip kimligi sahipler.json dosyasindan okunur

def bot_sahibi_mi(uid):
    try:
        return str(uid) in sahipler()
    except Exception:
        return False


# ── Disk bekçisi ─────────────────────────────────────────────────
# Router'ın kalıcı alanı (overlay) dolarsa cihaz açılışta RAM üzerinden,
# fabrika ayarındaymış gibi açılır. Bu yüzden boş alan erken haber verilir.
DISK_UYARI_MB = 10          # boş alan bunun altına düşünce bot sahibine DM
DISK_UYARI_ARALIK = 86400   # aynı uyarı en fazla günde bir kez


def disk_bos_mb(yol='/'):
    """Boş disk alanını MB cinsinden döndürür (öğrenilemezse None)."""
    try:
        if not hasattr(os, 'statvfs'):
            return None      # Windows'ta (test ortamı) yok sayılır
        s = os.statvfs(yol)
        return int(s.f_bavail * s.f_frsize / (1024 * 1024))
    except Exception:
        return None


def eski_baklari_temizle(sakla=3):
    """cekilis.py.bak-* dosyalarından en yeni `sakla` tanesi kalır."""
    try:
        baklar = sorted(glob.glob(os.path.join(DATA_DIR, 'cekilis.py.bak-*')),
                        key=os.path.getmtime, reverse=True)
        for yol in baklar[sakla:]:
            try:
                os.remove(yol)
            except Exception:
                pass
    except Exception:
        pass


def disk_uyari_kontrol():
    """Boş alan azsa bot sahibine günde en fazla bir kez DM gönderir."""
    bos = disk_bos_mb()
    if bos is None or bos >= DISK_UYARI_MB:
        return
    simdi = time.time()
    if simdi - float(ayarlar.get('disk_uyari_ts', 0) or 0) < DISK_UYARI_ARALIK:
        return
    ayarlar['disk_uyari_ts'] = simdi
    try:
        v_kaydet(AYAR_FILE, ayarlar)
    except Exception:
        pass
    metin = ("💾 <b>Router diski azalıyor</b>\n\n"
             f"Boş alan: <b>{bos} MB</b> (eşik {DISK_UYARI_MB} MB).\n"
             "Disk tamamen dolarsa cihaz yeniden başlatıldığında fabrika ayarında açılır.\n\n"
             "Çözüm: PC'den <code>araclar/deploy.ps1</code> çalıştırın; "
             "eski yedekleri kendisi budar.")
    for s in sahipler():
        try:
            s_msg(s, metin)
        except Exception:
            pass

def bakim_kapat(sebep="", bildir=True):
    v_kaydet(BAKIM_FILE, {"acik": False, "kapatildi": time.time(), "sebep": sebep})
    if bildir:
        for a in sahipler():
            try:
                s_msg(a, f"🔓 <b>Bakım modu otomatik kapatıldı.</b>\n📌 Sebep: {html_t(sebep)}")
            except Exception:
                pass

def bakim_durumu():
    b = v_yukle(BAKIM_FILE)
    if not isinstance(b, dict) or not b.get("acik"):
        return None
    simdi = time.time()
    bitis = float(b.get("bitis") or 0)
    son = float(b.get("son_hareket") or b.get("baslangic") or 0)
    if bitis and simdi >= bitis:
        bakim_kapat("süre doldu")
        return None
    if son and (simdi - son) >= BAKIM_OTO_CIKIS:
        bakim_kapat("15 dakika işlem olmadı")
        return None
    return b

def bakim_hareket():
    b = v_yukle(BAKIM_FILE)
    if isinstance(b, dict) and b.get("acik"):
        b["son_hareket"] = time.time()
        v_kaydet(BAKIM_FILE, b)

def bakim_acilis_metni(b):
    """Bakımın ne zaman açılacağını insan dilinde yazar."""
    simdi = time.time()
    bitis = float(b.get("bitis") or 0)
    if bitis:
        kalan = max(0, int(bitis - simdi))
        return (f"Tahmini açılış: <b>{datetime.fromtimestamp(bitis).strftime('%d.%m.%Y %H:%M')}</b> "
                f"(yaklaşık {sure_yazi(kalan)} sonra)")
    son = float(b.get("son_hareket") or b.get("baslangic") or simdi)
    oto = son + BAKIM_OTO_CIKIS
    kalan = max(0, int(oto - simdi))
    return (f"En geç <b>{datetime.fromtimestamp(oto).strftime('%d.%m.%Y %H:%M')}</b> itibarıyla "
            f"otomatik açılacak (yaklaşık {sure_yazi(kalan)} sonra)")

def bakim_bilgilendir(cid, uid, mid=None, ad=None):
    """Bakımdayken engellenen kullanıcıya önce DM, DM kapalıysa gruba bilgi verir.
    Bilgilendirme mesajı 1 dakika sonra silinir (normal uyarılardan daha uzun)."""
    b = bakim_durumu()
    if not b:
        return None

    acilis = bakim_acilis_metni(b)
    temel = ("🔧 <b>Bot şu anda bakımda.</b>\n"
             "Güncelleme çalışması yapılıyor; bu sırada yeni çekiliş başlatılamaz ve işlemler geçici olarak durduruldu.\n"
             f"⏳ {acilis}\n"
             "✅ Aktif çekilişler etkilenmez, katılım devam eder.")

    # 1) Önce kullanıcıya DM göndermeyi dene.
    dm_r = s_msg(str(uid), temel)
    if dm_r and dm_r.get("ok"):
        if mid:
            threading.Thread(target=her_yerde_gecikmeli_sil, args=(cid, mid, 60)).start()
        return "dm"

    # 2) DM kapalı/ulaşılamıyor ise gruba açıklama yaz.
    if int(cid) < 0:
        on = f"{html_t(ad)} " if ad else ""
        grup_txt = (f"{on}🔧 <b>Bot şu anda bakımda.</b>\n"
                    "Güncelleme çalışması yapılıyor; bu sırada yeni çekiliş başlatılamaz ve işlemler geçici olarak durduruldu.\n"
                    f"⏳ {acilis}\n"
                    "✅ Aktif çekilişler etkilenmez, katılım devam eder.\n\n"
                    "<i>🧹 Bu mesaj 1 dakika sonra silinecek.</i>")
        r = s_msg(cid, grup_txt)
        if r and r.get("ok"):
            threading.Thread(target=her_yerde_gecikmeli_sil, args=(cid, r["result"]["message_id"], 60)).start()
        if mid:
            threading.Thread(target=her_yerde_gecikmeli_sil, args=(cid, mid, 60)).start()
        return "grup"
    return "yok"

def komut_adi(txt):
    parcalar = txt.split()
    if not parcalar:
        return ""
    return parcalar[0].split("@")[0].lower()

def istatistik_artir(katilimci=0):
    s = v_yukle(STATS_FILE) or {}
    if not isinstance(s, dict):
        s = {}
    simdi = int(time.time())
    s["toplam_cekilis"] = int(s.get("toplam_cekilis", 0)) + 1
    s["toplam_katilim"] = int(s.get("toplam_katilim", 0)) + int(katilimci or 0)
    s["son_cekilis"] = simdi
    if not s.get("ilk_cekilis"):
        s["ilk_cekilis"] = simdi
    v_kaydet(STATS_FILE, s)

def sure_yazi(sn):
    sn = int(max(0, sn))
    g, kalan = divmod(sn, 86400)
    sa, kalan = divmod(kalan, 3600)
    dk, s2 = divmod(kalan, 60)
    p = []
    if g:
        p.append(f"{g}g")
    if sa:
        p.append(f"{sa}s")
    if dk:
        p.append(f"{dk}dk")
    if not p:
        p.append(f"{s2}sn")
    return " ".join(p)

def _durum_tamamlanmis_mi(x):
    """Çekiliş komple tamamlandı mı? (v2.93) Tamamlanan sayacına yalnızca
    tamamlandi / kargo_teslim / arsiv işaretli kayıtlar girer."""
    return bool(isinstance(x, dict) and
                (x.get("tamamlandi") or x.get("kargo_teslim") or x.get("arsiv")))


def _durum_gorunur_fn(uid_s, uname, sahip):
    def _gorunur(cid):
        if sahip:
            return True
        try:
            goster, _ = grup_erisim_bilgi(str(cid), uid_s, uname)
            return bool(goster)
        except Exception:
            return False
    return _gorunur


def durum_kapsam(uid=None, uname=None):
    """(aktifler, sonuclar, sahip) — bot sahibi için tümü,
    normal üye için yalnızca botla ortak olduğu gruplar.
    Devam eden (aktif) ve henüz tamamlanmamış sonuç kayıtlarını döndürür."""
    uid_s = str(uid) if uid is not None else ""
    sahip = (not uid_s) or bot_sahibi_mi(uid_s)
    _gorunur = _durum_gorunur_fn(uid_s, uname, sahip)

    aktifler = [(str(c), x) for c, x in dict(c_data).items()
                if isinstance(x, dict) and not x.get("bitti") and _gorunur(c)]
    sonuc_db = v_yukle(SONUC_FILE) or {}
    # Tamamlanmış (tamamlandi/kargo_teslim/arsiv) çekilişler bekleme listesinde görünmez.
    sonuclar = [(str(c), x) for c, x in sonuc_db.items()
                if isinstance(x, dict) and not _durum_tamamlanmis_mi(x) and _gorunur(c)]
    return aktifler, sonuclar, sahip


def durum_tamamlanan_sayisi(uid=None, uname=None):
    """Komple tamamlanmış (tamamlandi / kargo_teslim / arsiv) çekiliş sayısı (v2.93)."""
    uid_s = str(uid) if uid is not None else ""
    sahip = (not uid_s) or bot_sahibi_mi(uid_s)
    _gorunur = _durum_gorunur_fn(uid_s, uname, sahip)
    sonuc_db = v_yukle(SONUC_FILE) or {}
    return sum(1 for c, x in sonuc_db.items()
               if _durum_tamamlanmis_mi(x) and _gorunur(c))


def durum_metni(uid=None, uname=None, kapsam=None):
    simdi = time.time()
    aktifler, sonuclar, sahip = kapsam or durum_kapsam(uid, uname)
    # v2.93: her aşama ayrı sayılır (onay / paket / kargo); tamamlanan ayrı.
    asama = {"⏳": 0, "📦": 0, "🚚": 0}
    for cid, d in sonuclar:
        em, _lb = cekilis_asama(cid, d)
        if em in asama:
            asama[em] += 1
    tamamlanan = durum_tamamlanan_sayisi(uid, uname)
    b = bakim_durumu()
    satirlar = ["📊 <b>BOT DURUMU</b>", f"🔖 Sürüm: <b>{SURUM}</b>"]

    if b:
        if float(b.get("bitis") or 0):
            k = max(0, int(float(b["bitis"]) - simdi))
            satirlar.append(f"🔧 Durum: <b>BAKIMDA</b> (kalan {sure_yazi(k)})")
        else:
            son = float(b.get("son_hareket") or b.get("baslangic") or simdi)
            k = max(0, int(son + BAKIM_OTO_CIKIS - simdi))
            satirlar.append(f"🔧 Durum: <b>BAKIMDA</b> (oto kapanmaya {sure_yazi(k)})")
    else:
        satirlar.append("🔧 Durum: Normal ✅")

    if yeni_yil_kapali_mi(simdi):
        satirlar.append("📅 Yeni çekilişler: <b>Kapalı</b> (yılbaşı dönemi · 24 Aralık – 19 Ocak)")
    else:
        satirlar.append("📅 Yeni çekilişler: <b>Açık</b> ✅")

    satirlar.append(f"⏱ Çalışma: {sure_yazi(simdi - BASLANGIC)}")
    satirlar.append("━━━━━━━━━━━━━━━━")
    if sahip:
        satirlar.append(f"🟢 Aktif çekiliş: <b>{len(aktifler)}</b>")
    else:
        satirlar.append(f"🟢 Ortak gruplarınızdaki aktif çekiliş: <b>{len(aktifler)}</b>")
    if aktifler:
        satirlar.append("   <i>Detaylar ve mesaj bağlantıları için aşağıdaki butona basın.</i>")
    satirlar.append(f"⏳ Onay bekleyen: <b>{asama['⏳']}</b>")
    satirlar.append(f"📦 Paket hazırlanıyor: <b>{asama['📦']}</b>")
    satirlar.append(f"🚚 Kargo teslim bekleniyor: <b>{asama['🚚']}</b>")
    satirlar.append("━━━━━━━━━━━━━━━━")
    satirlar.append(f"✅ Tamamlanan çekiliş: <b>{tamamlanan}</b>")
    if sahip:
        st = v_yukle(STATS_FILE) or {}
        satirlar.append(f"👥 Toplam katılım: <b>{int(st.get('toplam_katilim', 0))}</b>")
    return "\n".join(satirlar)

def durum_cekilisleri_gonder(uid, uname=None):
    """/durum butonu: sahibine tüm, normal üyeye ortak gruplardaki
    çekilişleri mesaj bağlantılarıyla listeler."""
    try:
        uid_s = str(uid)
        aktifler, sonuclar, sahip = durum_kapsam(uid_s, uname)
        bloklar = []

        for clean_cid, d in aktifler:
            ad = cekilis_adi_al(d, clean_cid)
            link = mesaj_linki(clean_cid, d.get("msg_id"))
            ad_html = (f'<a href="{link}">{html_t(ad)}</a>' if link
                       else f"<b>{html_t(ad)}</b>")
            k_say = (len(d.get("users", {})) + len(d.get("yeni_users", {}))
                     + len(d.get("eski_users", {})))
            bitis = []
            if float(d.get("end") or 0) > 0:
                bitis.append(datetime.fromtimestamp(d["end"]).strftime("%d.%m.%Y %H:%M"))
            if int(d.get("limit") or 0) > 0:
                bitis.append(f"{k_say}/{int(d['limit'])} kişi")
            bitis_str = " | ".join(bitis) if bitis else "Manuel Bitiş"
            bloklar.append(
                "🟢 <b>Devam Ediyor</b>\n"
                f"🎁 {ad_html}\n"
                f"👥 <b>Grup:</b> {html_t(grup_adi_al(clean_cid))}\n"
                f"🙋 <b>Katılımcı:</b> {k_say} kişi\n"
                f"⏳ <b>Bitiş:</b> {html_t(bitis_str)}{sponsor_satiri(d)}")

        for clean_cid, d in sonuclar:
            ad = cekilis_adi_al(d, clean_cid)
            hedef_mid = d.get("msg_id") or d.get("result_msg_id")
            link = mesaj_linki(clean_cid, hedef_mid)
            ad_html = (f'<a href="{link}">{html_t(ad)}</a>' if link
                       else f"<b>{html_t(ad)}</b>")
            _em, _lb = cekilis_asama(clean_cid, d)
            durum = f"{_em} <b>{_lb}</b>"
            onayli = d.get("onaylanan_idler") or d.get("onaylananlar") or []
            if onayli:
                kazanan = f"{len(onayli)} kişi"
            elif d.get("asil"):
                kazanan = f"Onay bekliyor ({len(d.get('asil', []))} asıl)"
            else:
                kazanan = "—"
            bloklar.append(
                f"{durum}\n"
                f"🎁 {ad_html}\n"
                f"👥 <b>Grup:</b> {html_t(grup_adi_al(clean_cid))}\n"
                f"🏆 <b>Kazanan:</b> {html_t(kazanan)}{sponsor_satiri(d)}")

        if not bloklar:
            s_msg(uid_s, "📭 Gösterilecek çekiliş bulunmuyor.")
            return

        baslik = ("📋 <b>BOTUN YAPTIĞI TÜM ÇEKİLİŞLER</b>" if sahip
                  else "📋 <b>ORTAK GRUPLARINIZDAKİ ÇEKİLİŞLER</b>")
        baslik += f" ({sayiyi_emojiye_cevir(len(bloklar))} Adet)"
        metinler = []
        mevcut = baslik
        for blok in bloklar:
            if len(mevcut) + len(blok) + 2 > 3800:
                metinler.append(mevcut)
                mevcut = baslik + " (devam)\n\n" + blok
            else:
                mevcut += "\n\n" + blok
        if mevcut:
            metinler.append(mevcut)
        for mt in metinler:
            s_msg(uid_s, mt)
    except Exception as e:
        hata_logla(f"durum_cekilisleri_gonder hata: {e}\n{traceback.format_exc()}")

def sonuc_mesaji_gonder(cid, asil, yedek, toplam, rep_mid=None, sponsor="", buton=True):
    res = ("🎊 <b>ÇEKİLİŞ SONUÇLANDI!</b> 🎊\n━━━━━━━━━━━━━━━━━\n🏆 <b>KAZANAN ADAYLARI:</b>\n"
           + "\n".join([f"🥇 {kullanici_etiket(v, k)}" for k, v in asil]))
    yedekler_listesi = "\n".join([f"🎗 {kullanici_etiket(v, k)}" for k, v in yedek]) if yedek else ""
    if yedekler_listesi:
        res += "\n\n🎖 <b>YEDEK ADAYLARI:</b>\n" + yedekler_listesi

    yonetim_mup = {
        "inline_keyboard": [
            [
                {"text": "🏆 Asıl Kazananı Onayla", "callback_data": "btn_asil"},
                {"text": "🎖️ Yedek Kazananı Onayla", "callback_data": "btn_yedek"}
            ]
        ]
    }

    # Not satırı yok: onay butonları zaten mesajın altında görünür.
    # (v2.64) Bilgi notu kaldırıldı; yalnızca katılımcı ve sponsor bilgisi kalır.
    metin = (res + f"\n━━━━━━━━━━━━━━━━━\n👥 Toplam Katılımcı: {toplam}"
             f"{sponsor_satiri({'sponsor': sponsor})}")
    r_res = s_msg(cid, metin, mup=yonetim_mup if buton else None, rep=rep_mid)
    # Yanıtlanan mesaj silinmişse yanıtsız gönder
    if not (r_res and r_res.get("ok")) and rep_mid:
        r_res = s_msg(cid, metin, mup=yonetim_mup if buton else None)
    return r_res.get("result", {}).get("message_id") if r_res and r_res.get("ok") else None

def kura_bekleme_suresi(kayit, bekleme=KURA_BEKLEME):
    son = float(kayit.get("son_kura") or 0)
    if not son:
        return 0
    kalan = bekleme - (time.time() - son)
    return int(kalan) + 1 if kalan > 0 else 0

# ─────────────────────────────────────────────────────────────
# KARGO BİLGİSİ TOPLAMA (v2.32)
# ─────────────────────────────────────────────────────────────

KARGO_HATIRLATMA_VARSAYILAN = 7200  # 2 saat
KARGO_MANUEL_ARALIK = 3600          # 60 dk
KARGO_GECERSIZ_TELEFON_MIN = 10

def _kargo_db():
    db = v_yukle(KARGO_FILE)
    return db if isinstance(db, dict) else {}

def _kargo_kaydet(db):
    v_kaydet(KARGO_FILE, db)

def _kargo_kayit_id(cid, k_id, tip):
    return f"{cid}:{k_id}:{tip}"

def _kargo_kayit_get(cid, k_id, tip=None):
    db = _kargo_db()
    if tip:
        return db, db.get(_kargo_kayit_id(cid, k_id, tip)), _kargo_kayit_id(cid, k_id, tip)
    # tip bilinmiyorsa asil/yedek ara
    for t in ("asil", "yedek"):
        kid = _kargo_kayit_id(cid, k_id, t)
        if kid in db:
            return db, db[kid], kid
    return db, None, None

def _kargo_token_uret(db):
    for _ in range(20):
        tok = "k_" + os.urandom(6).hex()
        if not any(isinstance(v, dict) and v.get("token") == tok for v in db.values()):
            return tok
    return "k_" + str(int(time.time()))

def _kargo_deeplink(token):
    uname = bot_kullanici_adi()
    if not uname:
        return None
    return f"https://t.me/{uname}?start={token}"

def _kargo_tel_rakamlar(txt):
    return re.sub(r"\D", "", str(txt or ""))

def _kargo_tel_gecerli(txt):
    return len(_kargo_tel_rakamlar(txt)) >= KARGO_GECERSIZ_TELEFON_MIN

def _kargo_ozet_metni(kayit):
    satirlar = [
        "📦 <b>Kargo bilgileriniz</b>",
        "━━━━━━━━━━━━━━━━",
        f"👤 <b>Ad Soyad:</b> <code>{html_t(kayit.get('ad', ''))}</code>",
        f"🏠 <b>Adres:</b> <code>{html_t(kayit.get('adres', ''))}</code>",
        f"📞 <b>Telefon:</b> <code>{html_t(kayit.get('tel', ''))}</code>",
        f"📝 <b>Not:</b> {html_t(kayit.get('not') or '-')}",
    ]
    return "\n".join(satirlar)

def _kargo_organizer_metin(kayit):
    cekilis_link = kayit.get("cekilis_link") or ""
    cekilis_ad = kayit.get("cekilis_ad") or "Çekiliş"
    grup_ad = kayit.get("grup_ad") or str(kayit.get("cid", ""))
    kazanan = kayit.get("kazanan_ad") or kayit.get("k_id")
    k_un = kayit.get("kazanan_un")
    kazanan_goster = f"{html_t(kazanan)}" + (f" ({html_t(k_un)})" if k_un else "")
    ad_html = f'<a href="{cekilis_link}">{html_t(cekilis_ad)}</a>' if cekilis_link else f"<b>{html_t(cekilis_ad)}</b>"
    satirlar = [
        "📦 <b>Kargo bilgisi geldi</b>",
        "━━━━━━━━━━━━━━━━",
        f"🎁 <b>Çekiliş:</b> {ad_html}",
        f"👥 <b>Grup:</b> {html_t(grup_ad)}",
        f"🏆 <b>Kazanan:</b> {kazanan_goster}",
    ]
    # v2.72: kazanan farklı bir gruptan katıldıysa onu da göster
    _jg = str(kayit.get("katilim_grup_ad") or "").strip()
    if _jg and _jg != str(grup_ad or "").strip():
        satirlar.append(f"📍 <b>Katıldığı grup:</b> {html_t(_jg)}")
    satirlar += [
        "━━━━━━━━━━━━━━━━",
        f"👤 <b>Ad Soyad:</b> <code>{html_t(kayit.get('ad', ''))}</code>",
        f"🏠 <b>Adres:</b> <code>{html_t(kayit.get('adres', ''))}</code>",
        f"📞 <b>Telefon:</b> <code>{html_t(kayit.get('tel', ''))}</code>",
        f"📝 <b>Not:</b> {html_t(kayit.get('not') or '-')}",
    ]
    return "\n".join(satirlar)

def _kargo_org_mup(kid, kayit):
    satirlar = [
        [{"text": "📦 Hazırlanıyor", "callback_data": f"krg:haz:{kid}"}],
        [{"text": "🚚 Kargoya Verildi", "callback_data": f"krg:gonder:{kid}"}],
        [{"text": "🔔 Hatırlat", "callback_data": f"krg:hatirlat:{kid}"},
         {"text": "⏱ Hatırlatma aralığı", "callback_data": f"krg:aralik:{kid}"}],
    ]
    # v2.68: bilgiler alındıysa görsel adımı her zaman elle başlatılabilir
    if kayit.get("durum") == "tamam" and not kayit.get("kargolandi"):
        satirlar.insert(0, [{"text": "📷 Kargo görselini gönder",
                             "callback_data": f"krg:kvyeni:{kid}"}])
    # v2.99: barkod / adres onayı adımı (bilgiler bot formundan gelmese de)
    if _kargo_barkod_uygun(kayit):
        satirlar.insert(0, [{"text": _kargo_barkod_etiket(kayit),
                             "callback_data": f"krg:barkod:{kid}"}])
    # v3.03: kargo mesajları saklandıysa güncelleme butonu
    if kayit.get("kargolandi") and (kayit.get("kargo_kazanan_mid")
                                    or kayit.get("kargo_ozet_mid")):
        satirlar.insert(0, [{"text": "✏️ Kargo mesajını güncelle",
                             "callback_data": f"krg:mesajguncelle:{kid}"}])
    return {"inline_keyboard": satirlar}

def _kargo_yer_metni(yer):
    return {"dm": "✅ DM", "grup": "👥 Grup (DM kapalı)"}.get(str(yer or ""), "—")

def _kargo_org_bilgi_metni(kayit, baslik, ek=None):
    """Sahibe giden kargo bilgi DM'inin metni (v3.03: düzenlemede de kullanılır)."""
    cekilis_link = kayit.get("cekilis_link") or ""
    cekilis_ad = html_t(kayit.get("cekilis_ad") or "Çekiliş")
    ad_html = (f'<a href="{cekilis_link}">{cekilis_ad}</a>' if cekilis_link
               else f"<b>{cekilis_ad}</b>")
    k_ad = html_t(kayit.get("kazanan_ad") or kayit.get("k_id") or "")
    k_un = str(kayit.get("kazanan_un") or "").strip()
    kazanan = k_ad
    # Ad zaten @kullanıcıadı ise parantez içinde tekrar yazılmaz.
    if k_un and k_un.lstrip("@").lower() != str(kayit.get("kazanan_ad") or "").lstrip("@").lower():
        kazanan = f"{k_ad} ({html_t(k_un)})"
    satirlar = [
        f"📦 <b>{baslik}</b>",
        "━━━━━━━━━━━━━━━━",
        f"🎁 <b>Çekiliş:</b> {ad_html}",
        f"🏆 <b>Kazanan:</b> {kazanan}",
    ]
    satirlar += [s for s in (ek or []) if s]
    return "\n".join(satirlar)


def _kargo_org_bilgi_sonuc(kayit, baslik, ek=None, mup=None):
    """Kazanana kargo mesajı gönderildiğinde çekiliş sahibine kısa DM atar.

    Dönüş: (ok, message_id)."""
    owner = str(kayit.get("owner", ""))
    if not owner:
        return False, 0
    r = s_msg(owner, _kargo_org_bilgi_metni(kayit, baslik, ek), mup=mup,
              onizleme_kapali=True)
    if r and r.get("ok"):
        mid = int(((r.get("result") or {}).get("message_id")) or 0)
        return True, mid
    return False, 0


def _kargo_org_bilgi(kayit, baslik, ek=None, mup=None):
    """Kazanana kargo mesajı gönderildiğinde çekiliş sahibine kısa DM atar."""
    ok, _mid = _kargo_org_bilgi_sonuc(kayit, baslik, ek, mup=mup)
    return ok

def kargo_teklif_gonder(cid):
    """Çekiliş bitince sahibe 'kargo bilgisi alınsın mı?' sorusunu DM'den sorar."""
    cid = str(cid)

    def _hazirla(d):
        rec = d.get(cid)
        if not isinstance(rec, dict):
            return None
        # Zaten açıksa veya soru daha önce sorulduysa tekrar sorma.
        if rec.get("kargo") or rec.get("kargo_secim"):
            return None
        uid = str(rec.get("owner") or "")
        if not uid:
            return None
        rec["kargo_secim"] = "bekliyor"
        return uid

    uid = veri_guncelle(SONUC_FILE, _hazirla)
    if not uid:
        return
    mup = {"inline_keyboard": [
        [{"text": "📦 Evet, bilgileri topla", "callback_data": f"krt:{cid}:evet"}],
        [{"text": "➖ Hayır, gerek yok", "callback_data": f"krt:{cid}:hayir"}],
    ]}
    _r = s_msg(uid,
          "📦 <b>Kazananın kargo bilgisi alınsın mı?</b>\n\n"
          "Çekiliş bitti. Onayladığın kazanandan <b>ad soyad, açık adres ve telefon</b> "
          "bilgisini DM'den ben isteyebilirim.\n"
          "Bilgiler yalnızca sana gelir; grupta görünmez.",
          mup=mup, onizleme_kapali=True)
    if not (_r and _r.get("ok")):
        # Sahibe DM ulaşmadıysa kararı beklemede bırakma (kargo akışı kilitlenmesin).
        def _geri_al(d):
            rec = d.get(cid)
            if isinstance(rec, dict):
                rec.pop("kargo_secim", None)
        veri_guncelle(SONUC_FILE, _geri_al)


def kargo_teklif_callback(cb, cid, uid):
    """'Kargo bilgisi topla' sorusunun Evet/Hayır butonları."""
    def cevap(t="", a=False):
        threading.Thread(target=api, args=("answerCallbackQuery", {
            "callback_query_id": cb["id"], "text": t, "show_alert": a})).start()

    parca = str(cb.get("data") or "").split(":")
    if len(parca) != 3:
        cevap("⚠️ Geçersiz işlem.", True)
        return
    hedef, secim = parca[1], parca[2]
    if int(cid) <= 0:
        cevap("⚠️ Bu buton yalnızca özel mesajda (DM) kullanılabilir.", True)
        return
    db = v_yukle(SONUC_FILE)
    rec = db.get(hedef)
    if not rec:
        cevap("⚠️ Çekiliş kaydı bulunamadı!", True)
        return
    if str(rec.get("owner")) != str(uid) and not bot_sahibi_mi(uid):
        cevap("🚫 Bu işlem sadece çekilişi başlatan kişiye aittir!", True)
        return
    if secim == "evet":
        rec["kargo"] = True
        rec["kargo_secim"] = "evet"
        bekleyen = rec.pop("kargo_bekleyen", []) or []
        db[hedef] = rec
        v_kaydet(SONUC_FILE, db)
        if bekleyen:
            def _baslat(_cid=hedef, _bek=list(bekleyen)):
                for _b in _bek:
                    try:
                        _kayit = dict(v_yukle(SONUC_FILE).get(_cid, {}))
                        if not _kayit:
                            continue
                        _kayit.setdefault("kargo", True)
                        kargo_akis_baslat(_cid, _kayit, str(_b.get("id")),
                                          _b.get("ad", ""), _b.get("tip", "asil"))
                    except Exception as _e:
                        hata_logla(f"kargo teklif baslat hata: {_cid} {_b}: {_e}")
            threading.Thread(target=_baslat, daemon=True).start()
        metin = ("✅ <b>Kargo bilgisi toplama açık.</b>\n\n"
                 "Kazananı onayladığında bilgi formu ona DM'den gönderilecek; "
                 "bilgiler tamamlanınca sana haber vereceğim.")
        cevap("Kargo bilgisi toplama açıldı.")
    elif secim == "hayir":
        rec["kargo"] = False
        rec["kargo_secim"] = "hayir"
        db[hedef] = rec
        v_kaydet(SONUC_FILE, db)
        metin = ("➖ <b>Kargo bilgisi toplanmayacak.</b>\n\n"
                 "Kazananın bilgilerini kendin ulaşıp alabilirsin.")
        cevap("Kargo bilgisi toplanmayacak.")
    else:
        cevap("⚠️ Geçersiz seçim.", True)
        return
    try:
        e_msg(str(uid), cb["message"]["message_id"], metin)
    except Exception:
        pass


# ─────────────────────────────────────────────────────────────
# KARGO BİLGİ GÖRSELİ KONTROLÜ (v2.67)
# Kazanan bilgileri kaydedince sahip, kargo sitesine girilen bilgilerin ekran
# görüntüsünü gönderir; kazanan "sorun var / yok" der, sorun varsa döngü tekrar.
# ─────────────────────────────────────────────────────────────

KARGO_KONTROL_GECIKME = 60        # bilgiler kaydedildikten sonra sahibe istek (sn)
KARGO_KONTROL_HATIRLATMA = 86400  # kazanan yanıt vermezse hatırlatma (sn)


def _kargo_kontrol_mup(kk):
    return {"inline_keyboard": [
        [{"text": "✅ Sorun yok", "callback_data": f"krg:kv_yok:{kk}"}],
        [{"text": "⚠️ Sorun var", "callback_data": f"krg:kv_var:{kk}"}],
    ]}


# v2.70: bu durumlarda sahip kazananın yanıtını bekliyor; beklemek istemezse geçebilir.
KARGO_ONAY_BEKLEYEN = ("planlandi", "sahip_bekle", "sahip_onay", "kazanan_bekle")


def _kargo_onay_gec(kayit):
    """Onay/görsel beklemesini bitirir: sahip kargo adımına geçebilir.

    Kazanan sonradan 'Sorun yok / Sorun var' derse yanıtı yine işlenir
    (kargo verilene kadar geçerli)."""
    if kayit.get("kontrol") in KARGO_ONAY_BEKLEYEN:
        kayit["kontrol"] = "gecildi"
        kayit["kontrol_gec_ts"] = int(time.time())
    return kayit


def kargo_kontrol_iste(kk, kayit):
    """Sahibe 'bilgi görselini gönder' DM'i atar. Dönüş: gönderildi mi."""
    owner = str(kayit.get("owner") or "")
    if not owner:
        return False
    mup = {"inline_keyboard": [
        [{"text": "⏭ Fotoğrafsız devam", "callback_data": f"krg:kvskip:{kk}"}],
    ]}
    r = s_msg(owner,
              "📷 <b>Kazananın bilgilerini kontrol ettirelim mi?</b>\n\n"
              "Kargo sitesine girdiğin bilgilerin <b>ekran görüntüsünü</b> buraya gönder; "
              "kazanana ileteyim. Bilgilerde hata varsa kargoya vermeden düzeltelim.\n\n"
              "Görselle birlikte açıklama da yazabilirsin (kazanana aynen gider).\n"
              "Görsel kazanana <b>doğrudan gitmez</b>: önce sana önizleme gösterip onay isterim.\n"
              "İstemiyorsan <b>⏭ Fotoğrafsız devam</b> butonuna bas.\n"
              "<i>Bu mesajı silsen bile 📋 Çekilişlerim → çekiliş → 📷 butonundan "
              "görsel gönderebilirsin.</i>",
              mup=mup, onizleme_kapali=True)
    return bool(r and r.get("ok"))


def _kargo_kontrol_caption(cap):
    """Kazananın göreceği metin (önizlemede birebir aynısı gösterilir)."""
    cap_t = (cap or "").strip()
    return ((html_t(cap_t) + "\n\n") if cap_t else "") + (
        "🔍 <b>Bilgilerde sorun var mı?</b>\n"
        "Bilgiler doğruysa <b>✅ Sorun yok</b>, hata varsa <b>⚠️ Sorun var</b> butonuna bas.")


def kargo_kontrol_kazanana_gonder(kk, kayit, foto, cap=""):
    """Sahibin gönderdiği görseli kazanana 'bilgilerde sorun var mı?' diye yollar."""
    kayit["kontrol"] = "kazanan_bekle"
    kayit["kontrol_ss"] = foto
    kayit["kontrol_ss_cap"] = (cap or "")[:900]
    kayit["kontrol_gonderim_ts"] = int(time.time())
    kayit["kontrol_deneme"] = int(kayit.get("kontrol_deneme", 0) or 0) + 1
    kayit.pop("kontrol_hatirlatildi", None)
    txt = _kargo_kontrol_caption(kayit.get("kontrol_ss_cap") or "")
    ok, _yer = _kargo_kazanan_mesaj(kayit, txt, mup=_kargo_kontrol_mup(kk), foto=foto)
    if not ok:
        kayit["kontrol"] = "sahip_bekle"
        _kargo_org_bilgi(kayit, "Görsel kazanana gönderilemedi", [
            "⚠️ Kazanana DM'den ulaşamadım; görseli tekrar gönderebilirsin.",
        ])
        return False
    _kargo_org_bilgi(kayit, "Bilgi görseli kazanana gönderildi", [
        "⏳ Kazanan kontrol edip yanıt verecek; sorun bildirirse haber vereceğim.",
        "Yanıt vermezse <b>⏭ Onayı bekleme</b> ile kargo adımına geçebilirsin.",
    ], mup={"inline_keyboard": [
        [{"text": "⏭ Onayı bekleme · kargoya geç", "callback_data": f"krg:kvgec:{kk}"}],
        [{"text": "📦 Hazırlanıyor", "callback_data": f"krg:haz:{kk}"},
         {"text": "🚚 Kargoya Verildi", "callback_data": f"krg:gonder:{kk}"}],
    ]})
    return True


def kargo_kontrol_onizle(uid, kk, kayit):
    """Kazananı görmeden önce sahibe önizleme + onay gösterir (v2.69)."""
    uid = str(uid)
    g = _kargo_gorsel_al(uid)
    if not g:
        s_msg(uid, "⚠️ Görsel bulunamadı; ekran görüntüsünü tekrar gönder.")
        return False
    cap_t = _kargo_kontrol_caption(g.get("cap") or "")
    _r = api("sendPhoto", {"chat_id": uid, "photo": g.get("foto"),
                           "caption": cap_t, "parse_mode": "HTML"})
    if not (_r and _r.get("ok")):
        # Önizleme fotoğrafı gönderilemezse metin olarak göster.
        s_msg(uid, "🖼 <b>Önizleme</b>\n\n" + cap_t, onizleme_kapali=True)
    ad = str(kayit.get("kazanan_ad") or kayit.get("k_id") or "")
    mup = {"inline_keyboard": [
        [{"text": "✅ Kazanana Gönder", "callback_data": f"krg:kvgonder:{kk}"}],
        [{"text": "🔄 Görseli Değiştir", "callback_data": f"krg:kvyeni:{kk}"}],
        [{"text": "✖️ Vazgeç", "callback_data": f"krg:kvvtg:{kk}"}],
    ]}
    s_msg(uid,
          "📤 <b>Önizleme onayı</b>\n\n"
          f"Yukarıdaki görsel ve metin <b>{html_t(ad)}</b> kullanıcısına gönderilecek.\n"
          "Onaylıyorsan <b>✅ Kazanana Gönder</b>'e bas.",
          mup=mup, onizleme_kapali=True)
    _kargo_gorsel_kk(uid, kk)
    return True


def _kargo_sorun_ilet(kk, kayit, db):
    """Kazananın bildirdiği sorunu sahibe iletir (döngü yeniden başlar)."""
    owner = str(kayit.get("owner") or "")
    metin = (kayit.get("sorun_metin") or "").strip()
    foto = kayit.get("sorun_foto") or ""
    kayit["kontrol"] = "sorun"
    kayit["sorun_ts"] = int(time.time())
    db[kk] = kayit
    _kargo_kaydet(db)

    cekilis_link = kayit.get("cekilis_link") or ""
    cekilis_ad = html_t(kayit.get("cekilis_ad") or "Çekiliş")
    ad_html = (f'<a href="{cekilis_link}">{cekilis_ad}</a>' if cekilis_link
               else f"<b>{cekilis_ad}</b>")
    kazanan = html_t(kayit.get("kazanan_ad") or kayit.get("k_id") or "")
    satirlar = [
        "⚠️ <b>Kazanan sorun bildirdi</b>",
        "━━━━━━━━━━━━━━━━",
        f"🎁 <b>Çekiliş:</b> {ad_html}",
        f"🏆 <b>Kazanan:</b> {kazanan}",
        "━━━━━━━━━━━━━━━━",
    ]
    if kayit.get("kargolandi"):
        satirlar.append("📦 <i>Bu kazanana kargo verilmişti; yine de sorun bildirdi.</i>")
    satirlar += [
        f"💬 <b>Mesaj:</b> {html_t(metin) if metin else '<i>(mesaj yazmadı)</i>'}",
        "",
        "Düzeltip yeni ekran görüntüsünü bota gönder; kazanana tekrar ileteyim.",
    ]
    mup = {"inline_keyboard": [
        [{"text": "📷 Yeni görsel göndereceğim", "callback_data": f"krg:kvyeni:{kk}"}],
    ]}
    txt_owner = "\n".join(satirlar)
    if foto:
        api("sendPhoto", {"chat_id": owner, "photo": foto, "caption": txt_owner,
                          "parse_mode": "HTML", "reply_markup": mup})
    else:
        s_msg(owner, txt_owner, mup=mup, onizleme_kapali=True)
    _kargo_mesaj_gonder(str(kayit.get("k_id")),
                        "📨 Sorunun çekilişi düzenleyene iletildi.\n"
                        "Düzeltilmiş bilgiler tekrar gönderilecek; bir şey yapmana gerek yok.")


def kargo_kontrol_callback(cb, uid, kk, data, db, cevap):
    """Bilgi görseli kontrolü butonları (kazanan + sahip)."""
    kayit = db.get(kk)
    if not isinstance(kayit, dict):
        cevap("⚠️ Kayıt bulunamadı.", True)
        return
    aksiyon = str(data).split(":")[1]
    mesaj = cb.get("message") or {}
    mid = mesaj.get("message_id")
    ch = str((mesaj.get("chat") or {}).get("id") or "")

    if aksiyon in ("kv_yok", "kv_var", "kv_gonder", "kv_bosonay", "kv_yaz"):
        if str(kayit.get("k_id")) != str(uid):
            cevap("⚠️ Bu işlem size ait değil.", True)
            return
        if kayit.get("durum") in ("iptal", "gecersiz"):
            cevap("🔄 Bu çekiliş iptal edildi / yeniden kura çekildi; buton geçersiz.", True)
            return
        if aksiyon == "kv_yok":
            if kayit.get("kontrol") == "onaylandi":
                cevap("✅ Zaten onayladınız.")
                return
            # v2.70: kargo verilmiş olsa bile sonradan gelen onay kabul edilir
            _gonderildi = bool(kayit.get("kargolandi"))
            kayit["kontrol"] = "onaylandi"
            kayit["kontrol_onay_ts"] = int(time.time())
            db[kk] = kayit
            _kargo_kaydet(db)
            if mid:
                e_msg(ch, mid, "🔍 <b>Bilgilerde sorun var mı?</b>\n\n"
                               "✅ <b>Bilgileri onayladınız.</b>"
                               + (" Kargo zaten yola çıkmıştı; bilgin olsun."
                                  if _gonderildi else " Kargo hazırlanmaya geçebilir."),
                      mup={}, is_photo=True)
            if _gonderildi:
                # Kargo çıktıktan sonra gelen onay: sahibe sadece bilgi ver.
                _kargo_org_bilgi(kayit, "Kazanan bilgileri onayladı", [
                    "📦 Kargo verildikten sonra geldi; yapılacak bir şey yok.",
                ])
            else:
                _kargo_org_bilgi(kayit, "Kazanan bilgileri onayladı", [
                    "✅ Sorun bildirmedi; kargoya verebilirsin.",
                ], mup={"inline_keyboard": [
                    [{"text": "📦 Hazırlanıyor", "callback_data": f"krg:haz:{kk}"}],
                    [{"text": "🚚 Kargoya Verildi", "callback_data": f"krg:gonder:{kk}"}],
                ]})
            cevap("Teşekkürler! ✅")
            return
        if aksiyon == "kv_var":
            kayit["kontrol"] = "sorun_yaz"
            kayit.pop("sorun_metin", None)
            kayit.pop("sorun_foto", None)
            db[kk] = kayit
            _kargo_kaydet(db)
            mup = {"inline_keyboard": [[{"text": "📨 Gönder",
                                         "callback_data": f"krg:kv_gonder:{kk}"}]]}
            if mid:
                e_msg(ch, mid, "⚠️ <b>Sorun bildirimi</b>\n\n"
                               "Sorunu aşağıya yazabilir veya fotoğrafla gösterebilirsin "
                               "(ikisi de opsiyonel).\nHazır olduğunda <b>📨 Gönder</b>'e bas.",
                      mup=mup, is_photo=True)
            cevap("Sorunu yazabilirsin.")
            return
        if aksiyon == "kv_yaz":
            s_msg(str(uid), "✍️ Sorunu yaz veya fotoğraf gönder.\n"
                            "Hazır olduğunda <b>📨 Gönder</b>'e bas.",
                  mup={"inline_keyboard": [[{"text": "📨 Gönder",
                                             "callback_data": f"krg:kv_gonder:{kk}"}]]})
            cevap()
            return
        if aksiyon == "kv_gonder":
            metin = str(kayit.get("sorun_metin") or "").strip()
            foto = kayit.get("sorun_foto") or ""
            if not metin and not foto:
                s_msg(str(uid), "🤔 Bir şey yazmadan mı gönderelim?\n"
                                "Bu durumda çekilişi düzenleyene sadece "
                                "“sorun var” bilgisi gider.",
                      mup={"inline_keyboard": [
                          [{"text": "✅ Evet, gönder", "callback_data": f"krg:kv_bosonay:{kk}"}],
                          [{"text": "✍️ Yazacağım", "callback_data": f"krg:kv_yaz:{kk}"}],
                      ]})
                cevap()
                return
            _kargo_sorun_ilet(kk, kayit, db)
            cevap("Sorun bildirildi.")
            return
        if aksiyon == "kv_bosonay":
            kayit.pop("sorun_metin", None)
            kayit.pop("sorun_foto", None)
            _kargo_sorun_ilet(kk, kayit, db)
            cevap("Sorun bildirildi.")
            return

    # sahip aksiyonları
    if aksiyon in ("kvskip", "kvyeni", "kvbir", "kvgonder", "kvvtg", "kvgec"):
        if str(kayit.get("owner")) != str(uid):
            cevap("🚫 Bu işlem sadece çekilişi başlatan kişiye aittir!", True)
            return
        if aksiyon == "kvgec":
            # v2.70: kazananın onayını beklemeden kargo adımına geç
            if kayit.get("durum") != "tamam":
                cevap("⚠️ Önce kazanan kargo bilgilerini doldurmalı.", True)
                return
            if kayit.get("kargolandi"):
                cevap("📦 Bu kişi kargolandı; yapılacak bir şey yok.", True)
                return
            _kargo_onay_gec(kayit)
            db[kk] = kayit
            _kargo_kaydet(db)
            _m = {"inline_keyboard": [
                [{"text": "📦 Hazırlanıyor", "callback_data": f"krg:haz:{kk}"}],
                [{"text": "🚚 Kargoya Verildi", "callback_data": f"krg:gonder:{kk}"}],
            ]}
            if mid:
                e_msg(ch, mid, "⏭ <b>Onay beklemeden devam edildi.</b>\n"
                               "Kazanan sonradan yanıtlarsa haber veririm.", mup=_m)
            else:
                s_msg(str(uid), "⏭ <b>Onay beklemeden devam edildi.</b>\n"
                                "Kazanan sonradan yanıtlarsa haber veririm.", mup=_m,
                      onizleme_kapali=True)
            cevap("Devam ediliyor.")
            return
        if aksiyon in ("kvbir", "kvgonder"):
            if kayit.get("durum") != "tamam" or kayit.get("kargolandi"):
                cevap("⚠️ Bu kayıt için görsel gönderilemez.", True)
                return
            _g = _kargo_gorsel_al(uid)
            if not _g or (_g.get("kk") and str(_g["kk"]) != str(kk)):
                cevap("⚠️ Görsel bulunamadı; ekran görüntüsünü tekrar gönder.", True)
                return
            if aksiyon == "kvbir":
                # v2.69: seçimden sonra da direkt gönderilmez, önce önizleme
                kayit["kontrol"] = "sahip_onay"
                db[kk] = kayit
                _kargo_kaydet(db)
                kargo_kontrol_onizle(uid, kk, kayit)
                cevap("Önizleme gönderildi.")
                return
            _ok = kargo_kontrol_kazanana_gonder(kk, kayit, _g["foto"], _g.get("cap") or "")
            db[kk] = kayit
            _kargo_kaydet(db)
            _kargo_gorsel_sil(uid)
            if mid:
                e_msg(ch, mid, ("✅ <b>Kazanana gönderildi.</b>\n"
                                "Kazanan kontrol edip yanıt verecek." if _ok else
                                "⚠️ <b>Kazanana gönderilemedi.</b>\n"
                                "Kazanan DM'i kapalı olabilir; görseli tekrar gönderebilirsin."),
                      mup={})
            cevap("Gönderildi ✅" if _ok else "⚠️ Kazanana ulaşamadım")
            return
        if aksiyon == "kvvtg":
            _kargo_gorsel_sil(uid)
            kayit["kontrol"] = "sahip_bekle"
            db[kk] = kayit
            _kargo_kaydet(db)
            if mid:
                e_msg(ch, mid, "✖️ <b>Gönderilmedi.</b>\n"
                               "İstersen yeni bir ekran görüntüsü gönder.", mup={})
            cevap("Vazgeçildi.")
            return
        if aksiyon == "kvskip":
            if kayit.get("durum") != "tamam":
                cevap("⚠️ Kazanan bilgileri doldurmadan bu adım atlanamaz.", True)
                return
            kayit["kontrol"] = "atlandi"
            db[kk] = kayit
            _kargo_kaydet(db)
            if mid:
                e_msg(ch, mid, "⏭ <b>Fotoğrafsız devam edildi.</b>\n"
                               "Kazanan bilgileri kontrol etmeden kargoya verebilirsin.",
                      mup={"inline_keyboard": [
                          [{"text": "📦 Hazırlanıyor", "callback_data": f"krg:haz:{kk}"}],
                          [{"text": "🚚 Kargoya Verildi", "callback_data": f"krg:gonder:{kk}"}],
                      ]})
            cevap("Fotoğraf adımı atlandı.")
            return
        if kayit.get("durum") != "tamam":
            cevap("⚠️ Önce kazanan kargo bilgilerini doldurmalı.", True)
            return
        if kayit.get("kargolandi"):
            cevap("📦 Bu kişi kargolandı; görsel adımı kapandı.", True)
            return
        _onceki = kayit.get("kontrol")
        kayit["kontrol"] = "sahip_bekle"
        kayit["kontrol_ts"] = int(time.time())
        db[kk] = kayit
        _kargo_kaydet(db)
        _bekle = ("⏳ Kazanan şu an onay bekliyor; yeni görsel gönderirsen tekrar sorulur.\n"
                  if _onceki == "kazanan_bekle" else "")
        s_msg(str(uid), "📷 <b>Kargo bilgi görselini gönder</b>\n"
                        f"{_bekle}"
                        "Kargo sitesine girdiğin bilgilerin ekran görüntüsünü buraya at; "
                        "kazanana ileteyim.\n"
                        "İstersen görselle birlikte açıklama da yazabilirsin.",
              onizleme_kapali=True)
        cevap()
        return
    cevap()


def _kargo_guncelle(kk, fn):
    """Tek kargo kaydını kilit altında günceller (araya giren yazımları ezmez)."""
    def _f(db):
        rec = db.get(kk)
        if isinstance(rec, dict):
            fn(rec)
        return rec
    return veri_guncelle(KARGO_FILE, _f)


def kargo_kontrol_tara():
    """Planlanan görsel isteklerini gönderir, 24 saat yanıtsız kazanana hatırlatır."""
    db = kargo_cekilis_iptal_tara()
    simdi = int(time.time())
    istek, hatirlat = [], []
    for kk, kayit in list(db.items()):
        if not isinstance(kayit, dict):
            continue
        if kayit.get("kargolandi") or kayit.get("durum") != "tamam":
            continue
        kontrol = kayit.get("kontrol")
        if kontrol == "planlandi":
            if simdi >= int(kayit.get("kontrol_ts") or 0):
                istek.append((kk, dict(kayit)))
        elif (kontrol == "kazanan_bekle" and not kayit.get("kontrol_hatirlatildi")
              and simdi - int(kayit.get("kontrol_gonderim_ts") or simdi) >= KARGO_KONTROL_HATIRLATMA):
            hatirlat.append((kk, dict(kayit)))
    # DM'ler yavaş olabilir; kaydı gönderimden SONRA, taze kopya üzerinde güncelle.
    for kk, kayit in istek:
        if kargo_kontrol_iste(kk, kayit):
            _kargo_guncelle(kk, lambda r: r.update({"kontrol": "sahip_bekle", "kontrol_ts": simdi}))
        else:
            # Sahibe DM ulaşmadı: tekrar denemeyi bırak.
            _kargo_guncelle(kk, lambda r: r.update({"kontrol": "atlandi"}))
    for kk, kayit in hatirlat:
        ok, _yer = _kargo_kazanan_mesaj(
            kayit,
            "🔔 <b>Hatırlatma</b>\nGönderilen bilgileri kontrol edip yanıtlar mısın?",
            mup=_kargo_kontrol_mup(kk), foto=kayit.get("kontrol_ss") or None)
        _kargo_guncelle(kk, lambda r: r.update({"kontrol_hatirlatildi": True}))
        if ok:
            _kargo_org_bilgi(kayit, "Kazanan henüz yanıt vermedi", [
                "🔔 Kazanana kontrol hatırlatması gönderildi.",
            ])


# ─────────────────────────────────────────────────────────────
# BARKOD / ADRES ONAYI (v2.99)
# Sahip, kazananın adresini doğrulaması için barkod/etiket görselini
# gönderebilir (bilgiler bot formundan gelmese de çalışır). Kazanan
# "Sorun yok" derse adres onaylanır; "Adreste hata var" derse yeni adres
# + açıklama/fotoğraf gönderir; sahip düzeltip yeni barkod yollar.
# Takip linki bu adımda isteğe bağlıdır; sonraki kargoya verildi adımı
# bu linki önerebilir.
# ─────────────────────────────────────────────────────────────

def _kargo_barkod_uygun(kayit):
    if not isinstance(kayit, dict):
        return False
    if kayit.get("durum") not in ("bekle", "tamam"):
        return False
    if kayit.get("kargolandi"):
        return False
    return True


def _kargo_barkod_etiket(kayit):
    dur = kayit.get("barkod_durum")
    if dur in ("hata_adres", "hata_detay", "hata_gonderildi"):
        return "🏠 Adres hatası · Yeni barkod"
    if dur == "onaylandi":
        return "✅ Barkod onaylandı · Yenile"
    if dur == "kazanan_bekle":
        return "⏳ Barkod onayı · Yenile"
    return "🏷️ Barkod gönder (adres onayı)"


def _kargo_barkod_buton_metni(ad, kayit):
    dur = kayit.get("barkod_durum")
    if dur in ("hata_adres", "hata_detay", "hata_gonderildi"):
        return f"🏠 {ad} · adres hatası · yeni barkod"
    if dur == "onaylandi":
        return f"✅ {ad} · barkod onaylandı"
    if dur == "kazanan_bekle":
        return f"⏳ {ad} · barkod onayı bekleniyor"
    return f"🏷️ {ad} · barkod gönder"


def _kargo_barkod_taslak_temizle(kayit):
    for _k in ("barkod_taslak", "barkod_taslak_ts", "barkod_tmp_foto",
               "barkod_tmp_cap", "barkod_tmp_link"):
        kayit.pop(_k, None)
    return kayit


def _kargo_barkod_mup(kk):
    return {"inline_keyboard": [
        [{"text": "✅ Sorun yok", "callback_data": f"krg:b_ok:{kk}"}],
        [{"text": "🏠 Adreste hata var", "callback_data": f"krg:b_hata:{kk}"}],
    ]}


def _kargo_barkod_duzenle(ch, mid, txt, mup=None):
    """Barkod mesajı fotoğraf da metin de olabilir; uygun olanla düzenler."""
    r = e_msg(ch, mid, txt, mup=mup, is_photo=True)
    if r and r.get("ok"):
        return r
    return e_msg(ch, mid, txt, mup=mup)


def _kargo_barkod_caption(cap, link=""):
    parcalar = []
    cap_t = str(cap or "").strip()
    if cap_t:
        parcalar.append(html_t(cap_t))
    link_t = str(link or "").strip()
    if link_t:
        parcalar.append(f'🔗 <b>Kargo takip:</b> <a href="{html_ozellik(link_t)}">{html_t(link_t)}</a>')
    parcalar.append("🏷️ <b>Adresiniz doğru mu?</b>\n"
                    "Adres doğruysa <b>✅ Sorun yok</b>, hata varsa <b>🏠 Adreste hata var</b> butonuna basın.")
    return "\n\n".join(parcalar)


def kargo_barkod_istek(uid, kk, kayit):
    """Sahibe barkod/etiket görseli gönderme adımını başlatır."""
    uid = str(uid)
    kayit["barkod_taslak"] = "foto"
    kayit["barkod_taslak_ts"] = int(time.time())
    mup = {"inline_keyboard": [
        [{"text": "⬅️ Geri", "callback_data": f"krg:kpanel:{kk}"}],
    ]}
    s_msg(uid,
          "🏷️ <b>Kargo barkodunu gönderin</b>\n\n"
          "Kazananın adresini kontrol etmesi için barkod/etiket görselini buraya gönderin. "
          "Görselle birlikte kısa bir açıklama da yazabilirsiniz.\n"
          "Görsel önce size önizleme olarak gösterilir; onaylamadan kazanana gitmez.\n"
          "Takip linkini bu adımda eklemek isteğe bağlıdır; eklemezseniz sonraki adımda gönderebilirsiniz.",
          mup=mup, onizleme_kapali=True)


def kargo_barkod_link_iste(uid, kk, kayit):
    uid = str(uid)
    satirlar = []
    if str(kayit.get("barkod_tmp_link") or "").strip():
        satirlar.append([{"text": "🗑 Takip linkini kaldır",
                          "callback_data": f"krg:b_link_sil:{kk}"}])
    satirlar.append([{"text": "⬅️ Geri", "callback_data": f"krg:b_onizle:{kk}"}])
    s_msg(uid,
          "🔗 <b>Takip linkini yazın</b>\n"
          "Link <code>http</code> ile başlamalıdır. Örnek: <code>https://...</code>\n"
          "İstemiyorsanız <b>⬅️ Geri</b> ile önizlemeye dönebilirsiniz.",
          mup={"inline_keyboard": satirlar}, onizleme_kapali=True)


def kargo_barkod_onizle(uid, kk, kayit):
    """Barkod görseli + metnini kazanana göndermeden önce sahibe gösterir."""
    uid = str(uid)
    foto = kayit.get("barkod_tmp_foto") or ""
    if not foto:
        s_msg(uid, "⚠️ Barkod görseli bulunamadı; görseli tekrar gönderin.")
        return False
    link = str(kayit.get("barkod_tmp_link") or "").strip()
    cap = _kargo_barkod_caption(kayit.get("barkod_tmp_cap"), link)
    _r = api("sendPhoto", {"chat_id": uid, "photo": foto,
                           "caption": cevir_metin(uid, cap), "parse_mode": "HTML"})
    if not (_r and _r.get("ok")):
        s_msg(uid, "🖼 <b>Önizleme</b>\n\n" + cap, onizleme_kapali=True)
    ad = str(kayit.get("kazanan_ad") or kayit.get("k_id") or "")
    link_satir = html_t(link) if link else "<i>(yok)</i>"
    satirlar = [
        [{"text": "✅ Kazanana Gönder", "callback_data": f"krg:b_gonder:{kk}"}],
        [{"text": ("🔗 Takip linkini değiştir" if link else "🔗 Takip linki ekle"),
          "callback_data": f"krg:b_link:{kk}"}],
    ]
    if link:
        satirlar.append([{"text": "🗑 Takip linkini kaldır",
                          "callback_data": f"krg:b_link_sil:{kk}"}])
    satirlar += [
        [{"text": "🔄 Görseli Değiştir", "callback_data": f"krg:b_yeni:{kk}"}],
        [{"text": "✖️ Vazgeç", "callback_data": f"krg:b_vazgec:{kk}"}],
        [{"text": "⬅️ Geri", "callback_data": f"krg:kpanel:{kk}"}],
    ]
    s_msg(uid,
          "📤 <b>Barkod önizlemesi</b>\n\n"
          f"🏆 <b>Kazanan:</b> {html_t(ad)}\n"
          f"🔗 <b>Takip linki:</b> {link_satir}\n\n"
          "Onaylıyorsan <b>✅ Kazanana Gönder</b>'e bas.",
          mup={"inline_keyboard": satirlar}, onizleme_kapali=True)
    return True


def _kargo_barkod_gonder(uid, kk, kayit, db):
    """Onaylanan barkod görselini kazananın adres onayına gönderir."""
    foto = kayit.get("barkod_tmp_foto") or ""
    if not foto:
        s_msg(uid, "⚠️ Barkod görseli bulunamadı; görseli tekrar gönderin.")
        return False
    kid = str(kayit.get("k_id"))
    cap = _kargo_barkod_caption(kayit.get("barkod_tmp_cap"), kayit.get("barkod_tmp_link"))
    ok, _yer = _kargo_kazanan_mesaj(kayit, cevir_metin(kid, cap),
                                    mup=cevir_mup(kid, _kargo_barkod_mup(kk)),
                                    foto=foto)
    if not ok:
        _kargo_org_bilgi(kayit, "Barkod kazanana gönderilemedi", [
            "⚠️ Kazanana DM'den ulaşamadım; barkodu tekrar göndermeyi deneyebilirsin.",
        ])
        return False
    simdi = int(time.time())
    kayit["barkod_foto"] = foto
    kayit["barkod_cap"] = (kayit.get("barkod_tmp_cap") or "")[:900]
    kayit["barkod_link"] = str(kayit.get("barkod_tmp_link") or "").strip()[:500]
    kayit["barkod_durum"] = "kazanan_bekle"
    kayit["barkod_durum_ts"] = simdi
    kayit["barkod_gonderim_ts"] = simdi
    kayit["barkod_deneme"] = int(kayit.get("barkod_deneme") or 0) + 1
    for _k in ("barkod_onay_ts", "barkod_hata_ts", "adres_hata_yeni",
               "adres_hata_not", "adres_hata_foto"):
        kayit.pop(_k, None)
    _kargo_barkod_taslak_temizle(kayit)
    db[kk] = kayit
    _kargo_kaydet(db)
    _kargo_org_bilgi(kayit, "Barkod kazanana gönderildi", [
        "⏳ Kazanan adresini kontrol edip yanıt verecek.",
        "Sorun bildirirse haber vereceğim.",
    ], mup={"inline_keyboard": [
        [{"text": "🚚 Kargoya Verildi", "callback_data": f"krg:gonder:{kk}"}],
        [{"text": "🏷️ Yeni barkod gönder", "callback_data": f"krg:barkod:{kk}"}],
        [{"text": "⬅️ Geri", "callback_data": f"krg:kpanel:{kk}"}],
    ]})
    return True


def _kargo_barkod_hata_bildir(kk, kayit):
    """Kazananın adres hatası bildirimini (yeni adres + açıklama/foto) sahibe iletir."""
    owner = str(kayit.get("owner") or "")
    if not owner:
        return False
    yeni = str(kayit.get("adres_hata_yeni") or "").strip()
    notu = str(kayit.get("adres_hata_not") or "").strip()
    foto = kayit.get("adres_hata_foto") or ""
    cekilis_link = kayit.get("cekilis_link") or ""
    cekilis_ad = html_t(kayit.get("cekilis_ad") or "Çekiliş")
    ad_html = (f'<a href="{cekilis_link}">{cekilis_ad}</a>' if cekilis_link
               else f"<b>{cekilis_ad}</b>")
    kazanan = html_t(kayit.get("kazanan_ad") or kayit.get("k_id") or "")
    satirlar = [
        "🏠 <b>Kazanan adreste hata bildirdi</b>",
        "━━━━━━━━━━━━━━━━",
        f"🎁 <b>Çekiliş:</b> {ad_html}",
        f"🏆 <b>Kazanan:</b> {kazanan}",
        "━━━━━━━━━━━━━━━━",
    ]
    if kayit.get("kargolandi"):
        satirlar.append("📦 <i>Bu kazanana kargo verilmişti; yine de adres hatası bildirdi.</i>")
    satirlar += [
        f"🏠 <b>Yeni adres:</b> {html_t(yeni) if yeni else '<i>(yazmadı)</i>'}",
        f"💬 <b>Açıklama:</b> {html_t(notu) if notu else '<i>(açıklama yok)</i>'}",
        "",
        "Düzeltip yeni barkodu bota gönder; kazanana tekrar ileteyim.",
    ]
    mup = {"inline_keyboard": [
        [{"text": "🏷️ Yeni barkod gönder", "callback_data": f"krg:barkod:{kk}"}],
        [{"text": "⬅️ Geri", "callback_data": f"krg:kpanel:{kk}"}],
    ]}
    txt = "\n".join(satirlar)
    gonderildi = False
    if foto:
        _r = api("sendPhoto", {"chat_id": owner, "photo": foto,
                               "caption": cevir_metin(owner, txt),
                               "parse_mode": "HTML",
                               "reply_markup": cevir_mup(owner, mup)})
        gonderildi = bool(_r and _r.get("ok"))
    if not gonderildi:
        gonderildi = bool(s_msg(owner, txt, mup=mup, onizleme_kapali=True))
    _kargo_mesaj_gonder(str(kayit.get("k_id")),
                        "📨 Adres hatası bildiriminiz çekilişi düzenleyene iletildi.\n"
                        "Düzeltilmiş barkod tekrar gönderilecek; bir şey yapmanıza gerek yok.")
    return gonderildi


def kargo_durum_satirlari(cid, azami=6):
    """Sahibin DM panelinde görünen kargo takip satırları (kazanan başına bir satır)."""
    db = _kargo_db()
    satir = []
    for _kk, v in db.items():
        if not isinstance(v, dict) or str(v.get("cid")) != str(cid):
            continue
        if v.get("durum") == "iptal":
            continue
        ad = str(v.get("kazanan_ad") or v.get("k_id") or "")
        ad = ad if ad.startswith("@") else ad[:22]
        if v.get("durum") == "tamam":
            if v.get("kargolandi"):
                _kl = str(v.get("kargo_link") or "").strip()
                # v2.78: kargo takip linki "Kargoda" metnine gömülür (tıklanabilir,
                # ön izleme kapalı). Link yoksa düz metin kalır.
                dur = (f'<a href="{html_ozellik(_kl)}">🚚 Kargoda</a>'
                       if _kl else "🚚 Kargoda")
            elif v.get("hazirlandi"):
                dur = "📦 Hazırlanıyor"
            else:
                dur = "✅ Bilgiler alındı"
        elif v.get("durum") == "gecersiz":
            dur = "🔄 Geçersiz"
        elif v.get("durum") != "bekle":
            dur = "—"
        else:
            dolu = sum(1 for f in ("ad", "adres", "tel") if v.get(f))
            if dolu:
                dur = f"✍️ Bilgi giriliyor ({dolu}/4)"
            elif v.get("dm_basladi"):
                dur = "📨 DM'de başladı"
            elif v.get("gruba_yonlendirildi"):
                dur = "⚠️ DM kapalı, gruba yönlendirildi"
            else:
                dur = "⏳ Bilgi bekleniyor"
        satir.append(f"📦 {html_t(ad)} — {dur}")
    if len(satir) > azami:
        satir = satir[:azami] + [f"… +{len(satir) - azami} kişi daha"]
    return satir


def kargo_bilgi_bekleniyor_mu(v):
    """Kargo kaydı '⏳ Bilgi bekleniyor' durumunda mı? (v2.87)"""
    if not isinstance(v, dict) or v.get("durum") != "bekle":
        return False
    if v.get("ad") or v.get("adres") or v.get("tel") or v.get("not"):
        return False
    return not (v.get("dm_basladi") or v.get("gruba_yonlendirildi"))


def kargo_son_hatirlatma_durumu(kayit):
    """Son hatırlatma denemesini (ts, basarili_mi) döndürür; hiç yoksa (None, None). (v2.87)"""
    ts = int(kayit.get("son_hatirlatma_ts") or 0)
    if ts > 0:
        return ts, bool(kayit.get("son_hatirlatma_ok"))
    # v2.87 öncesi kayıtlarda yalnızca başarılı zaman damgası tutuluyordu.
    eski = int(kayit.get("son_hatirlatma") or 0)
    if eski > 0:
        return eski, True
    return None, None


def kargo_hatirlatma_alani(cid, uid, azami=6):
    """Çekiliş detayı için bekleyen kazanan hatırlatma satır/butonları (v2.87).

    Dönüş: (metin_satirlari, buton_satirlari)
    """
    db = _kargo_db()
    metin = []
    butonlar = []
    for kk, v in db.items():
        if not isinstance(v, dict) or str(v.get("cid")) != str(cid):
            continue
        if str(v.get("owner")) != str(uid):
            continue
        if not kargo_bilgi_bekleniyor_mu(v):
            continue
        ad = str(v.get("kazanan_ad") or v.get("k_id") or "")
        ad = ad if ad.startswith("@") else ad[:22]
        ts, ok = kargo_son_hatirlatma_durumu(v)
        if ts is None:
            durum = "🕒 Son hatırlatma: —"
        else:
            saat = datetime.fromtimestamp(ts).strftime("%d.%m.%Y %H:%M")
            durum = f"🕒 Son hatırlatma: {saat} · " + ("✅ Başarılı" if ok else "⚠️ Başarısız")
        metin.append(f"🔔 {html_t(ad)} · {durum}")
        butonlar.append([{"text": f"🔔 {ad} · Hatırlat",
                          "callback_data": f"krg:hatirlat:{kk}"}])
        if len(metin) >= azami:
            break
    return metin, butonlar


def _cekilis_kargo_kayitlari(cid, db=None):
    """Bir çekilişe ait kargo kayıtları (iptal edilenler hariç)."""
    db = db if isinstance(db, dict) else _kargo_db()
    out = []
    for v in db.values():
        if not isinstance(v, dict):
            continue
        if str(v.get("cid")) != str(cid):
            continue
        if v.get("durum") == "iptal":
            continue
        out.append(v)
    return out


def kargo_teslim_hazir_mi(cid, kayitlar=None):
    """Kargo bilgisi kazanana gönderildi mi (v3.01).

    Çekilişin tüm geçerli kargo kayıtlarında `kargolandi` True ise True döner;
    kargo kaydı yoksa False. `📦 Kargo Teslim Ettim` butonu buna bakar; grupta
    `/kargoteslim` komutu bu şarta bakmadan çalışır."""
    if kayitlar is None:
        kayitlar = _cekilis_kargo_kayitlari(cid)
    return bool(kayitlar) and all(v.get("kargolandi") for v in kayitlar)


def cekilis_asama(cid, d, kargo_db=None):
    """Çekilişin gerçek aşaması: (emoji, kısa etiket) — v2.79.

    - Kargo takip bilgisi (tüm kazananlara) gönderilmiş → Kargo Teslim Bekleniyor
    - Kazanan onaylanmış ama takip bilgisi verilmemiş → Paket Hazırlanıyor
    - Asıl kazanan onaylanmamış → Onay Bekliyor (yedek kazanan engellemez)
    - Kargo adımı hiç açılmamış ve çekiliş tamamlanmış → Sonuçlandı
    """
    d = d or {}
    if d.get("kargo_teslim") or d.get("arsiv"):
        return "📦", "Kargo Teslim Edildi"
    # Onay bekleyen ASIL kazanan varsa, başka bir kazananın kargosu yola çıkmış
    # olsa bile önce onay gerekir (v2.80). v2.81: yedek (rezerv) kazanan
    # onay/teslim aşamasını engellemez; yalnızca yedek duruyorsa çekiliş
    # "Onay Bekliyor" görünmez.
    if d.get("asil"):
        return "⏳", "Onay Bekliyor"
    onayli = d.get("onaylanan_idler") or d.get("onaylananlar") or []
    kayitlar = _cekilis_kargo_kayitlari(cid, kargo_db)
    if kayitlar:
        if all(v.get("kargolandi") for v in kayitlar):
            return "🚚", "Kargo Teslim Bekleniyor"
        return "📦", "Paket Hazırlanıyor"
    if d.get("tamamlandi"):
        return "✅", "Sonuçlandı"
    if onayli:
        return "📦", "Paket Hazırlanıyor"
    return "⏳", "Onay Bekliyor"


def cekilis_asama_metni(cid, d, kargo_db=None):
    """'🚚 Kargo Teslim Bekleniyor' biçiminde tek satır metin."""
    em, lb = cekilis_asama(cid, d, kargo_db)
    return f"{em} {lb}"


def kargo_takip_eksik(cid):
    """Onaylı kazananlar için kargo takip bilgisi (kargolandi) yoksa True (v2.82)."""
    cid = str(cid)
    d = (v_yukle(SONUC_FILE) or {}).get(cid) or {}
    onayli = [str(x) for x in (d.get("onaylanan_idler") or [])]
    if not onayli:
        # Eski kayıtlarda yalnızca isim listesi bulunur.
        onayli = [str(x) for x in (d.get("onaylananlar") or [])]
    kayitlar = {}
    for rec in _cekilis_kargo_kayitlari(cid):
        kayitlar[str(rec.get("k_id"))] = rec
    if not kayitlar:
        return True
    for kid in onayli:
        rec = kayitlar.get(kid)
        if not rec or not rec.get("kargolandi"):
            return True
    return False


def kargo_teslim_adaylari(owner, chat):
    """Sahibin bu sohbette teslim bekleyen çekilişleri; öneri en başta (v2.82)."""
    son = v_yukle(SONUC_FILE)
    if not isinstance(son, dict):
        return []
    oneri = kanit_oneri_al(owner) or {}
    oneri_cid = str(oneri.get("cid") or "")
    out = []
    for cid, d in son.items():
        if not isinstance(d, dict):
            continue
        if str(d.get("owner")) != str(owner):
            continue
        if d.get("kargo_teslim") or d.get("arsiv"):
            continue
        if str(chat) not in cekilis_cidleri(d, cid):
            continue
        # Teslim edilebilecek çekilişler: onay bekleyen asıl kazanan yok,
        # onaylanmış en az bir kazanan var.
        if d.get("asil"):
            continue
        if not (d.get("onaylanan_idler") or d.get("onaylananlar")):
            continue
        out.append({"cid": str(cid), "ad": cekilis_adi_al(d, cid),
                    "oneri": bool(oneri_cid) and str(cid) == oneri_cid})
    out.sort(key=lambda x: (0 if x.get("oneri") else 1))
    return out


def kargo_teslim_secim_panel(uid, k, mid=None):
    """DM'de 'bu teslim hangi çekilişe ait?' seçim paneli (v2.82)."""
    adaylar = list(k.get("adaylar") or [])
    one = str(k.get("one_cikan") or "")
    # En güçlü ipucu (kanıtla ilişkili çekiliş) listenin en üstünde.
    adaylar.sort(key=lambda c: 0 if str(c) == one else 1)
    son = v_yukle(SONUC_FILE)
    satirlar = []
    for cid in adaylar:
        d = (son or {}).get(str(cid)) or {}
        if not d:
            continue
        ad = cekilis_adi_al(d, cid)
        oneri = str(cid) == one
        etiket = ("📌 " if oneri else "") + f"🎁 {ad[:32]}"
        satirlar.append([{"text": etiket, "callback_data": f"ckts:{cid}"}])
    satirlar.append([{"text": "⬅️ Geri", "callback_data": "panel:menu"}])
    link = str(k.get("link") or "")
    link_satiri = (f'🔗 <b>Kanıt:</b> <a href="{html_ozellik(link)}">Mesaja git</a>\n\n'
                   if link else "")
    metin = ("📦 <b>Kargo teslimi — hangi çekiliş?</b>\n\n"
             f"{link_satiri}"
             "Bu teslim hangi çekilişe ait? Aşağıdan seçin.\n"
             "<i>Kanıt mesajı hangi çekilişle ilgiliyse o çekiliş en üstte işaretlenir.</i>")
    return dm_panel(uid, metin, {"inline_keyboard": satirlar}, mid,
                    onizleme_kapali=True)


def kargo_teslim_onay_panel(uid, k, mid=None):
    """Seçilen çekiliş için teslim onay paneli; takip bilgisi yoksa uyarır (v2.82)."""
    gid = str(k.get("cid") or "")
    d = (v_yukle(SONUC_FILE) or {}).get(gid) or {}
    ad = cekilis_adi_al(d, gid)
    eksik = kargo_takip_eksik(gid)
    link = str(k.get("link") or "")
    satirlar = [
        [{"text": ("⚠️ Evet, Yine de Teslim Edildi" if eksik
                   else "✅ Evet, Teslim Edildi"),
          "callback_data": f"ckty:{gid}"}],
        [{"text": "⬅️ Geri", "callback_data": "cktgeri"}]]
    uyari = ("\n⚠️ <b>Kargo takip bilgilerini göndermediniz.</b>\n"
             "Teslimi yine de onaylıyor musunuz?\n\n") if eksik else ""
    link_satiri = (f'🔗 <b>Kanıt:</b> <a href="{html_ozellik(link)}">Mesaja git</a>\n\n'
                   if link else "")
    metin = ("📦 <b>Kargo teslimi — onay</b>\n\n"
             "Çekiliş <b>teslim edildi</b> olarak işaretlenecek, kanıt "
             "bağlantısı kaydedilecek ve aktif listeden düşecek.\n\n"
             f"🎁 <b>Çekiliş:</b> {html_t(ad)}\n\n"
             f"{link_satiri}"
             f"{uyari}"
             "Onaylıyor musunuz?")
    return dm_panel(uid, metin, {"inline_keyboard": satirlar}, mid,
                    onizleme_kapali=True)


def kargo_teslim_secim_gonder(owner, komut_cid, komut_mid, kanit_chat, kanit_mid,
                              kanit_link, ipucu_midler=None):
    """Grupta /kargoteslim sonrası sahibe DM'den çekiliş seçimini gönderir (v2.82).

    Kanıt linki dosyaya kaydedilir; seçim/onay DM butonlarından yapılır."""
    adaylar = kargo_teslim_adaylari(owner, komut_cid)
    if not adaylar:
        return False, ("⚠️ Bu grupta size ait, teslim bekleyen çekiliş bulunamadı.\n"
                       "Teslim edilecek çekilişin kazananı onaylanmış olmalı.")
    aday_cidler = [x["cid"] for x in adaylar]
    one_cikan = ""
    # 1) Kanıt mesajının yanıtladığı bot mesajı (iç içe yanıt / doğrudan
    #    bot mesajına yanıt) en güçlü ipucu.
    for _ic_chat, _ic_mid in (ipucu_midler or []):
        if not _ic_chat or not _ic_mid:
            continue
        for cid in cekilisleri_mesajdan_bul(_ic_chat, _ic_mid, owner=owner):
            if cid in aday_cidler:
                one_cikan = cid
                break
        if one_cikan:
            break
    # 2) Kazananın daha önce fotoğrafla bıraktığı ipucu.
    if not one_cikan:
        one_cikan = (kanit_oneri_mid_bul(owner, kanit_chat, kanit_mid,
                                         kanit_link) or "")
        if one_cikan not in aday_cidler:
            one_cikan = ""
    if not one_cikan:
        _oneri = kanit_oneri_al(owner) or {}
        _o_cid = str(_oneri.get("cid") or "")
        if _o_cid in aday_cidler:
            one_cikan = _o_cid
    # 3) Tek aday varsa onu öne çıkar.
    if not one_cikan and len(aday_cidler) == 1:
        one_cikan = aday_cidler[0]
    k = {"tur": "kargo_teslim_sec", "adaylar": aday_cidler,
         "one_cikan": one_cikan, "link": kanit_link or "",
         "kanit_chat": str(kanit_chat or komut_cid),
         "kanit_mid": int(kanit_mid or 0), "komut_cid": str(komut_cid),
         "komut_mid": int(komut_mid or 0)}
    teslim_bekleyen_kaydet(owner, k)
    r = kargo_teslim_secim_panel(owner, k)
    if not (r and r.get("ok")):
        teslim_bekleyen_sil(owner)
        return False, ("⚠️ Çekiliş seçimi gönderilemedi. Önce bota özelden "
                       "/start yazıp tekrar deneyin.")
    return True, ("📩 Bu teslimin hangi çekilişe ait olduğunu seçmek için "
                  "DM'inize liste gönderildi.")


def kargo_teslim_tekrar_bul(chat, mid=None, link=""):
    """Mesaj/bağlantı, teslimi zaten kaydedilmiş bir çekilişe mi ait? (v2.83)

    Dönüş: (cid, kayit) veya None. Birden çok eşleşmede en son teslim alınır."""
    en_iyi = None
    for cid, d in (v_yukle(SONUC_FILE) or {}).items():
        if not isinstance(d, dict):
            continue
        if not (d.get("kargo_teslim") or d.get("arsiv")):
            continue
        eslesti = False
        if mid and str(chat) in cekilis_cidleri(d, cid):
            if cekilis_mesaj_eslesir(d, chat, mid):
                eslesti = True
            elif str(d.get("kargo_kanit_mid") or "") == str(mid):
                eslesti = True
        if not eslesti and link:
            _l = str(d.get("kargo_link") or "").rstrip("/")
            if _l and _l == str(link).rstrip("/"):
                eslesti = True
        if not eslesti:
            continue
        z = int(d.get("kargo_zaman") or 0)
        if en_iyi is None or z >= en_iyi[2]:
            en_iyi = (str(cid), d, z)
    if not en_iyi:
        return None
    return en_iyi[0], en_iyi[1]


def kargo_teslim_tekrar_metni(cid, d):
    """Teslimi zaten kaydedilmiş çekiliş için DM bilgi metni (v2.83)."""
    ad = cekilis_adi_al(d or {}, cid)
    satir = ["📦 <b>Bu çekilişin kargo teslimi zaten kaydedilmiş.</b>", "",
             f"🎁 <b>Çekiliş:</b> {html_t(ad)}"]
    try:
        if int((d or {}).get("kargo_zaman") or 0) > 0:
            zaman = datetime.fromtimestamp(int(d["kargo_zaman"])).strftime("%d.%m.%Y %H:%M")
            satir.append(f"🕒 <b>Teslim:</b> {zaman}")
    except Exception:
        pass
    link = str((d or {}).get("kargo_link") or "")
    if link:
        satir.append(f'🔗 <b>Kanıt:</b> <a href="{html_ozellik(link)}">Mesaja git</a>')
    satir += ["", "ℹ️ Aynı çekiliş için teslim tekrar kaydedilmez."]
    return "\n".join(satir)


KARGO_TESLIM_YONLENDIRME_SURESI = 30  # grup yönlendirme mesajı ömrü (v2.83)


def kargo_teslim_tekrar_bildir(uid, komut_cid, komut_mid, gid, d):
    """Teslimi zaten kaydedilmiş çekiliş için komut kullanana DM'den bilgi
    verir; grupta kullanıldıysa kısa yönlendirme gönderip 30 sn sonra siler (v2.83)."""
    metin = kargo_teslim_tekrar_metni(gid, d)
    dm_ok = False
    try:
        r = s_msg(uid, metin, onizleme_kapali=True)
        dm_ok = bool(r and r.get("ok"))
    except Exception as e:
        hata_logla(f"kargo_teslim_tekrar_bildir DM hata: {e}")
    if komut_cid and int(komut_cid) < 0:
        bilgi = ("📩 Bu çekilişin teslim bilgisi DM'inize gönderildi."
                 if dm_ok else
                 "⚠️ Teslim bilgisi DM'den gönderilemedi. Botu özelden başlatıp tekrar deneyin.")
        r2 = s_msg(komut_cid, bilgi, rep=komut_mid)
        if r2 and r2.get("ok"):
            threading.Thread(target=her_yerde_gecikmeli_sil,
                             args=(komut_cid, r2["result"]["message_id"],
                                   KARGO_TESLIM_YONLENDIRME_SURESI)).start()
    return dm_ok


def kargo_gorsel_butonlari(cid, uid):
    """Çekiliş detayında kargo görseli + barkod/adres onayı butonları (v2.68/v2.99).

    Kargo DM'i silinse/kaçsa bile sahip buradan işlemleri başlatabilir.
    """
    db = _kargo_db()
    satirlar = []
    for _kk, v in db.items():
        if not isinstance(v, dict):
            continue
        if str(v.get("cid")) != str(cid) or str(v.get("owner")) != str(uid):
            continue
        if v.get("durum") not in ("tamam", "bekle") or v.get("kargolandi"):
            continue
        ad = str(v.get("kazanan_ad") or v.get("k_id") or "")
        ad = ad if ad.startswith("@") else ad[:14]
        if v.get("durum") == "tamam":
            _k = v.get("kontrol")
            if _k == "kazanan_bekle":
                etiket = f"⏳ {ad} · görseli yenile"
            elif _k == "sahip_onay":
                etiket = f"📤 {ad} · onay bekliyor"
            elif _k == "onaylandi":
                etiket = f"✅ {ad} · onaylandı"
            elif _k == "gecildi":
                etiket = f"⏭ {ad} · onaysız devam"
            else:
                etiket = f"📷 {ad} · kargo görseli"
            satirlar.append([{"text": etiket, "callback_data": f"krg:kvyeni:{_kk}"}])
        if _kargo_barkod_uygun(v):
            satirlar.append([{"text": _kargo_barkod_buton_metni(ad, v),
                              "callback_data": f"krg:barkod:{_kk}"}])
        # v2.70: DM mesajları silinse de kargo adımına buradan ulaşılır
        satirlar.append([{"text": f"📦 {ad} · kargo işlemleri",
                          "callback_data": f"krg:kpanel:{_kk}"}])
    return satirlar


def kargo_mesaj_guncelle_butonlari(cid, uid):
    """v3.03: Kargo mesajı gönderilmiş kayıtlar için 'mesajı güncelle' butonları."""
    db = _kargo_db()
    satirlar = []
    for _kk, v in db.items():
        if not isinstance(v, dict):
            continue
        if str(v.get("cid")) != str(cid) or str(v.get("owner")) != str(uid):
            continue
        if not v.get("kargolandi"):
            continue
        if not (v.get("kargo_kazanan_mid") or v.get("kargo_ozet_mid")):
            continue
        ad = str(v.get("kazanan_ad") or v.get("k_id") or "")
        ad = ad if ad.startswith("@") else ad[:14]
        satirlar.append([{"text": f"✏️ {ad} · kargo mesajını güncelle",
                          "callback_data": f"krg:mesajguncelle:{_kk}"}])
    return satirlar

def _kargo_gorsel_bekle(uid, foto, cap, kk=None):
    """Sahibin gönderdiği görsel (önizleme onayı beklerken) saklanır."""
    def _f(d):
        simdi = int(time.time())
        kayit = {"foto": foto, "cap": (cap or "")[:900], "ts": simdi}
        if kk:
            kayit["kk"] = str(kk)
        d[str(uid)] = kayit
        for k in list(d.keys()):
            v = d.get(k)
            if not isinstance(v, dict) or simdi - int(v.get("ts") or 0) > 3600:
                d.pop(k, None)
    veri_guncelle(KARGO_GORSEL_FILE, _f)

def _kargo_gorsel_kk(uid, kk):
    """Bekleyen görselin hangi kargo kaydına ait olduğunu işaretler."""
    def _f(d):
        v = d.get(str(uid))
        if isinstance(v, dict):
            v["kk"] = str(kk)
    veri_guncelle(KARGO_GORSEL_FILE, _f)

def _kargo_gorsel_al(uid):
    v = v_yukle(KARGO_GORSEL_FILE).get(str(uid))
    if isinstance(v, dict) and v.get("foto"):
        return v
    return None

def _kargo_gorsel_sil(uid):
    def _f(d):
        d.pop(str(uid), None)
    veri_guncelle(KARGO_GORSEL_FILE, _f)

def _kargo_gorsel_kayitlari(uid, cid=None):
    """Görsel adımı için uygun (durum tamam, kargolanmamış) kayıtlar."""
    db = _kargo_db()
    uygun = []
    for _kk, v in db.items():
        if not isinstance(v, dict):
            continue
        if str(v.get("owner")) != str(uid):
            continue
        if cid is not None and str(v.get("cid")) != str(cid):
            continue
        if v.get("durum") != "tamam" or v.get("kargolandi"):
            continue
        uygun.append((_kk, v))
    return uygun

def kargo_sil_cekilis(cid):
    """Bir çekilişe ait tüm kargo kayıtlarını siler (kargo teslim/arsiv)."""
    db = _kargo_db()
    sil = [k for k, v in db.items() if isinstance(v, dict) and str(v.get("cid")) == str(cid)]
    if not sil:
        return 0
    for k in sil:
        del db[k]
    _kargo_kaydet(db)
    return len(sil)

def kargo_iptal_cekilis(cid, neden="cekilis_iptal"):
    """Çekiliş iptalinde kargo kayıtlarını ve bekleyen kargo işlemlerini iptal eder."""
    cid = str(cid)
    db = _kargo_db()
    deg = False
    simdi = int(time.time())
    for v in db.values():
        if not isinstance(v, dict) or str(v.get("cid")) != cid:
            continue
        if v.get("durum") == "iptal":
            continue
        v["durum"] = "iptal"
        v["iptal_ts"] = simdi
        v["iptal_neden"] = neden
        v["beklenen"] = False
        v.pop("org_bek", None)
        v.pop("org_bek_aralik", None)
        if v.get("kontrol") not in ("onaylandi", "sorun", "gecildi", "atlandi"):
            v["kontrol"] = "iptal"
        deg = True
    if deg:
        _kargo_kaydet(db)
    return deg


def kargo_cekilis_gecerli_mi(cid):
    """Çekiliş aktif (veri.json) veya sonuçlanmış (son_uclar.json) listesinde mi?
    İptal edilen çekiliş her iki kayıttan da silindiği için False döner."""
    cid = str(cid or "")
    if not cid:
        return False
    try:
        _c = globals().get("c_data")
        if isinstance(_c, dict) and cid in _c:
            return True
        son = v_yukle(SONUC_FILE)
        if isinstance(son, dict) and cid in son:
            return True
    except Exception as e:
        hata_logla(f"kargo_cekilis_gecerli_mi hata: {e}")
        return True  # okunamadıysa kaydı iptal etme
    return False


def kargo_cekilis_iptal_tara(db=None):
    """Kaydı kalmamış (iptal edilmiş/silinmiş) çekilişlere ait kargo
    kayıtlarını iptal eder; bekleyen hatırlatma/akışları durdurur (v2.85)."""
    try:
        if db is None:
            db = _kargo_db()
        if not isinstance(db, dict) or not db:
            return db if isinstance(db, dict) else {}
        _c = globals().get("c_data")
        aktif = _c if isinstance(_c, dict) else {}
        son = v_yukle(SONUC_FILE)
        if not isinstance(son, dict):
            son = {}
        simdi = int(time.time())
        deg = False
        for v in db.values():
            if not isinstance(v, dict) or v.get("durum") == "iptal":
                continue
            cid = str(v.get("cid") or "")
            if cid and (cid in aktif or cid in son):
                continue
            v["durum"] = "iptal"
            v["iptal_ts"] = simdi
            v["iptal_neden"] = "cekilis_yok"
            v["beklenen"] = False
            v.pop("org_bek", None)
            v.pop("org_bek_aralik", None)
            if v.get("kontrol") not in ("onaylandi", "sorun", "gecildi", "atlandi"):
                v["kontrol"] = "iptal"
            deg = True
        if deg:
            _kargo_kaydet(db)
        return db
    except Exception as e:
        hata_logla(f"kargo_cekilis_iptal_tara hata: {e}")
        return db if isinstance(db, dict) else {}

def kargo_gecersiz_yap_eski(cid, eski_idler, tip):
    """Yeniden kurada eski kazananların kargo haklarını geçersiz yapar."""
    db = _kargo_db()
    deg = False
    for kid in (eski_idler or []):
        kk = _kargo_kayit_id(cid, kid, tip)
        v = db.get(kk)
        if isinstance(v, dict):
            v["durum"] = "gecersiz"
            v["beklenen"] = False
            deg = True
    if deg:
        _kargo_kaydet(db)

def _kargo_mesaj_gonder_sonuc(uid, txt, mup=None):
    """Kazanana DM at; başarılıysa API yanıtını döndürür."""
    r = s_msg(str(uid), txt, mup=mup)
    if r and r.get("ok"):
        return r
    return None

def _kargo_mesaj_gonder(uid, txt, mup=None):
    """Kazanana DM at; olmazsa False."""
    return bool(_kargo_mesaj_gonder_sonuc(uid, txt, mup=mup))

def _kargo_kazanan_mesaj_sonuc(kayit, txt, mup=None, foto=None):
    """Kazanan mesajını gönderir; (ok, yer, chat_id, message_id, tur) döner."""
    uid = str(kayit.get("k_id"))
    if foto:
        r = api("sendPhoto", {"chat_id": uid, "photo": foto, "caption": txt,
                              "parse_mode": "HTML", "reply_markup": mup})
        if r and r.get("ok"):
            mid = (r.get("result") or {}).get("message_id")
            return True, "dm", uid, mid, "foto"
        # foto DM başarısızsa metin dene
    r = _kargo_mesaj_gonder_sonuc(uid, txt, mup=mup)
    if r:
        mid = (r.get("result") or {}).get("message_id")
        return True, "dm", uid, mid, "metin"
    # DM yoksa grup
    gcid = str(kayit.get("cid"))
    if gcid and int(gcid) < 0:
        gtxt = f"{kullanici_etiket(kayit.get('kazanan_ad'), kayit.get('k_id'))}\n\n{txt}"
        r = s_msg(gcid, gtxt, mup=mup)
        if r and r.get("ok"):
            mid = (r.get("result") or {}).get("message_id")
            return True, "grup", gcid, mid, "metin"
    return False, None, None, None, None

def _kargo_kazanan_mesaj(kayit, txt, mup=None, foto=None):
    ok, yer, _chat, _mid, _tur = _kargo_kazanan_mesaj_sonuc(
        kayit, txt, mup=mup, foto=foto)
    return ok, yer

def kargo_akis_baslat(cid, d, k_id, k_name, tip):
    """Kazanan onaylandığında kargo bilgi akışını başlatır (tek kazanan)."""
    if not d.get("kargo"):
        return
    # v2.85: iptal edilmiş veya kaydı kalmamış çekiliş için kargo akışı başlatma
    if not kargo_cekilis_gecerli_mi(cid):
        return
    owner = str(d.get("owner", ""))
    if not owner:
        return
    db = _kargo_db()
    kk = _kargo_kayit_id(cid, k_id, tip)
    kayit = db.get(kk)
    if not isinstance(kayit, dict):
        kayit = {"cid": str(cid), "k_id": str(k_id), "tip": tip}
    # zaten tamamlandıysa veya aktif bekliyorsa tekrar başlatma
    if kayit.get("durum") in ("tamam", "iptal", "gecersiz"):
        return
    token = kayit.get("token") or _kargo_token_uret(db)
    # v2.72: kazananın katıldığı sohbet (çoklu grupta kargo bildirimi oraya gider)
    _ana = c_data.get(str(cid)) if isinstance(c_data, dict) else {}
    if not isinstance(_ana, dict):
        _ana = {}
    _joinler = d.get("join_cid") or _ana.get("join_cid") or {}
    _join = str(_joinler.get(str(k_id)) or cid)
    _kmid = cekilis_mesaj_id(d, _join) or cekilis_mesaj_id(_ana, _join) \
        or d.get("msg_id") or _ana.get("msg_id") or 0
    kayit.update({
        "cid": str(cid), "k_id": str(k_id), "tip": tip,
        "owner": owner,
        "kazanan_ad": k_name,
        "kazanan_un": k_name if str(k_name).startswith("@") else "",
        "cekilis_ad": cekilis_adi_al(d, cid),
        "grup_ad": grup_adi_al(cid),
        "katilim_cid": _join or str(cid),
        "katilim_mid": _kmid,
        "katilim_grup_ad": grup_adi_al(_join or cid),
        "cekilis_link": mesaj_linki(cid, d.get("msg_id")) or d.get("cekilis_link") or "",
        "token": token,
        "durum": "bekle",
        "beklenen": True,
        "adim": None,
        "ad": kayit.get("ad", ""),
        "adres": kayit.get("adres", ""),
        "tel": kayit.get("tel", ""),
        "not": kayit.get("not", ""),
        "tel_uyari": kayit.get("tel_uyari", ""),
        "olusturma_ts": kayit.get("olusturma_ts") or int(time.time()),
        "son_hatirlatma": 0,
        "hatirlatma_sayisi": 0,
        "manuel_hatirlatma_ts": 0,
        "hatirlatma_aralik": int(kayit.get("hatirlatma_aralik") or KARGO_HATIRLATMA_VARSAYILAN),
        "hazirlandi": False,
        "kargolandi": False,
        "kargo_firma": kayit.get("kargo_firma", ""),
        "kargo_link": kayit.get("kargo_link", ""),
        "kargo_foto": kayit.get("kargo_foto", ""),
    })
    db[kk] = kayit
    _kargo_kaydet(db)

    giris = ("📦 <b>Kargo bilgileriniz</b>\n\n"
             "Hediyenizi kargoya verebilmemiz için birkaç bilgiye ihtiyacımız var.\n"
             "Bu bilgiler yalnızca çekilişi düzenleyene iletilir.\n\n"
             "1/4 · <b>Ad Soyad</b>\nLütfen adınızı ve soyadınızı yazın.")
    dm_ok = dm_erisilebilir_mi(k_id)
    if dm_ok:
        # doğrudan soruyu sor (Başla butonu yok, DM zaten açık)
        kayit["adim"] = "ad"
        kayit["dm_acik_basladi"] = True
        kayit["son_hatirlatma"] = 0
        db[kk] = kayit
        _kargo_kaydet(db)
        r = s_msg(str(k_id), giris)
        if not (r and r.get("ok")):
            # DM test geçti ama gönderim olmadı -> grup fallback
            kayit["adim"] = None
            kayit["dm_acik_basladi"] = False
            db[kk] = kayit
            _kargo_kaydet(db)
            dm_ok = False
    if not dm_ok:
        # Kazanan botu DM'den başlatmamış: grupta etiketle + butonla DM'ye yönlendir.
        link = _kargo_deeplink(token)
        mup = {"inline_keyboard": [[{"text": "📨 Bilgilerimi Gönder", "url": link}]]} if link else None
        if link:
            txt = (f"{kullanici_etiket(k_name, k_id)}\n\n"
                   "📦 <b>Kargo bilgileriniz gerekiyor.</b>\n"
                   "Bot size özelden yazamıyor: sohbeti henüz başlatmadınız.\n"
                   "Aşağıdaki <b>📨 Bilgilerimi Gönder</b> butonuna basın; bot açılır, "
                   "bilgilerinizi oraya yazın.")
        else:
            txt = (f"{kullanici_etiket(k_name, k_id)}\n\n"
                   "📦 Kargo bilgileriniz için lütfen bota özelden mesaj yazın: /start")
        r = s_msg(cid, txt, mup=mup)
        grup_ok = bool(r and r.get("ok"))
        kayit["dm_acik_basladi"] = False
        kayit["gruba_yonlendirildi"] = grup_ok
        kayit["grup_mid"] = (r.get("result") or {}).get("message_id") if grup_ok else None
        kayit["gruba_yonlendirme_ts"] = int(time.time())
        db[kk] = kayit
        _kargo_kaydet(db)
        if grup_ok:
            glink = mesaj_linki(cid, kayit.get("grup_mid"))
            _kargo_org_bilgi(kayit, "Kazanana DM'den ulaşılamadı", [
                "⚠️ Kazanan botu özelden başlatmamış; grupta etiketleyip butonla yönlendirdim.",
                "👆 Butona basıp bilgilerini yazınca buraya haber vereceğim.",
            ], mup=({"inline_keyboard": [[{"text": "👥 Gruba Git", "url": glink}]]} if glink else None))
        else:
            _kargo_org_bilgi(kayit, "Kazanana ulaşılamadı", [
                "⚠️ DM kapalı ve gruba da yazamadım (bot grupta mesaj atabiliyor mu?).",
                "Kazanana kargo bilgilerini elle sorabilirsiniz.",
            ])
    else:
        # DM açıktı ve form doğrudan gönderildi: sahibe de haber ver (v2.65).
        _kargo_org_bilgi(kayit, "Kazanana kargo bilgi formu gönderildi", [
            "📨 Ad soyad, adres ve telefon soruları kazanana DM'den iletildi.",
            "⏳ Kazanan bilgileri tamamlayınca buraya haber vereceğim.",
        ])

def kargo_baslat_kazananlar(cid, d, tip, kazananlar):
    """Birden fazla kazanan için rastgele aralıklarla kargo akışını başlatır."""
    if not d.get("kargo") or not kazananlar:
        return

    def _run():
        for i, (k_id, k_name) in enumerate(kazananlar):
            try:
                kargo_akis_baslat(cid, d, str(k_id), k_name, tip)
            except Exception as e:
                hata_logla(f"kargo_akis_baslat hata: {cid} {k_id}: {e}")
            if i < len(kazananlar) - 1:
                time.sleep(random.choice([5, 10, 15, 30, 45]))
    threading.Thread(target=_run, daemon=True).start()

def kargo_dm_baslat(uid, token):
    """DM /start k_<token> ile gelince kargo akışını başlatır/döndürür."""
    db = _kargo_db()
    bulunan = None
    kk = None
    for k, v in db.items():
        if isinstance(v, dict) and v.get("token") == token:
            bulunan = v
            kk = k
            break
    if not bulunan or not kk:
        s_msg(uid, "⚠️ Bu bağlantı artık geçerli değil.")
        return True
    if str(bulunan.get("k_id")) != str(uid):
        s_msg(uid, "⚠️ Bu bağlantı size ait değil.")
        return True
    # v2.85: iptal edilen çekilişte kazanana kargo bilgisi sorulmaz
    _cid_k = str(bulunan.get("cid") or "")
    if bulunan.get("durum") == "iptal" or not kargo_cekilis_gecerli_mi(_cid_k):
        if bulunan.get("durum") != "iptal":
            kargo_iptal_cekilis(_cid_k, "cekilis_yok")
        s_msg(uid, "🛑 Bu çekiliş iptal edildi; kargo bilgisi istenmiyor.")
        return True
    if bulunan.get("durum") == "gecersiz":
        s_msg(uid, "🔄 Yeniden kura çekildi, eski kazananlar geçersizdir.")
        return True
    if bulunan.get("durum") == "tamam":
        _kargo_soru_gonder(uid, bulunan, kk, db, ozet=True)
        return True
    if bulunan.get("durum") != "bekle":
        s_msg(uid, "⚠️ Bu bağlantı artık geçerli değil.")
        return True
    # başlat / kaldığı yerden devam
    if not bulunan.get("adim"):
        bulunan["adim"] = "ad"
    ilk = not bulunan.get("dm_basladi")
    if ilk:
        bulunan["dm_basladi"] = True
        bulunan["dm_basladi_ts"] = int(time.time())
    db[kk] = bulunan
    _kargo_kaydet(db)
    if ilk and bulunan.get("gruba_yonlendirildi") and not bulunan.get("dm_basladi_bildirildi"):
        bulunan["dm_basladi_bildirildi"] = True
        db[kk] = bulunan
        _kargo_kaydet(db)
        _kargo_org_bilgi(bulunan, "Kazanan bota özelden başladı", [
            "✅ Gruptaki buton işe yaradı; kargo bilgilerini DM'den dolduruyor.",
        ])
    _kargo_soru_gonder(uid, bulunan, kk, db)
    return True

def _kargo_soru_gonder(uid, kayit, kk, db, ozet=False):
    adim = kayit.get("adim")
    if ozet or (kayit.get("ad") and kayit.get("adres") and kayit.get("tel") and adim == "onay"):
        metin = _kargo_ozet_metni(kayit) + "\n\nBilgiler doğruysa <b>✅ Kaydet</b> butonuna basın."
        mup = {"inline_keyboard": [[{"text": "✅ Kaydet", "callback_data": f"krg:kaydet:{kk}"}],
                                   [{"text": "✏️ Düzenle", "callback_data": f"krg:duzen:{kk}"}]]}
        s_msg(uid, metin, mup=mup)
        kayit["adim"] = "onay"
        db[kk] = kayit
        _kargo_kaydet(db)
        return
    if adim == "ad":
        s_msg(uid, "1/4 · <b>Ad Soyad</b>\nLütfen adınızı ve soyadınızı yazın.")
    elif adim == "adres":
        s_msg(uid, "2/4 · <b>Açık adres</b>\n<i>Mahalle, cadde/sokak, no, kat, daire, ilçe, il</i>")
    elif adim == "tel":
        s_msg(uid, "3/4 · <b>Telefon</b>\nÖrnek: <code>543 ___ __ __</code>")
    elif adim == "not":
        mup = {"inline_keyboard": [[{"text": "⏭️ Atla", "callback_data": f"krg:notatla:{kk}"}]]}
        s_msg(uid, "4/4 · <b>Not</b> (isteğe bağlı)\nEklemek istediğiniz bir not varsa yazın, yoksa <b>⏭️ Atla</b> butonuna basın.", mup=mup)
    else:
        kayit["adim"] = "ad"
        db[kk] = kayit
        _kargo_kaydet(db)
        s_msg(uid, "1/4 · <b>Ad Soyad</b>\nLütfen adınızı ve soyadınızı yazın.")

def kargo_dm_metin_isle(uid, cid, txt, mid=None):
    """DM'de kargo bilgi toplama metinlerini işler."""
    if int(cid) <= 0 or (txt or "").startswith("/"):
        return False
    db = kargo_cekilis_iptal_tara()
    # v2.67: kazanan "sorun var" seçtiyse yazdığı metni sorun bildirimine ekle
    for _k, _v in db.items():
        if not isinstance(_v, dict) or str(_v.get("k_id")) != str(uid):
            continue
        if _v.get("durum") == "iptal" or _v.get("kontrol") != "sorun_yaz":
            continue
        _t = (txt or "").strip()
        if not _t:
            return False
        _eski = str(_v.get("sorun_metin") or "").strip()
        _v["sorun_metin"] = ((_eski + "\n" + _t).strip() if _eski else _t)[:1500]
        db[_k] = _v
        _kargo_kaydet(db)
        s_msg(uid, "📝 Sorun metni eklendi. İstersen fotoğraf da ekleyebilirsin.\n"
                   "Hazır olduğunda <b>📨 Gönder</b>'e bas.",
              mup={"inline_keyboard": [[{"text": "📨 Gönder",
                                         "callback_data": f"krg:kv_gonder:{_k}"}]]})
        return True
    # v2.99: kazanan barkod adres hatası akışı (yeni adres + açıklama)
    _bk = None
    _bkk = None
    _bts = -1
    for _k, _v in db.items():
        if not isinstance(_v, dict) or str(_v.get("k_id")) != str(uid):
            continue
        if _v.get("durum") in ("iptal", "gecersiz"):
            continue
        if _v.get("barkod_durum") in ("hata_adres", "hata_detay"):
            _ts = int(_v.get("barkod_durum_ts") or 0)
            if _ts >= _bts:
                _bk, _bkk, _bts = _v, _k, _ts
    if _bk:
        _t = (txt or "").strip()
        if not _t:
            return False
        if _bk.get("barkod_durum") == "hata_adres":
            if len(_t) < 8:
                s_msg(cid, "⚠️ Lütfen daha açık bir adres yazın.")
                return True
            _bk["adres_hata_yeni"] = _t[:500]
            _bk["barkod_durum"] = "hata_detay"
            _bk["barkod_durum_ts"] = int(time.time())
            db[_bkk] = _bk
            _kargo_kaydet(db)
            s_msg(uid,
                  "✅ Yeni adresiniz kaydedildi.\n\n"
                  "Ek açıklama yazabilir veya fotoğraf ekleyebilirsiniz (ikisi de isteğe bağlı).\n"
                  "Hazır olduğunuzda <b>📨 Gönder</b> butonuna basın.",
                  mup={"inline_keyboard": [
                      [{"text": "📨 Gönder", "callback_data": f"krg:bh_gonder:{_bkk}"}],
                      [{"text": "✏️ Adresi Değiştir", "callback_data": f"krg:bh_adres:{_bkk}"}],
                  ]})
            return True
        _eski = str(_bk.get("adres_hata_not") or "").strip()
        _bk["adres_hata_not"] = ((_eski + "\n" + _t).strip() if _eski else _t)[:1500]
        db[_bkk] = _bk
        _kargo_kaydet(db)
        s_msg(uid, "📝 Açıklama eklendi. İsterseniz fotoğraf da ekleyebilirsiniz.\n"
                   "Hazır olduğunuzda <b>📨 Gönder</b> butonuna basın.",
              mup={"inline_keyboard": [[{"text": "📨 Gönder",
                                         "callback_data": f"krg:bh_gonder:{_bkk}"}]]})
        return True

    # v2.99: sahip barkod akışında takip linki / görsel bekliyor
    _link_kayit = None
    _link_kk = None
    _link_ts = -1
    for _k, _v in db.items():
        if not isinstance(_v, dict) or str(_v.get("owner")) != str(uid):
            continue
        if _v.get("durum") in ("iptal", "gecersiz") or _v.get("kargolandi"):
            continue
        if _v.get("barkod_taslak") != "link":
            continue
        _ts = int(_v.get("barkod_taslak_ts") or 0)
        if int(time.time()) - _ts > 3600:
            continue
        if _ts >= _link_ts:
            _link_kayit, _link_kk, _link_ts = _v, _k, _ts
    if _link_kayit:
        _t = (txt or "").strip()
        if not re.match(r"^https?://\S+$", _t):
            s_msg(uid, "⚠️ Lütfen geçerli bir takip linki (http...) yazın.")
            return True
        _link_kayit["barkod_tmp_link"] = _t[:500]
        _link_kayit["barkod_taslak"] = "onay"
        db[_link_kk] = _link_kayit
        _kargo_kaydet(db)
        kargo_barkod_onizle(uid, _link_kk, _link_kayit)
        return True
    # bu kullanıcıya ait aktif bekleyen kayıt
    kayit = None
    kk = None
    for k, v in db.items():
        if isinstance(v, dict) and str(v.get("k_id")) == str(uid) and v.get("durum") == "bekle" and v.get("adim") in ("ad", "adres", "tel", "not"):
            kayit = v
            kk = k
            break
    # organizatör firma/link metni bekleniyor mu?
    if not kayit:
        for k, v in db.items():
            if not isinstance(v, dict) or str(v.get("owner")) != str(uid):
                continue
            if v.get("durum") == "iptal":
                continue
            bek = v.get("org_bek")
            if bek in ("firma", "link"):
                return _kargo_org_metin_isle(uid, k, v, db, txt, bek)
        return False
    t = (txt or "").strip()
    adim = kayit.get("adim")
    if adim == "ad":
        if len(t) < 2:
            s_msg(cid, "⚠️ Lütfen en az 2 karakterlik bir ad soyad yazın.")
            return True
        kayit["ad"] = t[:120]
        kayit["adim"] = "adres"
        db[kk] = kayit
        _kargo_kaydet(db)
        _kargo_soru_gonder(uid, kayit, kk, db)
        return True
    if adim == "adres":
        if len(t) < 8:
            s_msg(cid, "⚠️ Lütfen daha açık bir adres yazın.")
            return True
        kayit["adres"] = t[:500]
        kayit["adim"] = "tel"
        db[kk] = kayit
        _kargo_kaydet(db)
        _kargo_soru_gonder(uid, kayit, kk, db)
        return True
    if adim == "tel":
        if not _kargo_tel_gecerli(t):
            onceki = kayit.get("tel_uyari")
            if onceki and onceki == t:
                kayit["tel_uyari"] = t
                db[kk] = kayit
                _kargo_kaydet(db)
                mup = {"inline_keyboard": [[
                    {"text": "✅ Yine de Gönder", "callback_data": f"krg:telok:{kk}"},
                    {"text": "✏️ Düzenle", "callback_data": f"krg:teledit:{kk}"}
                ]]}
                s_msg(cid, "⚠️ Telefon numarası geçersiz görünüyor.\nBu numarayı yine de göndermek için aşağıdaki butona basabilir veya düzeltebilirsiniz.", mup=mup)
                kayit["tel_aday"] = t[:40]
                db[kk] = kayit
                _kargo_kaydet(db)
                return True
            kayit["tel_uyari"] = t
            db[kk] = kayit
            _kargo_kaydet(db)
            s_msg(cid, "⚠️ Telefon numarası en az 10 rakam olmalı. Örnek: 543 123 45 67")
            return True
        kayit["tel"] = t[:40]
        kayit.pop("tel_uyari", None)
        kayit.pop("tel_aday", None)
        kayit["adim"] = "not"
        db[kk] = kayit
        _kargo_kaydet(db)
        _kargo_soru_gonder(uid, kayit, kk, db)
        return True
    if adim == "not":
        kayit["not"] = t[:500]
        kayit["adim"] = "onay"
        db[kk] = kayit
        _kargo_kaydet(db)
        _kargo_soru_gonder(uid, kayit, kk, db, ozet=True)
        return True
    return False

def _kargo_foto_adimi_gonder(uid, kk, kayit, db):
    kayit["org_bek"] = "foto"
    db[kk] = kayit
    _kargo_kaydet(db)
    mup = {"inline_keyboard": [[{"text": "⏭️ Görseli Atla", "callback_data": f"krg:fotoskip:{kk}"}]]}
    s_msg(uid, "🖼 <b>Kargo barkodu görseli gönderin</b>\nGörsel göndermek istemiyorsanız aşağıdaki butona basın.", mup=mup)


def _kargo_org_metin_isle(uid, kk, kayit, db, txt, bek):
    t = (txt or "").strip()
    if bek == "firma":
        if len(t) < 2:
            s_msg(uid, "⚠️ Lütfen kargo firma adını yazın.")
            return True
        kayit["kargo_firma_tmp"] = t[:80]
        kayit["org_bek"] = "link"
        # v2.99: barkod adımında verilen takip linki varsa hazır öner
        if not str(kayit.get("kargo_link_tmp") or "").strip():
            _bl = str(kayit.get("barkod_link") or "").strip()
            if _bl:
                kayit["kargo_link_tmp"] = _bl[:500]
        db[kk] = kayit
        _kargo_kaydet(db)
        _mevcut = str(kayit.get("kargo_link_tmp") or "").strip()
        if _mevcut:
            mup = {"inline_keyboard": [
                [{"text": "⏭️ Bu linkle devam", "callback_data": f"krg:link_atla:{kk}"}],
                [{"text": "⬅️ Geri", "callback_data": f"krg:kpanel:{kk}"}],
            ]}
            s_msg(uid, "✍️ <b>Kargo takip linkini yazın</b>\n"
                       f"Mevcut link: <code>{html_t(_mevcut)}</code>\n"
                       "Değiştirmek için yeni linki yazın veya aşağıdaki butonla devam edin.",
                  mup=mup)
        else:
            s_msg(uid, "✍️ <b>Kargo takip linkini yazın</b>\nLink <code>http</code> ile başlamalıdır. Örnek: <code>https://...</code>")
        return True
    if bek == "link":
        if not re.match(r"^https?://\S+$", t):
            s_msg(uid, "⚠️ Lütfen geçerli bir takip linki (http...) yazın.")
            return True
        kayit["kargo_link_tmp"] = t[:500]
        _kargo_foto_adimi_gonder(uid, kk, kayit, db)
        return True
    if bek == "aralik":
        try:
            dk = int(re.sub(r"\D", "", t))
        except Exception:
            dk = 0
        if dk < 5:
            s_msg(uid, "⚠️ Aralık en az 5 dakika olmalı.")
            return True
        kayit["hatirlatma_aralik"] = dk * 60
        kayit.pop("org_bek", None)
        db[kk] = kayit
        _kargo_kaydet(db)
        s_msg(uid, f"⏱ Hatırlatma aralığı ayarlandı: {dk} dakika.")
        return True
    return False

def kargo_dm_foto_isle(uid, cid, m):
    """Organizatör/kazanan kargo görseli gönderdiğinde işler."""
    if int(cid) <= 0:
        return False
    db = kargo_cekilis_iptal_tara()

    # v2.99: kazanan barkod adres hatası fotoğrafı
    _bk = None
    _bkk = None
    _bts = -1
    for _k, _v in db.items():
        if not isinstance(_v, dict) or str(_v.get("k_id")) != str(uid):
            continue
        if _v.get("durum") in ("iptal", "gecersiz"):
            continue
        if _v.get("barkod_durum") in ("hata_adres", "hata_detay"):
            _ts = int(_v.get("barkod_durum_ts") or 0)
            if _ts >= _bts:
                _bk, _bkk, _bts = _v, _k, _ts
    if _bk:
        if _bk.get("barkod_durum") == "hata_adres":
            s_msg(uid, "🏠 Lütfen önce yeni adresinizi yazın; ardından fotoğraf ekleyebilirsiniz.")
            return True
        foto_id = None
        if m.get("photo"):
            foto_id = m["photo"][-1].get("file_id")
        elif m.get("document") and str((m.get("document") or {}).get("mime_type", "")).startswith("image/"):
            foto_id = m["document"].get("file_id")
        if not foto_id:
            s_msg(uid, "⚠️ Lütfen bir görsel gönderin veya metin yazın.")
            return True
        _bk["adres_hata_foto"] = foto_id
        db[_bkk] = _bk
        _kargo_kaydet(db)
        s_msg(uid, "🖼 Fotoğraf eklendi. İsterseniz metin de yazabilirsiniz.\n"
                   "Hazır olduğunuzda <b>📨 Gönder</b> butonuna basın.",
              mup={"inline_keyboard": [[{"text": "📨 Gönder",
                                         "callback_data": f"krg:bh_gonder:{_bkk}"}]]})
        return True

    # v2.99: sahip kargo barkodu görseli gönderdi -> önizleme
    _hedef = None
    _hkk = None
    _hts = -1
    for _k, _v in db.items():
        if not isinstance(_v, dict) or str(_v.get("owner")) != str(uid):
            continue
        if _v.get("durum") in ("iptal", "gecersiz") or _v.get("kargolandi"):
            continue
        if _v.get("barkod_taslak") != "foto":
            continue
        _ts = int(_v.get("barkod_taslak_ts") or 0)
        if int(time.time()) - _ts > 3600:
            continue
        if _ts >= _hts:
            _hedef, _hkk, _hts = _v, _k, _ts
    if _hedef:
        foto_id = None
        if m.get("photo"):
            foto_id = m["photo"][-1].get("file_id")
        elif m.get("document") and str((m.get("document") or {}).get("mime_type", "")).startswith("image/"):
            foto_id = m["document"].get("file_id")
        if not foto_id:
            s_msg(uid, "⚠️ Lütfen kargo barkodunun görselini gönderin.")
            return True
        _hedef["barkod_tmp_foto"] = foto_id
        _hedef["barkod_tmp_cap"] = (m.get("caption") or "")[:900]
        _hedef["barkod_taslak"] = "onay"
        db[_hkk] = _hedef
        _kargo_kaydet(db)
        kargo_barkod_onizle(uid, _hkk, _hedef)
        return True

    # v2.67: kazanan "sorun var" dediyse fotoğraf ekleyebilir
    for kk, kayit in db.items():
        if not isinstance(kayit, dict) or str(kayit.get("k_id")) != str(uid):
            continue
        if kayit.get("durum") == "iptal" or kayit.get("kontrol") != "sorun_yaz":
            continue
        foto_id = None
        if m.get("photo"):
            foto_id = m["photo"][-1].get("file_id")
        elif m.get("document") and str((m.get("document") or {}).get("mime_type", "")).startswith("image/"):
            foto_id = m["document"].get("file_id")
        if not foto_id:
            s_msg(uid, "⚠️ Lütfen bir görsel gönderin veya metin yazın.")
            return True
        kayit["sorun_foto"] = foto_id
        db[kk] = kayit
        _kargo_kaydet(db)
        s_msg(uid, "🖼 Fotoğraf eklendi. Metin de yazabilirsin.\n"
                   "Hazır olduğunda <b>📨 Gönder</b>'e bas.",
              mup={"inline_keyboard": [[{"text": "📨 Gönder",
                                         "callback_data": f"krg:kv_gonder:{kk}"}]]})
        return True

    # kargo barkodu görseli bekleniyorsa (v2.32 akışı) o daha önceliklidir
    for kk, kayit in db.items():
        if not isinstance(kayit, dict) or str(kayit.get("owner")) != str(uid):
            continue
        if kayit.get("org_bek") != "foto":
            continue
        # foto id al
        foto_id = None
        if m.get("photo"):
            foto_id = m["photo"][-1].get("file_id")
        elif m.get("document") and str((m.get("document") or {}).get("mime_type", "")).startswith("image/"):
            foto_id = m["document"].get("file_id")
        if not foto_id:
            s_msg(uid, "⚠️ Lütfen bir görsel gönderin veya <b>⏭️ Görseli Atla</b> butonuna basın.")
            return True
        kayit["kargo_foto_tmp"] = foto_id
        _kargo_gonderimi_tamamla(uid, kk, kayit, db)
        return True

    # v2.67/v2.68: çekiliş sahibi bilgi görselini gönderdi -> kazananın kontrolüne sun
    # (görsel adımı için DM mesajı silinse bile sahip her an görsel gönderebilir)
    _uygun = _kargo_gorsel_kayitlari(uid)
    if _uygun:
        foto_id = None
        if m.get("photo"):
            foto_id = m["photo"][-1].get("file_id")
        elif m.get("document") and str((m.get("document") or {}).get("mime_type", "")).startswith("image/"):
            foto_id = m["document"].get("file_id")
        if not foto_id:
            s_msg(uid, "⚠️ Lütfen bir görsel (ekran görüntüsü) gönderin.")
            return True
        if len(_uygun) == 1:
            kk, kayit = _uygun[0]
            # v2.69: önce sahibe önizleme + onay, kazanana direkt gönderilmez
            _kargo_gorsel_bekle(uid, foto_id, m.get("caption") or "", kk)
            kayit["kontrol"] = "sahip_onay"
            db[kk] = kayit
            _kargo_kaydet(db)
            kargo_kontrol_onizle(uid, kk, kayit)
            return True
        # Birden fazla kazanan: görsel hangisine ait, sahibi seçer.
        _kargo_gorsel_bekle(uid, foto_id, m.get("caption") or "")
        satirlar = []
        for _kk, _v in _uygun[:8]:
            _ad = str(_v.get("kazanan_ad") or _v.get("k_id") or "")
            _ad = _ad if _ad.startswith("@") else _ad[:20]
            satirlar.append([{"text": f"🏆 {_ad}", "callback_data": f"krg:kvbir:{_kk}"}])
        s_msg(uid, "🤔 <b>Bu görsel hangi kazanana ait?</b>\nAşağıdan seç; görseli o kişiye "
                   "kontrol için göndereyim.",
              mup={"inline_keyboard": satirlar}, onizleme_kapali=True)
        return True

    # Görsel adımı kapalı (kargo verilmiş) kayıt varsa sessizce yutma, kısa bilgi ver.
    for kk, kayit in db.items():
        if not isinstance(kayit, dict) or str(kayit.get("owner")) != str(uid):
            continue
        if kayit.get("durum") == "tamam" and kayit.get("kargolandi"):
            s_msg(uid, "📦 Bu kazanana kargo verildi; ekran görüntüsüne gerek yok.")
            return True

    return False

def _kargo_takip_link_html(firma, link):
    """Takip linkini firma adına gömer (v3.02).

    Görünen metin yalnızca firma adı; tıklanınca takip linki açılır. Firma adı
    boşsa linkin kendisi görünür."""
    firma = html_t((firma or "").strip())
    link = html_t((link or "").strip())
    if not link:
        return firma
    gorunen = firma or link
    return f'<a href="{link}">{gorunen}</a>'


def _kargo_kazanan_kargo_metni(kayit):
    """Kazanana gönderilen 'Hediyeniz kargoya verildi' mesajı (v3.03)."""
    takip = _kargo_takip_link_html(kayit.get("kargo_firma", ""),
                                   kayit.get("kargo_link", ""))
    return f"📦 <b>Hediyeniz kargoya verildi.</b>\nKargo takip: {takip}"


def _kargo_gonderim_ozet_ek(kayit):
    """Sahibin kargo özet DM'inin ek satırları (v3.03: düzenlemede de kullanılır)."""
    takip = _kargo_takip_link_html(kayit.get("kargo_firma", ""),
                                   kayit.get("kargo_link", ""))
    grup_ok = bool(kayit.get("kargo_grup_ok"))
    return [
        "📨 <b>Mesaj:</b> Hediyeniz kargoya verildi.",
        f"🚚 <b>Kargo:</b> {takip}",
        f"📍 <b>İletim:</b> {_kargo_yer_metni(kayit.get('kargo_iletim_yer'))}",
        "📍 <b>Gruba bildirim:</b> " + ("✅ çekiliş mesajı yanıtlandı" if grup_ok
                                        else "⚠️ gönderilemedi (grup/çekiliş mesajı yok)"),
    ]


def _kargo_duzenleme_ok(r):
    """e_msg sonucunu değerlendirir; 'message is not modified' başarı sayılır."""
    if r and r.get("ok"):
        return True
    return "message is not modified" in str(((r or {}).get("description") or "")).lower()


def _kargo_mesaj_guncelle(kayit):
    """v3.03: Saklanan kargo mesajlarını güncel içerikle düzenler.

    Dönüş: [("kazanan", ok), ("ozet", ok)] biçiminde sonuç listesi."""
    sonuc = []
    if not kayit.get("kargolandi"):
        return sonuc
    if not (str(kayit.get("kargo_firma") or "").strip()
            and str(kayit.get("kargo_link") or "").strip()):
        return sonuc
    k_mid = int(kayit.get("kargo_kazanan_mid") or 0)
    if k_mid:
        k_chat = str(kayit.get("kargo_kazanan_chat") or kayit.get("k_id") or "")
        txt = _kargo_kazanan_kargo_metni(kayit)
        if str(kayit.get("kargo_kazanan_yer") or "dm") == "grup":
            etiket = kullanici_etiket(kayit.get("kazanan_ad"), kayit.get("k_id"))
            txt = f"{etiket}\n\n{txt}"
        r = e_msg(k_chat, k_mid, txt,
                  is_photo=(str(kayit.get("kargo_kazanan_tur") or "") == "foto"))
        sonuc.append(("kazanan", _kargo_duzenleme_ok(r)))
    o_mid = int(kayit.get("kargo_ozet_mid") or 0)
    if o_mid:
        o_chat = str(kayit.get("kargo_ozet_chat") or kayit.get("owner") or "")
        txt = _kargo_org_bilgi_metni(kayit, "Kazanana kargo mesajı gönderildi",
                                     _kargo_gonderim_ozet_ek(kayit))
        r = e_msg(o_chat, o_mid, txt, onizleme_kapali=True)
        sonuc.append(("ozet", _kargo_duzenleme_ok(r)))
    return sonuc

def _kargo_grup_kargo_duyuru(kayit, firma):
    """v2.72: kargo çıkınca kazananın katıldığı grupta çekiliş mesajını yanıtlar."""
    try:
        cid = str(kayit.get("katilim_cid") or kayit.get("cid") or "")
    except Exception:
        cid = ""
    if not cid:
        return False
    try:
        if int(cid) > 0:            # DM/özel sohbet: gruba duyuru yok
            return False
    except Exception:
        return False
    try:
        mid = int(kayit.get("katilim_mid") or 0)
    except Exception:
        mid = 0
    if not mid:
        # eski kayıt: çekiliş kaydındaki (ana sohbet) panel mesajı
        _d = c_data.get(str(kayit.get("cid"))) if isinstance(c_data, dict) else None
        if isinstance(_d, dict):
            try:
                mid = int(cekilis_mesaj_id(_d, cid) or 0)
            except Exception:
                mid = 0
    etiket = kullanici_etiket(kayit.get("kazanan_ad") or kayit.get("k_id"),
                              kayit.get("k_id"))
    txt = ("🚚 <b>Kargo bilgilendirmesi</b>\n"
           f"🏆 <b>Kazanan:</b> {etiket}\n"
           f"📦 <b>Kargo firması:</b> {html_t(firma)}\n"
           "✅ <b>Hediyeniz kargoya verilmiştir.</b>")
    r = s_msg(cid, txt, rep=mid) if mid else None
    if not (r and r.get("ok")):
        # çekiliş mesajı silinmiş olabilir: yanıtlamadan gönder
        r = s_msg(cid, txt)
    if r and r.get("ok"):
        return True
    hata_logla(f"kargo grup duyurusu gönderilemedi: {cid} (mid={mid})")
    return False


def _kargo_gonderimi_tamamla(uid, kk, kayit, db):
    firma = (kayit.pop("kargo_firma_tmp", "") or "").strip()
    link = (kayit.pop("kargo_link_tmp", "") or "").strip()
    foto = kayit.pop("kargo_foto_tmp", "") or ""
    kayit.pop("org_bek", None)
    _kargo_barkod_taslak_temizle(kayit)
    if not firma or not link:
        s_msg(uid, "⚠️ Kargo firma adı veya takip linki eksik.")
        db[kk] = kayit
        _kargo_kaydet(db)
        return
    if kayit.get("kargolandi"):
        s_msg(uid, "ℹ️ Bu mesaj zaten gönderildi; tekrar gönderilmedi.")
        db[kk] = kayit
        _kargo_kaydet(db)
        return
    kayit["kargo_firma"] = firma
    kayit["kargo_link"] = link
    kayit["kargo_foto"] = foto
    kayit["kargolandi"] = True
    kayit["kargo_ts"] = int(time.time())
    db[kk] = kayit
    _kargo_kaydet(db)
    mesaj = _kargo_kazanan_kargo_metni(kayit)
    ok, yer, k_chat, k_mid, k_tur = _kargo_kazanan_mesaj_sonuc(
        kayit, mesaj, foto=foto if foto else None)
    # v2.72: kazananın katıldığı grupta çekiliş mesajını yanıtla
    grup_ok = _kargo_grup_kargo_duyuru(kayit, firma)
    _grup_satir = ("📍 <b>Gruba bildirim:</b> " +
                   ("✅ çekiliş mesajı yanıtlandı" if grup_ok
                    else "⚠️ gönderilemedi (grup/çekiliş mesajı yok)"))
    if ok:
        # v3.03: mesaj ID'leri saklanır; ileride düzenlenebilir (✏️ butonu)
        kayit["kargo_iletim_yer"] = yer
        kayit["kargo_grup_ok"] = bool(grup_ok)
        if k_mid:
            kayit["kargo_kazanan_mid"] = int(k_mid)
            kayit["kargo_kazanan_chat"] = str(k_chat or "")
            kayit["kargo_kazanan_tur"] = k_tur or "metin"
            kayit["kargo_kazanan_yer"] = yer or "dm"
        _ok_ozet, ozet_mid = _kargo_org_bilgi_sonuc(
            kayit, "Kazanana kargo mesajı gönderildi", _kargo_gonderim_ozet_ek(kayit))
        if ozet_mid:
            kayit["kargo_ozet_mid"] = int(ozet_mid)
            kayit["kargo_ozet_chat"] = str(kayit.get("owner") or "")
        db[kk] = kayit
        _kargo_kaydet(db)
    else:
        _kargo_org_bilgi(kayit, "Kazanana kargo mesajı gönderilemedi", [
            "⚠️ DM kapalı ve grup gönderimi başarısız oldu; bilgiyi elle iletebilirsiniz.",
            _grup_satir,
        ])

def kargo_callback(cb, cid, uid):
    data = cb.get("data", "")

    def cevap(text=None, alert=False):
        threading.Thread(target=api, args=("answerCallbackQuery", {
            "callback_query_id": cb["id"], "text": text or "", "show_alert": alert})).start()

    db = _kargo_db()
    parca = data.split(":", 2)
    if len(parca) < 3:
        cevap()
        return
    aksiyon = parca[1]
    kk = parca[2]
    kayit = db.get(kk)
    if not isinstance(kayit, dict):
        cevap("⚠️ Kargo kaydı bulunamadı.", True)
        return

    # v2.85: iptal edilen çekilişin kargo kaydı üzerinde hiçbir işlem yapılamaz
    if kayit.get("durum") == "iptal" or not kargo_cekilis_gecerli_mi(kayit.get("cid")):
        if kayit.get("durum") != "iptal":
            kargo_iptal_cekilis(kayit.get("cid"), "cekilis_yok")
        cevap("🛑 Bu çekiliş iptal edildi; kargo işlemi yapılamaz.", True)
        return

    # v2.67: kargo bilgi görseli kontrolü butonları
    if aksiyon in ("kv_yok", "kv_var", "kv_gonder", "kv_bosonay", "kv_yaz",
                   "kvskip", "kvyeni", "kvbir", "kvgonder", "kvvtg", "kvgec"):
        kargo_kontrol_callback(cb, uid, kk, data, db, cevap)
        return

    # v2.99: barkod / adres onayı — kazanan butonları
    if aksiyon in ("b_ok", "b_hata", "bh_gonder", "bh_adres"):
        if str(kayit.get("k_id")) != str(uid):
            cevap("⚠️ Bu işlem size ait değil.", True)
            return
        if kayit.get("durum") == "gecersiz":
            cevap("🔄 Yeniden kura çekildi, eski kazananlar geçersizdir.", True)
            return
        _msj = cb.get("message") or {}
        _mid_k = _msj.get("message_id")
        _ch_k = str((_msj.get("chat") or {}).get("id") or cid)
        if aksiyon == "b_ok":
            if kayit.get("barkod_durum") == "onaylandi":
                cevap("✅ Zaten onayladınız.")
                return
            if kayit.get("barkod_durum") != "kazanan_bekle":
                cevap("⚠️ Bu barkod artık güncel değil.", True)
                return
            _gonderildi = bool(kayit.get("kargolandi"))
            kayit["barkod_durum"] = "onaylandi"
            kayit["barkod_durum_ts"] = int(time.time())
            kayit["barkod_onay_ts"] = int(time.time())
            kayit["barkod_sonuc"] = "sorun_yok"
            db[kk] = kayit
            _kargo_kaydet(db)
            if _mid_k:
                _kargo_barkod_duzenle(
                    _ch_k, _mid_k,
                    "✅ <b>Adresinizi onayladınız.</b>\n"
                    + ("Kargo zaten yola çıkmıştı; bilginiz olsun." if _gonderildi
                       else "Kargonuz hazırlanıyor."),
                    mup={})
            if _gonderildi:
                _kargo_org_bilgi(kayit, "Kazanan adresi onayladı", [
                    "📦 Kargo verildikten sonra geldi; yapılacak bir şey yok.",
                ], mup={"inline_keyboard": [
                    [{"text": "⬅️ Geri", "callback_data": f"krg:kpanel:{kk}"}],
                ]})
            else:
                _kargo_org_bilgi(kayit, "Kazanan adresi onayladı", [
                    "✅ Sorun bildirmedi; kargoya verebilirsin.",
                ], mup={"inline_keyboard": [
                    [{"text": "🚚 Kargoya Verildi", "callback_data": f"krg:gonder:{kk}"}],
                    [{"text": "📦 Hazırlanıyor", "callback_data": f"krg:haz:{kk}"}],
                    [{"text": "⬅️ Geri", "callback_data": f"krg:kpanel:{kk}"}],
                ]})
            cevap("Teşekkürler! ✅")
            return
        if aksiyon == "b_hata":
            if kayit.get("barkod_durum") in ("hata_adres", "hata_detay"):
                cevap("Yeni adresinizi yazın.")
                return
            if kayit.get("barkod_durum") == "onaylandi":
                cevap("✅ Adresi zaten onayladınız.", True)
                return
            if kayit.get("barkod_durum") != "kazanan_bekle":
                cevap("⚠️ Bu barkod artık güncel değil.", True)
                return
            kayit["barkod_durum"] = "hata_adres"
            kayit["barkod_durum_ts"] = int(time.time())
            for _k in ("adres_hata_yeni", "adres_hata_not", "adres_hata_foto"):
                kayit.pop(_k, None)
            db[kk] = kayit
            _kargo_kaydet(db)
            if _mid_k:
                _kargo_barkod_duzenle(
                    _ch_k, _mid_k,
                    "🏠 <b>Adres hatası bildirimi</b>\n\n"
                    "Yeni adresinizi yazın.",
                    mup={})
            cevap("Yeni adresinizi yazın.")
            return
        if aksiyon == "bh_adres":
            if kayit.get("barkod_durum") != "hata_detay":
                cevap("⚠️ Bu adım artık güncel değil.", True)
                return
            kayit["barkod_durum"] = "hata_adres"
            kayit["barkod_durum_ts"] = int(time.time())
            db[kk] = kayit
            _kargo_kaydet(db)
            s_msg(str(uid), "🏠 Yeni adresinizi yazın.")
            cevap()
            return
        # bh_gonder
        if kayit.get("barkod_durum") == "hata_gonderildi":
            cevap("✅ Bu bildirim zaten gönderildi.")
            return
        if kayit.get("barkod_durum") != "hata_detay":
            cevap("⚠️ Önce yeni adresinizi yazın.", True)
            return
        if not str(kayit.get("adres_hata_yeni") or "").strip():
            cevap("⚠️ Önce yeni adresinizi yazın.", True)
            return
        kayit["barkod_durum"] = "hata_gonderildi"
        kayit["barkod_durum_ts"] = int(time.time())
        kayit["barkod_hata_ts"] = int(time.time())
        kayit["barkod_sonuc"] = "adres_hatasi"
        db[kk] = kayit
        _kargo_kaydet(db)
        if _mid_k:
            e_msg(_ch_k, _mid_k,
                  "✅ <b>Adres hatası bildiriminiz gönderildi.</b>\n"
                  "Düzeltilmiş barkod tekrar gönderilecek.",
                  mup={})
        _kargo_barkod_hata_bildir(kk, kayit)
        cevap("Bildirildi ✅")
        return

    # v2.99: barkod / adres onayı — sahip butonları
    if aksiyon in ("barkod", "b_gonder", "b_link", "b_link_sil", "b_yeni",
                   "b_vazgec", "b_onizle"):
        if str(kayit.get("owner")) != str(uid):
            cevap("🚫 Bu işlem sadece çekilişi başlatan kişiye aittir!", True)
            return
        if kayit.get("durum") == "gecersiz":
            cevap("🔄 Yeniden kura çekildi, eski kazananlar geçersizdir.", True)
            return
        if kayit.get("kargolandi"):
            cevap("📦 Bu kişi kargolandı; barkod adımı kapandı.", True)
            return
        if not _kargo_barkod_uygun(kayit):
            cevap("⚠️ Bu kayıt için barkod gönderilemez.", True)
            return
        _msj = cb.get("message") or {}
        _mid_o = _msj.get("message_id")
        if aksiyon == "barkod":
            kayit.pop("org_bek", None)
            kayit.pop("org_bek_aralik", None)
            _kargo_barkod_taslak_temizle(kayit)
            kargo_barkod_istek(uid, kk, kayit)
            db[kk] = kayit
            _kargo_kaydet(db)
            cevap()
            return
        if aksiyon == "b_yeni":
            kayit["barkod_tmp_foto"] = ""
            kayit["barkod_tmp_cap"] = ""
            kayit["barkod_taslak"] = "foto"
            kayit["barkod_taslak_ts"] = int(time.time())
            db[kk] = kayit
            _kargo_kaydet(db)
            s_msg(str(uid), "📷 Yeni kargo barkodu görselini gönderin.\n"
                            "Görselle birlikte açıklama da yazabilirsiniz.",
                  onizleme_kapali=True)
            cevap()
            return
        if aksiyon == "b_onizle":
            if not str(kayit.get("barkod_tmp_foto") or ""):
                kargo_barkod_istek(uid, kk, kayit)
                db[kk] = kayit
                _kargo_kaydet(db)
                cevap()
                return
            kayit["barkod_taslak"] = "onay"
            db[kk] = kayit
            _kargo_kaydet(db)
            kargo_barkod_onizle(uid, kk, kayit)
            cevap()
            return
        if aksiyon == "b_link":
            if not str(kayit.get("barkod_tmp_foto") or ""):
                cevap("⚠️ Önce barkod görselini gönderin.", True)
                return
            kayit["barkod_taslak"] = "link"
            kayit["barkod_taslak_ts"] = int(time.time())
            db[kk] = kayit
            _kargo_kaydet(db)
            kargo_barkod_link_iste(uid, kk, kayit)
            cevap()
            return
        if aksiyon == "b_link_sil":
            kayit.pop("barkod_tmp_link", None)
            kayit["barkod_taslak"] = "onay"
            db[kk] = kayit
            _kargo_kaydet(db)
            kargo_barkod_onizle(uid, kk, kayit)
            cevap("Takip linki kaldırıldı.")
            return
        if aksiyon == "b_vazgec":
            _kargo_barkod_taslak_temizle(kayit)
            db[kk] = kayit
            _kargo_kaydet(db)
            if _mid_o:
                e_msg(str(uid), _mid_o, "✖️ <b>Barkod gönderimi vazgeçildi.</b>", mup={})
            cevap("Vazgeçildi.")
            return
        # b_gonder
        if not str(kayit.get("barkod_tmp_foto") or ""):
            cevap("⚠️ Önce barkod görselini gönderin.", True)
            return
        _ok = _kargo_barkod_gonder(uid, kk, kayit, db)
        if _ok:
            if _mid_o:
                e_msg(str(uid), _mid_o,
                      "✅ <b>Barkod kazanana gönderildi.</b>\n"
                      "Kazanan adresini kontrol edip yanıt verecek.",
                      mup={})
            cevap("Gönderildi ✅")
        else:
            cevap("⚠️ Kazanana ulaşamadım", True)
        return

    # kazanan aksiyonları
    if aksiyon in ("kaydet", "duzen", "notatla", "telok", "teledit"):
        if str(kayit.get("k_id")) != str(uid):
            cevap("⚠️ Bu işlem size ait değil.", True)
            return
        if kayit.get("durum") == "gecersiz":
            cevap("🔄 Yeniden kura çekildi, eski kazananlar geçersizdir.", True)
            return
        if kayit.get("durum") == "tamam" and aksiyon != "duzen":
            cevap("✅ Bilgileriniz zaten kaydedildi.")
            return
        if aksiyon == "notatla":
            kayit["not"] = kayit.get("not", "")
            kayit["adim"] = "onay"
            db[kk] = kayit
            _kargo_kaydet(db)
            _kargo_soru_gonder(uid, kayit, kk, db, ozet=True)
            cevap()
            return
        if aksiyon == "telok":
            aday = kayit.get("tel_aday") or ""
            if not aday:
                cevap("⚠️ Önce telefon numarası yazın.", True)
                return
            kayit["tel"] = aday[:40]
            kayit.pop("tel_uyari", None)
            kayit.pop("tel_aday", None)
            kayit["adim"] = "not"
            db[kk] = kayit
            _kargo_kaydet(db)
            d_msg(cid, cb.get("message", {}).get("message_id"))
            _kargo_soru_gonder(uid, kayit, kk, db)
            cevap()
            return
        if aksiyon == "teledit":
            kayit["adim"] = "tel"
            kayit.pop("tel_aday", None)
            db[kk] = kayit
            _kargo_kaydet(db)
            d_msg(cid, cb.get("message", {}).get("message_id"))
            _kargo_soru_gonder(uid, kayit, kk, db)
            cevap()
            return
        if aksiyon == "duzen":
            # düzenle menüsü
            mup = {"inline_keyboard": [
                [{"text": "👤 Ad Soyad", "callback_data": f"krg:ed:ad:{kk}"}],
                [{"text": "🏠 Adres", "callback_data": f"krg:ed:adres:{kk}"}],
                [{"text": "📞 Telefon", "callback_data": f"krg:ed:tel:{kk}"}],
                [{"text": "📝 Not", "callback_data": f"krg:ed:not:{kk}"}],
                [{"text": "⬅️ Geri", "callback_data": f"krg:ed:geri:{kk}"}],
            ]}
            e_msg(cid, cb["message"]["message_id"], "✏️ <b>Düzenlenecek alanı seçin:</b>", mup=mup)
            cevap()
            return
        if aksiyon == "kaydet":
            if not (kayit.get("ad") and kayit.get("adres") and kayit.get("tel")):
                cevap("⚠️ Eksik bilgi var.", True)
                return
            kayit["durum"] = "tamam"
            kayit["adim"] = "tamam"
            kayit["teslim_ts"] = int(time.time())
            db[kk] = kayit
            _kargo_kaydet(db)
            metin = _kargo_ozet_metni(kayit) + "\n\n✅ <b>Bilgileriniz kaydedildi.</b>\nBilgilerinizi güncellemek için ✏️ Düzenle butonunu kullanabilirsiniz."
            mup = {"inline_keyboard": [[{"text": "✏️ Düzenle", "callback_data": f"krg:duzen:{kk}"}]]}
            e_msg(cid, cb["message"]["message_id"], metin, mup=mup)
            # organizatöre bildir
            _kargo_org_bildir(kk, kayit)
            # v2.67: sahip 1 dk sonra bilgi görselini gönderebilsin (opsiyonel adım)
            if kayit.get("kontrol") in (None, "", "onaylandi"):
                kayit["kontrol"] = "planlandi"
                kayit["kontrol_ts"] = int(time.time()) + KARGO_KONTROL_GECIKME
                kayit.pop("kontrol_hatirlatildi", None)
                db[kk] = kayit
                _kargo_kaydet(db)
            cevap("Kaydedildi.")
            return

    # düzenleme alt aksiyonları (krg:ed:alan:kk)
    if aksiyon == "ed":
        if str(kayit.get("k_id")) != str(uid):
            cevap("⚠️ Bu işlem size ait değil.", True)
            return
        _p = data.split(":", 3)  # krg, ed, alan, kk
        alan = _p[2] if len(_p) > 2 else ""
        kk2 = _p[3] if len(_p) > 3 else kk
        kayit = db.get(kk2, kayit)
        kk = kk2
        if alan == "geri":
            _kargo_soru_gonder(uid, kayit, kk, db, ozet=True)
            cevap()
            return
        if alan in ("ad", "adres", "tel", "not"):
            kayit["adim"] = alan
            kayit["durum"] = "bekle" if kayit.get("durum") != "tamam" else kayit["durum"]
            # düzenleme için tekrar beklemeye al ama tamam kaydını koru; kaydet akışı tekrar tamam yapar
            if kayit.get("durum") == "tamam":
                kayit["durum"] = "bekle"
            db[kk] = kayit
            _kargo_kaydet(db)
            d_msg(cid, cb.get("message", {}).get("message_id"))
            _kargo_soru_gonder(uid, kayit, kk, db)
            cevap()
            return

    # organizatör aksiyonları
    if aksiyon in ("haz", "gonder", "hatirlat", "aralik", "fotoskip", "link_atla",
                   "aralikset", "kpanel", "mesajguncelle"):
        if str(kayit.get("owner")) != str(uid):
            cevap("🚫 Bu işlem sadece çekilişi başlatan kişiye aittir!", True)
            return
        if aksiyon == "kpanel":
            # v2.70: kargo işlemleri paneli (çekiliş detayından kalıcı erişim)
            s_msg(str(uid), _kargo_organizer_metin(kayit),
                  mup=_kargo_org_mup(kk, kayit), onizleme_kapali=True)
            cevap()
            return
        if aksiyon == "mesajguncelle":
            # v3.03: saklanan kargo mesajlarını güncel biçimle düzenle
            if not kayit.get("kargolandi"):
                cevap("ℹ️ Önce kargo bilgisi kazanana gönderilmeli.", True)
                return
            if not (kayit.get("kargo_kazanan_mid") or kayit.get("kargo_ozet_mid")):
                cevap("ℹ️ Bu kayıtta saklanmış kargo mesajı yok (eski kayıt).", True)
                return
            sonuc = _kargo_mesaj_guncelle(kayit)
            if not sonuc:
                cevap("⚠️ Mesajlar güncellenemedi (silinmiş veya 48 saatten eski olabilir).", True)
                return
            basarili = sum(1 for _ad, _ok in sonuc if _ok)
            if basarili == len(sonuc):
                cevap("✅ Kargo mesajları güncellendi.")
            elif basarili:
                cevap("⚠️ Bazı mesajlar güncellenemedi (silinmiş veya 48 saatten eski olabilir).", True)
            else:
                cevap("⚠️ Mesajlar güncellenemedi (silinmiş veya 48 saatten eski olabilir).", True)
            return
        # v2.70: sahip onay/görsel beklemeden kargo adımına geçtiyse bunu kaydet
        if aksiyon in ("haz", "gonder"):
            _kargo_onay_gec(kayit)
        if aksiyon == "haz":
            if kayit.get("hazirlandi"):
                cevap("ℹ️ Bu mesaj zaten gönderildi; tekrar gönderilmedi.", True)
                return
            kayit["hazirlandi"] = True
            db[kk] = kayit
            _kargo_kaydet(db)
            ok, yer = _kargo_kazanan_mesaj(kayit, "📦 <b>Hediyeniz kargoya verilmek üzere hazırlanıyor.</b>")
            if ok:
                _kargo_org_bilgi(kayit, "Kazanana kargo mesajı gönderildi", [
                    "📨 <b>Mesaj:</b> Hediyeniz kargoya verilmek üzere hazırlanıyor.",
                    f"📍 <b>İletim:</b> {_kargo_yer_metni(yer)}",
                ])
            else:
                _kargo_org_bilgi(kayit, "Kazanana mesaj gönderilemedi", [
                    "⚠️ DM kapalı ve grup gönderimi başarısız oldu; bilgiyi elle iletebilirsiniz.",
                ])
            cevap("✅ Bilgi kazanan kişiye iletildi." if ok else "⚠️ Kazanana mesaj iletilemedi.")
            return
        if aksiyon == "gonder":
            if kayit.get("kargolandi"):
                cevap("ℹ️ Bu mesaj zaten gönderildi; tekrar gönderilmedi.", True)
                return
            kayit["org_bek"] = "firma"
            kayit.pop("kargo_firma_tmp", None)
            kayit.pop("kargo_link_tmp", None)
            kayit.pop("kargo_foto_tmp", None)
            _kargo_barkod_taslak_temizle(kayit)
            db[kk] = kayit
            _kargo_kaydet(db)
            s_msg(uid, "✍️ <b>Kargo firma adını yazın</b>\nÖrnek: <code>HepsiJet</code>")
            cevap()
            return
        if aksiyon == "fotoskip":
            _kargo_gonderimi_tamamla(uid, kk, kayit, db)
            cevap()
            return
        if aksiyon == "link_atla":
            if not str(kayit.get("kargo_link_tmp") or "").strip():
                cevap("⚠️ Önce takip linkini yazın.", True)
                return
            _kargo_foto_adimi_gonder(uid, kk, kayit, db)
            cevap()
            return
        if aksiyon == "hatirlat":
            simdi = int(time.time())
            if simdi - int(kayit.get("manuel_hatirlatma_ts", 0)) < KARGO_MANUEL_ARALIK:
                cevap("⏳ Manuel hatırlatma için 60 dakika dolmadı.", True)
                return
            if kayit.get("durum") == "tamam":
                cevap("✅ Kazanan bilgilerini zaten gönderdi.")
                return
            ok, yer = _kargo_hatirlatma_gonder(kk, kayit, manuel=True)
            kayit["manuel_hatirlatma_ts"] = simdi
            # v2.87: başarısız deneme de kaydedilir (detay panelinde durum gösterilir)
            kayit["son_hatirlatma_ts"] = simdi
            kayit["son_hatirlatma_ok"] = bool(ok)
            kayit["son_hatirlatma_yer"] = yer
            kayit["son_hatirlatma_manuel"] = True
            if ok:
                kayit["hatirlatma_sayisi"] = int(kayit.get("hatirlatma_sayisi", 0)) + 1
                kayit["son_hatirlatma"] = simdi
            db[kk] = kayit
            _kargo_kaydet(db)
            cevap("🔔 Hatırlatma gönderildi." if ok else "⚠️ Hatırlatma gönderilemedi.")
            return
        if aksiyon == "aralik":
            kayit["org_bek_aralik"] = True
            db[kk] = kayit
            _kargo_kaydet(db)
            secenekler = [(1800,"30 dakika"),(3600,"1 saat"),(7200,"2 saat"),(21600,"6 saat"),(43200,"12 saat"),(86400,"24 saat")]
            butonlar = [[{"text": ad, "callback_data": f"krg:aralikset:{sn}:{kk}"}] for sn, ad in secenekler]
            butonlar.append([{"text": "✍️ Özel", "callback_data": f"krg:aralikozel:{kk}"}])
            s_msg(uid, "⏱ <b>Hatırlatma aralığı</b>\nKazanan hiç yanıt vermezse bu aralıkla hatırlatılır.", mup={"inline_keyboard": butonlar})
            cevap()
            return
        if aksiyon == "aralikset":
            # format krg:aralikset:<sn>:<kk>
            _p = data.split(":", 3)
            try:
                sn = int(_p[2])
            except Exception:
                sn = KARGO_HATIRLATMA_VARSAYILAN
            kk2 = _p[3] if len(_p) > 3 else kk
            kayit = db.get(kk2, kayit)
            kayit["hatirlatma_aralik"] = max(300, sn)
            kayit.pop("org_bek_aralik", None)
            db[kk2] = kayit
            _kargo_kaydet(db)
            cevap("⏱ Hatırlatma aralığı ayarlandı.")
            return
        if aksiyon == "aralikozel":
            kayit["org_bek"] = "aralik"
            db[kk] = kayit
            _kargo_kaydet(db)
            s_msg(uid, "⏱ <b>Özel hatırlatma aralığı</b>\nDakika cinsinden yazın (en az 5).")
            cevap()
            return

    cevap()

def _kargo_org_bildir(kk, kayit):
    owner = str(kayit.get("owner", ""))
    if not owner:
        return
    metin = _kargo_organizer_metin(kayit)
    mup = _kargo_org_mup(kk, kayit)
    s_msg(owner, metin, mup=mup)

def _kargo_hatirlatma_gonder(kk, kayit, manuel=False):
    """Kazanana hatırlatma gönderir. Dönüş (ok, yer)."""
    token = kayit.get("token")
    link = _kargo_deeplink(token) if token else None
    sayi = int(kayit.get("hatirlatma_sayisi", 0)) + 1
    txt_dm = ("📦 Kargo bilgilerinizi hâlâ bekliyoruz.\n"
              "Bilgilerinizi bota özelden iletebilirsiniz.")
    mup_dm = {"inline_keyboard": [[{"text": "📨 Bilgilerimi Gönder", "url": link}]]} if link else None
    dm_ok = _kargo_mesaj_gonder(kayit.get("k_id"), txt_dm, mup=mup_dm)
    grup_ok = False
    # 2. hatırlatma: hem DM hem grup. DM başarısızsa da grup.
    grup_gerekli = (sayi == 2) or (not dm_ok)
    if grup_gerekli:
        gcid = str(kayit.get("cid"))
        if gcid and str(gcid).lstrip('-').isdigit() and int(gcid) < 0:
            gtxt = (f"{kullanici_etiket(kayit.get('kazanan_ad'), kayit.get('k_id'))}\n\n"
                    "📦 Kargo bilgilerinizi hâlâ bekliyoruz. Bilgilerinizi bota özelden iletebilirsiniz.")
            gmup = {"inline_keyboard": [[{"text": "📨 Bilgilerimi Gönder", "url": link}]]} if link else None
            r = s_msg(gcid, gtxt, mup=gmup)
            grup_ok = bool(r and r.get("ok"))
    return (dm_ok or grup_ok), ("dm+grup" if dm_ok and grup_ok else ("dm" if dm_ok else ("grup" if grup_ok else None)))

def kargo_hatirlatma_kontrol():
    """Zamanı gelen kargo hatırlatmalarını gönderir (main loop)."""
    db = kargo_cekilis_iptal_tara()
    simdi = int(time.time())
    deg = False
    for kk, kayit in list(db.items()):
        if not isinstance(kayit, dict):
            continue
        if kayit.get("durum") != "bekle":
            continue
        # cevap verilmişse (adım ilerlemiş ve en az ad girilmiş) hatırlatma yapma? Hayır: "cevap gelince durur" -> herhangi bir cevap.
        if kayit.get("ad") or kayit.get("adres") or kayit.get("tel") or kayit.get("not"):
            # kullanıcı sürece başlamış/yanıtlamış; tamam değilse yine de rahatsız etmeyelim
            continue
        aralik = max(300, int(kayit.get("hatirlatma_aralik") or KARGO_HATIRLATMA_VARSAYILAN))
        son = max(int(kayit.get("son_hatirlatma") or 0),
                  int(kayit.get("son_hatirlatma_ts") or 0))
        baz = int(kayit.get("olusturma_ts") or simdi)
        referans = son if son > 0 else baz
        if simdi - referans < aralik:
            continue
        ok, yer = _kargo_hatirlatma_gonder(kk, kayit, manuel=False)
        kayit["son_hatirlatma_ts"] = simdi
        kayit["son_hatirlatma_ok"] = bool(ok)
        kayit["son_hatirlatma_yer"] = yer
        kayit["son_hatirlatma_manuel"] = False
        if ok:
            kayit["hatirlatma_sayisi"] = int(kayit.get("hatirlatma_sayisi", 0)) + 1
            kayit["son_hatirlatma"] = simdi
        db[kk] = kayit
        deg = True
    if deg:
        _kargo_kaydet(db)

def kargo_teslim_et(cid, sid, cevap_mid=None, kanit_link=None):
    """Çekilişi 'kargo teslim edildi' olarak işaretler, aktif listeden düşürür
    ve çekiliş sahibine linkli özet DM'i gönderir.

    v2.80: teslimin kanıtı zorunludur. Grupta yanıtlanan mesaj (cevap_mid)
    veya DM'de gönderilen mesaj bağlantısı (kanit_link) kaydedilir."""
    sonuclar_db = v_yukle(SONUC_FILE)
    if cid not in sonuclar_db:
        return False, "⚠️ Bu grupta sonuçlanmış çekiliş kaydı bulunamadı.", False

    kayit = sonuclar_db[cid]
    owner = str(kayit.get("owner", ""))
    if not owner or str(sid) != owner:
        return False, "🚫 <b>Bu işlemi sadece çekilişi başlatan kişi yapabilir!</b>", False

    if kayit.get("kargo_teslim") or kayit.get("arsiv"):
        return False, "📦 Bu çekiliş için kargo teslimi zaten işaretlenmiş.", False

    # v2.81: yalnızca onay bekleyen ASIL kazanan teslimi engeller. Yedek
    # (rezerv) kazanan ve "tamamlandı" işareti teslim için şart değildir;
    # onaylanmış kazanan varsa teslim kaydedilebilir.
    if kayit.get("asil"):
        kalan = len(kayit.get("asil", []))
        return False, f"⚠️ Önce tüm kazananları onaylamalısınız. Onay bekleyen: {kalan}", False

    onayli = [str(x) for x in kayit.get("onaylanan_idler", [])]
    if not onayli:
        # Eski sürümden kalan kayıtlarda sadece isim listesi bulunur.
        onayli = [str(x) for x in kayit.get("onaylananlar", [])]
    if not onayli:
        return False, "⚠️ Onaylanmış kazanan bulunmuyor.", False

    kargo_link = str(kanit_link or "").strip()
    if not kargo_link and cevap_mid:
        kargo_link = mesaj_linki(cid, cevap_mid) or ""
    kargo_link, kanit_chat, kanit_mid = kargo_kanit_coz(kargo_link)
    if not kargo_link:
        return False, ("⚠️ <b>Kargo teslimi için kanıt mesajı gerekli.</b>\n\n"
                       "Grupta teslimi kanıtlayan mesaja <b>yanıt</b> olarak "
                       "<code>/kargoteslim</code> yazın veya DM'de mesaj "
                       "bağlantısını gönderin."), False
    cekilis_link = mesaj_linki(cid, kayit.get("msg_id"))
    ad = cekilis_adi_al(kayit, cid)
    kazanan_sayisi = len(set(onayli))
    katilimci = len(kayit.get("havuz") or [])
    simdi = datetime.now()

    ad_html = f'<a href="{cekilis_link}">{html_t(ad)}</a>' if cekilis_link else f"<b>{html_t(ad)}</b>"
    satirlar = [
        "📦 <b>KARGO TESLİM ÖZETİ</b>",
        "━━━━━━━━━━━━━━━━",
        f"🎁 <b>Çekiliş:</b> {ad_html}",
        f"🏆 <b>Kazanan:</b> {kazanan_sayisi} kişi",
    ]
    if katilimci:
        satirlar.append(f"👥 <b>Katılımcı:</b> {katilimci} kişi")
    _sp = " ".join(str(kayit.get("sponsor") or "").split())
    if _sp:
        satirlar.append(f"🤝 <b>Sponsor:</b> {html_t(_sp)}")
    satirlar += [
        "━━━━━━━━━━━━━━━━",
    ]
    if cekilis_link:
        satirlar.append(f'🎟 <b>Çekiliş mesajı:</b> <a href="{html_ozellik(cekilis_link)}">Mesaja git</a>')
    else:
        satirlar.append("🎟 <b>Çekiliş mesajı:</b> <i>bağlantı alınamadı</i>")
    satirlar.append(f'📦 <b>Kargo teslim kanıtı:</b> '
                    f'<a href="{html_ozellik(kargo_link)}">Mesaja git</a>')
    satirlar.append(f"🕒 <b>Teslim:</b> {simdi.strftime('%d.%m.%Y %H:%M')}")
    ozet = "\n".join(satirlar)

    kayit["kargo_teslim"] = True
    kayit["arsiv"] = True
    kayit["kargo_zaman"] = int(time.time())
    kayit["kargo_msg_id"] = cevap_mid or kanit_mid or 0
    kayit["kargo_link"] = kargo_link
    kayit["kargo_kanit_chat"] = kanit_chat or ""
    kayit["kargo_kanit_mid"] = kanit_mid or 0
    sonuclar_db[cid] = kayit
    v_kaydet(SONUC_FILE, sonuclar_db)
    # v2.32: teslim sonrası kargo bilgi kayıtlarını sil
    try:
        kargo_sil_cekilis(cid)
    except Exception as _ke:
        hata_logla(f"kargo_sil_cekilis hata: {_ke}")

    dm_r = s_msg(owner, ozet, onizleme_kapali=True)
    dm_ok = bool(dm_r and dm_r.get("ok"))
    return True, "✅ <b>Kargo teslim kaydedildi.</b>", dm_ok

def kura_kademesi(kategori, eski, birincil_mi, cevap_var, cevapsiz_once, gec_katilim):
    """Kura kademe anahtarı (v2.74).

    'Sonradan gelenler katılsın mı?' sorusuna **Hayır** denmişse liste sırası
    her şeyden öncedir: 0 = çekiliş anında grupta olanlar, 1 = cevapsızlar,
    2 = sonradan gelenler, 3 = daha önce kazananlar. **Evet** ise kategori
    ayrımı yapılmaz; sonradan gelenler normal katılımcılarla aynı havuzda
    karışık çekilir (mevcut davranış)."""
    if eski:
        return (3, 0 if birincil_mi else (1 if cevap_var else 2), kategori)
    alt = 0 if birincil_mi else (1 if cevap_var else 2)
    if not gec_katilim:
        return (kategori, alt, 0)
    if birincil_mi:
        return (0, 0, kategori)
    if cevap_var:
        return ((2 if cevapsiz_once else 1), 0, kategori)
    return ((1 if cevapsiz_once else 2), 0, kategori)

def yeniden_kura_calistir(cid):
    sonuclar_db = v_yukle(SONUC_FILE)
    if cid not in sonuclar_db:
        return False, "⚠️ Bu grupta sonuçlanmış çekiliş kaydı bulunamadı."
    d = sonuclar_db[cid]
    if d.get("kargo_teslim") or d.get("arsiv"):
        return False, "📦 Kargo teslim edildiği için bu çekilişte yeniden kura çekilemez."
    havuz = d.get("havuz")
    if not havuz:
        return False, "⚠️ Bu çekiliş için katılımcı kaydı yok, yeniden kura çekilemez."

    bekle = kura_bekleme_suresi(d)
    if bekle > 0:
        return False, f"⏳ Yeniden kura için {bekle} saniye beklemelisiniz."

    owner_id = str(d.get("owner", ""))
    w_cnt = int(d["w"]) if d.get("w") is not None else 1
    b_cnt = int(d["b"]) if d.get("b") is not None else 0

    # 1) Onaylanmış kazananların kazanan listesi kayıtlarını geri al.
    #    Bu çekilişten ÖNCE de kazanmış olanlara dokunulmaz.
    onayli_idler = [str(x) for x in d.get("onaylanan_idler", [])]
    eski_idler = {str(h.get("id")) for h in havuz if h.get("eski")}
    yeni_k_db = v_yukle(WIN_FILE)
    if not isinstance(yeni_k_db, dict):
        yeni_k_db = {}
    if owner_id and isinstance(yeni_k_db.get(owner_id), dict):
        for kid in onayli_idler:
            if kid not in eski_idler:
                yeni_k_db[owner_id].pop(kid, None)
        v_kaydet(WIN_FILE, yeni_k_db)
    k_db.clear()
    k_db.update(yeni_k_db)
    # v2.32: yeniden kurada eski kazananların kargo haklarını geçersiz yap.
    try:
        kargo_gecersiz_yap_eski(cid, onayli_idler, "asil")
        kargo_gecersiz_yap_eski(cid, onayli_idler, "yedek")
    except Exception as _ke:
        hata_logla(f"kargo_gecersiz_yap_eski hata: {_ke}")

    # 2) Eski kısa duyuruları ve eski sonuç mesajlarını tüm gruplardan sil
    cidler = cekilis_cidleri(d, cid)
    _duyurular = d.get("duyuru_msg_ids") or {}
    if isinstance(_duyurular, list):
        _duyurular = {str(cid): list(_duyurular)}
    for ch, mids in _duyurular.items():
        for duyuru_mid in (mids or []):
            d_msg(ch, duyuru_mid)
    _res_msgs = d.get("result_msgs") or {}
    for ch in cidler:
        _rm = _res_msgs.get(ch) or (d.get("result_msg_id") if ch == str(cid) else None)
        if _rm:
            d_msg(ch, _rm)

    # 3) Aynı havuzdan yeniden çek.
    #    Katılım sorusu varsa önce birincil seçeneği işaretleyenler denenir.
    sahip_liste = k_db.get(owner_id) if isinstance(k_db.get(owner_id), dict) else {}
    birincil_id = d.get("birincil_id") or (d.get("soru") or {}).get("birincil")
    cevapsiz_once = bool(d.get("cevapsiz_once"))
    gec_katilim = d.get("gec_katilim")
    gec_katilim = True if gec_katilim is None else bool(gec_katilim)
    gruplar = {}
    for h in havuz:
        hid = str(h.get("id"))
        kisi = (hid, h.get("ad", hid))
        birincil_mi = bool(birincil_id and (h.get("birincil") or h.get("cevap") == birincil_id))
        cevap_var = bool(h.get("cevap"))
        # v2.74: "Hayır"da liste sırası korunur (sonradan gelenler en sonda).
        if gec_katilim:
            kategori = 0
        elif h.get("sonradan"):
            kategori = 2
        elif h.get("cevapsiz"):
            kategori = 1
        else:
            kategori = 0
        eski_mi = hid in sahip_liste or bool(h.get("eski"))
        anahtar = kura_kademesi(kategori, eski_mi, birincil_mi, cevap_var,
                                cevapsiz_once, gec_katilim)
        gruplar.setdefault(anahtar, []).append(kisi)
    for anahtar in gruplar:
        random.shuffle(gruplar[anahtar])
    kombine = []
    for anahtar in sorted(gruplar.keys()):
        kombine.extend(gruplar[anahtar])
    asil = kombine[:w_cnt]
    yedek = kombine[w_cnt:w_cnt + b_cnt]

    result_msgs = {}
    for ch in cidler:
        _rep = cekilis_mesaj_id(d, ch) or (d.get("msg_id") if ch == str(cid) else 0)
        _rm = sonuc_mesaji_gonder(ch, asil, yedek, len(havuz), _rep,
                                  sponsor=d.get("sponsor", ""),
                                  buton=(ch == str(cid)))
        if _rm:
            result_msgs[ch] = _rm
    res_mid = result_msgs.get(str(cid))

    # 4) Kaydı güncelle
    d["asil"] = asil
    d["yedek"] = yedek
    d["onaylananlar"] = []
    d["onaylanan_idler"] = []
    d.pop("kargo_bekleyen", None)
    d["duyuru_msg_ids"] = {}
    d["result_msgs"] = result_msgs
    d["result_msg_id"] = res_mid
    d["tamamlandi"] = False
    d["son_kura"] = time.time()
    d["kura_sayisi"] = int(d.get("kura_sayisi", 0)) + 1
    sonuclar_db[cid] = d
    v_kaydet(SONUC_FILE, sonuclar_db)

    # Yeniden kurada da sahibe DM paneli gönderilir (onay/tamamla butonları).
    threading.Thread(target=sahibe_sonuc_bildir, args=(cid,)).start()

    # 5) İlk çekiliş mesajı silinmez; "sonuçlandı" olarak güncellenir
    soz_txt = soz_satiri(d)
    base_txt = d.get("org_txt") if d.get("org_txt") else "🎟️ <b>ÇEKİLİŞ PANELİ</b>"
    # v2.73: yeniden kurada da kazananlar ana mesajda etiketlenir.
    _kaz = [f"🏆 <b>Kazanan:</b> {kullanici_etiket(_ad, _kid)}" for _kid, _ad in asil]
    _kaz += [f"🎖 <b>Yedek:</b> {kullanici_etiket(_ad, _kid)}" for _kid, _ad in yedek]
    kazananlar_txt = ("\n\n" + "\n".join(_kaz)) if _kaz else ""
    panelleri_sonlandir(d, f"{base_txt}\n\n🎉 <b>Bu çekiliş sonuçlandı.</b>"
                            f"{kazananlar_txt}{sponsor_satiri(d)}{soz_txt}", cid)

    return True, f"✅ Yeniden kura çekildi ({d['kura_sayisi']}. kez). Yeni sonuç mesajı gönderildi."

def sponsor_satiri(kayit, girinti=""):
    """Sponsor bilgisini mesaj satırına çevirir. Boşsa hiçbir şey eklemez.
    Sponsor serbest metindir; linklenmez, sadece yazılır."""
    sponsor = " ".join(str((kayit or {}).get("sponsor") or "").split())
    if not sponsor:
        return ""
    return f"\n{girinti}🤝 <b>Sponsor:</b> {html_t(sponsor)}"

def metin_hazirla(d):
    k = len(d.get("users", {})) + len(d.get("yeni_users", {})) + len(d.get("eski_users", {}))
    zaman_txt = ""
    if d.get("end", 0) > 0:
        kalan = int(d["end"] - time.time())
        if kalan > 86400:
            bitis_dt = datetime.fromtimestamp(d["end"]).strftime("%d.%m.%Y %H:%M")
            zaman_txt = f"\n📅 <b>Bitiş Zamanı:</b> {bitis_dt}"
        elif kalan > 0:
            saat, kalan_sn = divmod(kalan, 3600)
            dk, sn = divmod(kalan_sn, 60)
            if saat > 0:
                zaman_txt = f"\n⏳ <b>Kalan Süre:</b> {saat} saat {dk} dk {sn} sn"
            else:
                zaman_txt = f"\n⏳ <b>Kalan Süre:</b> {dk:02d}:{sn:02d}"
        else:
            zaman_txt = f"\n⌛ <b>Süre Doldu!</b>"

    limit_txt = ""
    if d.get("limit", 0) > 0:
        hedef = int(d["limit"])
        limit_txt = f"\n🎯 <b>Katılım Hedefi:</b> {k}/{hedef} kişi"

    sure_txt = zaman_txt + limit_txt
    # Katılım sorusu, katılım şartı gibi gruptaki panel metninde yazılmaz;
    # soru yalnızca katılımcıya DM'den (DM kapalıysa grupta geçici) sorulur.
    soz_txt = soz_satiri(d)
    # Katılım hedefi varsa hedef satırı sayıyı zaten gösteriyor; ayrıca katılımcı
    # satırı yazılmaz. Hedef yoksa katılımcı sayısı gösterilir.
    katilimci_satiri = ("" if d.get("limit", 0) > 0
                        else f"👥 <b>Katılımcı:</b> {k} kişi\n")
    alt_kisim = (f"━━━━━━━━━━━━━━━━━\n"
                 f"👤 <b>Düzenleyen:</b> {d.get('own_name', 'Yönetici')}{sponsor_satiri(d)}\n"
                 f"{katilimci_satiri}"
                 f"🏆 <b>Asıl:</b> {d.get('w', 1)} | 🎖 <b>Yedek:</b> {d.get('b', 0)}"
                 f"{sure_txt}\n"
                 f"━━━━━━━━━━━━━━━━━{soz_txt}")
    return f"{d.get('org_txt', '')}\n{alt_kisim}" if d.get("org_txt") else f"🎟️ <b>ÇEKİLİŞ BAŞLADI!</b>\n{alt_kisim}"

def cekilis_parametreleri_ayristir(args, w, b, simdi):
    """'/cekilis' sonrası parametreleri (asıl/yedek hariç) çözer.
    Süre zorunlu; katılım limiti isteğe bağlıdır ve süreyle birlikte kullanılabilir.
    Dönüş: (bitis, limit, hata_mesaji)"""
    if not args:
        return 0, 0, ("⚠️ <b>Süre girmelisiniz!</b>\n\n"
                      "⏱ Süre: <code>/cekilis 1 1 30</code> (30 dk)\n"
                      "🕘 Saat: <code>/cekilis 1 1 21:30</code>\n"
                      "📅 Tarih: <code>/cekilis 1 1 25.05.2026 14:00</code>\n"
                      "🎯 Limit (isteğe bağlı): <code>/cekilis 1 1 30 limit:100</code>")

    limit = 0
    kalan = list(args)
    limit_yerleri = [i for i, t in enumerate(kalan) if t.lower().startswith("limit:")]
    if len(limit_yerleri) > 1:
        return 0, 0, "⚠️ Sadece bir katılım limiti girebilirsiniz."
    if limit_yerleri:
        i = limit_yerleri[0]
        if i != len(kalan) - 1:
            return 0, 0, "⚠️ <b>Katılım limiti en sonda olmalı.</b>\nÖrnek: <code>/cekilis 1 1 30 limit:100</code>"
        tok = kalan.pop(i)
        try:
            limit = int(tok.split(":", 1)[1])
        except Exception:
            limit = 0
        if limit <= 0:
            return 0, 0, "⚠️ <b>Geçersiz katılım limiti!</b>\nÖrnek: <code>/cekilis 1 1 30 limit:100</code>"
        if limit < (w + b):
            return 0, 0, f"⚠️ <b>Katılım limiti çok düşük!</b>\nEn az asıl + yedek sayısı kadar olmalı (en az {w + b})."

    if not kalan:
        return 0, 0, ("⚠️ <b>Süre zorunludur!</b> Katılım limiti tek başına kullanılamaz.\n"
                      "Örnek: <code>/cekilis 1 1 30 limit:100</code>")

    bitis = 0
    try:
        if len(kalan) == 1:
            s_param = kalan[0]
            if ":" in s_param:
                simdi_dt = datetime.fromtimestamp(simdi)
                h_saat = datetime.strptime(s_param, "%H:%M")
                hedef_dt = simdi_dt.replace(hour=h_saat.hour, minute=h_saat.minute, second=0, microsecond=0)
                bitis = hedef_dt.timestamp()
                if bitis <= simdi:
                    bitis += 86400
            else:
                bitis = simdi + int(s_param) * 60
        elif len(kalan) == 2:
            d_str = f"{kalan[0]} {kalan[1]}"
            hedef_dt = datetime.strptime(d_str, "%d.%m.%Y %H:%M")
            bitis = hedef_dt.timestamp()
        else:
            return 0, 0, "⚠️ <b>Fazla parametre girdiniz!</b>\nKullanım: <code>/cekilis asıl yedek süre [limit:100]</code>"
    except Exception:
        return 0, 0, ("⚠️ <b>Geçersiz süre formatı!</b>\n"
                      "Kullanım: <code>5</code> (dk) veya <code>21:30</code> veya "
                      "<code>25.05.2026 14:00</code> (limit isteğe bağlı: <code>30 limit:100</code>)")

    if bitis <= simdi:
        return 0, 0, "⚠️ <b>Bitiş zamanı geçmişte olamaz!</b> Lütfen ileri bir süre girin."
    return bitis, limit, None

def bitir(cid, d):
    # Çoklu grupta ana kayıt üzerinden işlem yapılır.
    _bul_cid, _bul_d = cekilis_bul(cid)
    if _bul_d:
        cid, d = _bul_cid, _bul_d
    else:
        cid, d = cekilis_ana(cid, d)
    if not d:
        return
    # Aynı anda hem süre dolumu hem "Bitir" butonu tetiklenirse sonuç iki kez
    # gönderilmesin: kayıt zaten sonlandırılmışsa tekrar işlem yapılmaz (v2.64).
    if d.get("bitti"):
        return
    # Bu kayıt sonlandırılıyor. Aktif listesinde görünmemesi için hemen
    # işaretlenir; ana döngü zaten kaydı bitir() dönüşünde silecek.
    d["bitti"] = True
    try:
        soru_bildirimlerini_temizle(cid, d)
    except Exception:
        pass
    try:
        sart_bildirimlerini_temizle(cid, d)
    except Exception:
        pass

    liste1 = list(d.get("users", {}).items())
    liste2 = list(d.get("yeni_users", {}).items())
    liste3 = list(d.get("eski_users", {}).items())

    _kayitli_idler = {str(x) for x in list(d.get("users", {})) +
                      list(d.get("yeni_users", {})) + list(d.get("eski_users", {}))}
    _cevapsiz_ek = {str(k): v for k, v in (d.get("cevapsizlar") or {}).items()
                    if str(k) not in _kayitli_idler}

    toplam_katilimci = len(liste1) + len(liste2) + len(liste3) + len(_cevapsiz_ek)

    cidler = cekilis_cidleri(d, cid)
    if str(cid) not in cidler:
        cidler.insert(0, str(cid))
    soz_txt = soz_satiri(d)

    if toplam_katilimci == 0:
        for ch in cidler:
            mid = cekilis_mesaj_id(d, ch) or (d.get("msg_id") if ch == str(cid) else 0)
            r_sec = s_msg(ch, "❌ <b>Hiç katılımcı olmadığı için çekiliş iptal edildi. Mesajlar temizleniyor...</b>", rep=mid)
            if r_sec and r_sec.get("ok"):
                threading.Thread(target=gecikmeli_sil, args=(ch, r_sec["result"]["message_id"], 15)).start()

            son_metin = (f"{d.get('org_txt', '')}\n\n🛑 <b>İptal Edildi (Katılımcı Yok). Birazdan silinecek...</b>"
                         if d.get("org_txt") else
                         "🛑 <b>İptal Edildi. Birazdan silinecek...</b>")
            son_metin += sponsor_satiri(d) + soz_txt
            if mid:
                e_msg(ch, mid, son_metin, mup={}, is_photo=d.get("is_photo", False))
                threading.Thread(target=gecikmeli_sil, args=(ch, mid, 15)).start()
    else:
        # Kura kademeleri (kura_kademesi()):
        #  0) Birincil cevabı veren, daha önce kazanmamış
        #  1-2) Diğer cevap verenler ve cevapsızlar (sırasını düzenleyici seçer)
        #  3) Daha önce kazanmış olanlar (her zaman en sonda)
        # v2.74: "Sonradan gelenler katılsın mı?" = Hayır ise liste sırası üstündür
        # (çekiliş anındakiler → cevapsızlar → sonradan gelenler → eski kazananlar);
        # Evet ise sonradan gelenler normal üyelerle aynı havuzda karışır.
        soru = d.get("soru") or {}
        birincil_id = soru.get("birincil")
        cevaplar = d.get("cevaplar") or {}
        cevapsiz_once = bool(d.get("cevapsiz_once"))
        gec_katilim = d.get("gec_katilim")
        gec_katilim = True if gec_katilim is None else bool(gec_katilim)
        # "Hayır"da liste sırası: users(0) → cevapsızlar(1) → yeni_users(2).
        k_sonradan = 0 if gec_katilim else 2
        k_eski = 9

        kayitlar = ([(u, a, 0, False) for u, a in liste1] +
                    [(u, a, k_sonradan, False) for u, a in liste2] +
                    [(u, a, k_eski, True) for u, a in liste3])

        # Soruya hiç yanıt vermeyenler ayrı listede tutulur; kura havuzuna
        # burada eklenir ki şansları kaybolmasın.
        kayitli_idler = {str(u) for u, _a, _k, _e in kayitlar}
        owner_id = str(d.get("owner", ""))
        owner_kazananlar = k_db.get(owner_id) if isinstance(k_db.get(owner_id), dict) else {}
        yeni_katilanlar = {str(x) for x in d.get("yeni_katilanlar", [])}
        for c_uid, c_ad in _cevapsiz_ek.items():
            c_uid = str(c_uid)
            if c_uid in kayitli_idler:
                continue
            _yeni = c_uid in yeni_katilanlar
            k_c = 0 if gec_katilim else (2 if _yeni else 1)
            kayitlar.append((c_uid, c_ad, k_c, c_uid in owner_kazananlar))
            kayitli_idler.add(c_uid)

        def kura_anahtari(u, kategori, eski):
            return kura_kademesi(kategori, eski,
                                 bool(birincil_id and cevaplar.get(u) == birincil_id),
                                 u in cevaplar, cevapsiz_once, gec_katilim)

        gruplar = {}
        for u, a, kategori, eski in kayitlar:
            gruplar.setdefault(kura_anahtari(u, kategori, eski), []).append((u, a, eski))
        for anahtar in gruplar:
            random.shuffle(gruplar[anahtar])
        kombine = []
        for anahtar in sorted(gruplar.keys()):
            kombine.extend(gruplar[anahtar])

        w_cnt = d.get('w', 1)
        b_cnt = d.get('b', 0)
        asil = [(u, a) for u, a, _ in kombine[:w_cnt]]
        yedek = [(u, a) for u, a, _ in kombine[w_cnt:w_cnt + b_cnt]]

        _yeni_ids = ({str(x) for x in d.get("yeni_users", {})} |
                     {str(x) for x in d.get("yeni_katilanlar", [])})
        havuz = [{"id": str(u), "ad": a, "eski": eski,
                  "kategori": kategori,
                  "sonradan": str(u) in _yeni_ids,
                  "birincil": bool(birincil_id and cevaplar.get(u) == birincil_id),
                  "cevap": cevaplar.get(u, ""),
                  "cevapsiz": bool(u not in cevaplar)}
                 for u, a, kategori, eski in kayitlar]

        # Sonuç her sohbete ayrı gönderilir; onay butonları yalnızca ana sohbette olur.
        result_msgs = {}
        for ch in cidler:
            _rep = cekilis_mesaj_id(d, ch) or (d.get("msg_id") if ch == str(cid) else 0)
            _rm = sonuc_mesaji_gonder(ch, asil, yedek, toplam_katilimci, _rep,
                                      sponsor=d.get("sponsor", ""),
                                      buton=(ch == str(cid)))
            if _rm:
                result_msgs[ch] = _rm
        res_mid = result_msgs.get(str(cid))

        sonuclar_db = v_yukle(SONUC_FILE)
        sonuclar_db[cid] = {
            "owner": d.get("owner"),
            "asil": asil,
            "yedek": yedek,
            "w": w_cnt,
            "b": b_cnt,
            # v2.76: hatırlatma saati için çekilişin başlangıç zamanı
            "baslangic": int(d.get("baslangic") or 0),
            "havuz": havuz,
            "msg_id": d.get("msg_id", 0),
            "ana": cid,
            "cids": list(cidler),
            "org_txt": d.get("org_txt", ""),
            "is_photo": d.get("is_photo", False),
            "soz": soz_guvenli(d.get("soz")),
            "sponsor": d.get("sponsor", ""),
            "sartlar": d.get("sartlar") or [],
            "kargo": bool(d.get("kargo")),
            "soru": soru,
            "cevaplar": cevaplar,
            "birincil_id": birincil_id or "",
            "cevapsiz_once": cevapsiz_once,
            "gec_katilim": gec_katilim,
            "cevapsizlar": d.get("cevapsizlar") or {},
            "onaylananlar": [],
            "onaylanan_idler": [],
            "result_msg_id": res_mid,
            "result_msgs": result_msgs,
            "duyuru_msg_ids": {},
            "son_kura": 0,
            "kura_sayisi": 0,
            "tamamlandi": False
        }
        v_kaydet(SONUC_FILE, sonuclar_db)
        istatistik_artir(toplam_katilimci)

        owner_id = d.get("owner")
        if owner_id:
            # Sonuçlanan çekilişte sahibe DM: kazananlar + onay/tamamla butonları.
            threading.Thread(target=sahibe_sonuc_bildir, args=(cid,)).start()
            # Kargo bilgisi toplama kararı çekiliş bitince DM'den sorulur (v2.66).
            threading.Thread(target=kargo_teklif_gonder, args=(cid,)).start()

        base_txt = d.get('org_txt') if d.get("org_txt") else "🎟️ <b>ÇEKİLİŞ PANELİ</b>"
        # v2.73: sonuçlanan ana çekiliş mesajında kazananlar etiketlenir.
        _kaz = [f"🏆 <b>Kazanan:</b> {kullanici_etiket(_ad, _kid)}" for _kid, _ad in asil]
        _kaz += [f"🎖 <b>Yedek:</b> {kullanici_etiket(_ad, _kid)}" for _kid, _ad in yedek]
        kazananlar_txt = ("\n\n" + "\n".join(_kaz)) if _kaz else ""
        son_metin = (f"{base_txt}\n\n🎉 <b>Bu çekiliş sonuçlandı.</b>{kazananlar_txt}"
                     f"{sponsor_satiri(d)}{soz_txt}")
        panelleri_sonlandir(d, son_metin, cid)

def kazanan_onay_isle(cid, tip, bekleyenler, res_mid=None):
    """Onaylanan kazananları sırayla işler (grup panelleri + duyuru + kargo)."""
    for _i, (_kid, _kname) in enumerate(bekleyenler):
        try:
            kazanan_guncelle_ve_duyur(cid, _kid, _kname, tip)
            duyuru_gonder_ve_kaydet(cid, _kname, res_mid)
            # kargo akışı (varsa)
            _d_k = v_yukle(SONUC_FILE).get(cid, {})
            _c_aktif = c_data.get(cid, {})
            _kargo_acik = bool(_d_k.get("kargo") or _c_aktif.get("kargo"))
            if _kargo_acik:
                _d_kargo = dict(_d_k)
                _d_kargo.setdefault("owner", _d_k.get("owner"))
                _d_kargo.setdefault("msg_id", _d_k.get("msg_id"))
                _d_kargo.setdefault("kargo", True)
                kargo_akis_baslat(cid, _d_kargo, str(_kid), _kname, tip)
            elif _d_k.get("kargo_secim") == "bekliyor":
                # Sahip henüz "topla/toplama" demedi: onaylanan kazananı beklet.
                _sd = v_yukle(SONUC_FILE)
                _rec = _sd.get(cid)
                if _rec:
                    _b = _rec.setdefault("kargo_bekleyen", [])
                    if not any(str(x.get("id")) == str(_kid) for x in _b):
                        _b.append({"id": str(_kid), "ad": _kname, "tip": tip})
                        _sd[cid] = _rec
                        v_kaydet(SONUC_FILE, _sd)
        except Exception as _e:
            hata_logla(f"kazanan onay/toplu hata: {cid} {_kid}: {_e}")
        if _i < len(bekleyenler) - 1:
            time.sleep(random.choice([5, 10, 15, 30, 45]))


def kazanan_onay_baslat(cid, tip, uid, res_mid=None):
    """Bekleyen asıl/yedek kazananları topluca onaylar.

    Dönüş: (ok, kullanıcıya gösterilecek mesaj). Hem gruptaki sonuç mesajı
    butonları hem DM paneli bu fonksiyonu kullanır."""
    cid = str(cid)
    if tip not in ("asil", "yedek"):
        return False, "⚠️ Geçersiz onay türü."
    sonuclar_db = v_yukle(SONUC_FILE)
    if cid not in sonuclar_db:
        return False, "⚠️ Bu çekiliş için sonuç kaydı bulunamadı!"
    owner_id = str(sonuclar_db[cid].get("owner", ""))
    # Kazanan onaylama yetkisi SADECE çekilişi başlatan kişiye aittir.
    if not owner_id or str(uid) != owner_id:
        return False, "🚫 Bu işlem sadece çekilişi başlatan kişiye aittir!"
    bekleyenler = list(sonuclar_db[cid].get(tip) or [])
    if not bekleyenler:
        return False, ("⚠️ Onaylanacak Asıl Kazanan kalmadı." if tip == "asil"
                       else "⚠️ Onaylanacak Yedek Kazanan kalmadı.")
    # Tek basışta bu türdeki TÜM kazananlar onaylanır (v2.32).
    sonuclar_db[cid][tip] = []
    if not res_mid:
        res_mid = sonuclar_db[cid].get("result_msg_id")
    v_kaydet(SONUC_FILE, sonuclar_db)
    threading.Thread(target=kazanan_onay_isle,
                     args=(cid, tip, bekleyenler, res_mid), daemon=True).start()
    return True, f"✅ {len(bekleyenler)} kazanan onaylandı. İşleniyor..."


def sahibe_sonuc_panel(uid, cid, mid=None):
    """Sahibe 'çekiliş sonuçlandı' DM paneli: kazananlar + onay/tamamla butonları."""
    cid = str(cid)
    geri = {"inline_keyboard": [[{"text": "⬅️ Geri", "callback_data": "panel:cekilisler"}]]}
    rec = (v_yukle(SONUC_FILE) or {}).get(cid)
    if not rec:
        return dm_panel(uid, "⚠️ Çekiliş kaydı bulunamadı.", geri, mid)
    if str(rec.get("owner")) != str(uid) and not bot_sahibi_mi(uid):
        return dm_panel(uid, "🚫 Bu çekiliş size ait değil.", geri, mid)

    asil = list(rec.get("asil") or [])
    yedek = list(rec.get("yedek") or [])
    onayli = list(rec.get("onaylananlar") or [])
    bitti = bool(rec.get("tamamlandi"))

    satirlar = ["🎉 <b>Çekiliş sonuçlandı</b>",
                f"\n🎁 <b>{html_t(cekilis_adi_al(rec, cid))}</b>",
                f"👥 <b>Grup:</b> {html_t(grup_adi_al(cid))}",
                f"👥 <b>Katılımcı:</b> {len(rec.get('havuz') or [])} kişi"]
    # v2.74: sonradan gelenlerin sayısı (yalnızca sahibin ekranında)
    _gec = rec.get("gec_katilim")
    _gec = True if _gec is None else bool(_gec)
    _ny = len({str(h.get("id")) for h in (rec.get("havuz") or [])
               if h.get("sonradan")})
    if _ny:
        satirlar.append(f"🚪 <b>Sonradan gelen:</b> {_ny} kişi"
                        + ("" if _gec else " (kurada en sonda)"))
    if asil:
        satirlar.append("🏆 <b>Asıl kazanan:</b> " +
                        ", ".join(html_t(a) for _, a in asil))
    if yedek:
        satirlar.append("🎖 <b>Yedek:</b> " + ", ".join(html_t(a) for _, a in yedek))
    if onayli:
        satirlar.append("✅ <b>Onaylanan:</b> " + ", ".join(html_t(a) for a in onayli))
    if bitti:
        satirlar.append("\n✅ <b>Bu çekiliş tamamlandı.</b>")
    elif asil:
        satirlar.append("\n🔔 <i>Kazananı onaylayınca sonuç gruplarda yayınlanır.</i>")
    else:
        satirlar.append("\nℹ️ <i>Onaylanacak asıl kazanan kalmadı; "
                        "çekilişi tamamlayabilirsiniz.</i>")

    satir_btn = []
    if not bitti and asil:
        satir_btn.append([{"text": "🏆 Asıl Kazananı Onayla",
                           "callback_data": f"kon:{cid}:asil"}])
    if not bitti and yedek:
        satir_btn.append([{"text": "🎖️ Yedek Kazananı Onayla",
                           "callback_data": f"kon:{cid}:yedek"}])
    _res_mid = rec.get("result_msg_id") or rec.get("msg_id")
    _link = mesaj_linki(cid, _res_mid) if _res_mid else None
    if _link:
        satir_btn.append([{"text": "🔗 Sonuç Mesajına Git", "url": _link}])
    # v2.81: yedek kazanan kalmış olsa da asıl kazananlar onaylandıysa
    # çekiliş tamamlanabilir.
    if not bitti and not asil:
        satir_btn.append([{"text": "✅ Çekilişi Tamamla",
                           "callback_data": f"kon:{cid}:tamam"}])
    satir_btn.append([{"text": "⬅️ Geri", "callback_data": "panel:cekilisler"}])
    return dm_panel(uid, "\n".join(satirlar), {"inline_keyboard": satir_btn}, mid)


def sahibe_sonuc_bildir(cid):
    """Çekiliş sonuçlandığında sahibe DM paneli gönderir (onay bekliyorsa)."""
    try:
        rec = (v_yukle(SONUC_FILE) or {}).get(str(cid))
        if not rec:
            return
        uid = str(rec.get("owner") or "")
        if not uid:
            return
        # v2.81: yedek kazanan kalmış olsa da tamamlanmış çekiliş için
        # panel yeniden gönderilmez.
        if rec.get("tamamlandi") and not rec.get("asil"):
            return
        sahibe_sonuc_panel(uid, cid)
    except Exception as e:
        hata_logla(f"sahibe_sonuc_bildir hata: {e}")


def kon_callback(cb, cid, uid):
    """DM'deki 'sonuçlandı' paneli butonları: kazanan onayı / çekilişi tamamla."""
    def cevap(t="", a=False):
        threading.Thread(target=api, args=("answerCallbackQuery", {
            "callback_query_id": cb["id"], "text": t, "show_alert": a})).start()

    parca = str(cb.get("data") or "").split(":")
    if len(parca) != 3:
        cevap("⚠️ Geçersiz işlem.", True)
        return
    hedef, tip = parca[1], parca[2]
    if int(cid) <= 0:
        cevap("⚠️ Bu buton yalnızca özel mesajda (DM) kullanılabilir.", True)
        return
    if tip == "tamam":
        sonuclar_db = v_yukle(SONUC_FILE)
        rec = sonuclar_db.get(hedef)
        if not rec:
            cevap("⚠️ Çekiliş kaydı bulunamadı!", True)
            return
        if str(rec.get("owner")) != str(uid):
            cevap("🚫 Bu işlem sadece çekilişi başlatan kişiye aittir!", True)
            return
        # v2.81: yedek kazanan "tamamla" işlemini engellemez.
        if rec.get("asil"):
            cevap("⚠️ Önce kazananları onaylamalısın.", True)
            return
        rec["tamamlandi"] = True
        sonuclar_db[hedef] = rec
        v_kaydet(SONUC_FILE, sonuclar_db)
        cevap("✅ Çekiliş tamamlandı.")
    else:
        ok, mesaj = kazanan_onay_baslat(hedef, tip, uid)
        cevap(mesaj, not ok)
    sahibe_sonuc_panel(uid, hedef, mid=cb["message"]["message_id"])


def kazanan_guncelle_ve_duyur(cid, k_id, k_name, tip):
    sonuclar_db = v_yukle(SONUC_FILE)
    if cid not in sonuclar_db:
        return

    owner_id = str(sonuclar_db[cid].get("owner", ""))
    if owner_id not in k_db:
        k_db[owner_id] = {}
    # Kazandığı çekilişin bağlantısı da kaydedilir (Kişisel Kazananlar Listem).
    k_db[owner_id][k_id] = kzl_olustur(cid, sonuclar_db[cid], k_name)
    v_kaydet(WIN_FILE, k_db)

    sonuclar_db[cid].setdefault("onaylananlar", []).append(k_name)
    sonuclar_db[cid].setdefault("onaylanan_idler", []).append(str(k_id))

    if not sonuclar_db[cid].get("asil") and not sonuclar_db[cid].get("yedek"):
        sonuclar_db[cid]["tamamlandi"] = True

    v_kaydet(SONUC_FILE, sonuclar_db)

    if owner_id:
        threading.Thread(target=aktif_cekilisleri_gonder, args=(owner_id,)).start()

    kayit = sonuclar_db[cid]
    cidler = cekilis_cidleri(kayit, cid)
    base_txt = kayit.get('org_txt') if kayit.get("org_txt") else "🎟️ <b>ÇEKİLİŞ PANELİ</b>"
    soz_txt = soz_satiri(kayit)
    onaylananlar = kayit.get("onaylananlar", [])
    # v2.73: kazananlar ana çekiliş mesajında etiketlenir.
    _onay_idler = [str(x) for x in (kayit.get("onaylanan_idler") or [])]
    _kaz_satirlari = []
    for _i, _ad in enumerate(onaylananlar):
        _uid = _onay_idler[_i] if _i < len(_onay_idler) else ""
        _kaz_satirlari.append(f"🏆 <b>Kazanan:</b> {kullanici_etiket(_ad, _uid)}")
    kazananlar_txt = ("\n\n" + "\n".join(_kaz_satirlari)) if _kaz_satirlari else ""
    son_metin = f"{base_txt}\n\n🎉 <b>Bu çekiliş sonuçlandı.</b>{kazananlar_txt}{sponsor_satiri(kayit)}{soz_txt}"
    for ch in cidler:
        panel_msg_id = cekilis_mesaj_id(kayit, ch) or (kayit.get("msg_id") if ch == str(cid) else 0)
        if panel_msg_id:
            e_msg(ch, panel_msg_id, son_metin, mup={}, is_photo=kayit.get("is_photo", False))

def duyuru_gonder_ve_kaydet(cid, k_name, res_mid=None):
    # Kazanan duyurusu ayrı bir mesaj olarak her gruba gönderilir. İptal
    # edildiğinde bu mesajların da silinebilmesi için ID'leri kaydedilir.
    db = v_yukle(SONUC_FILE)
    kayit = db.get(cid) or {}
    cidler = cekilis_cidleri(kayit, cid)
    res_msgs = kayit.get("result_msgs") or {}
    duyuru = f"{html_t(k_name)} çekilişi kazanmıştır. Hayırlı olsun inşallah! 🤲"
    sonuc = None
    for ch in cidler:
        rep = res_msgs.get(ch) or (res_mid if ch == str(cid) else None)
        r = s_msg(ch, duyuru, rep=rep)
        if not sonuc:
            sonuc = r
        if r and r.get("ok"):
            result = r.get("result")
            d_mid = result.get("message_id") if isinstance(result, dict) else None
            if d_mid:
                db = v_yukle(SONUC_FILE)
                if cid in db:
                    mevcut = db[cid].get("duyuru_msg_ids") or {}
                    if isinstance(mevcut, list):
                        mevcut = {str(cid): list(mevcut)}
                    ids = mevcut.setdefault(ch, [])
                    if d_mid not in ids:
                        ids.append(d_mid)
                    db[cid]["duyuru_msg_ids"] = mevcut
                    v_kaydet(SONUC_FILE, db)
    return sonuc

def katilimci_ekle(cid, uid, un_clean, secid=None, kaynak_cid=None):
    """Katılımcıyı uygun listeye ekler. Filtre cevabı varsa kaydeder.

    kaynak_cid: kişinin "Katıl"a bastığı sohbet (v2.72). Çoklu grup
    çekilişinde kazananın hangi gruptan katıldığını saklar; kargo
    bildirimi o gruba yapılır."""
    cid, d = cekilis_ana(cid)
    if not d:
        cid, d = cekilis_bul(cid)
    if not d:
        return 0
    if (uid in d.get("users", {}) or uid in d.get("yeni_users", {}) or
            uid in d.get("eski_users", {})):
        return 0
    # v2.72: katılım yapılan grup (kazanan kargo bildirimi için)
    _join = str(kaynak_cid or "")
    _bekle = (d.get("join_bekle") or {})
    if str(uid) in _bekle:
        _b = str(_bekle.pop(str(uid)) or "")
        try:
            if _b and int(_b) < 0:
                _join = _b
        except Exception:
            pass
    if not _join:
        _join = str(cid or "")
    if _join:
        d.setdefault("join_cid", {})[str(uid)] = _join

    owner_id = str(d.get("owner"))
    is_karantina = False
    if owner_id in k_db:
        if uid in k_db[owner_id]:
            is_karantina = True
        else:
            for k_u, v_u in list(k_db[owner_id].items()):
                if kzl_ad(v_u).lower() == un_clean.lower():
                    is_karantina = True
                    k_db[owner_id][uid] = dict(kzl_kayit(k_db[owner_id][k_u]), ad=un_clean)
                    if k_u == un_clean.lower():
                        del k_db[owner_id][k_u]
                    v_kaydet(WIN_FILE, k_db)
                    break

    if is_karantina:
        d.setdefault("eski_users", {})[uid] = un_clean
    elif uid in d.get("yeni_katilanlar", []):
        d.setdefault("yeni_users", {})[uid] = un_clean
    else:
        d.setdefault("users", {})[uid] = un_clean

    if secid:
        d.setdefault("cevaplar", {})[uid] = secid
        # Soru yanıtlandı: cevapsızlar listesinden düş.
        cevapsizlar = d.get("cevapsizlar")
        if isinstance(cevapsizlar, dict):
            cevapsizlar.pop(str(uid), None)
        # DM sorusu onaya dönüştüğü için takibi bırak.
        dm_takip = d.get("soru_dm_mesajlari")
        if isinstance(dm_takip, dict):
            dm_takip.pop(str(uid), None)

    v_kaydet(DATA_FILE, c_data)
    return len(d.get("users", {})) + len(d.get("yeni_users", {})) + len(d.get("eski_users", {}))

def cekilis_olustur(cid, sid, own_name, w, b, bitis, limit, soz, soru=None,
                    org_txt="", org_from=None, org_mid=0, is_photo=False,
                    cevapsiz_once=False, sponsor="", sartlar=None, cids=None, kargo=False,
                    gec_katilim=True):
    """Grup(lar)da / kanal(lar)da çekiliş panelini oluşturur.
    Aynı çekiliş birden fazla sohbete yayınlanabilir; katılımcı havuzu ortaktır."""
    # Süre zorunlu: süresiz çekiliş hiçbir yoldan oluşturulamaz.
    if int(bitis or 0) <= 0:
        hata_logla("cekilis_olustur: süresiz çekiliş engellendi")
        return None
    # v2.73: söz yalnızca botun kayıtlı listesinden gelebilir.
    soz = soz_guvenli(soz)
    hedefler = []
    for c in [str(cid)] + [str(x) for x in (cids or [])]:
        if c and c not in hedefler:
            hedefler.append(c)
    if not hedefler:
        return None
    ana = str(cid) if str(cid) in hedefler else hedefler[0]
    hedefler = [ana] + [c for c in hedefler if c != ana]

    mup = {"inline_keyboard": [[{"text": "🎁 Katıl  •  0 Kişi", "callback_data": "katil"}]]}
    temp_d = {"own_name": own_name, "w": w, "b": b, "end": bitis, "limit": limit,
              "soru": soru, "soz": soz, "org_txt": org_txt, "sponsor": sponsor,
              "sartlar": sartlar or [],
              "users": {}, "yeni_users": {}, "eski_users": {}}
    baslangic_metni = metin_hazirla(temp_d)

    gonderilen = {}
    for ch in hedefler:
        if org_mid and is_photo:
            r = api("copyMessage", {
                "chat_id": ch,
                "from_chat_id": org_from or ch,
                "message_id": org_mid,
                "caption": baslangic_metni,
                "parse_mode": "HTML",
                "reply_markup": mup
            })
        else:
            r = s_msg(ch, baslangic_metni, mup=mup)
        if r and r.get("ok"):
            result = r.get("result", {})
            mid = result.get("message_id") if isinstance(result, dict) else 0
            if mid:
                gonderilen[ch] = mid

    if not gonderilen:
        return None
    if ana not in gonderilen:
        ana = list(gonderilen.keys())[0]
    cids_ok = [c for c in hedefler if c in gonderilen]
    msgs = dict(gonderilen)

    c_data[ana] = {
            "msg_id": msgs.get(ana) or list(msgs.values())[0],
            "cids": list(cids_ok),
            "msgs": dict(msgs),
            "w": w,
            "b": b,
            "users": {},
            "yeni_users": {},
            "eski_users": {},
            "cevaplar": {},
            "cevapsizlar": {},
            "soru_bildirimleri": {},
            "soru_grup_mesajlari": {},
            "soru_dm_mesajlari": {},
            "cevapsiz_once": bool(cevapsiz_once),
            # v2.74: çekiliş başladıktan sonra gruba katılanlar katılabilsin mi?
            "gec_katilim": bool(gec_katilim),
            "yeni_katilanlar": [],
            "owner": sid,
            "own_name": own_name,
            "end": bitis,
            # v2.76: günlük hatırlatma, çekilişin başlatıldığı saatte gönderilir.
            "baslangic": int(time.time()),
            "limit": limit,
            "soru": soru,
            "last_up": time.time(),
            "soz": soz,
            "is_photo": is_photo,
            "org_txt": org_txt,
            "org_mid": org_mid,
            "sponsor": " ".join(str(sponsor or "").split()),
            "sartlar": sartlar or [],
            "sart_bildirimleri": {},
            "sart_dm_mesajlari": {},
            "kargo": bool(kargo)
        }
    v_kaydet(DATA_FILE, c_data)
    if bitis == 0:
        hatirlatma_ekle(ana, sid)
    aktif_cekilisleri_gonder(sid)
    return msgs.get(ana)

def flt_hedef_uygun(cb_data, uid):
    """Soru seçeneği butonu bu kullanıcıya mı ait?
    Biçim: flt:<cid>:<mid>:<secid>[:<hedef_uid>] — hedef yoksa (eski buton) uygun sayılır."""
    p = str(cb_data or "").split(":")
    if len(p) > 4 and p[4]:
        return p[4] == str(uid)
    return True

def soru_secenek_mup(cid, panel_mid, secenekler, hedef=None):
    """Soru seçenek butonları. hedef verilirse butonlar o kişiye kilitlenir."""
    ek = f":{hedef}" if hedef else ""
    return {"inline_keyboard": [
        [{"text": s.get("etiket", "Seçenek"),
          "callback_data": f"flt:{cid}:{panel_mid}:{s.get('id')}{ek}"}]
        for s in secenekler]}

def soru_metni(d):
    soru = d.get("soru") or {}
    baslik = (soru.get("metin") or "").strip() or "Katılım sorusu"
    return (f"❓ <b>{html_t(baslik)}</b>\n\n"
            "Çekilişe katılmak için bir seçenek seç:")

def _bildirim_yeri(kayit, varsayilan):
    """Eski biçim (mid) veya çoklu grup biçimi ({cid, mid}) -> (cid, mid)."""
    if isinstance(kayit, dict):
        return kayit.get("cid") or varsayilan, kayit.get("mid")
    return varsayilan, kayit

def soru_bildirim_sil(cid, d, uid):
    """Gruptaki 'DM'den yanıtla' bilgi mesajını siler (varsa)."""
    if not d:
        return
    bil = d.get("soru_bildirimleri") or {}
    kayit = bil.pop(str(uid), None)
    if kayit:
        _c, mid = _bildirim_yeri(kayit, cid)
        try:
            d_msg(_c, mid)
        except Exception:
            pass
        v_kaydet(DATA_FILE, c_data)

def soru_bildirimlerini_temizle(cid, d):
    """Bekleyen tüm 'DM'den yanıtla' bilgi mesajlarını siler."""
    if not d:
        return
    for _uid, kayit in list((d.get("soru_bildirimleri") or {}).items()):
        _c, mid = _bildirim_yeri(kayit, cid)
        try:
            d_msg(_c, mid)
        except Exception:
            pass
    d["soru_bildirimleri"] = {}
    # Grupta bekleyen katılım sorusu mesajları da kaldırılır.
    for _uid, kayit in list((d.get("soru_grup_mesajlari") or {}).items()):
        _c, mid = _bildirim_yeri(kayit, cid)
        try:
            d_msg(_c, mid)
        except Exception:
            pass
    d["soru_grup_mesajlari"] = {}
    # Bekleyen DM soruları da (çekiliş bittiği için) kaldırılır.
    for _uid, mid in list((d.get("soru_dm_mesajlari") or {}).items()):
        try:
            api("deleteMessage", {'chat_id': _uid, 'message_id': mid})
        except Exception:
            pass
    d["soru_dm_mesajlari"] = {}

def soru_grup_mesaj_sil(cid, d, uid):
    """Aynı kişinin gruptaki eski katılım sorusunu siler (üst üste birikmesin)."""
    if not d:
        return
    kayitlar = d.get("soru_grup_mesajlari") or {}
    kayit = kayitlar.pop(str(uid), None)
    if not kayit:
        return
    _c, mid = _bildirim_yeri(kayit, cid)
    try:
        d_msg(_c, mid)
    except Exception:
        pass
    v_kaydet(DATA_FILE, c_data)

def soru_grup_gecikmeli_sil(cid, d, uid, mid, sure=180):
    """Gruptaki katılım sorusunu süresi dolunca siler; kaydı da temizler.

    Arada yeni soru gönderildiyse (kayıt artık başka mesajı gösteriyorsa) ya da
    soru yanıtlanıp kayıt düştüyse hiçbir şey yapmaz: silme işini o adım yapar."""
    time.sleep(sure)
    try:
        kayitlar = d.get("soru_grup_mesajlari") if isinstance(d, dict) else None
        if isinstance(kayitlar, dict):
            kayit = kayitlar.get(str(uid))
            _c, _m = _bildirim_yeri(kayit, cid)
            if str(_m) != str(mid):
                return
            kayitlar.pop(str(uid), None)
            cid = _c
            v_kaydet(DATA_FILE, c_data)
        else:
            return
    except Exception:
        return
    try:
        d_msg(cid, mid)
    except Exception:
        pass

def soru_bildirim_gecikmeli_sil(cid, d, uid, mid, sure=600):
    """Grup bildirimini süresi dolunca siler.

    Kayıt hâlâ bu mesajı gösteriyorsa (arada yenisi gönderilmediyse) takibi
    de temizler; böylece eski mesajlar silinemez duruma düşmez."""
    time.sleep(sure)
    try:
        bil = d.get("soru_bildirimleri") if isinstance(d, dict) else None
        if isinstance(bil, dict):
            kayit = bil.get(str(uid))
            _c, _m = _bildirim_yeri(kayit, cid)
            if str(_m) == str(mid):
                bil.pop(str(uid), None)
                cid = _c
                v_kaydet(DATA_FILE, c_data)
    except Exception:
        pass
    try:
        d_msg(cid, mid)
    except Exception:
        pass

def katilim_sorusu_gonder(cid, uid, d, un, panel_cid=None):
    """Katılım filtresi sorusunu DM'den (mümkünse) veya grupta geçici olarak gönderir.
    Cevap gelene kadar kişi 'cevapsizlar' listesinde tutulur.
    panel_cid: çoklu grupta ana sohbet; bildirim yine tıklanan sohbete gider."""
    soru = d.get("soru") or {}
    secenekler = soru.get("secenekler", [])
    if not secenekler:
        return None
    uid_s = str(uid)
    # Aynı kişi "Katıl"a tekrar bastıysa eski bildirimi/soruyu sil; üst üste
    # mesaj birikmesini (grup spam'ini) önler.
    soru_bildirim_sil(cid, d, uid_s)
    try:
        soru_grup_mesaj_sil(cid, d, uid_s)
    except Exception:
        pass
    d.setdefault("cevapsizlar", {})[uid_s] = un
    v_kaydet(DATA_FILE, c_data)
    mup = soru_secenek_mup(panel_cid or cid, d.get("msg_id"), secenekler, hedef=uid_s)
    metin = soru_metni(d)

    if dm_erisilebilir_mi(uid):
        # Önceki DM sorusunu kaldır; aynı kişiye üst üste soru birikmesin.
        _eski_dm = (d.get("soru_dm_mesajlari") or {}).pop(uid_s, None)
        if _eski_dm:
            try:
                api("deleteMessage", {'chat_id': uid_s, 'message_id': _eski_dm})
            except Exception:
                pass
        r = s_msg(uid, metin, mup=mup)
        if r and r.get("ok"):
            _dm_mid = (r.get("result") or {}).get("message_id")
            if _dm_mid:
                d.setdefault("soru_dm_mesajlari", {})[uid_s] = _dm_mid
                v_kaydet(DATA_FILE, c_data)
            # Grupta kişiye özel, tek dokunuşla DM'ye götüren kısa bilgi bırak.
            uname_bot = bot_kullanici_adi()
            satirlar = []
            if uname_bot:
                satirlar.append([{
                    "text": "📩 DM'de Yanıtla",
                    "url": f"https://t.me/{uname_bot}?start=s:{cid}:{uid_s}"}])
            bilgi = (f"❓ <a href=\"tg://user?id={uid}\">{html_t(un)}</a>, çekilişe katılmak için "
                     f"soruyu DM'den yanıtlaman gerekiyor.")
            r2 = s_msg(cid, bilgi,
                       mup={"inline_keyboard": satirlar} if satirlar else None)
            if r2 and r2.get("ok"):
                mid_b = (r2.get("result") or {}).get("message_id")
                if mid_b:
                    if panel_cid:
                        d.setdefault("soru_bildirimleri", {})[uid_s] = {
                            "cid": str(cid), "mid": mid_b}
                    else:
                        d.setdefault("soru_bildirimleri", {})[uid_s] = mid_b
                    v_kaydet(DATA_FILE, c_data)
                    # İşi bitince (ya cevap gelince ya da süre dolunca) silinir.
                    threading.Thread(target=soru_bildirim_gecikmeli_sil,
                                     args=(cid, d, uid_s, mid_b)).start()
            return "dm"

    r = s_msg(cid, f"{un} {metin}", mup=mup)
    if r and r.get("ok"):
        _gmid = (r.get("result") or {}).get("message_id")
        if _gmid:
            d.setdefault("soru_grup_mesajlari", {})[uid_s] = {"cid": str(cid), "mid": _gmid}
            v_kaydet(DATA_FILE, c_data)
            threading.Thread(target=soru_grup_gecikmeli_sil,
                             args=(cid, d, uid_s, _gmid)).start()
        return "grup"
    return None


def sahip_cekilis_listesi(uid):
    """Kullanıcının sahibi olduğu aktif ve sonuçlanmış çekilişleri listeler."""
    uid_s = str(uid)
    liste = []
    gorulen = set()
    # v2.82: kazananın teslim fotoğrafıyla ilişkilendirilen çekiliş en üstte.
    _oneri = kanit_oneri_al(uid_s) or {}
    _oneri_cid = str(_oneri.get("cid") or "")
    for c_id, d in dict(c_data).items():
        c_id = str(c_id)
        if str(d.get("owner")) != uid_s or d.get("bitti"):
            continue
        grup = (gruplar_db.get(c_id) or {}).get("ad") or grup_adi_al(c_id)
        liste.append({"cid": c_id, "ad": cekilis_adi_al(d, c_id),
                      "grup": grup, "durum": "⏳ Devam ediyor",
                      "oneri": bool(_oneri_cid) and c_id == _oneri_cid})
        gorulen.add(c_id)
    for c_id, d in v_yukle(SONUC_FILE).items():
        c_id = str(c_id)
        if c_id in gorulen or str(d.get("owner")) != uid_s:
            continue
        # Kargo teslim edilmiş / arşivlenmiş çekilişler iptal listesinde görünmez.
        if d.get("kargo_teslim") or d.get("arsiv"):
            continue
        grup = (gruplar_db.get(c_id) or {}).get("ad") or grup_adi_al(c_id)
        liste.append({"cid": c_id, "ad": cekilis_adi_al(d, c_id),
                      "grup": grup, "durum": cekilis_asama_metni(c_id, d),
                      "oneri": bool(_oneri_cid) and c_id == _oneri_cid})
    liste.sort(key=lambda x: 0 if x.get("oneri") else 1)
    return liste

def iptal_uyari_gonder(bildirim_cid, hedef_cid, uid):
    """Normal /iptal onay akışını başlatır.
    bildirim_cid: uyarının gönderileceği sohbet (DM veya grup).
    hedef_cid: iptal edilecek çekilişin grubu."""
    hedef_cid = str(hedef_cid)
    sonuclar_db = v_yukle(SONUC_FILE)
    is_active = hedef_cid in c_data
    is_finished = hedef_cid in sonuclar_db
    if not (is_active or is_finished):
        s_msg(bildirim_cid, "⚠️ <b>Şu anda iptal edilecek aktif veya geçmiş bir çekiliş bulunmuyor!</b>")
        return False

    target_dict = c_data if is_active else sonuclar_db
    target_file = DATA_FILE if is_active else SONUC_FILE
    d = target_dict[hedef_cid]
    owner_id = str(d.get("owner"))
    if not (str(uid) == owner_id or admin_mi(hedef_cid, uid)):
        s_msg(bildirim_cid, "🚫 <b>Çekilişi iptal etmeye yetkiniz yok!</b> Sadece başlatan kişi veya adminler iptal edebilir.")
        return False

    onaylananlar = d.get("onaylananlar", []) if not is_active else []
    if len(onaylananlar) > 0:
        target_dict[hedef_cid]["iptal_asama"] = 1
        v_kaydet(target_file, target_dict)
        mup = {"inline_keyboard": [
            [{"text": "➡️ İptal İşlemine Devam Et (1/2)",
              "callback_data": f"iptal_adim_2:{hedef_cid}"}],
            [{"text": "⬅️ Geri", "callback_data": f"iptal_vazgec:{hedef_cid}"}]
        ]}
        uyari_text = ("⚠️ <b>DİKKAT: Bu çekilişte kazananlar onaylanmıştır!</b>\n\n"
                      "İptal etmek istediğinize emin misiniz? Devam etmek için "
                      "aşağıdaki butona tıklayın:")
    else:
        target_dict[hedef_cid]["iptal_bekleniyor"] = True
        v_kaydet(target_file, target_dict)
        mup = {"inline_keyboard": [
            [{"text": "🛑 Evet, Çekilişi İptal Et",
              "callback_data": f"iptal_onayla:{hedef_cid}"}],
            [{"text": "⬅️ Geri", "callback_data": f"iptal_vazgec:{hedef_cid}"}]
        ]}
        uyari_text = ("⚠️ <b>DİKKAT! Çekilişi İPTAL etmek üzeresiniz!</b>\n\n"
                      "Eğer bu işlemi tamamlarsanız çekiliş sonlandırılacaktır.\n\n"
                      "Onaylamak için lütfen aşağıdaki butona tıklayın:")
    if int(bildirim_cid) < 0:
        uyari_text += "\n\n<i>🧹 Sohbeti temiz tutmak için bu mesaj birazdan otomatik silinecektir.</i>"
    r_warn = s_msg(bildirim_cid, uyari_text, mup=mup)
    if r_warn and r_warn.get("ok") and int(bildirim_cid) < 0:
        threading.Thread(target=gecikmeli_sil,
                         args=(bildirim_cid, r_warn["result"]["message_id"], 30)).start()
    return True

def dm_iptal_secim_gonder(cid, uid):
    """DM'de birden fazla çekiliş varsa seçim tablosu gönderir."""
    liste = sahip_cekilis_listesi(uid)
    if not liste:
        s_msg(cid, "⚠️ <b>Şu anda iptal edilecek aktif veya geçmiş bir çekiliş bulunmuyor!</b>")
        return
    if len(liste) == 1:
        iptal_uyari_gonder(cid, liste[0]["cid"], uid)
        return
    toplam = len(liste)
    if toplam > 15:
        liste = liste[:15]
    satirlar_metin = []
    butonlar = []
    for i, k in enumerate(liste, 1):
        satirlar_metin.append(
            f"<b>{i}.</b> 🎁 {html_t(k['ad'])}\n"
            f"   👥 <b>Grup:</b> {html_t(k['grup'])}\n"
            f"   {k['durum']}")
        butonlar.append([{"text": f"{i}. {k['ad'][:32]}",
                          "callback_data": f"iptal_sec:{k['cid']}"}])
    metin = ("📋 <b>İPTAL EDİLECEK ÇEKİLİŞİ SEÇİN</b>\n\n"
             + "\n\n".join(satirlar_metin)
             + "\n\nAşağıdaki butonlardan birini seçerek normal iptal adımlarına devam edebilirsiniz.")
    if toplam > len(liste):
        metin += f"\n\n<i>İlk {len(liste)} çekiliş gösteriliyor (toplam {toplam}).</i>"
    s_msg(cid, metin, mup={"inline_keyboard": butonlar})


def iptal_temizlik_hazirla(d, hedef, uid):
    """İptal edilen çekilişin grup(lar)daki bot mesajlarını silmek için kayıt
    oluşturur. Dönüş: (temizlik_id, mesaj_sayisi); mesaj yoksa (None, 0)."""
    if not d:
        return None, 0
    hedef = str(hedef)
    mesajlar = []

    def ekle(ch, mid):
        try:
            ch_s, mid_i = str(ch), int(mid)
        except Exception:
            return
        if mid_i and [ch_s, mid_i] not in mesajlar:
            mesajlar.append([ch_s, mid_i])

    duyurular = d.get("duyuru_msg_ids") or {}
    if isinstance(duyurular, list):
        duyurular = {hedef: list(duyurular)}
    res_msgs = d.get("result_msgs") or {}
    for ch in cekilis_cidleri(d, hedef):
        ekle(ch, cekilis_mesaj_id(d, ch))
        ekle(ch, res_msgs.get(ch) or (d.get("result_msg_id") if ch == hedef else None))
        _duy = duyurular.get(ch) or []
        if isinstance(_duy, (list, tuple)):
            for _m in _duy:
                ekle(ch, _m)
        else:
            ekle(ch, _duy)
    if not mesajlar:
        return None, 0

    db = v_yukle(IPTAL_FILE)
    if not isinstance(db, dict):
        db = {}
    simdi = time.time()
    # 7 günden eski temizlik kayıtlarını buda (dosya şişmesin).
    for k in list(db.keys()):
        try:
            if simdi - float((db.get(k) or {}).get("ts", 0) or 0) > 7 * 86400:
                del db[k]
        except Exception:
            db.pop(k, None)
    tid = f"{hedef}_{int(simdi)}"
    while tid in db:
        tid += "x"
    db[tid] = {"ad": cekilis_adi_al(d, hedef), "owner": str(uid),
               "mesajlar": mesajlar, "ts": simdi}
    v_kaydet(IPTAL_FILE, db)
    return tid, len(mesajlar)


def iptal_temizlik_sil(tid):
    """Kayıtlı mesajları siler ve kaydı kaldırır. Dönüş: (silinen, silinemeyen)."""
    db = v_yukle(IPTAL_FILE)
    kayit = (db or {}).get(tid) or {}
    ok_s, hata_s = 0, 0
    for ch, mid in (kayit.get("mesajlar") or []):
        try:
            r = api("deleteMessage", {"chat_id": str(ch), "message_id": int(mid)})
        except Exception:
            r = None
        if r and r.get("ok"):
            ok_s += 1
        else:
            hata_s += 1
    if isinstance(db, dict) and tid in db:
        del db[tid]
        v_kaydet(IPTAL_FILE, db)
    return ok_s, hata_s


def iptal_bildirim_gonder(cid, uid, d, hedef):
    """İptal sonrası DM'de 'mesajları sil' butonlu bilgi mesajı gönderir."""
    ad = cekilis_adi_al(d, hedef)
    try:
        tid, adet = iptal_temizlik_hazirla(d, hedef, uid)
    except Exception as _e:
        hata_logla(f"iptal_temizlik_hazirla hata: {_e}")
        tid, adet = None, 0
    metin = f"🛑 <b>{html_t(ad)}</b> çekilişi iptal edildi."
    mup = None
    if tid:
        metin += (f"\n\n🗑 Bu çekilişle ilgili bot mesajları (<b>{adet}</b> adet) "
                  "grup(lar)dan silinebilir.")
        mup = {"inline_keyboard": [[{"text": "🗑 Bu çekilişin mesajlarını sil",
                                     "callback_data": f"itemp:{tid}"}]]}
    if int(cid) > 0:
        s_msg(cid, metin, mup=mup)
    else:
        r = s_msg(str(uid), metin, mup=mup)
        if not (r and r.get("ok")):
            s_msg(cid, metin, mup=mup)
    return tid

yetkililer = v_yukle(AUTH_FILE)
ayarlar = v_yukle(AYAR_FILE)
k_db = v_yukle(WIN_FILE)
sonuclar_db = v_yukle(SONUC_FILE)
soz_db = v_yukle(SOZ_FILE)
gruplar_db = v_yukle(GRUP_FILE)
sihirbaz_db = v_yukle(WIZ_FILE)
uyegruplar_db = v_yukle(UYE_FILE)
if not isinstance(gruplar_db, dict):
    gruplar_db = {}
if not isinstance(sihirbaz_db, dict):
    sihirbaz_db = {}
if not isinstance(uyegruplar_db, dict):
    uyegruplar_db = {}

def wiz_al(uid):
    return sihirbaz_db.get(str(uid))

def wiz_kaydet():
    v_kaydet(WIZ_FILE, sihirbaz_db)

def wiz_sil(uid):
    sihirbaz_db.pop(str(uid), None)
    wiz_kaydet()

def dm_menu(uid, mid=None, metin=None):
    return dm_ana_menu(uid, mid, metin)

def wiz_panel(uid, metin, mup=None):
    st = wiz_al(uid)
    mid = (st or {}).get("mid")
    if mid:
        r = e_msg(str(uid), mid, metin, mup=mup)
        if r and r.get("ok"):
            return r
    r = s_msg(str(uid), metin, mup=mup)
    if r and r.get("ok"):
        if st is None:
            sihirbaz_db[str(uid)] = {"ts": time.time()}
            st = sihirbaz_db[str(uid)]
        st["mid"] = r["result"]["message_id"]
        wiz_kaydet()
    return r

# ─────────────────────────────────────────────────────────────
# YETKİ YÖNETİMİ (DM, butonlu)
# ─────────────────────────────────────────────────────────────

_yetki_bekleyen = {}   # uid -> {"gid": grup, "ts": zaman}


def yetki_aday_gruplar(uid):
    """Kullanıcının yönetici olduğu, botla ortak grupları listeler.
    Dönüş: [(cid, ad), ...]"""
    adaylar = {}
    for c, info in list(gruplar_db.items()):
        if isinstance(info, dict):
            adaylar[str(c)] = {"ad": info.get("ad"),
                               "son": float(info.get("son", 0) or 0)}
    for kaynak in (yetkililer, ayarlar):
        if isinstance(kaynak, dict):
            for c in list(kaynak.keys()):
                c = str(c)
                try:
                    if int(c) >= 0:
                        continue
                except Exception:
                    continue
                adaylar.setdefault(c, {"ad": None, "son": 0})
    u_kayit = uyegruplar_db.get(str(uid))
    if isinstance(u_kayit, dict):
        for c, ts in list(u_kayit.items()):
            c = str(c)
            try:
                if int(c) >= 0:
                    continue
            except Exception:
                continue
            bilgi = adaylar.setdefault(c, {"ad": None, "son": 0})
            bilgi["son"] = max(bilgi["son"], float(ts or 0))
    sirali = sorted(adaylar.items(), key=lambda x: x[1].get("son", 0), reverse=True)
    sonuc = []
    kontrol = 0
    for c, info in sirali:
        if kontrol >= 40:
            break
        kontrol += 1
        if uye_durumu(c, uid) not in ("creator", "administrator"):
            continue
        ad = info.get("ad") or grup_adi_al(c) or c
        sonuc.append((c, ad))
        if len(sonuc) >= 15:
            break
    return sonuc


def _yetki_gecerli_mi(uid):
    """Bekleyen yetki ekleme isteği hâlâ geçerli mi? (10 dakika)"""
    kayit = _yetki_bekleyen.get(str(uid))
    if not kayit:
        return None
    if time.time() - float(kayit.get("ts", 0)) > 600:
        _yetki_bekleyen.pop(str(uid), None)
        return None
    return kayit.get("gid")


def yetki_panel(uid, mid=None, metin=None):
    gruplar = yetki_aday_gruplar(uid)
    satirlar = [[{"text": f"🛡 {(ad or c)[:34]}", "callback_data": f"yetki:g:{c}"}]
                for c, ad in gruplar]
    satirlar.append([{"text": "⬅️ Geri", "callback_data": "wiz:menu"}])
    metin = metin or ("🛡 <b>Yetki Yönetimi</b>\n\n"
                      "Yetki modu <b>açık</b> olan grupta yalnızca yetkili listesindekiler "
                      "çekiliş başlatabilir. Grup yöneticileri her zaman yetkilidir.\n\n"
                      "Yönetmek istediğiniz grubu seçin:")
    if not gruplar:
        metin += ("\n\n⚠️ Yöneticisi olduğunuz ortak grup bulunamadı.\n"
                  "Gruba <code>/start</code> yazıp tekrar deneyin.")
    mup = {"inline_keyboard": satirlar}
    if mid:
        r = e_msg(str(uid), mid, metin, mup=mup)
        if r and r.get("ok"):
            return r
    return s_msg(str(uid), metin, mup=mup)


def yetki_grup_panel(uid, gcid, mid=None):
    gid = str(gcid)
    if not admin_mi(gid, uid):
        return False
    liste = yetkililer.get(gid)
    if not isinstance(liste, dict):
        liste = {}
    acik = bool(ayarlar.get(gid, False))
    mod = "AÇIK 🔒" if acik else "KAPALI 🔓"
    liste_txt = "\n".join([f"• {html_t(k)}" for k in liste.keys()]) or "<i>(henüz yetkili yok)</i>"
    satirlar = [[{"text": ("🔓 Yetki Modunu Kapat" if acik else "🔒 Yetki Modunu Aç"),
                  "callback_data": f"yetki:mod:{gid}"}],
                [{"text": "➕ Yetkili Ekle", "callback_data": f"yetki:ekle:{gid}"}]]
    if liste:
        satirlar.append([{"text": "➖ Yetkili Çıkar", "callback_data": f"yetki:silmenu:{gid}"}])
    satirlar.append([{"text": "⬅️ Gruplar", "callback_data": "yetki:menu"}])
    metin = (f"🛡 <b>{html_t(grup_adi_al(gid))}</b>\n\n"
             f"🔧 <b>Yetki modu:</b> {mod}\n"
             f"👥 <b>Yetkililer:</b>\n{liste_txt}\n\n"
             "<i>Yetki modu kapalıyken grup üyeleri çekiliş başlatabilir.</i>")
    mup = {"inline_keyboard": satirlar}
    if mid:
        r = e_msg(str(uid), mid, metin, mup=mup)
        if r and r.get("ok"):
            return True
    s_msg(str(uid), metin, mup=mup)
    return True


def yetki_sil_menu(uid, gcid, mid=None):
    gid = str(gcid)
    if not admin_mi(gid, uid):
        return False
    liste = yetkililer.get(gid)
    if not isinstance(liste, dict) or not liste:
        return False
    satirlar = [[{"text": f"❌ {k}", "callback_data": f"yetki:sil:{gid}:{k}"}]
                for k in list(liste.keys())[:20]]
    satirlar.append([{"text": "⬅️ Geri", "callback_data": f"yetki:g:{gid}"}])
    metin = (f"➖ <b>Yetkili çıkar — {html_t(grup_adi_al(gid))}</b>\n\n"
             "Yetkisini kaldırmak istediğiniz kişiyi seçin:")
    mup = {"inline_keyboard": satirlar}
    if mid:
        r = e_msg(str(uid), mid, metin, mup=mup)
        if r and r.get("ok"):
            return True
    s_msg(str(uid), metin, mup=mup)
    return True


def yetki_callback(cb, cid, uid):
    data = cb.get("data", "")
    mid = (cb.get("message") or {}).get("message_id")

    def cevap(text=None, alert=False):
        threading.Thread(target=api, args=("answerCallbackQuery", {
            "callback_query_id": cb["id"], "text": text or "",
            "show_alert": alert})).start()

    if data == "yetki:menu":
        yetki_panel(uid, mid)
        cevap()
        return
    if data.startswith("yetki:g:"):
        gid = data.split(":", 2)[2]
        if not yetki_grup_panel(uid, gid, mid):
            cevap("🚫 Bu grubu yönetme yetkiniz yok.", True)
        else:
            cevap()
        return
    if data.startswith("yetki:mod:"):
        gid = data.split(":", 2)[2]
        if not admin_mi(gid, uid):
            cevap("🚫 Sadece grup yöneticileri yetki modunu değiştirebilir.", True)
            return
        yeni = not bool(ayarlar.get(gid, False))
        ayarlar[gid] = yeni
        v_kaydet(AYAR_FILE, ayarlar)
        yetki_grup_panel(uid, gid, mid)
        cevap("🔒 Yetki modu AÇIK" if yeni else "🔓 Yetki modu KAPALI")
        return
    if data.startswith("yetki:ekle:"):
        gid = data.split(":", 2)[2]
        if not admin_mi(gid, uid):
            cevap("🚫 Sadece grup yöneticileri yetki verebilir.", True)
            return
        _yetki_bekleyen[str(uid)] = {"gid": gid, "ts": time.time()}
        metin = (f"✍️ <b>Yetkili ekle — {html_t(grup_adi_al(gid))}</b>\n\n"
                 "Yetki vermek istediğiniz kullanıcının <b>@kullanıcıadını</b> yazın.\n"
                 "Örnek: <code>@ahmet</code>")
        mup = {"inline_keyboard": [[{"text": "⬅️ Geri", "callback_data": f"yetki:g:{gid}"}]]}
        if not (e_msg(str(uid), mid, metin, mup=mup) or {}).get("ok"):
            s_msg(str(uid), metin, mup=mup)
        cevap()
        return
    if data.startswith("yetki:silmenu:"):
        gid = data.split(":", 2)[2]
        if not yetki_sil_menu(uid, gid, mid):
            cevap("⚠️ Yetkili listesi boş.", True)
        else:
            cevap()
        return
    if data.startswith("yetki:sil:"):
        try:
            _, _, gid, hedef = data.split(":", 3)
        except Exception:
            cevap()
            return
        if not admin_mi(gid, uid):
            cevap("🚫 Sadece grup yöneticileri yetki kaldırabilir.", True)
            return
        liste = yetkililer.get(gid)
        if isinstance(liste, dict) and hedef in liste:
            del liste[hedef]
            yetkililer[gid] = liste
            v_kaydet(AUTH_FILE, yetkililer)
            if not yetki_sil_menu(uid, gid, mid):
                yetki_grup_panel(uid, gid, mid)
            cevap(f"❌ {hedef} yetkisi kaldırıldı.")
        else:
            cevap("⚠️ Kullanıcı listede bulunamadı.", True)
        return
    cevap()


def yetki_metin_isle(uid, cid, txt, mid=None):
    """DM'de bekleyen '@kullanıcıadı' girişini işler. İşlediyse True döner."""
    if txt.startswith("/"):
        return False
    gid = _yetki_gecerli_mi(uid)
    if not gid or int(cid) <= 0:
        return False
    hedef = txt.strip()
    if not hedef.startswith("@"):
        _yetki_bekleyen[str(uid)] = {"gid": gid, "ts": time.time()}
        s_msg(cid, "⚠️ Lütfen <b>@kullanıcıadı</b> biçiminde yazın.\n"
                   "Örnek: <code>@ahmet</code>")
        return True
    if mid:
        try:
            d_msg(cid, mid)
        except Exception:
            pass
    _yetki_bekleyen.pop(str(uid), None)
    liste = yetkililer.get(gid)
    if not isinstance(liste, dict):
        liste = {}
    liste[hedef.lower()] = True
    yetkililer[gid] = liste
    v_kaydet(AUTH_FILE, yetkililer)
    s_msg(cid, f"✅ <b>{html_t(hedef)}</b> yetkilendirildi.")
    yetki_grup_panel(uid, gid)
    return True


# ─────────────────────────────────────────────────────────────
# DM BUTON PANELLERİ (komut yazmadan kullanım)
# ─────────────────────────────────────────────────────────────

_dm_bekleyen = {}   # uid -> {"tur": "grup"|"kazanan", "ts": zaman}


def dm_panel(uid, metin, mup, mid=None, onizleme_kapali=False):
    """DM panelini düzenler; olmazsa yeni mesaj gönderir.

    onizleme_kapali=True: metindeki gömme bağlantıların ön izlemesi kapatılır
    (v2.77 — kişisel kazananlar listesinde t.me linki ön izleme çıkarmasın)."""
    if mid:
        r = e_msg(str(uid), mid, metin, mup=mup, onizleme_kapali=onizleme_kapali)
        if r and r.get("ok"):
            return r
    return s_msg(str(uid), metin, mup=mup, onizleme_kapali=onizleme_kapali)


# ─────────────────────────────────────────────────────────────
# YENİ ÇEKİLİŞ BİLDİRİMLERİ (DM aboneliği)
# ─────────────────────────────────────────────────────────────

def bildirim_aboneler():
    """Bildirim abonesi kullanıcı ID'lerini (tekrarsız) döndürür."""
    v = v_yukle(NOTIFY_FILE)
    if isinstance(v, list):
        idler = v
    elif isinstance(v, dict):
        idler = v.get("idler") or []
    else:
        idler = []
    out = []
    for x in idler:
        s = str(x).strip()
        if s and s not in out:
            out.append(s)
    return out


def bildirim_abone_mi(uid):
    try:
        return str(uid) in bildirim_aboneler()
    except Exception:
        return False


def bildirim_ayarla(uid, ac):
    """Bildirim aboneliğini açar/kapatır; yeni durumu döndürür."""
    uid = str(uid)
    idler = bildirim_aboneler()
    if ac and uid not in idler:
        idler.append(uid)
    elif not ac and uid in idler:
        idler = [x for x in idler if x != uid]
    v_kaydet(NOTIFY_FILE, {"idler": idler})
    return bool(ac)


def bildirim_panel(uid, mid=None):
    acik = bildirim_abone_mi(uid)
    if acik:
        durum = "🔔 <b>Açık</b> — yeni çekilişler başladığında DM'den haber alırsınız."
        satirlar = [[{"text": "🔕 Bildirimleri kapat", "callback_data": "bld:kapat"}]]
    else:
        durum = "🔕 <b>Kapalı</b> — yeni çekiliş bildirimleri gönderilmiyor."
        satirlar = [[{"text": "🔔 Bildirimleri aç", "callback_data": "bld:ac"}]]
    satirlar.append([{"text": "⬅️ Geri", "callback_data": "panel:menu"}])
    metin = ("🔔 <b>Çekiliş bildirimleri</b>\n\n"
             f"{durum}\n\n"
             "Bildirim açıkken botun yayınladığı her yeni çekiliş için DM'den "
             "kısa bir bilgi alırsınız. İstediğiniz zaman kapatabilirsiniz; "
             "tercihiniz hatırlanır.")
    return dm_panel(uid, metin, {"inline_keyboard": satirlar}, mid)


def _bildirim_metni(d, gid):
    ad = cekilis_adi_al(d, gid)
    w = int(d.get("w", 1) or 1)
    b = int(d.get("b", 0) or 0)
    if float(d.get("end") or 0) > 0:
        bitis = datetime.fromtimestamp(d["end"]).strftime("%d.%m.%Y %H:%M")
    else:
        bitis = "Manuel"
    kazanan = str(w) + (f" (+{b} yedek)" if b else "")
    metin = (f"🔔 <b>Yeni çekiliş başladı!</b>\n\n"
             f"🎁 <b>{html_t(ad)}</b>\n"
             f"🏆 <b>Kazanan:</b> {kazanan}\n"
             f"⏱ <b>Bitiş:</b> {bitis}"
             f"{sponsor_satiri(d)}\n\n"
             "Katılmak için gruptaki çekiliş mesajını kullanın.")
    satirlar = []
    link = None
    try:
        link = mesaj_linki(gid, cekilis_mesaj_id(d, gid))
    except Exception:
        link = None
    if link:
        satirlar.append([{"text": "🔗 Çekilişe Git", "url": link}])
    satirlar.append([{"text": "🔕 Bildirimleri kapat", "callback_data": "bld:kapat"}])
    return metin, {"inline_keyboard": satirlar}


def bildirim_duyur(d, sahip=None, varsayilan=None):
    """Yeni çekilişi abonelere DM'den duyurur. Arka plan iş parçacığında çağrılır."""
    if not d:
        return 0
    try:
        aboneler = bildirim_aboneler()
    except Exception:
        return 0
    if not aboneler:
        return 0
    gid = str(varsayilan or d.get("ana") or "")
    try:
        metin, mup = _bildirim_metni(d, gid)
    except Exception:
        return 0
    gonderilen, silinecek = 0, []
    for a in aboneler:
        if sahip is not None and str(a) == str(sahip):
            continue
        try:
            r = s_msg(a, metin, mup=mup)
        except Exception:
            r = None
        if r and r.get("ok"):
            gonderilen += 1
        elif r and not r.get("ok"):
            desc = str(r.get("description", "")).lower()
            if ("blocked" in desc or "chat not found" in desc
                    or "peer_id_invalid" in desc or "user is deactivated" in desc):
                silinecek.append(a)
        time.sleep(0.05)
    if silinecek:
        try:
            v_kaydet(NOTIFY_FILE, {"idler": [x for x in aboneler if x not in silinecek]})
        except Exception:
            pass
    return gonderilen


def bildirim_yayinla(d, sahip=None, varsayilan=None):
    """Duyuruyu ana döngüyü bloklamadan arka planda başlatır."""
    try:
        threading.Thread(target=bildirim_duyur, args=(d, sahip, varsayilan),
                         daemon=True).start()
    except Exception:
        pass


def bildirim_callback(cb, cid, uid):
    data = cb.get("data", "")
    mid = (cb.get("message") or {}).get("message_id")

    def cevap(text=None, alert=False):
        threading.Thread(target=api, args=("answerCallbackQuery", {
            "callback_query_id": cb["id"], "text": text or "",
            "show_alert": alert})).start()

    if int(cid) <= 0:
        cevap("Bu menü DM'de kullanılır.", True)
        return
    if data == "bld:ac":
        bildirim_ayarla(uid, True)
        cevap("🔔 Bildirimler açıldı.")
    elif data == "bld:kapat":
        bildirim_ayarla(uid, False)
        cevap("🔕 Bildirimler kapatıldı.")
    elif data != "bld:menu":
        cevap()
        return
    else:
        cevap()
    bildirim_panel(uid, mid)


# ─────────────────────────────────────────────────────────────
# SÜRÜM DUYURUSU (Telegram kanalına otomatik paylaşım)
# ─────────────────────────────────────────────────────────────

def duyuru_kanal():
    """Duyuru kanalı: DATA_DIR/duyuru_kanal.txt varsa onu, yoksa sabiti kullanır."""
    try:
        yol = os.path.join(DATA_DIR, "duyuru_kanal.txt")
        with open(yol, encoding="utf-8") as f:
            t = f.read().strip()
        if t:
            return t
    except Exception:
        pass
    return DUYURU_KANAL


def duyuru_surum_link():
    """Geçerli sürümün GitHub sürüm (Release) bağlantısı."""
    return f"https://github.com/{GITHUB_REPO}/releases/tag/v{SURUM}"


def duyuru_gorsel():
    """Sürüm duyurusu görseli: DUYURU_GORSEL sabitse o, yoksa sürüme özel kart."""
    sabit = str(DUYURU_GORSEL or "").strip()
    if sabit:
        return sabit
    return (f"https://raw.githubusercontent.com/{GITHUB_REPO}/master/"
            f"assets/duyuru/v{SURUM}.jpg")


def duyuru_metni():
    """Kanal duyurusu: kısa ve öz. Boş satır, alt bilgi ve madde şişkinliği yok."""
    baslik = str(SURUM_DUYURU.get("baslik") or "").strip()
    ozet = str(SURUM_DUYURU.get("ozet") or "").strip()
    maddeler = [str(m).strip() for m in (SURUM_DUYURU.get("maddeler") or []) if str(m).strip()]
    link = duyuru_surum_link()
    satirlar = [f"🚀 Yeni sürüm: v{SURUM}"]
    if baslik:
        satirlar.append(baslik)
    if ozet:
        satirlar.append(ozet)
    satirlar.extend(f"• {m}" for m in maddeler)
    satirlar.append(f'🔗 <a href="{link}">Sürüm notları ve değişiklikler</a>')
    uname = bot_kullanici_adi()
    if uname:
        satirlar.append(f"@{uname}")
    return "\n".join(satirlar)


def duyuru_butonlari():
    """Sürüm duyurusu butonları: bot linki metinde @kullanıcıadı olarak verilir (v2.92)."""
    satirlar = []
    if GRUP_LINK.startswith("http"):
        satirlar.append([{"text": "💬 Destek Grubu", "url": GRUP_LINK}])
    return {"inline_keyboard": satirlar} if satirlar else None


def duyuru_paylasim_turu():
    """Sürüm duyurusu türü: ozellik / duzeltme / bakim / genel."""
    return str(SURUM_DUYURU.get("tur") or "").strip().lower()


def duyuru_otomatik_paylasilir_mi():
    """Otomatik kanal duyurusu yalnızca yeni özellik sürümlerinde yapılır (v2.86)."""
    return duyuru_paylasim_turu() in DUYURU_OTOMATIK_TURLER


def duyuru_gonder(zorla=False, onceki_sil=False):
    """Sürüm duyurusunu kanala gönderir. Dönüş: (ok, mesaj).
    zorla=False ise aynı sürüm için daha önce gönderilmişse tekrar göndermez
    ve yalnızca tur='ozellik' sürümlerinde otomatik paylaşım yapar.
    zorla=True (elle) ise türden bağımsız gönderir.
    onceki_sil=True ise önceki duyuru mesajı (DUYURU_FILE'daki mid) silinmeye çalışılır."""
    if not SURUM_DUYURU.get("baslik") and not SURUM_DUYURU.get("maddeler"):
        return False, "Duyuru içeriği tanımlı değil."
    if not zorla and not duyuru_otomatik_paylasilir_mi():
        return False, (f"ℹ️ v{SURUM} ({duyuru_paylasim_turu() or 'tur yok'}) "
                       "otomatik duyuru kapsamında değil; kanala paylaşılmadı.")
    durum = v_yukle(DUYURU_FILE)
    if not isinstance(durum, dict):
        durum = {}
    if not zorla and str(durum.get("son_surum") or "") == SURUM:
        return False, f"v{SURUM} duyurusu zaten gönderildi."

    kanal = duyuru_kanal()
    eski_mid = durum.get("mid") if onceki_sil else None
    eski_kanal = (durum.get("kanal") or kanal) if onceki_sil else kanal
    metin = duyuru_metni()
    mup = duyuru_butonlari()
    r = None
    gorsel = duyuru_gorsel()
    if gorsel and onceki_sil:
        gorsel = gorsel + ("&" if "?" in gorsel else "?") + "r=" + str(int(time.time()))
    if gorsel:
        v = {"chat_id": kanal, "photo": gorsel, "caption": metin, "parse_mode": "HTML"}
        if mup:
            v["reply_markup"] = mup
        r = api("sendPhoto", v)
    if not (r and r.get("ok")):
        v = {"chat_id": kanal, "text": metin, "parse_mode": "HTML"}
        if mup:
            v["reply_markup"] = mup
        r = api("sendMessage", v)
    if r and r.get("ok"):
        _res = r.get("result")
        mid = _res.get("message_id") if isinstance(_res, dict) else None
        v_kaydet(DUYURU_FILE, {"son_surum": SURUM, "ts": time.time(),
                               "kanal": kanal, "mid": mid})
        if onceki_sil and eski_mid and str(eski_mid) != str(mid or ""):
            try:
                api("deleteMessage", {"chat_id": eski_kanal, "message_id": eski_mid})
            except Exception:
                pass
        hata_logla(f"Duyuru gönderildi: v{SURUM} -> {kanal}")
        return True, f"✅ v{SURUM} duyurusu kanala gönderildi."

    sebep = str((r or {}).get("description") or "bilinmeyen hata")
    hata_logla(f"Duyuru gönderilemedi (v{SURUM} -> {kanal}): {sebep}")
    if not zorla and str(durum.get("son_deneme") or "") != SURUM:
        durum["son_deneme"] = SURUM
        try:
            v_kaydet(DUYURU_FILE, durum)
        except Exception:
            pass
        for s in sahipler():
            try:
                s_msg(s, "⚠️ <b>Sürüm duyurusu gönderilemedi.</b>\n\n"
                         f"🔖 Sürüm: <b>v{SURUM}</b>\n"
                         f"📣 Kanal: <code>{html_t(kanal)}</code>\n"
                         f"❗ Sebep: {html_t(sebep)}\n\n"
                         "Botun bu kanalda <b>yönetici</b> ve mesaj gönderme "
                         "yetkisi olduğundan emin olun.")
            except Exception:
                pass
    return False, f"⚠️ Duyuru gönderilemedi: {sebep}"


def duyuru_otomatik_baslat():
    """Bot açılışında sürüm duyurusunu arka planda bir kez dener.
    Yalnızca yeni özellik (tur='ozellik') sürümlerinde otomatik paylaşır (v2.86)."""
    if not SURUM_DUYURU.get("baslik") and not SURUM_DUYURU.get("maddeler"):
        return
    if not duyuru_otomatik_paylasilir_mi():
        return

    def _islet():
        time.sleep(5)
        try:
            duyuru_gonder(False)
        except Exception as e:
            hata_logla(f"Duyuru hatası: {e}")

    try:
        threading.Thread(target=_islet, daemon=True).start()
    except Exception:
        pass


def dm_ana_menu(uid, mid=None, metin=None):
    satirlar = [
        [{"text": "🇹🇷 Türkçe", "callback_data": "lang:tr"},
         {"text": "🇬🇧 English", "callback_data": "lang:en"}],
        [{"text": "➕ Yeni Çekiliş", "callback_data": "wiz:yeni"}],
        [{"text": "📋 Çekilişlerim", "callback_data": "panel:cekilisler"},
         {"text": "🏆 Kazananlarım", "callback_data": "kl:menu"}],
        [{"text": "👥 Gruplarım", "callback_data": "gp:menu"},
         {"text": "🛡 Yetki Yönetimi", "callback_data": "yetki:menu"}],
        [{"text": "📊 Bot Durumu", "callback_data": "panel:durum"},
         {"text": "❓ Nasıl Kullanılır?", "callback_data": "wiz:komut"}],
        [{"text": "💡 Ayet / Söz Öner", "callback_data": "onr:menu"},
         {"text": "🔔 Bildirimler", "callback_data": "bld:menu"}]
    ]
    if bot_sahibi_mi(uid):
        satirlar.append([{"text": "🔧 Bot Yönetimi", "callback_data": "bys:menu"}])
    if GRUP_LINK.startswith("http"):
        satirlar.append([{"text": "💬 Destek Grubuna Katıl", "url": GRUP_LINK}])
    metin = metin or ("🤖 <b>Çekiliş Botu</b>\n\n"
                      "Tüm işlemler butonlarla yapılır; komut yazmanıza gerek yok.\n"
                      "Aşağıdan bir işlem seçin.")
    return dm_panel(uid, metin, {"inline_keyboard": satirlar}, mid)


def _cekilis_kaydi(cid):
    """(kayıt, aktif_mi) döndürür; yoksa (None, None)."""
    cid = str(cid)
    if cid in c_data and not c_data[cid].get("bitti"):
        return c_data[cid], True
    son = v_yukle(SONUC_FILE)
    if cid in son:
        return son[cid], False
    return None, None


def cekilis_duzenle_panel(uid, cid, mid=None):
    """Aktif çekilişin düzenlenebilir alanlarını gösterir."""
    cid = str(cid)
    d = c_data.get(cid)
    if not d or d.get("bitti"):
        return dm_panel(uid, "⚠️ Aktif çekiliş bulunamadı.",
                        {"inline_keyboard": [[{"text": "⬅️ Geri",
                                               "callback_data": "panel:cekilisler"}]]}, mid)
    if str(d.get("owner")) != str(uid) and not bot_sahibi_mi(uid):
        return dm_panel(uid, "🚫 Bu çekilişi yalnızca başlatan kişi düzenleyebilir.",
                        {"inline_keyboard": [[{"text": "⬅️ Geri",
                                               "callback_data": "panel:cekilisler"}]]}, mid)
    ad = cekilis_adi_al(d, cid)
    if float(d.get("end") or 0) > 0:
        bitis = datetime.fromtimestamp(d["end"]).strftime("%d.%m.%Y %H:%M")
    else:
        bitis = "Manuel"
    limit = int(d.get("limit", 0) or 0)
    limit_txt = f"{limit} kişi" if limit else "Limitsiz"
    satirlar = [
        [{"text": "⏱ Bitişi değiştir", "callback_data": f"cke:sure:{cid}"},
         {"text": "🎯 Katılım hedefi", "callback_data": f"cke:alan:{cid}:limit"}],
        [{"text": f"🏆 Asıl kazanan ({int(d.get('w', 1) or 1)})",
          "callback_data": f"cke:alan:{cid}:w"},
         {"text": f"🎖 Yedek ({int(d.get('b', 0) or 0)})",
          "callback_data": f"cke:alan:{cid}:b"}],
        [{"text": "🌱 Söz / ayet", "callback_data": f"cke:alan:{cid}:soz"},
         {"text": "🤝 Sponsor", "callback_data": f"cke:alan:{cid}:sponsor"}],
        [{"text": "➕ Grup Ekle", "callback_data": f"cge:{cid}"}],
        [{"text": "⬅️ Detay", "callback_data": f"cdet:{cid}"}],
    ]
    metin = (f"✏️ <b>Aktif çekilişi düzenle</b>\n\n"
             f"🎁 <b>{html_t(ad)}</b>\n"
             f"🏆 <b>Asıl:</b> {int(d.get('w', 1) or 1)} | "
             f"🎖 <b>Yedek:</b> {int(d.get('b', 0) or 0)}\n"
             f"⏱ <b>Bitiş:</b> {bitis}\n"
             f"🎯 <b>Katılım hedefi:</b> {limit_txt}\n"
             f"👥 <b>Katılımcı:</b> {katilim_sayisi(d)} kişi\n"
             f"{sponsor_satiri(d)}\n"
             f"🌱 <b>Söz:</b> {html_t(soz_kisa(soz_guvenli(d.get('soz')) or '—', 80))}\n\n"
             "Değiştirmek istediğiniz alanı seçin.")
    return dm_panel(uid, metin, {"inline_keyboard": satirlar}, mid)


def cekilis_duzenle_uygula(uid, cid, alan, deger):
    """Aktif çekilişte bir alanı günceller. Dönüş: (ok, mesaj)."""
    cid = str(cid)
    d = c_data.get(cid)
    if not d or d.get("bitti"):
        return False, "⚠️ Aktif çekiliş bulunamadı."
    if str(d.get("owner")) != str(uid) and not bot_sahibi_mi(uid):
        return False, "🚫 Bu çekilişi yalnızca başlatan kişi düzenleyebilir."

    deger = " ".join(str(deger or "").split())
    w = int(d.get("w", 1) or 1)
    b = int(d.get("b", 0) or 0)
    limit = int(d.get("limit", 0) or 0)
    sil_isaretleri = ("sil", "-", "yok", "kaldır", "kaldir", "temizle")

    if alan == "w":
        try:
            n = int(deger)
            if not (1 <= n <= 50):
                raise ValueError
        except Exception:
            return False, "⚠️ Asıl kazanan sayısı 1 ile 50 arasında olmalı."
        if limit and n + b > limit:
            return False, f"⚠️ Asıl + yedek ({n + b}) katılım hedefini ({limit}) aşamaz."
        d["w"] = n
        mesaj = f"✅ Asıl kazanan sayısı <b>{n}</b> olarak güncellendi."
    elif alan == "b":
        try:
            n = int(deger)
            if not (0 <= n <= 50):
                raise ValueError
        except Exception:
            return False, "⚠️ Yedek kazanan sayısı 0 ile 50 arasında olmalı."
        if limit and w + n > limit:
            return False, f"⚠️ Asıl + yedek ({w + n}) katılım hedefini ({limit}) aşamaz."
        d["b"] = n
        mesaj = f"✅ Yedek kazanan sayısı <b>{n}</b> olarak güncellendi."
    elif alan == "limit":
        try:
            n = int(deger)
            if n < 0:
                raise ValueError
        except Exception:
            return False, "⚠️ Katılım hedefi 0 veya daha büyük bir sayı olmalı."
        if n and n < w + b:
            return False, f"⚠️ Katılım hedefi en az <b>{w + b}</b> olmalı."
        if n and n < katilim_sayisi(d):
            return False, (f"⚠️ Şu an <b>{katilim_sayisi(d)}</b> katılımcı var; "
                           "hedef bundan küçük olamaz.")
        d["limit"] = n
        mesaj = ("✅ Katılım hedefi kaldırıldı (limitsiz)." if n == 0
                 else f"✅ Katılım hedefi <b>{n}</b> kişi olarak güncellendi.")
    elif alan == "soz":
        if deger.lower() in sil_isaretleri:
            d["soz"] = ""
            mesaj = "✅ Söz / ayet kaldırıldı."
        else:
            if len(deger) > 400:
                return False, "⚠️ Söz metni en fazla 400 karakter olabilir."
            bulunan = soz_ara(deger)
            # v2.73: söz alanına serbest metin yazılamaz. Yalnızca botun
            # kayıtlı ayet/hadis/özdeyiş listesindeki bir söz seçilebilir.
            if not bulunan:
                return False, ("❌ <b>Bu söz botta kayıtlı değil.</b>\n"
                               "Söz alanı yalnızca botun kendi listesinden seçilebilir.\n"
                               "Bir parçasını yazıp arayın (örn. <code>Nisâ 34</code>) "
                               "veya boş bırakın.")
            d["soz"] = bulunan["metin"]
            mesaj = "✅ Söz / ayet güncellendi."
    elif alan == "sponsor":
        if deger.lower() in sil_isaretleri:
            d["sponsor"] = ""
            mesaj = "✅ Sponsor kaldırıldı."
        else:
            if len(deger) > 80:
                return False, "⚠️ Sponsor bilgisi en fazla 80 karakter olabilir."
            d["sponsor"] = deger
            mesaj = "✅ Sponsor güncellendi."
    elif alan == "uzat":
        try:
            n = int(deger)
            if not (1 <= n <= 43200):
                raise ValueError
        except Exception:
            return False, "⚠️ Süre 1 ile 43200 dakika (30 gün) arasında olmalı."
        temel = max(time.time(), float(d.get("end") or 0))
        d["end"] = temel + n * 60
        mesaj = (f"✅ Bitiş <b>{n} dakika</b> uzatıldı. "
                 f"Yeni bitiş: {datetime.fromtimestamp(d['end']).strftime('%d.%m.%Y %H:%M')}")
    elif alan == "tarih":
        try:
            hedef = datetime.strptime(deger, "%d.%m.%Y %H:%M")
            if hedef.timestamp() <= time.time():
                raise ValueError
        except Exception:
            return False, "⚠️ Geçersiz tarih. Gelecekte bir tarih girin: <code>25.05.2027 14:00</code>"
        d["end"] = hedef.timestamp()
        mesaj = f"✅ Bitiş: <b>{hedef.strftime('%d.%m.%Y %H:%M')}</b>"
    else:
        return False, "⚠️ Bilinmeyen alan."

    v_kaydet(DATA_FILE, c_data)
    try:
        panelleri_yenile(d)
    except Exception:
        pass
    return True, mesaj


def cekilis_duzenle_sure_panel(uid, cid, mid=None):
    """Aktif çekiliş için bitiş süresi düzenleme paneli."""
    cid = str(cid)
    d = c_data.get(cid)
    if not d or d.get("bitti"):
        return dm_panel(uid, "⚠️ Aktif çekiliş bulunamadı.",
                        {"inline_keyboard": [[{"text": "⬅️ Geri",
                                               "callback_data": "panel:cekilisler"}]]}, mid)
    if float(d.get("end") or 0) > 0:
        mevcut = datetime.fromtimestamp(d["end"]).strftime("%d.%m.%Y %H:%M")
    else:
        mevcut = "Manuel (süre sınırı yok)"
    satirlar = [
        [{"text": "+30 dk", "callback_data": f"cke:uzat:{cid}:30"},
         {"text": "+1 saat", "callback_data": f"cke:uzat:{cid}:60"},
         {"text": "+3 saat", "callback_data": f"cke:uzat:{cid}:180"}],
        [{"text": "+1 gün", "callback_data": f"cke:uzat:{cid}:1440"},
         {"text": "+7 gün", "callback_data": f"cke:uzat:{cid}:10080"}],
        [{"text": "✍️ Tarih gir", "callback_data": f"cke:man:{cid}"}],
        [{"text": "⬅️ Geri", "callback_data": f"cke:{cid}"}],
    ]
    return dm_panel(uid, f"⏱ <b>Bitişi değiştir</b>\n\n"
                         f"Mevcut bitiş: <b>{mevcut}</b>\n\n"
                         "Süre eklemek için bir butona basın veya yeni bitiş tarihini girin.",
                    {"inline_keyboard": satirlar}, mid)


def cekilis_duzenle_alan_sor(uid, cid, alan, mid=None):
    """Düzenlenecek alan için serbest metin ister."""
    cid = str(cid)
    d = c_data.get(cid)
    if not d or d.get("bitti"):
        return dm_panel(uid, "⚠️ Aktif çekiliş bulunamadı.",
                        {"inline_keyboard": [[{"text": "⬅️ Geri",
                                               "callback_data": "panel:cekilisler"}]]}, mid)
    sorular = {
        "w": ("🏆 <b>Asıl kazanan sayısı</b>", "1 ile 50 arasında bir sayı yazın. Örnek: <code>3</code>"),
        "b": ("🎖 <b>Yedek kazanan sayısı</b>", "0 ile 50 arasında bir sayı yazın. Örnek: <code>2</code>"),
        "limit": ("🎯 <b>Katılım hedefi</b>",
                  "Bir sayı yazın. <code>0</code> yazarsanız limit kaldırılır."),
        "soz": ("🌱 <b>Söz / ayet</b>",
                "Yalnızca botun kayıtlı listesindeki sözler seçilebilir; "
                "serbest metin kabul edilmez. Sözün bir parçasını yazın"
                + (f" (örn. {soz_ornek_metni(1)})" if soz_ornek_metni(1) else "")
                + ".\nKaldırmak için <code>sil</code> yazın."),
        "sponsor": ("🤝 <b>Sponsor</b>",
                    "Sponsor metnini yazın (en fazla 80 karakter).\n"
                    "Kaldırmak için <code>sil</code> yazın."),
    }
    if alan not in sorular:
        return cekilis_duzenle_panel(uid, cid, mid)
    _dm_bekleyen[str(uid)] = {"tur": "duzen", "cid": cid, "alan": alan, "ts": time.time()}
    baslik, aciklama = sorular[alan]
    return dm_panel(uid, f"{baslik}\n\n{aciklama}",
                    {"inline_keyboard": [[{"text": "⬅️ Geri",
                                           "callback_data": f"cke:{cid}"}]]}, mid)


def cekilis_grup_ekle_panel(uid, cid, mid=None):
    """Aktif çekilişe sonradan grup/kanal ekleme listesini gösterir."""
    cid = str(cid)
    d = c_data.get(cid)
    geri = {"inline_keyboard": [[{"text": "⬅️ Geri", "callback_data": f"cdet:{cid}"}]]}
    if not d or d.get("bitti"):
        return dm_panel(uid, "⚠️ Aktif çekiliş bulunamadı.", geri, mid)
    if str(d.get("owner")) != str(uid) and not bot_sahibi_mi(uid):
        return dm_panel(uid, "🚫 Bu çekilişi yalnızca başlatan kişi düzenleyebilir.", geri, mid)

    _un = (str(d.get("own_name") or "")).strip()
    _un = _un[1:] if _un.startswith("@") else None
    mevcut = {str(x) for x in cekilis_cidleri(d, cid)}
    adaylar = {}
    for c, info in list(gruplar_db.items()):
        if isinstance(info, dict) and str(c) not in mevcut:
            adaylar[str(c)] = {"ad": info.get("ad"), "son": float(info.get("son", 0) or 0)}
    u_kayit = uyegruplar_db.get(str(uid))
    if isinstance(u_kayit, dict):
        for c, ts in list(u_kayit.items()):
            c = str(c)
            if c in mevcut:
                continue
            bilgi = adaylar.setdefault(c, {"ad": None, "son": 0})
            bilgi["son"] = max(bilgi["son"], float(ts or 0))

    satirlar = []
    for c, info in sorted(adaylar.items(), key=lambda x: x[1].get("son", 0), reverse=True):
        if len(satirlar) >= 15:
            break
        if c in c_data and not c_data[c].get("bitti"):
            continue                          # bu sohbette zaten aktif çekiliş var
        if not grup_yetkisi_var(c, uid, _un):
            continue
        if not bot_yonetici_mi(c):
            continue                          # panel butonu için bot yönetici olmalı
        ad = info.get("ad") or grup_adi_al(c)
        satirlar.append([{"text": f"{sohbet_emoji(c)} {str(ad)[:34]}",
                          "callback_data": f"cge:{cid}:{c}"}])

    metin = ("➕ <b>Sonradan grup/kanal ekle</b>\n\n"
             f"🎁 <b>{html_t(cekilis_adi_al(d, cid))}</b>\n\n"
             "Listeden bir sohbet seçin; çekiliş paneli orada da yayınlanır ve "
             "katılımcı havuzu ortak kalır. Yalnızca botun <b>yönetici</b> olduğu "
             "ve yetkinizin bulunduğu sohbetler listelenir.\n"
             "Mevcut katılımcılar ve bitiş süresi değişmez.")
    if not satirlar:
        metin += ("\n\n⚠️ Eklenebilecek sohbet bulunamadı. Botu gruba ekleyip yönetici "
                  "yaptıktan sonra <b>🔄 Yenile</b> ile tekrar deneyin.")
        satirlar.append([{"text": "🔄 Yenile", "callback_data": f"cge:{cid}"}])
    satirlar.append([{"text": "⬅️ Geri", "callback_data": f"cdet:{cid}"}])
    return dm_panel(uid, metin, {"inline_keyboard": satirlar}, mid)


def cekilis_grup_ekle_uygula(uid, cid, hedef):
    """Seçilen sohbete çekiliş panelini yayınlar. Dönüş: (ok, mesaj)."""
    cid, hedef = str(cid), str(hedef)
    d = c_data.get(cid)
    if not d or d.get("bitti"):
        return False, "⚠️ Aktif çekiliş bulunamadı."
    if str(d.get("owner")) != str(uid) and not bot_sahibi_mi(uid):
        return False, "🚫 Bu çekilişi yalnızca başlatan kişi düzenleyebilir."
    if hedef in {str(x) for x in cekilis_cidleri(d, cid)}:
        return False, "⚠️ Bu sohbet çekilişe zaten ekli."
    if hedef in c_data and not c_data[hedef].get("bitti"):
        return False, "⚠️ Bu sohbette zaten aktif bir çekiliş var."
    if not grup_yetkisi_var(hedef, uid):
        return False, "🚫 Bu sohbette çekiliş yayınlama yetkiniz yok."
    if not bot_yonetici_mi(hedef):
        return False, "🚫 Bot bu sohbette yönetici değil; panele katılım butonu eklenemez."

    mid = cekilis_panel_yayinla(d, hedef)
    if not mid:
        return False, "⚠️ Panel gönderilemedi. Botun mesaj gönderme yetkisi olduğundan emin olun."
    cids = d.setdefault("cids", [])
    if hedef not in cids:
        cids.append(hedef)
    d.setdefault("msgs", {})[hedef] = mid
    v_kaydet(DATA_FILE, c_data)
    grup_kaydet(hedef)
    return True, (f"✅ <b>{html_t(grup_adi_al(hedef))}</b> çekilişe eklendi. "
                  "Panel orada yayınlandı.")


def _cekilis_detay_cekilis_islem_satirlari(d, cid, uid, aktif, baglantilar=None, onayli=None):
    """Çekiliş İşlemleri alt paneli buton satırları (Geri hariç)."""
    if baglantilar is None:
        baglantilar = cekilis_grup_linkleri(d, cid)
    if onayli is None:
        onayli = set(str(x) for x in (d.get("onaylanan_idler") or d.get("onaylananlar") or []))
    satirlar = []
    if aktif:
        satirlar.append([{"text": "✏️ Düzenle", "callback_data": f"cke:{cid}"},
                         {"text": "➕ Grup Ekle", "callback_data": f"cge:{cid}"}])
        satirlar.append([{"text": "⏹ Çekilişi Bitir", "callback_data": f"ckb:{cid}"}])
    elif not (d.get("kargo_teslim") or d.get("arsiv")):
        # v2.81: yedek (rezerv) kazanan kalmış olsa da teslim/bitirme
        # yapılabilir; yalnızca onay bekleyen asıl kazanan engeller.
        if d.get("asil"):
            satirlar.append([{"text": "🏆 Asıl Kazananı Onayla",
                              "callback_data": f"kon:{cid}:asil"}])
        if not d.get("tamamlandi"):
            if d.get("yedek"):
                satirlar.append([{"text": "🎖️ Yedek Kazananı Onayla",
                                  "callback_data": f"kon:{cid}:yedek"}])
            if not d.get("asil") and (onayli or not d.get("yedek")):
                satirlar.append([{"text": "✅ Çekilişi Tamamla",
                                  "callback_data": f"kon:{cid}:tamam"}])
        if d.get("havuz"):
            satirlar.append([{"text": "🔄 Yeniden Kura", "callback_data": f"ckk:{cid}"}])
    satirlar.append([{"text": "🛑 Çekilişi İptal Et", "callback_data": f"cki:{cid}"}])
    if len(baglantilar) <= 1:
        _tek = baglantilar[0][2] if baglantilar else None
        if _tek:
            satirlar.append([{"text": "🔗 Gruba Git", "url": _tek}])
    return satirlar


def _cekilis_detay_kargo_islem_satirlari(d, cid, uid):
    """Kargo İşlemleri alt paneli buton satırları (Geri hariç)."""
    satirlar = []
    # v3.01: 'Kargo Teslim Ettim' butonu ancak kargo bilgisi kazanana gönderildikten
    # sonra görünür; grupta /kargoteslim komutu bu şarta bakmaz.
    if (not (d.get("kargo_teslim") or d.get("arsiv"))
            and kargo_teslim_hazir_mi(cid)):
        onayli = set(str(x) for x in (d.get("onaylanan_idler") or d.get("onaylananlar") or []))
        if onayli and not d.get("asil"):
            satirlar.append([{"text": "📦 Kargo Teslim Ettim", "callback_data": f"ckm:{cid}"}])
    if str(d.get("owner")) == str(uid):
        # v2.68/v2.99: görsel + barkod adımı için kalıcı butonlar (DM mesajı silinse de erişilir)
        satirlar.extend(kargo_gorsel_butonlari(cid, uid))
        # v3.03: kargo mesajı gönderilmiş kayıtlar için güncelleme butonları
        satirlar.extend(kargo_mesaj_guncelle_butonlari(cid, uid))
        # v2.87: kargo bilgisi beklenen kazananlar için hatırlatma butonları
        _hat_metin, _hat_btn = kargo_hatirlatma_alani(cid, uid)
        satirlar.extend(_hat_btn)
    return satirlar


def cekilis_detay_panel(uid, cid, mid=None):
    cid = str(cid)
    d, aktif = _cekilis_kaydi(cid)
    geri = {"inline_keyboard": [[{"text": "⬅️ Geri", "callback_data": "panel:cekilisler"}]]}
    if not d:
        return dm_panel(uid, "⚠️ Çekiliş bulunamadı.", geri, mid)
    if str(d.get("owner")) != str(uid) and not bot_sahibi_mi(uid):
        return dm_panel(uid, "🚫 Bu çekiliş size ait değil.", geri, mid)

    ad = cekilis_adi_al(d, cid)
    baglantilar = cekilis_grup_linkleri(d, cid)
    satir = [f"🎁 <b>{html_t(ad)}</b>"]
    if len(baglantilar) > 1:
        # Birden fazla grupta yayınlanan çekilişte grup adları gömme (satır içi)
        # bağlantı olarak listelenir; tek "Gruba Git" butonu yerine hepsi görünür.
        satir.append("👥 <b>Gruplar:</b>")
        for _gc, _gad, _glink in baglantilar:
            satir.append("• " + (f'<a href="{_glink}">{html_t(_gad)}</a>'
                                 if _glink else html_t(_gad)))
    elif baglantilar:
        satir.append(f"👥 <b>Grup:</b> {html_t(baglantilar[0][1])}")
    else:
        satir.append("👥 <b>Grup:</b> —")
    if aktif:
        k_say = (len(d.get("users", {})) + len(d.get("yeni_users", {}))
                 + len(d.get("eski_users", {})))
        satir.append("⏳ <b>Durum:</b> Devam ediyor")
        satir.append(f"👥 <b>Katılımcı:</b> {k_say} kişi")
        # v2.74: sonradan gelenler ayarı + sayısı (yalnızca sahibin ekranında)
        _gec = d.get("gec_katilim")
        _gec = True if _gec is None else bool(_gec)
        _ny = len(d.get("yeni_users", {}) or {})
        satir.append(f"🚪 <b>Sonradan gelenler:</b> {_ny} kişi · "
                     + ("✅ Evet" if _gec else "🚫 Hayır (en sonda)"))
        if float(d.get("end") or 0) > 0:
            satir.append("🕒 <b>Bitiş:</b> "
                         + datetime.fromtimestamp(d["end"]).strftime("%d.%m.%Y %H:%M"))
        else:
            satir.append("🕒 <b>Bitiş:</b> Manuel")
    else:
        if d.get("kargo_teslim") or d.get("arsiv"):
            satir.append("📦 <b>Durum:</b> Kargo teslim edildi (arşiv)")
            _kanit = str(d.get("kargo_link") or "")
            if _kanit:
                satir.append(f'🔗 <b>Kargo teslim kanıtı:</b> '
                             f'<a href="{html_ozellik(_kanit)}">Mesaja git</a>')
        else:
            _em, _lb = cekilis_asama(cid, d)
            satir.append(f"{_em} <b>Durum:</b> {html_t(_lb)}")
        onayli = set(str(x) for x in (d.get("onaylanan_idler") or d.get("onaylananlar") or []))
        satir.append(f"🏆 <b>Onaylanan kazanan:</b> {len(onayli)} kişi")
        if not (d.get("kargo_teslim") or d.get("arsiv")) and d.get("asil"):
            satir.append("<i>Kazananları gruptaki sonuç mesajından veya DM'ye gelen panelden onaylayın.</i>")
    _kargo_satir = kargo_durum_satirlari(cid)
    if _kargo_satir:
        satir.append("━━━━━━━━━━━━━━━━")
        satir.extend(_kargo_satir)
        # v2.87: kargo bilgisi beklenen kazananlar için son hatırlatma durumu
        if str(d.get("owner")) == str(uid):
            _hat_metin, _hat_btn = kargo_hatirlatma_alani(cid, uid)
            satir.extend(_hat_metin)
    _sp = " ".join(str(d.get("sponsor") or "").split())
    if _sp:
        satir.append(f"🤝 <b>Sponsor:</b> {html_t(_sp)}")
    _sartlar = d.get("sartlar") or []
    if _sartlar:
        satir.append("🔒 <b>Katılım şartı:</b> "
                     + ", ".join(html_t(s.get("ad", s.get("id"))) for s in _sartlar))
    # v3.00: uzun buton listesi iki kategoriye ayrıldı (Kargo / Çekiliş İşlemleri).
    satirlar = []
    if _cekilis_detay_kargo_islem_satirlari(d, cid, uid):
        satirlar.append([{"text": "📦 Kargo İşlemleri", "callback_data": f"cdk:{cid}"}])
    if _cekilis_detay_cekilis_islem_satirlari(d, cid, uid, aktif, baglantilar):
        satirlar.append([{"text": "🎁 Çekiliş İşlemleri", "callback_data": f"cdc:{cid}"}])
    satirlar.append([{"text": "⬅️ Geri", "callback_data": "panel:cekilisler"}])
    # v2.78: gömme bağlantılar (grup / kargo takip) kalsın, ön izleme çıkmasın.
    return dm_panel(uid, "📋 <b>Çekiliş Detayı</b>\n\n" + "\n".join(satir),
                    {"inline_keyboard": satirlar}, mid, onizleme_kapali=True)


def cekilis_kargo_islemleri_panel(uid, cid, mid=None):
    """Çekiliş detayındaki 'Kargo İşlemleri' alt paneli (v3.00)."""
    cid = str(cid)
    d, _aktif = _cekilis_kaydi(cid)
    geri = {"inline_keyboard": [[{"text": "⬅️ Geri", "callback_data": "panel:cekilisler"}]]}
    if not d:
        return dm_panel(uid, "⚠️ Çekiliş bulunamadı.", geri, mid)
    if str(d.get("owner")) != str(uid) and not bot_sahibi_mi(uid):
        return dm_panel(uid, "🚫 Bu çekiliş size ait değil.", geri, mid)
    ad = cekilis_adi_al(d, cid)
    satir = ["📦 <b>Kargo İşlemleri</b>", "", f"🎁 <b>{html_t(ad)}</b>"]
    _kargo_satir = kargo_durum_satirlari(cid)
    if _kargo_satir:
        satir.append("━━━━━━━━━━━━━━━━")
        satir.extend(_kargo_satir)
        if str(d.get("owner")) == str(uid):
            _hat_metin, _hat_btn = kargo_hatirlatma_alani(cid, uid)
            satir.extend(_hat_metin)
    satirlar = _cekilis_detay_kargo_islem_satirlari(d, cid, uid)
    if not satirlar:
        satir.append("")
        satir.append("ℹ️ Şu an bekleyen kargo işlemi yok.")
    satirlar.append([{"text": "⬅️ Geri", "callback_data": f"cdet:{cid}"}])
    return dm_panel(uid, "\n".join(satir), {"inline_keyboard": satirlar}, mid,
                    onizleme_kapali=True)


def cekilis_islemleri_panel(uid, cid, mid=None):
    """Çekiliş detayındaki 'Çekiliş İşlemleri' alt paneli (v3.00)."""
    cid = str(cid)
    d, aktif = _cekilis_kaydi(cid)
    geri = {"inline_keyboard": [[{"text": "⬅️ Geri", "callback_data": "panel:cekilisler"}]]}
    if not d:
        return dm_panel(uid, "⚠️ Çekiliş bulunamadı.", geri, mid)
    if str(d.get("owner")) != str(uid) and not bot_sahibi_mi(uid):
        return dm_panel(uid, "🚫 Bu çekiliş size ait değil.", geri, mid)
    ad = cekilis_adi_al(d, cid)
    satir = ["🎁 <b>Çekiliş İşlemleri</b>", "", f"🎁 <b>{html_t(ad)}</b>"]
    if aktif:
        satir.append("⏳ <b>Durum:</b> Devam ediyor")
    elif d.get("kargo_teslim") or d.get("arsiv"):
        satir.append("📦 <b>Durum:</b> Kargo teslim edildi (arşiv)")
    else:
        _em, _lb = cekilis_asama(cid, d)
        satir.append(f"{_em} <b>Durum:</b> {html_t(_lb)}")
    satirlar = _cekilis_detay_cekilis_islem_satirlari(d, cid, uid, aktif)
    satirlar.append([{"text": "⬅️ Geri", "callback_data": f"cdet:{cid}"}])
    return dm_panel(uid, "\n".join(satir), {"inline_keyboard": satirlar}, mid,
                    onizleme_kapali=True)


def cekilislerim_panel(uid, mid=None):
    liste = sahip_cekilis_listesi(uid)
    satirlar = []
    for k in liste[:20]:
        isaret = str(k["durum"]).split(" ")[0] or "🏁"
        _pin = "📌 " if k.get("oneri") else ""
        satirlar.append([{"text": f"{_pin}{isaret} {k['ad'][:32]}",
                          "callback_data": f"cdet:{k['cid']}"}])
    satirlar.append([{"text": "➕ Yeni Çekiliş", "callback_data": "wiz:yeni"}])
    satirlar.append([{"text": "⬅️ Geri", "callback_data": "panel:menu"}])
    metin = ("📋 <b>Çekilişlerim</b>\n\n"
             "Bir çekilişe dokunarak bitirebilir, iptal edebilir, yeniden kura "
             "çekebilir veya kargo teslimi yapabilirsiniz.\n"
             "Aktif çekilişlerde <b>✏️ Düzenle</b> ile süre, kazanan sayısı, "
             "katılım hedefi, söz ve sponsor değiştirilebilir.")
    if any(k.get("oneri") for k in liste):
        metin += ("\n\n📌 <i>Kazananın paylaştığı teslim fotoğrafıyla ilişkili "
                  "çekiliş en üstte gösteriliyor.</i>")
    if not liste:
        metin += "\n\n📭 Size ait aktif veya onay bekleyen çekiliş bulunmuyor."
    return dm_panel(uid, metin, {"inline_keyboard": satirlar}, mid)


def kazananlar_panel(uid, mid=None):
    liste = k_db.get(str(uid))
    if not isinstance(liste, dict):
        liste = {}
    txt = "\n".join([f"• {kzl_satir(v)}" for v in liste.values()]) or "<i>(liste boş)</i>"
    satirlar = [[{"text": "➕ Kişi Ekle", "callback_data": "kl:ekle"}],
                [{"text": "➖ Kişi Çıkar", "callback_data": "kl:cikar"}],
                [{"text": "⬅️ Geri", "callback_data": "panel:menu"}]]
    metin = (f"🏆 <b>Kişisel Kazananlar Listem</b>\n\n{txt}\n\n"
             "Buradaki kişiler sonraki çekilişlerde <b>en sonda</b> değerlendirilir. "
             "Onaylanan kazananlar otomatik eklenir; buradan elle düzeltebilirsiniz.\n"
             "Kazandığı çekilişin bağlantısı, kullanıcı adının yanında tıklanabilir olarak görünür.")
    # v2.77: gömme bağlantı kalsın, ön izleme (link preview) çıkmasın.
    return dm_panel(uid, metin, {"inline_keyboard": satirlar}, mid,
                    onizleme_kapali=True)


def kazanan_ekle_panel(uid, mid=None):
    satirlar = [[{"text": "✍️ @kullanıcıadı yaz", "callback_data": "kl:ekle:yaz"}],
                [{"text": "🎯 Katılımcılardan seç", "callback_data": "kl:ekle:sec"}],
                [{"text": "⬅️ Geri", "callback_data": "kl:menu"}]]
    return dm_panel(uid, "➕ <b>Kazanan listesine kişi ekle</b>\n\nNasıl eklemek istersiniz?",
                    {"inline_keyboard": satirlar}, mid)


def kazanan_sec_panel(uid, mid=None):
    son = v_yukle(SONUC_FILE)
    satirlar = []
    for cid, d in list(son.items()):
        if str(d.get("owner")) != str(uid) or not d.get("havuz"):
            continue
        satirlar.append([{"text": f"🎁 {cekilis_adi_al(d, cid)[:32]}",
                          "callback_data": f"kl:sec:{cid}"}])
        if len(satirlar) >= 15:
            break
    satirlar.append([{"text": "⬅️ Geri", "callback_data": "kl:ekle"}])
    metin = ("🎯 <b>Hangi çekilişin katılımcılarından seçmek istersiniz?</b>")
    if len(satirlar) == 1:
        metin = ("⚠️ Katılımcı listesi bulunan sonuçlanmış çekiliş yok.\n\n"
                 "Bunun yerine <b>@kullanıcıadı yaz</b> seçeneğini kullanabilirsiniz.")
    return dm_panel(uid, metin, {"inline_keyboard": satirlar}, mid)


def kazanan_katilimci_panel(uid, cid, mid=None):
    cid = str(cid)
    son = v_yukle(SONUC_FILE)
    d = son.get(cid)
    geri = {"inline_keyboard": [[{"text": "⬅️ Geri", "callback_data": "kl:ekle:sec"}]]}
    if not d or str(d.get("owner")) != str(uid):
        return dm_panel(uid, "⚠️ Çekiliş bulunamadı.", geri, mid)
    satirlar = []
    for h in (d.get("havuz") or [])[:30]:
        ad = str(h.get("ad") or h.get("id"))
        satirlar.append([{"text": f"➕ {ad}"[:60],
                          "callback_data": f"kl:secadd:{cid}:{h.get('id')}"}])
    satirlar.append([{"text": "⬅️ Geri", "callback_data": "kl:ekle:sec"}])
    metin = (f"🎯 <b>{html_t(cekilis_adi_al(d, cid))}</b>\n\n"
             "Listeye eklemek istediğiniz kişiye dokunun:")
    if len(satirlar) == 1:
        metin = "⚠️ Bu çekilişte katılımcı kaydı yok."
    return dm_panel(uid, metin, {"inline_keyboard": satirlar}, mid)


def kazanan_cikar_panel(uid, mid=None):
    liste = k_db.get(str(uid))
    if not isinstance(liste, dict) or not liste:
        return dm_panel(uid, "📭 Kazanan listesi boş.",
                        {"inline_keyboard": [[{"text": "⬅️ Geri", "callback_data": "kl:menu"}]]}, mid)
    kayitlar = list(liste.items())[:30]
    satirlar = [[{"text": f"❌ {kzl_ad(v)}"[:60], "callback_data": f"kl:sil:{i}"}]
                for i, (k, v) in enumerate(kayitlar)]
    satirlar.append([{"text": "⬅️ Geri", "callback_data": "kl:menu"}])
    return dm_panel(uid, "➖ <b>Listeden çıkarılacak kişiyi seçin:</b>",
                    {"inline_keyboard": satirlar}, mid)


def grup_adaylari(uid):
    adaylar = {}
    for c, info in list(gruplar_db.items()):
        if isinstance(info, dict):
            adaylar[str(c)] = {"ad": info.get("ad"),
                               "son": float(info.get("son", 0) or 0)}
    u_kayit = uyegruplar_db.get(str(uid))
    if isinstance(u_kayit, dict):
        for c, ts in list(u_kayit.items()):
            c = str(c)
            try:
                if int(c) >= 0:
                    continue
            except Exception:
                continue
            bilgi = adaylar.setdefault(c, {"ad": None, "son": 0})
            bilgi["son"] = max(bilgi["son"], float(ts or 0))
    sirali = sorted(adaylar.items(), key=lambda x: x[1].get("son", 0), reverse=True)
    return [(c, info.get("ad")) for c, info in sirali[:25]]


def gruplar_panel(uid, mid=None):
    gruplar = grup_adaylari(uid)
    satirlar = []
    ad_sorgu = 0
    for c, ad in gruplar:
        if not ad:
            if ad_sorgu >= 10:
                ad = c
            else:
                ad_sorgu += 1
                ad = grup_adi_al(c)
                if ad and ad != c:
                    grup_kaydet(c, ad)
        satirlar.append([{"text": f"{sohbet_emoji(c)} {(ad or c)[:34]}",
                          "callback_data": f"gp:bilgi:{c}"}])
    satirlar.append([{"text": "➕ Grup Ekle", "callback_data": "gp:ekle"},
                     {"text": "🔄 Yenile", "callback_data": "gp:menu"}])
    satirlar.append([{"text": "⬅️ Geri", "callback_data": "panel:menu"}])
    metin = ("👥 <b>Gruplarım</b>\n\n"
             "Botun gördüğü ve sizin kayıtlı olduğunuz gruplar listelenir.\n"
             "Görünmeyen bir grubu <b>➕ Grup Ekle</b> ile ekleyebilirsiniz "
             "(grup ID'si, @kullanıcıadı veya t.me bağlantısı).")
    if not gruplar:
        metin += "\n\n📭 Henüz grup bulunamadı."
    return dm_panel(uid, metin, {"inline_keyboard": satirlar}, mid)


def grup_bilgi_panel(uid, gcid, mid=None):
    gid = str(gcid)
    ad = (gruplar_db.get(gid) or {}).get("ad") or grup_adi_al(gid)
    goster, yetkili = grup_erisim_bilgi(gid, uid)
    durum = "✅ Çekiliş başlatabilirsiniz" if yetkili else "🔒 Bu grupta yetkiniz yok"
    satirlar = [[{"text": "🛡 Yetki Yönetimi", "callback_data": f"yetki:g:{gid}"}],
                [{"text": "⬅️ Geri", "callback_data": "gp:menu"}]]
    metin = (f"👥 <b>{html_t(ad)}</b>\n\n"
             f"🆔 <code>{html_t(gid)}</code>\n"
             f"📌 {durum}")
    if not goster:
        metin += "\n\n⚠️ Bot bu grupta değil veya siz üye görünmüyorsunuz."
    return dm_panel(uid, metin, {"inline_keyboard": satirlar}, mid)


def bot_durum_panel(uid, mid=None):
    kapsam = durum_kapsam(str(uid), None)
    toplam = len(kapsam[0]) + len(kapsam[1])
    satirlar = []
    if toplam:
        satirlar.append([{"text": f"📋 Çekilişleri Listele ({toplam})",
                          "callback_data": "durum_aktif"}])
    satirlar.append([{"text": "⬅️ Geri", "callback_data": "panel:menu"}])
    return dm_panel(uid, durum_metni(str(uid), None, kapsam=kapsam),
                    {"inline_keyboard": satirlar}, mid)


def bot_yonetim_panel(uid, mid=None):
    geri = {"inline_keyboard": [[{"text": "⬅️ Geri", "callback_data": "panel:menu"}]]}
    if not bot_sahibi_mi(uid):
        return dm_panel(uid, "🚫 Bu menü sadece bot yöneticisine aittir.", geri, mid)
    b = bakim_durumu()
    if b:
        durum = "🔧 Bakımda"
        if float(b.get("bitis") or 0):
            durum += f" (kalan {sure_yazi(max(0, int(float(b['bitis']) - time.time())))})"
    else:
        durum = "Normal ✅"
    satirlar = [[{"text": "🔧 15 dk Bakım", "callback_data": "bys:ac:15"},
                 {"text": "30 dk", "callback_data": "bys:ac:30"},
                 {"text": "60 dk", "callback_data": "bys:ac:60"}],
                [{"text": "🔓 Bakımı Kapat", "callback_data": "bys:kapat"}],
                [{"text": "📣 Duyuruyu yenile (sil+gönder)", "callback_data": "bys:duyuru"}],
                [{"text": "⬅️ Geri", "callback_data": "panel:menu"}]]
    _duy = v_yukle(DUYURU_FILE)
    _son = str((_duy or {}).get("son_surum") or "").strip() if isinstance(_duy, dict) else ""
    duy_txt = f"v{_son}" if _son else "henüz yok"
    _bos = disk_bos_mb()
    disk_txt = ""
    if _bos is not None:
        disk_txt = f"\n💾 Boş alan: {('⚠️ ' if _bos < DISK_UYARI_MB else '')}{_bos} MB"
    return dm_panel(uid, f"🔧 <b>Bot Yönetimi</b>\n\n"
                         f"🔖 Sürüm: <b>{SURUM}</b>\n📌 Durum: {durum}\n"
                         f"📣 Son kanal duyurusu: {duy_txt}{disk_txt}",
                    {"inline_keyboard": satirlar}, mid)


def dm_bekleyen_al(uid, tur=None):
    k = _dm_bekleyen.get(str(uid))
    if not k:
        return None
    if time.time() - float(k.get("ts", 0)) > 900:
        _dm_bekleyen.pop(str(uid), None)
        return None
    if tur and k.get("tur") != tur:
        return None
    return k


def dm_panel_metin_isle(uid, cid, txt, mid=None):
    """DM panellerinde beklenen serbest metni işler (grup ekle / kazanan ekle)."""
    if txt.startswith("/") or int(cid) <= 0:
        return False
    k = dm_bekleyen_al(uid)
    if not k:
        return False
    if k.get("tur") == "duzen":
        gid = k.get("cid")
        alan = k.get("alan")
        ok, mesaj = cekilis_duzenle_uygula(uid, gid, alan, txt)
        if not ok:
            s_msg(cid, mesaj + "\n\n<i>Tekrar deneyin veya menüden vazgeçin.</i>")
            return True
        _dm_bekleyen.pop(str(uid), None)
        s_msg(cid, mesaj)
        cekilis_detay_panel(uid, gid)
        return True
    if k.get("tur") == "kazanan_link":
        link = kzl_link_duzelt(txt)
        if not link:
            harici = kzl_harici_link(txt)
            if not harici:
                s_msg(cid, "⚠️ Geçerli bir bağlantı gönderin.\n"
                           "Örnek: <code>https://t.me/grupadi/123</code>\n"
                           "İstemiyorsanız <b>⏭️ Atla</b> butonuna basın.")
                return True
            # Telegram mesaj bağlantısı değil: yine de eklemek isteyip istemediği sorulur.
            _dm_bekleyen[str(uid)] = dict(k, harici=harici, ts=time.time())
            dm_panel(uid,
                     "⚠️ <b>Bu bir Telegram mesaj bağlantısı değil.</b>\n\n"
                     f"<code>{html_t(harici)}</code>\n\n"
                     "Yine de bu bağlantıyı eklemek istiyor musunuz?",
                     {"inline_keyboard": [
                         [{"text": "✅ Yine de Ekle", "callback_data": "kl:linkekle"}],
                         [{"text": "⏭️ Atla", "callback_data": "kl:linkatla"}],
                         [{"text": "⬅️ Geri", "callback_data": "kl:menu"}]]})
            return True
        _dm_bekleyen.pop(str(uid), None)
        if kzl_link_kaydet(uid, k.get("kid"), link):
            s_msg(cid, "✅ Bağlantı kaydedildi.")
        kazananlar_panel(uid)
        return True
    if k.get("tur") == "grup":
        gid, ad = grup_coz(txt)
        if not gid:
            s_msg(cid, "⚠️ <b>Grup bulunamadı.</b>\n\n"
                       "Grup ID'si (örn. <code>-1001234567890</code>), @kullanıcıadı "
                       "veya <code>t.me/...</code> bağlantısı gönderin.")
            return True
        if mid:
            try:
                d_msg(cid, mid)
            except Exception:
                pass
        _dm_bekleyen.pop(str(uid), None)
        grup_kaydet(gid, ad)
        if uye_durumu(gid, uid) in ("creator", "administrator", "member", "restricted"):
            uyelik_kaydet(gid, uid)
        s_msg(cid, f"✅ <b>Grup kaydedildi.</b>\n👥 {html_t(ad or gid)}\n🆔 <code>{gid}</code>")
        gruplar_panel(uid)
        return True
    if k.get("tur") == "kazanan":
        hedef = txt.strip()
        if not hedef.startswith("@"):
            s_msg(cid, "⚠️ Lütfen <b>@kullanıcıadı</b> biçiminde yazın.\nÖrnek: <code>@ahmet</code>")
            return True
        if mid:
            try:
                d_msg(cid, mid)
            except Exception:
                pass
        _dm_bekleyen.pop(str(uid), None)
        liste = k_db.get(str(uid))
        if not isinstance(liste, dict):
            liste = {}
            k_db[str(uid)] = liste
        t_lower = hedef.lower()
        if any(kzl_ad(v).lower() == t_lower for v in liste.values()) or t_lower in liste:
            s_msg(cid, f"ℹ️ <b>{html_t(hedef)}</b> zaten listenizde.")
            kazananlar_panel(uid)
        else:
            liste[t_lower] = {"ad": hedef, "link": "", "cekilis": ""}
            v_kaydet(WIN_FILE, k_db)
            s_msg(cid, f"✅ <b>{html_t(hedef)}</b> kazanan listesine eklendi.")
            # İsteğe bağlı: kazananın çekiliş mesajı bağlantısı istenir.
            _dm_bekleyen[str(uid)] = {"tur": "kazanan_link", "kid": t_lower, "ts": time.time()}
            dm_panel(uid,
                     "🔗 <b>Kazanan mesajı bağlantısı (isteğe bağlı)</b>\n\n"
                     "Kazandığı çekilişin mesaj bağlantısını gönderebilirsiniz.\n"
                     "Örnek: <code>https://t.me/grupadi/123</code>\n"
                     "Bağlantı, kazananın adının yanında tıklanabilir olarak görünür.",
                     {"inline_keyboard": [
                         [{"text": "⏭️ Atla", "callback_data": "kl:linkatla"}],
                         [{"text": "⬅️ Geri", "callback_data": "kl:menu"}]]})
        return True
    if k.get("tur") == "kargo_kanit":
        gid = str(k.get("cid") or "")
        link, _kanit_chat, _kanit_mid = kargo_kanit_coz(txt)
        if not link:
            s_msg(cid, "⚠️ Geçerli bir Telegram mesaj bağlantısı gönderin.\n"
                       "Örnek: <code>https://t.me/grupadi/123</code>\n"
                       "İstemiyorsanız <b>⬅️ Geri</b> butonuna basın.")
            return True
        son = v_yukle(SONUC_FILE)
        d = son.get(gid)
        if not d or str(d.get("owner")) != str(uid):
            _dm_bekleyen.pop(str(uid), None)
            s_msg(cid, "⚠️ Çekiliş bulunamadı.")
            return True
        panel_mid = k.get("panel_mid")
        _dm_bekleyen[str(uid)] = {"tur": "kargo_kanit_onay", "cid": gid,
                                  "link": link, "ts": time.time()}
        # v2.82: kargo takip bilgisi gönderilmemişse açıkça uyarılır.
        eksik = kargo_takip_eksik(gid)
        ad = cekilis_adi_al(d, gid)
        uyari = ("\n⚠️ <b>Kargo takip bilgilerini göndermediniz.</b>\n"
                 "Teslimi yine de onaylıyor musunuz?\n\n") if eksik else ""
        mup = {"inline_keyboard": [
            [{"text": ("⚠️ Evet, Yine de Teslim Edildi" if eksik
                       else "✅ Evet, Teslim Edildi"),
              "callback_data": f"ckmy:{gid}"}],
            [{"text": "⬅️ Geri", "callback_data": f"cdet:{gid}"}]]}
        dm_panel(uid,
                 "📦 <b>Kargo teslimi — onay</b>\n\n"
                 "Çekiliş <b>teslim edildi</b> olarak işaretlenecek, kanıt "
                 "bağlantısı kaydedilecek ve aktif listeden düşecek.\n\n"
                 f"🎁 <b>Çekiliş:</b> {html_t(ad)}\n\n"
                 f'🔗 <b>Kanıt:</b> <a href="{html_ozellik(link)}">Mesaja git</a>\n\n'
                 f"{uyari}"
                 "Onaylıyor musunuz?", mup, panel_mid, onizleme_kapali=True)
        return True
    return False


def dm_panel_callback(cb, cid, uid):
    data = cb.get("data", "")
    mid = (cb.get("message") or {}).get("message_id")

    def cevap(text=None, alert=False):
        threading.Thread(target=api, args=("answerCallbackQuery", {
            "callback_query_id": cb["id"], "text": text or "",
            "show_alert": alert})).start()

    if int(cid) <= 0:
        cevap("Bu menü DM'de kullanılır.", True)
        return

    if data == "panel:menu":
        dm_ana_menu(uid, mid)
        cevap()
        return
    if data == "panel:cekilisler":
        cekilislerim_panel(uid, mid)
        cevap()
        return
    if data == "panel:durum":
        bot_durum_panel(uid, mid)
        cevap()
        return

    if data.startswith("cdet:"):
        cekilis_detay_panel(uid, data.split(":", 1)[1], mid)
        cevap()
        return

    if data.startswith("cdk:"):
        cekilis_kargo_islemleri_panel(uid, data.split(":", 1)[1], mid)
        cevap()
        return

    if data.startswith("cdc:"):
        cekilis_islemleri_panel(uid, data.split(":", 1)[1], mid)
        cevap()
        return

    if data.startswith("cke:"):
        p = data.split(":")
        if len(p) >= 3 and p[1] in ("sure", "alan", "uzat", "man"):
            gid = p[2]
            if p[1] == "sure":
                cekilis_duzenle_sure_panel(uid, gid, mid)
            elif p[1] == "uzat":
                ok, mesaj = cekilis_duzenle_uygula(uid, gid, "uzat",
                                                   p[3] if len(p) > 3 else 30)
                cevap(mesaj.replace("<b>", "").replace("</b>", "")[:180], not ok)
                cekilis_duzenle_panel(uid, gid, mid)
                return
            elif p[1] == "man":
                _dm_bekleyen[str(uid)] = {"tur": "duzen", "cid": gid,
                                          "alan": "tarih", "ts": time.time()}
                dm_panel(uid, "🕒 <b>Yeni bitiş zamanını yazın</b>\n\n"
                              "Biçim: <code>GG.AA.YYYY SS:DD</code>\n"
                              "Örnek: <code>25.05.2027 14:00</code>",
                         {"inline_keyboard": [[{"text": "⬅️ Geri",
                                                "callback_data": f"cke:sure:{gid}"}]]}, mid)
            else:
                cekilis_duzenle_alan_sor(uid, gid, p[3] if len(p) > 3 else "", mid)
        else:
            cekilis_duzenle_panel(uid, p[1], mid)
        cevap()
        return

    if data.startswith("cge:"):
        p = data.split(":")
        if len(p) >= 3 and p[2]:
            ok, mesaj = cekilis_grup_ekle_uygula(uid, p[1], p[2])
            cevap(mesaj.replace("<b>", "").replace("</b>", "")[:180], not ok)
            if ok:
                cekilis_detay_panel(uid, p[1], mid)
            else:
                cekilis_grup_ekle_panel(uid, p[1], mid)
            return
        cekilis_grup_ekle_panel(uid, p[1], mid)
        cevap()
        return

    if data.startswith("ckb:"):
        gid = data.split(":", 1)[1]
        d, aktif = _cekilis_kaydi(gid)
        if not (d and aktif and str(d.get("owner")) == str(uid)):
            cevap("⚠️ Aktif çekiliş bulunamadı.", True)
            return
        mup = {"inline_keyboard": [
            [{"text": "✅ Evet, Bitir", "callback_data": f"ckby:{gid}"}],
            [{"text": "⬅️ Geri", "callback_data": f"cdet:{gid}"}]]}
        dm_panel(uid, "⏹ <b>Çekilişi bitirmek üzeresiniz.</b>\n\n"
                      "Kura hemen çekilecek ve kazananlar açıklanacak. Onaylıyor musunuz?",
                 mup, mid)
        cevap()
        return
    if data.startswith("ckby:"):
        gid = data.split(":", 1)[1]
        d = c_data.get(gid)
        if not d or str(d.get("owner")) != str(uid):
            cevap("⚠️ Aktif çekiliş bulunamadı.", True)
            cekilislerim_panel(uid, mid)
            return
        bitir(gid, d)
        del c_data[gid]
        v_kaydet(DATA_FILE, c_data)
        cekilis_detay_panel(uid, gid, mid)
        cevap("✅ Çekiliş bitirildi.")
        return

    if data.startswith("cki:"):
        gid = data.split(":", 1)[1]
        d, _ = _cekilis_kaydi(gid)
        if not d or (str(d.get("owner")) != str(uid) and not bot_sahibi_mi(uid)):
            cevap("⚠️ Çekiliş bulunamadı.", True)
            return
        cevap()
        iptal_uyari_gonder(cid, gid, uid)
        return

    if data.startswith("ckk:"):
        gid = data.split(":", 1)[1]
        son = v_yukle(SONUC_FILE)
        d = son.get(gid)
        if not d or str(d.get("owner")) != str(uid):
            cevap("⚠️ Sonuçlanmış çekiliş bulunamadı.", True)
            return
        if d.get("kargo_teslim") or d.get("arsiv"):
            cevap("📦 Kargo teslim edildiği için yeniden kura çekilemez.", True)
            return
        if not d.get("havuz"):
            cevap("⚠️ Katılımcı kaydı yok.", True)
            return
        bekle = kura_bekleme_suresi(d)
        if bekle > 0:
            cevap(f"⏳ {bekle} saniye sonra tekrar deneyin.", True)
            return
        mup = {"inline_keyboard": [
            [{"text": "✅ Evet, Yeniden Çek", "callback_data": f"ckky:{gid}"}],
            [{"text": "⬅️ Geri", "callback_data": f"cdet:{gid}"}]]}
        dm_panel(uid, "🔄 <b>Yeniden kura</b>\n\n"
                      "Aynı katılımcı havuzundan yeniden çekilecek. Onaylanmış "
                      "kazananlar geçersiz sayılacak. Devam edilsin mi?", mup, mid)
        cevap()
        return
    if data.startswith("ckky:"):
        gid = data.split(":", 1)[1]
        ok, mesaj = yeniden_kura_calistir(gid)
        cevap(mesaj.replace("<b>", "").replace("</b>", "")[:180], not ok)
        cekilis_detay_panel(uid, gid, mid)
        return

    if data.startswith("ckm:"):
        gid = data.split(":", 1)[1]
        son = v_yukle(SONUC_FILE)
        d = son.get(gid)
        if not d or str(d.get("owner")) != str(uid):
            cevap("⚠️ Çekiliş bulunamadı.", True)
            return
        if d.get("kargo_teslim") or d.get("arsiv"):
            cevap("📦 Bu çekiliş için kargo teslimi zaten işaretlenmiş.", True)
            return
        # v2.81: yedek (rezerv) kazanan teslimi engellemez; yalnızca onay
        # bekleyen asıl kazanan varsa veya onaylı kazanan yoksa engellenir.
        if d.get("asil"):
            cevap("⚠️ Önce tüm kazananları onaylamalısınız.", True)
            return
        if not (d.get("onaylanan_idler") or d.get("onaylananlar")):
            cevap("⚠️ Onaylanmış kazanan bulunmuyor.", True)
            return
        # v3.01: buton ancak kargo bilgisi kazanana gönderildikten sonra açılır
        # (eski mesajdaki buton için); grupta /kargoteslim komutu serbesttir.
        if not kargo_teslim_hazir_mi(gid):
            cevap("📦 Önce kargo bilgisini kazanana gönderin.", True)
            return
        _dm_bekleyen[str(uid)] = {"tur": "kargo_kanit", "cid": gid,
                                  "panel_mid": mid, "ts": time.time()}
        mup = {"inline_keyboard": [
            [{"text": "⬅️ Geri", "callback_data": f"cdet:{gid}"}]]}
        dm_panel(uid,
                 "📦 <b>Kargo teslimi</b>\n\n"
                 "Teslimi kanıtlayan mesajın bağlantısını gönderin.\n"
                 "Örnek: <code>https://t.me/grupadi/123</code>\n"
                 "Grup içindeyseniz kanıt mesajına <b>yanıt</b> olarak "
                 "<code>/kargoteslim</code> yazabilirsiniz.", mup, mid)
        cevap()
        return
    if data.startswith("ckmy:"):
        gid = data.split(":", 1)[1]
        k = dm_bekleyen_al(uid, "kargo_kanit_onay")
        if not k or str(k.get("cid")) != str(gid):
            # Eski onay butonu veya süresi geçmiş adım: kanıt bağlantısı iste.
            _dm_bekleyen[str(uid)] = {"tur": "kargo_kanit", "cid": gid,
                                      "panel_mid": mid, "ts": time.time()}
            mup = {"inline_keyboard": [
                [{"text": "⬅️ Geri", "callback_data": f"cdet:{gid}"}]]}
            dm_panel(uid,
                     "📦 <b>Kargo teslimi</b>\n\n"
                     "Teslimi kanıtlayan mesajın bağlantısını gönderin.\n"
                     "Örnek: <code>https://t.me/grupadi/123</code>", mup, mid)
            cevap("⚠️ Önce kanıt mesajı bağlantısını gönderin.", True)
            return
        ok, mesaj, _ = kargo_teslim_et(gid, uid, None, kanit_link=k.get("link"))
        if ok:
            _dm_bekleyen.pop(str(uid), None)
            kanit_oneri_sil(uid, gid)
        cevap(mesaj.replace("<b>", "").replace("</b>", "")[:180], not ok)
        cekilis_detay_panel(uid, gid, mid)
        return

    # v2.82: grupta /kargoteslim sonrası DM'de çekiliş seçimi ve onayı
    if data.startswith("ckts:"):
        gid = data.split(":", 1)[1]
        k = teslim_bekleyen_al(uid)
        if not k or gid not in (k.get("adaylar") or []):
            cevap("⚠️ Seçim süresi doldu. Grupta /kargoteslim komutunu tekrar yazın.", True)
            return
        d = (v_yukle(SONUC_FILE) or {}).get(gid)
        if not d or str(d.get("owner")) != str(uid):
            cevap("⚠️ Çekiliş bulunamadı.", True)
            return
        if d.get("kargo_teslim") or d.get("arsiv"):
            cevap("📦 Bu çekiliş için kargo teslimi zaten işaretlenmiş.", True)
            return
        if d.get("asil"):
            cevap("⚠️ Önce tüm kazananları onaylamalısınız.", True)
            return
        if not (d.get("onaylanan_idler") or d.get("onaylananlar")):
            cevap("⚠️ Onaylanmış kazanan bulunmuyor.", True)
            return
        k = dict(k)
        k["tur"] = "kargo_teslim_onay"
        k["cid"] = gid
        teslim_bekleyen_kaydet(uid, k)
        kargo_teslim_onay_panel(uid, k, mid)
        cevap()
        return

    if data.startswith("ckty:"):
        gid = data.split(":", 1)[1]
        k = teslim_bekleyen_al(uid, "kargo_teslim_onay")
        if not k or str(k.get("cid")) != str(gid):
            cevap("⚠️ Onay süresi doldu. Grupta /kargoteslim komutunu tekrar yazın.", True)
            return
        ok, mesaj, _ = kargo_teslim_et(gid, uid, None, kanit_link=k.get("link"))
        if not ok:
            cevap(mesaj.replace("<b>", "").replace("</b>", "")[:180], True)
            return
        teslim_bekleyen_sil(uid)
        kanit_oneri_sil(uid, gid)
        # Grup geri bildirimi: kanıt ve komut mesajına ✅, kısa onay yanıtı.
        gc = str(k.get("komut_cid") or "")
        gm = int(k.get("komut_mid") or 0)
        pc = str(k.get("kanit_chat") or "")
        pm = int(k.get("kanit_mid") or 0)
        if pc and pm:
            tepki_ekle(pc, pm, "✅")
        if gc and gm:
            tepki_ekle(gc, gm, "✅")
            # v2.83: teslim onayı grupta kalıcı görünür (silinmez).
            s_msg(gc, "✅ Kargo teslim kaydedildi.", rep=gm)
        cevap("✅ Kargo teslim kaydedildi.")
        cekilis_detay_panel(uid, gid, mid)
        return

    if data == "cktgeri":
        k = teslim_bekleyen_al(uid)
        if k and k.get("adaylar"):
            k = dict(k)
            k["tur"] = "kargo_teslim_sec"
            k.pop("cid", None)
            teslim_bekleyen_kaydet(uid, k)
            kargo_teslim_secim_panel(uid, k, mid)
        else:
            dm_ana_menu(uid, mid)
        cevap()
        return

    if data.startswith("kl:"):
        if data == "kl:menu":
            _dm_bekleyen.pop(str(uid), None)
            kazananlar_panel(uid, mid)
        elif data == "kl:linkatla":
            _dm_bekleyen.pop(str(uid), None)
            cevap("⏭️ Bağlantı atlandı.")
            kazananlar_panel(uid, mid)
        elif data == "kl:linkekle":
            k = _dm_bekleyen.get(str(uid)) or {}
            harici = str(k.get("harici") or "")
            _dm_bekleyen.pop(str(uid), None)
            if harici and kzl_link_kaydet(uid, k.get("kid"), harici):
                cevap("✅ Bağlantı eklendi.")
            else:
                cevap("⚠️ Bağlantı eklenemedi.", True)
            kazananlar_panel(uid, mid)
        elif data == "kl:ekle":
            kazanan_ekle_panel(uid, mid)
        elif data == "kl:ekle:yaz":
            _dm_bekleyen[str(uid)] = {"tur": "kazanan", "ts": time.time()}
            mup = {"inline_keyboard": [[{"text": "⬅️ Geri", "callback_data": "kl:ekle"}]]}
            dm_panel(uid, "✍️ <b>Kazanan listesine eklenecek kişinin @kullanıcıadını yazın.</b>\n\n"
                          "Örnek: <code>@ahmet</code>", mup, mid)
        elif data == "kl:ekle:sec":
            kazanan_sec_panel(uid, mid)
        elif data.startswith("kl:sec:"):
            kazanan_katilimci_panel(uid, data.split(":", 2)[2], mid)
        elif data.startswith("kl:secadd:"):
            _, _, gid, kid = data.split(":", 3)
            son = v_yukle(SONUC_FILE)
            d = son.get(gid)
            if not d or str(d.get("owner")) != str(uid):
                cevap("⚠️ Çekiliş bulunamadı.", True)
                return
            kisi = next((h for h in (d.get("havuz") or []) if str(h.get("id")) == kid), None)
            if not kisi:
                cevap("⚠️ Katılımcı bulunamadı.", True)
                return
            liste = k_db.get(str(uid))
            if not isinstance(liste, dict):
                liste = {}
                k_db[str(uid)] = liste
            liste[kid] = kzl_olustur(gid, d, kisi.get("ad") or kid)
            v_kaydet(WIN_FILE, k_db)
            cevap("✅ Listeye eklendi.")
            kazananlar_panel(uid, mid)
            return
        elif data == "kl:cikar":
            kazanan_cikar_panel(uid, mid)
        elif data.startswith("kl:sil:"):
            try:
                idx = int(data.split(":", 2)[2])
            except Exception:
                cevap()
                return
            liste = k_db.get(str(uid))
            if isinstance(liste, dict) and 0 <= idx < len(liste):
                kid = list(liste.keys())[idx]
                isim = kzl_ad(liste.pop(kid, kid))
                v_kaydet(WIN_FILE, k_db)
                cevap(f"❌ {isim} çıkarıldı.")
                kazanan_cikar_panel(uid, mid)
                return
            cevap("⚠️ Kayıt bulunamadı.", True)
            return
        cevap()
        return

    if data.startswith("gp:"):
        if data == "gp:menu":
            gruplar_panel(uid, mid)
        elif data == "gp:ekle":
            _dm_bekleyen[str(uid)] = {"tur": "grup", "ts": time.time()}
            mup = {"inline_keyboard": [[{"text": "⬅️ Geri", "callback_data": "gp:menu"}]]}
            dm_panel(uid, "✍️ <b>Grup bilgisini gönderin</b>\n\n"
                          "Grup ID'si (örn. <code>-1001234567890</code>), @kullanıcıadı "
                          "veya <code>t.me/...</code> bağlantısı yazabilirsiniz.", mup, mid)
        elif data.startswith("gp:bilgi:"):
            grup_bilgi_panel(uid, data.split(":", 2)[2], mid)
        cevap()
        return

    if data.startswith("bys:"):
        if not bot_sahibi_mi(uid):
            cevap("🚫 Sadece bot yöneticisi.", True)
            return
        if data == "bys:menu":
            bot_yonetim_panel(uid, mid)
        elif data.startswith("bys:ac:"):
            try:
                dk = int(data.split(":", 2)[2])
            except Exception:
                dk = 15
            simdi = time.time()
            v_kaydet(BAKIM_FILE, {"acik": True, "baslangic": simdi,
                                  "son_hareket": simdi, "bitis": simdi + dk * 60})
            bot_yonetim_panel(uid, mid)
            cevap(f"🔧 Bakım modu {dk} dakika açıldı.")
        elif data == "bys:kapat":
            bakim_kapat("manuel", bildir=False)
            bot_yonetim_panel(uid, mid)
            cevap("🔓 Bakım modu kapatıldı.")
        elif data == "bys:duyuru":
            ok, mesaj = duyuru_gonder(zorla=True, onceki_sil=True)
            bot_yonetim_panel(uid, mid)
            temiz = re.sub(r"</?b>", "", mesaj)
            cevap(temiz[:180], not ok)
            return
        cevap()
        return

    cevap()


# ─────────────────────────────────────────────────────────────
# KOMUTLARI DM BUTONLARINA YÖNLENDİRME
# ─────────────────────────────────────────────────────────────

_DM_KOMUT_HEDEF = {
    "/cekilis": ("dm", "Çekilişler artık DM'deki ➕ Yeni Çekiliş butonuyla başlatılıyor."),
    "/aktifcekilislerim": ("cekilisler", "Çekiliş listeniz DM'deki 📋 Çekilişlerim menüsünde."),
    "/iptal": ("cekilisler", "İptal: DM → 📋 Çekilişlerim → çekiliş → 🛑 Çekilişi İptal Et."),
    "/bitir": ("cekilisler", "Bitirme: DM → 📋 Çekilişlerim → çekiliş → ⏹ Çekilişi Bitir."),
    "/yenidenkura": ("cekilisler", "Yeniden kura: DM → 📋 Çekilişlerim → çekiliş → 🔄 Yeniden Kura."),
    "/kargoteslim": ("cekilisler", "Kargo teslimi: Grupta kanıt mesajına yanıt olarak /kargoteslim yazın veya DM → 📋 Çekilişlerim → çekiliş → 📦 Kargo Teslim Ettim."),
    "/kazananlarim": ("kazananlar", "Kazanan listeniz DM'deki 🏆 Kazananlarım menüsünde."),
    "/kazananekle": ("kazananlar", "Kişi ekleme: DM → 🏆 Kazananlarım → ➕ Kişi Ekle."),
    "/kazanansil": ("kazananlar", "Kişi çıkarma: DM → 🏆 Kazananlarım → ➖ Kişi Çıkar."),
    "/grupekle": ("gruplar", "Grup ekleme: DM → 👥 Gruplarım → ➕ Grup Ekle."),
    "/durum": ("durum", "Bot durumu DM'deki 📊 Bot Durumu menüsünde."),
    "/yetkiac": ("yetki", "Yetki yönetimi DM'deki 🛡 Yetki Yönetimi menüsünde."),
    "/yetkikapat": ("yetki", "Yetki yönetimi DM'deki 🛡 Yetki Yönetimi menüsünde."),
    "/yetkiver": ("yetki", "Yetki yönetimi DM'deki 🛡 Yetki Yönetimi menüsünde."),
    "/yetkial": ("yetki", "Yetki yönetimi DM'deki 🛡 Yetki Yönetimi menüsünde."),
    "/yetkililer": ("yetki", "Yetki yönetimi DM'deki 🛡 Yetki Yönetimi menüsünde."),
    "/bakimac": ("dm", "Bakım yönetimi DM'deki 🔧 Bot Yönetimi menüsünde (bot sahibi)."),
    "/bakimkapat": ("dm", "Bakım yönetimi DM'deki 🔧 Bot Yönetimi menüsünde (bot sahibi)."),
    "/kazananonay": (None, "Kazanan onayı gruptaki sonuç mesajının butonlarıyla yapılır."),
    "/yedekonay": (None, "Yedek kazanan onayı gruptaki sonuç mesajının butonlarıyla yapılır."),
}

_DM_KOMUT_REHBER = ("/help", "/yardim", "/komutbilgi")


def _dm_hedef_ac(uid, hedef, cmd=None):
    if hedef == "cekilisler":
        cekilislerim_panel(uid)
    elif hedef == "kazananlar":
        kazananlar_panel(uid)
    elif hedef == "gruplar":
        gruplar_panel(uid)
    elif hedef == "durum":
        bot_durum_panel(uid)
    elif hedef == "yetki":
        yetki_panel(uid)
    elif hedef == "dm":
        if cmd in ("/bakimac", "/bakimkapat"):
            bot_yonetim_panel(uid)
        else:
            dm_ana_menu(uid)


def dm_komut_yonlendir(cid, uid, mid, txt):
    """/start dışındaki komutları DM butonlarına yönlendirir.
    Bilinmeyen komutlarda False döner (hiçbir şey yapılmaz)."""
    cmd = komut_adi(txt)
    if not cmd or cmd == "/start":
        return False
    # v2.80: grupta /kargoteslim, yanıtlanan kanıt mesajıyla çalışır; DM'e
    # yönlendirilmez (DM'de ise aşağıdaki yönlendirme geçerli).
    if int(cid) < 0 and cmd == "/kargoteslim":
        return False
    if int(cid) > 0:
        if cmd in _DM_KOMUT_REHBER:
            mup = {"inline_keyboard": [[{"text": "⬅️ Geri", "callback_data": "panel:menu"}]]}
            s_msg(cid, komut_bilgi_metni(), mup=mup)
            return True
        hedef, mesaj = _DM_KOMUT_HEDEF.get(cmd, (None, None))
        if not mesaj:
            return False
        if mid:
            try:
                d_msg(cid, mid)
            except Exception:
                pass
        _dm_hedef_ac(uid, hedef, cmd)
        return True
    hedef, mesaj = _DM_KOMUT_HEDEF.get(cmd, (None, None))
    if not mesaj:
        if cmd in _DM_KOMUT_REHBER:
            mesaj, hedef = "Kullanım rehberi DM'de: ❓ Nasıl Kullanılır?", "dm"
        else:
            return False
    link = bot_dm_linki()
    mup = None
    if link and hedef:
        mup = {"inline_keyboard": [[{"text": "🤖 DM'de Aç",
                                     "url": link.replace("start=dm", f"start={hedef}")}]]}
    if mid:
        try:
            d_msg(cid, mid)
        except Exception:
            pass
    r = s_msg(cid, f"ℹ️ {mesaj}", mup=mup)
    if r and r.get("ok"):
        threading.Thread(target=her_yerde_gecikmeli_sil,
                         args=(cid, r["result"]["message_id"], 30)).start()
    return True


def wiz_basla(uid, uname, own_name, mid=None):
    # v2.88: yılbaşı döneminde yeni çekiliş başlatma kapalı (mevcut akışlar etkilenmez)
    if yeni_yil_kapali_mi():
        wiz_sil(uid)
        dm_panel(uid, yeni_yil_kapali_metni(), yeni_yil_kapali_mup(), mid or None)
        return False
    simdi = time.time()
    for k in list(sihirbaz_db.keys()):
        try:
            if simdi - float(sihirbaz_db[k].get("ts", 0)) > 86400:
                del sihirbaz_db[k]
        except Exception:
            del sihirbaz_db[k]
    sihirbaz_db[str(uid)] = {
        "adim": "grup",
        "ts": simdi,
        "uname": uname or "",
        "own_name": own_name or "Yönetici",
        "mid": mid or 0,
        "cidler": [],
        "hedef_adlar": {}
    }
    wiz_kaydet()
    wiz_gruplar(uid)
    return True

def wiz_gruplar(uid, ekle=False):
    st = wiz_al(uid)
    if not st:
        return
    st["adim"] = "grup_manuel_ekle" if ekle else "grup"
    wiz_kaydet()
    satirlar = []
    adaylar = {}
    secili = {str(x) for x in (st.get("cidler") or [])}
    # 1) Botun gördüğü gruplar
    for c, info in list(gruplar_db.items()):
        if isinstance(info, dict):
            adaylar[str(c)] = {"ad": info.get("ad"),
                               "son": float(info.get("son", 0) or 0)}
    # 2) Yetki listesi ve /yetki modu kayıtlarındaki gruplar
    for kaynak in (yetkililer, ayarlar):
        if isinstance(kaynak, dict):
            for c in list(kaynak.keys()):
                c = str(c)
                try:
                    if int(c) >= 0:
                        continue
                except Exception:
                    continue
                adaylar.setdefault(c, {"ad": None, "son": 0})
    # 3) Kullanıcının pasif olarak görüldüğü gruplar
    u_kayit = uyegruplar_db.get(str(uid))
    if isinstance(u_kayit, dict):
        for c, ts in list(u_kayit.items()):
            c = str(c)
            try:
                if int(c) >= 0:
                    continue
            except Exception:
                continue
            bilgi = adaylar.setdefault(c, {"ad": None, "son": 0})
            bilgi["son"] = max(bilgi["son"], float(ts or 0))
    sirali = sorted(adaylar.items(), key=lambda x: x[1].get("son", 0), reverse=True)
    kontrol, ad_sorgu = 0, 0
    for c, info in sirali:
        if c in secili:
            continue
        if kontrol >= 60:
            break
        kontrol += 1
        ad = info.get("ad")
        if not ad:
            if ad_sorgu >= 20:
                ad = c  # isim çözümlenemeyen grubu da cid ile göster
            else:
                ad_sorgu += 1
                ad = grup_adi_al(c)
                if ad == c:
                    ad = c  # getChat başarısız oldu; grubu yine de listele
                grup_kaydet(c, ad)
        goster, yetkili = grup_erisim_bilgi(c, uid, st.get("uname"))
        if not goster:
            continue
        etiket = f"{sohbet_emoji(c)} {ad[:34]}"
        if c in c_data:
            etiket += " ⏳"
        elif not yetkili:
            etiket += " (yetkiniz yok)"
        prefix = "wiz:gek" if ekle else "wiz:g"
        satirlar.append([{"text": etiket, "callback_data": f"{prefix}:{c}"}])
        if len(satirlar) >= 15:
            break
    geri = "wiz:hedef" if ekle else "wiz:menu"
    geri_txt = "⬅️ Geri"
    satirlar.append([{"text": "✍️ Elle grup/kanal gir",
                      "callback_data": "wiz:gek:manuel" if ekle else "wiz:g:manuel"},
                     {"text": "🔄 Yenile", "callback_data": "wiz:hek" if ekle else "wiz:yeni"}])
    satirlar.append([{"text": geri_txt, "callback_data": geri}])
    metin = ("🏠 <b>Hangi grup veya kanalda çekiliş yapmak istiyorsunuz?</b>\n\n"
             "Botla ortak olduğunuz sohbetler listelenir. Görünmeyen bir grup/kanal için "
             "<b>Elle grup/kanal gir</b> seçeneğini kullanabilirsiniz.\n"
             "🔒 <i>(yetkiniz yok)</i> yazan sohbetlerde çekiliş başlatma yetkiniz bulunmuyor.\n"
             "⏳ yazan sohbetlerde zaten aktif bir çekiliş var.\n"
             "📣 Kanallarda botun <b>yönetici</b> ve mesaj gönderme yetkisi olması gerekir.\n"
             "📣 kanal, 👥 grup demektir.\n"
             "Aynı çekilişi birden çok gruba/kanala yayınlayabilirsiniz; katılımcı havuzu ortaktır.")
    if len(satirlar) == 3:
        metin += "\n\n⚠️ Ortak sohbet bulunamadı; ID, @kullanıcıadı veya t.me bağlantısı girebilirsiniz."
    wiz_panel(uid, metin, mup={"inline_keyboard": satirlar})

def wiz_hedef_goster(uid):
    """Seçilen grup/kanalları gösterir ve birden fazla hedef eklemeye izin verir."""
    st = wiz_al(uid)
    if not st:
        return
    st["adim"] = "hedef"
    wiz_kaydet()
    cidler = [str(x) for x in (st.get("cidler") or [])]
    satirlar = []
    for c in cidler:
        ad = (gruplar_db.get(c) or {}).get("ad") or st.get("hedef_adlar", {}).get(c) or c
        satirlar.append([{"text": f"🗑 {ad[:38]}", "callback_data": f"wiz:hkaldır:{c}"}])
    satirlar.append([{"text": "➕ Başka grup/kanal ekle", "callback_data": "wiz:hek"},
                     {"text": "✅ Devam Et", "callback_data": "wiz:hedevam"}])
    satirlar.append([{"text": "❌ Kurulumu İptal Et", "callback_data": "wiz:iptal"}])
    liste = "\n".join([f"• {html_t(st.get('hedef_adlar', {}).get(c, c))}" for c in cidler])
    wiz_panel(uid, "🎯 <b>Çekiliş yayınlanacak yerler</b>\n\n" + liste
                   + "\n\nBirden fazla grup/kanal seçebilirsiniz. Katılımcılar hangi "
                     "gruptan katılırsa katılsın <b>aynı çekilişe</b> katılmış olur.",
              mup={"inline_keyboard": satirlar})

def grup_coz(param):
    """Grup ID, @kullanıcıadı veya t.me bağlantısını çözer."""
    p = (param or "").strip()
    if not p:
        return None, None
    if p.startswith("https://t.me/"):
        p = p[len("https://t.me/"):]
    elif p.startswith("t.me/"):
        p = p[len("t.me/"):]
    p = p.split("?")[0].strip("/")
    if p.startswith("c/"):
        return None, None
    if p.startswith("@"):
        hedef = p
    elif re.fullmatch(r"-?\d+", p):
        hedef = p
    else:
        hedef = "@" + p
    r = api("getChat", {"chat_id": hedef})
    if r and r.get("ok"):
        res = r["result"]
        return str(res.get("id")), res.get("title", hedef)
    return None, None

def wiz_grup_sec(uid, gid, ekle=False):
    """Bir grup/kanalı hedef listesine ekler (ekle=False ise listeyi sıfırlar)."""
    st = wiz_al(uid)
    if not st:
        return False, "Kurulum bulunamadı."
    gid = str(gid)
    try:
        if int(gid) > 0:
            return False, "Grup/kanal ID'si negatif sayı olmalıdır."
    except Exception:
        return False, "Geçersiz grup/kanal."
    r = api("getChat", {"chat_id": gid})
    if not (r and r.get("ok")):
        return False, "Grup/kanal bulunamadı veya bot orada değil."
    bilgi = r.get("result") or {}
    ad = bilgi.get("title") or gid
    tip = bilgi.get("type") or ""
    if gid in c_data:
        return False, "Bu sohbette zaten aktif bir çekiliş var."
    cidler = [str(x) for x in (st.get("cidler") or [])] if ekle else []
    if gid in cidler:
        return False, "Bu sohbet zaten seçili."
    if len(cidler) >= 10:
        return False, "En fazla 10 grup/kanal seçebilirsiniz."
    if tip == "channel":
        # Kanala mesaj göndermek için botun yönetici olması gerekir.
        bot_id = bot_kendi_id()
        if bot_id:
            br = api("getChatMember", {"chat_id": gid, "user_id": bot_id})
            bstat = (br.get("result") or {}).get("status") if br and br.get("ok") else ""
            if bstat not in ("creator", "administrator"):
                return False, "Bot bu kanalda yönetici değil; mesaj gönderemez."
    if not grup_yetkisi_var(gid, uid, st.get("uname")):
        return False, "Bu sohbette çekiliş başlatma yetkiniz yok."
    cidler.append(gid)
    st["cidler"] = cidler
    st["cid"] = cidler[0]
    st.setdefault("hedef_adlar", {})[gid] = ad
    st["grup_adi"] = st["hedef_adlar"].get(cidler[0], cidler[0])
    st["hedef_tip"] = tip
    grup_kaydet(gid, ad, tip)
    wiz_kaydet()
    wiz_hedef_goster(uid)
    return True, ""

def wiz_w_goster(uid):
    st = wiz_al(uid)
    st["adim"] = "w"
    wiz_kaydet()
    satirlar = [[{"text": "1", "callback_data": "wiz:w:1"},
                 {"text": "2", "callback_data": "wiz:w:2"},
                 {"text": "3", "callback_data": "wiz:w:3"}],
                [{"text": "4", "callback_data": "wiz:w:4"},
                 {"text": "5", "callback_data": "wiz:w:5"},
                 {"text": "✍️ Özel", "callback_data": "wiz:w:ozel"}],
                [{"text": "⬅️ Geri", "callback_data": "wiz:yeni"}]]
    wiz_panel(uid, f"🏆 <b>Asıl kazanan sayısı kaç olsun?</b>\n\n"
                   f"👥 Grup: <b>{html_t(st.get('grup_adi', ''))}</b>",
              mup={"inline_keyboard": satirlar})

def wiz_b_goster(uid):
    st = wiz_al(uid)
    st["adim"] = "b"
    wiz_kaydet()
    satirlar = [[{"text": "0 (Yedek yok)", "callback_data": "wiz:b:0"},
                 {"text": "1", "callback_data": "wiz:b:1"},
                 {"text": "2", "callback_data": "wiz:b:2"}],
                [{"text": "3", "callback_data": "wiz:b:3"},
                 {"text": "4", "callback_data": "wiz:b:4"},
                 {"text": "5", "callback_data": "wiz:b:5"}],
                [{"text": "✍️ Özel", "callback_data": "wiz:b:ozel"}],
                [{"text": "⬅️ Geri", "callback_data": "wiz:geri:w"}]]
    wiz_panel(uid, f"🎖 <b>Yedek kazanan sayısı kaç olsun?</b>\n\n"
                   f"🏆 Asıl: <b>{st.get('w', 1)}</b>",
              mup={"inline_keyboard": satirlar})

def wiz_sure_goster(uid):
    st = wiz_al(uid)
    st["adim"] = "sure"
    st["limit_bekle"] = False
    wiz_kaydet()
    satirlar = [
        [{"text": "⏱ Dakika", "callback_data": "wiz:sure:dk"},
         {"text": "🕘 Saat", "callback_data": "wiz:sure:saat"}],
        [{"text": "📅 Tarih & Saat", "callback_data": "wiz:sure:tarih"}],
        [{"text": "⏱ + 🎯 Süre ve limit", "callback_data": "wiz:sure:ikisi"}],
        [{"text": "⬅️ Geri", "callback_data": "wiz:geri:b"}]
    ]
    wiz_panel(uid, "⏱ <b>Süre zorunlu</b>\n\n"
                   "Çekilişin sonsuza kadar sürmemesi için bir süre seçmelisiniz. "
                   "İsterseniz katılım limiti de ekleyebilirsiniz; hangisi önce "
                   "dolarsa çekiliş o zaman biter.",
              mup={"inline_keyboard": satirlar})

def wiz_zaman_turu_goster(uid):
    st = wiz_al(uid)
    st["adim"] = "sure_ikisi"
    wiz_kaydet()
    satirlar = [
        [{"text": "⏱ Dakika", "callback_data": "wiz:sure:dk"},
         {"text": "🕘 Saat", "callback_data": "wiz:sure:saat"}],
        [{"text": "📅 Tarih & Saat", "callback_data": "wiz:sure:tarih"}],
        [{"text": "⬅️ Geri", "callback_data": "wiz:geri:sure"}]
    ]
    wiz_panel(uid, "⏱ <b>Süre türünü seçin</b>\n\nSüre dolunca veya limit dolunca "
                   "çekiliş biter.", mup={"inline_keyboard": satirlar})

def wiz_dk_goster(uid):
    st = wiz_al(uid)
    st["adim"] = "sure_dk"
    wiz_kaydet()
    satirlar = [[{"text": "5 dk", "callback_data": "wiz:dk:5"},
                 {"text": "15 dk", "callback_data": "wiz:dk:15"},
                 {"text": "30 dk", "callback_data": "wiz:dk:30"}],
                [{"text": "60 dk", "callback_data": "wiz:dk:60"},
                 {"text": "120 dk", "callback_data": "wiz:dk:120"},
                 {"text": "✍️ Özel", "callback_data": "wiz:dk:ozel"}],
                [{"text": "⬅️ Geri", "callback_data": "wiz:geri:sure"}]]
    wiz_panel(uid, "⏱ <b>Kaç dakika sürsün?</b>", mup={"inline_keyboard": satirlar})

def wiz_saat_goster(uid):
    st = wiz_al(uid)
    st["adim"] = "sure_saat"
    wiz_kaydet()
    satirlar = [[{"text": "1 saat", "callback_data": "wiz:saat:1"},
                 {"text": "3 saat", "callback_data": "wiz:saat:3"},
                 {"text": "6 saat", "callback_data": "wiz:saat:6"}],
                [{"text": "12 saat", "callback_data": "wiz:saat:12"},
                 {"text": "24 saat", "callback_data": "wiz:saat:24"},
                 {"text": "✍️ Özel", "callback_data": "wiz:saat:ozel"}],
                [{"text": "⬅️ Geri", "callback_data": "wiz:geri:sure"}]]
    wiz_panel(uid, "🕘 <b>Kaç saat sürsün?</b>", mup={"inline_keyboard": satirlar})

def wiz_limit_goster(uid):
    st = wiz_al(uid)
    st["adim"] = "limit"
    wiz_kaydet()
    satirlar = [[{"text": "10 kişi", "callback_data": "wiz:limit:10"},
                 {"text": "25 kişi", "callback_data": "wiz:limit:25"},
                 {"text": "50 kişi", "callback_data": "wiz:limit:50"}],
                [{"text": "100 kişi", "callback_data": "wiz:limit:100"},
                 {"text": "250 kişi", "callback_data": "wiz:limit:250"},
                 {"text": "✍️ Özel", "callback_data": "wiz:limit:ozel"}],
                [{"text": "⬅️ Geri", "callback_data": "wiz:geri:sure"}]]
    wiz_panel(uid, f"🎯 <b>Katılım limiti kaç kişi olsun?</b>\n\n"
                   f"Limit en az asıl + yedek sayısı kadar olmalı "
                   f"(en az <b>{st.get('w', 1) + st.get('b', 0)}</b>).",
              mup={"inline_keyboard": satirlar})

def wiz_sure_sonrasi(uid):
    st = wiz_al(uid)
    if not st:
        return
    if st.get("limit_bekle"):
        st["limit_bekle"] = False
        wiz_kaydet()
        wiz_limit_goster(uid)
    else:
        wiz_soru_goster(uid)

def wiz_soru_goster(uid):
    st = wiz_al(uid)
    st["adim"] = "soru"
    wiz_kaydet()
    geri = "wiz:geri:limit" if int(st.get("limit", 0) or 0) > 0 else "wiz:geri:sure"
    satirlar = [[{"text": "✅ Evet, soru ekle", "callback_data": "wiz:soru:evet"}],
                [{"text": "➡️ Hayır, sorusuz devam", "callback_data": "wiz:soru:hayir"}],
                [{"text": "⬅️ Geri", "callback_data": geri}]]
    wiz_panel(uid, "❓ <b>Katılım sorusu eklemek ister misiniz?</b>\n\n"
                   "Örneğin VDSL/fiber gibi bir altyapı sorusu sorabilirsiniz. "
                   "Birincil seçeneği işaretleyenler kura havuzunda öncelikli olur.",
              mup={"inline_keyboard": satirlar})

def wiz_secenek_goster(uid):
    st = wiz_al(uid)
    st["adim"] = "secenek"
    wiz_kaydet()
    secenekler = st.get("secenekler", [])
    liste = "\n".join([f"{i + 1}. {html_t(s.get('etiket', ''))}" for i, s in enumerate(secenekler)])
    satirlar = [[{"text": "➕ Seçenek Ekle", "callback_data": "wiz:secenek:ekle"}]]
    if len(secenekler) >= 2:
        satirlar.append([{"text": "✅ Seçenekleri Bitir", "callback_data": "wiz:secenek:bitir"}])
    satirlar.append([{"text": "⬅️ Geri", "callback_data": "wiz:geri:soru"}])
    satirlar.append([{"text": "✏️ Soru metnini değiştir", "callback_data": "wiz:soru:metin"}])
    wiz_panel(uid, f"❓ <b>Katılım sorusu:</b> {html_t(st.get('soru_metin', ''))}\n\n"
                   f"<b>Seçenekler:</b>\n{liste if liste else '(henüz yok)'}\n\n"
                   f"En az 2 seçenek ekleyin. Buton metinleri kısa olmalı.",
              mup={"inline_keyboard": satirlar})

def wiz_birincil_goster(uid):
    st = wiz_al(uid)
    st["adim"] = "birincil"
    wiz_kaydet()
    satirlar = [[{"text": f"⭐ {s.get('etiket', '')}"[:60],
                  "callback_data": f"wiz:birincil:{s.get('id')}"}]
               for s in st.get("secenekler", [])]
    satirlar.append([{"text": "⬅️ Seçeneklere dön", "callback_data": "wiz:geri:secenek"}])
    wiz_panel(uid, "⭐ <b>Hangi seçenek birincil hedef?</b>\n\n"
                   "Bu seçeneği işaretleyenler kura havuzunda önce değerlendirilir. "
                   "Yeterli kişi yoksa kalan kazananlar diğer seçeneklerden tamamlanır.",
              mup={"inline_keyboard": satirlar})

def wiz_cevapsiz_goster(uid):
    st = wiz_al(uid)
    st["adim"] = "cevapsiz"
    wiz_kaydet()
    satirlar = [
        [{"text": "↔️ Diğer cevaplar önce", "callback_data": "wiz:cevapsiz:sonra"}],
        [{"text": "❔ Cevapsızlar önce", "callback_data": "wiz:cevapsiz:once"}],
        [{"text": "⬅️ Birincil seçeneğe dön", "callback_data": "wiz:geri:birincil"}]
    ]
    wiz_panel(uid, "🧮 <b>Kura sırası</b>\n\n"
                   "Birincil seçeneği işaretleyenler her zaman ilk sırada, "
                   "daha önce kazanmış olanlar ise her zaman en sonda yer alır.\n\n"
                   "Peki <b>diğer seçenekleri seçenler</b> ile <b>hiç yanıt vermeyenler</b> "
                   "arasındaki sıra ne olsun?",
              mup={"inline_keyboard": satirlar})

def _wiz_soz_geri(uid):
    st = wiz_al(uid) or {}
    if st.get("secenekler") and st.get("birincil"):
        return "wiz:geri:cevapsiz"
    return "wiz:geri:soru"

def wiz_soz_goster(uid):
    """Ayet / hadis / özdeyiş seçimi (isteğe bağlı)."""
    st = wiz_al(uid)
    if not st:
        return
    st["adim"] = "soz"
    wiz_kaydet()
    satirlar = [
        [{"text": "📖 Ayet", "callback_data": "wiz:sozkat:ayet"},
         {"text": "📜 Hadis", "callback_data": "wiz:sozkat:hadis"},
         {"text": "✨ Özdeyiş", "callback_data": "wiz:sozkat:ozdeyis"}],
        [{"text": "✍️ Yazarak ara (örn. Nisâ 34)", "callback_data": "wiz:sozara"}],
        [{"text": "➡️ Atla (rastgele söz)", "callback_data": "wiz:sozatla"}],
        [{"text": "⬅️ Geri", "callback_data": _wiz_soz_geri(uid)}]
    ]
    mevcut = ""
    if st.get("soz"):
        mevcut = ("✅ <b>Seçilen söz:</b> " + html_t(soz_kisa(st["soz"], 90))
                  + "\n\nBaşka bir söz seçmek için kategorilerden devam edebilirsiniz.")
        satirlar.insert(-1, [{"text": "🗑 Seçimi kaldır", "callback_data": "wiz:sozkaldir"}])
    wiz_panel(uid, "🌱 <b>Çekilişe bir ayet / hadis / özdeyiş eklemek ister misiniz?</b>\n\n"
                   "Butonlardan seçebilir veya metin yazarak arayabilirsiniz. "
                   "Yazdığınız metin kayıtlı bir sözle eşleşirse onayınız istenir. "
                   "Atlarsanız rastgele söz eklenir.\n\n" + mevcut,
              mup={"inline_keyboard": satirlar})

def wiz_soz_kategori_goster(uid, kat, sayfa=0):
    st = wiz_al(uid)
    if not st:
        return
    st["adim"] = "soz"
    st["soz_kat"] = kat
    wiz_kaydet()
    kayitlar = [k for k in soz_kayitlari() if k.get("kategori") == kat]
    # Sayfalama: sayfa başına 10 kayıt
    SAYFA_ADET = 10
    toplam_sayfa = max(1, math.ceil(len(kayitlar) / SAYFA_ADET))
    try:
        sayfa = int(sayfa)
    except Exception:
        sayfa = 0
    sayfa = max(0, min(sayfa, toplam_sayfa - 1))
    ilk = sayfa * SAYFA_ADET
    son = ilk + SAYFA_ADET
    satirlar = []
    for i, k in enumerate(kayitlar[ilk:son]):
        # sozsec callback'i tüm listedeki gerçek konumu kullanır (ilk + i)
        satirlar.append([{"text": f"{ilk + i + 1}. {soz_kisa(k['metin'], 52)}",
                          "callback_data": f"wiz:sozsec:{kat}:{ilk + i}"}])
    if not satirlar:
        satirlar.append([{"text": "(Bu kategoride kayıt yok)", "callback_data": "wiz:soz"}])
    if toplam_sayfa > 1:
        sayfa_satiri = []
        if sayfa > 0:
            sayfa_satiri.append({"text": "⬅️ Önceki",
                                 "callback_data": f"wiz:sozsayfa:{kat}:{sayfa - 1}"})
        sayfa_satiri.append({"text": f"{sayfa + 1}/{toplam_sayfa}",
                             "callback_data": "wiz:noop"})
        if sayfa < toplam_sayfa - 1:
            sayfa_satiri.append({"text": "Sonraki ➡️",
                                 "callback_data": f"wiz:sozsayfa:{kat}:{sayfa + 1}"})
        satirlar.append(sayfa_satiri)
    satirlar.append([{"text": "💡 Bu kategoriye öneri gönder",
                      "callback_data": f"wiz:oner:kat:{kat}"}])
    satirlar.append([{"text": "⬅️ Söz seçimine dön", "callback_data": "wiz:soz"}])
    sayfa_bilgi = (f"\n\nSayfa {sayfa + 1}/{toplam_sayfa} • Toplam {len(kayitlar)} kayıt"
                   if toplam_sayfa > 1 else "")
    wiz_panel(uid, f"{SOZ_KATEGORI_ETIKET.get(kat, '🌱 Söz')} <b>seçin</b>{sayfa_bilgi}\n\n"
                   "Bir söz seçtiğinizde son onayınız sorulur.",
              mup={"inline_keyboard": satirlar})

def _soz_sec(uid, kat, idx):
    kayitlar = [k for k in soz_kayitlari() if k.get("kategori") == kat]
    try:
        idx = int(idx)
    except Exception:
        return False
    if not (0 <= idx < len(kayitlar)):
        return False
    st = wiz_al(uid)
    if not st:
        return False
    soz_db = v_yukle(SOZ_FILE)
    st["soz_idx"] = int((soz_db.get(str(uid), 0) or 0)) or 0
    st["soz"] = kayitlar[idx]["metin"]
    wiz_kaydet()
    wiz_soz_onay_goster(uid, yazili=False)
    return True

def wiz_soz_onay_goster(uid, yazili=True):
    st = wiz_al(uid)
    if not st:
        return
    st["adim"] = "soz"
    wiz_kaydet()
    soru = ("Bu <b>yazarak seçtiğiniz söz/ayet/hadis</b> doğru mu?"
            if yazili else "Bu <b>buton ile seçtiğiniz söz/ayet/hadis</b> doğru mu?")
    wiz_panel(uid, f"❓ {soru}\n\n🌱 <i>\"{html_t(st.get('soz', ''))}\"</i>\n\n"
                   "Onaylarsanız çekiliş mesajında görünür.",
              mup={"inline_keyboard": [
                  [{"text": "✅ Evet, bu olsun", "callback_data": "wiz:sozonay"}],
                  [{"text": "⬅️ Geri", "callback_data": "wiz:soz"}]]})

def wiz_oner_kategori_goster(uid, geri="wiz:soz", mid=None):
    satirlar = [[{"text": v, "callback_data": f"onr:kat:{k}"}]
                for k, v in SOZ_KATEGORI_ETIKET.items()]
    satirlar.append([{"text": "⬅️ Geri", "callback_data": geri}])
    d = wiz_al(uid)
    if not d:
        sihirbaz_db[str(uid)] = {"ts": time.time()}
        d = sihirbaz_db[str(uid)]
    d["oner_geri"] = geri
    d["mid"] = mid or d.get("mid") or 0
    wiz_kaydet()
    wiz_panel(uid, "💡 <b>Hangi kategoriye öneri göndermek istersiniz?</b>\n\n"
                   "Öneriniz bot sahibine iletilir; onaylanırsa sözler listesine eklenir "
                   "ve size DM'den bilgi verilir.",
              mup={"inline_keyboard": satirlar})

def kisi_etiketi(uid, uname="", isim=""):
    """Profile tıklanabilir kullanıcı etiketi: @kullanıcıadı → ad → ID."""
    uname = str(uname or "").strip().lstrip("@")
    yazi = f"@{uname}" if uname else (str(isim or "").strip() or str(uid))
    return f'<a href="tg://user?id={html_ozellik(str(uid))}">{html_t(yazi)}</a>'

def kullanici_etiket(ad, uid):
    """Grup mesajlarında etiket: ad @kullanıcıadı ise o, değilse görünen ad, o da yoksa ID."""
    ad = str(ad or "").strip()
    if ad.startswith("@"):
        return kisi_etiketi(uid, ad, "")
    return kisi_etiketi(uid, "", ad)


def oneri_kaydet_ve_bildir(uid, kat, metin, kaynak, uname="", isim=""):
    """Kullanıcı önerisini kaydeder, sahibine onay/red butonuyla iletir."""
    oid = str(int(time.time() * 1000)) + str(random.randint(10, 99))
    db = v_yukle(ONERI_FILE)
    db.setdefault("bekleyen", {})[oid] = {
        "uid": str(uid), "kategori": kat,
        "metin": " ".join(str(metin).split()),
        "kaynak": " ".join(str(kaynak or "").split()),
        "uname": str(uname or ""), "isim": str(isim or ""),
        "ts": time.time()
    }
    v_kaydet(ONERI_FILE, db)
    for sahip in sahipler():
        try:
            s_msg(sahip, f"💡 <b>Yeni söz önerisi</b> ({SOZ_KATEGORI_ETIKET.get(kat, kat)})\n\n"
                         f"🌱 {html_t(metin)}\n📚 Kaynak: {html_t(kaynak)}\n"
                         f"👤 Öneren: {kisi_etiketi(uid, uname, isim)}",
                  mup={"inline_keyboard": [
                      [{"text": "✅ Onayla", "callback_data": f"onr:on:{oid}"},
                       {"text": "❌ Reddet", "callback_data": f"onr:red:{oid}"}],
                      [{"text": "⬅️ Geri", "callback_data": "onr:menu"}]]})
        except Exception:
            pass
    return oid

def oneri_callback(cb, cid, uid):
    """Sahibin öneri onay/red butonları ve üye öneri menüsü."""
    data = cb.get("data", "")
    mid = cb["message"]["message_id"]

    def cevap(t=None, alert=False):
        threading.Thread(target=api, args=("answerCallbackQuery", {
            "callback_query_id": cb["id"], "text": t or "", "show_alert": alert})).start()

    if data == "onr:menu":
        wiz_oner_kategori_goster(uid, "panel:menu", mid)
        cevap()
        return
    if data.startswith("onr:kat:"):
        kat = data.split(":", 2)[2]
        st = wiz_al(uid) or {}
        if not st:
            sihirbaz_db[str(uid)] = {"ts": time.time()}
            st = sihirbaz_db[str(uid)]
        st["mid"] = mid
        st["oner_kat"] = kat
        st["oner_geri"] = "onr:menu"
        st["adim"] = "oner_metin"
        wiz_kaydet()
        wiz_panel(uid, "✍️ <b>Önerilecek sözün metnini yazın</b>\n\n"
                       f"Kategori: {SOZ_KATEGORI_ETIKET.get(kat, kat)}\n"
                       "Ardından kaynağını gireceksiniz.",
                   mup={"inline_keyboard": [[
                       {"text": "⬅️ Geri", "callback_data": "onr:menu"}]]})
        cevap()
        return
    if data.startswith("onr:on:") or data.startswith("onr:red:"):
        if not bot_sahibi_mi(uid):
            cevap("🚫 Bu işlemi yalnızca bot sahibi yapabilir.", True)
            return
        onay = data.startswith("onr:on:")
        oid = data.split(":", 2)[2]
        db = v_yukle(ONERI_FILE)
        bekleyen = db.get("bekleyen") or {}
        o = bekleyen.pop(oid, None)
        if not o:
            cevap("⚠️ Öneri bulunamadı veya zaten işlendi.", True)
            d_msg(cid, mid)
            return
        if onay:
            metin = o.get("metin") or ""
            db.setdefault("onaylanan", []).append({
                "metin": metin, "kategori": o.get("kategori") or soz_kategori_bul(metin),
                "kaynak": o.get("kaynak") or "", "uid": o.get("uid"), "ts": time.time()})
            bilgi = "✅ <b>Öneri Ayetiniz eklenmiştir.</b>\nTeşekkürler!"
            sahip_bilgi = "✅ Öneri onaylandı ve listeye eklendi."
        else:
            bilgi = "❌ <b>Öneri Ayetiniz eklenmemiştir.</b>\nTeşekkürler!"
            sahip_bilgi = "❌ Öneri reddedildi."
        v_kaydet(ONERI_FILE, db)
        try:
            s_msg(o.get("uid"), bilgi)
        except Exception:
            pass
        e_msg(cid, mid, sahip_bilgi + "\n\n" + html_t(o.get("metin", "")), mup={})
        cevap("İşlendi.")
        return

def wiz_metin_goster(uid):
    st = wiz_al(uid)
    _oniz = st.get("onizleme_mid")
    if _oniz:
        try:
            d_msg(str(uid), _oniz)
        except Exception:
            pass
        st.pop("onizleme_mid", None)
        if str(st.get("mid")) == str(_oniz):
            st["mid"] = 0
    st["adim"] = "metin"
    wiz_kaydet()
    geri = "wiz:geri:soz"
    satirlar = [[{"text": "📄 Varsayılan panel", "callback_data": "wiz:metin:yok"}],
                [{"text": "✍️ Özel metin / fotoğraf gönder", "callback_data": "wiz:metin:ozel"}],
                [{"text": "⬅️ Geri", "callback_data": geri}]]
    wiz_panel(uid, "🖼 <b>Çekiliş mesajı</b>\n\nVarsayılan paneli kullanabilir veya "
                   "bu DM'de özel bir metin/fotoğraf gönderebilirsiniz. Gönderdiğiniz "
                   "içerik gruba çekiliş mesajı olarak aktarılır.",
              mup={"inline_keyboard": satirlar})

def wiz_sponsor_goster(uid):
    st = wiz_al(uid)
    st["adim"] = "sponsor"
    wiz_kaydet()
    mevcut = " ".join(str(st.get("sponsor") or "").split())
    satirlar = []
    if mevcut:
        satirlar.append([{"text": "✅ Bu sponsorla devam", "callback_data": "wiz:sponsor:devam"}])
        satirlar.append([{"text": "✏️ Sponsoru değiştir", "callback_data": "wiz:sponsor:ekle"}])
        satirlar.append([{"text": "🗑 Sponsoru kaldır", "callback_data": "wiz:sponsor:sil"}])
    else:
        satirlar.append([{"text": "➕ Sponsor ekle", "callback_data": "wiz:sponsor:ekle"}])
        satirlar.append([{"text": "➡️ Sponsorsuz devam", "callback_data": "wiz:sponsor:yok"}])
    satirlar.append([{"text": "⬅️ Geri", "callback_data": "wiz:geri:metin"}])
    durum = ""
    if mevcut:
        durum = f"🤝 <b>Seçilen sponsor:</b> {html_t(mevcut)}\n\n"
    wiz_panel(uid, "🤝 <b>Sponsor eklemek ister misiniz?</b>\n\n"
                   "Sponsor; ödülü sağlayan kişi veya kurumdur. Çekiliş mesajında "
                   "<b>Düzenleyen</b> satırının hemen altında görünür. "
                   "Çekilişi yine siz başlatır ve yönetirsiniz.\n\n"
                   f"{durum}"
                   "İsim, @kullanıcı adı veya bağlantı yazabilirsiniz. "
                   "Sponsor zorunlu değildir.",
              mup={"inline_keyboard": satirlar})

def sart_aday_sohbetler(uid, st):
    """Şart olarak eklenebilecek kanal/gruplar: botun YÖNETİCİ olduğu sohbetler
    (son görülene göre sıralı, en fazla 10).
    Dönüş: (liste, botun yönetici olmadığı için listelenmeyen sohbet sayısı)"""
    secili = {str(x.get("id")) for x in (st.get("sartlar") or [])}
    adaylar = {}
    for c, info in list(gruplar_db.items()):
        if isinstance(info, dict):
            adaylar[str(c)] = {"ad": info.get("ad"),
                               "son": float(info.get("son", 0) or 0)}
    for kaynak in (yetkililer, ayarlar):
        if isinstance(kaynak, dict):
            for c in list(kaynak.keys()):
                c = str(c)
                try:
                    if int(c) >= 0:
                        continue
                except Exception:
                    continue
                adaylar.setdefault(c, {"ad": None, "son": 0})
    u_kayit = uyegruplar_db.get(str(uid))
    if isinstance(u_kayit, dict):
        for c, ts in list(u_kayit.items()):
            c = str(c)
            try:
                if int(c) >= 0:
                    continue
            except Exception:
                continue
            bilgi = adaylar.setdefault(c, {"ad": None, "son": 0})
            bilgi["son"] = max(bilgi["son"], float(ts or 0))
    cikti = []
    gizli = 0
    kontrol = 0          # en fazla 20 sohbet sorgulanır (panel hızlı açılsın)
    for c, info in sorted(adaylar.items(), key=lambda x: x[1].get("son", 0), reverse=True):
        if c in secili:
            continue
        if kontrol >= 20:
            break
        kontrol += 1
        if not bot_yonetici_mi(c):
            gizli += 1
            continue
        ad = info.get("ad") or grup_adi_al(c)
        cikti.append((c, ad or c))
        if len(cikti) >= 10:
            break
    return cikti, gizli


def wiz_sart_ekle_goster(uid):
    """Şart ekleme: önce kayıtlı sohbetler buton olarak, altında elle giriş.
    Yalnızca botun yönetici olduğu sohbetler listelenir; yönetici olmadığı
    sohbetler seçilemediği için gösterilmez."""
    st = wiz_al(uid)
    if not st:
        return
    st["adim"] = "sart_aday"
    wiz_kaydet()
    adaylar, gizli = sart_aday_sohbetler(uid, st)
    satirlar = []
    for c, ad in adaylar:
        satirlar.append([{"text": f"{sohbet_emoji(c)} {str(ad)[:34]}",
                          "callback_data": f"wiz:sart:g:{c}"}])
    satirlar.append([{"text": "✍️ Elle gir (@kullanıcıadı / ID)",
                      "callback_data": "wiz:sart:elle"}])
    satirlar.append([{"text": "⬅️ Geri", "callback_data": "wiz:geri:sart"}])
    metin = ("🔒 <b>Şart olarak eklenecek kanal/grup</b>\n\n"
             "Listeden seçin veya elle <code>@kullanıcıadı</code> / ID girin.\n"
             "⚠️ Botun o kanal/grupta <b>yönetici</b> olması gerekir; üye olması "
             "yetmez (üyelik sorgusu yalnızca yöneticiyken garanti edilir).\n"
             "📌 Yalnızca botun yönetici olduğu sohbetler listelenir.")
    if gizli:
        metin += f"\n🚫 Yönetici olmadığı sohbet sayısı: <b>{gizli}</b> (listelenmedi)"
    if not adaylar:
        metin += ("\n\nℹ️ Listelenecek sohbet yok. Botu gruba/kanala yönetici olarak "
                  "ekleyip tekrar deneyin veya elle girin.")
    wiz_panel(uid, metin, mup={"inline_keyboard": satirlar})


def wiz_sart_goster(uid):
    st = wiz_al(uid)
    st["adim"] = "sart"
    wiz_kaydet()
    sartlar = st.get("sartlar", [])
    satirlar = []
    for i, s in enumerate(sartlar):
        satirlar.append([{"text": f"🗑 {s.get('ad', s.get('id'))}"[:60],
                          "callback_data": f"wiz:sart:sil:{i}"}])
    if len(sartlar) < 5:
        satirlar.append([{"text": "➕ Kanal/Grup Ekle", "callback_data": "wiz:sart:ekle"}])
    if sartlar:
        satirlar.append([{"text": "✅ Şartlarla devam", "callback_data": "wiz:sart:devam"}])
    else:
        satirlar.append([{"text": "➡️ Şartsız devam", "callback_data": "wiz:sart:yok"}])
    satirlar.append([{"text": "⬅️ Geri", "callback_data": "wiz:geri:sponsor"}])
    liste = "\n".join([f"• {html_t(s.get('ad', s.get('id')))}" for s in sartlar]) or "<i>(şart yok)</i>"
    wiz_panel(uid, "🔒 <b>Katılım şartı eklemek ister misiniz?</b>\n\n"
                   "Katılımcıların üye olması gereken kanal/gruplar (en fazla 5).\n"
                   "⚠️ Botun o kanal/grupta <b>yönetici</b> olması gerekir; "
                   "değilse üyelik kontrol edilemez ve şart eklenmez.\n\n"
                   f"<b>Şartlar:</b>\n{liste}",
              mup={"inline_keyboard": satirlar})

def wiz_kargo_goster(uid):
    """Kargo bilgisi adımı (v2.75: akışa bağlandı — şart → kargo → gec → özet)."""
    st = wiz_al(uid)
    if not st:
        return
    st["adim"] = "kargo"
    wiz_kaydet()
    acik = bool(st.get("kargo"))
    satirlar = [
        [{"text": "✅ Açık", "callback_data": "wiz:kargo:ac"}],
        [{"text": "⭕ Kapalı", "callback_data": "wiz:kargo:kapat"}],
        [{"text": "➡️ Devam", "callback_data": "wiz:kargo:devam"}],
        [{"text": "⬅️ Geri", "callback_data": "wiz:geri:sart"}],
    ]
    durum = ("✅ <b>Açık</b> — kazananlardan kargo bilgisi toplanacak."
             if acik else "⭕ <b>Kapalı</b> — kargo bilgisi istenmeyecek.")
    wiz_panel(uid, "📦 <b>Kargo bilgisi topla</b>\n\n"
                   "Kazananlardan ad soyad, açık adres ve telefon bilgisi toplamak ister misiniz?\n"
                   "Bilgiler yalnızca size (organizatöre) DM ile iletilir; grupta görünmez.\n\n"
                   f"{durum}",
              mup={"inline_keyboard": satirlar})

def wiz_gec_goster(uid):
    """Çekiliş başladıktan sonra gruba katılanlar katılsın mı? (v2.74)

    Akış: katılım şartı → kargo (v2.75) → sonradan gelenler → özet.

    Evet (varsayılan): sonradan gelenler normal katılımcılarla eşit.
    Hayır: sonradan gelenler ayrı listede tutulur ve kurada en sonda
    (önceki kazananlardan hemen önce) değerlendirilir."""
    st = wiz_al(uid)
    if not st:
        return
    st["adim"] = "gec"
    if st.get("gec_katilim") is None:
        st["gec_katilim"] = True      # varsayılan: herkes katılabilir
    wiz_kaydet()
    acik = bool(st.get("gec_katilim"))
    satirlar = [
        [{"text": "✅ Evet", "callback_data": "wiz:gec:evet"}],
        [{"text": "🚫 Hayır", "callback_data": "wiz:gec:hayir"}],
        [{"text": "➡️ Devam", "callback_data": "wiz:gec:devam"}],
        [{"text": "⬅️ Geri", "callback_data": "wiz:geri:kargo"}],
    ]
    secili = ("✅ <b>Evet</b> — sonradan gelenler normal katılımcı gibi kuraya girer."
              if acik else "🚫 <b>Hayır</b> — sonradan gelenler en sonda değerlendirilir.")
    wiz_panel(uid, "🚪 <b>Sonradan gelenler</b>\n\n"
                   "Sonradan gelenler katılsın mı?\n\n"
                   "✅ Evet — sonradan gelenler normal katılımcı gibi kuraya girer.\n"
                   "🚫 Hayır — sonradan gelenler en sonda değerlendirilir.\n\n"
                   f"📌 Şu anki seçim: {secili}\n"
                   "<i>Bu ayar yalnızca çekiliş başlatılırken sorulur.</i>",
              mup={"inline_keyboard": satirlar})

def wiz_ozet_goster(uid):
    st = wiz_al(uid)
    if st.get("is_photo") and not (st.get("org_txt") or "").strip():
        # Fotoğraf var ama metin yok: özet yerine önce metni iste.
        st["adim"] = "metin_ozel"
        wiz_kaydet()
        wiz_panel(uid, "✍️ <b>Fotoğraf için metin girin</b>\n\n"
                       "Gönderdiğiniz fotoğrafın altında görünecek metni yazın. "
                       "Metni gönderdikten sonra kurulum özetine geçilecek.",
                  mup={"inline_keyboard": [[
                      {"text": "⬅️ Geri", "callback_data": "wiz:geri:metin"}]]})
        return
    st["adim"] = "ozet"
    # Önizleme ile gruba gidecek mesaj aynı olsun diye sözü burada sabitliyoruz.
    if not st.get("soz"):
        soz_db_g = v_yukle(SOZ_FILE)
        owner_idx = int(soz_db_g.get(str(uid), 0) or 0)
        st["soz"] = SOZLER[owner_idx % len(SOZLER)]
        st["soz_idx"] = owner_idx
    wiz_kaydet()

    soru = None
    if (st.get("soru_metin") and len(st.get("secenekler", [])) >= 2
            and st.get("birincil")):
        soru = {"metin": st["soru_metin"],
                "secenekler": st["secenekler"],
                "birincil": st["birincil"]}
    preview_d = {
        "own_name": st.get("own_name", "Yönetici"),
        "w": int(st.get("w", 1)),
        "b": int(st.get("b", 0)),
        "end": int(st.get("bitis", 0) or 0),
        "limit": int(st.get("limit", 0) or 0),
        "soru": soru,
        "soz": st.get("soz", ""),
        "org_txt": st.get("org_txt", ""),
        "sponsor": st.get("sponsor", ""),
        "sartlar": st.get("sartlar") or [],
        "kargo": bool(st.get("kargo")),
        "users": {}, "yeni_users": {}, "eski_users": {}
    }
    onizleme_metni = metin_hazirla(preview_d)
    if soru:
        onizleme_metni += "\n\n❓ <i>Katılım sorusu, katılırken ayrıca sorulacak.</i>"
    if bool(st.get("kargo")):
        onizleme_metni += "\n\n📦 <b>Kargo bilgisi toplama:</b> ✅ Açık"
    # v2.74: sonradan gelenler ayarı (yalnızca çekiliş sahibinin ekranında görünür)
    _gec = st.get("gec_katilim")
    _gec = True if _gec is None else bool(_gec)
    onizleme_metni += ("\n\n🚪 <b>Sonradan gelenler:</b> "
                       + ("✅ Evet — katılabilir" if _gec
                          else "🚫 Hayır — katılmasın (en sonda)"))
    onizleme_mup = {"inline_keyboard": [
        [{"text": "🎁 Katıl • 0 Kişi", "callback_data": "wiz:onizleme_katil"}],
        [{"text": "✅ Gruba Gönder", "callback_data": "wiz:baslat"}],
        [{"text": "❌ İptal", "callback_data": "wiz:iptal"}],
        [{"text": "⬅️ Geri", "callback_data": "wiz:geri:gec"}],
    ]}

    if st.get("is_photo") and st.get("org_mid"):
        _eski_oniz = st.get("onizleme_mid")
        if _eski_oniz and str(_eski_oniz) != str(st.get("mid")):
            try:
                d_msg(str(uid), _eski_oniz)
            except Exception:
                pass
            st.pop("onizleme_mid", None)
        r = api("copyMessage", {
            "chat_id": str(uid),
            "from_chat_id": str(st.get("org_from") or uid),
            "message_id": int(st["org_mid"]),
            "caption": onizleme_metni,
            "parse_mode": "HTML",
            "reply_markup": onizleme_mup})
        if r and r.get("ok"):
            yeni_mid = (r.get("result") or {}).get("message_id")
            eski_mid = st.get("mid")
            if eski_mid and str(eski_mid) != str(yeni_mid):
                try:
                    d_msg(str(uid), eski_mid)
                except Exception:
                    pass
            st["mid"] = yeni_mid
            st["onizleme_mid"] = yeni_mid
            wiz_kaydet()
            return
        wiz_panel(uid, onizleme_metni +
                  "\n\n⚠️ <i>Fotoğraf önizlemesi gösterilemedi; çekilişte kullanılacak.</i>",
                  mup=onizleme_mup)
        return

    # Metin önizlemesi: varsa eski foto önizlemeyi temizle
    _eski_oniz = st.get("onizleme_mid")
    if _eski_oniz and str(_eski_oniz) != str(st.get("mid")):
        try:
            d_msg(str(uid), _eski_oniz)
        except Exception:
            pass
    st.pop("onizleme_mid", None)
    wiz_kaydet()
    wiz_panel(uid, onizleme_metni, mup=onizleme_mup)

def sihirbaz_metin_isle(m, cid, uid, txt):
    st = wiz_al(uid)
    if not st:
        return False
    adim = st.get("adim")
    t = (txt or "").strip()
    if t.lower() == "/iptal":
        wiz_sil(uid)
        dm_menu(uid, st.get("mid"), "❌ Kurulum iptal edildi.")
        return True
    if adim not in ("grup_manuel", "grup_manuel_ekle", "w_ozel", "b_ozel", "dk_ozel", "saat_ozel",
                    "limit_ozel", "tarih", "soru_metin", "secenek", "metin",
                    "metin_ozel", "sponsor_metin", "sart_metin", "sart_aday", "soz_ara",
                    "oner_metin", "oner_kaynak"):
        return False
    if adim == "sart_aday":
        # Liste panelinde elle yazılan bilgi de kabul edilir.
        adim = "sart_metin"
    if not t or t.startswith("/"):
        return False

    def hata(mesaj, geri="wiz:geri:sure"):
        wiz_panel(uid, mesaj, mup={"inline_keyboard": [[
            {"text": "⬅️ Geri", "callback_data": geri}]]})
        try:
            d_msg(cid, m["message_id"])
        except Exception:
            pass

    if adim in ("grup_manuel", "grup_manuel_ekle"):
        ekle = (adim == "grup_manuel_ekle")
        gid, ad = grup_coz(t)
        if not gid:
            hata("⚠️ <b>Grup bulunamadı.</b>\n\nGrup ID'si (örn. <code>-1001234567890</code>), "
                 "@kullanıcıadı veya <code>t.me/...</code> bağlantısı gönderin. "
                 "Özel grup bağlantılarında sayısal ID gerekir.",
                 "wiz:hedef" if ekle else "wiz:yeni")
            return True
        ok, mesaj = wiz_grup_sec(uid, gid, ekle=ekle)
        if not ok:
            hata(f"⚠️ {html_t(mesaj)}", "wiz:hedef" if ekle else "wiz:yeni")
        try:
            d_msg(cid, m["message_id"])
        except Exception:
            pass
        return True

    if adim == "w_ozel":
        try:
            n = int(t)
            if not (1 <= n <= 50):
                raise ValueError
        except Exception:
            hata("⚠️ Asıl kazanan sayısı 1 ile 50 arasında olmalı.", "wiz:geri:w")
            return True
        st["w"] = n
    elif adim == "b_ozel":
        try:
            n = int(t)
            if not (0 <= n <= 50):
                raise ValueError
        except Exception:
            hata("⚠️ Yedek kazanan sayısı 0 ile 50 arasında olmalı.", "wiz:geri:b")
            return True
        st["b"] = n
    elif adim == "dk_ozel":
        try:
            n = int(t)
            if not (1 <= n <= 10080):
                raise ValueError
        except Exception:
            hata("⚠️ Dakika 1 ile 10080 (7 gün) arasında olmalı.", "wiz:geri:dk")
            return True
        st["bitis"] = time.time() + n * 60
        if not st.get("limit_bekle"):
            st["limit"] = 0
    elif adim == "saat_ozel":
        try:
            n = int(t)
            if not (1 <= n <= 720):
                raise ValueError
        except Exception:
            hata("⚠️ Saat 1 ile 720 (30 gün) arasında olmalı.", "wiz:geri:saat")
            return True
        st["bitis"] = time.time() + n * 3600
        if not st.get("limit_bekle"):
            st["limit"] = 0
    elif adim == "limit_ozel":
        try:
            n = int(t)
            if n < st.get("w", 1) + st.get("b", 0):
                raise ValueError
        except Exception:
            hata(f"⚠️ Limit en az <b>{st.get('w', 1) + st.get('b', 0)}</b> olmalı.", "wiz:geri:limit")
            return True
        st["limit"] = n
    elif adim == "tarih":
        try:
            hedef = datetime.strptime(t, "%d.%m.%Y %H:%M")
            if hedef.timestamp() <= time.time():
                raise ValueError
        except Exception:
            hata("⚠️ Geçersiz tarih. Gelecekte bir tarih girin: <code>25.05.2027 14:00</code>", "wiz:geri:sure")
            return True
        st["bitis"] = hedef.timestamp()
        if not st.get("limit_bekle"):
            st["limit"] = 0
    elif adim == "soru_metin":
        if len(t) > 200:
            hata("⚠️ Soru metni çok uzun (en fazla 200 karakter).", "wiz:soru:evet")
            return True
        st["soru_metin"] = t
        st["secenekler"] = []
        st["birincil"] = ""
        wiz_kaydet()
        wiz_secenek_goster(uid)
        try:
            d_msg(cid, m["message_id"])
        except Exception:
            pass
        return True
    elif adim == "secenek":
        if len(t) > 30:
            hata("⚠️ Buton metni çok uzun (en fazla 30 karakter).", "wiz:geri:secenek")
            return True
        secenekler = st.setdefault("secenekler", [])
        if len(secenekler) >= 8:
            hata("⚠️ En fazla 8 seçenek ekleyebilirsiniz.", "wiz:geri:secenek")
            return True
        secenekler.append({"id": f"s{len(secenekler) + 1}", "etiket": t})
        wiz_kaydet()
        wiz_secenek_goster(uid)
        try:
            d_msg(cid, m["message_id"])
        except Exception:
            pass
        return True
    elif adim == "metin":
        _eski_oniz = st.get("onizleme_mid")
        if _eski_oniz:
            try:
                d_msg(str(cid), _eski_oniz)
            except Exception:
                pass
            st.pop("onizleme_mid", None)
            if str(st.get("mid")) == str(_eski_oniz):
                st["mid"] = 0
        st["org_txt"] = mesaj_metni_html(m).strip()
        st["org_mid"] = 0
        st["org_from"] = cid
        st["is_photo"] = False
        wiz_kaydet()
        wiz_sponsor_goster(uid)
        try:
            d_msg(cid, m["message_id"])
        except Exception:
            pass
        return True
    elif adim == "metin_ozel":
        st["org_txt"] = mesaj_metni_html(m).strip()
        st["adim"] = "ozet"
        wiz_kaydet()
        wiz_sponsor_goster(uid)
        try:
            d_msg(cid, m["message_id"])
        except Exception:
            pass
        return True

    if adim == "soz_ara":
        bulunan = soz_ara(t)
        if not bulunan:
            hata("⚠️ Bu metinle eşleşen bir söz bulunamadı. Başka bir metin deneyin "
                 "veya <b>💡 Öneri gönder</b> seçeneğini kullanın.", "wiz:soz")
            return True
        soz_db_a = v_yukle(SOZ_FILE)
        st["soz_idx"] = int(soz_db_a.get(str(uid), 0) or 0)
        st["soz"] = bulunan["metin"]
        wiz_kaydet()
        wiz_soz_onay_goster(uid, yazili=True)
        try:
            d_msg(cid, m["message_id"])
        except Exception:
            pass
        return True

    if adim == "oner_metin":
        if len(t) > 400:
            hata("⚠️ Öneri metni en fazla 400 karakter olabilir.", "wiz:soz")
            return True
        st["oner_metin"] = t
        st["adim"] = "oner_kaynak"
        wiz_kaydet()
        wiz_panel(uid, "📚 <b>Şimdi kaynağı yazın</b>\n\n"
                       "Örnek: <code>Nisa 34</code>, <code>Buhari</code> "
                       "veya özdeyiş için <code>Atatürk</code>.",
                   mup={"inline_keyboard": [[
                       {"text": "⬅️ Geri", "callback_data": "wiz:soz"}]]})
        try:
            d_msg(cid, m["message_id"])
        except Exception:
            pass
        return True

    if adim == "oner_kaynak":
        if len(t) > 120:
            hata("⚠️ Kaynak en fazla 120 karakter olabilir.", "wiz:soz")
            return True
        kat = st.get("oner_kat") or "ozdeyis"
        geri_oner = st.get("oner_geri") or "wiz:soz"
        gonderen = m.get("from") or {}
        oneri_kaydet_ve_bildir(
            uid, kat, st.get("oner_metin", ""), t,
            gonderen.get("username") or "",
            " ".join(x for x in (gonderen.get("first_name"), gonderen.get("last_name")) if x))
        for k in ("oner_metin", "oner_kat", "oner_kaynak", "oner_geri", "oner_donus"):
            st.pop(k, None)
        wiz_kaydet()
        wiz_panel(uid, "✅ <b>Öneriniz bot sahibine iletildi.</b>\n\n"
                       "İncelendikten sonra sonuç size DM'den bildirilecek. "
                       "Onaylanırsa öneri sözü listeye eklenir.",
                   mup={"inline_keyboard": [[
                       {"text": "⬅️ Geri", "callback_data": geri_oner}]]})
        try:
            d_msg(cid, m["message_id"])
        except Exception:
            pass
        return True

    elif adim == "sponsor_metin":
        sponsor = " ".join(t.split())
        if len(sponsor) > 80:
            hata("⚠️ Sponsor bilgisi en fazla <b>80</b> karakter olabilir.", "wiz:geri:sponsor")
            return True
        st["sponsor"] = sponsor
    elif adim == "sart_metin":
        sart, hata_msg = sart_coz(t)
        if not sart:
            hata(hata_msg, "wiz:geri:sart")
            return True
        sartlar = st.get("sartlar", [])
        if len(sartlar) >= 5:
            hata("⚠️ En fazla 5 kanal/grup ekleyebilirsiniz.", "wiz:geri:sart")
            return True
        if any(str(s.get("id")) == sart["id"] for s in sartlar):
            hata("ℹ️ Bu kanal/grup zaten şart listesinde.", "wiz:geri:sart")
            return True
        sartlar.append(sart)
        st["sartlar"] = sartlar

    wiz_kaydet()
    if adim in ("w_ozel",):
        wiz_b_goster(uid)
    elif adim in ("b_ozel",):
        wiz_sure_goster(uid)
    elif adim in ("dk_ozel", "saat_ozel", "tarih"):
        wiz_sure_sonrasi(uid)
    elif adim == "limit_ozel":
        wiz_soru_goster(uid)
    elif adim == "sponsor_metin":
        wiz_sponsor_goster(uid)
    elif adim == "sart_metin":
        wiz_sart_goster(uid)
    try:
        d_msg(cid, m["message_id"])
    except Exception:
        pass
    return True

def sihirbaz_medya_isle(m, cid, uid):
    st = wiz_al(uid)
    if not st or st.get("adim") != "metin":
        return False
    _eski_oniz = st.get("onizleme_mid")
    if _eski_oniz:
        try:
            d_msg(str(cid), _eski_oniz)
        except Exception:
            pass
        st.pop("onizleme_mid", None)
        if str(st.get("mid")) == str(_eski_oniz):
            st["mid"] = 0
    _caption = (m.get("caption", "") or "").strip()
    st["org_mid"] = m.get("message_id", 0)
    st["org_from"] = cid
    st["is_photo"] = True
    if not _caption:
        # Fotoğraf metinsiz gönderildiyse önce altına yazılacak metni iste.
        st["org_txt"] = ""
        st["adim"] = "metin_ozel"
        wiz_kaydet()
        wiz_panel(uid, "✍️ <b>Fotoğraf için metin girin</b>\n\n"
                       "Gönderdiğiniz fotoğrafın altında görünecek metni yazın. "
                       "Metni gönderdikten sonra kurulum özetine geçilecek.",
                  mup={"inline_keyboard": [[
                      {"text": "⬅️ Geri", "callback_data": "wiz:geri:metin"}]]})
        return True
    st["org_txt"] = mesaj_metni_html(m, "caption", "caption_entities").strip()
    wiz_kaydet()
    wiz_sponsor_goster(uid)
    return True

def sihirbaz_callback(cb, cid, uid):
    data = cb.get("data", "")
    st = wiz_al(uid)
    uname = (cb.get("from", {}).get("username") or "")

    def cevap(text=None, alert=False):
        threading.Thread(target=api, args=("answerCallbackQuery", {
            "callback_query_id": cb["id"], "text": text or "",
            "show_alert": alert})).start()

    if data == "wiz:menu":
        wiz_sil(uid)
        dm_menu(uid, cb["message"]["message_id"])
        cevap()
        return
    if data == "wiz:aktif":
        cekilislerim_panel(uid, cb["message"]["message_id"])
        cevap("📋 Çekilişleriniz DM'den gönderildi.")
        return
    if data == "wiz:komut":
        mup = {"inline_keyboard": [[{"text": "⬅️ Geri", "callback_data": "panel:menu"}]]}
        s_msg(uid, komut_bilgi_metni(), mup=mup)
        cevap()
        return
    if data == "wiz:yeni":
        own_name = f"@{uname}" if uname else (cb["from"].get("first_name") or "Yönetici")
        if not wiz_basla(uid, uname, html_t(own_name), cb["message"]["message_id"]):
            cevap("📅 Yılbaşı döneminde yeni çekiliş açılamaz.", True)
            return
        cevap()
        return
    if data == "wiz:iptal":
        wiz_sil(uid)
        dm_menu(uid, cb["message"]["message_id"],
                "❌ Kurulum iptal edildi.\n\nYeni bir çekiliş için aşağıdaki butonu kullanabilirsiniz.")
        cevap("İptal edildi.")
        return
    if not st:
        cevap("⚠️ Kurulum bulunamadı. /start yazıp yeniden başlayın.", True)
        return

    st["mid"] = cb["message"]["message_id"]
    wiz_kaydet()

    if data.startswith("wiz:g:") or data.startswith("wiz:gek:"):
        ekle = data.startswith("wiz:gek:")
        hedef = data.split(":", 2)[2]
        if hedef == "manuel":
            st["adim"] = "grup_manuel_ekle" if ekle else "grup_manuel"
            wiz_kaydet()
            wiz_panel(uid, "✍️ <b>Grup/kanal bilgisini gönderin</b>\n\n"
                           "Grup/kanal ID'si (örn. <code>-1001234567890</code>), @kullanıcıadı "
                           "veya <code>t.me/...</code> bağlantısı yazabilirsiniz.",
                      mup={"inline_keyboard": [[
                          {"text": "⬅️ Geri", "callback_data": "wiz:hedef" if ekle else "wiz:yeni"}]]})
            cevap()
            return
        ok, mesaj = wiz_grup_sec(uid, hedef, ekle=ekle)
        cevap(None if ok else mesaj, not ok)
        return

    if data == "wiz:hedef":
        wiz_hedef_goster(uid)
        cevap()
        return
    if data == "wiz:hek":
        wiz_gruplar(uid, ekle=True)
        cevap()
        return
    if data == "wiz:hedevam":
        if not (st.get("cidler") or []):
            cevap("⚠️ En az bir grup/kanal seçmelisiniz.", True)
            return
        wiz_w_goster(uid)
        cevap()
        return
    if data.startswith("wiz:hkaldır:"):
        hedef = data.split(":", 2)[2]
        cidler = [str(x) for x in (st.get("cidler") or []) if str(x) != hedef]
        st["cidler"] = cidler
        st.get("hedef_adlar", {}).pop(hedef, None)
        st["cid"] = cidler[0] if cidler else ""
        st["grup_adi"] = st["hedef_adlar"].get(st["cid"], st["cid"]) if cidler else ""
        wiz_kaydet()
        wiz_hedef_goster(uid)
        cevap("Hedef kaldırıldı.")
        return

    if data.startswith("wiz:w:"):
        deger = data.split(":", 2)[2]
        if deger == "ozel":
            st["adim"] = "w_ozel"
            wiz_kaydet()
            wiz_panel(uid, "✍️ <b>Asıl kazanan sayısını yazın</b> (1-50):",
                      mup={"inline_keyboard": [[
                          {"text": "⬅️ Geri", "callback_data": "wiz:geri:w"}]]})
            cevap()
            return
        try:
            n = int(deger)
        except Exception:
            n = 1
        st["w"] = max(1, min(50, n))
        wiz_kaydet()
        wiz_b_goster(uid)
        cevap()
        return

    if data.startswith("wiz:b:"):
        deger = data.split(":", 2)[2]
        if deger == "ozel":
            st["adim"] = "b_ozel"
            wiz_kaydet()
            wiz_panel(uid, "✍️ <b>Yedek kazanan sayısını yazın</b> (0-50):",
                      mup={"inline_keyboard": [[
                          {"text": "⬅️ Geri", "callback_data": "wiz:geri:b"}]]})
            cevap()
            return
        try:
            n = int(deger)
        except Exception:
            n = 0
        st["b"] = max(0, min(50, n))
        wiz_kaydet()
        wiz_sure_goster(uid)
        cevap()
        return

    if data == "wiz:sure:dk":
        st["adim"] = "sure_dk"
        wiz_kaydet()
        wiz_dk_goster(uid)
        cevap()
        return
    if data == "wiz:sure:saat":
        st["adim"] = "sure_saat"
        wiz_kaydet()
        wiz_saat_goster(uid)
        cevap()
        return
    if data == "wiz:sure:tarih":
        st["adim"] = "tarih"
        wiz_kaydet()
        wiz_panel(uid, "📅 <b>Tarih ve saat girin</b>\n\n"
                       "Örnek: <code>25.05.2027 14:00</code>",
                  mup={"inline_keyboard": [[
                      {"text": "⬅️ Geri", "callback_data": "wiz:geri:sure"}]]})
        cevap()
        return
    if data == "wiz:sure:limit":
        cevap("⚠️ Süre zorunludur. Katılım limiti tek başına kullanılamaz.", True)
        wiz_sure_goster(uid)
        return
    if data == "wiz:sure:ikisi":
        st["limit_bekle"] = True
        st["adim"] = "sure_ikisi"
        wiz_kaydet()
        wiz_zaman_turu_goster(uid)
        cevap()
        return

    if data.startswith("wiz:dk:"):
        deger = data.split(":", 2)[2]
        if deger == "ozel":
            st["adim"] = "dk_ozel"
            wiz_kaydet()
            wiz_panel(uid, "✍️ <b>Kaç dakika?</b> (1-10080)",
                      mup={"inline_keyboard": [[
                          {"text": "⬅️ Geri", "callback_data": "wiz:geri:dk"}]]})
            cevap()
            return
        try:
            n = int(deger)
        except Exception:
            n = 5
        st["bitis"] = time.time() + max(1, n) * 60
        if not st.get("limit_bekle"):
            st["limit"] = 0
        wiz_kaydet()
        wiz_sure_sonrasi(uid)
        cevap()
        return

    if data.startswith("wiz:saat:"):
        deger = data.split(":", 2)[2]
        if deger == "ozel":
            st["adim"] = "saat_ozel"
            wiz_kaydet()
            wiz_panel(uid, "✍️ <b>Kaç saat?</b> (1-720)",
                      mup={"inline_keyboard": [[
                          {"text": "⬅️ Geri", "callback_data": "wiz:geri:saat"}]]})
            cevap()
            return
        try:
            n = int(deger)
        except Exception:
            n = 1
        st["bitis"] = time.time() + max(1, n) * 3600
        if not st.get("limit_bekle"):
            st["limit"] = 0
        wiz_kaydet()
        wiz_sure_sonrasi(uid)
        cevap()
        return

    if data.startswith("wiz:limit:"):
        deger = data.split(":", 2)[2]
        if deger == "ozel":
            st["adim"] = "limit_ozel"
            wiz_kaydet()
            wiz_panel(uid, f"✍️ <b>Katılım limiti</b> (en az {st.get('w', 1) + st.get('b', 0)}):",
                      mup={"inline_keyboard": [[
                          {"text": "⬅️ Geri", "callback_data": "wiz:geri:limit"}]]})
            cevap()
            return
        try:
            n = int(deger)
        except Exception:
            n = 0
        if n < st.get("w", 1) + st.get("b", 0):
            cevap(f"⚠️ Limit en az {st.get('w', 1) + st.get('b', 0)} olmalı.", True)
            return
        st["limit"] = n
        wiz_kaydet()
        wiz_soru_goster(uid)
        cevap()
        return

    if data == "wiz:soru:evet":
        st["adim"] = "soru_metin"
        wiz_kaydet()
        wiz_panel(uid, "✍️ <b>Katılım sorusunu yazın</b>\n\n"
                       "Örnek: <i>Hangi altyapıyı kullanıyorsunuz?</i>",
                  mup={"inline_keyboard": [[
                      {"text": "⬅️ Geri", "callback_data": "wiz:geri:soru"}]]})
        cevap()
        return
    if data == "wiz:soru:hayir":
        st["soru_metin"] = ""
        st["secenekler"] = []
        st["birincil"] = ""
        st["cevapsiz_once"] = False
        wiz_kaydet()
        wiz_soz_goster(uid)
        cevap()
        return
    if data == "wiz:soru:metin":
        st["adim"] = "soru_metin"
        wiz_kaydet()
        wiz_panel(uid, "✍️ <b>Yeni soru metnini yazın:</b>",
                  mup={"inline_keyboard": [[
                      {"text": "⬅️ Geri", "callback_data": "wiz:geri:secenek"}]]})
        cevap()
        return

    if data == "wiz:secenek:ekle":
        st["adim"] = "secenek"
        wiz_kaydet()
        wiz_panel(uid, "✍️ <b>Yeni seçenek metnini yazın</b>\n\n"
                       "Örnek: <code>VDSL</code>, <code>Fiber</code>, <code>Diğer</code>",
                  mup={"inline_keyboard": [[
                      {"text": "⬅️ Geri", "callback_data": "wiz:geri:secenek"}]]})
        cevap()
        return
    if data == "wiz:secenek:bitir":
        if len(st.get("secenekler", [])) < 2:
            cevap("⚠️ En az 2 seçenek eklemelisiniz.", True)
            return
        wiz_birincil_goster(uid)
        cevap()
        return
    if data.startswith("wiz:birincil:"):
        secid = data.split(":", 2)[2]
        if not any(s.get("id") == secid for s in st.get("secenekler", [])):
            cevap("⚠️ Seçenek bulunamadı.", True)
            return
        st["birincil"] = secid
        st.setdefault("cevapsiz_once", False)
        wiz_kaydet()
        wiz_cevapsiz_goster(uid)
        cevap()
        return
    if data in ("wiz:cevapsiz:sonra", "wiz:cevapsiz:once"):
        st["cevapsiz_once"] = (data == "wiz:cevapsiz:once")
        wiz_kaydet()
        wiz_soz_goster(uid)
        cevap()
        return

    if data.startswith("wiz:sozsayfa:"):
        p = data.split(":")
        kat = p[2] if len(p) > 2 else "ayet"
        s = int(p[3]) if len(p) > 3 and p[3].isdigit() else 0
        wiz_soz_kategori_goster(uid, kat, s)
        cevap()
        return
    if data.startswith("wiz:sozkat:"):
        wiz_soz_kategori_goster(uid, data.split(":", 2)[2])
        cevap()
        return
    if data.startswith("wiz:sozsec:"):
        p = data.split(":")
        if not _soz_sec(uid, p[2], p[3] if len(p) > 3 else 0):
            cevap("⚠️ Söz bulunamadı.", True)
        else:
            cevap()
        return
    if data == "wiz:noop":
        cevap()
        return
    if data == "wiz:soz":
        wiz_soz_goster(uid)
        cevap()
        return
    if data == "wiz:sozara":
        st["adim"] = "soz_ara"
        wiz_kaydet()
        wiz_panel(uid, soz_ara_panel_metni(),
                   mup={"inline_keyboard": [[
                       {"text": "⬅️ Geri", "callback_data": "wiz:soz"}]]})
        cevap()
        return
    if data == "wiz:sozatla":
        st["soz"] = ""
        st.pop("soz_idx", None)
        wiz_kaydet()
        wiz_metin_goster(uid)
        cevap()
        return
    if data == "wiz:sozkaldir":
        st["soz"] = ""
        st.pop("soz_idx", None)
        wiz_kaydet()
        wiz_soz_goster(uid)
        cevap("Seçim kaldırıldı.")
        return
    if data == "wiz:sozonay":
        wiz_metin_goster(uid)
        cevap("✅ Söz seçildi.")
        return
    if data.startswith("wiz:oner:kat:"):
        st["oner_geri"] = "wiz:soz"
        st["oner_kat"] = data.split(":", 3)[3]
        st["adim"] = "oner_metin"
        wiz_kaydet()
        wiz_panel(uid, "✍️ <b>Önerilecek sözün metnini yazın</b>\n\n"
                       "Ardından kaynağını (örn. <code>Nisa 34</code>) gireceksiniz.",
                   mup={"inline_keyboard": [[
                       {"text": "⬅️ Geri", "callback_data": "wiz:soz"}]]})
        cevap()
        return

    if data == "wiz:onizleme_katil":
        cevap("ℹ️ Bu bir önizleme mesajıdır. Çekiliş gruba gönderildikten sonra katılım aktif olacak.", True)
        return

    if data == "wiz:metin:yok":
        st["org_txt"] = ""
        st["org_mid"] = 0
        st["org_from"] = ""
        st["is_photo"] = False
        wiz_kaydet()
        wiz_sponsor_goster(uid)
        cevap()
        return
    if data == "wiz:metin:ozel":
        st["adim"] = "metin"
        wiz_kaydet()
        wiz_panel(uid, "✍️ <b>Çekiliş mesajı için metin veya fotoğraf gönderin.</b>\n\n"
                       "Gönderdiğiniz içerik grupta çekiliş mesajı olarak kullanılacak.",
                  mup={"inline_keyboard": [
                      [{"text": "Varsayılan panele dön", "callback_data": "wiz:metin:yok"}],
                      [{"text": "⬅️ Geri", "callback_data": "wiz:geri:metin"}]]})
        cevap()
        return

    if data == "wiz:sponsor:ekle":
        st["adim"] = "sponsor_metin"
        wiz_kaydet()
        wiz_panel(uid, "✍️ <b>Sponsor bilgisini yazın</b>\n\n"
                       "Örnek: <code>Ahmet Yılmaz</code>, <code>@ahmet</code> veya "
                       "<code>t.me/ornek</code>\n\n"
                       "Yazdığınız metin çekiliş mesajında <b>Sponsor</b> satırında "
                       "olduğu gibi görünür (otomatik bağlantıya çevrilmez).",
                  mup={"inline_keyboard": [[
                      {"text": "⬅️ Geri", "callback_data": "wiz:geri:sponsor"}]]})
        cevap()
        return
    if data == "wiz:sponsor:devam":
        wiz_sart_goster(uid)
        cevap()
        return
    if data == "wiz:sponsor:yok":
        st["sponsor"] = ""
        wiz_kaydet()
        wiz_sart_goster(uid)
        cevap()
        return
    if data == "wiz:sponsor:sil":
        st["sponsor"] = ""
        wiz_kaydet()
        wiz_sponsor_goster(uid)
        cevap("Sponsor kaldırıldı.")
        return

    if data == "wiz:sart:ekle":
        wiz_sart_ekle_goster(uid)
        cevap()
        return
    if data == "wiz:sart:elle":
        st["adim"] = "sart_metin"
        wiz_kaydet()
        wiz_panel(uid, "✍️ <b>Şart kanal/grup bilgisini gönderin</b>\n\n"
                       "@kullanıcıadı, grup/kanal ID'si veya <code>t.me/...</code> bağlantısı.\n"
                       "⚠️ Botun orada yönetici olması gerekir; üye olması yetmez.",
                  mup={"inline_keyboard": [[
                      {"text": "⬅️ Geri", "callback_data": "wiz:geri:sart"}]]})
        cevap()
        return
    if data.startswith("wiz:sart:g:"):
        gid = data.split(":", 3)[3]
        sartlar = st.get("sartlar", [])
        if len(sartlar) >= 5:
            cevap("⚠️ En fazla 5 kanal/grup ekleyebilirsiniz.", True)
            return
        if any(str(s.get("id")) == str(gid) for s in sartlar):
            cevap("ℹ️ Bu kanal/grup zaten şart listesinde.", True)
            return
        sart, hata_msg = sart_coz(gid)
        if not sart:
            cevap(re.sub(r"<[^>]+>", "", hata_msg or "⚠️ Şart eklenemedi."))
            return
        sartlar.append(sart)
        st["sartlar"] = sartlar
        wiz_kaydet()
        wiz_sart_goster(uid)
        cevap("✅ Şart eklendi.")
        return
    if data.startswith("wiz:sart:sil:"):
        try:
            idx = int(data.split(":", 3)[3])
            sartlar = st.get("sartlar", [])
            if 0 <= idx < len(sartlar):
                sartlar.pop(idx)
                st["sartlar"] = sartlar
                wiz_kaydet()
        except Exception:
            pass
        wiz_sart_goster(uid)
        cevap("Şart kaldırıldı.")
        return
    if data == "wiz:sart:devam":
        wiz_kargo_goster(uid)
        cevap()
        return
    if data == "wiz:sart:yok":
        st["sartlar"] = []
        wiz_kaydet()
        wiz_kargo_goster(uid)
        cevap()
        return
    if data == "wiz:gec:evet":
        st["gec_katilim"] = True
        wiz_kaydet()
        wiz_gec_goster(uid)
        cevap("Sonradan gelenler katılabilir.")
        return
    if data == "wiz:gec:hayir":
        st["gec_katilim"] = False
        wiz_kaydet()
        wiz_gec_goster(uid)
        cevap("Sonradan gelenler en sonda değerlendirilecek.")
        return
    if data == "wiz:gec:devam":
        wiz_ozet_goster(uid)
        cevap()
        return
    if data == "wiz:kargo:ac":
        st["kargo"] = True
        wiz_kaydet()
        wiz_kargo_goster(uid)
        cevap("Kargo bilgisi toplama açıldı.")
        return
    if data == "wiz:kargo:kapat":
        st["kargo"] = False
        wiz_kaydet()
        wiz_kargo_goster(uid)
        cevap("Kargo bilgisi toplama kapalı.")
        return
    if data == "wiz:kargo:devam":
        wiz_gec_goster(uid)
        cevap()
        return

    if data.startswith("wiz:geri:"):
        hedef = data.split(":", 2)[2]
        if hedef == "w":
            wiz_w_goster(uid)
        elif hedef == "b":
            wiz_b_goster(uid)
        elif hedef == "sure":
            wiz_sure_goster(uid)
        elif hedef == "dk":
            wiz_dk_goster(uid)
        elif hedef == "saat":
            wiz_saat_goster(uid)
        elif hedef == "limit":
            wiz_limit_goster(uid)
        elif hedef == "soru":
            wiz_soru_goster(uid)
        elif hedef == "secenek":
            wiz_secenek_goster(uid)
        elif hedef == "birincil":
            wiz_birincil_goster(uid)
        elif hedef == "cevapsiz":
            wiz_cevapsiz_goster(uid)
        elif hedef == "soz":
            wiz_soz_goster(uid)
        elif hedef == "metin":
            wiz_metin_goster(uid)
        elif hedef == "sponsor":
            wiz_sponsor_goster(uid)
        elif hedef == "sart":
            wiz_sart_goster(uid)
        elif hedef == "kargo":
            wiz_kargo_goster(uid)
        elif hedef == "gec":
            wiz_gec_goster(uid)
        elif hedef == "kargo":
            wiz_kargo_goster(uid)
        cevap()
        return

    if data == "wiz:baslat":
        # v2.88: kurulum sırasında yılbaşı penceresine girildiyse başlatma engellenir
        if yeni_yil_kapali_mi():
            wiz_sil(uid)
            dm_panel(uid, yeni_yil_kapali_metni(), yeni_yil_kapali_mup(),
                     cb["message"]["message_id"])
            cevap("📅 Yılbaşı döneminde yeni çekiliş açılamaz.", True)
            return
        gid = st.get("cid")
        cidler = [str(x) for x in (st.get("cidler") or [])]
        if not gid or not cidler:
            cevap("⚠️ Grup/kanal seçilmedi.", True)
            return
        if not int(st.get("bitis", 0) or 0):
            cevap("⚠️ Süre seçmelisiniz. Katılım limiti tek başına yeterli değil.", True)
            wiz_sure_goster(uid)
            return
        for c in cidler:
            _, d_var = cekilis_bul(c)
            if d_var or c in c_data:
                cevap(f"⚠️ {html_t(st.get('hedef_adlar', {}).get(c, c))} sohbetinde zaten aktif bir çekiliş var.", True)
                return
            if not grup_yetkisi_var(c, uid, st.get("uname")):
                cevap("🚫 Hedeflerden birinde çekiliş başlatma yetkiniz yok.", True)
                return

        soz_db_g = v_yukle(SOZ_FILE)
        if st.get("soz"):
            secilen_soz = st["soz"]
            owner_idx = int(st.get("soz_idx", soz_db_g.get(str(uid), 0)) or 0)
        else:
            owner_idx = int(soz_db_g.get(str(uid), 0) or 0)
            secilen_soz = SOZLER[owner_idx % len(SOZLER)]
        soz_db_g[str(uid)] = (owner_idx + 1) % len(SOZLER)
        v_kaydet(SOZ_FILE, soz_db_g)

        soru = None
        if (st.get("soru_metin") and len(st.get("secenekler", [])) >= 2
                and st.get("birincil")):
            soru = {"metin": st["soru_metin"],
                    "secenekler": st["secenekler"],
                    "birincil": st["birincil"]}

        msg_id = cekilis_olustur(
            gid, str(uid), st.get("own_name", "Yönetici"),
            int(st.get("w", 1)), int(st.get("b", 0)),
            int(st.get("bitis", 0) or 0), int(st.get("limit", 0) or 0),
            secilen_soz, soru=soru,
            org_txt=st.get("org_txt", ""), org_from=st.get("org_from") or gid,
            org_mid=int(st.get("org_mid", 0) or 0), is_photo=bool(st.get("is_photo")),
            cevapsiz_once=bool(st.get("cevapsiz_once")),
            sponsor=st.get("sponsor", ""),
            sartlar=st.get("sartlar", []),
            cids=[c for c in cidler if c != gid],
            kargo=bool(st.get("kargo")),
            gec_katilim=bool(st.get("gec_katilim", True))
        )
        if not msg_id:
            cevap("⚠️ Çekiliş oluşturulamadı. Botun sohbetlerde mesaj gönderme yetkisi olduğundan emin olun.", True)
            return

        link = mesaj_linki(gid, msg_id)
        satirlar = []
        if link:
            satirlar.append([{"text": "🔗 Çekilişe Git", "url": link}])
        satirlar.append([{"text": "📋 Aktif Çekilişlerim", "callback_data": "wiz:aktif"}])
        hedef_adlar = ", ".join(html_t(st.get("hedef_adlar", {}).get(c, c)) for c in cidler)
        basari = (f"✅ <b>Çekiliş başlatıldı!</b>\n\n"
                  f"📣 Yayınlandığı yerler: <b>{hedef_adlar}</b>\n"
                  f"🎁 Katılımcılar herhangi bir gruptaki panelden katılabilir.")
        r_basari = e_msg(str(uid), st.get("mid"), basari,
                         mup={"inline_keyboard": satirlar},
                         is_photo=bool(st.get("is_photo")))
        if not (r_basari and r_basari.get("ok")):
            s_msg(str(uid), basari, mup={"inline_keyboard": satirlar})
        wiz_sil(uid)
        cevap("✅ Çekiliş başlatıldı!")
        try:
            _ana, _kayit = cekilis_ana(gid)
            if _kayit:
                bildirim_yayinla(_kayit, uid, _ana or gid)
        except Exception:
            pass
        return

    cevap()


# Başlangıç veritabanı yüklemeleri (testler bu satırdan sonrasını çalıştırmaz)
last_id, c_data = 0, v_yukle(DATA_FILE)
internet_bekle()
eski_baklari_temizle()
komutlari_tanimla()
duyuru_otomatik_baslat()
# v2.49: süresi geçmiş grup uyarılarını silen süpürücü (restart'a dayanıklı)
threading.Thread(target=sart_supurucu, daemon=True).start()

while True:
    try:
        s_an = time.time()

        # Bakım modu süre kontrolü (süre dolduysa / 15 dk işlem olmadıysa kapat)
        bakim_durumu()

        # Süresiz çekilişler için günlük DM hatırlatması
        gunluk_hatirlatma_kontrol()
        # v2.76: tamamlanmayan (sonucu açıklanmış) çekilişler için günlük DM
        try:
            tamamlanmayan_hatirlat_kontrol()
        except Exception as _th:
            hata_logla(f"tamamlanmayan_hatirlat_kontrol hata: {_th}")
        # Disk bekçisi: boş alan azalınca bot sahibine DM (günde en fazla bir kez)
        try:
            disk_uyari_kontrol()
        except Exception as _de:
            hata_logla(f"disk_uyari_kontrol hata: {_de}")
        # Kargo bilgisi hatırlatmaları (v2.32)
        try:
            kargo_hatirlatma_kontrol()
        except Exception as _ke:
            hata_logla(f"kargo_hatirlatma_kontrol hata: {_ke}")
        # v2.67: kargo bilgi görseli kontrolü (1 dk sonra istek + 24 saat hatırlatma)
        try:
            kargo_kontrol_tara()
        except Exception as _kc:
            hata_logla(f"kargo_kontrol_tara hata: {_kc}")

        for cid in list(c_data.keys()):
            d = c_data[cid]
            if d.get("end", 0) > 0:
                kalan_sure = d["end"] - s_an

                if kalan_sure <= 0:
                    bitir(cid, d)
                    cekilis_kayitlarini_sil(d, cid)
                    v_kaydet(DATA_FILE, c_data)
                else:
                    if kalan_sure > 86400:
                        intv = 3600
                    elif kalan_sure > 43200:
                        intv = 1800
                    elif kalan_sure > 21600:
                        intv = 900
                    elif kalan_sure > 10800:
                        intv = 600
                    elif kalan_sure > 3600:
                        intv = 300
                    else:
                        intv = 60

                    if s_an - d.get("last_up", 0) >= intv and d.get("msg_id"):
                        k_say = katilim_sayisi(d)
                        mup = {"inline_keyboard": [[{"text": f"🎁 Katıl  •  {k_say} Kişi", "callback_data": "katil"}]]}
                        metin = metin_hazirla(d)
                        silinecek = False
                        for ch in cekilis_cidleri(d, cid):
                            mid = cekilis_mesaj_id(d, ch)
                            if not mid:
                                continue
                            res_edit = e_msg(ch, mid, metin, mup, is_photo=d.get("is_photo", False))
                            if res_edit and not res_edit.get("ok"):
                                err_str = str(res_edit.get("description", ""))
                                if "message to edit not found" in err_str or "message not found" in err_str:
                                    silinecek = True
                        if silinecek:
                            cekilis_kayitlarini_sil(d, cid)
                            v_kaydet(DATA_FILE, c_data)
                            continue
                        d["last_up"] = s_an
                        v_kaydet(DATA_FILE, c_data)

        up = api("getUpdates", {'timeout': 10, 'offset': last_id + 1})
        if not (up and up.get("ok")):
            continue
        for u in up["result"]:
            last_id = u["update_id"]

            if "callback_query" in u:
                cb = u["callback_query"]
                cid = str(cb["message"]["chat"]["id"])
                uid = str(cb["from"]["id"])
                DIL_AKTIF[0] = dil_al(uid)
                grup_kaydet(cid, cb.get("message", {}).get("chat", {}).get("title"),
                            cb.get("message", {}).get("chat", {}).get("type"))
                uyelik_kaydet(cid, uid)

                # BAKIM MODU: yeni çekiliş/onay gibi işlemler engellenir.
                # Katılma ve katılım sorusu yanıtlama her zaman serbesttir.
                _cb_data = cb.get("data", "")
                if bakim_durumu() and _cb_data not in ("katil", "durum_aktif") and not _cb_data.startswith("flt:") and not _cb_data.startswith("bys:") and not _cb_data.startswith("onr:") and not _cb_data.startswith("bld:") and not _cb_data.startswith("lang:") and not _cb_data.startswith("krg:") and not _cb_data.startswith("yyil:"):
                    cb_ad = f"@{cb['from'].get('username')}" if cb.get("from", {}).get("username") else None
                    yer = bakim_bilgilendir(cid, uid, ad=cb_ad)
                    if yer == "dm":
                        cb_txt = "🔧 Bot bakımda. Bilgilendirme DM'den gönderildi."
                    else:
                        cb_txt = "🔧 Bot bakımda. Bilgilendirme gruba yazıldı."
                    threading.Thread(target=api, args=("answerCallbackQuery", {"callback_query_id": cb["id"], "text": cb_txt, "show_alert": True})).start()
                    continue

                # /durum mesajındaki çekiliş listesi butonu
                if _cb_data == "durum_aktif":
                    threading.Thread(target=api, args=("answerCallbackQuery", {
                        "callback_query_id": cb["id"],
                        "text": "📋 Liste gönderiliyor...",
                        "show_alert": False})).start()
                    durum_cekilisleri_gonder(uid, cb["from"].get("username"))
                    continue

                # Dil seçici (her zaman serbest)
                if _cb_data.startswith("lang:"):
                    _yeni_dil = _cb_data.split(":", 1)[1]
                    if _yeni_dil in ("tr", "en"):
                        dil_kaydet(uid, _yeni_dil)
                        DIL_AKTIF[0] = _yeni_dil
                        dm_ana_menu(uid, cb["message"]["message_id"])
                    threading.Thread(target=api, args=("answerCallbackQuery", {
                        "callback_query_id": cb["id"],
                        "text": ("Dil değiştirildi." if _yeni_dil == "tr" else "Language updated."),
                        "show_alert": False})).start()
                    continue

                # Söz önerisi menüsü / sahip onayı
                if _cb_data.startswith("onr:"):
                    oneri_callback(cb, cid, uid)
                    continue

                # Çekiliş bildirim aboneliği
                if _cb_data.startswith("bld:"):
                    bildirim_callback(cb, cid, uid)
                    continue

                # Kargo bilgisi toplama (v2.32)
                if _cb_data.startswith("krg:"):
                    kargo_callback(cb, cid, uid)
                    continue

                # Yılbaşı kapatma ekranı açıklaması (v2.96)
                if _cb_data.startswith("yyil:"):
                    yeni_yil_callback(cb, cid, uid)
                    continue

                # DM sihirbazı (butonlu çekiliş kurulumu)
                if _cb_data.startswith("wiz:"):
                    sihirbaz_callback(cb, cid, uid)
                    continue

                # Yetki yönetimi (DM, butonlu)
                if _cb_data.startswith("yetki:"):
                    yetki_callback(cb, cid, uid)
                    continue

                # DM buton panelleri (çekilişlerim, kazananlarım, gruplarım...)
                if (_cb_data.startswith("panel:") or _cb_data.startswith("cdet:")
                        or _cb_data.startswith("cdk:") or _cb_data.startswith("cdc:")
                        or _cb_data.startswith("cge:")
                        or _cb_data.startswith("ck") or _cb_data.startswith("kl:")
                        or _cb_data.startswith("gp:") or _cb_data.startswith("bys:")):
                    dm_panel_callback(cb, cid, uid)
                    continue

                # "Çekiliş sonuçlandı" DM paneli: kazanan onayı / tamamla
                if _cb_data.startswith("kon:"):
                    kon_callback(cb, cid, uid)
                    continue

                # Çekiliş bitince "kargo bilgisi toplayayım mı?" DM sorusu
                if _cb_data.startswith("krt:"):
                    kargo_teklif_callback(cb, cid, uid)
                    continue

                # Katılım şartı (zorunlu üyelik) kontrol butonu
                if _cb_data.startswith("sart:"):
                    sart_callback(cb, cid, uid)
                    continue

                # Katılım filtresi cevabı
                if _cb_data.startswith("flt:"):
                    _flt = _cb_data.split(":")
                    hedef_uid = _flt[4] if len(_flt) > 4 else ""
                    try:
                        gcid, panel_mid, secid = _flt[1], int(_flt[2]), _flt[3]
                    except Exception:
                        continue
                    if not flt_hedef_uygun(_cb_data, uid):
                        threading.Thread(target=api, args=("answerCallbackQuery", {
                            "callback_query_id": cb["id"],
                            "text": "⛔ Bu soru başka bir katılımcıya ait. "
                                    "Kendi çekiliş panelinden '🎁 Katıl' butonuna basın.",
                            "show_alert": True})).start()
                        continue
                    d = c_data.get(gcid)
                    soru = (d or {}).get("soru") or {}
                    if (not d or d.get("bitti") or int(d.get("msg_id", 0)) != panel_mid):
                        threading.Thread(target=api, args=("answerCallbackQuery", {
                            "callback_query_id": cb["id"],
                            "text": "⚠️ Bu çekiliş sona ermiş!", "show_alert": True})).start()
                        continue
                    secenek = next((s for s in soru.get("secenekler", [])
                                    if str(s.get("id")) == secid), None)
                    if not secenek:
                        threading.Thread(target=api, args=("answerCallbackQuery", {
                            "callback_query_id": cb["id"],
                            "text": "⚠️ Geçersiz seçenek!", "show_alert": True})).start()
                        continue
                    if uid == str(d.get("owner")):
                        threading.Thread(target=api, args=("answerCallbackQuery", {
                            "callback_query_id": cb["id"],
                            "text": "⚠️ Çekilişi düzenleyen kişi çekilişe katılamaz!",
                            "show_alert": True})).start()
                        continue
                    if (uid in d.get("users", {}) or uid in d.get("yeni_users", {}) or
                            uid in d.get("eski_users", {})):
                        threading.Thread(target=api, args=("answerCallbackQuery", {
                            "callback_query_id": cb["id"],
                            "text": "⚠️ Zaten kayıtlısın; cevap değiştirilemez.",
                            "show_alert": True})).start()
                        d_msg(cid, cb["message"]["message_id"])
                        continue
                    uname_c = cb["from"].get("username")
                    if not uname_c:
                        threading.Thread(target=api, args=("answerCallbackQuery", {
                            "callback_query_id": cb["id"],
                            "text": "❌ Katılmak için kullanıcı adınız olmalı (@username).",
                            "show_alert": True})).start()
                        continue
                    un_clean_c = f"@{uname_c}".replace('<', '').replace('>', '')
                    if sart_engel_mi(gcid, uid, d, un_clean_c, cb, gonder_cid=cid):
                        continue
                    k_say = katilimci_ekle(gcid, uid, un_clean_c, secid,
                                           kaynak_cid=cid)
                    if not k_say:
                        threading.Thread(target=api, args=("answerCallbackQuery", {
                            "callback_query_id": cb["id"],
                            "text": "⚠️ Kayıt yapılamadı.", "show_alert": True})).start()
                        continue
                    # Gruptaki "DM'den yanıtla" bilgi mesajını kaldır.
                    try:
                        soru_bildirim_sil(gcid, d, uid)
                    except Exception:
                        pass
                    # Gruptaki katılım sorusu takibini de bırak (mesaj silinecek).
                    try:
                        (d.get("soru_grup_mesajlari") or {}).pop(str(uid), None)
                        v_kaydet(DATA_FILE, c_data)
                    except Exception:
                        pass
                    # Cevap verildi: DM sorusu takibini bırak (mesaj onaya dönüşecek).
                    try:
                        (d.get("soru_dm_mesajlari") or {}).pop(str(uid), None)
                        v_kaydet(DATA_FILE, c_data)
                    except Exception:
                        pass
                    # Başarılı katılım bildirimi: DM varsa DM, yoksa grup; DM asla silinmez.
                    basari_txt = f"✅ {html_t(un_clean_c)} çekilişe başarıyla katıldınız! 🎉"
                    if int(cid) > 0:
                        # DM'de cevaplandı: aynı mesajı güncelle, silme.
                        e_msg(cid, cb["message"]["message_id"], basari_txt, mup={})
                    else:
                        # Grupta cevaplandı: DM varsa DM'den bildir, yoksa gruptan yazıp sil.
                        bildirim_yeri = None
                        if dm_erisilebilir_mi(uid):
                            r_dm = s_msg(str(uid), basari_txt)
                            if r_dm and r_dm.get("ok"):
                                bildirim_yeri = "dm"
                        if not bildirim_yeri:
                            r_gr = s_msg(str(gcid), basari_txt)
                            if r_gr and r_gr.get("ok"):
                                _gr_mid = (r_gr.get("result") or {}).get("message_id")
                                if _gr_mid:
                                    threading.Thread(target=gecikmeli_sil,
                                                     args=(str(gcid), _gr_mid, 60)).start()
                        try:
                            d_msg(cid, cb["message"]["message_id"])
                        except Exception:
                            pass
                    limit_c = int(d.get("limit", 0) or 0)
                    if limit_c and k_say >= limit_c:
                        bitir(gcid, d)
                        del c_data[gcid]
                        v_kaydet(DATA_FILE, c_data)
                    elif d.get("msg_id"):
                        mup_k = {"inline_keyboard": [[{
                            "text": f"🎁 Katıl  •  {k_say} Kişi",
                            "callback_data": "katil"}]]}
                        threading.Thread(target=api, args=("editMessageReplyMarkup", {
                            "chat_id": gcid, "message_id": d["msg_id"],
                            "reply_markup": mup_k})).start()
                    threading.Thread(target=api, args=("answerCallbackQuery", {
                        "callback_query_id": cb["id"],
                        "text": f"✅ Çekilişe katıldın! ({secenek.get('etiket', '')})",
                        "show_alert": False})).start()
                    continue

                _cb_iptal = cb.get("data", "")

                # İptal edilen çekilişin bot mesajlarını sil (v2.50)
                if _cb_iptal.startswith("itemp:"):
                    _tid = _cb_iptal.split(":", 1)[1]
                    _db = v_yukle(IPTAL_FILE)
                    _kayit = (_db or {}).get(_tid) or {}
                    if not _kayit:
                        threading.Thread(target=api, args=("answerCallbackQuery", {
                            "callback_query_id": cb["id"],
                            "text": "⚠️ Silinecek mesaj kaydı bulunamadı.",
                            "show_alert": True})).start()
                        e_msg(cid, cb["message"]["message_id"],
                              "ℹ️ Bu çekilişle ilgili silinecek mesaj kaydı yok.", mup={})
                        continue
                    if str(uid) != str(_kayit.get("owner")) and not bot_sahibi_mi(uid):
                        threading.Thread(target=api, args=("answerCallbackQuery", {
                            "callback_query_id": cb["id"],
                            "text": "🚫 Bu mesajları yalnızca çekilişi iptal eden kişi silebilir.",
                            "show_alert": True})).start()
                        continue
                    _ok_s, _hata_s = iptal_temizlik_sil(_tid)
                    _rapor = ("🗑 <b>Temizlik tamamlandı</b>\n\n"
                              f"✅ Silinen mesaj: <b>{_ok_s}</b>")
                    if _hata_s:
                        _rapor += (f"\n⚠️ Silinemeyen: <b>{_hata_s}</b>\n"
                                   "<i>Telegram, botun iki günden eski mesajlarını silmesine "
                                   "izin vermez; bu mesajları elle silebilirsiniz.</i>")
                    e_msg(cid, cb["message"]["message_id"], _rapor, mup={})
                    threading.Thread(target=api, args=("answerCallbackQuery", {
                        "callback_query_id": cb["id"],
                        "text": f"✅ {_ok_s} mesaj silindi.",
                        "show_alert": False})).start()
                    continue

                if _cb_iptal.startswith("iptal_sec:"):
                    hedef = _cb_iptal.split(":", 1)[1]
                    sonuclar_db = v_yukle(SONUC_FILE)
                    d_hedef = c_data.get(hedef) or sonuclar_db.get(hedef)
                    if not d_hedef:
                        threading.Thread(target=api, args=("answerCallbackQuery", {
                            "callback_query_id": cb["id"],
                            "text": "⚠️ Bu çekiliş artık mevcut değil.",
                            "show_alert": True})).start()
                        d_msg(cid, cb["message"]["message_id"])
                        continue
                    if str(uid) != str(d_hedef.get("owner")):
                        threading.Thread(target=api, args=("answerCallbackQuery", {
                            "callback_query_id": cb["id"],
                            "text": "🚫 Bu çekilişi yalnızca başlatan kişi iptal edebilir.",
                            "show_alert": True})).start()
                        continue
                    d_msg(cid, cb["message"]["message_id"])
                    iptal_uyari_gonder(cid, hedef, uid)
                    threading.Thread(target=api, args=("answerCallbackQuery", {
                        "callback_query_id": cb["id"], "text": "✅ Seçildi.",
                        "show_alert": False})).start()
                    continue

                if _cb_iptal == "iptal_onayla" or _cb_iptal.startswith("iptal_onayla:"):
                    hedef = _cb_iptal.split(":", 1)[1] if ":" in _cb_iptal else cid
                    sonuclar_db = v_yukle(SONUC_FILE)
                    is_active = (hedef in c_data and c_data[hedef].get("iptal_bekleniyor"))
                    is_finished_pending = (hedef in sonuclar_db and sonuclar_db[hedef].get("iptal_bekleniyor"))

                    target_dict = c_data if is_active else (sonuclar_db if is_finished_pending else None)
                    target_file = DATA_FILE if is_active else SONUC_FILE

                    if not target_dict or hedef not in target_dict:
                        threading.Thread(target=api, args=("answerCallbackQuery", {"callback_query_id": cb["id"], "text": "⚠️ İptal edilecek aktif veya onay bekleyen işlem bulunamadı!", "show_alert": True})).start()
                        d_msg(cid, cb["message"]["message_id"])
                        continue

                    owner_id = str(target_dict[hedef].get("owner"))

                    if not (uid == owner_id or admin_mi(hedef, uid)):
                        threading.Thread(target=api, args=("answerCallbackQuery", {"callback_query_id": cb["id"], "text": "🚫 Bu işlemi onaylamaya yetkiniz yok!", "show_alert": True})).start()
                        continue

                    d = target_dict[hedef]
                    try:
                        soru_bildirimlerini_temizle(hedef, d)
                    except Exception:
                        pass
                    try:
                        sart_bildirimlerini_temizle(hedef, d)
                    except Exception:
                        pass
                    soz_txt = soz_satiri(d)
                    base_txt = d.get('org_txt') if d.get("org_txt") else "🎟️ <b>ÇEKİLİŞ PANELİ</b>"
                    son_metin = f"{base_txt}\n\n🛑 <b>Bu çekiliş yönetici tarafından İPTAL EDİLDİ.</b>{sponsor_satiri(d)}{soz_txt}"
                    cidler_iptal = cekilis_cidleri(d, hedef)
                    panelleri_sonlandir(d, son_metin, hedef)

                    if not is_active:
                        res_msgs = d.get("result_msgs") or {}
                        for ch in cidler_iptal:
                            _rm = res_msgs.get(ch) or (d.get("result_msg_id") if ch == str(hedef) else None)
                            if _rm and (d.get("asil") or d.get("yedek")):
                                api("editMessageReplyMarkup", {'chat_id': ch, 'message_id': _rm, 'reply_markup': None})

                    try:
                        kargo_iptal_cekilis(hedef)
                    except Exception as _ke:
                        hata_logla(f"kargo_iptal_cekilis hata: {_ke}")
                    del target_dict[hedef]
                    v_kaydet(target_file, target_dict)

                    d_msg(cid, cb["message"]["message_id"])
                    iptal_bildirim_gonder(cid, uid, d, hedef)
                    threading.Thread(target=api, args=("answerCallbackQuery", {"callback_query_id": cb["id"], "text": "✅ Çekiliş başarıyla iptal edildi!", "show_alert": False})).start()
                    continue

                elif _cb_iptal == "iptal_adim_2" or _cb_iptal.startswith("iptal_adim_2:"):
                    hedef = _cb_iptal.split(":", 1)[1] if ":" in _cb_iptal else cid
                    sonuclar_db = v_yukle(SONUC_FILE)
                    is_finished_pending = (hedef in sonuclar_db and sonuclar_db[hedef].get("iptal_asama") == 1)

                    if not is_finished_pending or hedef not in sonuclar_db:
                        threading.Thread(target=api, args=("answerCallbackQuery", {"callback_query_id": cb["id"], "text": "⚠️ İşlem süresi doldu veya geçersiz!", "show_alert": True})).start()
                        d_msg(cid, cb["message"]["message_id"])
                        continue

                    owner_id = str(sonuclar_db[hedef].get("owner"))
                    if not (uid == owner_id or admin_mi(hedef, uid)):
                        threading.Thread(target=api, args=("answerCallbackQuery", {"callback_query_id": cb["id"], "text": "🚫 Bu işlemi onaylamaya yetkiniz yok!", "show_alert": True})).start()
                        continue

                    d_msg(cid, cb["message"]["message_id"])

                    mup = {
                        "inline_keyboard": [
                            [{"text": "🛑 KESİNLİKLE İPTAL ET (2/2)", "callback_data": f"iptal_kesin:{hedef}"}],
                            [{"text": "⬅️ Geri", "callback_data": f"iptal_vazgec:{hedef}"}]
                        ]
                    }
                    uyari_text = "⚠️ <b>SON UYARI: Bu çekilişte kazananlar onaylanmış olmasına rağmen iptal etmek üzeresiniz!</b>\n\nBu işlem geri alınamaz. Onaylamak için aşağıdaki butona tıklayın:"
                    if int(cid) < 0:
                        uyari_text += "\n\n<i>🧹 Sohbeti temiz tutmak için bu mesaj birazdan otomatik silinecektir.</i>"
                    r_warn = s_msg(cid, uyari_text, mup=mup)
                    if r_warn and r_warn.get("ok") and int(cid) < 0:
                        threading.Thread(target=gecikmeli_sil, args=(cid, r_warn['result']['message_id'], 30)).start()

                    threading.Thread(target=api, args=("answerCallbackQuery", {"callback_query_id": cb["id"], "text": "Lütfen son onayı verin.", "show_alert": False})).start()
                    continue

                elif _cb_iptal == "iptal_kesin" or _cb_iptal.startswith("iptal_kesin:"):
                    hedef = _cb_iptal.split(":", 1)[1] if ":" in _cb_iptal else cid
                    sonuclar_db = v_yukle(SONUC_FILE)
                    if hedef not in sonuclar_db:
                        threading.Thread(target=api, args=("answerCallbackQuery", {"callback_query_id": cb["id"], "text": "⚠️ İptal edilecek kayıt bulunamadı!", "show_alert": True})).start()
                        d_msg(cid, cb["message"]["message_id"])
                        continue

                    owner_id = str(sonuclar_db[hedef].get("owner"))
                    if not (uid == owner_id or admin_mi(hedef, uid)):
                        threading.Thread(target=api, args=("answerCallbackQuery", {"callback_query_id": cb["id"], "text": "🚫 Bu işlemi onaylamaya yetkiniz yok!", "show_alert": True})).start()
                        continue

                    d = sonuclar_db[hedef]
                    soz_txt = soz_satiri(d)
                    base_txt = d.get('org_txt') if d.get("org_txt") else "🎟️ <b>ÇEKİLİŞ PANELİ</b>"
                    son_metin = f"{base_txt}\n\n🛑 <b>Bu çekiliş kazananlar onaylanmış olsa bile yönetici tarafından İPTAL EDİLDİ.</b>{sponsor_satiri(d)}{soz_txt}"
                    cidler_kesin = cekilis_cidleri(d, hedef)
                    panelleri_sonlandir(d, son_metin, hedef)

                    res_msgs = d.get("result_msgs") or {}
                    for ch in cidler_kesin:
                        _rm = res_msgs.get(ch) or (d.get("result_msg_id") if ch == str(hedef) else None)
                        if _rm and (d.get("asil") or d.get("yedek")):
                            api("editMessageReplyMarkup", {'chat_id': ch, 'message_id': _rm, 'reply_markup': None})

                    try:
                        kargo_iptal_cekilis(hedef)
                    except Exception as _ke:
                        hata_logla(f"kargo_iptal_cekilis hata: {_ke}")
                    del sonuclar_db[hedef]
                    v_kaydet(SONUC_FILE, sonuclar_db)

                    d_msg(cid, cb["message"]["message_id"])
                    iptal_bildirim_gonder(cid, uid, d, hedef)
                    threading.Thread(target=api, args=("answerCallbackQuery", {"callback_query_id": cb["id"], "text": "✅ Çekiliş başarıyla iptal edildi!", "show_alert": False})).start()
                    continue

                elif _cb_iptal == "iptal_vazgec" or _cb_iptal.startswith("iptal_vazgec:"):
                    hedef = _cb_iptal.split(":", 1)[1] if ":" in _cb_iptal else cid
                    sonuclar_db = v_yukle(SONUC_FILE)
                    if hedef in sonuclar_db:
                        sonuclar_db[hedef].pop("iptal_asama", None)
                        sonuclar_db[hedef].pop("iptal_bekleniyor", None)
                        v_kaydet(SONUC_FILE, sonuclar_db)
                    if hedef in c_data:
                        c_data[hedef].pop("iptal_bekleniyor", None)
                        v_kaydet(DATA_FILE, c_data)
                    d_msg(cid, cb["message"]["message_id"])
                    threading.Thread(target=api, args=("answerCallbackQuery", {"callback_query_id": cb["id"], "text": "❌ İptal işlemi vazgeçildi.", "show_alert": False})).start()
                    continue

                elif cb["data"] in ["btn_asil", "btn_yedek"]:
                    sonuclar_db = v_yukle(SONUC_FILE)
                    if cid not in sonuclar_db:
                        threading.Thread(target=api, args=("answerCallbackQuery", {"callback_query_id": cb["id"], "text": "⚠️ Bu grupta aktif sonuç verisi bulunamadı!", "show_alert": True})).start()
                        continue
                    tip = "asil" if cb["data"] == "btn_asil" else "yedek"
                    ok, mesaj = kazanan_onay_baslat(
                        cid, tip, uid,
                        sonuclar_db[cid].get("result_msg_id") or cb["message"]["message_id"])
                    threading.Thread(target=api, args=("answerCallbackQuery", {
                        "callback_query_id": cb["id"], "text": mesaj,
                        "show_alert": not ok})).start()
                    continue

                elif cb["data"] in ["kura_1", "kura_2", "kura_vazgec"]:
                    sonuclar_db = v_yukle(SONUC_FILE)
                    if cid not in sonuclar_db:
                        threading.Thread(target=api, args=("answerCallbackQuery", {"callback_query_id": cb["id"], "text": "⚠️ Bu grupta çekiliş kaydı bulunamadı!", "show_alert": True})).start()
                        d_msg(cid, cb["message"]["message_id"])
                        continue

                    owner_id = str(sonuclar_db[cid].get("owner", ""))
                    if not owner_id or uid != owner_id:
                        threading.Thread(target=api, args=("answerCallbackQuery", {"callback_query_id": cb["id"], "text": "🚫 Bu işlem sadece çekilişi başlatan kişiye aittir!", "show_alert": True})).start()
                        continue

                    if cb["data"] == "kura_vazgec":
                        d_msg(cid, cb["message"]["message_id"])
                        threading.Thread(target=api, args=("answerCallbackQuery", {"callback_query_id": cb["id"], "text": "❌ Yeniden kura iptal edildi.", "show_alert": False})).start()
                        continue

                    if not sonuclar_db[cid].get("havuz"):
                        threading.Thread(target=api, args=("answerCallbackQuery", {"callback_query_id": cb["id"], "text": "⚠️ Bu çekiliş için katılımcı kaydı yok, yeniden kura çekilemez.", "show_alert": True})).start()
                        d_msg(cid, cb["message"]["message_id"])
                        continue

                    if cb["data"] == "kura_1":
                        mup2 = {
                            "inline_keyboard": [
                                [{"text": "🔄 KESİN ONAY: Yeniden Çek (2/2)", "callback_data": "kura_2"}],
                                [{"text": "❌ Vazgeç", "callback_data": "kura_vazgec"}]
                            ]
                        }
                        e_msg(cid, cb["message"]["message_id"],
                              "🛑 <b>SON ONAY (2/2)</b>\n\nOnaylanmış kazananlar geçersiz sayılacak, kısa duyurular kaldırılacak ve kura baştan çekilecek.\n\nBu işlem geri alınamaz.",
                              mup=mup2)
                        threading.Thread(target=api, args=("answerCallbackQuery", {"callback_query_id": cb["id"], "text": "Lütfen son onayı verin.", "show_alert": False})).start()
                        continue

                    basarili, mesaj = yeniden_kura_calistir(cid)
                    d_msg(cid, cb["message"]["message_id"])
                    threading.Thread(target=api, args=("answerCallbackQuery", {"callback_query_id": cb["id"], "text": mesaj, "show_alert": True})).start()
                    continue

                if cb.get("data") == "katil":
                    _kid, d_katil = cekilis_bul(cid, cb["message"]["message_id"])
                    if not d_katil:
                        threading.Thread(target=api, args=("answerCallbackQuery", {"callback_query_id": cb["id"], "text": "⚠️ Bu çekiliş sona ermiş!", "show_alert": True})).start()
                        continue

                    if uid == str(d_katil.get("owner")):
                        threading.Thread(target=api, args=("answerCallbackQuery", {"callback_query_id": cb["id"], "text": "⚠️ Çekilişi düzenleyen kişi çekilişe katılamaz!", "show_alert": True})).start()
                        continue

                    user_obj = cb["from"]
                    username = user_obj.get('username')

                    if not username:
                        threading.Thread(target=api, args=("answerCallbackQuery", {
                            "callback_query_id": cb["id"],
                            "text": "❌ Çekilişe katılmak için kullanıcı adınızın olması zorunludur. @username",
                            "show_alert": True
                        })).start()
                        continue

                    un = f"@{username}"
                    un_clean = un.replace('<', '').replace('>', '')

                    if uid in d_katil.get("users", {}) or uid in d_katil.get("yeni_users", {}) or uid in d_katil.get("eski_users", {}):
                        threading.Thread(target=api, args=("answerCallbackQuery", {"callback_query_id": cb.get("id"), "text": "⚠️ Zaten Kayıtlısın!"})).start()
                    else:
                        if sart_engel_mi(_kid, uid, d_katil, un, cb, gonder_cid=cid):
                            continue
                        katilim_tamamla(_kid, uid, d_katil, un, cb, bildirim_cid=cid)

            elif "my_chat_member" in u:
                mcm = u["my_chat_member"]
                cid = str(mcm.get("chat", {}).get("id"))
                grup_kaydet(cid, mcm.get("chat", {}).get("title"),
                            mcm.get("chat", {}).get("type"))
                continue

            elif "message" in u:
                m = u["message"]
                cid = str(m["chat"]["id"])
                grup_kaydet(cid, m.get("chat", {}).get("title"),
                            m.get("chat", {}).get("type"))
                if m.get("from"):
                    uyelik_kaydet(cid, m["from"]["id"])

                if "new_chat_members" in m:
                    for nm in m["new_chat_members"]:
                        uyelik_kaydet(cid, nm["id"])
                        _nk_id, _nk = cekilis_bul(cid)
                        if _nk:
                            _nk.setdefault("yeni_katilanlar", []).append(str(nm["id"]))
                    v_kaydet(DATA_FILE, c_data)

                # DM sihirbazı: metin ve medya adımları komutlardan önce yakalanır.
                if int(cid) > 0 and m.get("from"):
                    _dm_uid = str(m["from"]["id"])
                    if "text" in m and sihirbaz_metin_isle(m, cid, _dm_uid, m["text"]):
                        continue
                    if any(k in m for k in ("photo", "video", "document", "animation")):
                        if sihirbaz_medya_isle(m, cid, _dm_uid):
                            continue
                        if int(cid) > 0 and kargo_dm_foto_isle(_dm_uid, cid, m):
                            continue
                # v2.82: kazanan teslim fotoğrafını bot mesajına yanıtla
                # paylaştıysa, çekiliş sahibinin DM listesinde öne çıkması
                # için ipucu kaydedilir.
                elif int(cid) < 0 and m.get("from") and any(
                        k in m for k in ("photo", "document")):
                    try:
                        kargo_teslim_fotograf_ipucu(m, cid)
                    except Exception as _fi_e:
                        hata_logla(f"kargo_teslim_fotograf_ipucu hata: {_fi_e}")

                if "text" in m:
                    txt = m["text"]
                    sid = str(m["from"]["id"])
                    DIL_AKTIF[0] = dil_al(sid)
                    mid = m["message_id"]
                    u_name = f"@{m['from'].get('username')}" if m['from'].get('username') else None

                    # BAKIM MODU: yeni çekiliş başlatma ve değiştirici komutlar
                    # engellenir. Bilgi/bakım komutları serbesttir.
                    if txt.startswith("/") and bakim_durumu():
                        if komut_adi(txt) not in BAKIM_SERBEST_KOMUTLAR:
                            bakim_bilgilendir(cid, sid, mid, u_name)
                            continue

                    # KOMUTSUZ KULLANIM: /start dışındaki tüm komutlar DM butonlarına yönlendirilir.
                    if txt.startswith("/") and komut_adi(txt) != "/start":
                        if dm_komut_yonlendir(cid, sid, mid, txt):
                            continue

                    # Yetki yönetimi: DM'de beklenen @kullanıcıadı
                    if yetki_metin_isle(sid, cid, txt, mid):
                        continue

                    # Kargo bilgisi toplama (v2.32) - DM metinleri
                    if int(cid) > 0 and kargo_dm_metin_isle(sid, cid, txt, mid):
                        continue

                    # DM panelleri: beklenen grup / kazanan metni
                    if dm_panel_metin_isle(sid, cid, txt, mid):
                        continue

                    if txt.startswith("/grupekle"):
                        # Grup içinde: grubu ve kullanıcıyı kaydet, DM'den bilgilendir.
                        if int(cid) > 0:
                            uyari_msg(cid, mid,
                                      "ℹ️ <b>Bu komutu çekiliş başlatmak istediğiniz grubun içinde yazın.</b>\n\n"
                                      "Gruba gidip <code>/grupekle</code> yazdığınızda grup otomatik olarak listeye eklenir.")
                            continue
                        grup_kaydet(cid, m.get("chat", {}).get("title"),
                                    m.get("chat", {}).get("type"))
                        uyelik_kaydet(cid, sid)
                        g_ad = m.get("chat", {}).get("title") or str(cid)
                        _, yetkili = grup_erisim_bilgi(cid, sid, u_name)
                        if mid:
                            d_msg(cid, mid)
                        dm_ok = False
                        try:
                            dm_metin = (f"✅ <b>Grup listeye eklendi!</b>\n\n"
                                        f"👥 <b>Grup:</b> {html_t(g_ad)}\n"
                                        f"🆔 <code>{cid}</code>\n\n")
                            if yetkili:
                                dm_metin += ("🎉 Bu grupta çekiliş başlatabilirsiniz. "
                                             "DM'de <b>➕ Yeni Çekiliş</b> butonuyla başlayın.")
                            else:
                                dm_metin += ("⚠️ Bu grupta çekiliş başlatma yetkiniz görünmüyor. "
                                             "Grup yöneticisinden bot üzerinden yetki isteyebilirsiniz. "
                                             "Grup yine de listeye eklendi.")
                            r_dm = s_msg(str(sid), dm_metin)
                            dm_ok = bool(r_dm and r_dm.get("ok"))
                        except Exception as e:
                            hata_logla(f"/grupekle DM hatası: {e}")
                        link = bot_dm_linki()
                        if dm_ok:
                            grp_txt = "✅ <b>Grup kaydedildi.</b> Devamı DM'den: "
                            grp_txt += (f'<a href="{link}">bota özelden yazın</a>' if link
                                        else "bota özelden yazın")
                        else:
                            grp_txt = "✅ <b>Grup kaydedildi.</b> DM'den bilgilendirme için "
                            grp_txt += (f'<a href="{link}">önce bota özelden başlayın</a>' if link
                                        else "önce bota özelden /start yazın")
                        r_g = s_msg(cid, grp_txt)
                        if r_g and r_g.get("ok"):
                            threading.Thread(target=her_yerde_gecikmeli_sil,
                                             args=(cid, r_g["result"]["message_id"], 30)).start()

                    elif txt.startswith("/aktifcekilislerim"):
                        try:
                            if int(cid) < 0:
                                d_msg(cid, mid)
                            aktif_cekilisleri_gonder(sid)
                        except Exception as e:
                            hata_logla(f"/aktifcekilislerim komut hatası: {e}\n{traceback.format_exc()}")

                    elif txt.startswith("/durum"):
                        if bot_sahibi_mi(sid):
                            bakim_hareket()
                        if int(cid) < 0:
                            d_msg(cid, mid)
                        _kapsam = durum_kapsam(sid, u_name)
                        _toplam = len(_kapsam[0]) + len(_kapsam[1])
                        _d_mup = None
                        if _toplam > 0:
                            _d_mup = {"inline_keyboard": [
                                [{"text": f"📋 Çekilişleri Listele ({_toplam})",
                                  "callback_data": "durum_aktif"}],
                                [{"text": "⬅️ Geri", "callback_data": "panel:durum"}]]}
                        r_d = s_msg(str(sid), durum_metni(sid, u_name, kapsam=_kapsam), mup=_d_mup)
                        if int(cid) < 0:
                            if r_d and r_d.get("ok"):
                                r_info = s_msg(cid, "✅ Bot durumu DM'den gönderildi.")
                                if r_info and r_info.get("ok"):
                                    threading.Thread(target=her_yerde_gecikmeli_sil, args=(cid, r_info["result"]["message_id"], 10)).start()
                            else:
                                uyari_msg(cid, mid, "⚠️ <b>Durumu gönderebilmem için önce bana özelden (DM) başlayın.</b>")

                    elif txt.startswith("/bakimac"):
                        if not bot_sahibi_mi(sid):
                            uyari_msg(cid, mid, "🚫 <b>Bu komut sadece bot yöneticisine aittir!</b>")
                            continue
                        if int(cid) < 0:
                            d_msg(cid, mid)
                        p = txt.split()
                        dk = 0
                        if len(p) > 1:
                            try:
                                dk = int(p[1])
                            except Exception:
                                dk = 0
                        simdi = time.time()
                        v_kaydet(BAKIM_FILE, {"acik": True, "baslangic": simdi,
                                              "son_hareket": simdi,
                                              "bitis": (simdi + dk * 60) if dk > 0 else 0})
                        if dk > 0:
                            t_b = f"🔧 <b>Bakım modu açıldı.</b>\n⏳ Süre: {dk} dakika (sonra otomatik kapanır)"
                        else:
                            t_b = "🔧 <b>Bakım modu açıldı.</b>\n⏳ 15 dakika işlem olmazsa otomatik kapanır."
                        if int(cid) < 0:
                            t_b += "\n\n<i>🧹 Bu mesaj birazdan silinecek.</i>"
                        r_b = s_msg(cid, t_b)
                        if r_b and r_b.get("ok") and int(cid) < 0:
                            threading.Thread(target=her_yerde_gecikmeli_sil, args=(cid, r_b["result"]["message_id"], 10)).start()

                    elif txt.startswith("/bakimkapat"):
                        if not bot_sahibi_mi(sid):
                            uyari_msg(cid, mid, "🚫 <b>Bu komut sadece bot yöneticisine aittir!</b>")
                            continue
                        if int(cid) < 0:
                            d_msg(cid, mid)
                        bakim_kapat("manuel", bildir=False)
                        t_b = "🔓 <b>Bakım modu kapatıldı.</b> Bot normal çalışıyor."
                        if int(cid) < 0:
                            t_b += "\n\n<i>🧹 Bu mesaj birazdan silinecek.</i>"
                        r_b = s_msg(cid, t_b)
                        if r_b and r_b.get("ok") and int(cid) < 0:
                            threading.Thread(target=her_yerde_gecikmeli_sil, args=(cid, r_b["result"]["message_id"], 10)).start()

                    elif txt.startswith("/yenidenkura"):
                        if int(cid) < 0:
                            d_msg(cid, mid)
                        sonuclar_db = v_yukle(SONUC_FILE)
                        if cid not in sonuclar_db:
                            uyari_msg(cid, mid, "⚠️ Bu grupta sonuçlanmış çekiliş bulunamadı.")
                            continue
                        kayit = sonuclar_db[cid]
                        if str(sid) != str(kayit.get("owner", "")):
                            uyari_msg(cid, mid, "🚫 <b>Yeniden kurayı sadece çekilişi başlatan kişi çekebilir!</b>")
                            continue
                        if kayit.get("kargo_teslim") or kayit.get("arsiv"):
                            uyari_msg(cid, mid, "📦 Kargo teslim edildiği için bu çekilişte yeniden kura çekilemez.")
                            continue
                        if not kayit.get("havuz"):
                            uyari_msg(cid, mid, "⚠️ Bu çekiliş için katılımcı kaydı yok, yeniden kura çekilemez.")
                            continue
                        bekle = kura_bekleme_suresi(kayit)
                        if bekle > 0:
                            uyari_msg(cid, mid, f"⏳ Yeniden kura için {bekle} saniye beklemelisiniz.")
                            continue
                        mup_k = {
                            "inline_keyboard": [
                                [{"text": "✅ Evet, Devam (1/2)", "callback_data": "kura_1"}],
                                [{"text": "❌ Vazgeç", "callback_data": "kura_vazgec"}]
                            ]
                        }
                        r_w = s_msg(cid, "⚠️ <b>YENİDEN KURA (1/2)</b>\n\nBu çekiliş yeniden çekilecek.\nOnaylanmış kazananlar geçersiz sayılacak.\n\nDevam etmek istiyor musun?", mup=mup_k)
                        if r_w and r_w.get("ok") and int(cid) < 0:
                            threading.Thread(target=her_yerde_gecikmeli_sil, args=(cid, r_w["result"]["message_id"], 120)).start()

                    elif txt.startswith("/komutbilgi"):
                        try:
                            if int(cid) < 0:
                                d_msg(cid, mid)
                            dm_r = s_msg(sid, komut_bilgi_metni())

                            if int(cid) < 0:
                                if dm_r and dm_r.get("ok"):
                                    r_info = s_msg(cid, "✅ Detaylı rehber özel mesajınıza (DM) iletildi.")
                                    if r_info and r_info.get("ok"):
                                        threading.Thread(target=gecikmeli_sil, args=(cid, r_info['result']['message_id'], 10)).start()
                                else:
                                    s_msg(cid, "⚠️ <b>Rehberi gönderebilmem için önce beni özelden (DM) başlatmanız gerekmektedir!</b>")
                        except Exception as e:
                            hata_logla(f"/komutbilgi komut hatası: {e}")

                    elif txt.startswith("/start"):
                        # /start sadece özel sohbet (DM) için anlamlıdır.
                        if int(cid) > 0:
                            _p = txt.split()
                            _payload = _p[1].strip() if len(_p) > 1 else ""
                            if _payload.startswith("k_"):
                                kargo_dm_baslat(sid, _payload)
                                continue
                            if _payload.startswith("s:"):
                                # Gruptaki "DM'de Yanıtla" butonundan gelindi.
                                try:
                                    _, _gcid, _hedef = _payload.split(":", 2)
                                except Exception:
                                    _gcid, _hedef = "", ""
                                # Çoklu grupta bağlantı tıklanan grubun cid'ini taşır;
                                # kayıt ana sohbette olduğu için cekilis_bul ile çözülür.
                                _kid2, _d = cekilis_bul(_gcid) if _gcid else (None, None)
                                if (_d and not _d.get("bitti")
                                        and str(uid) == str(_hedef)
                                        and (_d.get("soru") or {}).get("secenekler")):
                                    try:
                                        soru_bildirim_sil(_kid2, _d, uid)
                                        soru_grup_mesaj_sil(_kid2, _d, uid)
                                    except Exception:
                                        pass
                                    if (uid in _d.get("users", {})
                                            or uid in _d.get("yeni_users", {})
                                            or uid in _d.get("eski_users", {})):
                                        s_msg(cid, "✅ Bu çekilişe zaten katılmışsın. "
                                                   "Kura sonucunu grup panelinden takip edebilirsin.")
                                    else:
                                        # Aynı kişiye ait eski soru DM'de kalmasın.
                                        _eski_dm = (_d.get("soru_dm_mesajlari") or {}).pop(str(uid), None)
                                        if _eski_dm:
                                            try:
                                                api("deleteMessage", {'chat_id': cid, 'message_id': _eski_dm})
                                            except Exception:
                                                pass
                                        _rk = s_msg(cid, soru_metni(_d),
                                                    mup=soru_secenek_mup(_kid2, _d.get("msg_id"),
                                                                         _d["soru"]["secenekler"],
                                                                         hedef=str(uid)))
                                        if _rk and _rk.get("ok"):
                                            _qmid = (_rk.get("result") or {}).get("message_id")
                                            if _qmid:
                                                _d.setdefault("soru_dm_mesajlari", {})[str(uid)] = _qmid
                                                v_kaydet(DATA_FILE, c_data)
                                else:
                                    s_msg(cid, "⚠️ Bu çekiliş bağlantısı artık geçerli değil.")
                                continue
                            if _payload == "yetki":
                                yetki_panel(sid)
                                continue
                            if _payload in ("cekilisler", "cekilis"):
                                cekilislerim_panel(sid)
                                continue
                            if _payload == "kazananlar":
                                kazananlar_panel(sid)
                                continue
                            if _payload == "gruplar":
                                gruplar_panel(sid)
                                continue
                            if _payload == "durum":
                                bot_durum_panel(sid)
                                continue
                            hos = ("🤖 <b>Çekiliş Botu'na hoş geldiniz!</b>\n\n"
                                   "Aşağıdaki butonlarla çekilişi saniyeler içinde, "
                                   "komut yazmadan oluşturabilirsiniz.")
                            dm_ana_menu(sid, metin=hos)
                        else:
                            # Grupta /start: DM menüsüne yönlendir.
                            _dm_l = bot_dm_linki()
                            _mup_s = None
                            if _dm_l:
                                _mup_s = {"inline_keyboard": [[
                                    {"text": "🤖 DM'de Menüyü Aç", "url": _dm_l}]]}
                            try:
                                d_msg(cid, mid)
                            except Exception:
                                pass
                            r_s = s_msg(cid, "🤖 <b>Botu özelden kullanın.</b>\n\n"
                                             "Tüm işlemler DM'deki butonlarla yapılır: "
                                             "çekiliş oluşturma, iptal, yeniden kura, kazanan listesi ve daha fazlası.",
                                        mup=_mup_s)
                            if r_s and r_s.get("ok"):
                                threading.Thread(target=her_yerde_gecikmeli_sil,
                                                 args=(cid, r_s["result"]["message_id"], 30)).start()

                    elif txt.startswith("/help") or txt.startswith("/yardim"):
                        try:
                            # Komutu kullananın mesajını sil (grupta admin yetkisi varsa, DM'de de çalışır)
                            api("deleteMessage", {'chat_id': cid, 'message_id': mid})
                            r_help = yardim_gonder(cid)
                            if r_help and r_help.get("ok"):
                                h_mid = r_help["result"]["message_id"] if isinstance(r_help.get("result"), dict) else None
                                if h_mid:
                                    threading.Thread(target=her_yerde_gecikmeli_sil, args=(cid, h_mid, HELP_SILME_SURESI)).start()
                        except Exception as e:
                            hata_logla(f"/help komut hatası: {e}\n{traceback.format_exc()}")

                    elif txt.startswith("/kazananonay"):
                        # Asıl kazanan onayı SADECE çekilişi başlatan kişiye aittir.
                        _own = str(v_yukle(SONUC_FILE).get(cid, {}).get("owner", ""))
                        if not _own or str(sid) != _own:
                            uyari_msg(cid, mid, "🚫 <b>Bu işlemi sadece çekilişi başlatan kişi yapabilir!</b>")
                            continue

                        sonuclar_db = v_yukle(SONUC_FILE)
                        if cid not in sonuclar_db or not sonuclar_db[cid].get("asil"):
                            uyari_msg(cid, mid, "⚠️ Bu grupta onaylanacak Asıl Kazanan kalmadı veya aktif çekiliş yok.")
                            continue

                        k_id, k_name = sonuclar_db[cid]["asil"].pop(0)
                        v_kaydet(SONUC_FILE, sonuclar_db)

                        kazanan_guncelle_ve_duyur(cid, k_id, k_name, "asil")

                        res_mid = sonuclar_db[cid].get("result_msg_id")
                        duyuru_gonder_ve_kaydet(cid, k_name, res_mid)
                        if int(cid) < 0:
                            d_msg(cid, mid)

                    elif txt.startswith("/yedekonay"):
                        # Yedek kazanan onayı SADECE çekilişi başlatan kişiye aittir.
                        _own = str(v_yukle(SONUC_FILE).get(cid, {}).get("owner", ""))
                        if not _own or str(sid) != _own:
                            uyari_msg(cid, mid, "🚫 <b>Bu işlemi sadece çekilişi başlatan kişi yapabilir!</b>")
                            continue

                        sonuclar_db = v_yukle(SONUC_FILE)
                        if cid not in sonuclar_db or not sonuclar_db[cid].get("yedek"):
                            uyari_msg(cid, mid, "⚠️ Bu grupta onaylanacak Yedek Kazanan kalmadı.")
                            continue

                        k_id, k_name = sonuclar_db[cid]["yedek"].pop(0)
                        v_kaydet(SONUC_FILE, sonuclar_db)

                        kazanan_guncelle_ve_duyur(cid, k_id, k_name, "yedek")

                        res_mid = sonuclar_db[cid].get("result_msg_id")
                        duyuru_gonder_ve_kaydet(cid, k_name, res_mid)
                        if int(cid) < 0:
                            d_msg(cid, mid)

                    elif txt.startswith("/kargoteslim"):
                        # Kargo teslimi (v2.82): grupta kanıt mesajına yanıt olarak
                        # yazılır (veya /kargoteslim <t.me bağlantısı>). Bot kanıt
                        # mesajını/linkini kaydeder, çekilişi başlatana DM'den
                        # çekiliş seçimini sorar; onay DM butonlarından verilir.
                        cevap_mid = None
                        ic_reply_mid = None
                        _rep_k = m.get("reply_to_message")
                        if isinstance(_rep_k, dict):
                            cevap_mid = _rep_k.get("message_id")
                            _ic_k = _rep_k.get("reply_to_message")
                            if isinstance(_ic_k, dict):
                                ic_reply_mid = _ic_k.get("message_id")
                        parca_k = txt.split(None, 1)
                        arg_link = parca_k[1].strip() if len(parca_k) > 1 else ""
                        kanit_link = None
                        kanit_chat = cid
                        kanit_mid = cevap_mid
                        if not cevap_mid and arg_link:
                            kanit_link, _kc, _km = kargo_kanit_coz(arg_link)
                            if kanit_link:
                                kanit_chat = _kc or cid
                                kanit_mid = _km or 0
                        if not cevap_mid and not kanit_link:
                            uyari_msg(cid, mid,
                                      "⚠️ <b>Kargo teslimi için kanıt mesajı gerekli.</b>\n\n"
                                      "Teslimi kanıtlayan mesaja <b>yanıt</b> olarak "
                                      "<code>/kargoteslim</code> yazın.")
                            continue
                        if not kanit_link and cevap_mid:
                            kanit_link = mesaj_linki(cid, cevap_mid) or ""
                        if not kanit_link:
                            uyari_msg(cid, mid,
                                      "⚠️ <b>Kanıt mesajının bağlantısı alınamadı.</b>\n\n"
                                      "Mesajın herkese açık bir grupta/kanalda olduğundan "
                                      "emin olun veya bağlantıyı komutla birlikte gönderin.")
                            continue
                        ipucu_midler = []
                        if ic_reply_mid:
                            ipucu_midler.append((cid, ic_reply_mid))
                        if cevap_mid and cevap_mid != ic_reply_mid:
                            ipucu_midler.append((cid, cevap_mid))
                        if kanit_chat and kanit_mid:
                            ipucu_midler.append((kanit_chat, kanit_mid))
                        # v2.83: teslimi zaten kaydedilmiş çekiliş/mesaj için
                        # tekrar komut kullanıldıysa seçim açma; komut kullanana
                        # DM'den bilgi ver, grupta kısa yönlendirme (30 sn ömürlü).
                        _tekrar = None
                        for _ic_chat, _ic_mid in ipucu_midler:
                            _tekrar = kargo_teslim_tekrar_bul(_ic_chat, mid=_ic_mid)
                            if _tekrar:
                                break
                        if not _tekrar:
                            _tekrar = kargo_teslim_tekrar_bul(kanit_chat, mid=kanit_mid,
                                                              link=kanit_link)
                        if _tekrar:
                            try:
                                kargo_teslim_tekrar_bildir(sid, cid, mid,
                                                           _tekrar[0], _tekrar[1])
                            except Exception as _tb_e:
                                hata_logla(f"kargo_teslim_tekrar_bildir hata: {_tb_e}")
                            continue
                        ok_sec, mesaj_k = kargo_teslim_secim_gonder(
                            sid, cid, mid, kanit_chat, kanit_mid, kanit_link,
                            ipucu_midler=ipucu_midler)
                        if not ok_sec:
                            uyari_msg(cid, mid, mesaj_k)
                            continue
                        if int(cid) < 0:
                            # v2.84: yalnızca teslim onayı grupta kalıcıdır;
                            # seçim yönlendirmesi eskisi gibi 20 sn sonra silinir.
                            r_k = s_msg(cid, mesaj_k, rep=mid)
                            if r_k and r_k.get("ok"):
                                threading.Thread(target=her_yerde_gecikmeli_sil,
                                                 args=(cid, r_k["result"]["message_id"], 20)).start()

                    elif txt.startswith("/kazananlarim"):
                        try:
                            if int(cid) < 0:
                                d_msg(cid, mid)
                            my_list = k_db.get(sid, {})
                            if not my_list:
                                msg_text = "📭 Kişisel Kazananlar Listeniz şu an boş."
                            else:
                                msg_text = "📋 <b>Kişisel Kazananlar Listeniz:</b>\n\n" + "\n".join([f"• {kzl_satir(v)}" for k, v in my_list.items()])

                            dm_r = s_msg(sid, msg_text, onizleme_kapali=True)

                            if int(cid) < 0:
                                if dm_r and dm_r.get("ok"):
                                    r_info = s_msg(cid, "✅ Kişisel Kazananlar listeniz DM'den gönderilmiştir.")
                                    if r_info and r_info.get("ok"):
                                        threading.Thread(target=gecikmeli_sil, args=(cid, r_info['result']['message_id'], 10)).start()
                                else:
                                    s_msg(cid, "⚠️ <b>Kişisel listenizi görebilmek için önce beni özelden (DM) başlatmanız gerekmektedir!</b>")
                        except Exception as e:
                            hata_logla(f"/kazananlarim komut hatası: {e}")

                    elif txt.startswith("/kazananekle"):
                        yetki_zorunlu = ayarlar.get(cid, False)
                        if yetki_zorunlu and int(cid) < 0:
                            g_yetkililer = yetkililer.get(cid, {})
                            is_auth = admin_mi(cid, sid) or (u_name and isinstance(g_yetkililer, dict) and u_name.lower() in g_yetkililer)
                            if not is_auth:
                                uyari_msg(cid, mid, "🚫 <b>Bu işlemi yapmak için yetkiniz yoktur!</b>")
                                continue

                        target_uid, target_name = None, ""
                        if "reply_to_message" in m:
                            t_user = m["reply_to_message"]["from"]
                            target_uid = str(t_user["id"])
                            target_name = f"@{t_user.get('username')}" if t_user.get('username') else t_user.get('first_name', '')
                        else:
                            p = txt.split()
                            if len(p) > 1:
                                target_name = p[1]

                        if target_name:
                            if not target_name.startswith("@") and not target_uid:
                                target_name = f"@{target_name}"

                            if sid not in k_db:
                                k_db[sid] = {}

                            zaten_var = False
                            if target_uid and target_uid in k_db[sid]:
                                zaten_var = True
                            else:
                                t_lower = target_name.lower()
                                for k_u, v_u in k_db[sid].items():
                                    if kzl_ad(v_u).lower() == t_lower or k_u == t_lower:
                                        zaten_var = True
                                        break

                            if zaten_var:
                                uyari_msg(cid, mid, f"⚠️ <b>{target_name}</b> zaten Kişisel Kazananlar Listenizde bulunuyor!")
                            else:
                                if target_uid:
                                    k_db[sid][target_uid] = {"ad": target_name, "link": "", "cekilis": ""}
                                else:
                                    k_db[sid][target_name.lower()] = {"ad": target_name, "link": "", "cekilis": ""}
                                v_kaydet(WIN_FILE, k_db)
                                uyari_msg(cid, mid, f"✅ <b>{target_name}</b>, Kişisel Kazananlar listenize eklendi.")
                        else:
                            uyari_msg(cid, mid, "⚠️ Lütfen bir mesaja yanıt verin veya @kullaniciadi girin.")

                    elif txt.startswith("/kazanansil"):
                        yetki_zorunlu = ayarlar.get(cid, False)
                        if yetki_zorunlu and int(cid) < 0:
                            g_yetkililer = yetkililer.get(cid, {})
                            is_auth = admin_mi(cid, sid) or (u_name and isinstance(g_yetkililer, dict) and u_name.lower() in g_yetkililer)
                            if not is_auth:
                                uyari_msg(cid, mid, "🚫 <b>Bu işlemi yapmak için yetkiniz yoktur!</b>")
                                continue

                        target_uid, target_name = None, ""
                        if "reply_to_message" in m:
                            t_user = m["reply_to_message"]["from"]
                            target_uid = str(t_user["id"])
                            target_name = f"@{t_user.get('username')}" if t_user.get('username') else t_user.get('first_name', '')
                        else:
                            p = txt.split()
                            if len(p) > 1:
                                target_name = p[1]

                        silindi = False
                        if sid in k_db:
                            if target_uid and target_uid in k_db[sid]:
                                del k_db[sid][target_uid]
                                silindi = True
                            elif target_name and target_name.startswith("@"):
                                t_lower = target_name.lower()
                                for k_u, v_u in list(k_db[sid].items()):
                                    if kzl_ad(v_u).lower() == t_lower:
                                        del k_db[sid][k_u]
                                        silindi = True
                                        break

                        if silindi:
                            v_kaydet(WIN_FILE, k_db)
                            uyari_msg(cid, mid, f"✅ <b>{target_name}</b> adlı kullanıcı Kişisel Kazananlar listenizden silindi.")
                        else:
                            uyari_msg(cid, mid, f"⚠️ <b>{target_name}</b> Kişisel Kazananlar listenizde bulunamadı.")

                    elif (txt.startswith("/yetkiac") or txt.startswith("/yetkikapat")
                          or txt.startswith("/yetkiver") or txt.startswith("/yetkial")
                          or txt.startswith("/yetkililer")):
                        # Yetki komutları kaldırıldı; artık DM'deki butonlu panelden yönetilir.
                        if int(cid) > 0:
                            if mid:
                                try:
                                    d_msg(cid, mid)
                                except Exception:
                                    pass
                            yetki_panel(sid, metin=(
                                "ℹ️ <b>Yetki komutları kaldırıldı.</b>\n\n"
                                "Yetki modunu ve yetkilileri artık buradan yönetebilirsiniz.\n\n"
                                "Yönetmek istediğiniz grubu seçin:"))
                            continue
                        if mid:
                            try:
                                d_msg(cid, mid)
                            except Exception:
                                pass
                        _yetki_dm = bot_dm_linki()
                        _yetki_mup = None
                        if _yetki_dm:
                            _yetki_mup = {"inline_keyboard": [[{
                                "text": "🛡 Yetki Yönetimi (DM)",
                                "url": _yetki_dm.replace("start=dm", "start=yetki")}]]}
                        uyari_msg(cid, mid, "ℹ️ <b>Bu komut kaldırıldı.</b>\n"
                                            "Yetki yönetimi artık DM'deki menüden yapılıyor.", sure=30)
                        if _yetki_mup:
                            r_y = s_msg(cid, "🛡 Yetki yönetimi için DM'e geçin:", mup=_yetki_mup)
                            if r_y and r_y.get("ok"):
                                threading.Thread(target=her_yerde_gecikmeli_sil,
                                                 args=(cid, r_y["result"]["message_id"], 30)).start()

                    elif txt.startswith("/iptal"):
                        if int(cid) < 0:
                            d_msg(cid, mid)
                            iptal_uyari_gonder(cid, cid, sid)
                        else:
                            # DM'de: sahibi olunan tüm çekilişler arasından seçim.
                            dm_iptal_secim_gonder(cid, sid)

                    elif txt.startswith("/bitir"):
                        if cid in c_data:
                            if admin_mi(cid, sid) or sid == str(c_data[cid].get("owner")):
                                bitir(cid, c_data[cid])
                                del c_data[cid]
                                v_kaydet(DATA_FILE, c_data)
                            else:
                                uyari_msg(cid, mid, "🚫 <b>Bu çekilişi sonlandırmaya yetkiniz yok!</b>")
                        else:
                            uyari_msg(cid, mid, "⚠️ <b>Aktif çekiliş bulunamadı.</b>")

                    elif txt.startswith("/cekilis"):
                        if yeni_yil_kapali_mi():
                            # v2.88: yılbaşı döneminde yeni çekiliş açma kapalı
                            s_msg(cid, yeni_yil_kapali_metni(),
                                  mup=yeni_yil_kapali_mup(geri=False))
                            continue
                        if int(cid) > 0:
                            # DM'de /cekilis: butonlu kurulum sihirbazını aç.
                            own_name_dm = (f"@{m['from'].get('username')}"
                                           if m['from'].get('username') else m['from'].get('first_name', 'Yönetici'))
                            try:
                                d_msg(cid, mid)
                            except Exception:
                                pass
                            wiz_basla(sid, m['from'].get('username') or '', html_t(own_name_dm))
                            continue
                        if any(c in txt for c in [";", "&", "|", "$", "`", "\\"]):
                            uyari_msg(cid, mid, "🕵️‍♂️ <b>Hooop, yavaş gel Neo!</b>\nAraya sıkıştırdığın o terminal komutlarını gördüm. Başka kapıya hacker bey! 😂☕")
                            continue

                        p = txt.split()
                        if len(p) > 1 and any(val.startswith("-") for val in p[1:]):
                            uyari_msg(cid, mid, "⏳ <b>Zaman makinesi mi icat ettin?</b>\nEksi (-) değerli çekiliş yapamıyoruz maalesef, lütfen ileri bir zaman veya pozitif bir sayı gir! 🏎️💨")
                            continue

                        yetki_zorunlu = ayarlar.get(cid, False)
                        if yetki_zorunlu:
                            g_yetkililer = yetkililer.get(cid, {})
                            is_auth = admin_mi(cid, sid) or (u_name and isinstance(g_yetkililer, dict) and u_name.lower() in g_yetkililer)
                            if not is_auth:
                                uyari_msg(cid, mid, "🚫 <b>Bu alanda çekiliş başlatma yetkiniz yoktur!</b>")
                                continue

                        if cid in c_data:
                            uyari_msg(cid, mid, "⚠️ Aktif çekiliş var!")
                            continue

                        try:
                            w = int(p[1]) if len(p) > 1 else 1
                            b = int(p[2]) if len(p) > 2 else 0
                            if w < 0 or b < 0:
                                uyari_msg(cid, mid, "⚠️ Asıl ve yedek sayıları negatif olamaz!")
                                continue
                        except ValueError:
                            uyari_msg(cid, mid, "⚠️ Asıl / yedek sayı geçerli bir rakam değil!")
                            continue

                        # En az süre veya katılım limiti zorunlu; ikisi birlikte kullanılabilir.
                        bitis, limit, hata_p = cekilis_parametreleri_ayristir(p[3:], w, b, s_an)
                        if hata_p:
                            uyari_msg(cid, mid, hata_p)
                            continue

                        # LİMİT-ONLY ÇEKİLİŞ: sahibine günlük hatırlatma
                        # gönderebilmek için botun DM'den başlatılmış olması zorunlu.
                        if bitis == 0 and not dm_erisilebilir_mi(sid):
                            dm_link = bot_dm_linki()
                            dm_txt = ("📩 <b>Katılım limitli çekiliş için DM zorunlu!</b>\n\n"
                                      "Katılım limitli çekilişlerde sizi günde bir kez hatırlatabilmem için "
                                      "önce bota özelden <b>/start</b> yazmanız gerekiyor.\n")
                            if dm_link:
                                dm_txt += f"👉 {dm_link}\n"
                            dm_txt += "Ardından <code>/cekilis</code> komutunu tekrar gönderin."
                            uyari_msg(cid, mid, dm_txt)
                            continue

                        owner_obj = m["from"]
                        own_name = f"@{owner_obj.get('username')}" if owner_obj.get('username') else owner_obj.get('first_name', 'Yönetici')
                        own_name = html_t(own_name)

                        soz_db = v_yukle(SOZ_FILE)
                        owner_idx = soz_db.get(sid, 0)
                        secilen_soz = SOZLER[owner_idx % len(SOZLER)]
                        soz_db[sid] = (owner_idx + 1) % len(SOZLER)
                        v_kaydet(SOZ_FILE, soz_db)

                        is_photo, org_txt, org_mid = False, "", 0
                        if "reply_to_message" in m:
                            rm = m["reply_to_message"]
                            org_mid = rm["message_id"]
                            if "caption" in rm:
                                org_txt = mesaj_metni_html(rm, "caption", "caption_entities").strip()
                            else:
                                org_txt = mesaj_metni_html(rm).strip()
                            if any(k in rm for k in ["photo", "video", "document", "animation"]):
                                is_photo = True

                        cekilis_olustur(cid, sid, own_name, w, b, bitis, limit,
                                        secilen_soz, soru=None, org_txt=org_txt,
                                        org_from=cid, org_mid=org_mid,
                                        is_photo=is_photo)
                        if cid not in c_data:
                            uyari_msg(cid, mid, "⚠️ <b>Çekiliş oluşturulamadı.</b>\n"
                                                "Botun grupta mesaj gönderme yetkisi olduğundan emin olun.")
    except Exception as e:
        hata_logla(f"Ana Döngü Hatası: {e}\n{traceback.format_exc()}")
        time.sleep(1)
