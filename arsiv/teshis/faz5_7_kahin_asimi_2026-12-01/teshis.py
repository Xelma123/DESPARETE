"""Faz 5.7 · U1'in kâhin aşımı — zarf ve hata araması (DESPARETE 6, yere toplama).

Ölçüt: `../faz5_7_kapanis_2026-11-30/beklenti.md` §4 madde 2 (commit
`120ce15`); uygulanışı bu klasörün `beklenti.md`'sinde. Zarf koşusunun
kurulumu `arsiv/teshis/aodv_sadakat_2026-09-30/aomdv_zarf_hucre.py`ninki,
hata aramasınınki `arsiv/teshis/babel_zarf_asim_2026-10-16/teshis.py`ninki.

    KOK=arsiv/teshis/faz5_7_kapanis_2026-11-30/kopya \\
    PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1 \\
        py -3.11 -u arsiv/teshis/faz5_7_kahin_asimi_2026-12-01/teshis.py \\
        > arsiv/teshis/faz5_7_kahin_asimi_2026-12-01/teshis.txt
    (`TESHIS_KISA=1`: yalnız duman, kısa pencere, iki koşu)
"""
from __future__ import annotations

import json
import os
import pathlib
import sys
import time
from collections import Counter
from multiprocessing import Pool

KOK = pathlib.Path(os.environ.get("KOK")
                   or pathlib.Path(__file__).resolve().parents[3]).resolve()
BURA = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(KOK))
os.environ["DESPARETE_DUNYA"] = "referans_2026"

DESEN = "yere_toplama"
KISA = bool(os.environ.get("TESHIS_KISA"))
R = 0.0126                                   # K-224
EOT, EKY, ETX, D6 = ("en_olasi_teslim_kahin", "en_kisa_yol_kahin",
                     "en_guvenilir_kahin", "desparete6")
# Babel'in K-244 kuyruğunda ölçülen zarflar (`../babel_zarf_2026-10-15/`,
# `kalibrasyon/aodv_uygunluk.py::KAHIN_ASIMI_ACIKLANMIS["babel"]`, 4 basamak).
BILINEN_ZARF = {("bagimsiz-yok", 1001): {EOT: 0.9663, EKY: 0.6762},
                ("bagimsiz-yok", 1002): {EOT: 0.8803, EKY: 0.6311},
                ("gorev-yok", 1001): {EOT: 0.9261, EKY: 0.5826},
                ("gorev-yok", 1002): {EOT: 0.9626, EKY: 0.6739}}
ZARF_HUCRELERI = [("bagimsiz-yok", 1000), ("gorev-yok", 1000),
                  ("formasyon-yok", 1002)]
# görev 1000: ilk koşuda zarfı da aştı (0,9373 > 0,9241; 1 Aralık 08:01);
# 5.7 beklentisinin §4 madde 2'siyle hata aramasına eklendi (`beklenti.md`'nin sonu).
ARAMA_HUCRELERI = [("bagimsiz-yok", 1002), ("formasyon-yok", 1002),
                   ("gorev-yok", 1000)]
EVRE_KOVASI = 5


def _u1() -> dict[tuple[str, int], dict[str, float]]:
    """U1'in kaydından (desen başına son koşum) hücre başına PDR'ler."""
    yol = KOK / "ciktilar2" / "aodv_uygunluk" / \
        "desparete6_referans_2026_yere_toplama_son.json"
    d = json.loads(yol.read_text(encoding="utf-8"))
    cikti: dict[tuple[str, int], dict[str, float]] = {}
    for h in d["hucreler"]:
        cikti.setdefault((h["kol"], h["tohum"]), {})[
            ETX if h["kahin"] else D6] = h["olcum"]["pdr"]
    return cikti


def _isler() -> list[tuple[str, int, str]]:
    if KISA:
        return [("bagimsiz-yok", 1002, D6), ("bagimsiz-yok", 1002, EOT)]
    isler = [(k, t, D6) for k, t in ARAMA_HUCRELERI]      # en uzunlar önce
    isler += [(k, t, a) for k, t in ZARF_HUCRELERI for a in (EOT, EKY)]
    isler += [(k, t, ETX) for k, t in ARAMA_HUCRELERI]
    isler += [("bagimsiz-yok", 1002, EOT)]
    return isler


