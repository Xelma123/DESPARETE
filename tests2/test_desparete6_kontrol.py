"""DESPARETE 6 · B6 · kontrol iletileri — birim testleri
(`v2/bilesen/B6-KONTROL-ILETILERI.md` §13; madde numaraları test adlarında).
B1–B4 gerçek nesnelerdir. Uyandırmalar zaman sırasıyla, titreşimsiz ateşlenir
(titreşimin değeri madde 6'da). Kanal kilidinde kuyrukta bekleme ve sırayla
gitme simülatörle uçtan uca sınamada (`test_desparete6.py`)."""

from __future__ import annotations

import pytest

from protokoller.desparete6_bag import BagDurumu
from protokoller.desparete6_bicim import (
    MALIYET_SONSUZ, TAM, UYANDIRMA_EN_KISA_S, Bayraklar, Degerler)
from protokoller.desparete6_kanit import KaristirmaKaniti
from protokoller.desparete6_komsu import KomsuTablosu
from protokoller.desparete6_kontrol import (
    ETIKET_SELAM, ETIKET_SON_TARIH, SELAM, TUR_ISTEGI, KontrolIletileri)
from protokoller.desparete6_yol import Yol
from sim2.gozlem.kontrol import KontrolIstegi, Uyandirma

D = Degerler()
EK = UYANDIRMA_EN_KISA_S
SON = MALIYET_SONSUZ


class _N:
    """Bir düğüm: B1–B4 ve B6; kabuğun olay sırasıyla."""

    def __init__(self, b=TAM, kimlik=9, gecit=0, d=D):
        self.d = d
        self.b1 = KomsuTablosu(d)
        self.b2 = KaristirmaKaniti(d, b)
        self.b3 = BagDurumu(d, b, gecit)
        self.b4 = Yol(kimlik, gecit, d, b)
        self.b6 = KontrolIletileri(kimlik, d, b)
        self.bekleyen: list[tuple[float, str]] = []
        self.uyandirmalar: list[tuple[float, Uyandirma]] = []
        self.selamlar: list[tuple[float, dict]] = []
        self.istekler: list[tuple[float, KontrolIstegi]] = []
        self.sira: dict[int, int] = {}

    def kanca(self, t, etiket=None, gozlem=None):
        self.b1.zaman_isle(t)
        for x in (self.b2, self.b3, self.b4):
            x.kanca_basi()
        if gozlem is not None:
            gozlem(t)
        self.b2.kayitlari_isle(self.b1)
        self.b3.guncelle(t, self.b1, self.b2)
        self.b4.guncelle(t, self.b1, self.b2, self.b3)
        for n in self.b6.adim(t, self.b1, self.b2, self.b3, self.b4, etiket):
            if isinstance(n, Uyandirma):
                self.bekleyen.append((t + n.gecikme_s, n.etiket))
                self.uyandirmalar.append((t, n))
            elif n.bicim is SELAM:
                self.selamlar.append((t, dict(n.yuk)))
            else:
                self.istekler.append((t, n))
        self.b1.olaylari_bosalt()

    def calis(self, t_son):
        """Bekleyen uyandırmaları sırayla ateşler (titreşimsiz)."""
        while True:
            hazir = [x for x in self.bekleyen if x[0] <= t_son + 1e-12]
            if not hazir:
                return
            x = min(hazir)
            self.bekleyen.remove(x)
            self.kanca(x[0], x[1])

    def selam_al(self, j, t, tur, C, oran=1.0, bit=False, aralik=100.0):
        def g(tt):
            s = self.sira[j] = self.sira.get(j, -1) + 1
            self.b1.selam_al(j, tt, s, aralik, oran)
            self.b2.selam_al(j, tt, bit, self.b1)
            self.b4.ilan_al(j, tt, tur, C, self.b1)
        self.calis(t)
        self.kanca(t, None, g)

    def saniye(self, t0, t, m, c=70.0, s=0.3):
        self.calis(t)
        self.kanca(t, None, lambda tt: self.b2.saniye_adimi(t0, tt, m, c, s))

    def zamanlar(self):
        return [t for t, _ in self.selamlar]


