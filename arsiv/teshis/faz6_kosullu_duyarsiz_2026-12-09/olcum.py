"""Faz 6 · köken defterinin koşullu üç DUYARSIZ kaydı (K-263) — ölçüm ve okuma.

Eski yöntemin aynısı (`arsiv/teshis/faz4_4_k215_2026-10-06/protokol_kontrol.py`,
K-214 · K-217): birincil hücre, kısa pencere (`duyarlilik.PENCERE`), 5 tohum
(1000–1004), çarpanlar ×0,5 · ×2 (`duyarlilik._oynat`). Değişen yalnız
protokoller ve ölçüt:

  protokoller : bugünkü dördü — AODV (AODV-k) · OLSRv2 (OLSRv2-b) ·
                Babel (Babel-a) · DESPARETE 6 (tam sürüm)
  parametreler: kuyruk_kapasitesi · saat_sapma_ppm · saat_ofset_araligi_s
  ölçüt       : protokol × parametre × çarpan başına
                Δ    = tohum başına (PDR_oynatılmış − PDR_taban) ortalaması
                       (pencere PDR'si, eski kayıtlarla aynı ölçü)
                band = 2 · SD / √5
                beş tohumda iz birebir           → BAGLAMIYOR
                |Δ| < δ ve |Δ| ≤ band            → DUYARSIZ
                aksi                             → DUYARLI
                δ = 0,0326: ana deneyin çözünürlüğü (K-261, K-262)

    TESHIS_KOK=<kopya> PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1 \
        py -3.11 -u arsiv/teshis/faz6_kosullu_duyarsiz_2026-12-09/olcum.py [--duman] [--kayit <json>]

`--duman`: tek tohum (1000), yalnız taban konfig, dört protokol — aracın
çalıştığını görmek için; karar girdisi değil.
"""
import json
import os
import pathlib
import statistics as ist
import sys
import time
from multiprocessing import Pool

KOK = pathlib.Path(os.environ.get("TESHIS_KOK")
                   or pathlib.Path(__file__).resolve().parents[3])
for yol in (KOK, KOK / "tests2"):
    if str(yol) not in sys.path:
        sys.path.insert(0, str(yol))
os.environ["DESPARETE_DUNYA"] = "referans_2026"

from kalibrasyon import dunya_secimi as DS  # noqa: E402
from kalibrasyon import duyarlilik as D  # noqa: E402
from kalibrasyon.regresyon_satirlari import _fabrika  # noqa: E402
from sim2.kosum.kosu import Kosu  # noqa: E402
from sim2.kosum.kurulum import kurulum_yap  # noqa: E402
from sim2.olcum.metrikler import metrik_sozlugu  # noqa: E402

DELTA = 0.0326                                   # K-261'in ölçümü, K-262
TOHUMLAR = (1000, 1001, 1002, 1003, 1004)
PROTOKOLLER = ("aodv", "olsrv2", "babel", "desparete6")
PARAMETRELER = ("kuyruk_kapasitesi", "saat_sapma_ppm", "saat_ofset_araligi_s")