def _kos(gorev):
    kol, tohum, ad = gorev
    t0 = time.perf_counter()
    from kalibrasyon import dunya_secimi as DS
    from kalibrasyon.aodv_uygunluk import _fabrika
    from kalibrasyon.kahin import KanalGrafigi, dilim_suresi_s
    from kalibrasyon.ust_referans import KAHINLER, TeslimGrafigi
    from sim2.kosum.kosu import Kosu
    from sim2.kosum.kurulum import kurulum_yap
    from sim2.kosum.sonuc import sonuc_satiri
    ek = (dict(karistirici_baslangic_s=5.0, isinma_s=10.0,
               olcum_bitis_s=40.0, kosu_bitis_s=50.0) if KISA else {})
    kfg = DS.konfig(kol="u1", senaryo=kol, tohum=tohum, trafik_deseni=DESEN,
                    **ek)
    kur = kurulum_yap(kfg)
    if ad == D6:
        fabrika = _fabrika(D6, kfg)
    else:
        tip = KAHINLER[ad]
        grafik = TeslimGrafigi(kur) if ad == EOT else KanalGrafigi(kur)
        fabrika = (lambda i: tip(i, grafik))
    kosu = Kosu(kur, fabrika)
    kosu.kostur()
    satir = sonuc_satiri(kur, kosu.dugumler, "u1")
    pd = kur.paket_defteri
    return {"kol": kol, "tohum": tohum, "ad": ad,
            "pdr": satir["metrikler"]["pdr"], "korunum": satir["korunum"],
            "dilim_s": dilim_suresi_s(kfg),
            "dogum": {str(k): v[1] for k, v in pd._dogum.items()},
            "teslim": sorted(pd._teslim_kimlikleri),
            "sure_s": time.perf_counter() - t0}


