"""DESPARETE 6 · B3 · bağın durumu — birim testleri
(`v2/bilesen/B3-BAG-DURUMU.md` §13; madde numaraları test adlarında). B1 ve
B2 gerçek nesnelerdir; kanca sırası kabuğunki gibidir (B1 → B2 → B3)."""

from __future__ import annotations

import pytest

from protokoller.desparete6_bag import (
    BILDIRIM, GONDERICI, KULLANILMAZ, OLAGAN, SON_CARE, VERI_YOK, BagDurumu)
from protokoller.desparete6_bicim import (
    GONDERICISIZ, HARICSIZ, INF, KATMANSIZ, MALIYET_SONSUZ, MALIYET_TAVAN,
    TAM, Bayraklar, Degerler)
from protokoller.desparete6_kanit import KaristirmaKaniti
from protokoller.desparete6_komsu import KomsuTablosu

D = Degerler()
GECIT = 0


class _Dugum:
    """B1, B2 ve B3 birlikte; kabuğun sırasıyla."""

    def __init__(self, b=TAM):
        self.b1 = KomsuTablosu(D)
        self.b2 = KaristirmaKaniti(D, b)
        self.b3 = BagDurumu(D, b, GECIT)
        self.sira: dict[int, int] = {}

    def selam(self, j, t, oran=1.0, bit=False, aralik=1.0, kayip=0):
        """j'nin selamı; `kayip` kadar önceki selamı kaybolmuştu."""
        s = self.sira.get(j, -1) + 1 + kayip
        self.sira[j] = s
        self.b1.zaman_isle(t)
        self.b1.selam_al(j, t, s, aralik, oran)
        self.b2.selam_al(j, t, bit, self.b1)
        self.kanca(t)

    def kayit(self, j, t, deneme):
        """Veri çerçevemin sonucu (niyetsiz kanca), sonra niyetli bir kanca."""
        self.b1.zaman_isle(t)
        self.b1.veri_sonucu(j, t, deneme < 7, deneme - 1, "veri")
        self.kanca(t)

    def kanca(self, t):
        self.b1.zaman_isle(t)
        self.b3.kanca_basi()
        self.b2.kayitlari_isle(self.b1)
        self.b3.guncelle(t, self.b1, self.b2)

    def olc(self, j, t0, n=16, oran=1.0, adim=1.0):
        """j'den n selam, hepsi gelir; son selamın anını döndürür."""
        for i in range(n):
            self.selam(j, t0 + i * adim, oran)
        return t0 + (n - 1) * adim


# --- madde 1 ---------------------------------------------------------------
def test_1_maliyet():
    u = _Dugum()
    for i in range(3):
        u.selam(5, float(i), 0.625)
    assert u.b3.maliyet(5) == (INF, MALIYET_SONSUZ)      # n_s 3 < 4
    assert u.b3.durum(5) == KULLANILMAZ
    u.selam(5, 3.0, 0.625)
    E, M = u.b3.maliyet(5)
    assert E == pytest.approx(1.6) and M == 103          # ⌈102,4⌉
    assert u.b3.durum(5) == OLAGAN
    v = _Dugum()
    v.olc(6, 0.0, oran=1 / 1.1)
    assert v.b3.maliyet(6)[1] == 71                      # ⌈70,4⌉
    w = _Dugum()
    w.olc(7, 0.0, oran=1e-4)
    assert w.b3.maliyet(7)[1] == MALIYET_TAVAN           # 0xFFFE'de doyar


def test_1_maliyet_haric_araligiyla_istenir():
    u = _Dugum()
    t = u.olc(5, 0.0, oran=0.625)                        # 0–15 s
    u.b2.saniye_adimi(15.5, 16.5, 0.9, 70.0, 0.3)        # kendi aralığım [15,5, ∞)
    u.b1.zaman_isle(22.6)                                # 16,5 … 22,5: 7 sıfır
    u.kanca(22.6)
    assert u.b3.maliyet(5)[1] == 103                     # sıfırlar sayılmadı
    h = _Dugum(HARICSIZ)
    h.olc(5, 0.0, oran=0.625)
    h.b2.saniye_adimi(15.5, 16.5, 0.9, 70.0, 0.3)
    h.b1.zaman_isle(22.6)
    h.kanca(22.6)
    assert h.b3.maliyet(5)[1] > 103                      # ham ölçü
    assert t == 15.0


