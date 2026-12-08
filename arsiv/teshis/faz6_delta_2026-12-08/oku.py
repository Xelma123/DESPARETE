"""Faz 6 · karar eşiğinin gürültüsü (K-261) — okuma (beklenti §5 ve §6).

Birincil hücre, AODV · OLSRv2 · Babel, tohum 1100–1119, tam pencere.

  M_X(s)  = `PDR_açık` (telemetri, K-257): karıştırıcının açık dönemlerinde
            doğan telemetrinin teslim oranı, ham listenin sayımından
            (`ikincil.cizelge["15/15"]["acik_telemetri"]`).
  d_XY(s) = M_X(s) − M_Y(s), üç taban çifti.
  δ       = 2 · max SD(d_XY) / √40  (`v2/06` §0.4.2;
            `analiz.istatistik.delta_esigi`).
  δ_DiD   = √2 · δ  (K-261; `v2/06` §0.4.5).

Güç (`v2/06` §0.4.3; `analiz.istatistik.guc_egrisi`, `mde80`):
  gürültü = her kümenin KENDİ ortalamasından arındırılmış farkları.
  Havuz A (ön-kaydın kuralı): üç taban çiftinin d_XY'si (60) + DESPARETE'nin
    2000–2039 dışındaki tohumlarda Babel'e eşli farkları, yalnız yayılımları:
    büyük geliştirme ölçümü (1003–1010; o günün ölçüsü bütün trafik) ve
    K-259'un referansı (1200–1207; telemetri). Ortalama farkları hiçbir
    yerde kullanılmaz.
  Havuz B (duyarlılık): yalnız üç taban çifti (60).
  Her Δ için B = 2 000 örneklem, n = 40, çift yönlü Wilcoxon, ret p < 0,05/3.
  Çıktı: MDE₈₀, δ'daki ve 0,05'teki güç. Tohum kuralı (§0.4.3 (4)):
  MDE₈₀ > 0,05 ise n' = ⌈40 · (MDE₈₀ / 0,05)²⌉ yazılır ve güç n' ile
  yeniden hesaplanır. Tohum sayısının kararı mühürdedir.

Geçerlik (beklenti §6): her protokolde 1100–1119'un 20'si; hepsi geçerli,
tam uzunlukta ve yön ayrımlı; her tohumda üç protokolün ürettiği paket
sayısı aynı; kod kimliği (`arac_hash`) ve kurulum özeti K-259'un
referansınınkiyle aynı.

    py -3.11 -I arsiv/teshis/faz6_delta_2026-12-08/oku.py [--dizin <kayıtlar>] [--b 2000]
"""
from __future__ import annotations

import json
import math
import sys
from itertools import combinations
from pathlib import Path

D = Path(__file__).resolve().parent
KOK = D.parents[2]
if str(KOK) not in sys.path:
    sys.path.insert(0, str(KOK))

from analiz.istatistik import delta_esigi, guc_egrisi, mde80  # noqa: E402

PROTOKOLLER = ("aodv", "olsrv2", "babel")
TOHUMLAR = tuple(range(1100, 1120))
N_ANA = 40
M_AILE = 3
DELTA_HEDEF = 0.05
TOHUM_GUC = 20261208
IZGARA = tuple(round(0.005 * k, 3) for k in range(17))   # 0,000 … 0,080
CIZELGE = "15/15"
K259 = D.parent / "faz6_duyarlilik_2026-12-02"
GELISTIRME = D.parent / "faz5_3_buyuk_olcum_2026-11-28"


def _arg(ad: str, varsayilan: str) -> str:
    if ad in sys.argv:
        return sys.argv[sys.argv.index(ad) + 1]
    return varsayilan


def _yukle(yol: Path) -> dict:
    return json.loads(yol.read_text(encoding="utf-8"))


def _oran(r: dict, anahtar: str) -> float | None:
    c = r.get("ikincil", {}).get("cizelge", {}).get(CIZELGE, {}).get(anahtar)
    if not c or not c.get("dogan"):
        return None
    return c["teslim"] / c["dogan"]


def _ortala(x: list[float]) -> list[float]:
    m = sum(x) / len(x)
    return [v - m for v in x]


