"""DESPARETE 6 · B2 · karıştırma kanıtı — birim testleri
(`v2/bilesen/B2-KARISTIRMA-KANITI.md` §13; madde numaraları test adlarında).
Madde 17, teşhisin kayıtlarını (`arsiv/teshis/faz5_3_b2_isaretler_2026-11-24/
kayit_*.json`) teşhisin saf işlevleriyle (`isaret.py`) karşılaştırır."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path
from statistics import mean

import pytest

from protokoller.desparete6_bicim import (
    BITSIZ, GONDERICISIZ, INF, KATMANSIZ, TAM, Degerler)
from protokoller.desparete6_kanit import (
    GIRISIM, KILIT, YOK, Isaretler, KaristirmaKaniti)
from protokoller.desparete6_komsu import KomsuTablosu

KOK = Path(__file__).resolve().parent.parent
TESHIS = KOK / "arsiv" / "teshis" / "faz5_3_b2_isaretler_2026-11-24"
D = Degerler()


def _b2(b=TAM) -> KaristirmaKaniti:
    return KaristirmaKaniti(D, b)


def _duz(b2: KaristirmaKaniti, t0: float, n: int, c: float = 70.0) -> float:
    """n işaretsiz saniye (c̄'yi kurar); son saniye sonunu döndürür."""
    for i in range(n):
        b2.saniye_adimi(t0 + i, t0 + i + 1, 0.1, c, 0.3)
    return t0 + n


def _gir(b2, t0, m=0.1):
    """Girişim işaretli bir saniye (c̄ 70 iken)."""
    b2.saniye_adimi(t0, t0 + 1, m, 10.0, 0.9)


def _selam(b1: KomsuTablosu, j, t, sira, aralik=1.0):
    b1.zaman_isle(t)
    b1.selam_al(j, t, sira, aralik, None)


# --- madde 1 ---------------------------------------------------------------
def test_1_sayaclar():
    b1, b2 = KomsuTablosu(D), _b2()
    b2.saniye(10.0, 0.0, 0, b1)                      # ilk saniye: yalnız okur
    assert b2.son is None
    b2.saniye(11.0, 0.3, 50, b1)
    assert b2.son[:2] == pytest.approx((0.3, 50.0))
    b2.saniye(13.0, 1.3, 90, b1)                     # Δt = 2 s
    assert b2.son[:2] == pytest.approx((0.5, 20.0))
    b2.saniye(14.0, 3.0, 100, b1)                    # m 1,7 → 1'e kırpılır
    assert b2.son[0] == 1.0
    onceki = b2.son
    b2.saniye(15.0, 2.0, 120, b1)                    # sayaç azaldı: atlanır
    assert b2.son is onceki and b2.sayac["atlanan_saniye"] == 1
    b2.saniye(16.0, 2.5, 130, b1)                    # sayaçlar yeniden okundu
    assert b2.son[:2] == pytest.approx((0.5, 10.0))


# --- madde 2 ---------------------------------------------------------------
def test_2_selam_kaybi_payi():
    b1, b2 = KomsuTablosu(D), _b2()
    assert b2.selam_kaybi(5.0, b1) is None           # örnek yok
    for i in range(10):                              # komşu 1: 0–9 s
        _selam(b1, 1, float(i), i)
    b1.zaman_isle(12.6)                              # 10,5 · 11,5 · 12,5: sıfır
    assert b2.selam_kaybi(12.6, b1) == pytest.approx(3 / 4)   # (8,6, 12,6]
    b1.zaman_isle(25.0)
    assert b2.selam_kaybi(25.0, b1) == 1.0           # son selam 9,0 = 25 − 16
    assert b2.selam_kaybi(25.01, b1) is None         # tanıdık değil
    # İleri sarmanın araya dağıttığı sıfırlar sayılır.
    b = KomsuTablosu(D)
    _selam(b, 2, 0.0, 0, 10.0)
    _selam(b, 2, 3.0, 5, 10.0)                       # 0,6 · 1,2 · 1,8 · 2,4
    assert _b2().selam_kaybi(3.0, b) == pytest.approx(4 / 6)
    # Silinen komşu sayılmaz.
    b.zaman_isle(33.0)
    assert not b.kayitli_mi(2) and _b2().selam_kaybi(33.0, b) is None


# --- madde 3 ---------------------------------------------------------------
def test_3_olagan_duzey_cbar():
    i = Isaretler(D)
    assert i.cbar() is None
    _, gir, cb = i.adim(0.1, 50.0, 0.9)              # c̄ yok: işaret çıkmaz
    assert cb is None and not gir and i.cbar() == 50.0   # işaretten sonra eklendi
    i.adim(0.63, 10.0, 0.3)                          # m ≥ 0,62: düzeye girmez
    assert i.cbar() == 50.0
    _, gir, cb = i.adim(0.1, 10.0, 0.9)              # girişim işaretli: girmez
    assert gir and cb == 50.0 and i.cbar() == 50.0
    for k in range(40):
        i.adim(0.1, float(100 + k), 0.3)
    assert i.cbar() == pytest.approx(mean(range(110, 140)))   # son 30


# --- madde 4 ---------------------------------------------------------------
def test_4_girisim_isaretinin_sinirlari():
    """Her sınır ayrı makinede: sınırdaki işaretsiz saniye c̄'ye girer."""
    for c, s, beklenen in ((D.G_ALFA * 50.0, 0.9, False),   # c = 0,4 · c̄
                           (19.0, D.G_BETA, True),           # s = 0,6
                           (19.0, None, False)):             # s tanımsız
        i = Isaretler(D)
        i.adim(0.1, 50.0, 0.3)
        _, gir, cbar = i.adim(0.1, c, s)
        assert cbar == 50.0 and gir is beklenen


# --- madde 5 ---------------------------------------------------------------
def test_5_kanal_kilidi():
    b2 = _b2()
    b2.saniye_adimi(10.0, 11.0, D.ED_ESIK, 70.0, 0.3)   # m = 0,55: işaret
    assert b2.durum == KILIT and b2.durum_t == 11.0
    assert b2.kendi_araliklar() == ((10.0, INF),)       # 1 s geriye
    b2.saniye_adimi(11.0, 12.0, 0.5499, 70.0, 0.3)      # 1 s'de çıkış
    assert b2.durum == YOK and b2.kendi_araliklar() == ((10.0, 11.0),)


# --- madde 6 ---------------------------------------------------------------
def test_6_girisim_alt_durumu():
    b2 = _b2()
    t = _duz(b2, 0.0, 30)
    _gir(b2, t)
    assert b2.durum == YOK                           # 1 işaretli saniye yetmez
    _gir(b2, t + 1)
    assert b2.durum == GIRISIM and b2.durum_t == t + 2
    b2.saniye_adimi(t + 2, t + 3, 0.1, 70.0, 0.3)    # 1 işaretsiz: çıkış
    assert b2.durum == YOK
    # Ardışık sayım kanal kilidi sürerken de işler.
    _gir(b2, t + 3, m=0.9)
    _gir(b2, t + 4, m=0.9)
    assert b2.durum == KILIT and b2.isaret.girisim
    _gir(b2, t + 5, m=0.1)
    assert b2.durum == GIRISIM


# --- madde 7 ---------------------------------------------------------------
def test_7_oncelik_ve_bit():
    b2 = _b2()
    t = _duz(b2, 0.0, 30)
    _gir(b2, t, m=0.9)
    _gir(b2, t + 1, m=0.9)
    assert b2.durum == KILIT                         # ikisi birlikte: kilit
    assert b2.bit
    b2.kanca_basi()
    _gir(b2, t + 2, m=0.2)                           # kilit bitti, girişim sürüyor
    assert b2.durum == GIRISIM and b2.bit and not b2.bit_degisti


# --- madde 8 ---------------------------------------------------------------
def test_8_araliklar():
    b2 = _b2()
    t = _duz(b2, 0.0, 30)                            # t = 30
    _gir(b2, t)
    _gir(b2, t + 1)                                  # 32'de giriş
    assert b2.kendi_araliklar() == ((30.0, INF),)    # G_GIRIS s geriye
    _gir(b2, t + 2)
    b2.saniye_adimi(t + 3, t + 4, 0.1, 70.0, 0.3)    # 34'te çıkış
    assert b2.kendi_araliklar() == ((30.0, 33.0),)   # son işaretli saniyenin sonu
    # Bitişik aralık birleşir: kilit (40, 41], sonra girişim koşusu 41'den.
    b = _b2()
    t = _duz(b, 10.0, 30)                            # t = 40
    b.saniye_adimi(t, t + 1, 0.9, 70.0, 0.3)
    _gir(b, t + 1)                                   # kilit bitti, girişim 1
    assert b.kendi_araliklar() == ((40.0, 41.0),)
    _gir(b, t + 2)                                   # girişim: başlangıç 41
    assert b.kendi_araliklar() == ((40.0, INF),)
    # Sınır: en çok `KANIT_SAKLA` aralık.
    c = _b2()
    for k in range(D.KANIT_SAKLA + 2):
        c.saniye_adimi(3.0 * k, 3.0 * k + 1, 0.9, 70.0, 0.3)
        c.saniye_adimi(3.0 * k + 1, 3.0 * k + 2, 0.1, 70.0, 0.3)
    assert len(c.kendi_araliklar()) == D.KANIT_SAKLA
    assert c.kendi_araliklar()[0] == (6.0, 7.0)


# --- madde 9 ---------------------------------------------------------------
def test_9_bit_ve_olay():
    b2 = _b2()
    b2.saniye_adimi(0.0, 1.0, 0.9, 70.0, 0.3)
    assert b2.bit and b2.bit_degisti
    b2.kanca_basi()
    assert not b2.bit_degisti
    b2.saniye_adimi(1.0, 2.0, 0.9, 70.0, 0.3)        # durum sürüyor: olay yok
    assert not b2.bit_degisti
    b2.saniye_adimi(2.0, 3.0, 0.1, 70.0, 0.3)
    assert not b2.bit and b2.bit_degisti
    k = _b2(BITSIZ)                                  # bayrak kapalı
    k.saniye_adimi(0.0, 1.0, 0.9, 70.0, 0.3)
    assert k.durum == KILIT and not k.bit and not k.bit_degisti
    assert k.kendi_araliklar() == ((0.0, INF),)      # durum ve aralık sürer


# --- madde 10 --------------------------------------------------------------
def test_10_komsunun_bildirimi():
    b1, b2 = KomsuTablosu(D), _b2()
    _selam(b1, 4, 1.0, 0)
    b2.selam_al(4, 1.0, True, b1)                    # ilk selamın biti 1
    assert b2.bildirim(4) == (1, 1.0)
    assert b2.bildirim_araliklari(4) == ((1.0, INF),)
    b2.selam_al(4, 2.0, True, b1)
    assert len(b2.bildirim_araliklari(4)) == 1
    b1.zaman_isle(20.0)                              # susuyor: bildirim kalır
    assert b2.bildirim(4) == (1, 2.0)
    _selam(b1, 4, 20.0, 1)
    b2.selam_al(4, 20.0, False, b1)
    assert b2.bildirim_araliklari(4) == ((1.0, 20.0),)
    b2.selam_al(4, 21.0, True, b1)
    assert b2.bildirim_araliklari(4)[-1] == (21.0, INF)
    b1.zaman_isle(60.0)                              # B1 siler
    b2.kayitlari_isle(b1)
    assert b2.bildirim(4) == (0, None) and b2.bildirim_araliklari(4) == ()
    k1, k = KomsuTablosu(D), _b2(BITSIZ)             # bayrak kapalı: okunmaz
    _selam(k1, 4, 1.0, 0)
    k.selam_al(4, 1.0, True, k1)
    assert k.bildirim(4) == (0, None) and k.bildirim_araliklari(4) == ()


# --- madde 11 --------------------------------------------------------------
def _kayit(b1, j, t, deneme):
    b1.veri_sonucu(j, t, deneme < 7, deneme - 1, "veri")


def test_11_gonderici_olayi():
    b1, b2 = KomsuTablosu(D), _b2()
    _selam(b1, 3, 0.0, 0, 10.0)
    for t in (1.0, 2.0):
        _kayit(b1, 3, t, 7)
    b2.kayitlari_isle(b1)
    assert b2.gonderici_olayi(3) == (None, 0)
    _kayit(b1, 3, 3.0, 7)                            # üçüncü tam denemeli
    b2.kayitlari_isle(b1)
    b2.kayitlari_isle(b1)                            # her kayıt bir kez
    assert b2.gonderici_olayi(3) == (3.0, 1)
    _kayit(b1, 3, 4.0, 7)                            # sayım sürerken olay yok
    b2.kayitlari_isle(b1)
    assert b2.gonderici_olayi(3) == (3.0, 1)
    _kayit(b1, 3, 5.0, 2)                            # 7'den az: sıfırlanır
    for t in (6.0, 7.0):
        _kayit(b1, 3, t, 7)
    b2.kayitlari_isle(b1)
    assert b2.gonderici_olayi(3) == (3.0, 1)
    _kayit(b1, 3, 8.0, 7)
    b2.kayitlari_isle(b1)
    assert b2.gonderici_olayi(3) == (8.0, 2)
    # Kendi aralığımdaki kayıt sayılmaz ve seriyi sıfırlar.
    b2.saniye_adimi(10.0, 11.0, 0.9, 70.0, 0.3)      # aralık [10, ∞)
    for t in (12.0, 13.0, 14.0):
        _kayit(b1, 3, t, 7)
    b2.kayitlari_isle(b1)
    assert b2.gonderici_olayi(3) == (8.0, 2)
    # Bayrak kapalıyken olay yok.
    k1, k = KomsuTablosu(D), _b2(GONDERICISIZ)
    _selam(k1, 3, 0.0, 0, 10.0)
    for t in (1.0, 2.0, 3.0):
        _kayit(k1, 3, t, 7)
    k.kayitlari_isle(k1)
    assert k.gonderici_olayi(3) == (None, 0) and k.sayac["gonderici_olayi"] == 0


# --- madde 12 --------------------------------------------------------------
def test_12_gecerlilik():
    b1, b2 = KomsuTablosu(D), _b2()
    _selam(b1, 3, 0.0, 0, 10.0)
    for t in (1.0, 2.0, 3.0):
        _kayit(b1, 3, t, 7)
    b2.kayitlari_isle(b1)
    _kayit(b1, 3, 4.0, 2)
    for t in (8.0, 8.5, 9.0):                        # ikinci olay 9,0'da
        _kayit(b1, 3, t, 7)
    b2.kayitlari_isle(b1)
    assert b2.gonderici_olayi(3) == (9.0, 2)
    # 10,0'daki girişim girişinin aralığı 8,0'dan başlar (G_GIRIS s geri):
    # 9,0'daki olay sonradan kendimle açıklanır, 3,0'daki görünür kalır.
    for k in range(30):
        b2.saniye_adimi(-30.0 + k, -29.0 + k, 0.1, 70.0, 0.3)
    b2.saniye_adimi(8.0, 9.0, 0.1, 10.0, 0.9)
    b2.saniye_adimi(9.0, 10.0, 0.1, 10.0, 0.9)
    assert b2.kendi_araliklar()[-1] == (8.0, INF)
    assert b2.gonderici_olayi(3) == (3.0, 1)
    assert b2.aciklanan_olay_sayisi() == 1


# --- madde 13 --------------------------------------------------------------
def test_13_grup_kapali():
    b1, b2 = KomsuTablosu(D), _b2(KATMANSIZ)
    _selam(b1, 3, 0.0, 0, 10.0)
    b2.saniye(1.0, 0.0, 0, b1)
    b2.saniye(2.0, 0.9, 10, b1)
    b2.saniye_adimi(2.0, 3.0, 0.95, 1.0, 0.9)
    b2.selam_al(3, 3.0, True, b1)
    for t in (4.0, 5.0, 6.0):
        _kayit(b1, 3, t, 7)
    b2.kayitlari_isle(b1)
    assert b2.durum == YOK and not b2.bit and not b2.bit_degisti
    assert b2.kendi_araliklar() == () and b2.son is None
    assert b2.bildirim(3) == (0, None) and b2.gonderici_olayi(3) == (None, 0)


# --- madde 14 --------------------------------------------------------------
def test_14_sira_once_durum_sonra_kayitlar():
    """Aynı saniye sonunda önce kendi durumum, sonra kayıtlar: kayıt o
    saniye sonunda açılan aralığa göre değerlendirilir (sayılmaz; olay
    oluşup sonradan açıklanmaz)."""
    b1, b2 = KomsuTablosu(D), _b2()
    _selam(b1, 3, 0.0, 0, 10.0)
    for t in (8.0, 9.0):                             # aralıktan önce iki kayıt
        _kayit(b1, 3, t, 7)
    b2.kayitlari_isle(b1)
    _kayit(b1, 3, 10.5, 7)                           # açılacak aralığın içinde
    b2.saniye_adimi(10.0, 11.0, 0.9, 70.0, 0.3)      # önce durum: [10, ∞)
    b2.kayitlari_isle(b1)                            # sonra kayıtlar
    assert b2.sayac["gonderici_olayi"] == 0
    assert b2.aciklanan_olay_sayisi() == 0


def test_11_aralik_acilinca_sayim_sifirlanir():
    """Kural 12'nin son maddesi (28 Kasım, K-2): aralık açılmadan önce
    sayılmış kayıtlar seriyi sürdürmez."""
    b1, b2 = KomsuTablosu(D), _b2()
    _selam(b1, 3, 0.0, 0, 10.0)
    for t in (8.0, 9.0):
        _kayit(b1, 3, t, 7)
    b2.kayitlari_isle(b1)                            # sayım 2
    b2.saniye_adimi(10.0, 11.0, 0.9, 70.0, 0.3)      # aralık [10, ∞) açıldı
    b2.saniye_adimi(11.0, 12.0, 0.1, 70.0, 0.3)      # [10, 11]
    _kayit(b1, 3, 12.5, 7)                           # seri baştan: 1
    b2.kayitlari_isle(b1)
    assert b2.gonderici_olayi(3) == (None, 0)


# --- madde 15 --------------------------------------------------------------
def test_15_bellek_sinirlari():
    b1, b2 = KomsuTablosu(D), _b2()
    _selam(b1, 3, 0.0, 0, 10.0)
    for k in range(D.KANIT_SAKLA + 10):
        b2.selam_al(3, 1.0 + 2 * k, True, b1)
        b2.selam_al(3, 2.0 + 2 * k, False, b1)
    assert len(b2.bildirim_araliklari(3)) == D.KANIT_SAKLA
    b = KomsuTablosu(D)
    _selam(b, 3, 0.0, 0, 10.0)
    k2 = _b2()
    for k in range(D.KANIT_SAKLA + 10):
        for i in range(3):
            _kayit(b, 3, 0.01 * (4 * k + i), 7)
        _kayit(b, 3, 0.01 * (4 * k + 3), 1)
        k2.kayitlari_isle(b)
    assert k2.gonderici_olayi(3)[1] == D.KANIT_SAKLA


# --- madde 16 --------------------------------------------------------------
def test_16_ornek_senaryo():
    """§12'nin sayıları. i'nin saniye sonları …,4; k uzak alanda."""
    i = _b2()
    for n in range(30):                              # karıştırıcıdan önce c̄ = 70
        i.saniye_adimi(119.4 + n, 120.4 + n, 0.1, 70.0, 0.3)
    i.saniye_adimi(149.4, 150.4, 0.1, 52.0, 0.48)    # işaretsiz (c ≥ 28)
    i.saniye_adimi(150.4, 151.4, 0.1, 25.0, 0.55)    # işaretsiz (s < 0,6)
    i.saniye_adimi(151.4, 152.4, 0.1, 23.0, 0.66)    # işaret 1
    assert i.durum == YOK and i.son[5]
    # 3 · i'nin j'ye kayıtları tam denemeli; 152,9'daki kancada olay 152,8.
    b1 = KomsuTablosu(D)
    _selam(b1, 9, 140.0, 0, 30.0)
    for t in (151.6, 152.1, 152.8):
        _kayit(b1, 9, t, 7)
    i.kayitlari_isle(b1)
    assert i.gonderici_olayi(9) == (152.8, 1)
    i.kanca_basi()
    i.saniye_adimi(152.4, 153.4, 0.1, 21.0, 0.74)    # işaret 2 → girişim
    assert i.durum == GIRISIM and i.durum_t == 153.4
    assert i.kendi_araliklar() == ((151.4, INF),)
    assert i.bit and i.bit_degisti
    assert i.gonderici_olayi(9) == (None, 0)         # kendimle açıklandı
    # 4 · Çıkış: (164,4–165,4]'te c 46 ≥ 28.
    for n in range(11):
        i.saniye_adimi(153.4 + n, 154.4 + n, 0.1, 21.0, 0.74)
    i.kanca_basi()
    i.saniye_adimi(164.4, 165.4, 0.1, 46.0, 0.5)
    assert i.durum == YOK and not i.bit and i.bit_degisti
    (bas, son), = i.kendi_araliklar()
    assert bas == 151.4 and son == pytest.approx(164.4)
    # 2 · Komşunun (k) gördüğü.
    k1, k = KomsuTablosu(D), _b2()
    _selam(k1, 1, 140.0, 0, 30.0)                    # i, k'nin komşusu
    for t in (152.1, 152.9, 153.6):
        _kayit(k1, 1, t, 7)
    k.kayitlari_isle(k1)
    assert k.gonderici_olayi(1) == (153.6, 1)
    _selam(k1, 1, 155.1, 3, 30.0)                    # 153,4 ve 153,9 kayboldu
    k.selam_al(1, 155.1, True, k1)
    assert k.bildirim(1) == (1, 155.1)
    assert k.bildirim_araliklari(1) == ((155.1, INF),)
    _selam(k1, 1, 165.9, 6, 30.0)                    # 165,4'teki kayboldu
    k.selam_al(1, 165.9, False, k1)
    assert k.bildirim(1) == (0, 165.9)
    assert k.bildirim_araliklari(1) == ((155.1, 165.9),)
    # 5 · Kanal kilidi (saniye sonları …,7): m ≈ 0,64.
    n32 = _b2()
    for n in range(30):
        n32.saniye_adimi(152.7 + n, 153.7 + n, 0.1, 70.0, 0.3)
    n32.saniye_adimi(182.7, 183.7, 0.64, 20.0, 0.7)
    assert n32.durum == KILIT and n32.kendi_araliklar() == ((182.7, INF),)
    n32.saniye_adimi(183.7, 184.7, 0.94, 6.2, 0.86)  # girişim işareti de var
    n32.kanca_basi()
    n32.saniye_adimi(184.7, 185.7, 0.33, 6.2, 0.86)  # görüş hattı kapandı
    assert n32.durum == GIRISIM and n32.bit and not n32.bit_degisti


# --- madde 17 --------------------------------------------------------------
def _isaret_modulu():
    spec = importlib.util.spec_from_file_location("b2_teshis_isaret",
                                                  TESHIS / "isaret.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.mark.parametrize("hucre", ["ikiz", "birincil", "dayaniklilik",
                                   "cephe"])
