"""Faz 5.7 · duman — regresyonun DESPARETE 6 için eklenen iki vakası tek başına
koşar mı ve satırları geçerli mi (yalnız aletin yolu; taban üretmez, diske
satır yazmaz).

    cd <depo kökü> && PYTHONIOENCODING=utf-8 py -3.11 -u <bu klasör>/duman_regresyon.py
"""

from __future__ import annotations

import sys
import time
from multiprocessing import Pool
from pathlib import Path

KOK = Path.cwd()
for _yol in (KOK, KOK / "tests2"):
    if str(_yol) not in sys.path:
        sys.path.insert(0, str(_yol))

YENI = ("u-birincil-desparete6", "u-bagimsiz-surekli-desparete6-dugum_kaybi")


def _is(vaka):
    from kalibrasyon.regresyon_satirlari import _kos
    t0 = time.perf_counter()
    satir = _kos(vaka)
    k = satir["korunum"]
    return (vaka[0], round(time.perf_counter() - t0, 1), k["korunum_tamam"],
            k["mutabakat_tamam"], k["gecerli"], satir["metrikler"].get("pdr"))


def main() -> int:
    from kalibrasyon.regresyon_satirlari import vakalar
    secilen = [v for v in vakalar() if v[0] in YENI]
    if len(secilen) != len(YENI):
        raise SystemExit(f"vaka bulunamadi: {secilen}")
    with Pool(len(secilen)) as havuz:
        sonuc = havuz.map(_is, secilen, chunksize=1)
    hepsi = True
    for kimlik, sure, kor, mut, gec, pdr in sonuc:
        print(f"  {kimlik:<46} {sure:>7.1f} s  korunum {kor}  mutabakat {mut}"
              f"  gecerli {gec}  pdr {pdr}")
        hepsi &= bool(gec)
    print(f"  DUMAN (regresyon): {'TEMIZ' if hepsi else 'SORUN'}")
    return 0 if hepsi else 1


if __name__ == "__main__":
    raise SystemExit(main())