# --- madde 2 ---------------------------------------------------------------
def test_2_esik_yok():
    u = _Dugum()
    u.olc(5, 0.0, oran=0.05)                             # E = 20
    assert u.b3.maliyet(5)[1] == 1280
    assert u.b3.durum(5) == OLAGAN


# --- madde 3 ---------------------------------------------------------------
def test_3_durum_gecisleri_ve_olay():
    u = _Dugum()
    for i in range(3):
        u.selam(5, float(i), 0.8)
    assert u.b3.durum(5) == KULLANILMAZ and u.b3.degisenler == []
    u.selam(5, 3.0, 0.8)
    assert u.b3.durum(5) == OLAGAN and u.b3.degisenler == [5]
    assert u.b3.durum_t(5) == 3.0
    for i in range(4, 16):
        u.selam(5, float(i), 0.8)
    assert u.b3.degisenler == []
    # Bildirim aralığı 3 s öne çekilir: 13–16 s'nin örnekleri sayılmaz, 13
    # örnek kalır (yeni bir komşuda bu sayı 4'ün altına inip bağı
    # KULLANILMAZ yapabilir; kural 1 ve 9).
    u.selam(5, 16.0, 0.8, bit=True)
    assert u.b3.durum(5) == SON_CARE and u.b3.sebepler(5) == {BILDIRIM}
    assert u.b3.degisenler == [5]
    for t in (16.2, 16.4, 16.6):                         # gönderici de doğar
        u.kayit(5, t, 7)
    assert GONDERICI in u.b3.sebepler(5) and BILDIRIM in u.b3.sebepler(5)
    assert u.b3.degisenler == []                         # durum aynı: olay yok
    u.kayit(5, 16.8, 2)                                  # başarılı çerçeve
    assert u.b3.sebepler(5) == {BILDIRIM}
    u.selam(5, 17.0, 0.8, bit=False)
    assert u.b3.durum(5) == OLAGAN and u.b3.degisenler == [5]
    assert u.b3.sayac["olagan_son_care"] == 1
    assert u.b3.sayac["son_care_olagan"] == 1


# --- madde 4 ---------------------------------------------------------------
def test_4_bildirim():
    u = _Dugum()
    t = u.olc(5, 0.0, oran=0.8)
    u.selam(5, t + 1, 0.8, bit=True)
    assert BILDIRIM in u.b3.sebepler(5)
    u.kanca(t + 1.4)                                     # susmakla değişmez
    assert BILDIRIM in u.b3.sebepler(5)
    u.selam(5, t + 2, 0.8, bit=False)
    assert u.b3.sebepler(5) == frozenset()
    u.selam(5, t + 3, 0.8, bit=True)
    u.kanca(t + 3 + D.T_SILME)                           # silinir
    assert not u.b1.kayitli_mi(5)
    assert u.b3.durum(5) == KULLANILMAZ and u.b3.sebepler(5) == frozenset()
    k = _Dugum(Bayraklar(alici_bildirimi=False))
    t = k.olc(5, 0.0, oran=0.8)
    k.selam(5, t + 1, 0.8, bit=True)
    assert k.b3.durum(5) == OLAGAN


