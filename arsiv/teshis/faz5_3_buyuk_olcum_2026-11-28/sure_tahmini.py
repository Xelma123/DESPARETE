"""Faz 5-3 · büyük ölçüm · adımların ve partilerin süre tahmini (duman notu).

    PYTHONIOENCODING=utf-8 py -3.11 arsiv/teshis/faz5_3_buyuk_olcum_2026-11-28/sure_tahmini.py

Bir adım 8 tohumu 8 işçide bir dalgada koşar; süresi en uzun tohumunkidir.
Tahmin:
- Babel ve kâhin: teşhis (c)'nin tam koşularında (8 tohum, 8 işçi) aynı
  hücredeki en uzun koşu (`../faz5_2_rakip_cizgisi_2026-11-15/kayit_*.json`,
  `sure_s`). Cephe teşhis (c)'de yoktu: birincilinki, dumandaki kısa koşuların
  oranıyla (cephe / birincil) ölçeklenir.
- Yeni sürümün kolları: aynı hücrede Babel'in tahmini × (kolun kısa koşusu /
  Babel'in kısa koşusu), dumanın kayıtlarından (`duman/kayit_*.json`).
"""
import json
import sys
from pathlib import Path

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D))
import sonuc_hesap as S  # noqa: E402

C = D.parent / "faz5_2_rakip_cizgisi_2026-11-15"


def tam_sure(hucre: str, kol: str) -> float:
    """Teşhis (c)'de hücrede kolun en uzun tam koşusu, saat."""
    dosya = {"ikiz": "kayit_ikiz.json", "birincil": "kayit_birincil.json",
             "dayaniklilik": "kayit_dayaniklilik.json"}[hucre]
    p = {"babel": "babel", "kahin": "en_guvenilir_kahin"}[kol]
    rs = [r for r in json.loads((C / dosya).read_text(encoding="utf-8"))["sonuc"]
          if r["protokol"].split("@")[0] == p]
    assert len(rs) == 8, (hucre, kol, len(rs))
    return max(r["sure_s"] for r in rs) / 3600


def main() -> None:
    kayit, kisa = S.oku(D / "duman")
    assert kisa
    k = {(h, kol): r["sure_s"] for h in S.HUCRE for kol in S.HUCRE_KOLLARI[h]
         for r in kayit[h][kol].values()}
    tahmin = {}
    for h in S.HUCRE:
        for kol in ("babel", "kahin"):
            if h == "cephe":
                tahmin[(h, kol)] = (tam_sure("birincil", kol)
                                    * k[(h, kol)] / k[("birincil", kol)])
            else:
                tahmin[(h, kol)] = tam_sure(h, kol)
        for kol in S.HUCRE_KOLLARI[h]:
            if kol not in ("babel", "kahin"):
                tahmin[(h, kol)] = (tahmin[(h, "babel")]
                                    * k[(h, kol)] / k[(h, "babel")])
    print("adım (kol_hücre)            kısa koşu   tahmin")
    for h in S.HUCRE:
        for kol in S.HUCRE_KOLLARI[h]:
            print(f"  {kol + '_' + h:<26}{k[(h, kol)]:>8.0f} s{tahmin[(h, kol)]:>7.2f} sa")
    partiler = {
        "parti1": [("birincil", "babel"), ("birincil", "tam"),
                   ("birincil", "katmansiz"), ("birincil", "kahin")],
        "parti2": [("birincil", "bitsiz"), ("birincil", "gondericisiz"),
                   ("birincil", "haricsiz")],
        "parti3": [("ikiz", k_) for k_ in ("tam", "katmansiz", "bitsiz",
                                          "gondericisiz", "haricsiz")],
        "parti4": [("ikiz", "babel"), ("ikiz", "kahin"),
                   ("dayaniklilik", "tam"), ("dayaniklilik", "babel"),
                   ("dayaniklilik", "kahin")],
        "parti5": [("cephe", "tam"), ("cephe", "babel"), ("cephe", "kahin")],
    }
    adimlar = [a for p in partiler.values() for a in p]
    assert sorted(adimlar) == sorted(tahmin), "partiler 20 adımı tam bir kez kapsamalı"
    for ad, p in partiler.items():
        print(f"  {ad}: {len(p)} adım · {sum(tahmin[a] for a in p):.1f} sa")
    print(f"  toplam {sum(tahmin.values()):.1f} sa")


if __name__ == "__main__":
    main()
