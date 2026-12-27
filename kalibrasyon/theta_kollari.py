"""Mobilite kolu başına rota ömrü ve Θ (`v2/07` §03.3, §18 Y7; `v2/04` K-101,
K-122).

Üretici:
    PYTHONIOENCODING=utf-8 python -u kalibrasyon/theta_kollari.py

Ölçüm gövdesi `bag_kumesi.py::_is_theta_hiz`tir; burada yalnız senaryo değişir.
Bağ tanımı yavaş SINR ≥ eşiktir (`kopma_fiziksel` ile aynı). Her çiftin ilk
ömrü atılır (soldan kesme), sağdan sansür Kaplan-Meier ile düzeltilir.

    Θ_OLSR = τ / 15 s   OLSR `TOP_HOLD_TIME` (topoloji bilgisinin ömrü)
    Θ_AODV = τ /  3 s   AODV `ACTIVE_ROUTE_TIMEOUT` (rotanın ömrü)

`07` §03.3 ikisinin de raporlanmasını ister; bir kol birinin zarfının dışında,
ötekinin içinde olabilir. Statik kolda hiçbir rota kopmadığı için Θ tanımsızdır
ve tabloda `None` durur.
"""

from __future__ import annotations

import statistics as ist
import sys
from multiprocessing import Pool
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
if str(KOK) not in sys.path:
    sys.path.insert(0, str(KOK))

from kalibrasyon.bag_kumesi import _is_theta_hiz, _km_ortalama  # noqa: E402
from kalibrasyon.calkanti import (ADIM_S, BITIS_S, CIFT_SAYISI,  # noqa: E402
                                  OLSR_TOP_HOLD_S, TOHUMLAR)
from sim2.yapilandirma.konfig import Konfig  # noqa: E402
from kalibrasyon import dunya_secimi as DS  # noqa: E402  (K-183)
from sim2.yapilandirma.senaryolar import MOBILITE_KOLLARI  # noqa: E402

# AODV `ACTIVE_ROUTE_TIMEOUT` = 3 000 ms (RFC 3561 §10; `02` §R1).
AODV_ACTIVE_ROUTE_S: float = 3.0


def kol_olcumu(isci: int = 6) -> dict[str, dict[str, float | None]]:
    """Her mobilite kolunda rota ömrü; Θ iki paydayla birlikte."""
    k0 = DS.konfig(kol="theta_kollari")
    tohumlar = list(TOHUMLAR)
    kollar = [f"{m}-yok" for m in MOBILITE_KOLLARI]
    print("Θ KOLLARI — mobilite kolu basina rota omru (Y7 · C4)")
    print(f"  bag tanimi: YAVAS SINR >= {k0.sinr_esigi_db:.0f} dB · "
          f"{len(tohumlar)} tohum · adim {ADIM_S:.1f} s · bitis {BITIS_S:.0f} s "
          f"· {CIFT_SAYISI} cift")
    print(f"  hizlar {k0.gm_hiz_min_ms}-{k0.gm_hiz_maks_ms} m/s (varsayilan) · "
          f"paydalar OLSR {OLSR_TOP_HOLD_S:.0f} s · AODV "
          f"{AODV_ACTIVE_ROUTE_S:.0f} s")
    print()

    gorevler = [(t, k0.gm_hiz_min_ms, k0.gm_hiz_maks_ms, ADIM_S, BITIS_S,
                 CIFT_SAYISI, kol) for kol in kollar for t in tohumlar]
    with Pool(isci) as havuz:
        ham = havuz.map(_is_theta_hiz, gorevler, chunksize=1)
    hata = next((h for _s, h in ham if h is not None), None)
    if hata:
        print(f"  gorev PATLADI: {hata[:200]}")
        return {}

    print(f"  {'kol':>11} {'atlama':>7} {'omur':>6} {'kopmayan':>9} "
          f"{'tau_ham':>8} {'tau_KM':>8} {'sansur':>7} {'Θ_OLSR':>8} "
          f"{'Θ_AODV':>8}")
    tablo: dict[str, dict[str, float | None]] = {}
    for ki, kol in enumerate(kollar):
        sureler, sansur, atlama = [], [], []
        cift = kopan = 0
        for si in range(len(tohumlar)):
            s, _h = ham[ki * len(tohumlar) + si]
            sureler += s["sure"]
            sansur += s["sansur"]
            atlama += s["atlama"]
            cift += s["cift"]
            kopan += s["kopan_cift"]
        kopmayan = 1.0 - kopan / cift
        mobilite = kol.split("-")[0]
        if not sureler:
            print(f"  {mobilite:>11} {ist.mean(atlama) if atlama else 0:>7.2f} "
                  f"{0:>6} {kopmayan:>8.1%}        —        —       —"
                  f"        —        —   (hic kopma yok)")
            tablo[mobilite] = {"tau_km_s": None, "theta_olsr": None,
                               "theta_aodv": None, "kopmayan": kopmayan}
            continue
        tau_km = _km_ortalama(sureler, sansur)
        t_olsr = tau_km / OLSR_TOP_HOLD_S
        t_aodv = tau_km / AODV_ACTIVE_ROUTE_S
        print(f"  {mobilite:>11} {ist.mean(atlama):>7.2f} {len(sureler):>6} "
              f"{kopmayan:>8.1%} {ist.mean(sureler):>8.1f} {tau_km:>8.1f} "
              f"{sum(sansur) / len(sansur):>6.1%} {t_olsr:>8.2f} "
              f"{t_aodv:>8.2f}")
        tablo[mobilite] = {"tau_km_s": tau_km, "theta_olsr": t_olsr,
                           "theta_aodv": t_aodv, "kopmayan": kopmayan}
    print()
    # Θ ≥ 3 bir kapı değil, beyan edilen eksendir; kodda uygulanmaz. Kestirici
    # aşağı yanlıdır: çoğu çift hiç kopmadığı için ölçüme yalnız eşiğe yakın
    # çiftler girer (`kopmayan` sütunu).
    print("  BEYAN EDILEN EKSEN: Θ_OLSR ≥ 3 (K-101). Altina dusen kol")
    print("     protokolu tasarim zarfinin DISINDA kosturur ve BULGU olarak")
    print("     raporlanir. KODDA UYGULANMIYOR — gerekce: C4 acik (`v2/12`).")
    print("  Θ YALNIZ GOZLENEN OMURLERDEN hesaplanir: her ciftin ILK omru")
    print("     atilir (yasi bilinmiyor) ve kosu sonunda yasayan rota")
    print("     sansurludur. 'kopmayan' sutunu yuksekse olcume yalniz esigin")
    print("     kiyisindaki cifler girmistir ve Θ ASAGI YANLIDIR.")
    print()
    # `senaryolar.MOBILITE_THETA`nın biçimi: üçüncü eleman (`kopmayan`) Θ'nın
    # kolu ne kadar temsil ettiğini gösterir.
    print("  `senaryolar.MOBILITE_THETA` icin:")
    for mobilite, d in tablo.items():
        if d["tau_km_s"] is None:
            print(f'    "{mobilite}": (None, None, {d["kopmayan"]:.3f}),')
        else:
            print(f'    "{mobilite}": ({d["theta_olsr"]:.2f}, '
                  f'{d["theta_aodv"]:.2f}, {d["kopmayan"]:.3f}),')
    return tablo


if __name__ == "__main__":
    DS.secimi_oku()                         # K-183
    print(f"  DUNYA: {DS.secili()}")
    # Windows `spawn` için: havuz bu blok dışında açılmaz.
    kol_olcumu()