# --- madde 5 ---------------------------------------------------------------
def test_5_gonderici():
    u = _Dugum(Bayraklar(veri_yok=False))                # "veri yok"tan ayrı
    t = u.olc(5, 0.0, oran=0.8)                          # t = 15
    for x in (15.1, 15.2, 15.3):                         # olay 15,3'te
        u.kayit(5, x, 7)
    assert u.b3.sebepler(5) == {GONDERICI}
    u.kayit(5, 19.0, 7)                                  # başarısızlık uzatır
    u.kanca(23.9)
    assert u.b3.sebepler(5) == {GONDERICI}               # 23,9 − 19,0 ≤ 5
    u.kanca(24.1)
    assert u.b3.sebepler(5) == frozenset()               # 5 s doldu
    u.kayit(5, 24.5, 7)                                  # yine başarısız: döner
    assert u.b3.sebepler(5) == {GONDERICI}
    u.kayit(5, 24.7, 3)                                  # başarılı: hemen kalkar
    assert u.b3.sebepler(5) == frozenset()
    # Kendi aralığımdaki başarılı kayıt sebebi kaldırmaz.
    v = _Dugum()
    v.olc(5, 0.0, oran=0.8)
    for x in (15.1, 15.2, 15.3):
        v.kayit(5, x, 7)
    v.b2.saniye_adimi(16.0, 17.0, 0.9, 70.0, 0.3)        # [16, ∞)
    v.kayit(5, 16.5, 1)                                  # aralıkta: sayılmaz
    assert v.b3.sebepler(5) == {GONDERICI}
    assert t == 15.0


# --- madde 6 ---------------------------------------------------------------
def test_6_veri_yok():
    u = _Dugum(KATMANSIZ)                                # yalnız çekirdek
    u.olc(5, 0.0, oran=0.8)
    for x in (16.0, 16.5, 17.0):
        u.kayit(5, x, 7)
    assert u.b3.sebepler(5) == frozenset()               # 3 kayıt yetmez
    u.kayit(5, 17.5, 7)
    assert u.b3.sebepler(5) == {VERI_YOK} and u.b3.durum(5) == SON_CARE
    u.kanca(22.4)
    assert u.b3.sebepler(5) == {VERI_YOK}                # 22,4 − 17,5 ≤ 5
    u.kanca(22.6)
    assert u.b3.sebepler(5) == frozenset()               # kalktı
    u.kayit(5, 23.0, 7)                                  # yeni vazgeçme: döner
    assert u.b3.sebepler(5) == {VERI_YOK}
    u.kayit(5, 23.5, 4)                                  # başarılı: kalkar
    assert u.b3.sebepler(5) == frozenset()
    # Kendi aralığımdaki kayıtlar sayılmaz (gönderici kapalı, katman açık).
    v = _Dugum(GONDERICISIZ)
    v.olc(5, 0.0, oran=0.8)
    v.b2.saniye_adimi(16.0, 17.0, 0.9, 70.0, 0.3)        # [16, ∞)
    for x in (16.2, 16.4, 16.6, 16.8):
        v.kayit(5, x, 7)
    assert v.b3.sebepler(5) == frozenset()
    w = _Dugum(Bayraklar(veri_yok=False, karistirma_katmani=False))
    w.olc(5, 0.0, oran=0.8)
    for x in (16.0, 16.5, 17.0, 17.5):
        w.kayit(5, x, 7)
    assert w.b3.sebepler(5) == frozenset()               # bayrak kapalı


# --- madde 7 ---------------------------------------------------------------
def test_7_gecit_istisnasi():
    u = _Dugum()
    t = u.olc(GECIT, 0.0, oran=0.8)
    u.selam(GECIT, t + 1, 0.8, bit=True)
    for x in (t + 1.1, t + 1.2, t + 1.3):
        u.kayit(GECIT, x, 7)
    assert u.b3.durum(GECIT) == OLAGAN                   # bildirim, gönderici yok
    assert u.b3.sayac["gecit_istisnasi"] == 1
    u.kayit(GECIT, t + 1.4, 7)                           # 4 vazgeçme: veri yok
    assert u.b3.sebepler(GECIT) == {VERI_YOK}