def _analiz(kayitlar: list[dict]) -> int:
    u1 = _u1()
    r = {(x["kol"], x["tohum"], x["ad"]): x for x in kayitlar}
    hata = False
    print("\n" + "=" * 78)
    print("ZARF (K-192 b): zarf = en büyük (ETX · en olası teslim · en kısa yol)")
    print("=" * 78)
    zarf_disi = []
    for (kol, tohum), v in sorted(u1.items()):
        asim = v[D6] - v[ETX]
        if asim <= R:
            continue
        if (kol, tohum) in BILINEN_ZARF:
            z = dict(BILINEN_ZARF[(kol, tohum)])
            kaynak = "Babel'in zarf koşusu"
        else:
            z = {a: r[(kol, tohum, a)]["pdr"] for a in (EOT, EKY)
                 if (kol, tohum, a) in r}
            kaynak = "bu koşu"
        if len(z) < 2:
            print(f"  {kol} {tohum}: zarf koşusu eksik")
            continue
        zarf = max(v[ETX], z[EOT], z[EKY])
        ic = v[D6] <= zarf
        print(f"  {kol:<14} {tohum}  D6 {v[D6]:.4f} · ETX {v[ETX]:.4f} · "
              f"EOT {z[EOT]:.4f} · EKY {z[EKY]:.4f} ({kaynak}) → zarf "
              f"{zarf:.4f} · {'İÇİNDE' if ic else 'DIŞINDA'}")
        if not ic:
            zarf_disi.append((kol, tohum))
    print("\n" + "=" * 78)
    print("HATA ARAMASI (K-248'in maddeleri)")
    print("=" * 78)
    for kol, tohum in ARAMA_HUCRELERI:
        x = {a: r.get((kol, tohum, a)) for a in (D6, ETX, EOT)}
        if any(v is None for v in x.values()):
            continue
        dis = (kol, tohum) in zarf_disi
        print(f"\n=== {kol} {tohum} · zarfın {'DIŞINDA' if dis else 'içinde'}"
              f"{'' if dis else ' (önceden eklendi; karar girdisi değil)'}")
        beklenen = {D6: u1[(kol, tohum)][D6], ETX: u1[(kol, tohum)][ETX],
                    EOT: (BILINEN_ZARF.get((kol, tohum), {}).get(EOT)
                          or (r[(kol, tohum, EOT)]["pdr"]))}
        for ad in (D6, ETX, EOT):
            k = x[ad]["korunum"]
            if ad == EOT:
                kimlik = KISA or abs(x[ad]["pdr"] - beklenen[ad]) < 5e-5
            else:
                kimlik = KISA or x[ad]["pdr"] == beklenen[ad]
            tekrar = len(x[ad]["teslim"]) != len(set(x[ad]["teslim"]))
            print(f"  {ad:<22} PDR {x[ad]['pdr']:.6f} (kayıt "
                  f"{beklenen[ad]:.6f}, {'aynı' if kimlik else 'FARKLI'}) · "
                  f"korunum {k.get('gecerli')} · kopya "
                  f"{k.get('kopya_uretilen', 0)} · doğan {len(x[ad]['dogum'])}"
                  f" · teslimde tekrar {'VAR' if tekrar else 'yok'}")
            if dis and not (kimlik and k.get("gecerli") and not tekrar):
                hata = True
        if dis and (x[D6]["korunum"].get("kopya_uretilen", 0)
                    or len(x[D6]["dogum"]) != len(x[ETX]["dogum"])
                    or len(x[D6]["dogum"]) != len(x[EOT]["dogum"])):
            hata = True
        z_ad = max((ETX, EOT), key=lambda a: x[a]["pdr"])
        z = x[z_ad]
        dt, zt = set(x[D6]["teslim"]), set(z["teslim"])
        print(f"  zarf kâhini {z_ad}: yalnız DESPARETE 6 {len(dt - zt)} · "
              f"yalnız kâhin {len(zt - dt)} · ikisi {len(dt & zt)}")
        dd = Counter(x[D6]["korunum"].get("dusen", {}))
        dk = Counter(z["korunum"].get("dusen", {}))
        print("  düşme sebebi (kâhin − DESPARETE 6): " + " · ".join(
            f"{s} {dk[s] - dd[s]:+d} ({dk[s]} ↔ {dd[s]})"
            for s in sorted(set(dd) | set(dk)) if dk[s] or dd[s]))
        dilim = z["dilim_s"]
        for ad in (D6, z_ad):
            y = x[ad]
            ts = set(y["teslim"])
            kova = [[0, 0] for _ in range(EVRE_KOVASI)]
            for kimlik_, t in y["dogum"].items():
                i = min(int((t % dilim) / dilim * EVRE_KOVASI), EVRE_KOVASI - 1)
                kova[i][0] += 1
                kova[i][1] += int(kimlik_) in ts
            print(f"  dilim içi evre ({dilim:.1f} s, {EVRE_KOVASI} kova) "
                  f"{ad:<22} " + " · ".join(f"{t / max(n, 1):.3f}"
                                            for n, t in kova))
    print("\n" + ("SAYIM/KORUNUM/KİMLİK: kusur izi VAR" if hata else
                  "SAYIM/KORUNUM/KİMLİK: kusur izi yok"))
    return 1 if hata else 0


def main() -> int:
    kayit = BURA / ("teshis_kisa.jsonl" if KISA else "teshis.jsonl")
    bitti = set()
    if kayit.exists():
        for s in kayit.read_text(encoding="utf-8").splitlines():
            x = json.loads(s)
            bitti.add((x["kol"], x["tohum"], x["ad"]))
    isler = [i for i in _isler() if i not in bitti]
    print(f"kök {KOK} · {len(isler)} koşu kaldı{' · KISA' if KISA else ''}",
          flush=True)
    if isler:
        with Pool(min(8, len(isler)), maxtasksperchild=1) as havuz:
            for x in havuz.imap_unordered(_kos, isler):
                with kayit.open("a", encoding="utf-8") as f:
                    f.write(json.dumps(x) + "\n")
                print(f"  {x['kol']} {x['tohum']} {x['ad']:<22} PDR "
                      f"{x['pdr']:.6f} · {x['sure_s'] / 60:.0f} dk", flush=True)
    kayitlar = [json.loads(s) for s in
                kayit.read_text(encoding="utf-8").splitlines()]
    if KISA:
        for x in kayitlar:
            print(f"  duman: {x['kol']} {x['tohum']} {x['ad']} PDR "
                  f"{x['pdr']:.4f} · korunum {x['korunum'].get('gecerli')} · "
                  f"doğan {len(x['dogum'])} · teslim {len(x['teslim'])}")
        return 0
    return _analiz(kayitlar)


if __name__ == "__main__":
    raise SystemExit(main())
