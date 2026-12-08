import itertools

import pytest

from tr_plaka import (
    DUZENLER, HARFLER, ILLER, il_bul, ozel_seri, plaka_ayristir, plaka_bicimle, plaka_gecerli,
    plaka_ili, plaka_normalize,
)
from tr_plaka.__main__ import main

# Tescil Yönetmeliği m.34/1'deki altı düzen
GECERLI_DUZENLER = ["34 AB 123", "34 A 1234", "34 ABC 12", "34 AB 1234", "34 A 12345", "34 ABC 123"]


@pytest.mark.parametrize("plaka", GECERLI_DUZENLER)
def test_alti_duzen_gecerli(plaka):
    assert plaka_gecerli(plaka)


@pytest.mark.parametrize("plaka", [
    "34 A 12",       # 1 harf + 2 rakam
    "34 A 123",      # 1 harf + 3 rakam
    "34 A 123456",   # 1 harf + 6 rakam
    "34 AB 12",      # 2 harf + 2 rakam
    "34 AB 12345",   # 2 harf + 5 rakam
    "34 ABC 1",      # 3 harf + 1 rakam
    "34 ABC 1234",   # 3 harf + 4 rakam
    "34 ABCD 12",    # 4 harf
    "34 ABCD 123",
    "34 1234",       # harf yok
    "34 ABC",        # rakam yok
    "ABC 123",       # il kodu yok
])
def test_duzen_disi_gecersiz(plaka):
    assert not plaka_gecerli(plaka)


def test_duzenler_tablosu_yonetmelikle_ayni():
    assert set(DUZENLER) == {(2, 3), (1, 4), (3, 2), (2, 4), (1, 5), (3, 3)}


@pytest.mark.parametrize("kod", ["00", "82", "99"])
def test_il_kodu_01_81_disinda(kod):
    assert not plaka_gecerli(f"{kod} AB 123")
    assert il_bul(kod) is None


def test_tum_il_kodlari():
    assert len(ILLER) == 81
    assert list(ILLER) == [f"{i:02d}" for i in range(1, 82)]
    for i in range(1, 82):
        assert plaka_gecerli(f"{i:02d} AB 123")
    assert ILLER["01"] == "Adana" and ILLER["34"] == "İstanbul" and ILLER["81"] == "Düzce"


def test_tek_haneli_il_kodu_sifirla_tamamlanir():
    assert plaka_bicimle("6 A 1234") == "06 A 1234"
    assert plaka_ili("1ABC12") == "Adana"


def test_iller_turkce_karakterli():
    assert il_bul("17") == "Çanakkale"
    assert il_bul(63) == "Şanlıurfa"
    assert il_bul("76") == "Iğdır"
    assert il_bul(" 35 ") == "İzmir"
    assert il_bul("abc") is None
    assert il_bul("006") is None


def test_kullanilmayan_harfler():
    assert len(HARFLER) == 23
    for h in "ÇĞİÖŞÜQWXçğöşüqwx":
        assert not plaka_gecerli(f"34 {h} 1234"), h
        assert not plaka_gecerli(f"34 A{h} 123"), h
        assert not plaka_gecerli(f"34 A{h}B 123"), h
    for h in HARFLER:
        assert plaka_gecerli(f"34 {h} 1234"), h
    # küçük ı, I'nin Türkçe küçük harfidir; I olarak kabul edilir
    assert plaka_bicimle("34 ı 1234") == "34 I 1234"


@pytest.mark.parametrize("girdi,beklenen", [
    ("34abc123", "34 ABC 123"),
    ("34 abc 123", "34 ABC 123"),
    ("34-abc-123", "34 ABC 123"),
    ("34.ABC.123", "34 ABC 123"),
    ("  34ABC123  ", "34 ABC 123"),
    ("34\u00a0ABC\u00a0123", "34 ABC 123"),
    ("34–ABC–123", "34 ABC 123"),
    ("TR 34 ABC 123", "34 ABC 123"),
    ("tr34abc123", "34 ABC 123"),
    ("34ıa1234", "34 IA 1234"),   # ı -> I (plakada noktasız I kullanılır)
    ("34ia1234", "34 IA 1234"),
])
def test_bicimleme(girdi, beklenen):
    assert plaka_bicimle(girdi) == beklenen


