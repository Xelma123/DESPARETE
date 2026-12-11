"""
`analiz/` — ön-kaydın analiz planı (`v2/06` §0.4, §7) · K-184.

Sınanan: Wilcoxon (kesin/yaklaşık, NaN tuzağı), Holm, δ, GA, hüküm, güç,
eşleştirme kimlik denetimi ve ham ikinci gerçekleme — sonuncusu GERÇEK bir
koşu satırında simülatörün kendi sayılarına karşı.
"""

from __future__ import annotations

import ast
import copy
import math
import pathlib
import sys

import pytest

KOK = pathlib.Path(__file__).resolve().parent.parent
if str(KOK) not in sys.path:
    sys.path.insert(0, str(KOK))

from analiz.istatistik import (AnalizHatasi, delta_esigi, guc_egrisi,  # noqa: E402
                               holm, hukum, mde80, ortalama_fark_ga,
                               wilcoxon_eslestirilmis)
from analiz.satir import eslestir, gecerli_suz, ham_denetimi, yuzdelik  # noqa: E402


# --------------------------------------------------------------- mimari
def test_analiz_SIMULATORDEN_HICBIR_SEY_ice_aktarmaz():
    """`olcum/metrikler.py` başlığı: `analiz/` JSONL üzerinde çalışır."""
    for dosya in (KOK / "analiz").glob("*.py"):
        agac = ast.parse(dosya.read_text(encoding="utf-8"))
        for dugum in ast.walk(agac):
            if isinstance(dugum, ast.Import):
                adlar = [a.name for a in dugum.names]
            elif isinstance(dugum, ast.ImportFrom):
                adlar = [dugum.module or ""]
            else:
                continue
            for ad in adlar:
                assert not ad.split(".")[0] in ("sim2", "protokoller",
                                                "kalibrasyon"), (dosya, ad)


# ------------------------------------------------------------ Wilcoxon
def test_wilcoxon_KESIN_dagilim_bilinen_deger():
    """On pozitif fark, bağsız: çift yönlü kesin p = 2 / 2¹⁰."""
    s = wilcoxon_eslestirilmis([float(i) for i in range(1, 11)], [0.0] * 10)
    assert s.yontem == "kesin" and s.p == pytest.approx(2 / 2 ** 10)
    assert s.ort_fark == pytest.approx(5.5)


def test_wilcoxon_BAGDA_yaklasik():
    s = wilcoxon_eslestirilmis([1.0, 1.0, 2.0, -1.0, 3.0], [0.0] * 5)
    assert s.yontem == "yaklasik" and 0.0 < s.p <= 1.0


def test_NAN_TUZAGI_tum_sifir_farklar_p_BIR_ve_holm_NAN_ALMAZ():
    s = wilcoxon_eslestirilmis([0.5] * 40, [0.5] * 40)
    assert s.tum_sifir and s.p == 1.0 and s.yontem == "tum_sifir"
    with pytest.raises(AnalizHatasi):
        holm([0.01, float("nan"), 0.2])
    with pytest.raises(AnalizHatasi):
        wilcoxon_eslestirilmis([1.0, float("nan")], [0.0, 0.0])


# ---------------------------------------------------------------- Holm
def test_holm_BILINEN_ornek_ve_MONOTON():
    assert holm([0.01, 0.04, 0.03]) == pytest.approx([0.03, 0.06, 0.06])
    assert holm([0.5, 0.9]) == pytest.approx([1.0, 1.0])
    d = holm([0.001, 0.2, 0.01, 0.04])
    sirali = sorted(zip([0.001, 0.2, 0.01, 0.04], d))
    assert all(a[1] <= b[1] for a, b in zip(sirali, sirali[1:]))


# ------------------------------------------------------- δ · GA · hüküm
def test_delta_EN_GURULTULU_cift_ve_formul():
    d = {"a": [0.0, 0.02], "b": [0.0, 0.10]}
    sd = math.sqrt(((0.05) ** 2 + (0.05) ** 2) / 1)
    assert delta_esigi(d, 40) == pytest.approx(2 * sd / math.sqrt(40))


def test_GA_TOHUMLA_belirlenimci_ve_ORTALAMAYI_kapsar():
    x = [0.8 + 0.01 * (i % 7) for i in range(40)]
    y = [0.75 + 0.01 * (i % 5) for i in range(40)]
    a = ortalama_fark_ga(x, y, tohum=3)
    assert a == ortalama_fark_ga(x, y, tohum=3)
    assert a[1] <= a[0] <= a[2]