# --- madde 1 ---------------------------------------------------------------
def test_1_bicim():
    assert SELAM.sabit_bit == 65                         # 9 bayt
    for n in (0, 1, 15, 39):
        yuk = {"sira": 0, "aralik": 1, "tur": 0, "maliyet": 0, "bit": False,
               "komsu": tuple(range(n)), "oran": (255,) * n}
        assert KontrolIstegi.kur(None, SELAM, yuk).mesaj_bayt == 9 + 2 * n
    assert KontrolIstegi.kur(None, TUR_ISTEGI,
                             {"istenen": 7, "kalan": 64}).mesaj_bayt == 3
    # Alanların kodlanması (kural 1, 6): oran ⌊d_r · 255⌋, aralık
    # ⌈1,1 · I / 0,01⌉ (üst sınır) ve 0xFFFF'te doyar.
    class _B2:
        bit, durum = True, "yok"

    class _B3:
        def oran_listesi(self, t, b1, b2):
            return ((4, 0.9), (12, 1.0), (30, 15 / 16))

    class _B4:
        def ilan(self):
            return 3, 200

    b6 = KontrolIletileri(9, D, TAM)
    b6.I = 2.0
    b6._olay = True                                      # I değişmez
    y = dict(b6._selam_kur(1.0, None, _B2(), _B3(), _B4()).yuk)
    assert y == {"sira": 0, "aralik": 220, "tur": 3, "maliyet": 200,
                 "bit": True, "komsu": (4, 12, 30), "oran": (229, 255, 239)}
    b6.I = 1000.0
    b6._olay = True
    assert dict(b6._selam_kur(2.0, None, _B2(), _B3(), _B4()).yuk)[
        "aralik"] == 0xFFFF                              # doyar


# --- madde 2 ---------------------------------------------------------------
def test_2_cozme():
    b6 = KontrolIletileri(9, D, TAM)
    yuk = KontrolIstegi.kur(None, SELAM, {
        "sira": 7, "aralik": 220, "tur": 3, "maliyet": 200, "bit": True,
        "komsu": (4, 9, 12), "oran": (100, 230, 50)}).yuk
    c = b6.selam_coz(yuk)
    assert (c.sira, c.tur, c.maliyet, c.bit) == (7, 3, 200, True)
    assert c.aralik_s == pytest.approx(2.2) and c.oran == pytest.approx(230 / 255)
    beni_yok = KontrolIstegi.kur(None, SELAM, {
        "sira": 1, "aralik": 50, "tur": 0, "maliyet": SON, "bit": False,
        "komsu": (4,), "oran": (100,)}).yuk
    assert b6.selam_coz(beni_yok).oran is None           # "bilinmiyor"
    assert b6.istek_coz(KontrolIstegi.kur(
        5, TUR_ISTEGI, {"istenen": 9, "kalan": 63}).yuk) == (9, 63)


# --- madde 3 ---------------------------------------------------------------
def test_3_zamanlama():
    u = _N()
    u.kanca(0.30)                                        # açılış
    (t0, ilk), = u.uyandirmalar
    assert ilk.gecikme_s == EK and ilk.jitter_s == pytest.approx(0.05)
    u.calis(12.0)
    z = u.zamanlar()
    assert [b - a for a, b in zip(z, z[1:])][:5] == pytest.approx(
        [1.0, 2.0, 2.0, 2.0, 2.0])                       # 1, 2, 2… (olaysız)
    alan = [y["aralik"] for _, y in u.selamlar]
    assert alan[:3] == [110, 220, 220]                   # üst sınır: 1,1 · I
    # Olayda I_MIN: yeni komşunun selamı.
    son = z[-1]
    u.selam_al(5, son + 1.0, 1, 100)
    u.calis(son + 6.0)
    z2 = [t for t in u.zamanlar() if t > son]
    assert z2[0] == pytest.approx(son + 1.0 + EK)        # en kısa ara dolmuştu
    assert [b - a for a, b in zip(z2, z2[1:])][:3] == pytest.approx(
        [0.5, 1.0, 2.0])                                 # 0,5, 1, 2…
    assert [y["aralik"] for t, y in u.selamlar if t > son][:3] == [55, 110, 220]


