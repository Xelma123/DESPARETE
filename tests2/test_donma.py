"""Taban protokollerin donması ve okunan gözlemin kökeni (denetim 2026-10-08).

D-12: `protokol_hash` paket düzeyindedir — DESPARETE'nin bir dosyası değişince
taban protokol satırlarının kimliği de değişir, yani satır kimliği "taban
protokoller dondu" iddiasını kanıtlayamaz. Bu test dosyaların kendisini
bağlar: bir taban protokol dosyası değişirse kırılır ve yeni bir K kaydı,
U1 ve regresyon ister (`v2/04` §5). Değerler K-224'ün donmuş hâli; Faz 4b'nin
rakipleri (JarmRout-b · OLSRv2-b) K-239'da eklendi; AODV-k ve Babel-a
K-249'da (K-244 kuyruğu).

D-16: protokol bir ölçüm alanını okumaya başlarsa mimari denetimi o alanın
köken kaydını DUYARSIZ bırakmaz. K-273: kural ana deneyin protokollerine
uygulanır; RSSI ve dikey konum hatasının satırı değiştirmediği dört
protokolde davranıştan da sınanır.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

KOK = Path(__file__).resolve().parent.parent
if str(KOK) not in sys.path:
    sys.path.insert(0, str(KOK))

from sim2.cekirdek.kimlik import dosya_hash  # noqa: E402

# K-224 (10 Ekim 2026): AOMDV-f (K-218'den beri aynı) · OLSR-d (K-223)
# + koşum protokolleri. AODV K-249'da `AODV-k`ye geçti (aşağıda).
DONMUS: dict[str, str] = {
    # K-249 (17 Ekim 2026): `AODV-k` (K-243 · K-244) — ölçülen kopya
    # 1163f81 (K-244 kuyruğu) ile birebir; AODV-j'ninkiler 1d39ba7d · 73ba004b.
    "aodv.py": "70b5e9d2d57faee1405b060f78f1c586",
    "aodv_bicim.py": "8e36200e4375a460d7586ae14a090df2",
    "olsr.py": "f5a93933860a05221ee8866d6df455ed",
    "olsr_bicim.py": "b813f12cad77454da1e134af4a45c151",
    "aomdv.py": "3d2d037a012431b21ab1381e22d3882f",
    "aomdv_bicim.py": "ca9c20feaafb51dac524c9af14238a48",
    "kosum_kosumu.py": "e175ba6cc74a80a5cca9c7789ac39ac7",
    # K-239 (13 Ekim 2026): Faz 4b'nin rakipleri — JarmRout-b (K-234) ·
    # OLSRv2-b (K-236). Ölçülen kopya d3fd674 ile birebir.
    "jarmrout.py": "569dcc17f51a0607cef3d01a7f1753f1",
    "jarmrout_bicim.py": "7bc03996f72b77630cea67f348fbfbe4",
    "olsrv2.py": "d7ab18d98bb5df8854c65fa5de5ffc5a",
    "olsrv2_bicim.py": "70f2b15bb75888b5048db1ed59372420",
    "olsrv2_rfc5444.py": "f0ec7db0405cbbf355d3117c81484811",
    # K-249 (17 Ekim 2026): `Babel-a` (RFC 8966, hakem babeld; K-244) —
    # ölçülen kopya 1163f81 ile birebir.
    "babel.py": "bc71fcd06163355be67d5f538e8de9d1",
    "babel_bicim.py": "b5938c5d63bb2e6cd272952634f7698a",
    # K-256 (1 Aralık 2026): DESPARETE 6 (Faz 5.7'nin kapanışı) — büyük
    # ölçümdeki ve 5.7 kuyruğundaki hâli; ölçülen kopya 120ce15 ile birebir.
    "desparete6.py": "342f0f4fe0096f818207a213a1aa0a99",
    "desparete6_bag.py": "cf55831a8a0bb0f85ad8a4a442b3acf3",
    "desparete6_bekletme.py": "90cf3ba89aaec5e1c2b86e01746eefba",
    "desparete6_bicim.py": "926f2e4486e7372b7c99d8346fed6492",
    "desparete6_iletim.py": "5ac528c6dfab79296be0d4379638941f",
    "desparete6_kanit.py": "cf513dfd9b83d0ab73df211d69d32b30",
    "desparete6_komsu.py": "f268c4fa5e7d8b5252610accb6216bc2",
    "desparete6_kontrol.py": "1e3a965ff83115abcaa65ac2f85d35fb",
    "desparete6_yol.py": "50b8b590b11b085a2e887badc32b9d1d",
}


def test_TABAN_PROTOKOLLER_DONMUS():
    degisen = sorted(ad for ad, h in DONMUS.items()
                     if dosya_hash(KOK / "protokoller" / ad) != h)
    assert not degisen, (
        f"🔴 donmuş taban protokol dosyası değişti: {degisen} — yeni K kaydı, "
        f"U1 ve regresyon gerekir; sonra bu tablo güncellenir")


def test_OKUNAN_GOZLEM_KOKENI_kapisi_ates_ediyor(tmp_path, monkeypatch):
    """Ana deneyin bir protokolü — ya da onun `protokoller/` içinden içe
    aktardığı bir modül — `kendi_konum` okursa `gps_dikey_sigma_m` DUYARSIZ
    kalamaz. Ana deney dışındaki eski bir dosyanın okuması bilgi olarak
    basılır, bulgu sayılmaz; ana deneyin modülü bulunamazsa bulgu (K-273).
    Kapı kayıtların DUYARSIZ hâliyle sınanır, defterin durumundan bağımsız."""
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


# ---------------------------------- K-273 · RSSI ve dikey konum hatası
@pytest.mark.parametrize("ad", ["aodv", "olsrv2", "babel", "desparete6"])
def test_K273_RSSI_ve_dikey_konum_hatasi_SATIRI_DEGISTIRMEZ(ad):
    """`rssi_olcum_sigma_db` ve `gps_dikey_sigma_m` DUYARSIZ'dır (K-273): ana
    deneyin dört protokolünün hiçbiri `rssi_dbm`'i ve `kendi_konum`u okumaz
    (D17 bunu kodun yapısından denetler). Burada davranıştan: küçük dünyada
    (karıştırıcılı, yere toplama, 20 s) iki σ iki katına çıkınca sonuç
    satırı, koşunun kimliği ve iki σ'nın kendisi dışında birebir aynıdır."""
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