@pytest.mark.parametrize("p, fark, kapi, beklenen", [
    (0.01, 0.06, True, "ustun"), (0.01, 0.05, True, "ustun"),
    (0.01, 0.06, False, "fark_var_mekanizmaya_baglanamadi"),
    (0.01, 0.02, True, "ayirt_edilemedi"), (0.01, 0.02, False, "ayirt_edilemedi"),
    (0.01, -0.06, True, "asagi"), (0.01, -0.06, False, "asagi"),
    (0.20, 0.06, True, "ayirt_edilemedi"), (0.20, 0.06, False, "ayirt_edilemedi")])
def test_HUKUM_tablosu(p, fark, kapi, beklenen):
    """`v2/06` §0.4.6'nın birleşik tablosu (K-264), eşik δ = 0,05 burada
    yalnız örnek değer. Kapı geçmeyen sayısal üstünlük "ayırt edilemedi"
    değil, §0.4.5'in hükmüdür; eşiğe eşit fark eşiği geçer (≥)."""
    assert hukum(p, fark, 0.05, kapi) == beklenen


# ----------------------------------------------------------------- güç
def test_GUC_merkezlenmemis_gurultuyu_REDDEDER_ve_egri_ARTAR():
    with pytest.raises(AnalizHatasi):
        guc_egrisi([0.1, 0.2, 0.3], 10, [0.0])
    g = [(-1) ** i * 0.01 * (1 + i % 3) for i in range(20)]
    ort = sum(g) / len(g)
    g = [v - ort for v in g]
    egri = guc_egrisi(g, 40, [0.0, 0.01, 0.05], b=300, tohum=1)
    assert egri[0.0] <= 0.05 and egri[0.05] == 1.0
    assert egri[0.0] <= egri[0.01] <= egri[0.05]
    assert mde80({0.0: 0.0, 0.02: 0.6, 0.04: 1.0}) == pytest.approx(0.03)
    assert mde80({0.0: 0.0, 0.02: 0.5}) is None


# ----------------------------------------------------------- eşleştirme
def _satir(tohum, deger, arac="a", kurulum="k", evren=None, gecerli=True):
    return {"kimlik": {"tohum": tohum, "protokol": "p", "arac_hash": arac,
                       "kurulum_hash": kurulum,
                       "evren_hash": evren or f"e{tohum}"},
            "konfig": {"senaryo": "s", "tehdit_senaryosu": "t",
                       "trafik_deseni": "d"},
            "korunum": {"gecerli": gecerli, "korunum_tamam": gecerli},
            "metrikler": {"pdr_pencere": deger}}


def test_ESLESTIRME_kimlik_denetimi_SESSIZ_GECMEZ():
    a = [_satir(t, 0.9) for t in range(3)]
    b = [_satir(t, 0.8) for t in range(3)]
    t, x, y, dusen = eslestir(a, b, "metrikler.pdr_pencere")
    assert t == [0, 1, 2] and x == [0.9] * 3 and dusen == []
    with pytest.raises(AnalizHatasi):
        eslestir(a, [_satir(0, 0.8, arac="b")], "metrikler.pdr_pencere")
    with pytest.raises(AnalizHatasi):
        eslestir(a, [_satir(0, 0.8, evren="baska")], "metrikler.pdr_pencere")
    with pytest.raises(AnalizHatasi):
        eslestir(a, [_satir(0, None)], "metrikler.pdr_pencere")
    g, d = gecerli_suz([_satir(0, 0.9), _satir(1, 0.9, gecerli=False)])
    assert len(g) == 1 and d[0]["tohum"] == 1