# --- madde 4 ---------------------------------------------------------------
def test_4_en_kisa_ara_olaylari_birlestirir():
    u = _N()
    u.kanca(0.0)
    u.calis(5.0)                                         # selamlar 0,001 · 1,001 · 3,001
    once = len(u.selamlar)
    u.selam_al(5, 3.1, 1, SON)                           # olay: yeni komşu
    u.selam_al(6, 3.3, 1, SON)                           # olay: yeni komşu
    u.calis(3.6)
    yeni = [t for t in u.zamanlar() if t > 3.01]
    assert yeni == pytest.approx([3.501])                # tek selam, 3,001 + 0,5
    assert len(u.selamlar) == once + 1


# --- madde 5 ---------------------------------------------------------------
def _yollu(oran=1.0, C_j=36, kimlik=9, gecit=0):
    """Ardılı 5 olan, selamları süren bir düğüm (C = 64 + C_j)."""
    u = _N(kimlik=kimlik, gecit=gecit)
    for i in range(4):
        u.selam_al(5, 0.25 * i, 1, C_j, oran=oran)
    u.calis(4.0)
    return u


def test_5_olaylar_maliyet_esigi():
    u = _yollu(C_j=36)                                   # C 100
    z = u.zamanlar()[-1]                                 # son selam (I = 2)
    assert u.b6.C_ilan == 100 and u.b6.I == 2.0
    u.selam_al(5, z + 0.1, 1, 50)                        # C 114: %14, olay değil
    assert u.b6.sayac["olay_maliyet"] == 0
    u.selam_al(5, z + 0.2, 1, 51)                        # C 115: tam %15, olay
    assert u.b6.sayac["olay_maliyet"] == 1
    u.calis(z + 0.5 + 2 * EK)
    assert u.zamanlar()[-1] == pytest.approx(z + 0.5)    # son selam + 0,5 s
    assert u.selamlar[-1][1]["maliyet"] == 115


def test_5_olaylar_turleri_ve_olmayanlar():
    u = _yollu(C_j=36)
    olay0 = dict(u.b6.sayac)
    u.selam_al(6, 4.1, 1, 38)                            # yeni komşu
    assert u.b6.sayac["olay_yeni_komsu"] == olay0["olay_yeni_komsu"] + 1
    for i in range(1, 4):
        u.selam_al(6, 4.1 + 0.25 * i, 1, 38)
    u.calis(10.0)
    assert u.b4.ardil == 5                               # m_6 102 > m_5 100
    # Tek başına ardıl değişimi: 5'in ilanı 46'ya çıkar (m 110); düzgün
    # maliyet geçince ardıl 6 olur, C 100 → 102: %2, olay değil.
    for k in range(40):
        u.selam_al(5, 10.1 + 0.1 * k, 1, 46)
        if u.b4.ardil == 6:
            break
    assert u.b4.ardil == 6 and u.b6.sayac["olay_maliyet"] == 0
    u.selam_al(5, 14.5, 1, 46, bit=True)                 # komşunun durumu
    assert u.b6.sayac["olay_maliyet"] == 0               # olay değil
    u.b4.istek_al(7, 14.6, 1, 5)                         # isteğe yanıt
    u.kanca(14.6)
    assert u.b6.sayac["olay_istek"] == olay0["olay_istek"] + 1
    u.selam_al(6, 14.7, 1, SON)
    u.selam_al(5, 14.8, 1, SON)                          # sonlu → ∞
    assert u.b6.sayac["olay_sonsuz_sonlu"] >= 1
    u.saniye(14.9, 15.9, 0.9)                            # bit değişti
    assert u.b6.sayac["olay_bit"] == 1
    # Geçitte maliyet hep 0: maliyet olayı yok.
    g = _N(kimlik=0, gecit=0)
    g.kanca(0.0)
    g.calis(10.0)
    assert g.b6.sayac["olay_maliyet"] == 0
    assert all(y["maliyet"] == 0 for _, y in g.selamlar)


