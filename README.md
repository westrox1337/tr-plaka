# tr-plaka

Türkiye taşıt plakalarını doğrular, biçimler, ilini bulur ve yönetmelikte belirli araçlara ayrılmış
serileri (diplomatik, konsolosluk, yabancı, geçici, jandarma, sahil güvenlik) tanır. Bağımlılık yok, Python 3.9+.

**Tarayıcıda dene:** https://westrox1337.github.io/tr-plaka/

```python
from tr_plaka import plaka_gecerli, plaka_bicimle, plaka_normalize, plaka_ili, il_bul, plaka_ayristir, ozel_seri

plaka_gecerli("34abc123")          # True
plaka_bicimle("34abc123")          # '34 ABC 123'
plaka_bicimle("tr 06-cd-123")      # '06 CD 123'   (baştaki TR rumuzu, tire ve küçük harf sorun değil)
plaka_normalize("34 abc 123")      # '34ABC123'    (veritabanında tek biçimde saklamak için)
plaka_ili("35 A 1234")             # 'İzmir'
il_bul(6)                          # 'Ankara'
ozel_seri("06 CD 123")             # 'diplomatik'
ozel_seri("34 ABC 123")            # None

p = plaka_ayristir("34 JAA 123")
p.il_kodu, p.harfler, p.rakamlar   # ('34', 'JAA', '123')
p.duzen                            # 'üçlü harf üçlü rakam'
p.ozel_aciklama                    # 'Jandarma Genel Komutanlığı (JAA-JZZ + üçlü rakam)'
```

## Kurallar

Kaynak: *Araçların Satış, Devir ve Tescil Hizmetlerinin Yürütülmesi Hakkında Yönetmelik*
([mevzuat.gov.tr](https://www.mevzuat.gov.tr/mevzuat?MevzuatNo=24356&MevzuatTur=7&MevzuatTertip=5)).
Karayolları Trafik Yönetmeliği'nin plaka harf ve rakam gruplarını düzenleyen 55. maddesi
4/11/2025 tarihli ve 33067 sayılı Resmî Gazete ile yürürlükten kaldırıldı; kurallar artık bu yönetmelikte.

| | Kural | Dayanak |
|---|---|---|
| İl kodu | 01-81, iki hane (Ek-6) | m.31/1, m.34/1 |
| Düzenler | ikili harf üçlü rakam, tekli harf dörtlü rakam, üçlü harf ikili rakam, ikili harf dörtlü rakam, tekli harf beşli rakam, üçlü harf üçlü rakam | m.34/1 |
| Harfler | 23 harf; Ç Ğ İ Ö Ş Ü ve Q W X kullanılmaz | Wikipedia, "Türkiye taşıt plaka kodu" |
| TR rumuzu | İl kodundan önce gelen ülke işareti; girdide varsa yok sayılır | m.35/2 |

Örnekler: `34 AB 123`, `34 A 1234`, `34 ABC 12`, `34 AB 1234`, `34 A 12345`, `34 ABC 123`.

## Ayrılmış seriler

Yönetmeliğin 34. maddesinin 3. fıkrası bazı harf gruplarını belirli araçlara ayırır. `ozel_seri()` bunları tanır:

| Anahtar | Harf grubu | Kime verilir | Bent |
|---|---|---|---|
| `diplomatik` | CD, CM | Büyükelçilikler, uluslararası kuruluşlar ve diplomatik muafiyeti olan mensupları | b |
| `konsolosluk` | CC, CG | Başkonsolosluklar ve konsüler muafiyeti olan mensupları | b |
| `yabanci` | MA-MZ | Çeşitli nedenlerle Türkiye'de bulunan yabancı kişilerin araçları | c |
| `gecici_prototip` | T + beşli rakam | Geçici trafik belgeli, prototip veya yol testi araçları | ç |
| `gecici` | G + beşli rakam | Diğer geçici trafik belgeli araçlar | ç |
| `gecici_gumruk` | GMR + üçlü rakam | Geçici gümrük plakaları | d |
| `jandarma` | JAA-JZZ + üçlü rakam | Jandarma Genel Komutanlığı | e |
| `sahil_guvenlik` | SGH + üçlü rakam | Sahil Güvenlik Komutanlığı | f |

**Dikkat:**
- **A, AA, AAA resmi sayılmaz.** Bent (a) bu harfleri makam ve emniyet araçlarına ayırır, ama aynı harfler
  sivil plakalarda da kullanılır (ör. Ankara merkez `06 A 0001 - 06 A 9999`). Resmi araçları ayıran şey
  plakanın rengi (siyah zemin, beyaz yazı; m.35/1-a), metinden bu anlaşılamaz.
- **T + dört rakam** taksi olabilir (Wikipedia: diğer illerde taksiler `99 T 9999`), bu yüzden geçici sayılmaz.
- **G + dört rakam** eski geçici plakalarda görülür; güncel metin beşli rakam dediği için işaretlenmez.
- Ad, soyad ya da ticari unvan içeren plakalar (m.37) standart düzenin dışındadır, geçersiz sayılır.
- Askerî araçların ve iş makinelerinin tamamen rakamlardan oluşan plakaları kapsam dışıdır.
- Bir serinin ayrılmış olması, o plakalı aracın gerçekten o kuruma ait olduğunu kanıtlamaz. Geçerli olması da
  plakanın kayıtlı olduğunu göstermez; sadece biçimin kurallara uyduğunu gösterir.

## Komut satırı

```
pip install .
tr-plaka 34abc123 "06 cd 123" 99xx1
# 34 ABC 123: geçerli (İstanbul, üçlü harf üçlü rakam)
# 06 CD 123: geçerli (Ankara, ikili harf üçlü rakam) — ayrılmış seri: Diplomatik (büyükelçilikler, uluslararası kuruluşlar ve diplomatik muafiyeti olan mensupları)
# 99xx1: GEÇERSİZ

tr-plaka --json 34 JAA 123     # JSON çıktı
tr-plaka --iller               # 01 Adana ... 81 Düzce
```

Hepsi geçerliyse çıkış kodu 0, değilse 1 (betiklerde kullanılabilir).

## Test

```
pip install pytest
python -m pytest
```

Lisans: MIT
