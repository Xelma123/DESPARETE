"""Faz 6 · "üstün"ün sayısal koşulu — iki kuralın işleyiş özelliği (karar girdisi).

Ön-kaydın güç yöntemi (`v2/06` §0.4.3) aynen, yalnız bir şart eklenerek: her
örneklemde Wilcoxon'un anlamlılığına (p < 0,05/3) ek olarak örneklemin
ortalama farkı eşiği geçmeli.

  kural A : anlamlı ve ortalama fark ≥ δ       (bağlayıcı §0.4.2)
  kural B : anlamlı ve ortalama fark ≥ 0,05    (`v2/18` §1.1'in yazdığı)

Gürültü havuzları K-261'in okumasıyla birebir (`arsiv/teshis/faz6_delta_2026-12-08/oku.py`):
  A: üç taban çiftinin merkezlenmiş farkları (1100–1119, telemetri) +
     DESPARETE − Babel'in YALNIZ yayılımı (1003–1010, bütün trafik; 1200–1207, telemetri)
  B: yalnız üç taban çifti.
DESPARETE'nin ortalama farkı hiçbir yerde kullanılmaz. Simülasyon koşulmaz.

Karar K-264'ün girdisi (9 Aralık 2026); karardan önce hesaplandı.

    PYTHONIOENCODING=utf-8 py -3.11 arsiv/teshis/faz6_ustun_kosulu_2026-12-09/hesap.py > arsiv/teshis/faz6_ustun_kosulu_2026-12-09/hesap.txt
"""
from __future__ import annotations

import json
import sys
from itertools import combinations
from pathlib import Path

import numpy as np

KOK = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(KOK))
from analiz.istatistik import ALFA, delta_esigi, wilcoxon_eslestirilmis  # noqa: E402

D = KOK / "arsiv" / "teshis" / "faz6_delta_2026-12-08"
K259 = KOK / "arsiv" / "teshis" / "faz6_duyarlilik_2026-12-02"
GEL = KOK / "arsiv" / "teshis" / "faz5_3_buyuk_olcum_2026-11-28"
CIZELGE = "15/15"
N, M_AILE, B = 40, 3, 2000
TOHUM = 20261209
HEDEF = 0.05


def _yukle(p: Path) -> dict:
    return json.loads(p.read_text(encoding="utf-8"))


def _oran(r: dict, a: str):
    c = r.get("ikincil", {}).get("cizelge", {}).get(CIZELGE, {}).get(a)
    return None if not c or not c.get("dogan") else c["teslim"] / c["dogan"]


def _ortala(x):
    m = sum(x) / len(x)
    return [v - m for v in x]


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    sonuc = []
    for p in sorted(D.glob("kayit_p*.json")):
        sonuc += _yukle(p)["sonuc"]
    M: dict = {}
    for r in sonuc:
        M.setdefault(r["protokol"], {})[r["tohum"]] = _oran(r, "acik_telemetri")
    T = range(1100, 1120)
    farklar = {f"{x}-{y}": [M[x][t] - M[y][t] for t in T]
               for x, y in combinations(("aodv", "olsrv2", "babel"), 2)}
    delta = delta_esigi(farklar, N)
    taban = [v for d in farklar.values() for v in _ortala(d)]
    gel_t = {r["tohum"]: _oran(r, "acik") for r in _yukle(GEL / "kayit_tam_birincil.json")["sonuc"]}
    gel_b = {r["tohum"]: _oran(r, "acik") for r in _yukle(GEL / "kayit_babel_birincil.json")["sonuc"]}
    k_t = {r["tohum"]: _oran(r, "acik_telemetri") for r in _yukle(K259 / "kayit_ref_tam.json")["sonuc"]}
    k_b = {r["tohum"]: _oran(r, "acik_telemetri") for r in _yukle(K259 / "kayit_ref_babel.json")["sonuc"]}
    d_gel = [gel_t[t] - gel_b[t] for t in sorted(gel_t)]
    d_k = [k_t[t] - k_b[t] for t in sorted(k_t)]
    havuzlar = {"A (ön-kaydın kuralı)": taban + _ortala(d_gel) + _ortala(d_k),
                "B (yalnız taban çiftleri)": taban}
    print(f"δ = {delta:.4f} · n = {N} · ret p < {ALFA}/{M_AILE} · B = {B} · örneklem tohumu {TOHUM}")
    etkiler = [0.0, 0.01, 0.02, round(delta, 4), 0.04, HEDEF, 0.06, 0.07, 0.08]
    for ad, h in havuzlar.items():
        g = np.asarray(h, dtype=float)
        rng = np.random.default_rng(TOHUM)
        print(f"\nhavuz {ad}: {g.size} fark, SD {g.std(ddof=1):.4f}, "
              f"ortalamanın standart hatası (n = 40) {g.std(ddof=1) / N ** 0.5:.4f}")
        print("  gerçek fark   anlamlı   kural A (≥ δ)   kural B (≥ 0,05)")
        for e in etkiler:
            anl = ka = kb = 0
            for _ in range(B):
                d = rng.choice(g, size=N, replace=True) + e
                s = wilcoxon_eslestirilmis(d, np.zeros(N)).p < ALFA / M_AILE
                m = float(d.mean())
                anl += s
                ka += s and m >= delta
                kb += s and m >= HEDEF
            print(f"  {e:11.4f} {anl / B:9.3f} {ka / B:15.3f} {kb / B:18.3f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