# --- madde 6 ---------------------------------------------------------------
def test_6_titresim():
    u = _yollu(C_j=36)
    for t, x in u.uyandirmalar:
        if x.etiket.startswith(ETIKET_SELAM):
            assert x.jitter_s == pytest.approx(D.TITRESIM_ORANI * u.b6.I) or \
                x.jitter_s <= D.TITRESIM_ORANI * D.I_MAX + 1e-12
    u.selam_al(5, 4.1, 1, SON)                           # açlık: çoklu yayın istek
    u.selam_al(8, 4.2, 1, 500)                           # uygulanamaz ilanlı komşu
    for i in range(1, 4):
        u.selam_al(8, 4.2 + 0.25 * i, 1, 500)
    coklu = [x for _, x in u.istekler if x.hedef is None]
    assert coklu and all(x.jitter_s == pytest.approx(
        D.TITRESIM_ORANI * D.ISTEK_ARALIK_S) for x in coklu)
    v = _yollu(C_j=36)
    v.selam_al(5, 4.1, 1, 200)                           # uygulanamaz: yok sayma
    tek = [x for _, x in v.istekler if x.hedef is not None]
    assert tek and all(x.jitter_s == 0.0 for x in tek)   # tek alıcılı: titreşimsiz


# --- madde 7 ---------------------------------------------------------------
def test_7_kanal_kilidinde_selam_kurulur():
    u = _N()
    u.kanca(180.0)
    u.saniye(182.7, 183.7, 0.9)                          # kilit
    for n in range(184, 191):
        u.saniye(n - 0.3, n + 0.7, 0.9)
    assert u.b6.sayac["kilitte_kurulan"] >= 5            # kilitte de kurulur


# --- madde 8 ---------------------------------------------------------------
def test_8_uyandirma_nesli_ve_son_tarih():
    u = _N()
    u.kanca(0.0)
    u.calis(0.5)                                         # 0,001'de ilk selam
    etiketler = [x.etiket for _, x in u.uyandirmalar]
    assert etiketler == [f"{ETIKET_SELAM}1", f"{ETIKET_SELAM}2"]
    n = len(u.selamlar)
    u.kanca(1.0, f"{ETIKET_SELAM}1")                     # eski nesil
    assert len(u.selamlar) == n                          # yok sayıldı
    # Kural 4a'nın son tarihi: ardılın aralığı 2,0; ilan 300,0'da.
    v = _N()
    for i in range(4):
        v.selam_al(5, 299.25 + 0.25 * i, 9, 100, aralik=2.0)
    v.calis(305.0)                                       # selam planı 305'i geçince
    son = [(t, x) for t, x in v.uyandirmalar
           if x.etiket.startswith(ETIKET_SON_TARIH)]
    assert len(son) == 1                                 # anı değişmedikçe bir kez
    t_kur, x = son[0]
    assert t_kur + x.gecikme_s == pytest.approx(305.0)
    assert any(x.hedef == 5 and dict(x.yuk)["kalan"] == 1
               for _, x in v.istekler)                   # rota isteği gitti


# --- madde 9 ---------------------------------------------------------------
def test_9_uyarlanir_aralik_kapali():
    u = _N(b=Bayraklar(uyarlanir_aralik=False))
    u.kanca(0.0)
    u.calis(9.0)
    z = u.zamanlar()
    assert [b - a for a, b in zip(z, z[1:])][:3] == pytest.approx([2.0] * 3)
    assert all(y["aralik"] == 220 for _, y in u.selamlar)
    u.selam_al(5, 9.2, 1, 100)                           # olay: öne çeker
    u.calis(9.21)
    assert u.zamanlar()[-1] == pytest.approx(9.2 + EK)
    assert u.b6.I == D.I_MAX and u.selamlar[-1][1]["aralik"] == 220