# ---------------------------------------------- ham — İKİNCİ GERÇEKLEME
def test_HAM_denetimi_GERCEK_satirda_SIMULATORLE_birebir():
    """Kısa bir gerçek koşu: `ham`dan yeniden üretilen pencere PDR'si,
    gecikme yüzdelikleri ve görev teslim oranı satırdakiyle TAM eşit."""
    sys.path.insert(0, str(KOK / "tests2"))
    from test_kosum import _kos                       # noqa: E402
    from sim2.kosum.sonuc import sonuc_satiri         # noqa: E402
    kur, kosu = _kos("bagimsiz-yok", "enyakin", bitis=5.0,
                     kayip_dugum_sayisi=4, kayip_bas_s=1.5, kayip_bitis_s=3.5)
    satir = sonuc_satiri(kur, kosu.dugumler, "en_yakin_kimlik")
    sonuc = ham_denetimi(satir)
    assert set(sonuc) >= {"pdr_pencere", "gecikme_p95_s_pencere",
                          "gorev_teslim_orani_pencere"}
    for ad, (sat, ham, tutuyor) in sonuc.items():
        assert tutuyor, (ad, sat, ham)
    assert satir["metrikler"]["pdr_pencere"] > 0.0, "test boş değil"
    bozuk = copy.deepcopy(satir)
    bozuk["ham"]["teslim_dogum_s"] = []
    assert not ham_denetimi(bozuk)["pdr_pencere"][2]


def test_yuzdelik_IKINCI_gerceklemesi_metriklerle_AYNI():
    from sim2.olcum.metrikler import yuzdelik as asil
    ornek = [0.3, 0.1, 0.7, 0.2, 0.9, 0.4, 0.05]
    for p in (0, 50, 95, 99, 100):
        assert yuzdelik(ornek, p) == asil(ornek, p)
    assert yuzdelik([], 50) is None


# ------------------------------------------------------ hücre koşucusu
def test_HUCRE_aile2_tablosu_HUKUM_ve_HOLM():
    """K-189: özgün her rakipten tutarlı biçimde iyiyse üstün; mekanizma
    kapısı geçmezse "fark var, mekanizmaya bağlanamadı" (`v2/06` §0.4.5,
    birleşik tablo §0.4.6, K-264; ilk hâli "ayırt edilemedi" diyordu); δ
    geliştirme farklarından."""
    from analiz.hucre import aile2_tablosu, delta_gelistirme
    tohumlar = range(2000, 2040)

    def kol(taban, egim):
        return [_satir(t, taban + egim * ((t * 7) % 5) / 100.0)
                for t in tohumlar]
    ozgun = kol(0.80, 1.0)
    rakip = {"aodv": kol(0.70, 1.0), "olsrv2": kol(0.72, 1.0),
             "jarmrout": kol(0.69, 1.0)}
    gelistirme = {ad: [_satir(t, 0.70 + ((t * 3 + i) % 4) / 100.0)
                       for t in range(1100, 1120)]
                  for i, ad in enumerate(("aodv", "olsrv2", "jarmrout"))}
    delta = delta_gelistirme(gelistirme, "metrikler.pdr_pencere", 40)
    assert 0.0 < delta < 0.05
    tablo = aile2_tablosu(ozgun, rakip, "metrikler.pdr_pencere", delta, True)
    assert [s.rakip for s in tablo] == ["aodv", "jarmrout", "olsrv2"]
    assert all(s.hukum == "ustun" and s.p_holm >= s.p for s in tablo)
    kapisiz = aile2_tablosu(ozgun, rakip, "metrikler.pdr_pencere", delta,
                            False)
    assert all(s.hukum == "fark_var_mekanizmaya_baglanamadi" for s in kapisiz)


# --------------------------------- K-222 · açık evre PDR'si ve fark-içinde-fark
def test_K222_DONEM_PDR_evre_sozluguyle_BIREBIR():
    """Satırın `ham`ından açık/sessiz dönem PDR'si — simülatörün evre
    sözlüğüyle TAM eşit (ikinci gerçekleme); bozulunca ham denetimi konuşur."""
    sys.path.insert(0, str(KOK / "tests2"))
    from test_evre import _defter, _duzgun

    from sim2.olcum.evre import evre_sozlugu
    from sim2.olcum.rota_olaylari import RotaDefteri
    dogum = _duzgun(hiz_hz=10.0)
    acik_mi = lambda t: t >= 150.0 and ((t - 150.0) % 30.0) < 15.0
    teslim = [k for k, t in dogum if (k % 3 if acik_mi(t) else k % 10)]
    d = _defter(dogum, teslim)
    e = evre_sozlugu(d, RotaDefteri(), bas_s=50.0, acilma_s=150.0,
                     bitis_s=320.0, gecikme_p99_s=0.001, cizelge=(15.0, 15.0))
    ham = d.ham_sozluk()
    satir = {"kapsam": {"olcum_penceresi_s": [50.0, 320.0]},
             "konfig": {"karistirici_baslangic_s": 150.0},
             "metrikler": {"evre_cizelge_s": [15.0, 15.0],
                           "pdr_acik": e["pdr_acik"],
                           "pdr_sessiz": e["pdr_sessiz"],
                           "pdr_pencere": None},
             "ham": {k: list(v) if isinstance(v, tuple) else v
                     for k, v in ham.items()}}
    sonuc = ham_denetimi(satir)
    assert sonuc["pdr_acik"][2] and sonuc["pdr_sessiz"][2], sonuc
    assert sonuc["pdr_acik"][0] < sonuc["pdr_sessiz"][0]
    from analiz.satir import donem_pdr
    assert donem_pdr(satir, True, cizelge=(15.0, 15.0)) == e["pdr_acik"]


