"""DESPARETE 6 · B7 · bekletme ve komut — birim testleri
(`v2/bilesen/B7-BEKLETME-KOMUT.md` §13; madde numaraları test adlarında).
B3 ve B4 küçük sahtelerdir (B7 yalnız `durum`, `ardil`, `ardil_degisti`,
`onceki_ardil` okur); B1 gerçektir. Madde 7 (komutun döngüsüzlüğü)
simülatörle uçtan uca sınamada (`test_desparete6.py`)."""

from __future__ import annotations

import pytest

from protokoller.desparete6_bag import KULLANILMAZ, OLAGAN, SON_CARE
from protokoller.desparete6_bekletme import (
    BEKLET, DUSUR, ETIKET, GONDER, Bekletme)
from protokoller.desparete6_bicim import (
    TAM, UYANDIRMA_EN_KISA_S, Bayraklar, Degerler)
from protokoller.desparete6_komsu import KomsuTablosu

D = Degerler()
BEN, GECIT = 9, 0


class _B3:
    def __init__(self, **durum):
        self.d = {int(k[1:]): v for k, v in durum.items()}

    def durum(self, j):
        return self.d.get(j, KULLANILMAZ)


class _B4:
    def __init__(self):
        self.ardil = None
        self.ardil_degisti = False
        self.onceki_ardil = None

    def kur(self, j):
        self.onceki_ardil, self.ardil = self.ardil, j
        self.ardil_degisti = True

    def kanca_basi(self):
        self.ardil_degisti = False
        self.onceki_ardil = None


def _kur(b=TAM, kimlik=BEN):
    return Bekletme(kimlik, GECIT, D, b), KomsuTablosu(D), _B3(), _B4()


def _tele(b7, t, gonderen, kaynak, sira):
    """Bana adresli, hedefi geçit telemetri çerçevesi duyuldu."""
    b7.cerceve_duyuldu(t, gonderen, "veri", b7.kimlik, kaynak, GECIT, sira)


# --- madde 1 ---------------------------------------------------------------
def test_1_bekletme():
    b7, b1, b3, b4 = _kur()
    c = b7.cevap(10.0, 7, GECIT, 120, b3, b4)            # yol yok
    assert c.eylem == BEKLET and b7.bekleyen_var
    assert b7.cevap(10.5, 7, GECIT, 120, b3, b4).eylem == BEKLET
    b4.kur(5)
    b7.guncelle(10.8, b1, b4)
    c = b7.cevap(10.8, 7, GECIT, 120, b3, b4)            # yol geldi
    assert c.eylem == GONDER and c.sonraki is None       # ardılı B5 kullanır
    assert not b7.bekleyen_var
    assert b7.sayac["bekleme_toplam_s"] == pytest.approx(0.8)
    b4.ardil = None                                      # yeni açlık
    assert b7.cevap(20.0, 7, GECIT, 121, b3, b4).eylem == BEKLET
    assert b7.cevap(20.999, 7, GECIT, 121, b3, b4).eylem == BEKLET
    c = b7.cevap(21.0, 7, GECIT, 121, b3, b4)            # tam eşitlik: düşer
    assert c.eylem == DUSUR and not b7.bekleyen_var
    k, k1, k3, k4 = _kur(Bayraklar(bekletme=False))      # H3: hemen düşer
    assert k.cevap(1.0, 7, GECIT, 1, k3, k4).eylem == DUSUR


# --- madde 2 ---------------------------------------------------------------
def test_2_dusmenin_sebebi():
    b7, b1, b3, b4 = _kur()
    c = b7.cevap(1.0, 7, GECIT, 1, b3, b4)
    c = b7.cevap(2.0, 7, GECIT, 1, b3, b4)
    assert c.eylem == DUSUR and not c.rota_gecersiz      # hedef_yok
    b4.kur(5)
    b7.guncelle(3.0, b1, b4)                             # bir kez ardıl kuruldu
    b4.ardil = None
    b7.cevap(4.0, 7, GECIT, 2, b3, b4)
    c = b7.cevap(5.0, 7, GECIT, 2, b3, b4)
    assert c.eylem == DUSUR and c.rota_gecersiz          # rota_gecersiz
    # Komutta: hedefin izi hiç öğrenilmediyse hedef_yok, öğrenildiyse değil.
    g, g1, g3, g4 = _kur(kimlik=GECIT)
    g.cevap(1.0, GECIT, 12, 1, g3, g4)
    assert not g.cevap(2.0, GECIT, 12, 1, g3, g4).rota_gecersiz
    _tele(g, 3.0, 4, 12, 50)
    g.cevap(10.0, GECIT, 12, 2, g3, g4)                  # iz bayat
    assert g.cevap(11.0, GECIT, 12, 2, g3, g4).rota_gecersiz
    assert g.sayac["dusen_rota_gecersiz"] == 1
    assert g.sayac["dusen_hedef_yok"] == 1


