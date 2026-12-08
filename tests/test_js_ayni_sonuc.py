"""docs/tr-plaka.js (web demosu) Python sürümüyle aynı sonucu vermeli."""
import itertools
import json
import random
import shutil
import subprocess
from pathlib import Path

import pytest

import tr_plaka as tp

JS = Path(__file__).resolve().parent.parent / "docs" / "tr-plaka.js"
KOPRU = """
const api = require(process.argv[1]);
const g = JSON.parse(require("fs").readFileSync(0, "utf8"));
process.stdout.write(JSON.stringify({
  plaka: g.plakalar.map((x) => { const p = api.plakaAyristir(x);
    return p ? [p.ilKodu, p.harfler, p.rakamlar, p.il, p.duzen, p.ozel, p.ozelAciklama, p.bicim, p.normalize] : null; }),
  il: g.kodlar.map((k) => api.ilBul(k)),
}));
"""


def _py(x):
    p = tp.plaka_ayristir(x)
    if p is None:
        return None
    return [p.il_kodu, p.harfler, p.rakamlar, p.il, p.duzen, p.ozel, p.ozel_aciklama, p.bicimle(), p.normalize()]


@pytest.mark.skipif(shutil.which("node") is None, reason="node kurulu değil")
def test_js_python_ile_ayni():
    r = random.Random(7)
    harfler = "ABCÇDEFGĞHIİJKLMNOÖPQRSŞTUÜVWXYZ"
    plakalar = []
    for _ in range(6000):
        il = f"{r.randint(0, 99):0{r.choice([1, 2])}d}"
        h = "".join(r.choice(harfler) for _ in range(r.randint(0, 4)))
        n = "".join(r.choice("0123456789") for _ in range(r.randint(0, 6)))
        ayrac = r.choice(["", " ", "-", ".", "  "])
        onek = r.choice(["", "", "", "TR ", "tr"])
        s = onek + ayrac.join([il, h, n])
        plakalar.append(s.lower() if r.random() < 0.3 else s)
    # ayrılmış seriler sistematik
    for il, h, n in itertools.product(["06", "34"], ["A", "AA", "AAA", "CD", "CM", "CC", "CG", "MA", "MZ", "T", "G",
                                                     "GMR", "JAA", "JZZ", "JAB", "SGH", "JA"],
                                      ["12", "123", "1234", "12345"]):
        plakalar.append(f"{il} {h} {n}")
    plakalar += ["", "abc", "TR34", "34ıa1234", "34–AB–123"]
    kodlar = [str(i) for i in range(-1, 100)] + [f"{i:02d}" for i in range(100)] + ["", "a", " 6 ", "006"]
    js = json.loads(subprocess.run(["node", "-e", KOPRU, str(JS)], input=json.dumps({"plakalar": plakalar, "kodlar": kodlar}),
                                   capture_output=True, text=True, encoding="utf-8", check=True).stdout)
    fark = [(x, _py(x), j) for x, j in zip(plakalar, js["plaka"]) if _py(x) != j]
    assert fark == [], fark[:3]
    assert [tp.il_bul(k) for k in kodlar] == js["il"]
    gecerli = sum(tp.plaka_gecerli(x) for x in plakalar)
    ozel = sum(tp.ozel_seri(x) is not None for x in plakalar)
    assert gecerli > 500 and ozel > 50, (gecerli, ozel)