def test_K246_GECIKME_TAVANI_ON_KAYITLI():
    """Gecikme tavanının eşikleri ön-kayıtlıdır (K-246): ana 5 s (ArduPilot
    GCS failsafe, MAVLink 4–5 kaçan heartbeat), duyarlılık 3,5 s
    (QGroundControl) ve 10 s (PX4). Değişirse yeni K kaydı ve `06` §10."""
    from analiz.satir import GECIKME_TAVANI_DUYARLILIK_S, GECIKME_TAVANI_S
    assert GECIKME_TAVANI_S == 5.0
    assert GECIKME_TAVANI_DUYARLILIK_S == (3.5, 10.0)


def test_DD03_GECIKME_TAVANLI_PDR_ACIK():
    """DD-03 (K-242): tavan verilince yalnız gecikmesi tavanı aşmayan
    teslimler sayılır; tavansız hâl birincil metrikle aynı."""
    from analiz.satir import donem_pdr, donem_sayim
    satir = {"kapsam": {"olcum_penceresi_s": [50.0, 320.0]},
             "konfig": {"karistirici_baslangic_s": 150.0},
             "metrikler": {"evre_cizelge_s": [15.0, 15.0]},
             "ham": {"dogum_s": [151.0, 152.0, 160.0, 170.0],
                     "teslim_dogum_s": [151.0, 152.0, 170.0],
                     "teslim_gecikmeleri_s": [0.5, 3.0, 1.0]}}
    assert donem_sayim(satir) == (2, 3)
    assert donem_sayim(satir, tavan_s=60.0) == (2, 3)
    assert donem_sayim(satir, tavan_s=2.0) == (1, 3)
    assert donem_pdr(satir, tavan_s=0.4) == 0.0
    assert donem_pdr(satir, acik=False, tavan_s=2.0) == 1.0
    with pytest.raises(AnalizHatasi):
        donem_sayim(satir, tavan_s=0.0)


def _did_satiri(tohum, sayim, cizelge=(15.0, 15.0), arac="a",
                acilma=150.0, evren=None, kurulum="k"):
    s = _satir(tohum, 0.5, arac=arac, kurulum=kurulum, evren=evren)
    s["konfig"]["karistirici_baslangic_s"] = acilma
    s["kapsam"] = {"olcum_penceresi_s": [50.0, 320.0]}
    if cizelge is not None:
        s["metrikler"]["evre_cizelge_s"] = list(cizelge)
    s["turetilen_sayim"] = sayim
    return s


