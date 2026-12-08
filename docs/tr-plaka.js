// tr_plaka'nın JavaScript karşılığı (tarayıcı ve Node). Python sürümüyle aynı sonucu verir.
(function (kok) {
  "use strict";
  const ILLER = {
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

  const HARFLER = "ABCDEFGHIJKLMNOPRSTUVYZ";
  const DUZENLER = {
    "2,3": "ikili harf üçlü rakam", "1,4": "tekli harf dörtlü rakam", "3,2": "üçlü harf ikili rakam",
    "2,4": "ikili harf dörtlü rakam", "1,5": "tekli harf beşli rakam", "3,3": "üçlü harf üçlü rakam",
  };

  const OZEL_SERILER = {
  diplomatik: ["Diplomatik (büyükelçilikler, uluslararası kuruluşlar ve diplomatik muafiyeti olan mensupları)", null],
  konsolosluk: ["Konsüler (başkonsolosluklar ve konsüler muafiyeti olan mensupları)", null],
  yabanci: ["Türkiye'de bulunan yabancı kişilerin araçları (MA-MZ)", null],
  gecici_prototip: ["Geçici trafik belgeli, prototip veya yol testi aracı (T + beşli rakam)", [5]],
  gecici: ["Geçici trafik belgeli araç (G + beşli rakam)", [5]],
  gecici_gumruk: ["Geçici gümrük plakası (GMR + üçlü rakam)", [3]],
  jandarma: ["Jandarma Genel Komutanlığı (JAA-JZZ + üçlü rakam)", [3]],
  sahil_guvenlik: ["Sahil Güvenlik Komutanlığı (SGH + üçlü rakam)", [3]],
};

  const AYRAC = /[\s.\-\u2010-\u2015\u2212_/]+/g;

  function ozel(harfler, rakamSayisi) {
    let aday = null;
    if (harfler === "CD" || harfler === "CM") aday = "diplomatik";
    else if (harfler === "CC" || harfler === "CG") aday = "konsolosluk";
    else if (harfler.length === 2 && harfler[0] === "M") aday = "yabanci";
    else if (harfler === "T") aday = "gecici_prototip";
    else if (harfler === "G") aday = "gecici";
    else if (harfler === "GMR") aday = "gecici_gumruk";
    else if (harfler.length === 3 && harfler[0] === "J") aday = "jandarma";
    else if (harfler === "SGH") aday = "sahil_guvenlik";
    if (aday === null) return null;
    const izinli = OZEL_SERILER[aday][1];
    return izinli === null || izinli.includes(rakamSayisi) ? aday : null;
  }

  function plakaAyristir(plaka) {
    let t = String(plaka).replace(AYRAC, "").toUpperCase();
    if (t.length > 2 && /^TR(?=[0-9])/.test(t)) t = t.slice(2);
    const m = /^([0-9]{1,2})([A-Z]+)([0-9]+)$/.exec(t);
    if (!m) return null;
    const ilKodu = m[1].padStart(2, "0"), harfler = m[2], rakamlar = m[3];
    if (!(ilKodu in ILLER)) return null;
    if ([...harfler].some((h) => !HARFLER.includes(h))) return null;
    const duzen = DUZENLER[harfler.length + "," + rakamlar.length];
    if (duzen === undefined) return null;
    const o = ozel(harfler, rakamlar.length);
    return {
      ilKodu, harfler, rakamlar, il: ILLER[ilKodu], duzen, ozel: o,
      ozelAciklama: o ? OZEL_SERILER[o][0] : null,
      bicim: ilKodu + " " + harfler + " " + rakamlar,
      normalize: ilKodu + harfler + rakamlar,
    };
  }

  const plakaGecerli = (s) => plakaAyristir(s) !== null;
  const alan = (s, ad) => { const p = plakaAyristir(s); return p ? p[ad] : null; };
  function ilBul(kod) {
    const k = String(kod).trim();
    if (!/^[0-9]{1,2}$/.test(k)) return null;
    return ILLER[k.padStart(2, "0")] ?? null;
  }

  const api = {
    ILLER, HARFLER, plakaAyristir, plakaGecerli,
    plakaBicimle: (s) => alan(s, "bicim"),
    plakaNormalize: (s) => alan(s, "normalize"),
    plakaIli: (s) => alan(s, "il"),
    ozelSeri: (s) => alan(s, "ozel"),
    ilBul,
  };
  if (typeof module !== "undefined" && module.exports) module.exports = api; else kok.TrPlaka = api;
})(this);