def _sd(x: list[float]) -> float:
    m = sum(x) / len(x)
    return math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - 1))


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    dizin = Path(_arg("--dizin", str(D)))
    b = int(_arg("--b", "2000"))
    sorun: list[str] = []

    # --- kayıtlar: partilerin dosyaları (`kayit_p*.json`) -------------------
    sonuc: list[dict] = []
    kisa = []
    for yol in sorted(dizin.glob("kayit_p*.json")):
        k = _yukle(yol)
        kisa.append(bool(k.get("kisa")))
        sonuc.extend(k["sonuc"])
    if not sonuc:
        print("kayıt yok")
        return 1
    if any(kisa):
        sorun.append("kısa pencereli kayıt var")

    ref = _yukle(K259 / "kayit_ref_babel.json")["sonuc"]
    arac_ref = {r["kimlik"]["arac_hash"] for r in ref}
    kurulum_ref = {r["kimlik"]["kurulum_hash"] for r in ref}

    # --- geçerlik (beklenti §6) -------------------------------------------
    M: dict[str, dict[int, float]] = {p: {} for p in PROTOKOLLER}
    uretilen: dict[int, set] = {}
    for r in sonuc:
        p, t = r["protokol"], r["tohum"]
        if p not in M:
            sorun.append(f"beklenmeyen protokol: {p}")
            continue
        if t in M[p]:
            sorun.append(f"{p} · {t}: iki kez")
        if not r.get("gecerli"):
            sorun.append(f"{p} · {t}: geçersiz")
        if r["kimlik"]["arac_hash"] not in arac_ref:
            sorun.append(f"{p} · {t}: kod kimliği K-259'unkinden farklı")
        if r["kimlik"]["kurulum_hash"] not in kurulum_ref:
            sorun.append(f"{p} · {t}: kurulum özeti K-259'un referansınınkinden farklı")
        v = _oran(r, "acik_telemetri")
        if v is None:
            sorun.append(f"{p} · {t}: telemetri sayımı yok")
            continue
        M[p][t] = v
        uretilen.setdefault(t, set()).add(r.get("uretilen"))
    for p in PROTOKOLLER:
        eksik = sorted(set(TOHUMLAR) - set(M[p]))
        fazla = sorted(set(M[p]) - set(TOHUMLAR))
        if eksik or fazla:
            sorun.append(f"{p}: eksik tohum {eksik} · fazla {fazla}")
    farkli = sorted(t for t, u in uretilen.items() if len(u) != 1)
    if farkli:
        sorun.append(f"üretilen paket sayısı protokoller arasında farklı: {farkli}")
    if sorun:
        print("🔴 GEÇERLİK (beklenti §6) tutmadı; okuma yapılmadı:")
        for s in sorun:
            print("  - " + s)
        return 1
    print(f"geçerlik ✓ · {len(sonuc)} koşu · her protokolde 20 tohum · "
          f"kod ve kurulum K-259'un referansıyla aynı")

    # --- düzeyler ve çiftler ------------------------------------------------
    print("\nprotokol   ortalama  en düşük  en yüksek   (PDR_açık, telemetri)")
    for p in PROTOKOLLER:
        v = [M[p][t] for t in TOHUMLAR]
        print(f"{p:8} {sum(v) / 20:9.3f} {min(v):9.3f} {max(v):10.3f}")
    farklar: dict[str, list[float]] = {}
    print("\nçift            ort. fark   SD (tohumlar arası)")
    for x, y in combinations(PROTOKOLLER, 2):
        d = [M[x][t] - M[y][t] for t in TOHUMLAR]
        farklar[f"{x}-{y}"] = d
        print(f"{x + '-' + y:15} {sum(d) / 20:+10.4f} {_sd(d):12.4f}")
    delta = delta_esigi(farklar, N_ANA)
    sd_ref = delta * math.sqrt(N_ANA) / 2.0
    en_gurultulu = max(farklar, key=lambda a: _sd(farklar[a]))
    delta_did = math.sqrt(2.0) * delta
    print(f"\nSD_ref = {sd_ref:.4f} ({en_gurultulu})")
    print(f"δ      = 2 · SD_ref / √{N_ANA} = {delta:.4f}")
    print(f"δ_DiD  = √2 · δ = {delta_did:.4f}  (K-261)")

    # --- güç (§0.4.3) ------------------------------------------------------
    taban = [v for d in farklar.values() for v in _ortala(d)]
    gel_t = {r["tohum"]: _oran(r, "acik")
             for r in _yukle(GELISTIRME / "kayit_tam_birincil.json")["sonuc"]}
    gel_b = {r["tohum"]: _oran(r, "acik")
             for r in _yukle(GELISTIRME / "kayit_babel_birincil.json")["sonuc"]}
    k_t = {r["tohum"]: _oran(r, "acik_telemetri")
           for r in _yukle(K259 / "kayit_ref_tam.json")["sonuc"]}
    k_b = {r["tohum"]: _oran(r, "acik_telemetri") for r in ref}
    d_gel = [gel_t[t] - gel_b[t] for t in sorted(gel_t)]
    d_k259 = [k_t[t] - k_b[t] for t in sorted(k_t)]
    havuzlar = {
        "A (ön-kaydın kuralı)": taban + _ortala(d_gel) + _ortala(d_k259),
        "B (yalnız taban çiftleri)": taban,
    }
    print(f"\nDESPARETE − Babel yayılımları: geliştirme 1003–1010 SD {_sd(d_gel):.4f}"
          f" (bütün trafik) · K-259 referansı 1200–1207 SD {_sd(d_k259):.4f} (telemetri)")
    izgara = sorted(set(IZGARA) | {round(delta, 4), DELTA_HEDEF})
    for ad, havuz in havuzlar.items():
        egri = guc_egrisi(havuz, N_ANA, izgara, m=M_AILE, b=b, tohum=TOHUM_GUC)
        mde = mde80(egri)
        print(f"\nhavuz {ad}: {len(havuz)} fark, SD {_sd(havuz):.4f}")
        print("  Δ:    " + " ".join(f"{e:.3f}" for e in izgara))
        print("  güç:  " + " ".join(f"{egri[e]:.3f}" for e in izgara))
        print(f"  MDE₈₀ = {mde:.4f}" if mde is not None else
              "  MDE₈₀: ızgarada 0,80'e ulaşılmadı")
        print(f"  güç δ'da {egri[round(delta, 4)]:.3f} · 0,05'te {egri[DELTA_HEDEF]:.3f}")
        if mde is None or mde > DELTA_HEDEF:
            oran = (mde if mde is not None else max(izgara)) / DELTA_HEDEF
            n2 = math.ceil(N_ANA * oran ** 2)
            egri2 = guc_egrisi(havuz, n2, izgara, m=M_AILE, b=b, tohum=TOHUM_GUC)
            mde2 = mde80(egri2)
            print(f"  🟠 tohum kuralı tetiklendi: n' = {n2}; n' ile MDE₈₀ = "
                  + (f"{mde2:.4f}" if mde2 is not None else "ızgarada yok"))
        else:
            print(f"  tohum kuralı tetiklenmedi (MDE₈₀ ≤ {DELTA_HEDEF})")
    print(f"\nB = {b} · n = {N_ANA} · ret p < 0,05/{M_AILE} · örneklem tohumu {TOHUM_GUC}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