def test_K222_FARK_ICINDE_FARK_karistirmaya_ozgu_kazanci_AYIRIR(monkeypatch):
    """Özgün protokol her hücrede rakipten 0,10 iyi (karıştırmadan bağımsız
    üstünlük) → DiD tam sıfır; birincilde ek kazanç → DiD > 0 ve anlamlı.
    DD-08 (K-242): DiD sayılardan kesirle — sıfır vaka tam sıfırdır."""
    from analiz import hucre as H
    from analiz.hucre import fark_icinde_fark_tablosu

    monkeypatch.setattr(H, "donem_sayim",
                        lambda s, acik=True, cizelge=None, **_: s["turetilen_sayim"])
    monkeypatch.setattr(H, "donem_pdr", lambda s, acik=True, cizelge=None, **_:
                        s["turetilen_sayim"][0] / s["turetilen_sayim"][1])
    tohumlar = range(2000, 2040)
    g = lambda t: (t * 7) % 5

    def kol(fn, ikiz=False):
        return [_did_satiri(t, (fn(t), 997),
                            cizelge=None if ikiz else (15.0, 15.0),
                            kurulum="ki" if ikiz else "kb")
                for t in tohumlar]
    D_b, R_b = kol(lambda t: 601 + g(t)), kol(lambda t: 501 + g(t))
    D_i = kol(lambda t: 901 + g(t), ikiz=True)
    R_i = kol(lambda t: 801 + g(t), ikiz=True)
    sifir = fark_icinde_fark_tablosu(D_b, {"aodv": R_b}, D_i, {"aodv": R_i})
    assert sifir[0].ort == 0.0 and sifir[0].yontem == "tum_sifir"
    assert sifir[0].p_holm == 1.0
    D_b2 = kol(lambda t: 651 + g(t) + (t * 3) % 4)
    ozgu = fark_icinde_fark_tablosu(D_b2, {"aodv": R_b}, D_i, {"aodv": R_i},
                                    (15.0, 15.0))
    assert ozgu[0].ort > 0.04 and ozgu[0].p_holm < 0.05


def test_DD08_FARK_ICINDE_FARK_birincil_ve_ikizin_UYUMUNU_denetler(
        monkeypatch):
    """DD-08 (K-242): farklı kod, açılma anı, çizelge ya da paket evreniyle
    koşulmuş ikiz kabul edilmez."""
    from analiz import hucre as H
    from analiz.hucre import fark_icinde_fark_tablosu

    monkeypatch.setattr(H, "donem_sayim",
                        lambda s, acik=True, cizelge=None, **_: s["turetilen_sayim"])
    monkeypatch.setattr(H, "donem_pdr", lambda s, acik=True, cizelge=None, **_:
                        s["turetilen_sayim"][0] / s["turetilen_sayim"][1])
    tohumlar = range(2000, 2010)

    def kol(n, ikiz=False, **ek):
        return [_did_satiri(t, (n + t % 3, 100),
                            cizelge=None if ikiz else (15.0, 15.0),
                            kurulum="ki" if ikiz else "kb", **ek)
                for t in tohumlar]
    D_b, R_b = kol(60), kol(50)
    D_i, R_i = kol(90, True), kol(80, True)
    assert fark_icinde_fark_tablosu(D_b, {"aodv": R_b}, D_i, {"aodv": R_i})
    for ikiz_D, ikiz_R in ((kol(90, True, arac="b"), kol(80, True, arac="b")),
                           (kol(90, True, acilma=100.0),
                            kol(80, True, acilma=100.0)),
                           (kol(90, True, evren="baska"),
                            kol(80, True, evren="baska"))):
        with pytest.raises(AnalizHatasi):
            fark_icinde_fark_tablosu(D_b, {"aodv": R_b}, ikiz_D,
                                     {"aodv": ikiz_R})
    with pytest.raises(AnalizHatasi):
        fark_icinde_fark_tablosu(D_b, {"aodv": R_b}, D_i, {"aodv": R_i},
                                 (20.0, 10.0))


# ----------------------------------------- K-269 · kontrol yükünün ana ölçüsü
def test_K269_KONTROL_PAYLARI_elle_hesapla_ve_RET():
    """Ana ölçü protokolün kendi yükü (iletileri + veri başlığı), MAC onayları
    ayrı; payda veri + kontrol kanal süresi. Tutarsız sayaç ve beacon
    gönderen satır sessiz geçmez."""
    from analiz.satir import kontrol_paylari
    s = {"kontrol_airtime_s_pencere": 10.0, "kontrol_cerceve_pencere": 300.0,
         "kontrol_iletim_pencere": 100.0, "veri_baslik_airtime_s_pencere": 1.0,
         "veri_airtime_s_pencere": 90.0, "beacon_gonderilen": 0.0}
    p = kontrol_paylari(s, onay_sure_s=0.02)       # 200 onay × 0,02 = 4 s
    assert p["onay"] == pytest.approx(4.0 / 100.0)
    assert p["protokol"] == pytest.approx((10.0 - 4.0 + 1.0) / 100.0)
    assert p["toplam"] == pytest.approx(11.0 / 100.0)
    assert p["protokol"] + p["onay"] == pytest.approx(p["toplam"])
    for bozuk in ({**s, "kontrol_cerceve_pencere": 50.0},
                  {**s, "beacon_gonderilen": 3.0}):
        with pytest.raises(AnalizHatasi):
            kontrol_paylari(bozuk, onay_sure_s=0.02)
    with pytest.raises(AnalizHatasi):                # onay süresi çok uzun
        kontrol_paylari(s, onay_sure_s=1.0)


