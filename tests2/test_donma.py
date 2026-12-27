"""Taban protokollerin donması ve okunan gözlemin kökeni.

D-12: `protokol_hash` paket düzeyindedir, tek tek dosyaların değişmediğini
göstermez. Bu test protokol dosyalarının özetini sabitler; bir dosya değişirse
yeni bir K kaydı, U1 ve regresyon gerekir (`v2/04` §5).

Ana deneyden sonra yalnız yorumlar ve docstring'ler düzenlendi, tablodaki
özetler bu yüzden güncellendi. Kod `cd173c1`dekiyle aynıdır (docstring'siz AST
karşılaştırması).

D-16: protokol bir ölçüm alanını okumaya başlarsa mimari denetimi o alanın
köken kaydını DUYARSIZ bırakmaz. Kural ana deneyin protokollerine uygulanır
(K-273).
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

KOK = Path(__file__).resolve().parent.parent
if str(KOK) not in sys.path:
    sys.path.insert(0, str(KOK))

from sim2.cekirdek.kimlik import dosya_hash  # noqa: E402

# K-224: AOMDV-f (K-218), OLSR-d (K-223) ve koşum protokolleri.
DONMUS: dict[str, str] = {
    # K-249: AODV-k (K-243, K-244).
    "aodv.py": "cb20999a4c317e8cd50399a190fe496b",
    "aodv_bicim.py": "8af51294f64894804e5d78364ace8818",
    "olsr.py": "565d8bfebf2e73aea68c4abe2ab4e3df",
    "olsr_bicim.py": "a3e35b24a5149a4e009a2d002d53ec05",
    "aomdv.py": "cf8bc2fa11a8c464d4ead5a645c4be50",
    "aomdv_bicim.py": "5cafc58933ab552b27632ec123b710fb",
    "kosum_kosumu.py": "c27848b7bb5c7798aaf9b0aa60280116",
    # K-239: JarmRout-b (K-234), OLSRv2-b (K-236).
    "jarmrout.py": "59c82c60eb72eae9f3cea660935df8de",
    "jarmrout_bicim.py": "1fc37b3558d923d88f06951021ce7ab6",
    "olsrv2.py": "598c9732d5f9f305543e13b54c4481d1",
    "olsrv2_bicim.py": "3a0305d8f09bda93f3590992b3067e7f",
    "olsrv2_rfc5444.py": "ed80b3cefe2afb042033bf2255c8565f",
    # K-249: Babel-a (RFC 8966, babeld; K-244).
    "babel.py": "69c857d121076bbd4b5b1bb16783b4ef",
    "babel_bicim.py": "4e11373f4cd6325fb3c4a8bbbf1c6f3d",
    # K-256: DESPARETE 6.
    "desparete6.py": "73c5bcbd1a5d0ca712b2941cf750068f",
    "desparete6_bag.py": "5c27077abb4a953380c6963f2efe404b",
    "desparete6_bekletme.py": "bf85dc0d125d62101d7784edc235758b",
    "desparete6_bicim.py": "b2f06ab5194cff976677a46fcd71cb4a",
    "desparete6_iletim.py": "5c7bbf494314d566a9484a4dfe749381",
    "desparete6_kanit.py": "84e3a5811b5d7d43c23f79a31be504b3",
    "desparete6_komsu.py": "96b2f225e3c94ac0a6ae5d912b328054",
    "desparete6_kontrol.py": "1c880a1fcaf84c2f18353c98e28e507c",
    "desparete6_yol.py": "2d76c3cdc96fc2c94c9049e011ad6592",
}


def test_TABAN_PROTOKOLLER_DONMUS():
    degisen = sorted(ad for ad, h in DONMUS.items()
                     if dosya_hash(KOK / "protokoller" / ad) != h)
    assert not degisen, (
        f"donmuş taban protokol dosyası değişti: {degisen} — yeni K kaydı, "
        f"U1 ve regresyon gerekir; sonra bu tablo güncellenir")


def test_OKUNAN_GOZLEM_KOKENI_kapisi_ates_ediyor(tmp_path, monkeypatch):
    """Ana deneyin bir protokolü ya da `protokoller/` içinden içe aktardığı bir
    modül `kendi_konum` okursa `gps_dikey_sigma_m` DUYARSIZ kalamaz (K-273).
    Eski bir dosyanın okuması bulgu sayılmaz; ana deneyin modülü bulunamazsa
    bulgudur."""
    from kalibrasyon import mimari_denetimi as M
    from sim2.yapilandirma import kokenler
    for ad in ("gps_dikey_sigma_m", "rssi_olcum_sigma_db"):
        monkeypatch.setitem(kokenler.KOKENLER, ad, ("DUYARSIZ", "sınama"))
    p = tmp_path / "protokoller"
    p.mkdir()
    (p / "ana.py").write_text(
        "from protokoller.yardimci import f\n", encoding="utf-8")
    (p / "yardimci.py").write_text(
        "def f(gozlem):\n    return gozlem.kendi_konum\n", encoding="utf-8")
    (p / "eski.py").write_text(
        "def g(rssi_dbm):\n    return rssi_dbm\n", encoding="utf-8")
    monkeypatch.setattr(M, "KOK", tmp_path)
    monkeypatch.setattr(M, "ANA_DENEY_PROTOKOLLERI", ("ana",))
    monkeypatch.setattr(M, "bulgular", [])
    M.d17_okunan_gozlem_kokenleri()
    assert any("gps_dikey_sigma_m" in b for b in M.bulgular), M.bulgular
    assert not any("rssi_olcum_sigma_db" in b for b in M.bulgular), M.bulgular
    monkeypatch.setattr(M, "ANA_DENEY_PROTOKOLLERI", ("ana", "yok"))
    monkeypatch.setattr(M, "bulgular", [])
    M.d17_okunan_gozlem_kokenleri()
    assert any("protokoller/yok.py" in b for b in M.bulgular), M.bulgular


# --- RSSI ve dikey konum hatası (K-273) ---
@pytest.mark.parametrize("ad", ["aodv", "olsrv2", "babel", "desparete6"])
def test_K273_RSSI_ve_dikey_konum_hatasi_SATIRI_DEGISTIRMEZ(ad):
    """Ana deneyin dört protokolü `rssi_dbm`i ve `kendi_konum`u okumaz (K-273;
    D17 kodun yapısından denetler). Burada davranıştan sınanır: iki σ iki
    katına çıkınca sonuç satırı, koşunun kimliği ve iki σ dışında birebir
    aynıdır (karıştırıcılı küçük dünya, yere toplama, 20 s)."""
    import dataclasses
    import json

    from protokoller.aodv import AODV
    from protokoller.babel import Babel
    from protokoller.desparete6 import Desparete6
    from protokoller.olsrv2 import OLSRv2
    from sim2.kosum.kosu import Kosu
    from sim2.kosum.kurulum import kurulum_yap
    from sim2.kosum.sonuc import sonuc_satiri
    from test_kosum import _konfig
    sinif = {"aodv": AODV, "olsrv2": OLSRv2, "babel": Babel,
             "desparete6": Desparete6}[ad]

    def satir(k):
        kur = kurulum_yap(k)
        fab = ((lambda i: Desparete6(i, k.gecit)) if sinif is Desparete6
               else sinif)
        kosu = Kosu(kur, fab)
        kosu.kostur()
        s = sonuc_satiri(kur, kosu.dugumler, ad)
        s.pop("kimlik")
        return s

    taban = _konfig("statik-surekli", 1000, 20.0,
                    trafik_deseni="yere_toplama")
    iki = dataclasses.replace(
        taban, rssi_olcum_sigma_db=2 * taban.rssi_olcum_sigma_db,
        gps_dikey_sigma_m=2 * taban.gps_dikey_sigma_m)
    a, b = satir(taban), satir(iki)
    for alan in ("rssi_olcum_sigma_db", "gps_dikey_sigma_m"):
        assert b["konfig"][alan] == 2 * a["konfig"][alan] > 0
        del a["konfig"][alan], b["konfig"][alan]
    assert (json.dumps(a, sort_keys=True, default=str)
            == json.dumps(b, sort_keys=True, default=str))