# --- madde 8 ---------------------------------------------------------------
def test_8_haric_aralik():
    u = _Dugum()
    u.olc(5, 100.0, oran=0.8)
    u.selam(5, 155.1, 0.8, bit=True)                     # bildirim [155,1, ∞)
    u.b2.saniye_adimi(160.0, 161.0, 0.9, 70.0, 0.3)      # kendi [160, ∞)
    liste = u.b3.haric_listesi(5, u.b2)
    assert liste[0] == (160.0, 160.0 + D.HARIC_UST_S)    # üst süre
    assert liste[1][0] == pytest.approx(155.1 - D.BILDIRIM_PAYI_S)
    assert liste[1][1] == pytest.approx(152.1 + D.HARIC_UST_S)
    for b in (HARICSIZ, KATMANSIZ):
        v = _Dugum(b)
        v.olc(5, 100.0, oran=0.8)
        v.selam(5, 155.1, 0.8, bit=True)
        v.b2.saniye_adimi(160.0, 161.0, 0.9, 70.0, 0.3)
        assert v.b3.haric_listesi(5, v.b2) == ()


# --- madde 9 ---------------------------------------------------------------
def test_9_oran_listesi_yalniz_kendi_araliklarimla():
    u = _Dugum()
    u.olc(5, 0.0, oran=0.8)
    u.b2.saniye_adimi(15.5, 16.5, 0.9, 70.0, 0.3)        # [15,5, ∞)
    u.b1.zaman_isle(22.6)                                # 7 sıfır aralıkta
    assert u.b3.oran_listesi(22.6, u.b1, u.b2) == ((5, 1.0),)
    h = _Dugum(HARICSIZ)
    h.olc(5, 0.0, oran=0.8)
    h.b2.saniye_adimi(15.5, 16.5, 0.9, 70.0, 0.3)
    h.b1.zaman_isle(22.6)
    assert h.b3.oran_listesi(22.6, h.b1, h.b2) == ((5, 9 / 16),)   # ham


# --- madde 10 --------------------------------------------------------------
def test_10_sira_ayni_kancada_b2_olayi_b3te():
    u = _Dugum()
    u.olc(5, 0.0, oran=0.8)
    for x in (15.1, 15.2):
        u.kayit(5, x, 7)
    assert u.b3.durum(5) == OLAGAN
    u.b1.veri_sonucu(5, 15.3, False, 6, "veri")          # niyetsiz kanca
    u.kanca(15.4)                                        # B2'nin olayı, sonra B3
    assert u.b3.sebepler(5) == {GONDERICI}