# --- madde 3 ---------------------------------------------------------------
def test_3_yeniden_sorma():
    b7, b1, b3, b4 = _kur()
    assert b7.uyandirma(1.0) is None                     # tampon boş
    b7.cevap(1.0, 7, GECIT, 1, b3, b4)
    u = b7.uyandirma(1.0)
    assert u == (D.YENIDEN_SOR_S, f"{ETIKET}1")
    assert b7.uyandirma(1.2) is None                     # daha erken plan var
    b4.kur(5)                                            # açlıktan çıkış
    b7.guncelle(1.3, b1, b4)
    u = b7.uyandirma(1.3)
    assert u == (UYANDIRMA_EN_KISA_S, f"{ETIKET}2")      # en kısa gecikme
    b7.uyandi(f"{ETIKET}1")                              # eski nesil: yok sayılır
    assert b7.uyandirma(1.3005) is None                  # plan (1,301) sürüyor
    b7.uyandi(f"{ETIKET}2")                              # plan doldu
    assert b7.uyandirma(1.301) == (D.YENIDEN_SOR_S, f"{ETIKET}3")
    b7.cevap(1.302, 7, GECIT, 1, b3, b4)                 # gitti: tampon boş
    b7.uyandi(f"{ETIKET}3")
    assert b7.uyandirma(1.9) is None
    # Bekleyen komutun hedefine taze iz doğunca en kısa gecikme.
    g, g1, g3, g4 = _kur(kimlik=GECIT)
    g3.d[4] = OLAGAN
    assert g.cevap(1.0, GECIT, 12, 1, g3, g4).eylem == BEKLET
    assert g.uyandirma(1.0) == (D.YENIDEN_SOR_S, f"{ETIKET}1")
    _tele(g, 1.2, 4, 12, 50)
    assert g.uyandirma(1.25) == (UYANDIRMA_EN_KISA_S, f"{ETIKET}2")
    assert g.cevap(1.251, GECIT, 12, 1, g3, g4).sonraki == 4


# --- madde 4 ---------------------------------------------------------------
def test_4_kaydin_temizlenmesi():
    b7, b1, b3, b4 = _kur()
    b7.cevap(1.0, 7, GECIT, 1, b3, b4)
    b7.guncelle(3.0, b1, b4)                             # 2,0 s: henüz eski değil
    assert b7.bekleyen_var
    b7.guncelle(3.01, b1, b4)                            # TUTMA + PAY aşıldı
    assert not b7.bekleyen_var and b7.sayac["kayit_temizlenen"] == 1
    assert b7.uyandirma(3.01) is None


# --- madde 5 ---------------------------------------------------------------
def test_5_geri_iz():
    g, g1, g3, g4 = _kur(kimlik=GECIT)
    g3.d.update({4: OLAGAN, 5: OLAGAN, 6: OLAGAN})
    g.cerceve_duyuldu(1.0, 4, "veri", 3, 12, GECIT, 50)  # başkasına adresli
    g.cerceve_duyuldu(1.0, 4, "veri", GECIT, 12, 7, 50)  # hedefi geçit değil
    g.cerceve_duyuldu(1.0, 4, "kontrol", GECIT, 12, GECIT, 50)
    assert g.komut_sonraki(1.0, 12, g3) is None
    _tele(g, 1.0, 4, 12, 50)                             # geçitte öğrenme
    assert g.komut_sonraki(1.0, 12, g3) == 4
    _tele(g, 1.1, 5, 12, 49)                             # eski sıra: değişmez
    assert g.komut_sonraki(1.1, 12, g3) == 4
    _tele(g, 1.2, 5, 12, 51)                             # yeni sıra
    assert g.komut_sonraki(1.2, 12, g3) == 5
    _tele(g, 1.3, 6, 13, 65535)
    _tele(g, 1.4, 4, 13, 0)                              # 65535 → 0 taşması
    assert g.komut_sonraki(1.4, 13, g3) == 4
    b7, b1, b3, b4 = _kur()                              # kendi telemetrimden yok
    b3.d[4] = OLAGAN
    _tele(b7, 1.0, 4, BEN, 7)
    assert b7.komut_sonraki(1.0, BEN, b3) is None


