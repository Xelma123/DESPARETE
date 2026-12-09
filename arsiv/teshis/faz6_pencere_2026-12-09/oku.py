"""Faz 6 · pencere üçlüsü (K-263) — okuma (beklenti §4 ve §5).

Soru (`v2/06` §8 koşul 1): DESPARETE − Babel farkı koşunun ve ölçüm
penceresinin uzunluğuna bağlı mı?

  standart pencere : ısınma 50 · ölçüm bitişi 320 · koşu bitişi 350 s
                     (K-259'un referans koşuları, `kayit_ref_*.json`)
  uzun pencere     : ısınma 100 · ölçüm bitişi 620 · koşu bitişi 650 s
                     (bu ölçüm, `kayit_P_*.json`)

Ölçü `PDR_açık` (telemetri), ham listenin sayımından
(`ikincil.cizelge["15/15"]["acik_telemetri"]`). Tohum başına:

  d_std(s) = DESP − Babel, standart pencere
  d_uzun(s) = DESP − Babel, uzun pencere
  D(s)     = d_uzun(s) − d_std(s)

Okuma kuralı (koşudan önce; köken defterinin DUYARSIZ kuralı, eşik δ):
  band   = 2 · SD(D) / √8
  BAĞIMSIZ : |ort D| < δ ve |ort D| ≤ band
  BAĞIMLI  : aksi
  δ = 0,0326 (K-261, K-262). Yön ayrıca işaret testiyle raporlanır
  (`v2/06` §8: yön ve büyüklük).

Geçerlik (beklenti §5): iki uzun pencere kolunda 1200–1207'nin 8'i; hepsi
geçerli ve yön ayrımlı; pencereler gerçekten [100, 620) ve [50, 320); iki
kolun ürettiği paket sayısı tohum başına aynı; kod kimliği K-259'unkiyle aynı.

    py -3.11 -I arsiv/teshis/faz6_pencere_2026-12-09/oku.py [--dizin <kayıtlar>]
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

D = Path(__file__).resolve().parent
K259 = D.parent / "faz6_duyarlilik_2026-12-02"
DELTA = 0.0326
T_975_7 = 2.364624251592785
TOHUMLAR = tuple(range(1200, 1208))
CIZELGE = "15/15"


def _arg(ad: str, varsayilan: str) -> str:
    if ad in sys.argv:
        return sys.argv[sys.argv.index(ad) + 1]
    return varsayilan


def _yukle(yol: Path) -> list[dict]:
    return json.loads(yol.read_text(encoding="utf-8"))["sonuc"]


def _oran(r: dict) -> float | None:
    c = r.get("ikincil", {}).get("cizelge", {}).get(CIZELGE, {}).get("acik_telemetri")
    if not c or not c.get("dogan"):
        return None
    return c["teslim"] / c["dogan"]


def _sd(x: list[float]) -> float:
    m = sum(x) / len(x)
    return math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - 1))


def _isaret_p(arti: int, n: int) -> float:
    """İki yönlü işaret testi (binom, p = 1/2)."""
    alt = sum(math.comb(n, k) for k in range(0, min(arti, n - arti) + 1)) / 2 ** n
    return min(1.0, 2 * alt)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    dizin = Path(_arg("--dizin", str(D)))
    sorun: list[str] = []
    arac_ref = {r["kimlik"]["arac_hash"] for r in _yukle(K259 / "kayit_ref_babel.json")}
    kume: dict[str, dict[int, dict]] = {}
    for ad, yol, pencere in (("ref_babel", K259 / "kayit_ref_babel.json", [50.0, 320.0]),
                             ("ref_tam", K259 / "kayit_ref_tam.json", [50.0, 320.0]),
                             ("P_babel", dizin / "kayit_P_babel.json", [100.0, 620.0]),
                             ("P_tam", dizin / "kayit_P_tam.json", [100.0, 620.0])):
        if not yol.exists():
            print(f"kayıt yok: {yol}")
            return 1
        kume[ad] = {}
        for r in _yukle(yol):
            t = r["tohum"]
            if not r.get("gecerli"):
                sorun.append(f"{ad} · {t}: geçersiz")
            if r["kimlik"]["arac_hash"] not in arac_ref:
                sorun.append(f"{ad} · {t}: kod kimliği K-259'unkinden farklı")
            if [float(x) for x in r.get("olcum_penceresi_s", [])] != pencere:
                sorun.append(f"{ad} · {t}: pencere {r.get('olcum_penceresi_s')} ≠ {pencere}")
            if _oran(r) is None:
                sorun.append(f"{ad} · {t}: telemetri sayımı yok")
            kume[ad][t] = r
        if sorted(kume[ad]) != list(TOHUMLAR):
            sorun.append(f"{ad}: tohumlar {sorted(kume[ad])}")
    for t in TOHUMLAR:
        if t in kume["P_babel"] and t in kume["P_tam"] and \
                kume["P_babel"][t].get("uretilen") != kume["P_tam"][t].get("uretilen"):
            sorun.append(f"{t}: uzun pencerede iki kolun ürettiği paket sayısı farklı")
    if sorun:
        print("🔴 GEÇERLİK (beklenti §5) tutmadı; okuma yapılmadı:")
        for s in sorun:
            print("  - " + s)
        return 1
    print("geçerlik ✓ · uzun pencerede 2 × 8 koşu · pencereler doğru · kod K-259'unkiyle aynı")

    M = {ad: {t: _oran(kume[ad][t]) for t in TOHUMLAR} for ad in kume}
    print(f"\n{'':10} {'Babel':>7} {'DESP.':>7} {'fark':>8}   (PDR_açık, telemetri; 8 tohumun ortalaması)")
    for etiket, b, d in (("standart", "ref_babel", "ref_tam"), ("uzun", "P_babel", "P_tam")):
        mb = sum(M[b].values()) / 8
        md = sum(M[d].values()) / 8
        print(f"{etiket:10} {mb:7.3f} {md:7.3f} {md - mb:+8.4f}")
    d_std = [M["ref_tam"][t] - M["ref_babel"][t] for t in TOHUMLAR]
    d_uzun = [M["P_tam"][t] - M["P_babel"][t] for t in TOHUMLAR]
    fark = [u - s for u, s in zip(d_uzun, d_std)]
    ort = sum(fark) / 8
    sd = _sd(fark)
    band = 2 * sd / math.sqrt(8)
    yari = T_975_7 * sd / math.sqrt(8)
    arti = sum(1 for x in fark if x > 0)
    p_isaret = _isaret_p(arti, 8)
    hukum = "BAĞIMSIZ" if (abs(ort) < DELTA and abs(ort) <= band) else "BAĞIMLI"
    print("\ntohum tohum D = (DESP − Babel)uzun − (DESP − Babel)standart:")
    print("  " + " ".join(f"{t}:{x:+.3f}" for t, x in zip(TOHUMLAR, fark)))
    print(f"\nort D = {ort:+.4f} · SD {sd:.4f} · band (2·SD/√8) {band:.4f} · "
          f"%95 GA [{ort - yari:+.4f}; {ort + yari:+.4f}]")
    print(f"işaret testi: {arti}/8 artı · iki yönlü p = {p_isaret:.3f}")
    print(f"eşik δ = {DELTA}")
    print(f"\nHÜKÜM (beklenti §4): {hukum}")
    print("\nbetimleyici — protokol başına değişim (uzun − standart):")
    for ad, b, u in (("Babel", "ref_babel", "P_babel"), ("DESPARETE", "ref_tam", "P_tam")):
        dd = [M[u][t] - M[b][t] for t in TOHUMLAR]
        print(f"  {ad:10} {sum(dd) / 8:+.4f} (SD {_sd(dd):.4f})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