# --- madde 11 --------------------------------------------------------------
def test_11_ornek_senaryo():
    """§12: i'nin komşuları j (1,6) ve k (2,1); geçit başka bir düğüm."""
    j, k = 1, 2
    u = _Dugum()
    for n in range(52):                                  # 100,0 … 151,0
        u.selam(j, 100.0 + n, 0.625)
        u.selam(k, 100.5 + n, 1 / 2.1)
    # 1 · Olağan.
    assert u.b3.maliyet(j)[1] == 103 and u.b3.maliyet(k)[1] == 135
    assert u.b3.durum(j) == u.b3.durum(k) == OLAGAN
    # 3 · j'ye giden çerçeveler (152,1 · 153,5 · 155,0) tam denemeyle biter.
    u.selam(j, 152.0, 0.625)
    for x in (152.1, 153.5):
        u.kayit(j, x, 7)
    assert u.b3.durum(j) == OLAGAN
    u.kayit(j, 155.0, 7)
    assert u.b3.sebepler(j) == {GONDERICI}
    # 2 · j girişimde: 153,0 ve 154,0'daki selamları kayboldu, 155,1'de bit 1.
    u.selam(j, 155.1, 0.3, bit=True, aralik=2.0, kayip=2)
    assert u.b3.sebepler(j) == {BILDIRIM, GONDERICI}
    liste = u.b3.haric_listesi(j, u.b2)
    assert liste[0][0] == pytest.approx(152.1)           # 155,1 − 3 s
    assert u.b3.maliyet(j)[1] == 103                     # 1,6'da kalır
    for x in (157.1, 159.1, 161.1, 163.1):               # bit 1 sürüyor
        u.selam(j, x, 0.3, bit=True, aralik=2.0)
    assert GONDERICI not in u.b3.sebepler(j)             # 155 + 5'te kalktı
    # 4 · Karıştırma bitiyor: 165,9'da bit 0.
    u.selam(j, 165.9, 0.3, bit=False, aralik=2.0, kayip=0)
    assert u.b3.durum(j) == OLAGAN and u.b3.maliyet(j)[1] == 103
    assert u.b2.bildirim_araliklari(j)[-1] == (155.1, 165.9)
    # 5 · Kanal kilidi (180,0–190,0). Önce j yine ardıl, çerçeveler gidiyor.
    for x in (167.9, 169.9, 171.9, 173.9, 175.9, 177.9, 179.9):
        u.selam(j, x, 0.625, aralik=2.0)
    for x in (170.0, 175.0, 179.5):
        u.kayit(j, x, 1)
    for x in (180.5, 181.2, 181.8):
        u.kayit(j, x, 7)
    assert u.b3.sebepler(j) == {GONDERICI} and u.b3.durum(j) == SON_CARE
    u.kanca(186.9)                                       # 181,8 + 5: kalktı
    assert u.b3.durum(j) == OLAGAN
    u.kayit(j, 187.0, 7)                                 # sebep hemen döner
    assert u.b3.sebepler(j) == {GONDERICI, VERI_YOK}     # son 4 kayıt vazgeçme
    for x in (190.0, 190.01, 190.02, 190.03, 190.04):    # kuyruktaki selamlar:
        u.selam(j, x, 0.625, aralik=2.0)                 # geri alma sıfırları siler
    u.kanca(192.1)                                       # 187 + 5: ikisi de kalkar
    assert u.b3.durum(j) == OLAGAN
    u.kayit(j, 192.2, 2)                                 # 2. denemede onay
    assert u.b3.durum(j) == OLAGAN and u.b3.maliyet(j)[1] == 103
    # 7 · Kendim karıştırılırken [238, 249]: ölçüler ve oranlar korunur.
    v = _Dugum()
    for n in range(38):                                  # 200,0 … 237,0
        v.selam(j, 200.0 + n, 0.625)
        v.selam(k, 200.5 + n, 1 / 2.1)
    v.b2.saniye_adimi(238.0, 239.0, 0.9, 70.0, 0.3)      # kilit: [238, ∞)
    for n in range(239, 249):
        v.b2.saniye_adimi(float(n), n + 1.0, 0.9, 70.0, 0.3)
    v.b2.saniye_adimi(249.0, 250.0, 0.1, 70.0, 0.3)      # [238, 249]
    for x in (240.0, 241.0, 242.0, 243.0):               # aralıkta vazgeçme
        v.b1.veri_sonucu(j, x, False, 6, "veri")
    v.kanca(249.4)                                       # selamlar kayboldu
    assert v.b2.kendi_araliklar() == ((238.0, 249.0),)
    assert v.b3.maliyet(j)[1] == 103 and v.b3.maliyet(k)[1] == 135
    assert v.b3.durum(j) == OLAGAN                       # vazgeçmeler sayılmadı
    assert dict(v.b3.oran_listesi(249.4, v.b1, v.b2)) == {j: 1.0, k: 1.0}
    # 6 · Veri yok (karıştırma eki kapalı): l (1,4).
    l, w = 3, _Dugum(KATMANSIZ)
    for n in range(16):
        w.selam(l, 204.0 + n, 1 / 1.4)
    for x in (220.0, 221.0, 222.0, 223.0):
        w.kayit(l, x, 7)
    assert w.b3.sebepler(l) == {VERI_YOK}
    w.kanca(228.1)
    assert w.b3.durum(l) == OLAGAN