def test_K269_KONTROL_PAYLARI_GERCEK_satirda_TUTARLI():
    """K-259'un referans koşularında (DESPARETE 6 ve Babel, 1200–1207):
    payda bütün koşuda toplam gönderim süresine BİREBİR eşit; onay süresi
    referans dünyanın onay çerçevesinden; protokol + onay = toplam."""
    import json
    from analiz.satir import kontrol_paylari
    from sim2.kanal.cerceve import cerceve_kur
    from sim2.kanal.dunya import referans_2026
    onay_s = cerceve_kur(referans_2026(kol="formasyon"), "onay").sure_s
    d = KOK / "arsiv" / "teshis" / "faz6_duyarlilik_2026-12-02"
    for ad in ("kayit_ref_tam.json", "kayit_ref_babel.json"):
        for r in json.loads((d / ad).read_text(encoding="utf-8"))["sonuc"]:
            s = r["sayaclar"]
            tum = kontrol_paylari(s, onay_s, pencere=False)
            # Kayıttaki gönderim süresi üç ondalığa yuvarlanır.
            assert tum["toplam"] == pytest.approx(
                (s["kontrol_airtime_s"] + s["veri_baslik_airtime_s"])
                / r["enerji_s"]["enerji_gonderim_s"], rel=1e-5)
            for p in (tum, kontrol_paylari(s, onay_s)):
                assert 0.0 < p["protokol"] < p["toplam"] < 1.0
                assert p["protokol"] + p["onay"] == pytest.approx(p["toplam"])


# ---------------------------------------------- K-272 · temas kaybının tanımı
def test_K272_TEMAS_KAYBI_elle_hesap_esikler_ve_RET():
    """Varış = doğum + gecikme; pencerenin iki ucu sınır; boşluk eşiği aşarsa
    kayıp `boşluk − eşik`. Komut akışı sayılmaz, pencere dışı varış sayılmaz;
    eşikler K-246'nın kaynaklarıyla aynı."""
    from analiz.satir import (TEMAS_ESIGI_DUYARLILIK_S, TEMAS_ESIGI_S,
                              temas_kaybi)
    assert TEMAS_ESIGI_S == 5.0 and TEMAS_ESIGI_DUYARLILIK_S == (3.5, 10.0)
    satir = {"kapsam": {"olcum_penceresi_s": [0.0, 100.0]},
             "ham": {"akis_siniflari": {"telemetri": (0, 1), "komut": (2,)},
                     "teslim_akis_kimlikleri": (0, 0, 0, 0, 2, 0),
                     "teslim_dogum_s": (9.0, 11.0, 19.5, 94.0, 50.0, 99.9),
                     "teslim_gecikmeleri_s": (1.0, 1.0, 0.5, 1.0, 0.1, 5.0)}}
    # Akış 0'ın varışları 10 · 12 · 20 · 95 (104,9 pencere dışında);
    # boşluklar 10 · 2 · 8 · 75 · 5 → 5 + 3 + 70 = 78 s, üç olay.
    # Akış 1 hiç varmadı: 100 s'lik boşluk → 95 s, bir olay.
    t = temas_kaybi(satir)
    assert t["akis"][0] == (pytest.approx(78.0), 3)
    assert t["akis"][1] == (pytest.approx(95.0), 1)
    assert 2 not in t["akis"]
    assert t["toplam_s"] == pytest.approx(173.0)
    assert t["iha_basina_s"] == pytest.approx(86.5)
    assert (t["kayip_yasayan"], t["olay"], t["iha"]) == (2, 4, 2)
    on = temas_kaybi(satir, esik_s=10.0)            # 10 s'lik boşluk aşmaz
    assert on["akis"][0] == (pytest.approx(65.0), 1)
    assert on["toplam_s"] == pytest.approx(65.0 + 90.0)
    bozuk = {**satir, "ham": {**satir["ham"], "akis_siniflari": None}}
    with pytest.raises(AnalizHatasi):
        temas_kaybi(bozuk)


