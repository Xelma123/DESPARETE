"""DESPARETE 6 · B5 · iletim kararı — birim testleri
(`v2/bilesen/B5-ILETIM-KARARI.md` §13; madde numaraları test adlarında).
Madde 5 (geç bağlama) ile §12'nin simülatöre bağlı adımları (vazgeçme, tam
kilit) simülatörle uçtan uca sınamada (`test_desparete6.py`)."""

from __future__ import annotations

from dataclasses import fields

from protokoller.desparete6_bag import BagDurumu, OLAGAN, SON_CARE
from protokoller.desparete6_bekletme import (
    BEKLET, DUSUR, GONDER, Bekletme, Cevap)
from protokoller.desparete6_bicim import TAM, Degerler
from protokoller.desparete6_iletim import Iletim, Sonuc
from protokoller.desparete6_kanit import KaristirmaKaniti
from protokoller.desparete6_komsu import KomsuTablosu
from protokoller.desparete6_yol import O, S, Aday, Yol

D = Degerler()
GECIT = 0


class _B4:
    def __init__(self, ardil=None, sinif=O):
        self.ardil, self._s = ardil, sinif

    def aday_listesi(self):
        if self.ardil is None:
            return ()
        return (Aday(self.ardil, 150, self._s, True),)


# --- madde 1 ---------------------------------------------------------------
def test_1_telemetri_ardila_O_da_S_de():
    b5 = Iletim()
    gonder = Cevap(GONDER, None, False)
    assert b5.karar(True, _B4(4, O), gonder) == Sonuc(4, False, False)
    assert b5.karar(True, _B4(5, S), gonder) == Sonuc(5, False, False)
    assert b5.sayac["tel_ardil_O"] == 1 and b5.sayac["tel_ardil_S"] == 1


# --- madde 2 ---------------------------------------------------------------
def test_2_ardil_yokken_B7nin_karari():
    b5 = Iletim()
    assert b5.karar(True, _B4(), Cevap(BEKLET, None, False)) == Sonuc(
        None, True, False)
    assert b5.karar(True, _B4(), Cevap(DUSUR, None, True)) == Sonuc(
        None, False, True)                               # rota_gecersiz
    assert b5.karar(True, _B4(), Cevap(DUSUR, None, False)) == Sonuc(
        None, False, False)                              # hedef_yok
    assert b5.sayac["tel_aclik_beklet"] == 1
    assert b5.sayac["tel_aclik_dusur"] == 2


# --- madde 3 ---------------------------------------------------------------
def test_3_komutun_sonraki_atlamasi_B7den():
    b5 = Iletim()
    b4 = _B4(4, O)                                       # ardıl komutta kullanılmaz
    assert b5.karar(False, b4, Cevap(GONDER, 7, False)) == Sonuc(7, False, False)
    assert b5.karar(False, b4, Cevap(BEKLET, None, False)) == Sonuc(
        None, True, False)
    assert b5.karar(False, b4, Cevap(DUSUR, None, True)) == Sonuc(
        None, False, True)


# --- madde 4 ---------------------------------------------------------------
def test_4_tek_alici_kopya_ve_rota_yok():
    """Sonucun taşıdığı yalnız sonraki atlama, bekletme ve düşmenin
    sebebidir: kopya, sapma ve kaynak rotası alanı yoktur."""
    assert [f.name for f in fields(Sonuc)] == ["sonraki", "beklet",
                                               "rota_gecersiz"]
    b5 = Iletim()
    for ardil in (3, 4, 5):
        s = b5.karar(True, _B4(ardil, O), Cevap(GONDER, None, False))
        assert s.sonraki == ardil                        # ardıl dışında aday yok


# --- madde 6 ---------------------------------------------------------------
def test_6_sira_B4_guncellendikten_sonra():
    """Aynı kancada önce B4 güncellenir, sonra B7'nin cevabı, sonra B5."""
    b1 = KomsuTablosu(D)
    b2 = KaristirmaKaniti(D, TAM)
    b3 = BagDurumu(D, TAM, GECIT)
    b4 = Yol(9, GECIT, D, TAM)
    b7 = Bekletme(9, GECIT, D, TAM)
    b5 = Iletim()
    siralar: dict[int, int] = {}

    def kanca(t, j=None, tur=1, C=100):
        b1.zaman_isle(t)
        for x in (b2, b3, b4):
            x.kanca_basi()
        if j is not None:
            sira = siralar[j] = siralar.get(j, -1) + 1
            b1.selam_al(j, t, sira, 100.0, 1.0)
            b2.selam_al(j, t, False, b1)
            b4.ilan_al(j, t, tur, C, b1)
        b2.kayitlari_isle(b1)
        b3.guncelle(t, b1, b2)
        b4.guncelle(t, b1, b2, b3)
        b7.guncelle(t, b1, b4)

    for i in range(4):
        kanca(0.25 * i, j=1, C=100)
    for i in range(4):
        kanca(1.0 + 0.25 * i, j=2, C=50)                 # daha iyi: ardıl 2
    c = b7.cevap(1.75, 7, GECIT, 1, b3, b4)
    assert b5.karar(True, b4, c).sonraki == 2
    kanca(2.0, j=2, C=0xFFFF)                            # 2 ∞: ardıl 1
    c = b7.cevap(2.0, 7, GECIT, 2, b3, b4)
    assert b5.karar(True, b4, c).sonraki == 1


# --- madde 7 ---------------------------------------------------------------
def test_7_ornek_senaryo_karar_duzeyinde():
    b5 = Iletim()
    gonder = Cevap(GONDER, None, False)
    # 1 · Olağan: ardıl j (O).
    assert b5.karar(True, _B4(1, O), gonder).sonraki == 1
    # 2 · Ardıl karıştırılıyor: B4 olağan aday k'ye geçti; p2 k'ye.
    assert b5.karar(True, _B4(2, O), gonder).sonraki == 2
    # 3 · Olağan aday yok: k S'de ardıl kalır; p3 k'ye. Yeni turla l: p4 l'ye.
    assert b5.karar(True, _B4(2, S), gonder).sonraki == 2
    assert b5.karar(True, _B4(3, O), gonder).sonraki == 3
    # 5 · Açlık: B7 bekletir; ardıl doğunca yeniden sorulan paket ardıla.
    assert b5.karar(True, _B4(), Cevap(BEKLET, None, False)).beklet
    assert b5.karar(True, _B4(3, O), gonder).sonraki == 3
    # 6 · Komut: sonraki atlama B7'nin geri izinden.
    assert b5.karar(False, _B4(3, O), Cevap(GONDER, 12, False)).sonraki == 12
    assert b5.sayac["tel_ardil_S"] == 1 and b5.sayac["komut_gonder"] == 1
