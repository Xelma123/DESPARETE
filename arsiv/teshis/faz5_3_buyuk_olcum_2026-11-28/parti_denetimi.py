"""Büyük ölçümün parti sonu denetimi (salt okur; simülasyon yok).

    PYTHONIOENCODING=utf-8 py -3.11 arsiv/teshis/faz5_3_buyuk_olcum_2026-11-28/parti_denetimi.py <parti1…parti5|hepsi>

`DEVIR` §0 A.5'in denetimi, her parti için aynı biçimde:
- `zaman.txt`'te adımın "basla" ve "bitti … cikis 0" satırları ve süresi;
- `anatomi_<ad>.txt`'te hata satırı (🔴) ve Python hatası (Traceback);
- `kayit_<ad>.json`'da 8 tohum (1003–1010); her satır geçerli, doğum çelişkisi 0,
  atfsız düşüş yok, ölçüm penceresi 50–320 s; adımlar arasında `arac_hash` tek.
Bitmemiş adım "sürüyor" ya da "başlamadı" diye yazılır. Çıkış kodu: bitmiş
adımların hepsi temizse 0, değilse 1.

Partiler `kosu.sh`'takiyle aynı (sıra ve adlar).
"""
from __future__ import annotations

import json
import re
import sys
from datetime import datetime
from pathlib import Path

D = Path(__file__).resolve().parent
PARTILER = {
    "parti1": ["babel_birincil", "tam_birincil", "katmansiz_birincil", "kahin_birincil"],
    "parti2": ["bitsiz_birincil", "gondericisiz_birincil", "haricsiz_birincil"],
    "parti3": ["tam_ikiz", "katmansiz_ikiz", "bitsiz_ikiz", "gondericisiz_ikiz", "haricsiz_ikiz"],
    "parti4": ["babel_ikiz", "kahin_ikiz", "tam_dayaniklilik", "babel_dayaniklilik", "kahin_dayaniklilik"],
    "parti5": ["tam_cephe", "babel_cephe", "kahin_cephe"],
}
TOHUMLAR = list(range(1003, 1011))
PENCERE = [50.0, 320.0]


def zaman_satirlari() -> dict[str, dict]:
    """ad → {"basla": datetime, "bitti": datetime, "cikis": int} (son kayıt geçerli)."""
    yol = D / "zaman.txt"
    cikti: dict[str, dict] = {}
    if not yol.exists():
        return cikti
    for satir in yol.read_text(encoding="utf-8").splitlines():
        m = re.match(r"(\S+) (basla|bitti) (\d\d\.\d\d \d\d:\d\d:\d\d)(?: cikis (\d+))?$", satir)
        if not m:
            continue
        ad, tur, an, cikis = m.groups()
        t = datetime.strptime(an, "%d.%m %H:%M:%S")
        k = cikti.setdefault(ad, {})
        if tur == "basla":
            k.clear()
            k["basla"] = t
        else:
            k["bitti"], k["cikis"] = t, int(cikis)
    return cikti


def adim_denetimi(ad: str, z: dict, araclar: set) -> tuple[str, bool]:
    if "basla" not in z:
        return "başlamadı", True
    if "bitti" not in z:
        return f"sürüyor (başlangıç {z['basla']:%H:%M})", True
    sorun = []
    sure = (z["bitti"] - z["basla"]).total_seconds() / 3600
    if sure < 0:                      # gece yarısını geçen adım
        sure += 24
    if z["cikis"] != 0:
        sorun.append(f"çıkış {z['cikis']}")
    anatomi = D / f"anatomi_{ad}.txt"
    metin = anatomi.read_text(encoding="utf-8") if anatomi.exists() else ""
    kirmizi = metin.count("🔴")
    hata = metin.count("Traceback")
    if not anatomi.exists():
        sorun.append("anatomi dosyası yok")
    if kirmizi:
        sorun.append(f"🔴 {kirmizi}")
    if hata:
        sorun.append(f"Traceback {hata}")
    kayit = D / f"kayit_{ad}.json"
    tohum_say = 0
    if not kayit.exists():
        sorun.append("kayıt yok")
    else:
        k = json.loads(kayit.read_text(encoding="utf-8"))
        satirlar = k["sonuc"]
        tohumlar = sorted(r["tohum"] for r in satirlar)
        tohum_say = len(tohumlar)
        if tohumlar != TOHUMLAR:
            sorun.append(f"tohumlar {tohumlar}")
        for r in satirlar:
            if not r.get("gecerli"):
                sorun.append(f"{r['tohum']} geçersiz")
            if r.get("dogum_celiski"):
                sorun.append(f"{r['tohum']} doğum çelişkisi {r['dogum_celiski']}")
            if r.get("dogum_atfsiz"):
                sorun.append(f"{r['tohum']} atfsız düşüş")
            if r.get("olcum_penceresi_s") != PENCERE:
                sorun.append(f"{r['tohum']} pencere {r.get('olcum_penceresi_s')}")
            araclar.add(r.get("kimlik", {}).get("arac_hash"))
    durum = (f"bitti · {sure:.2f} sa · çıkış {z['cikis']} · 🔴 {kirmizi} · "
             f"tohum {tohum_say}/8")
    if sorun:
        durum += " · SORUN: " + "; ".join(sorun)
    return durum, not sorun


def main() -> int:
    ad = sys.argv[1] if len(sys.argv) > 1 else "hepsi"
    secim = PARTILER if ad == "hepsi" else {ad: PARTILER[ad]}
    zaman = zaman_satirlari()
    araclar: set = set()
    temiz = True
    for parti, adimlar in secim.items():
        print(f"== {parti}")
        for a in adimlar:
            durum, iyi = adim_denetimi(a, zaman.get(a, {}), araclar)
            temiz &= iyi
            print(f"  {a:<24} {durum}")
    araclar.discard(None)
    print(f"arac_hash: {len(araclar)} ayrı değer"
          + (f" ({next(iter(araclar))[:12]}…)" if len(araclar) == 1 else ""))
    if len(araclar) > 1:
        temiz = False
    print("DENETİM:", "temiz" if temiz else "SORUN VAR")
    return 0 if temiz else 1


if __name__ == "__main__":
    sys.exit(main())