# ------------------------------- ana deneyin analizi (10 Aralık 2026)
def test_YON_HUKMU_hukumun_SAYISAL_YARISI():
    """`yon_hukmu` = `hukum`un kapı sorulmadan önceki iki koşulu: "lehine"
    ⇔ üstün ya da fark var (kapısız); "aleyhine" ⇔ aşağı."""
    from analiz.istatistik import yon_hukmu
    for p in (0.001, 0.049, 0.05, 0.3):
        for fark in (-0.1, -0.0326, -0.01, 0.0, 0.02, 0.0326, 0.2):
            y = yon_hukmu(p, fark, 0.0326)
            for kapi in (True, False):
                h = hukum(p, fark, 0.0326, kapi)
                assert (y == "lehine") == (
                    h in ("ustun", "fark_var_mekanizmaya_baglanamadi"))
                assert (y == "aleyhine") == (h == "asagi")
    with pytest.raises(AnalizHatasi):
        yon_hukmu(float("nan"), 0.1, 0.0326)
    with pytest.raises(AnalizHatasi):
        yon_hukmu(0.01, 0.1, 0.0)


def test_K267_MEKANIZMA_KAPISI_anlamli_DUSUS_ister():
    """Aile 3 (`v2/06` §5.3): kapı, katman kapalıyken teslim ANLAMLI
    düşerse geçer; anlamlı ama ters yönlü fark ve sıfır fark geçirmez."""
    from analiz.hucre import mekanizma_kapisi
    tohumlar = range(2000, 2040)
    tam = [_satir(t, 0.70 + ((t * 7) % 5) / 100.0) for t in tohumlar]
    kapali = [_satir(t, 0.70 + ((t * 7) % 5) / 100.0 - 0.03
                     - ((t * 3) % 4) / 1000.0) for t in tohumlar]
    k = mekanizma_kapisi(tam, kapali, "metrikler.pdr_pencere")
    assert k.gecti and k.n == 40 and k.ort_fark > 0.0 and k.p < 0.05
    assert k.ga_alt <= k.ort_fark <= k.ga_ust
    ters = mekanizma_kapisi(kapali, tam, "metrikler.pdr_pencere")
    assert not ters.gecti and ters.p < 0.05 and ters.ort_fark < 0.0
    ayni = mekanizma_kapisi(tam, [dict(s) for s in tam],
                            "metrikler.pdr_pencere")
    assert not ayni.gecti and ayni.yontem == "tum_sifir"
    eksik = mekanizma_kapisi(tam, kapali[:-1] + [_satir(2039, 0.5,
                                                        gecerli=False)],
                             "metrikler.pdr_pencere")
    assert eksik.n == 39 and eksik.esi_dusen == (2039,)
    assert eksik.dislanan[0]["tohum"] == 2039


