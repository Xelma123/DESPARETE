"""Faz 6 · iki kapsam duyarlılığı (K-259) — okuma (beklenti §5 ve §6).

Her ayar için DESPARETE 6 − Babel eşli farkı, birincil ölçüyle:
`PDR_açık` (telemetri, K-257) = karıştırıcının açık dönemlerinde doğan
telemetrinin teslim oranı. Değer, kayıp anatomisi aracının ham listeden
hesapladığı sayımdan alınır (`ikincil.cizelge["15/15"]["acik_telemetri"]`,
`analiz.satir.donem_sayim(..., sinif="telemetri")`).

Raporlanan (beklenti §5): eşli farkın ortalaması, 8 tohumun %95 t aralığı,
artı çıkan tohum sayısı ve okuma kuralının hükmü:
  sürdü     : ortalama > 0 ve artı ≥ 6
  kayboldu  : ortalama ≤ 0 ya da artı ≤ 4
  belirsiz  : geri kalan (ortalama > 0 ve 5 artı)

Geçerlik (beklenti §6, kayıtlardan denetlenebilen kısmı): her koşu geçerli
(paket sayımı), tam uzunluk (kısa pencere değil), satırda yön ayrımı (telemetri
sayımı var), iki kolda aynı tohumlar ve aynı üretilen paket sayısı.

    py -3.11 -I arsiv/teshis/faz6_duyarlilik_2026-12-02/oku.py \
        [--dizin <kayıtların dizini>] [--kayit-oneki kayit_] [--ayarlar ref,N20,N60,K6,K12]
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

D = Path(__file__).resolve().parent
T_975_7 = 2.364624251592785  # t dağılımı, %97,5, 7 serbestlik derecesi (n = 8)
CIZELGE = "15/15"


def _arg(ad: str, varsayilan: str) -> str:
    if ad in sys.argv:
        return sys.argv[sys.argv.index(ad) + 1]
    return varsayilan


def oku(yol: Path) -> tuple[dict, dict]:
    """Tohum → (PDR_açık telemetri, üretilen); ve geçerlik bulguları."""
    k = json.loads(yol.read_text(encoding="utf-8"))
    bulgu = {"kisa": k.get("kisa"), "gecersiz": [], "yon_yok": []}
    deger = {}
    for r in k["sonuc"]:
        t = r["tohum"]
        if not r.get("gecerli"):
            bulgu["gecersiz"].append(t)
        c = r.get("ikincil", {}).get("cizelge", {}).get(CIZELGE, {})
        tel = c.get("acik_telemetri")
        if not tel or not tel.get("dogan"):
            bulgu["yon_yok"].append(t)
            continue
        deger[t] = (tel["teslim"] / tel["dogan"], r.get("uretilen"))
    return deger, bulgu


def hukum(ort: float, arti: int) -> str:
    if ort <= 0 or arti <= 4:
        return "kayboldu"
    if arti >= 6:
        return "sürdü"
    return "belirsiz"


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    onek = _arg("--kayit-oneki", "kayit_")
    dizin = Path(_arg("--dizin", str(D)))
    ayarlar = _arg("--ayarlar", "ref,N20,N60,K6,K12").split(",")
    sorun = 0
    print(f"{'ayar':6} {'Babel':>7} {'DESP.':>7} {'fark':>8} {'%95 GA':>19} "
          f"{'artı':>5}  hüküm")
    for a in ayarlar:
        yb, yt = dizin / f"{onek}{a}_babel.json", dizin / f"{onek}{a}_tam.json"
        if not (yb.exists() and yt.exists()):
            print(f"{a:6} kayıt yok")
            sorun += 1
            continue
        b, bb = oku(yb)
        d, bd = oku(yt)
        for ad, bul in (("babel", bb), ("tam", bd)):
            if bul["kisa"]:
                print(f"  🔴 {a}_{ad}: kısa pencere"); sorun += 1
            if bul["gecersiz"]:
                print(f"  🔴 {a}_{ad}: geçersiz tohum {bul['gecersiz']}"); sorun += 1
            if bul["yon_yok"]:
                print(f"  🔴 {a}_{ad}: telemetri sayımı yok {bul['yon_yok']}"); sorun += 1
        ortak = sorted(set(b) & set(d))
        if sorted(b) != sorted(d):
            print(f"  🔴 {a}: tohumlar farklı {sorted(b)} ↔ {sorted(d)}"); sorun += 1
        if any(b[t][1] != d[t][1] for t in ortak):
            print(f"  🔴 {a}: üretilen paket sayısı kollar arasında farklı"); sorun += 1
        fark = [d[t][0] - b[t][0] for t in ortak]
        n = len(fark)
        ort = sum(fark) / n
        sd = math.sqrt(sum((x - ort) ** 2 for x in fark) / (n - 1)) if n > 1 else float("nan")
        yari = (T_975_7 * sd / math.sqrt(n)) if n == 8 else float("nan")
        arti = sum(1 for x in fark if x > 0)
        mb = sum(b[t][0] for t in ortak) / n
        md = sum(d[t][0] for t in ortak) / n
        print(f"{a:6} {mb:7.3f} {md:7.3f} {ort:+8.4f} "
              f"[{ort - yari:+.4f}; {ort + yari:+.4f}] {arti:>3}/{n}  {hukum(ort, arti)}")
        print("       tohum tohum fark: " + " ".join(f"{t}:{x:+.3f}" for t, x in zip(ortak, fark)))
    if n != 8:
        print("  not: %95 aralığı yalnız 8 tohumla tanımlı (beklenti §5)")
    return 1 if sorun else 0


if __name__ == "__main__":
    raise SystemExit(main())
