"""Türkiye taşıt plakası doğrulama, biçimleme, il bulma ve özel plaka serisi tanıma. Bağımlılık yok."""
from __future__ import annotations

import re
from dataclasses import dataclass

__all__ = [
    "Plaka", "ILLER", "HARFLER", "DUZENLER", "OZEL_SERILER",
    "plaka_ayristir", "plaka_gecerli", "plaka_bicimle", "plaka_normalize",
    "plaka_ili", "il_bul", "ozel_seri",
]
__version__ = "0.1.0"

# İl kodları (01-81). Tescil Yönetmeliği Ek-6; adlar güncel il adlarıdır.
ILLER = {
    "01": "Adana", "02": "Adıyaman", "03": "Afyonkarahisar", "04": "Ağrı", "05": "Amasya",
    "06": "Ankara", "07": "Antalya", "08": "Artvin", "09": "Aydın", "10": "Balıkesir",
    "11": "Bilecik", "12": "Bingöl", "13": "Bitlis", "14": "Bolu", "15": "Burdur",
    "16": "Bursa", "17": "Çanakkale", "18": "Çankırı", "19": "Çorum", "20": "Denizli",
    "21": "Diyarbakır", "22": "Edirne", "23": "Elazığ", "24": "Erzincan", "25": "Erzurum",
    "26": "Eskişehir", "27": "Gaziantep", "28": "Giresun", "29": "Gümüşhane", "30": "Hakkari",
    "31": "Hatay", "32": "Isparta", "33": "Mersin", "34": "İstanbul", "35": "İzmir",
    "36": "Kars", "37": "Kastamonu", "38": "Kayseri", "39": "Kırklareli", "40": "Kırşehir",
    "41": "Kocaeli", "42": "Konya", "43": "Kütahya", "44": "Malatya", "45": "Manisa",
    "46": "Kahramanmaraş", "47": "Mardin", "48": "Muğla", "49": "Muş", "50": "Nevşehir",
    "51": "Niğde", "52": "Ordu", "53": "Rize", "54": "Sakarya", "55": "Samsun",
    "56": "Siirt", "57": "Sinop", "58": "Sivas", "59": "Tekirdağ", "60": "Tokat",
    "61": "Trabzon", "62": "Tunceli", "63": "Şanlıurfa", "64": "Uşak", "65": "Van",
    "66": "Yozgat", "67": "Zonguldak", "68": "Aksaray", "69": "Bayburt", "70": "Karaman",
    "71": "Kırıkkale", "72": "Batman", "73": "Şırnak", "74": "Bartın", "75": "Ardahan",
    "76": "Iğdır", "77": "Yalova", "78": "Karabük", "79": "Kilis", "80": "Osmaniye",
    "81": "Düzce",
}

# Plakalarda kullanılan 23 harf: Ç Ğ İ Ö Ş Ü ve Q W X kullanılmaz.
HARFLER = "ABCDEFGHIJKLMNOPRSTUVYZ"

# Tescil Yönetmeliği m.34/1: (harf sayısı, rakam sayısı)
DUZENLER = {
    (2, 3): "ikili harf üçlü rakam",
    (1, 4): "tekli harf dörtlü rakam",
    (3, 2): "üçlü harf ikili rakam",
    (2, 4): "ikili harf dörtlü rakam",
    (1, 5): "tekli harf beşli rakam",
    (3, 3): "üçlü harf üçlü rakam",
}

# Tescil Yönetmeliği m.34/3'te belirli araçlara ayrılan harf grupları.
# Değer: (açıklama, izin verilen rakam sayıları ya da None = tüm geçerli düzenler, dayanak)
OZEL_SERILER = {
    "diplomatik": ("Diplomatik (büyükelçilikler, uluslararası kuruluşlar ve diplomatik muafiyeti olan mensupları)",
                   None, "m.34/3-b"),
    "konsolosluk": ("Konsüler (başkonsolosluklar ve konsüler muafiyeti olan mensupları)", None, "m.34/3-b"),
    "yabanci": ("Türkiye'de bulunan yabancı kişilerin araçları (MA-MZ)", None, "m.34/3-c"),
    "gecici_prototip": ("Geçici trafik belgeli, prototip veya yol testi aracı (T + beşli rakam)", (5,), "m.34/3-ç"),
    "gecici": ("Geçici trafik belgeli araç (G + beşli rakam)", (5,), "m.34/3-ç"),
    "gecici_gumruk": ("Geçici gümrük plakası (GMR + üçlü rakam)", (3,), "m.34/3-d"),
    "jandarma": ("Jandarma Genel Komutanlığı (JAA-JZZ + üçlü rakam)", (3,), "m.34/3-e"),
    "sahil_guvenlik": ("Sahil Güvenlik Komutanlığı (SGH + üçlü rakam)", (3,), "m.34/3-f"),
}

