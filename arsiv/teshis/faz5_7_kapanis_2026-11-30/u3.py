"""Faz 5.7 · U3 — karıştırma ve hareket yokken kontrol yükü süreyle nasıl büyüyor.

Dondurulmuş kopyanın kökünden koşulur (kuyruk `kosu.sh`):

    cd <kopya> && PYTHONIOENCODING=utf-8 py -3.11 -u <bu klasör>/u3.py > <bu klasör>/U3.txt

Koşu `kalibrasyon/aodv_uygunluk.py::_u3_is`in kendisidir: küçük test dünyası,
`statik-yok`, tohum 1000, 60 s ve 120 s; protokolün kendi kontrol çerçeveleri
(`kontrol_duzlemi.bicim.tum`). O aletin `u3` kipi `PROTOKOLLER` sözlüğünün
hepsini (bugün ~20 ad, ~40 süreç) koştuğu için burada yalnız bugünkü dört
protokol koşulur: DESPARETE 6'nın tam sürümü ve üç rakip. DESPARETE 6 kendi
deseninde (yere toplama), rakipler aletin varsayılan deseninde koşar
(`_u3_is` → `_desen`). Oran = 120 s'nin çerçeve sayısı / 60 s'ninki.
Ölçüt ve öngörüler `beklenti.md` §2; kayıt `U3.json`.
"""

from __future__ import annotations

import json
import sys
from multiprocessing import Pool
from pathlib import Path

D = Path(__file__).resolve().parent
KOK = Path.cwd()
if not (KOK / "kalibrasyon" / "aodv_uygunluk.py").exists():
    raise SystemExit(f"kopyanın kökünden koşulur; burada alet yok: {KOK}")
for _yol in (KOK, KOK / "tests2"):
    if str(_yol) not in sys.path:
        sys.path.insert(0, str(_yol))

PROTOKOLLER: tuple[str, ...] = ("desparete6", "olsrv2", "babel", "aodv")
SURELER_S: tuple[float, float] = (60.0, 120.0)
OLCUT: float = 2.0          # yalnız DESPARETE 6 için bağlayıcı (§2)


def main() -> int:
    from kalibrasyon.aodv_uygunluk import _u3_is

    gorevler = [(p, b) for p in PROTOKOLLER for b in SURELER_S]
    with Pool(len(gorevler)) as havuz:
        sonuc = havuz.map(_u3_is, gorevler, chunksize=1)
    tablo = {(p, b): (c, pdr) for p, b, c, pdr, _t in sonuc}
    kisa, uzun = SURELER_S
    print("=" * 78)
    print("U3 - KONTROL YUKU SUREYLE NASIL BUYUYOR  (kucuk dunya, statik-yok, 1000)")
    print(f"  kok {KOK}")
    print("=" * 78)
    kayit = []
    for p in PROTOKOLLER:
        for b in SURELER_S:
            c, pdr = tablo[(p, b)]
            print(f"  {p:<11}{b:>6.0f} s  pdr {pdr:.4f}  {c}")
        n_kisa = sum(tablo[(p, kisa)][0].values())
        n_uzun = sum(tablo[(p, uzun)][0].values())
        oran = n_uzun / n_kisa if n_kisa else float("nan")
        print(f"  -> {p} oran ({uzun:.0f}/{kisa:.0f} s): {oran:.3f}")
        print()
        kayit.append({"protokol": p, "cerceve_60": n_kisa,
                      "cerceve_120": n_uzun, "oran": oran,
                      "bicim_60": tablo[(p, kisa)][0],
                      "bicim_120": tablo[(p, uzun)][0],
                      "pdr_60": tablo[(p, kisa)][1],
                      "pdr_120": tablo[(p, uzun)][1]})
    d6 = next(k for k in kayit if k["protokol"] == "desparete6")
    gecti = d6["oran"] <= OLCUT
    print(f"  U3 (DESPARETE 6, oran <= {OLCUT:.2f}): "
          f"{'GECTI' if gecti else 'KALDI'}  ({d6['oran']:.3f})")
    (D / "U3.json").write_text(json.dumps(kayit, ensure_ascii=False, indent=1),
                               encoding="utf-8")
    return 0 if gecti else 1


if __name__ == "__main__":
    raise SystemExit(main())