# --- madde 6 ---------------------------------------------------------------
def test_6_komutun_karari():
    b7, b1, b3, b4 = _kur()
    b3.d.update({4: OLAGAN, 5: SON_CARE})
    _tele(b7, 10.0, 4, 12, 1)
    assert b7.cevap(11.0, GECIT, 12, 1, b3, b4).sonraki == 4     # taze, O
    _tele(b7, 11.5, 5, 12, 2)
    c = b7.cevap(12.0, GECIT, 12, 2, b3, b4)                     # S: yine gider
    assert c.eylem == GONDER and c.sonraki == 5
    assert b7.sayac["komut_izi_s"] == 1
    b3.d[5] = KULLANILMAZ
    assert b7.cevap(12.5, GECIT, 12, 3, b3, b4).eylem == BEKLET  # KULLANILMAZ
    b3.d[5] = OLAGAN
    assert b7.cevap(14.5, GECIT, 12, 4, b3, b4).eylem == GONDER  # 3,0 s: taze
    assert b7.cevap(14.51, GECIT, 12, 5, b3, b4).eylem == BEKLET  # bayat
    # İzin komşusu B1'de silinince iz geçersiz; hedef biliniyor.
    b1.selam_al(5, 20.0, 0, 2.0, None)
    _tele(b7, 20.0, 5, 12, 3)
    b1.zaman_isle(50.0)                                  # 5 silindi
    b7.guncelle(50.0, b1, b4)
    assert b7.cevap(50.0, GECIT, 12, 6, b3, b4).eylem == BEKLET
    c = b7.cevap(51.0, GECIT, 12, 6, b3, b4)
    assert c.eylem == DUSUR and c.rota_gecersiz


# --- madde 8 ---------------------------------------------------------------
def test_8_ornek_senaryo():
    b7, b1, b3, b4 = _kur()
    b4.kur(3)
    b7.guncelle(190.0, b1, b4)                           # önceden ardıl vardı
    b4.kanca_basi()
    # 1 · Kısa açlık (200,00'dan).
    b4.ardil = None
    assert b7.cevap(200.10, 7, GECIT, 120, b3, b4).eylem == BEKLET
    assert b7.uyandirma(200.10) == (0.5, f"{ETIKET}1")   # 200,60
    assert b7.cevap(200.40, 8, GECIT, 33, b3, b4).eylem == BEKLET
    b7.uyandi(f"{ETIKET}1")                              # 200,60: tampon dökülür
    for k, s in ((7, 120), (8, 33)):
        assert b7.cevap(200.60, k, GECIT, s, b3, b4).eylem == BEKLET
    assert b7.uyandirma(200.60) == (0.5, f"{ETIKET}2")   # 201,10
    b4.kur(11)                                           # 200,85: l ardıl
    b7.guncelle(200.85, b1, b4)
    assert b7.uyandirma(200.85) == (UYANDIRMA_EN_KISA_S, f"{ETIKET}3")
    for k, s in ((7, 120), (8, 33)):
        assert b7.cevap(200.851, k, GECIT, s, b3, b4).eylem == GONDER
    assert b7.sayac["bekleme_toplam_s"] == pytest.approx(0.751 + 0.451)
    # 2 · Uzun açlık (210,00–212,50).
    b4.kanca_basi()
    b4.ardil = None
    assert b7.cevap(210.20, 7, GECIT, 121, b3, b4).eylem == BEKLET
    assert b7.cevap(210.70, 7, GECIT, 121, b3, b4).eylem == BEKLET
    c = b7.cevap(211.20, 7, GECIT, 121, b3, b4)          # 1,00 ≥ 1 s
    assert c.eylem == DUSUR and c.rota_gecersiz
    # 3 · Taze iz: iz[12] = (k, 345, 215,30); komut 216,00'da.
    k, l, m = 4, 11, 6
    b3.d.update({k: OLAGAN, m: OLAGAN})
    _tele(b7, 215.30, k, 12, 345)
    assert b7.cevap(216.00, GECIT, 12, 900, b3, b4).sonraki == k
    # 4 · İzin komşusu son çarede: q2 yine k'ye.
    b3.d[k] = SON_CARE
    assert b7.cevap(217.00, GECIT, 12, 901, b3, b4).sonraki == k
    # 5 · Bayat iz: 12'nin son telemetrisi 220,00'de.
    _tele(b7, 220.00, k, 12, 350)
    assert b7.cevap(223.50, GECIT, 12, 902, b3, b4).eylem == BEKLET
    gecikme, etiket = b7.uyandirma(223.50)
    assert gecikme == 0.5                                # 224,00
    _tele(b7, 223.90, m, 12, 352)                        # yeni iz, m'den
    b7.uyandi(etiket)                                    # 224,00
    c = b7.cevap(224.00, GECIT, 12, 902, b3, b4)         # tampon dökülür
    assert c.sonraki == m
    # 6 · İzin komşusu silinmiş: q4 bekletilir, 1 s içinde iz yoksa düşer.
    b1.selam_al(m, 224.0, 0, 2.0, None)
    b1.zaman_isle(254.5)
    b7.guncelle(254.5, b1, b4)
    assert b7.cevap(254.5, GECIT, 12, 903, b3, b4).eylem == BEKLET
    c = b7.cevap(255.5, GECIT, 12, 903, b3, b4)
    assert c.eylem == DUSUR and c.rota_gecersiz
