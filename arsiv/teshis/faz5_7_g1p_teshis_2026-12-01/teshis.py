"""Faz 5.7 · G1-P'nin teşhisi — DESPARETE 6'nın karıştırıcısız, hareketsiz
kolda (statik-yok, yere toplama, tohum 1000) 292–293 s'deki kopma beyanı
kümesi. Sorular, K0 ve karar kuralı `beklenti.md`de (ölçmeden önce).

    PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1 py -3.11 -u \
        arsiv/teshis/faz5_7_g1p_teshis_2026-12-01/teshis.py \
        arsiv/teshis/faz5_7_kapanis_2026-11-30/kopya \
        > arsiv/teshis/faz5_7_g1p_teshis_2026-12-01/teshis.txt

Kod kökü (ilk argüman) 5.7'nin dondurulmuş kopyasıdır. Kaydedici yalnız
okur: B4'ün `Yol.guncelle` ve `Yol._beyan` yöntemleri sarmalanır, özgün
yöntemler değişmeden çağrılır. Ham kayıt bu klasörde `teshis.json`.
"""
from __future__ import annotations

import json
import math
import os
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

KOD = Path(sys.argv[1]).resolve()
BURASI = Path(__file__).resolve().parent
sys.path.insert(0, str(KOD))
os.environ["DESPARETE_DUNYA"] = "referans_2026"

from kalibrasyon import dunya_secimi as DS  # noqa: E402
from kalibrasyon.aodv_uygunluk import _fabrika  # noqa: E402
from kalibrasyon.evre_metrikleri_kapilari import _evre  # noqa: E402
from sim2.kosum.kosu import Kosu  # noqa: E402
from sim2.kosum.kurulum import kurulum_yap  # noqa: E402
from sim2.olcum.evre import ALFA, Evreler, _negatif_binom_esigi  # noqa: E402
import protokoller.desparete6_yol as Y  # noqa: E402
from protokoller.desparete6_bag import KULLANILMAZ  # noqa: E402

TOHUM = 1000
# K0: G1p.txt'teki satır (`../faz5_7_kapanis_2026-11-30/G1p.txt`, KAYIT).
BEKLENEN = {"pdr_temiz": 0.96675, "sok": -0.019916666666666694,
            "kova_ort": 0.06, "kova_var": 0.11757575757575757,
            "tespit": 143.0}

# ------------------------------------------------------------ kaydedici
_SON: dict[int, tuple] = {}                 # id(Yol) → (b1, b3) son kancada
KAYIT: dict[int, list[dict]] = defaultdict(list)
_ozgun_guncelle = Y.Yol.guncelle
_ozgun_beyan = Y.Yol._beyan


def _guncelle(self, t, b1, b2, b3):
    _SON[id(self)] = (b1, b3)
    return _ozgun_guncelle(self, t, b1, b2, b3)


def _guvenli(f, *a):
    try:
        return f(*a)
    except Exception as hata:              # silinmiş komşu vb.
        return f"yok ({type(hata).__name__})"


def _beyan(self, bilgi):
    ardil_once = self._beyan_ardil
    once = len(self.beyanlar)
    _ozgun_beyan(self, bilgi)
    yeni = [j for tip, j in self.beyanlar[once:] if tip == "kopma"]
    if not yeni:
        return
    b1, b3 = _SON[id(self)]
    t = self._simdi
    for j in yeni:
        x = bilgi.get(j)
        r = self._ilan.get(j)
        if x is None:
            sebep = "silindi"
        elif x.sinif is None:
            sebep = "kullanilmaz"
        elif x.bayat and not x.sonsuz:
            sebep = "omur"
        else:
            sebep = "KURALDISI"            # S5: kural 18'e uymayan beyan
        kayitli = b1.kayitli_mi(j)
        aralik = b1.aralik(j) if kayitli else None
        son_selam = b1.son_selam_t(j) if kayitli else None
        KAYIT[self.kimlik].append({
            "dugum": self.kimlik, "komsu": j, "t_yerel": t,
            "onceki_ardil_mi": j == ardil_once, "sebep": sebep,
            "b1_kayitli": kayitli, "ilan_kaydi_var": r is not None,
            "komsu_gecit_mi": j == self.gecit,
            "sinif": None if x is None else x.sinif,
            "M": None if x is None else x.M,
            "bayat": None if x is None else x.bayat,
            "sonsuz": None if x is None else x.sonsuz,
            "uyg": None if x is None else x.uyg,
            "ilan_yasi_s": None if r is None else t - r.t,
            "ilan_C": None if r is None else r.C,
            "aralik_s": aralik,
            "omur_siniri_s": (None if aralik is None
                              else self.d.ILAN_OMUR_KAT * aralik),
            "son_selamdan_s": None if son_selam is None else t - son_selam,
            "b3_durum": _guvenli(b3.durum, j),
            "b3_sebepler": str(_guvenli(b3.sebepler, j)),
            "b3_maliyet": str(_guvenli(b3.maliyet, j)),
            "yeni_ardil": self.ardil,
        })