# --- madde 10 --------------------------------------------------------------
def test_10_ornek_senaryo():
    # 1 · Açılış: 0,30'da ilk selam; I 0,5 → 1, alan 1,1; sonra 1,30 (I → 2).
    u = _N()
    u.kanca(0.30)
    u.calis(5.5)
    assert u.zamanlar()[:4] == pytest.approx(
        [0.30 + EK, 1.30 + EK, 3.30 + EK, 5.30 + EK])
    assert [y["sira"] for _, y in u.selamlar][:2] == [0, 1]
    assert [y["aralik"] for _, y in u.selamlar][:2] == [110, 220]
    # 2 · Bit değişimi: planlı selam 152,9'da (I = 2); 153,4'te bit 1.
    b = _N()
    b.kanca(149.9)
    b.calis(153.0)
    assert b.zamanlar()[-1] == pytest.approx(152.9 + EK)
    b.saniye(152.4 + EK, 153.4 + EK, 0.9)                # kilit: bit 1
    b.calis(157.0)
    z = [t for t in b.zamanlar() if t > 153.0]
    assert z[:4] == pytest.approx([153.4 + 2 * EK, 153.9 + 2 * EK,
                                   154.9 + 2 * EK, 156.9 + 2 * EK])
    assert [y["aralik"] for t, y in b.selamlar if t > 153.0][:3] == [55, 110, 220]
    assert b.selamlar[-1][1]["bit"] is True
    # 3–4 · Maliyet: C_ilan 205; 224 olay değil (19 < 30,75); 244 olay.
    c = _yollu(C_j=141)                                  # C 205
    z = c.zamanlar()[-1]
    assert c.b6.C_ilan == 205
    c.selam_al(5, z + 0.1, 1, 160)                       # 224: olay değil
    assert c.b6.sayac["olay_maliyet"] == 0
    c.selam_al(5, z + 0.6, 1, 180)                       # 244: olay
    assert c.b6.sayac["olay_maliyet"] == 1
    c.calis(z + 0.6 + 2 * EK)
    assert c.zamanlar()[-1] == pytest.approx(z + 0.6 + EK)
    assert c.selamlar[-1][1]["maliyet"] == 244
    # 6 · Geri çekme: açlık, C ∞: olay, selam en kısa arayla
    # (olay anında ya da son selamdan 0,5 s sonra, hangisi geçse).
    t_ev = c.zamanlar()[-1] + 0.6
    c.calis(t_ev)
    son = c.zamanlar()[-1]
    c.selam_al(5, t_ev, 1, SON)
    beklenen = max(t_ev + EK, son + 0.5)
    c.calis(beklenen + EK)
    assert c.zamanlar()[-1] == pytest.approx(beklenen)
    assert c.selamlar[-1][1]["maliyet"] == SON
    # 7 · Rota isteğinin yanıtı (l'nin tarafı): son selamı 304,0'da, istek
    # 305,0'da gelir; kural 12 "hemen gönder", en kısa ara dolmuştur.
    l = _N(kimlik=11)
    for i in range(4):
        l.selam_al(0, 296.0 + 0.25 * i, 9, 0)            # komşusu geçit
    l.calis(304.0)
    son = l.zamanlar()[-1]
    assert son <= 304.0
    l.calis(305.0)
    l.b4.istek_al(9, 305.0, 9, 1)
    l.kanca(305.0)
    l.calis(305.0 + 2 * EK)
    assert l.zamanlar()[-1] == pytest.approx(305.0 + EK)
    # 8 · Kendim kanal kilidinde: 183,7'de bit 1; selamlar 183,7 · 184,2 ·
    # 185,2 · 187,2 · 189,2'de kurulur; kilit bitince olay, alan 0,55.
    k = _N()
    k.kanca(180.0)
    k.calis(183.6)
    k.saniye(182.7, 183.7, 0.9)
    for n in range(184, 190):
        k.saniye(n - 0.3, n + 0.7, 0.9)
    k.calis(190.6)
    kilit = [t for t in k.zamanlar() if 183.6 < t < 190.6]
    assert kilit == pytest.approx([183.7 + EK, 184.2 + EK, 185.2 + EK,
                                   187.2 + EK, 189.2 + EK])
    k.saniye(189.7, 190.7, 0.1)                          # kilit bitti: bit 0
    k.calis(190.7 + 2 * EK)
    assert k.zamanlar()[-1] == pytest.approx(190.7 + EK)
    assert k.selamlar[-1][1]["aralik"] == 55 and k.selamlar[-1][1]["bit"] is False