def _is(gorev):
    protokol, ad, deger, tohum = gorev
    t0 = time.perf_counter()
    try:
        ek = {} if ad is None else {ad: deger}
        kfg = DS.konfig(kol="kosullu_duyarsiz", senaryo="formasyon-surekli",
                        tohum=tohum, **{**D.PENCERE, **D.HUCRE_EKLERI["birincil"],
                                        **ek})
        kur = kurulum_yap(kfg)
        Kosu(kur, _fabrika(protokol, kur)).kostur()
        s = metrik_sozlugu(kur.sayaclar.disa_ver(), kur.paket_defteri,
                           kur.rota_defteri)
        say = kur.sayaclar
        izi = (int(say.oku("teslim_paket")), int(say.oku("mac_deneme")),
               int(say.oku("kontrol_cerceve")),
               repr(s["gecikme_ort_s_pencere"]))
        return gorev, (s["pdr_pencere"], int(say.oku("kuyruk_tasmasi")),
                       int(say.oku("ttl_olumu")), izi), None, \
            time.perf_counter() - t0
    except Exception as hata:                       # noqa: BLE001
        return gorev, None, f"{type(hata).__name__}: {hata}", 0.0


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    DS.secimi_oku(["--dunya", "referans_2026"])
    duman = "--duman" in sys.argv
    kayit = (pathlib.Path(sys.argv[sys.argv.index("--kayit") + 1])
             if "--kayit" in sys.argv else None)
    tohumlar = (1000,) if duman else TOHUMLAR
    degerler = {(ad, c): D._oynat(ad, c) for ad in PARAMETRELER
                for c in D.CARPANLAR}
    gorevler = [(p, None, None, t) for p in PROTOKOLLER for t in tohumlar]
    if not duman:
        gorevler += [(p, ad, degerler[(ad, c)], t) for p in PROTOKOLLER
                     for ad in PARAMETRELER for c in D.CARPANLAR
                     for t in tohumlar]
    print(f"kopya: {KOK}\ntoplam koşu {len(gorevler)} · 8 işçi · δ {DELTA}"
          + (" · DUMAN (karar girdisi değil)" if duman else ""))
    print("değerler:", {f"{a}×{c}": v for (a, c), v in degerler.items()})
    t0 = time.perf_counter()
    with Pool(8) as havuz:
        ham = havuz.map(_is, gorevler, chunksize=1)
    print(f"süre {(time.perf_counter() - t0) / 60:.1f} dk\n")
    sonuc, hatalar = {}, 0
    for gorev, deger, hata, s in ham:
        if hata:
            print("  🔴 HATA", gorev, hata)
            hatalar += 1
            continue
        sonuc[gorev] = deger
        print(f"  {gorev[0]:10} {str(gorev[1]):22} {str(gorev[2]):>8} {gorev[3]}  "
              f"pdr {deger[0]:.4f}  kuyruk_tasmasi {deger[1]:4}  "
              f"ttl_olumu {deger[2]:4}  {s / 60:.1f} dk")
    kararlar = []
    if not duman:
        print(f"\n{'parametre':22} {'çarpan':>6} {'protokol':11} {'Δ pdr':>9} "
              f"{'band':>8} {'iz birebir':>10}  karar")
        for p in PROTOKOLLER:
            for ad in PARAMETRELER:
                for c in D.CARPANLAR:
                    v = degerler[(ad, c)]
                    ciftler = [(sonuc[(p, ad, v, t)], sonuc[(p, None, None, t)])
                               for t in TOHUMLAR if (p, ad, v, t) in sonuc
                               and (p, None, None, t) in sonuc]
                    if len(ciftler) < len(TOHUMLAR):
                        print(f"{ad:22} {c:>6} {p:11}  eksik tohum → GEÇERSİZ")
                        kararlar.append((p, ad, c, None, None, None, "GECERSIZ"))
                        continue
                    d = [a[0] - b[0] for a, b in ciftler]
                    ayni = all(a[3] == b[3] for a, b in ciftler)
                    ort, band = ist.mean(d), 2 * ist.stdev(d) / len(d) ** 0.5
                    if ayni:
                        karar = "BAGLAMIYOR"
                    elif abs(ort) < DELTA and abs(ort) <= band:
                        karar = "DUYARSIZ"
                    else:
                        karar = "DUYARLI"
                    kararlar.append((p, ad, c, ort, band, ayni, karar))
                    print(f"{ad:22} {c:>6} {p:11} {ort:+9.4f} {band:8.4f} "
                          f"{str(ayni):>10}  {karar}")
        duyarli = [k for k in kararlar if k[-1] in ("DUYARLI", "GECERSIZ")]
        print(f"\nözet: {len(kararlar)} hüküm · DUYARLI ya da GEÇERSİZ {len(duyarli)}")
    if kayit is not None:
        kayit.write_text(json.dumps({
            "duman": duman, "delta": DELTA, "tohumlar": list(tohumlar),
            "degerler": {f"{a}x{c}": v for (a, c), v in degerler.items()},
            "kosular": [{"gorev": list(g), "pdr": v[0], "kuyruk_tasmasi": v[1],
                         "ttl_olumu": v[2], "iz": list(v[3])}
                        for g, v in sonuc.items()],
            "kararlar": [list(k) for k in kararlar], "hata": hatalar},
            ensure_ascii=False, indent=1), encoding="utf-8")
    return 1 if hatalar else 0


if __name__ == "__main__":
    raise SystemExit(main())
