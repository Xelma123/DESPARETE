"""
K-259 (2 Aralık 2026) — iki kapsam duyarlılığı: alımda ek kayıp ve araç
seçenekleri.

🔴 ORTAK SORU: `ek_alim_kaybi_db` varsayılanda (0 dB) simülatörü bit bit
eskisi bırakıyor mu, verildiğinde İHA'dan İHA'ya ve karıştırıcıdan İHA'ya
gelen HER sinyali tam o kadar düşürüyor mu, ve kalibrasyon araçlarının
`--dugum` · `--ek-kayip` seçenekleri konfige doğru geçiyor mu? Beklenti
`arsiv/teshis/faz6_duyarlilik_2026-12-02/beklenti.md` §3.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import pytest

KOK = Path(__file__).resolve().parent.parent
if str(KOK) not in sys.path:
    sys.path.insert(0, str(KOK))

from sim2.cekirdek import kimlik as K  # noqa: E402
from sim2.cekirdek.degismezler import DegismezHatasi  # noqa: E402
from sim2.dunya.yerlesim import mesafe  # noqa: E402
from sim2.kanal.dunya import referans_2026  # noqa: E402
from sim2.kosum.kurulum import kurulum_yap  # noqa: E402
from sim2.kosum.sonuc import TEDAVI_ALANLARI  # noqa: E402
from sim2.yapilandirma.kokenler import KOKENLER  # noqa: E402
from sim2.yapilandirma.konfig import Konfig  # noqa: E402

EK_DB = 6.0
ORAN = 10.0 ** (-EK_DB / 10.0)
# Birincil hücre, kısa pencere, az düğüm (testin süresi için).
_BIRINCIL = dict(kol="t", senaryo="formasyon-surekli", tohum=1003,
                 tehdit_senaryosu="derin_sizma", trafik_deseni="yere_toplama",
                 dugum_sayisi=12, isinma_s=10.0, olcum_bitis_s=40.0,
                 kosu_bitis_s=50.0)


def _kur(ek_db: float = 0.0):
    return kurulum_yap(referans_2026(**_BIRINCIL, ek_alim_kaybi_db=ek_db))


def test_K259_varsayilan_SIFIR_ve_negatif_REDDEDILIR():
    assert Konfig(kol="t").ek_alim_kaybi_db == 0.0
    assert referans_2026(kol="t").ek_alim_kaybi_db == 0.0
    with pytest.raises(DegismezHatasi):
        Konfig(kol="t", ek_alim_kaybi_db=-1.0)
    with pytest.raises(DegismezHatasi):
        Konfig(kol="t", ek_alim_kaybi_db=math.inf)


def test_K259_varsayilanda_yavas_kayip_BIT_BIT_eskisi():
    kur = _kur()
    y = kur.kanal.yayilim
    top = kur.topoloji
    for i, j in ((1, 2), (2, 1), (0, 3), (4, 5)):
        a, b = top.konum(i, 12.0), top.konum(j, 12.0)
        eski = (y.yol_kaybi_db(mesafe(a, b)) + y.bag_anten_kaybi_db(a, b)
                + y.golgeleme_db(i, j, a, b)
                - kur.konfig.alici_anten_kazanci_dbi)
        assert y.yavas_kayip_db(i, j, a, b) == eski


def test_K259_her_alimda_TAM_X_dB_dusuk_IHA_ve_KARISTIRICI():
    sifir, ekli = _kur(0.0), _kur(EK_DB)
    # İHA'dan İHA'ya: yavaş kayıp X dB fazla, anlık sinyal 10^(−X/10) katı
    # (sönümleme aynı tohumda aynı; hash alanları protokolden ve ayardan
    # bağımsız).
    for i, j in ((1, 2), (3, 0), (5, 4)):
        for t in (12.0, 160.5):
            a0, b0 = sifir.topoloji.konum(i, t), sifir.topoloji.konum(j, t)
            a1, b1 = ekli.topoloji.konum(i, t), ekli.topoloji.konum(j, t)
            assert (a0, b0) == (a1, b1)
            assert ekli.kanal.yayilim.yavas_kayip_db(i, j, a1, b1) == \
                pytest.approx(sifir.kanal.yayilim.yavas_kayip_db(
                    i, j, a0, b0) + EK_DB, abs=1e-9)
            assert ekli.kanal.girisim.sinyal_w(i, j, t) == pytest.approx(
                ORAN * sifir.kanal.girisim.sinyal_w(i, j, t), rel=1e-9)
    # Karıştırıcıdan İHA'ya: açık dönemde (ilk açılış 150 s) aynı oran.
    acik = sifir.konfig.karistirici_baslangic_s + 0.5
    for j in range(_BIRINCIL["dugum_sayisi"]):
        p0 = sifir.kanal.karistirici.alinan_guc_w(
            j, sifir.topoloji.konum(j, acik), acik)
        p1 = ekli.kanal.karistirici.alinan_guc_w(
            j, ekli.topoloji.konum(j, acik), acik)
        assert p0 > 0.0
        assert p1 == pytest.approx(ORAN * p0, rel=1e-9)


def test_K259_TEDAVI_ekseni_kurulum_hashine_GIRMEZ():
    assert "ek_alim_kaybi_db" in TEDAVI_ALANLARI
    assert KOKENLER["ek_alim_kaybi_db"][0] == "TEDAVI"
    s0 = referans_2026(kol="t").sozluk()
    s1 = referans_2026(kol="t", ek_alim_kaybi_db=EK_DB).sozluk()
    assert K.kurulum_hash(s0, TEDAVI_ALANLARI) == \
        K.kurulum_hash(s1, TEDAVI_ALANLARI)
    assert K.tedavi_hash(s0, TEDAVI_ALANLARI) != \
        K.tedavi_hash(s1, TEDAVI_ALANLARI)


def _temiz_ortam(monkeypatch, DS):
    # 🔒 Önce `setenv` (geri alma kaydı için; `test_kosum.py`'deki notlar).
    for ad in (DS.ORTAM, DS.ALAN_ORTAM, DS.DUGUM_ORTAM, DS.EK_KAYIP_ORTAM):
        monkeypatch.setenv(ad, "x")
        monkeypatch.delenv(ad)


def test_K259_arac_secenekleri_DUGUM_ve_EK_KAYIP_konfige_gecer(monkeypatch):
    from kalibrasyon import dunya_secimi as DS
    _temiz_ortam(monkeypatch, DS)
    # Seçenek yokken araç birebir eskisi: başlık ve etiket değişmez.
    assert DS.konfig(kol="t").dugum_sayisi == Konfig(kol="t").dugum_sayisi
    assert DS.kapsam_ozeti() == "DUNYA: olcek_1_50"
    argv = ["arac", "--dunya", "referans_2026", "--dugum", "60",
            "--ek-kayip", "12", "aile_tarama"]
    assert DS.secimi_oku(argv) == "referans_2026"
    assert argv == ["arac", "aile_tarama"]
    k = DS.konfig(kol="t")
    assert (k.dunya, k.dugum_sayisi, k.ek_alim_kaybi_db) == \
        ("referans_2026", 60, 12.0)
    # Aracın kendi açık değeri ortamı ezer (tarama kendi ızgarasını korur).
    assert DS.konfig(kol="t", dugum_sayisi=20).dugum_sayisi == 20
    assert DS.konfig(kol="t", ek_alim_kaybi_db=6.0).ek_alim_kaybi_db == 6.0
    assert DS.etiket("a") == "a_referans_2026_dugum60_ek12db"
    assert DS.kapsam_ozeti() == \
        "DUNYA: referans_2026 · dugum=60 · ek_alim_kaybi_db=12.0"
    # Eski dünyada da geçerli.
    monkeypatch.setenv(DS.ORTAM, "olcek_1_50")
    assert DS.konfig(kol="t").ek_alim_kaybi_db == 12.0
    assert DS.etiket("a") == "a_dugum60_ek12db"


def test_K259_arac_secenekleri_GECERSIZ_degeri_reddeder(monkeypatch):
    from kalibrasyon import dunya_secimi as DS
    _temiz_ortam(monkeypatch, DS)
    with pytest.raises(DegismezHatasi):
        DS.secimi_oku(["arac", "--ek-kayip", "-3"])
    with pytest.raises(DegismezHatasi):
        DS.secimi_oku(["arac", "--dugum", "1"])