def test_17_olculen_kuralla_esdegerlik(hucre):
    """Teşhisin saniyelik m, c, s dizileri B2'nin saf makinesinden (`Isaretler`)
    geçince kanal kilidi ve girişim alt durumları ve girişim işareti
    `isaret.py`'ninkiyle saniye saniye aynı."""
    I = _isaret_modulu()
    veri = json.loads((TESHIS / f"kayit_{hucre}.json").read_text(
        encoding="utf-8"))
    karsilastirilan = 0
    for r in veri["sonuc"]:
        ds = r["kaydedici"]["ds"]
        for n in range(r["kaydedici"]["N"]):
            m = [x / 1000.0 for x in ds["m"][n]]
            c = ds["c"][n]
            s = [None if x < 0 else x / 1000.0 for x in ds["s"][n]]
            isaret = I.g_isareti(m, c, s, ds["a"][n], ds["f"][n], ds["k"][n],
                                 D.G_ALFA, D.G_BETA, False)
            gir_ref = I.durum(isaret, D.G_GIRIS, D.G_CIKIS)
            kil_ref = I.durum([x >= D.ED_ESIK for x in m], 1, 1)
            mak = Isaretler(D)
            for T in range(len(c)):
                kil, gir, _ = mak.adim(m[T], c[T], s[T])
                assert gir == isaret[T], (r["tohum"], n, T)
                assert mak.girisim == gir_ref[T], (r["tohum"], n, T)
                assert mak.kilit == kil_ref[T] == kil, (r["tohum"], n, T)
                karsilastirilan += 1
    assert karsilastirilan > 50_000