def test_K270_AILE1_kayip_farki_HOLM_m2(monkeypatch):
    """H1.1 (`v2/06` §5.1): kayıp = PDR_açık_ikiz − PDR_açık_birincil;
    AODV ↔ OLSRv2 ve AODV ↔ Babel testtir (Holm m = 2, eşik δ_DiD),
    OLSRv2 ↔ Babel betimleyicidir. Kayıp farkı fark-içinde-farkın aynı
    kesir hesabıyla."""
    from analiz import hucre as H
    from analiz.hucre import aile1_tablosu, kayip_dagilimi

    monkeypatch.setattr(H, "donem_sayim",
                        lambda s, acik=True, cizelge=None, **_: s["turetilen_sayim"])
    monkeypatch.setattr(H, "donem_pdr", lambda s, acik=True, cizelge=None, **_:
                        s["turetilen_sayim"][0] / s["turetilen_sayim"][1])
    tohumlar = range(2000, 2040)
    g = lambda t: (t * 7) % 5                                   # noqa: E731

    def kol(fn, ikiz=False):
        return [_did_satiri(t, (fn(t), 997),
                            cizelge=None if ikiz else (15.0, 15.0),
                            kurulum="ki" if ikiz else "kb")
                for t in tohumlar]
    # Kayıplar: AODV ve Babel ~0,10 (birebir aynı), OLSRv2 ~0,30.
    B = {"aodv": kol(lambda t: 801 + g(t)),
         "olsrv2": kol(lambda t: 601 + g(t) + (t * 3) % 4),
         "babel": kol(lambda t: 801 + g(t))}
    ikiz = {ad: kol(lambda t: 901 + g(t), ikiz=True) for ad in B}
    a_o, a_b, o_b = aile1_tablosu(B, ikiz, 0.0461)
    assert ((a_o.a, a_o.b), (a_b.a, a_b.b), (o_b.a, o_b.b)) == (
        ("aodv", "olsrv2"), ("aodv", "babel"), ("olsrv2", "babel"))
    assert a_o.ort < -0.15 and a_o.hukum == "farkli_kayip"
    assert a_o.p_holm == pytest.approx(min(1.0, 2.0 * a_o.p))
    assert a_b.ort == 0.0 and a_b.yontem == "tum_sifir"
    assert a_b.hukum == "ayirt_edilemedi" and a_b.p_holm == 1.0
    assert o_b.p_holm is None and o_b.hukum is None and o_b.ort > 0.15
    assert len(a_o.farklar) == 40
    tohum, kayip, dusen = kayip_dagilimi(B["olsrv2"], ikiz["olsrv2"])
    assert len(tohum) == 40 and dusen == ()
    assert sum(kayip) / len(kayip) == pytest.approx(
        sum((300 - (t * 3) % 4) / 997 for t in tohumlar) / 40)


def test_KESIRLE_esli_farklar_BAGLARI_KORUR():
    """±1/20 ve ±2/20 (paydalar aynı): ondalık çıkarma eşit büyüklükleri son
    basamakta ayırır (0,04999…93 ↔ 0,05000…44) ve Wilcoxon'un bağlarını
    bozar (W 16, p 0,776). Kesirle üretilen farklar tam eşittir: W 18,
    p tam 1,0 (W⁺ = W⁻). Fark-içinde-farkın yolu (DD-08) H2.x, mekanizma
    kapısı ve dayanıklılıkta da (10 Aralık 2026); ortalama ve GA aynı
    işlevlerle. Kesir ölçünün aynısı değilse sessiz geçmez."""
    from fractions import Fraction

    from analiz.hucre import aile2_tablosu, mekanizma_kapisi

    o = (-1, 1, -2, 2, -1, 1, -2, 2)

    def kol(pay):
        cikti = []
        for i, t in enumerate(range(2000, 2008)):
            s = _satir(t, pay(i) / 20)
            s["sayim"] = (pay(i), 20)
            cikti.append(s)
        return cikti

    D, O = kol(lambda i: 12), kol(lambda i: 12 + o[i])
    kesir = lambda s: Fraction(*s["sayim"])                    # noqa: E731
    ondalik = aile2_tablosu(D, {"olsrv2": O}, "metrikler.pdr_pencere",
                            0.0326, True)[0]
    tam = aile2_tablosu(D, {"olsrv2": O}, "metrikler.pdr_pencere", 0.0326,
                        True, kesir=kesir)[0]
    assert ondalik.p < 1.0                     # ondalığın bozduğu bağ
    assert (tam.p, tam.yontem, tam.hukum) == (1.0, "yaklasik",
                                              "ayirt_edilemedi")
    assert tam.farklar == tuple(float(Fraction(-v, 20)) for v in o)
    assert sorted({abs(f) for f in tam.farklar}) == [0.05, 0.1]
    assert tam.ort_fark == 0.0 and tam.ga_alt <= 0.0 <= tam.ga_ust
    kapi = mekanizma_kapisi(D, O, "metrikler.pdr_pencere", kesir=kesir)
    assert (kapi.p, kapi.gecti) == (1.0, False)
    # Tam sıfır: aynı sayılar tam sıfır fark, "tum_sifir".
    sifir = aile2_tablosu(D, {"aodv": kol(lambda i: 12)},
                          "metrikler.pdr_pencere", 0.0326, True,
                          kesir=kesir)[0]
    assert (sifir.yontem, sifir.p) == ("tum_sifir", 1.0)
    with pytest.raises(AnalizHatasi):         # kesir ölçünün aynısı değil
        aile2_tablosu(D, {"olsrv2": O}, "metrikler.pdr_pencere", 0.0326,
                      True, kesir=lambda s: Fraction(1, 3))
