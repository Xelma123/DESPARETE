"""Deneyin çözünürlüğü: n tohumlu bir hücrenin ayırt edebileceği en küçük fark.

Üretici:
    PYTHONIOENCODING=utf-8 python -u kalibrasyon/cozunurluk.py
    PYTHONIOENCODING=utf-8 python -u kalibrasyon/cozunurluk.py --tohum 40

Duyarlılık taraması bir parametreye "duyarsız" demeden önce iki koşula bakar:
etki kendi hata payından küçük olmalı ve deneyin görebileceği en küçük farktan
da küçük olmalı. İkinci koşul olmadan büyük ama tohumlar arasında değişken
etkiler duyarsız sayılırdı (`irtifa_maks_m`, PDR'de iki yönde 8 puan).

    R = 2 · SD_tohum / √n

R bir önemlilik eşiği değil, görünürlük eşiğidir: altındaki bir etki gerçek
olabilir ama bu deneyle ayırt edilemez.

Varsayılan 30 tohum K-107'nin sayısını yeniden üretir; ana deneyin 40 tohumu
için `--tohum 40` kullanılır (K-113).
"""

from __future__ import annotations

import statistics as ist
import sys
from multiprocessing import Pool
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
if str(KOK) not in sys.path:
    sys.path.insert(0, str(KOK))

from kalibrasyon import dunya_secimi as DS  # noqa: E402  (K-183)
from kalibrasyon.duyarlilik import HUCRE_EKLERI, R_ESLESTIRILMIS, _is  # noqa: E402

TOHUMLAR = tuple(range(1000, 1030))
SENARYO = "statik-surekli"
# `--hucre birincil`: eski çekirdek hücre referans dünyada tabana yapışıktır
# (K-206); R ve taramalar birincil hücrede ölçülür
# (`duyarlilik.py::HUCRE_EKLERI` ile aynı tanım).
EK: dict = {}


def main(isci: int = 8) -> None:
    print("=" * 78)
    print(f"DENEYIN COZUNURLUGU — {SENARYO} · {len(TOHUMLAR)} tohum")
    print("=" * 78)
    aletler = ("en_guvenilir_kahin", "en_kisa_yol_kahin")
    gorevler = [(SENARYO, t, a, dict(EK)) for a in aletler for t in TOHUMLAR]
    with Pool(isci) as havuz:
        ham = havuz.map(_is, gorevler, chunksize=1)
    n = len(TOHUMLAR)
    pdr = {}
    for (_, t, a, _e), (s, h) in zip(gorevler, ham):
        if h is None:
            pdr[(a, t)] = s[0]
    print()
    print(f"  {'cikti':>14} {'ortalama':>10} {'SD_tohum':>10} "
          f"{'R = 2 SD/sqrt(n)':>19}   (n = {n})")
    sonuc = {}
    for ad, alet in (("pdr_etx", aletler[0]), ("pdr_atlama", aletler[1])):
        v = [pdr[(alet, t)] for t in TOHUMLAR if (alet, t) in pdr]
        sd = ist.stdev(v)
        r = 2.0 * sd / len(v) ** 0.5
        sonuc[ad] = r
        print(f"  {ad:>14} {ist.mean(v):>10.4f} {sd:>10.4f} {r:>19.4f}")
    fark = [pdr[(aletler[0], t)] - pdr[(aletler[1], t)]
            for t in TOHUMLAR if (aletler[0], t) in pdr and
            (aletler[1], t) in pdr]
    sd = ist.stdev(fark)
    r = 2.0 * sd / len(fark) ** 0.5
    sonuc["olcut_bedeli"] = r
    print(f"  {'olcut_bedeli':>14} {ist.mean(fark):>10.4f} {sd:>10.4f} "
          f"{r:>19.4f}")
    print()
    print("  `olcut_bedeli` ESLESTIRILMIS oldugu icin cok daha keskin:")
    print("     iki kahin ayni tohumda ayni dunyayi gorur, tohumlar arasi")
    print("     varyans ortak-mod olarak duser. Deneyin asil ayirt edici")
    print("     ekseni de budur.")
    print()
    # Karar eşiği eşleştirilmiş çözünürlüktür: birincil test eşleştirilmiştir
    # (`06` §7) ve duyarlılık aleti de tohum başına fark ölçer
    # (`duyarlilik.py::_esli_fark`). `duyarlilik.py` kararını `R_ESLESTIRILMIS`
    # sabitine göre verir; sabit bu ölçümden ayrışırsa burada görünür (K-132).
    olculen = sonuc["olcut_bedeli"]
    sapma = abs(olculen - R_ESLESTIRILMIS)
    print(f"  {'saklanan R':>14} {R_ESLESTIRILMIS:>10.4f}  "
          f"(`duyarlilik.py::R_ESLESTIRILMIS`)")
    if sapma > 0.0005:
        print(f"  BAYAT SABIT: olculen {olculen:.4f} ile saklanan "
              f"{R_ESLESTIRILMIS:.4f} ayrismis (sapma {sapma:.4f}).")
        print("     `duyarlilik.py::R_ESLESTIRILMIS` guncellenmeli ve")
        print("     koken defterindeki `DUYARSIZ` aklamalari YENIDEN")
        print("     denetlenmeli — esik degisince siniflandirma degisebilir.")
    else:
        print(f"  saklanan sabit TAZE (sapma {sapma:.4f} <= 0,0005)")
    print()
    print(f"  KULLANILACAK ESIK R = {olculen:.4f} "
          f"(ESLESTIRILMIS — KISA PENCERE kesiti; ana deneyin penceresi icin Faz 6, denetim D-03)")
    print(f"     Tek kol cozunurlukleri karsilastirma icin: "
          f"pdr_etx {sonuc['pdr_etx']:.4f} · "
          f"pdr_atlama {sonuc['pdr_atlama']:.4f}")
    print("     Bir parametre, ETKISI R'DEN KUCUK **ve** kendi hata payi")
    print("     icindeyse `DUYARSIZ` olur. Ikisinden biri yetmez.")
    print()
    print("  BU SAYI BUGUNUN EN IYI ESLESTIRILMIS KESTIRIMIDIR, nihai")
    print("     degil: burada olculen kontrast IKI KAHIN arasindadir. Ana")
    print("     deneyin kontrasti PROTOKOL KOLLARI arasinda olacak ve onun")
    print("     gurultusu Asama 2'de taban protokollerle olculecek")
    print("     (`06` §7 guc analizi).")


if __name__ == "__main__":
    # Ölçüm gövdesi (`duyarlilik._kos`) dünyayı seçimden kurar; seçim havuz
    # işçilerine ortam değişkeniyle geçer.
    DS.secimi_oku()
    print(f"  DUNYA: {DS.secili()}")
    # `--tohum N`: çözünürlüğü N tohumla ölçer; ilk tohum aynı kalır.
    if "--hucre" in sys.argv:
        _h = sys.argv[sys.argv.index("--hucre") + 1]
        if _h != "birincil":
            raise SystemExit(f"bilinmeyen hucre: {_h!r} (yalniz `birincil`)")
        SENARYO = "formasyon-surekli"
        EK = dict(HUCRE_EKLERI["birincil"])
        print(f"  HUCRE: {SENARYO} · {EK}")
    if "--tohum" in sys.argv:
        _n = int(sys.argv[sys.argv.index("--tohum") + 1])
        TOHUMLAR = tuple(range(TOHUMLAR[0], TOHUMLAR[0] + _n))
    main()