def test_ortadaki_tr_silinmez():
    # TR harf grubu olabilir; sadece baştaki rumuz atılır
    assert plaka_bicimle("06TR1234") == "06 TR 1234"


def test_normalize():
    assert plaka_normalize("34 abc-123") == "34ABC123"
    assert plaka_normalize("bozuk") is None
    assert plaka_bicimle("bozuk") is None


def test_ayristir_alanlari():
    p = plaka_ayristir("35 b 12345")
    assert (p.il_kodu, p.harfler, p.rakamlar) == ("35", "B", "12345")
    assert p.il == "İzmir"
    assert p.duzen == "tekli harf beşli rakam"
    assert str(p) == "35 B 12345"
    assert plaka_ayristir("") is None


@pytest.mark.parametrize("plaka,seri", [
    ("06 CD 123", "diplomatik"),
    ("06 CM 1234", "diplomatik"),
    ("34 CC 123", "konsolosluk"),
    ("34 CG 1234", "konsolosluk"),
    ("07 MA 123", "yabanci"),
    ("07 MZ 1234", "yabanci"),
    ("07 MB 123", "yabanci"),
    ("35 T 12345", "gecici_prototip"),
    ("35 G 12345", "gecici"),
    ("16 GMR 123", "gecici_gumruk"),
    ("34 JAA 123", "jandarma"),
    ("34 JZZ 123", "jandarma"),
    ("34 JKA 123", "jandarma"),
    ("55 SGH 123", "sahil_guvenlik"),
])
def test_ozel_seriler(plaka, seri):
    assert ozel_seri(plaka) == seri
    assert plaka_ayristir(plaka).ozel_aciklama


@pytest.mark.parametrize("plaka", [
    "06 A 1234",     # A: resmi araçlara ayrılmış ama sivillerde de kullanılır
    "06 AA 123",
    "06 AAA 123",
    "35 T 1234",     # taksi olabilir
    "35 G 1234",     # eski geçici; güncel metin beşli rakam
    "16 GMR 12",     # gümrük: üçlü rakam
    "34 JAA 12",     # jandarma: üçlü rakam
    "34 JA 123",     # iki harf
    "55 SGH 12",
    "34 ABC 123",
    "34 CE 123",     # CC/CD/CG/CM dışı
])
def test_ozel_olmayanlar(plaka):
    assert plaka_gecerli(plaka)
    assert ozel_seri(plaka) is None


def test_gecersiz_plakada_ozel_none():
    assert ozel_seri("99 CD 123") is None


def test_tum_kombinasyonlar_tutarli():
    # harf ve rakam uzunluklarına göre geçerlilik, düzen tablosuyla birebir aynı olmalı
    for hs, rs in itertools.product(range(0, 5), range(0, 7)):
        plaka = "34" + "A" * hs + "1" * rs
        assert plaka_gecerli(plaka) == ((hs, rs) in DUZENLER), plaka


def test_cli(capsys):
    assert main(["34abc123", "06 CD 123"]) == 0
    cikti = capsys.readouterr().out
    assert "34 ABC 123: geçerli (İstanbul, üçlü harf üçlü rakam)" in cikti
    assert "Diplomatik" in cikti
    assert main(["34abc123", "xx"]) == 1
    assert "xx: GEÇERSİZ" in capsys.readouterr().out


def test_cli_json_ve_iller(capsys):
    import json
    assert main(["--json", "34abc123", "yok"]) == 1
    veri = json.loads(capsys.readouterr().out)
    assert veri[0]["plaka"] == "34 ABC 123" and veri[0]["il"] == "İstanbul"
    assert veri[1] == {"girdi": "yok", "gecerli": False}
    assert main(["--iller"]) == 0
    satirlar = capsys.readouterr().out.splitlines()
    assert len(satirlar) == 81 and satirlar[0] == "01  Adana" and satirlar[-1] == "81  Düzce"


def test_cli_argumansiz():
    assert main([]) == 2