_AYRAC = re.compile(r"[\s.\-\u2010-\u2015\u2212_/]+")
_KALIP = re.compile(r"([0-9]{1,2})([A-Z]+)([0-9]+)")
_TR = re.compile(r"TR(?=[0-9])")


@dataclass(frozen=True)
class Plaka:
    """Ayrıştırılmış, geçerli bir plaka."""
    il_kodu: str
    harfler: str
    rakamlar: str

    @property
    def il(self) -> str:
        return ILLER[self.il_kodu]

    @property
    def duzen(self) -> str:
        """Yönetmelikteki düzenin adı, ör. "üçlü harf üçlü rakam"."""
        return DUZENLER[(len(self.harfler), len(self.rakamlar))]

    @property
    def ozel(self) -> str | None:
        """Ayrılmış seri anahtarı ("diplomatik", "jandarma" ...) ya da None."""
        return _ozel(self.harfler, len(self.rakamlar))

    @property
    def ozel_aciklama(self) -> str | None:
        o = self.ozel
        return OZEL_SERILER[o][0] if o else None

    def bicimle(self) -> str:
        """"34 ABC 123"."""
        return f"{self.il_kodu} {self.harfler} {self.rakamlar}"

    def normalize(self) -> str:
        """"34ABC123" (boşluksuz, büyük harf)."""
        return f"{self.il_kodu}{self.harfler}{self.rakamlar}"

    def __str__(self) -> str:
        return self.bicimle()


def _ozel(harfler: str, rakam_sayisi: int) -> str | None:
    aday = None
    if harfler in ("CD", "CM"):
        aday = "diplomatik"
    elif harfler in ("CC", "CG"):
        aday = "konsolosluk"
    elif len(harfler) == 2 and harfler[0] == "M":
        aday = "yabanci"
    elif harfler == "T":
        aday = "gecici_prototip"
    elif harfler == "G":
        aday = "gecici"
    elif harfler == "GMR":
        aday = "gecici_gumruk"
    elif len(harfler) == 3 and harfler[0] == "J":
        aday = "jandarma"
    elif harfler == "SGH":
        aday = "sahil_guvenlik"
    if aday is None:
        return None
    izinli = OZEL_SERILER[aday][1]
    return aday if izinli is None or rakam_sayisi in izinli else None


def plaka_ayristir(plaka: str) -> Plaka | None:
    """Plakayı ayrıştırır; biçim kurallarına uymuyorsa None döner.

    Boşluk, nokta, tire gibi ayraçlar ve baştaki "TR" rumuzu yok sayılır, küçük harfler büyütülür.
    """
    t = _AYRAC.sub("", str(plaka)).upper()
    if len(t) > 2 and _TR.match(t):
        t = t[2:]
    m = _KALIP.fullmatch(t)
    if not m:
        return None
    il, harfler, rakamlar = m.groups()
    il = il.zfill(2)
    if il not in ILLER:
        return None
    if any(h not in HARFLER for h in harfler):
        return None
    if (len(harfler), len(rakamlar)) not in DUZENLER:
        return None
    return Plaka(il, harfler, rakamlar)


def plaka_gecerli(plaka: str) -> bool:
    """Plaka biçim olarak geçerli mi? Plakanın gerçekten kayıtlı olduğunu göstermez."""
    return plaka_ayristir(plaka) is not None


def plaka_bicimle(plaka: str) -> str | None:
    """"34abc123" -> "34 ABC 123". Geçersizse None."""
    p = plaka_ayristir(plaka)
    return p.bicimle() if p else None


def plaka_normalize(plaka: str) -> str | None:
    """"34 abc-123" -> "34ABC123". Geçersizse None. Veritabanında tek biçimde saklamak için."""
    p = plaka_ayristir(plaka)
    return p.normalize() if p else None


def plaka_ili(plaka: str) -> str | None:
    """Plakadaki il kodunun ili, ör. "34 ABC 123" -> "İstanbul". Geçersizse None."""
    p = plaka_ayristir(plaka)
    return p.il if p else None


def il_bul(kod: str | int) -> str | None:
    """İl kodundan il adı: 6, "6", "06" -> "Ankara". Geçersiz kodda None."""
    k = str(kod).strip()
    if not re.fullmatch(r"[0-9]{1,2}", k):
        return None
    return ILLER.get(k.zfill(2))


def ozel_seri(plaka: str) -> str | None:
    """Plaka, yönetmelikte belirli araçlara ayrılmış bir seride mi? Seri anahtarı ya da None."""
    p = plaka_ayristir(plaka)
    return p.ozel if p else None
