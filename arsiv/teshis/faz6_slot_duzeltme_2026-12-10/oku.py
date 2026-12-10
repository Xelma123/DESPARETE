"""Faz 6 · K-274 — okuma (beklenti §6 ve §7).

Ölçü `PDR_açık` (telemetri), ham listenin sayımından
(`ikincil.cizelge["15/15"]["acik_telemetri"]`). Tohumlar 1200–1207.

  ref : K-259'un referans koşuları, standart pencere, ESKİ kod
        (`../faz6_duyarlilik_2026-12-02/kayit_ref_*.json`)
  S   : standart pencere, düzeltilmiş kod (`kayit_S_*.json`)
  U   : uzun pencere (100 · 620 · 650 s), düzeltilmiş kod (`kayit_U_*.json`)

§6.1 · düzeltmenin etkisi (S ↔ ref), tohum başına:
  E_B = Babel_S − Babel_ref · E_D = DESP_S − DESP_ref ·
  E_d = (DESP − Babel)_S − (DESP − Babel)_ref
  her biri: band = 2 · SD / √8; DUYARSIZ: |ort| < δ ve |ort| ≤ band.
§6.2 · pencere sorusu (U ↔ S): D = (DESP − Babel)_U − (DESP − Babel)_S;
  BAĞIMSIZ: |ort D| < δ ve |ort D| ≤ band (K-263'ün kuralı aynen).
δ = 0,0326 (K-261, K-262).

Geçerlik (§7): dört kolda 1200–1207'nin 8'i, geçerli ve yön ayrımlı;
pencereler S [50, 320), U [100, 620); her pencerede iki protokolün ürettiği
paket sayısı tohum başına aynı ve S'ninki ref'inkiyle aynı; `arac_hash` dört
kolda aynı ve ref'inkinden farklı; her koşunun sonunda kuyrukta < 50 paket.

    py -3.11 -I arsiv/teshis/faz6_slot_duzeltme_2026-12-10/oku.py [--dizin <kayıtlar>]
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
KUYRUK_SINIRI = 50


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


def _kural(ad: str, x: list[float], evet: str, hayir: str) -> str:
    ort, sd = sum(x) / 8, _sd(x)
    band = 2 * sd / math.sqrt(8)
    yari = T_975_7 * sd / math.sqrt(8)
    arti = sum(1 for v in x if v > 0)
    hukum = evet if (abs(ort) < DELTA and abs(ort) <= band) else hayir
    print(f"  {ad}: " + " ".join(f"{t}:{v:+.4f}" for t, v in zip(TOHUMLAR, x)))
    print(f"  {'':3} ort {ort:+.4f} · SD {sd:.4f} · band {band:.4f} · %95 GA "
          f"[{ort - yari:+.4f}; {ort + yari:+.4f}] · artı {arti}/8 "
          f"(p = {_isaret_p(arti, 8):.3f}) → {hukum}")
    return hukum


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    dizin = Path(_arg("--dizin", str(D)))
    sorun: list[str] = []
    arac_ref = {r["kimlik"]["arac_hash"] for r in _yukle(K259 / "kayit_ref_babel.json")}
    kume: dict[str, dict[int, dict]] = {}
    for ad, yol, pencere in (
            ("ref_babel", K259 / "kayit_ref_babel.json", [50.0, 320.0]),
            ("ref_tam", K259 / "kayit_ref_tam.json", [50.0, 320.0]),
            ("S_babel", dizin / "kayit_S_babel.json", [50.0, 320.0]),
            ("S_tam", dizin / "kayit_S_tam.json", [50.0, 320.0]),
            ("U_babel", dizin / "kayit_U_babel.json", [100.0, 620.0]),
            ("U_tam", dizin / "kayit_U_tam.json", [100.0, 620.0])):
        if not yol.exists():
            print(f"kayıt yok: {yol}")
            return 1
        kume[ad] = {}
        for r in _yukle(yol):
            t = r["tohum"]
            if not r.get("gecerli"):
                sorun.append(f"{ad} · {t}: geçersiz")
            if [float(x) for x in r.get("olcum_penceresi_s", [])] != pencere:
                sorun.append(f"{ad} · {t}: pencere {r.get('olcum_penceresi_s')} ≠ {pencere}")
            if _oran(r) is None:
                sorun.append(f"{ad} · {t}: telemetri sayımı yok")
            if not ad.startswith("ref") and r.get("kuyrukta", 0) >= KUYRUK_SINIRI:
                sorun.append(f"{ad} · {t}: koşu sonunda kuyrukta {r.get('kuyrukta')} paket")
            kume[ad][t] = r
        if sorted(kume[ad]) != list(TOHUMLAR):
            sorun.append(f"{ad}: tohumlar {sorted(kume[ad])}")
    yeni = ("S_babel", "S_tam", "U_babel", "U_tam")
    araclar = {r["kimlik"]["arac_hash"] for ad in yeni for r in kume[ad].values()}
    if len(araclar) != 1:
        sorun.append(f"dört kolun kod kimliği tek değil: {sorted(araclar)}")
    elif araclar & arac_ref:
        sorun.append("kod kimliği K-259'unkiyle aynı (düzeltme kopyada değil)")
    for t in TOHUMLAR:
        for a, b in (("S_babel", "S_tam"), ("U_babel", "U_tam"),
                     ("ref_babel", "S_babel")):
            if t in kume[a] and t in kume[b] and \
                    kume[a][t].get("uretilen") != kume[b][t].get("uretilen"):
                sorun.append(f"{t}: {a} ile {b}'nin ürettiği paket sayısı farklı")
    if sorun:
        print("🔴 GEÇERLİK (beklenti §7) tutmadı; okuma yapılmadı:")
        for s in sorun:
            print("  - " + s)
        return 1
    print("geçerlik ✓ · S ve U'da 4 × 8 koşu · pencereler doğru · üretilen "
          "paketler eşleşiyor · kod kimliği tek ve K-259'unkinden farklı · "
          f"koşu sonunda kuyruk < {KUYRUK_SINIRI}")
    kq = {ad: max(r.get("kuyrukta", 0) for r in kume[ad].values()) for ad in yeni}
    print("  koşu sonunda kuyrukta (en çok): " + " · ".join(f"{a} {v}" for a, v in kq.items()))

    M = {ad: {t: _oran(kume[ad][t]) for t in TOHUMLAR} for ad in kume}
    print(f"\n{'':22} {'Babel':>7} {'DESP.':>7} {'fark':>8}   (PDR_açık, telemetri; 8 tohumun ortalaması)")
    for etiket, b, d in (("standart, eski kod", "ref_babel", "ref_tam"),
                         ("standart, düzeltilmiş", "S_babel", "S_tam"),
                         ("uzun, düzeltilmiş", "U_babel", "U_tam")):
        mb, md = sum(M[b].values()) / 8, sum(M[d].values()) / 8
        print(f"{etiket:22} {mb:7.3f} {md:7.3f} {md - mb:+8.4f}")

    print(f"\n§6.1 · düzeltmenin etkisi (S − ref), eşik δ = {DELTA}:")
    e_b = [M["S_babel"][t] - M["ref_babel"][t] for t in TOHUMLAR]
    e_d = [M["S_tam"][t] - M["ref_tam"][t] for t in TOHUMLAR]
    e_f = [(M["S_tam"][t] - M["S_babel"][t]) - (M["ref_tam"][t] - M["ref_babel"][t])
           for t in TOHUMLAR]
    h61 = [_kural("E_B", e_b, "DUYARSIZ", "DUYARLI"),
           _kural("E_D", e_d, "DUYARSIZ", "DUYARLI"),
           _kural("E_d", e_f, "DUYARSIZ", "DUYARLI")]
    print("HÜKÜM §6.1: " + ("üçü de DUYARSIZ — düzeltmeden önceki tam uzunluk "
                            "ölçümleri kalır" if all(h == "DUYARSIZ" for h in h61)
                            else "DUYARLI olan var — karar"))

    print(f"\n§6.2 · pencere sorusu (U − S), eşik δ = {DELTA}:")
    fark = [(M["U_tam"][t] - M["U_babel"][t]) - (M["S_tam"][t] - M["S_babel"][t])
            for t in TOHUMLAR]
    h62 = _kural("D", fark, "BAĞIMSIZ", "BAĞIMLI")
    print(f"HÜKÜM §6.2: {h62}")
    print("\nbetimleyici — protokol başına değişim (U − S):")
    for ad, s, u in (("Babel", "S_babel", "U_babel"), ("DESPARETE", "S_tam", "U_tam")):
        dd = [M[u][t] - M[s][t] for t in TOHUMLAR]
        print(f"  {ad:10} {sum(dd) / 8:+.4f} (SD {_sd(dd):.4f})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
