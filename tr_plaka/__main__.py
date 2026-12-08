"""Komut satırı:
  tr-plaka <plaka> [<plaka> ...]     doğrula, biçimle, ili ve özel seriyi yaz
  tr-plaka --iller                  il kodlarını listele
  tr-plaka --json <plaka> ...       JSON çıktı
"""
from __future__ import annotations

import argparse
import json
import sys

from tr_plaka import ILLER, OZEL_SERILER, plaka_ayristir


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="tr-plaka", description="Türkiye taşıt plakası doğrular ve biçimler.")
    p.add_argument("plakalar", nargs="*", metavar="plaka")
    p.add_argument("--iller", action="store_true", help="il kodlarını listele")
    p.add_argument("--json", action="store_true", help="sonuçları JSON olarak yaz")
    a = p.parse_args(argv)

    if a.iller:
        if a.json:
            print(json.dumps(ILLER, ensure_ascii=False, indent=2))
        else:
            for kod, il in ILLER.items():
                print(f"{kod}  {il}")
        return 0
    if not a.plakalar:
        p.print_usage(sys.stderr)
        return 2

    hepsi_gecerli = True
    sonuclar = []
    for girdi in a.plakalar:
        plaka = plaka_ayristir(girdi)
        if plaka is None:
            hepsi_gecerli = False
            sonuclar.append({"girdi": girdi, "gecerli": False})
            if not a.json:
                print(f"{girdi}: GEÇERSİZ")
            continue
        ozel = plaka.ozel
        sonuclar.append({
            "girdi": girdi, "gecerli": True, "plaka": plaka.bicimle(), "normalize": plaka.normalize(),
            "il_kodu": plaka.il_kodu, "il": plaka.il, "harfler": plaka.harfler, "rakamlar": plaka.rakamlar,
            "duzen": plaka.duzen, "ozel_seri": ozel,
            "ozel_aciklama": OZEL_SERILER[ozel][0] if ozel else None,
        })
        if not a.json:
            satir = f"{plaka.bicimle()}: geçerli ({plaka.il}, {plaka.duzen})"
            if ozel:
                satir += f" — ayrılmış seri: {OZEL_SERILER[ozel][0]}"
            print(satir)
    if a.json:
        print(json.dumps(sonuclar, ensure_ascii=False, indent=2))
    return 0 if hepsi_gecerli else 1


if __name__ == "__main__":
    sys.exit(main())