Y.Yol.guncelle = _guncelle
Y.Yol._beyan = _beyan


def main() -> int:
    kfg = DS.konfig(kol="evre_kapi_p", senaryo="statik-yok", tohum=TOHUM,
                    trafik_deseni="yere_toplama")
    kur = kurulum_yap(kfg)
    t0 = time.perf_counter()
    Kosu(kur, _fabrika("desparete6", kfg)).kostur()
    sure = time.perf_counter() - t0
    bas, bitis = kfg.olcum_penceresi
    acilma = kfg.karistirici_baslangic_s
    s = _evre(kur, kfg)
    e = Evreler(kur.paket_defteri, bas, acilma, bitis)
    rd = kur.rota_defteri
    kopma_anlari = sorted(rd.beyan_anlari("kopma"))
    ort, var = e._kova_momentleri(kopma_anlari)

    print("=" * 78)
    print(f"G1-P TESHISI · desparete6 · statik-yok · yere toplama · tohum "
          f"{TOHUM} · kod {KOD.name} · {sure:.0f} s")
    print("=" * 78)

    # K0 — birebirlik
    olculen = {"pdr_temiz": s["pdr_temiz"], "sok": s["sok_derinligi"],
               "kova_ort": ort, "kova_var": var,
               "tespit": s["tespit_gecikmesi_s"]}
    k0 = all(olculen[a] == BEKLENEN[a] for a in BEKLENEN)
    print("\nK0 · birebirlik (G1p.txt ile):")
    for a in BEKLENEN:
        print(f"  {a:10} olculen {olculen[a]!r:>24} · beklenen "
              f"{BEKLENEN[a]!r:>24} · {'ayni' if olculen[a] == BEKLENEN[a] else 'FARKLI'}")
    kopmalar = [o for o in rd._olaylar if o.tip == "kopma"]
    defter = defaultdict(list)
    for o in kopmalar:
        defter[o.dugum].append(o)
    sayim_ayni = all(len(defter[d]) == len(KAYIT[d])
                     for d in set(defter) | set(KAYIT))
    print(f"  kaydedicinin kopma sayisi defterle dugum dugum ayni: "
          f"{'evet' if sayim_ayni else 'HAYIR'} "
          f"(defter {len(kopmalar)} · kayit "
          f"{sum(len(v) for v in KAYIT.values())})")
    print(f"  K0: {'GECERLI' if k0 and sayim_ayni else 'GECERSIZ'}")

    # Eşleştirme: düğüm başına sırayla.
    satirlar = []
    for d, olaylar in defter.items():
        for o, k in zip(olaylar, KAYIT[d]):
            if o.komsu != k["komsu"]:
                print(f"  ESLESME HATASI: dugum {d} defter {o.komsu} kayit "
                      f"{k['komsu']}")
            satirlar.append({**k, "t_s": o.t_s})
    satirlar.sort(key=lambda r: (r["t_s"], r["dugum"]))

    # S4 — eşik ve kovalar
    taranan = max(int((bitis - acilma) / 1.0), 1)
    esik = _negatif_binom_esigi(ort, var, ALFA / taranan)
    kova = Counter(int(math.floor(t)) for t in kopma_anlari)
    print(f"\nS4 · M4'un esigi: temiz kova ortalamasi {ort:.4f} · varyans "
          f"{var:.4f} · taranan {taranan} · kuyruk {ALFA / taranan:.2e} → "
          f"esik {esik} (kovada esikten FAZLA beyan tespit sayilir)")
    print(f"  kopma beyani: toplam {len(kopma_anlari)} · temizde "
          f"({bas:.0f}–{acilma:.0f} s) "
          f"{sum(1 for t in kopma_anlari if bas <= t < acilma)} · "
          f"{acilma:.0f} s'den sonra "
          f"{sum(1 for t in kopma_anlari if acilma <= t < bitis)}")
    dagilim = Counter(kova.values())
    print("  kova basina beyan (beyanli kovalar): "
          + " · ".join(f"{n} beyanli {c} kova" for n, c in sorted(dagilim.items())))
    print("  en kalabalik kovalar: " + " · ".join(
        f"[{k}, {k + 1}) {n}" for k, n in kova.most_common(8)))
    print("  sebebe gore (butun kosu): " + " · ".join(
        f"{a} {n}" for a, n in Counter(r["sebep"] for r in satirlar).most_common()))

    # S1–S2 — tespit kovası ve çevresi
    tespit = s["tespit_gecikmesi_s"]
    if tespit is None:
        print("\nTespit yok (K0'la celisir).")
        hedef = None
    else:
        hedef = int(acilma + tespit) - 1
        print(f"\nS1 · tespit kovasi [{hedef}, {hedef + 1}) s:")
    if hedef is not None:
        kume = [r for r in satirlar if hedef <= r["t_s"] < hedef + 1]
        print(f"  beyan {len(kume)} · dugum {len({r['dugum'] for r in kume})} "
              f"· ardil {len({r['komsu'] for r in kume})}")
        print("  ardila gore: " + " · ".join(
            f"{k} ({'gecit' if k == 0 else 'role'}) {n}"
            for k, n in Counter(r["komsu"] for r in kume).most_common()))
        print("  sebebe gore: " + " · ".join(
            f"{a} {n}" for a, n in Counter(r["sebep"] for r in kume).most_common()))
        print("\nS2 · beyanlar (t · dugum → ardil · sebep · onceki ardil mi · "
              "ilan yasi / omur siniri · son selamdan · aralik · B3 durumu, "
              "sebepler, maliyet · yeni ardil):")
        for r in [r for r in satirlar if hedef - 10 <= r["t_s"] < hedef + 5]:
            def f(v):
                return "—" if v is None else (f"{v:.2f}" if isinstance(v, float) else str(v))
            print(f"  {r['t_s']:8.3f} · {r['dugum']:>2} → {r['komsu']:>2} · "
                  f"{r['sebep']:<11} · {'evet' if r['onceki_ardil_mi'] else 'HAYIR'} · "
                  f"{f(r['ilan_yasi_s'])} / {f(r['omur_siniri_s'])} · "
                  f"{f(r['son_selamdan_s'])} · {f(r['aralik_s'])} · "
                  f"{r['b3_durum']}, {r['b3_sebepler']}, {r['b3_maliyet']} · "
                  f"{f(r['yeni_ardil'])}")
        # Kümenin en çok anılan ardılının kendi beyanları.
        if kume:
            kok = Counter(r["komsu"] for r in kume).most_common(1)[0][0]
            kendi = [r for r in satirlar
                     if r["dugum"] == kok and hedef - 15 <= r["t_s"] < hedef + 5]
            print(f"\n  en cok anilan ardil {kok}: kendi kopma beyanlari "
                  f"[{hedef - 15}, {hedef + 5}) s: "
                  + (" · ".join(f"{r['t_s']:.3f} → {r['komsu']} ({r['sebep']})"
                                for r in kendi) or "yok"))
        # Kurtarma: aynı (düğüm, komşu) için sonraki rota_kuruldu.
        kuruldu = [o for o in rd._olaylar if o.tip == "rota_kuruldu"]
        print("\n  kumedeki beyanlarin kurtarilmasi (rota_kuruldu'ya kadar):")
        for r in kume:
            sonra = [o.t_s for o in kuruldu
                     if o.dugum == r["dugum"] and o.komsu == r["komsu"]
                     and o.t_s >= r["t_s"]]
            print(f"    {r['dugum']:>2} → {r['komsu']:>2}: "
                  + (f"{min(sonra) - r['t_s']:.2f} s" if sonra else "kurtarilmadi"))

    # S3 — fizik
    print(f"\nS3 · fiziksel kopma sayaci (kahin, protokolden bagimsiz): "
          f"{rd._fiziksel_kopma}")

    # S5 — kurala uyum, kodun kendi koşullarından bağımsız kaynaklarla:
    # silindi ⇒ B1'de kayıt yok ya da ilan kaydı yok · kullanılmaz ⇒ B3'ün
    # durumu KULLANILMAZ · ömür ⇒ ilanın yaşı ömür sınırını aşmış (kendi
    # aralığımla korunmadıysa; hareketsiz karıştırıcısız kolda beklenmez).
    def uyar(r) -> bool:
        if not r["onceki_ardil_mi"]:
            return False
        if r["sebep"] == "silindi":
            return (not r["b1_kayitli"]) or (not r["ilan_kaydi_var"])
        if r["sebep"] == "kullanilmaz":
            return r["b3_durum"] == KULLANILMAZ
        if r["sebep"] == "omur":
            return (r["ilan_yasi_s"] is not None
                    and r["omur_siniri_s"] is not None
                    and r["ilan_yasi_s"] > r["omur_siniri_s"])
        return False
    kuraldisi = [r for r in satirlar if not uyar(r)]
    print(f"\nS5 · kural 18'e uymayan beyan (bagimsiz kaynaklarla): "
          f"{len(kuraldisi)} / {len(satirlar)}")
    for r in kuraldisi[:20]:
        print(f"  {r['t_s']:.3f} · {r['dugum']} → {r['komsu']} · {r['sebep']} · "
              f"B1 kayitli {r['b1_kayitli']} · ilan kaydi {r['ilan_kaydi_var']} · "
              f"B3 {r['b3_durum']} · yas {r['ilan_yasi_s']} / sinir "
              f"{r['omur_siniri_s']}")

    (BURASI / "teshis.json").write_text(json.dumps(
        {"tohum": TOHUM, "kod": str(KOD), "sure_s": round(sure, 1),
         "k0": {"olculen": olculen, "beklenen": BEKLENEN, "gecerli": k0,
                "sayim_ayni": sayim_ayni},
         "esik": esik, "kova_momentleri": [ort, var],
         "fiziksel_kopma": rd._fiziksel_kopma,
         "kopmalar": satirlar}, ensure_ascii=False, indent=1,
        default=str), encoding="utf-8")
    print("\nham kayit: teshis.json")
    return 0 if (k0 and sayim_ayni) else 1


if __name__ == "__main__":
    sys.exit(main())
