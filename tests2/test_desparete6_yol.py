"""DESPARETE 6 · B4 · yol — birim testleri (`v2/bilesen/B4-YOL.md` §13; madde
numaraları test adlarında). B1, B2 ve B3 gerçek nesnelerdir; kanca sırası
kabuğunki gibidir (B1 → B2 → B3 → B4). Madde 12 simülatörsüz küçük bir test
dünyasıdır: 8 düğümün her birinde B1–B4, rastgele maliyet değişimleri,
kopmalar, açlık ve tur artışları; her olaydan sonra ardıl grafiği denetlenir."""

from __future__ import annotations

import math
import random

import pytest

from protokoller.desparete6_bag import BagDurumu
from protokoller.desparete6_bicim import (
    INF, KATMANSIZ, MALIYET_SONSUZ, MALIYET_TAVAN, TAM, Bayraklar, Degerler)
from protokoller.desparete6_kanit import KaristirmaKaniti
from protokoller.desparete6_komsu import KomsuTablosu
from protokoller.desparete6_yol import O, S, Yol, uygulanabilir

D = Degerler()
GECIT = 0
SON = MALIYET_SONSUZ


class _D:
    """Bir düğümün B1–B4'ü; kabuğun sırasıyla."""

    def __init__(self, b=TAM, kimlik=9, gecit=GECIT):
        self.b1 = KomsuTablosu(D)
        self.b2 = KaristirmaKaniti(D, b)
        self.b3 = BagDurumu(D, b, gecit)
        self.b4 = Yol(kimlik, gecit, D, b)
        self.sira: dict[int, int] = {}

    def kanca(self, t):
        self.b1.zaman_isle(t)
        for x in (self.b2, self.b3, self.b4):
            x.kanca_basi()
        self.b2.kayitlari_isle(self.b1)
        self.b3.guncelle(t, self.b1, self.b2)
        self.b4.guncelle(t, self.b1, self.b2, self.b3)

    def selam(self, j, t, tur, C, oran=1.0, bit=False, aralik=10.0):
        s = self.sira.get(j, -1) + 1
        self.sira[j] = s
        self.b1.zaman_isle(t)
        self.b1.selam_al(j, t, s, aralik, oran)
        self.b2.selam_al(j, t, bit, self.b1)
        self.b4.ilan_al(j, t, tur, C, self.b1)
        self.kanca(t)

    def komsu(self, j, tur, C, oran=1.0, t0=0.0, aralik=10.0):
        """j'yi ölçülmüş bir komşu yapar (4 selam, 0,25 s arayla)."""
        for i in range(4):
            self.selam(j, t0 + 0.25 * i, tur, C, oran, aralik=aralik)
        return t0 + 0.75

    def olc(self, j, tur, C, oran=1.0, t0=-10.0, aralik=100.0):
        """j'yi erken ölçer (4 selam, 1 s arayla, t0'dan): sonra gelen bir
        karıştırma biti örnekleri bildirim aralığının öne çekilmiş başına
        düşürmesin (B3 kural 9; yeni komşunun bütün örnekleri düşerse bağ
        KULLANILMAZ olur)."""
        for i in range(4):
            self.selam(j, t0 + i, tur, C, oran, aralik=aralik)
        return t0 + 3.0

    def istek(self, g, t, istenen, kalan):
        self.b4.istek_al(g, t, istenen, kalan)
        self.kanca(t)

    def istekler(self):
        return [(x.hedef, x.istenen, x.kalan, x.tur) for x in self.b4.istekler]


def _M(oran):
    return math.ceil(64 / oran - 1e-9)


# --- madde 1 ---------------------------------------------------------------
def test_1_uygulanabilirlik():
    assert uygulanabilir(5, SON, (7, 100))              # ∞ hep
    assert uygulanabilir(5, 500, None)                  # FD yok
    assert uygulanabilir(8, 500, (7, 100))              # daha yeni tur
    assert uygulanabilir(7, 99, (7, 100))               # aynı turda küçük
    assert not uygulanabilir(7, 100, (7, 100))          # eşit: uygulanamaz
    assert not uygulanabilir(6, 10, (7, 100))           # eski tur
    assert uygulanabilir(0, 500, (65535, 100))          # 65535 → 0 taşması


# --- madde 2 ---------------------------------------------------------------
def test_2_yol_maliyeti():
    u = _D()
    u.komsu(5, 1, 100, oran=0.625)                      # M = 103
    (a,) = u.b4.aday_listesi()
    assert (a.komsu, a.m, a.sinif, a.ardil) == (5, 203, O, True)
    assert u.b4.C == 203
    v = _D()
    v.komsu(5, 1, 0xFFF0, oran=0.625)
    assert v.b4.C == MALIYET_TAVAN                      # 0xFFFE'de doyar
    w = _D()
    w.komsu(5, 1, SON, oran=0.625)                      # ∞ ilan: aday değil
    assert w.b4.aday_listesi() == () and w.b4.ardil is None


# --- madde 3 ---------------------------------------------------------------
def test_3_aday_kumesi():
    u = _D()
    t = u.komsu(1, 1, 100)                              # ardıl 1, FD (1, 164)
    assert u.b4.fd == (1, 164)
    for i in range(3):                                  # 2: KULLANILMAZ (3 örnek)
        u.selam(2, t + 0.1 * (i + 1), 1, 10)
    u.komsu(7, 1, 70, t0=t + 0.4)                       # 7: sonra S olacak
    u.komsu(3, 1, SON, t0=t + 2)                        # 3: ∞ ilan
    u.komsu(4, 1, 164, t0=t + 3)                        # 4: uygulanamaz (= FD)
    u.komsu(5, 1, 50, t0=t + 4, aralik=0.5)             # 5: 1,75 s'de bayatlar
    u.komsu(6, 1, 60, t0=t + 5)                         # 6: O
    u.selam(7, t + 6, 1, 70, bit=True)                  # 7: S (örnekleri 3 s önce)
    u.kanca(t + 7.0)
    liste = u.b4.aday_listesi()
    assert [(a.komsu, a.sinif) for a in liste] == [(6, O), (1, O), (7, S)]
    assert 5 not in [a.komsu for a in liste]            # 4,75 + 1,75 aşıldı


# --- madde 4 ---------------------------------------------------------------
def test_4_secim_zorunlu_O_once_sonra_S():
    u = _D()
    u.olc(1, 1, 136, t0=-20.0)                          # m 200 (O)
    u.olc(2, 1, 86, t0=-10.0)                           # m 150
    assert u.b4.ardil == 2
    u.selam(2, 2.0, 1, 86, bit=True, aralik=100.0)      # 2 S'ye düşer
    assert u.b4.ardil == 1                              # O önce (daha pahalı da olsa)
    u.selam(1, 2.1, 1, SON, aralik=100.0)               # 1 ∞: O boş
    assert u.b4.ardil == 2                              # S'deki aday (E1)
    u.selam(1, 2.2, 2, 136, aralik=100.0)               # 1 yeni turla döner
    assert u.b4.ardil == 1                              # ardıl S'de, O doğdu


def test_4_istege_bagli_gecis_iki_maliyet_birden():
    # 2 baştan aday ama pahalı: bağı 2 ETX (M 128), ilanı 150 < FD 200, m 278.
    u = _D()
    u.olc(1, 1, 136, t0=0.0)                            # m 200, FD (1, 200)
    u.olc(2, 1, 150, oran=0.5, t0=4.0)                  # m 278, ms 278
    assert u.b4.ardil == 1 and u.b4._ilan[2].ms == 278.0
    u.selam(1, 20.0, 1, 136, aralik=100.0)
    u.selam(2, 20.1, 1, 60, oran=0.5, aralik=100.0)     # m_2 188 < 200, ms ~276
    assert u.b4.ardil == 1                              # ms henüz büyük
    for k in range(1, 60):                              # ms_2 188'e yaklaşır
        u.selam(1, 20.0 + 0.5 * k, 1, 136, aralik=100.0)
        u.selam(2, 20.1 + 0.5 * k, 1, 60, oran=0.5, aralik=100.0)
        if u.b4.ardil == 2:
            break
    # ms_2 = 188 + 90 · e^(−Δt/6) < 200  ⇔  Δt > 6 · ln 7,5 ≈ 12,1 s
    assert u.b4.ardil == 2 and 22 <= k <= 26
    # `duzgun_gecis` kapalı: yalnız anlık maliyet, hemen geçer.
    v = _D(Bayraklar(duzgun_gecis=False))
    v.olc(1, 1, 136, t0=0.0)
    v.olc(2, 1, 150, oran=0.5, t0=4.0)
    v.selam(2, 20.1, 1, 60, oran=0.5, aralik=100.0)
    assert v.b4.ardil == 2


def test_4_esitlik_sirasi():
    u = _D()
    u.komsu(5, 1, 136, oran=0.5)                        # M 128, m 264
    u.komsu(3, 1, 136, oran=0.5, t0=1.0)                # aynı m ve M
    assert u.b4.ardil == 5                              # mevcut ardıl
    x = _D()                                            # zorunlu seçimde küçük M
    x.olc(4, 1, 72, oran=1 / 3, t0=0.0)                 # M 192 + 72 = 264
    x.olc(3, 1, 136, oran=0.5, t0=4.0)                  # M 128 + 136 = 264
    assert x.b4.ardil == 4                              # mevcut ardıl kalır
    x.selam(4, 10.0, 1, SON, oran=1 / 3, aralik=100.0)
    assert x.b4.ardil == 3
    x.selam(3, 10.1, 1, SON, oran=0.5, aralik=100.0)
    assert x.b4.aclik
    x.b4.ilan_al(4, 10.2, 2, 72, x.b1)
    x.b4.ilan_al(3, 10.2, 2, 136, x.b1)
    x.kanca(10.2)                                       # ikisi birlikte döner
    assert x.b4.ardil == 3                              # eşit m, küçük M
    y = _D()                                            # eşit m ve M: küçük adres
    y.olc(5, 1, 136, oran=0.5, t0=0.0)
    y.olc(3, 1, 136, oran=0.5, t0=4.0)
    y.selam(5, 10.0, 1, SON, oran=0.5, aralik=100.0)
    y.selam(3, 10.1, 1, SON, oran=0.5, aralik=100.0)
    y.b4.ilan_al(5, 10.2, 2, 136, y.b1)
    y.b4.ilan_al(3, 10.2, 2, 136, y.b1)
    y.kanca(10.2)
    assert y.b4.ardil == 3


# --- madde 5 ---------------------------------------------------------------
def test_5_duzgunlestirme():
    u = _D(Bayraklar(duzgun_gecis=True))
    u.komsu(1, 1, 136)                                  # m 200
    r = u.b4._ilan[1]
    assert r.ms == 200.0                                # yeni adayda m ile başlar
    u.selam(1, 1.0, 1, 36)                              # m 100
    u.kanca(1.0 + D.DUZ_S)
    beklenen = 200.0 + (100 - 200) * (1 - math.exp(-(0.25 / D.DUZ_S)))
    beklenen += (100 - beklenen) * (1 - math.exp(-1.0))
    assert r.ms == pytest.approx(beklenen)
    # S'deki aday da güncellenir.
    u.selam(1, 8.0, 1, 36, bit=True)
    once = r.ms
    u.kanca(12.0)
    assert u.b4.aday_listesi()[0].sinif == S and r.ms != once


# --- madde 6 ---------------------------------------------------------------
def test_6_fd():
    u = _D()
    u.komsu(1, 3, 100)                                  # C 164
    assert u.b4.fd == (3, 164)
    u.selam(1, 1.0, 3, 90)                              # aynı tur, küçük: güncellenir
    assert u.b4.fd == (3, 154)
    u.selam(1, 2.0, 3, 95)                              # büyük: değişmez
    assert u.b4.fd == (3, 154) and u.b4.C == 159
    u.selam(1, 3.0, 4, 200)                             # yeni tur: yeniden kurulur
    assert u.b4.fd == (4, 264)
    u.selam(1, 4.0, 4, SON)                             # geri çekme FD'yi değiştirmez
    assert u.b4.C == SON and u.b4.fd == (4, 264)
    u.kanca(4.0 + D.FD_UNUT_S + 0.1)
    assert u.b4.fd is None                              # `FD_UNUT_S`


# --- madde 7 ---------------------------------------------------------------
def test_7_yok_sayma():
    u = _D()
    u.komsu(1, 1, 100)                                  # FD (1, 164)
    u.komsu(2, 1, 150, t0=1.0)                          # m 214, ikinci aday
    u.selam(1, 2.0, 1, 170)                             # uygulanamaz: yok say
    assert u.b4.ardil == 1 and u.b4.C == 164            # eski ilanla
    assert u.istekler() == [(1, 2, D.ISTEK_ATLAMA, "yok_sayma")]
    u.selam(1, 3.0, 1, 180)                             # yine: istek yok
    assert u.istekler() == []
    u.selam(1, 4.0, 2, 180)                             # uygulanabilir (yeni tur)
    assert u.b4.ardil == 1 and u.b4.C == 244 and u.b4.fd == (2, 244)
    # Süre dolunca son ilan uygulanır; uygulanamıyorsa ardıl çıkar.
    v = _D()
    v.komsu(1, 1, 100)
    v.komsu(2, 1, 150, t0=1.0)
    v.selam(1, 2.0, 1, 170)
    v.kanca(2.0 + D.YOK_SAYMA_S - 0.01)
    assert v.b4.ardil == 1
    v.kanca(2.0 + D.YOK_SAYMA_S)
    assert v.b4.ardil == 2
    # ∞ ilan yok sayılmaz.
    w = _D()
    w.komsu(1, 1, 100)
    w.komsu(2, 1, 150, t0=1.0)
    w.selam(1, 2.0, 1, SON)
    assert w.b4.ardil == 2 and w.istekler() == []


# --- madde 8 ---------------------------------------------------------------
def test_8_aclik_ve_istek_dizisi():
    u = _D()
    u.komsu(1, 1, 100)                                  # FD (1, 164)
    u.komsu(2, 1, 170, t0=1.0)                          # uygulanamaz
    u.selam(1, 2.0, 1, SON)                             # açlık
    assert u.b4.aclik and u.b4.C == SON
    assert u.istekler() == [(None, 2, D.ISTEK_ATLAMA, "aclik")]
    u.kanca(2.3)
    assert u.istekler() == []
    gonderim = []
    for k in range(1, 30):
        u.kanca(2.0 + 0.25 * k)
        if u.istekler():
            gonderim.append(2.0 + 0.25 * k)
    assert gonderim[:4] == pytest.approx([2.5, 3.0, 3.5, 7.0])   # 3 yineleme, 5 s
    # Uygulanamaz ilanlı komşu yoksa istek gitmez.
    v = _D()
    v.komsu(1, 1, 100)
    v.selam(1, 2.0, 1, SON)
    assert v.b4.aclik and v.istekler() == []


def test_8_kendi_durumumda_bastirma_cikista_hemen():
    u = _D()
    u.komsu(1, 1, 100)
    u.komsu(2, 1, 170, t0=0.8)                          # örnekleri 1,55'e kadar
    u.b2.saniye_adimi(1.6, 2.0, 0.9, 70.0, 0.3)         # kendi durumum: kilit
    u.selam(1, 2.0, 1, SON)
    assert u.b4.aclik and u.istekler() == []            # bastırıldı
    u.kanca(3.0)
    assert u.istekler() == []
    u.b2.saniye_adimi(2.0, 3.1, 0.1, 70.0, 0.3)         # çıkış
    u.kanca(3.1)
    assert u.istekler() == [(None, 2, D.ISTEK_ATLAMA, "aclik")]


# --- madde 9 ---------------------------------------------------------------
def test_9_istek_gelince_yanit_ve_gecit():
    u = _D()
    u.komsu(1, 5, 100)                                  # rotam (5, 164)
    u.istek(3, 1.0, 5, 10)
    assert "istek_yaniti" in u.b4.hemen and u.istekler() == []
    g = _D(kimlik=GECIT)
    g.kanca(0.0)
    assert g.b4.ilan() == (D.TUR_BASLANGIC, 0)
    g.istek(3, 1.0, 5, 10)                              # turum 1 < 5: bir artar
    assert g.b4.tur == 2 and "tur_artti" in g.b4.hemen
    g.istek(3, 1.1, 2, 10)                              # 2 ≥ 2: yanıt, artmaz
    assert g.b4.tur == 2 and "istek_yaniti" in g.b4.hemen


def test_9_iletme_bastirma_ve_geri_yayilma():
    u = _D()
    u.komsu(1, 5, 100)                                  # ardıl 1
    u.komsu(2, 5, 120, t0=1.0)                          # aday 2
    u.istek(7, 2.0, 6, 10)                              # tur 5 < 6: ilet
    assert u.istekler() == [(1, 6, 9, "iletme")]        # önce ardıl, h − 1
    u.istek(7, 2.5, 6, 10)                              # 1 s içinde: bastırılır
    assert u.istekler() == []
    u.istek(1, 3.6, 7, 10)                              # isteyen ardılın kendisi
    assert u.istekler() == [(2, 7, 9, "iletme")]        # sıradaki aday
    u.istek(7, 3.7, 6, 1)                               # h = 1: iletilmez
    assert u.istekler() == []
    u.selam(1, 4.0, 6, 100)                             # rotamın turu 6 oldu
    assert "tutulan_istek" in u.b4.hemen                # yanıt geri yayılır
    assert [x[0] for x in u.b4._iletilen] == [7]        # 7'lik kayıt bekliyor


# --- madde 10 --------------------------------------------------------------
def test_10_ilan():
    u = _D()
    u.komsu(1, 4, 100)
    assert u.b4.ilan() == (4, 164)                      # turu ardılınki
    u.selam(1, 1.0, 4, SON)
    assert u.b4.ilan() == (4, SON)                      # ∞'da FD'nin turu
    v = _D()
    assert v.b4.ilan() == (0, SON)                      # FD yok
    g = _D(kimlik=GECIT)
    g.kanca(0.0)
    assert g.b4.ilan() == (1, 0)                        # geçit: kendi turu


# --- madde 11 --------------------------------------------------------------
def test_11_olaylar():
    u = _D()
    for i in range(3):
        u.selam(1, 0.25 * i, 1, 100)
    assert "sonsuz_sonlu" not in u.b4.hemen
    u.selam(1, 0.75, 1, 100)                            # ∞ → sonlu
    assert "sonsuz_sonlu" in u.b4.hemen
    u.komsu(2, 1, 60, t0=1.0)                           # ardıl değişti
    assert u.b4.ardil == 2
    assert u.b4.hemen == set()                          # tek başına olay değil
    u.selam(2, 2.0, 2, 60)                              # tur değişti, istek yok
    assert u.b4.ilan()[0] == 2 and u.b4.hemen == set()
    u.selam(2, 3.0, 2, SON)                             # 1 eski turlu: açlık
    assert u.b4.aclik and "sonsuz_sonlu" in u.b4.hemen  # sonlu → ∞


# --- madde 12 --------------------------------------------------------------
def _dongu_var(ag) -> bool:
    for u in ag.values():
        gorulen, x = set(), u.b4.kimlik
        while x is not None and x != GECIT:
            if x in gorulen:
                return True
            gorulen.add(x)
            x = ag[x].b4.ardil
    return False


@pytest.mark.parametrize("tohum", [1, 2, 3, 4, 5])
def test_12_dongusuzluk_kucuk_test_dunyasi(tohum):
    """8 düğüm; rastgele bağ kaliteleri, maliyet değişimleri, kopmalar ve
    geri dönüşler. Selamlar ve tur istekleri anında teslim edilir. Her
    kancadan sonra bütün düğümlerin ardıl grafiği döngüsüz olmalı."""
    rng = random.Random(tohum)
    N = 8
    ag = {i: _D(TAM, kimlik=i) for i in range(N)}
    for u in ag.values():
        u.b4.kanca_basi()
    bag: dict[tuple[int, int], float] = {}
    for i in range(N):
        for j in range(i + 1, N):
            if rng.random() < 0.55:
                bag[(i, j)] = bag[(j, i)] = rng.uniform(0.3, 1.0)
    t, olay, tur_artisi, aclik = 0.0, 0, 0, 0

    def gonder(i, t):
        nonlocal olay
        u = ag[i]
        tur, C = u.b4.ilan()
        for j in range(N):
            q = bag.get((i, j))
            if j == i or q is None:
                continue
            v = ag[j]
            s = v.sira.get(i, -1) + 1
            v.sira[i] = s
            v.b1.zaman_isle(t)
            v.b1.selam_al(i, t, s, 1.0, q)
            v.b2.selam_al(i, t, False, v.b1)
            v.b4.ilan_al(i, t, tur, C, v.b1)
            v.kanca(t)
            olay += 1
            assert not _dongu_var(ag), (tohum, t, i, j)
            istekleri_dagit(j, t)

    def istekleri_dagit(i, t, derinlik=0):
        nonlocal olay
        for x in list(ag[i].b4.istekler):
            hedefler = ([x.hedef] if x.hedef is not None else
                        [j for j in range(N) if (i, j) in bag])
            for j in hedefler:
                if (i, j) not in bag:
                    continue
                ag[j].istek(i, t, x.istenen, x.kalan)
                olay += 1
                assert not _dongu_var(ag), (tohum, t, "istek", i, j)
                if derinlik < 8:
                    istekleri_dagit(j, t, derinlik + 1)

    while t < 240.0:
        t = round(t + 0.05, 2)
        i = rng.randrange(N)
        if rng.random() < 0.6 or ag[i].b4.hemen:
            gonder(i, t)
        r = rng.random()
        if r < 0.01:                                    # maliyet değişimi
            (a, b), _ = rng.choice(list(bag.items())), None
            bag[(a, b)] = bag[(b, a)] = rng.uniform(0.2, 1.0)
        elif r < 0.016 and len(bag) > 2 * (N - 1):      # kopma
            (a, b) = rng.choice(list(bag))
            del bag[(a, b)], bag[(b, a)]
        elif r < 0.022:                                 # yeni ya da dönen bağ
            a, b = rng.sample(range(N), 2)
            bag[(a, b)] = bag[(b, a)] = rng.uniform(0.3, 1.0)
        aclik += sum(1 for u in ag.values() if u.b4.aclik)
    tur_artisi = ag[GECIT].b4.sayac["tur_artisi"]
    assert olay > 2000
    assert tur_artisi >= 1 and aclik > 0                # dünya kolay değildi


# --- madde 13 --------------------------------------------------------------
def test_13_ornek_senaryo():
    """§12 (maliyetler birim: ETX × 64). i'nin FD'si (7, 2,0 = 128)."""
    j, k, l, m = 1, 2, 3, 4
    u = _D()
    u.b4.fd, u.b4._fd_t = (7, 128), 0.0
    # 1 · Olağan: j (7 · 1,2 = 77), k (7 · 1,4 = 90), l (7 · 2,3 = 148).
    u.olc(j, 7, 77, oran=1 / 1.1, t0=-20.0)             # bağ 1,1 → 71
    u.olc(k, 7, 90, oran=1 / 1.3, t0=-15.0)             # bağ 1,3 → 84
    u.olc(l, 7, 148, oran=1.0, t0=-10.0)                # bağ 1,0 → 64
    assert [(a.komsu, a.m) for a in u.b4.aday_listesi()] == [(j, 148), (k, 174)]
    assert u.b4.ardil == j and u.b4.ilan() == (7, 148)
    assert u.b4.fd == (7, 128)                          # 148 > 128: değişmez
    # 2 · Ardıl karıştırılıyor: j SON ÇARE, zorunlu geçiş k'ye.
    u.selam(j, 3.0, 7, 77, oran=1 / 1.1, bit=True, aralik=100.0)
    assert u.b4.ardil == k and u.b4.ilan() == (7, 174)
    # 3 · Karıştırma bitiyor: j OLAĞAN, maliyeti hariç aralıkla 1,1'de.
    u.selam(j, 4.0, 7, 77, oran=1 / 1.1, bit=False, aralik=100.0)
    assert u.b4.ardil == j and u.b4.C == 148
    # 4 · Uygulanamaz ilan (7, 2,1 = 135): yok sayılır, istek (istenen 8).
    u.selam(j, 5.0, 7, 135, oran=1 / 1.1, aralik=100.0)
    assert u.b4.ardil == j and u.b4.C == 148
    assert u.istekler() == [(j, 8, D.ISTEK_ATLAMA, "yok_sayma")]
    u.selam(j, 5.5, 8, 135, oran=1 / 1.1, aralik=100.0)               # yanıt: yeni tur
    assert u.b4.ilan() == (8, 206) and u.b4.fd == (8, 206)
    # 5 · Açlık: j ve k ∞; l'nin ilanı (8, 3,5 = 224) uygulanamaz.
    u.selam(l, 5.6, 8, 224, aralik=100.0)
    u.selam(k, 5.7, 7, SON, oran=1 / 1.3, aralik=100.0)
    u.selam(j, 5.8, 8, SON, oran=1 / 1.1, aralik=100.0)
    assert u.b4.aclik and u.b4.ilan() == (8, SON)
    assert u.istekler() == [(None, 9, D.ISTEK_ATLAMA, "aclik")]
    u.selam(l, 6.0, 9, 224, aralik=100.0)                             # yeni tur
    assert u.b4.ardil == l and u.b4.ilan() == (9, 288)
    assert u.b4.fd == (9, 288)
    # 6 · Susan komşu: k'nin ilanı 3,5 × 2,2 = 7,7 s sonra ∞ sayılır.
    v = _D()
    v.komsu(k, 1, 90, oran=1 / 1.3, aralik=2.2)         # son ilan 0,75'te
    v.kanca(0.75 + 7.7)
    assert v.b4.ardil == k
    v.kanca(0.75 + 7.71)
    assert v.b4.ardil is None
    # 7 · Süre dolmadan istek (kural 4a): l'nin aralığı 2,0; son ilan 300,0.
    w = _D()
    w.komsu(l, 9, 224, t0=299.25, aralik=2.0)           # son ilan 300,0
    w.kanca(304.9)
    assert w.istekler() == []
    w.kanca(305.0)                                      # yaş 5,0 = 2,5 × 2
    assert w.istekler() == [(l, 9, 1, "sure")]
    w.kanca(305.05)
    assert w.istekler() == []                           # ilan başına bir
    w.selam(l, 305.1, 9, 224, aralik=2.0)               # tazelendi, tur artmaz
    assert w.b4.ardil == l and w.b4.ilan() == (9, 288)
    # 8 · Tercih edilir uygulanamaz ilan (kural 10a).
    x = _D()
    x.olc(l, 9, 224, t0=310.0)                          # ardıl l, FD (9, 288)
    x.olc(5, 9, 352, t0=314.0)                          # (9 · 5,5): yolu benden
    x.olc(m, 8, 192, oran=1 / 1.2, t0=318.0)            # eski turlu: uygulanamaz
    assert x.b4.ardil == l and x.istekler() == []       # l O'da: 10a yok
    x.selam(l, 333.0, 9, 224, bit=True, aralik=100.0)   # l S'ye düşer, O boş
    assert x.b4.ardil == l
    assert x.istekler() == [(m, 10, D.ISTEK_ATLAMA, "tercih")]
    x.selam(l, 333.5, 10, 224, bit=True, aralik=100.0)  # yeni tur önce l'den
    assert x.b4.fd == (10, 288)
    x.selam(m, 333.6, 10, 192, oran=1 / 1.2, aralik=100.0)   # 192 < 288
    assert x.b4.ardil == m and x.b4.ilan() == (10, 269)
    assert x.b4.fd == (10, 269)
    # 9 · Kendim karıştırılırken [338, 349]: m'nin son ilanı 338,5'te.
    y = _D()
    for n in range(5):                                  # 330,5 … 338,5
        y.selam(m, 330.5 + 2 * n, 10, 192, oran=1 / 1.2, aralik=2.0)
    y.b2.saniye_adimi(338.0, 339.0, 0.9, 70.0, 0.3)            # [338, ∞)
    for n in range(339, 349):
        y.b2.saniye_adimi(float(n), n + 1.0, 0.9, 70.0, 0.3)
    y.kanca(345.0)
    assert y.b4.ardil == m and y.istekler() == []       # yaş 0
    y.b2.saniye_adimi(349.0, 350.0, 0.1, 70.0, 0.3)            # [338, 349]
    y.kanca(350.0)
    assert y.b4.ardil == m                              # yaş 1,0 s
    assert y.b4.sure_istegi_ani(350.0, y.b1, y.b2) == pytest.approx(
        350.0 + (2.5 * 2.0 - 1.0))


# --- madde 14 --------------------------------------------------------------
def test_14_ilanin_yasi():
    u = _D()
    u.komsu(1, 1, 100, aralik=2.0)                      # son ilan 0,75; ömür 7
    u.b2.saniye_adimi(2.0, 3.0, 0.9, 70.0, 0.3)         # kendi [2, ∞)
    u.kanca(20.0)                                       # sürmekteki aralık: yaş 1,25
    assert u.b4.ardil == 1
    a = _D()
    a.komsu(1, 1, 100, aralik=2.0)
    a.b2.saniye_adimi(2.0, 3.0, 0.9, 70.0, 0.3)
    a.b2.saniye_adimi(3.0, 4.0, 0.1, 70.0, 0.3)         # [2, 3]
    a.kanca(8.74)                                       # yaş 8,74 − 0,75 − 1
    assert a.b4.ardil == 1
    a.kanca(8.76)
    assert a.b4.ardil is None
    # Geriye dönük açılan aralık: yaş her seçimde yeniden hesaplanır.
    v = _D()
    v.komsu(1, 1, 100, aralik=2.0)
    for n in range(30):
        v.b2.saniye_adimi(-30.0 + n, -29.0 + n, 0.1, 70.0, 0.3)
    v.b2.saniye_adimi(6.0, 7.0, 0.1, 10.0, 0.9)          # girişim 1
    v.b2.saniye_adimi(7.0, 8.0, 0.1, 10.0, 0.9)          # 2: [6, ∞)
    v.kanca(9.0)
    assert v.b4.ardil == 1                              # yaş 6,0 − 0,75 = 5,25
    # `HARIC_UST_S` kesmesi: 40 s'lik aralığın yalnız 30 s'si çıkarılır.
    w = _D()
    w.komsu(1, 1, 100, aralik=10.0)                     # ömür 35 s; son 0,75
    for n in range(1, 40):                              # kendi [1, ∞)
        w.b2.saniye_adimi(float(n), n + 1.0, 0.9, 70.0, 0.3)
    for n in range(2, 37):                              # selamı değil, verisi
        w.b1.cerceve_duyuldu(1, float(n), "veri")       # duyulur: silinmez
    w.kanca(36.0)
    assert w.b4.ardil == 1
    w.b2.saniye_adimi(40.0, 41.0, 0.1, 70.0, 0.3)        # [1, 40]
    for n in range(37, 66):
        w.b1.cerceve_duyuldu(1, float(n), "veri")
    w.kanca(65.0)                                       # 64,25 − 30 = 34,25
    assert w.b2.kendi_araliklar() == ((1.0, 40.0),)
    # Bağ bu arada d_f'si eskidiği için KULLANILMAZ (B1 kural 12); kesmenin
    # kendisi ilanın bayatlık işaretinde görülür.
    assert not w.b4._bilgi[1].bayat
    w.kanca(66.0)                                       # 35,25 > 35
    assert w.b4._bilgi[1].bayat
    # Katman kapalıyken yaş kesintisiz.
    x = _D(KATMANSIZ)
    x.komsu(1, 1, 100, aralik=2.0)
    x.b2.saniye_adimi(2.0, 3.0, 0.9, 70.0, 0.3)
    x.kanca(7.76)
    assert x.b4.ardil is None


# --- madde 15 --------------------------------------------------------------
def test_15_sure_dolmadan_istek():
    u = _D()
    u.komsu(1, 3, 100, aralik=2.0)                      # son ilan 0,75
    assert u.b4.sure_istegi_ani(1.0, u.b1, u.b2) == pytest.approx(5.75)
    u.kanca(5.74)
    assert u.istekler() == []
    u.kanca(5.75)
    assert u.istekler() == [(1, 3, 1, "sure")]
    u.kanca(5.8)
    assert u.istekler() == []                           # ilan başına bir kez
    assert u.b4.sure_istegi_ani(5.8, u.b1, u.b2) == INF
    u.selam(1, 6.0, 3, 100, aralik=2.0)                 # yeni ilan: baştan
    u.kanca(11.0)
    assert u.istekler() == [(1, 3, 1, "sure")]
    # Alıcıda: rota isteği iletilmez, geçit tur artırmaz (kural 12).
    a = _D(kimlik=1)
    a.komsu(GECIT, 3, 0)
    a.istek(9, 2.0, 3, 1)
    assert "istek_yaniti" in a.b4.hemen and a.istekler() == []
    g = _D(kimlik=GECIT)
    g.kanca(0.0)
    g.istek(9, 1.0, 1, 1)
    assert g.b4.tur == 1 and "istek_yaniti" in g.b4.hemen
    # Ardıl değişince kayıt silinir; kendi durumumda bastırılır; bayraklar.
    v = _D()
    v.komsu(1, 3, 100, aralik=2.0)
    v.b2.saniye_adimi(5.0, 5.7, 0.9, 70.0, 0.3)
    v.kanca(5.75)
    assert v.istekler() == []                           # kendi durumum
    for b in (Bayraklar(sure_istegi=False), Bayraklar(ilan_omru=False)):
        w = _D(b)
        w.komsu(1, 3, 100, aralik=2.0)
        w.kanca(5.75)
        assert w.istekler() == []


# --- madde 16 --------------------------------------------------------------
def _tercih_kur(b=TAM, C_m=192, oran_m=1 / 1.2, sinif_m_s=False, tur_m=8):
    """Ardıl l S'de (FD (9, 288)); m uygulanamaz (eski tur)."""
    x = _D(b)
    x.olc(3, 9, 224, t0=-20.0)                          # l
    x.olc(4, tur_m, C_m, oran=oran_m, t0=-15.0)
    if sinif_m_s:
        x.selam(4, 1.9, tur_m, C_m, oran=oran_m, bit=True, aralik=100.0)
    x.selam(3, 2.0, 9, 224, bit=True, aralik=100.0)     # l S
    return x


def test_16_tercih_edilir_uygulanamaz_ilan():
    x = _tercih_kur()
    assert x.istekler() == [(4, 10, D.ISTEK_ATLAMA, "tercih")]
    # Bekleme: `YOK_SAYMA_S` boyunca, istenen tur ne olursa olsun, yeni yok.
    x.selam(3, 3.0, 9, 224, bit=True, aralik=100.0)
    assert x.istekler() == []
    x.kanca(2.0 + D.YOK_SAYMA_S + 0.01)
    assert x.istekler() == [(4, 10, D.ISTEK_ATLAMA, "tercih")]
    # `C_j` < C: yolu benden geçebilecek komşuya gitmez.
    y = _tercih_kur(C_m=288)
    assert y.istekler() == []
    # Aynı sınıf: `TERCIH_FARKI` sınırı (eşitlik dâhil).
    z = _D()
    z.komsu(3, 9, 224)                                  # ardıl l, m 288 (O)
    z.komsu(4, 8, 96, oran=1.0, t0=1.0)                 # m_j 160 = 288 − 128
    assert z.istekler() == [(4, 10, D.ISTEK_ATLAMA, "tercih")]
    z2 = _D()
    z2.komsu(3, 9, 224)
    z2.komsu(4, 8, 97, oran=1.0, t0=1.0)                # 161 + 128 > 288
    assert z2.istekler() == []
    # S sınıfındaki j, ardıl S'deyken aynı sınıftır: fark gerekir
    # (m_j 269 + 128 > 288).
    s = _tercih_kur(sinif_m_s=True)
    assert s.istekler() == []
    # KULLANILMAZ, ∞ ve bayat ilanlı komşuya gitmez.
    k = _D()
    k.komsu(3, 9, 224)
    for i in range(3):
        k.selam(4, 1.0 + 0.25 * i, 8, 96)                # 3 örnek: KULLANILMAZ
    assert k.istekler() == []
    # Kendi durumum ve bayrak.
    q = _D()
    q.komsu(3, 9, 224)
    q.b2.saniye_adimi(0.5, 1.0, 0.9, 70.0, 0.3)
    q.komsu(4, 8, 96, oran=1.0, t0=1.0)
    assert q.istekler() == []
    f = _tercih_kur(Bayraklar(tercih_istegi=False))
    assert f.istekler() == []


def test_16_birden_cok_ve_10_11_beklemesi():
    y = _D()
    y.komsu(3, 9, 224)
    y.b4.ilan_al(6, 0.9, 8, 90, y.b1)
    y.b4.ilan_al(4, 0.9, 8, 80, y.b1)
    for i in range(4):                                  # ikisi birlikte ölçülür
        for j in (4, 6):
            s = y.sira.get(j, -1) + 1
            y.sira[j] = s
            y.b1.selam_al(j, 1.0 + 0.25 * i, s, 10.0, 1.0)
        y.b4.ilan_al(6, 1.0 + 0.25 * i, 8, 90, y.b1)
        y.b4.ilan_al(4, 1.0 + 0.25 * i, 8, 80, y.b1)
        y.kanca(1.0 + 0.25 * i)
    assert ("tercih" in [r[3] for r in y.istekler()]
            and y.istekler()[-1][0] == 4)
    # Kural 10'un isteğinden sonra (istenen aynı) 10a bekler.
    z = _D()
    z.olc(1, 9, 100, t0=-20.0)                          # ardıl 1, FD (9, 164)
    z.selam(1, 10.0, 9, 100, bit=True, aralik=100.0)    # 1 S'de
    z.selam(1, 10.5, 9, 200, bit=True, aralik=100.0)    # uygulanamaz: yok say
    assert z.istekler() == [(1, 10, 64, "yok_sayma")]
    z.komsu(4, 8, 96, oran=1.0, t0=11.0)                # O'da, C 96 < 164
    assert "tercih" not in [r[3] for r in z.istekler()]
    assert z.b4.sayac["istek_tercih"] == 0


# --- madde 17 --------------------------------------------------------------
def test_17_istek_gelince_28_kasim_ekleri():
    u = _D()
    u.komsu(1, 5, 100)
    u.selam(1, 1.0, 5, SON)                             # rotam ∞
    u.istek(7, 2.0, 5, 1)                               # rota isteği
    assert "rota_istegi_sonsuz" in u.b4.hemen
    u.istek(7, 2.1, 6, 10)                              # ∞ rotayla iletmez
    assert u.istekler() == []


# --- madde 18 --------------------------------------------------------------
def test_18_olcum_beyanlari():
    # Bağ KULLANILMAZ olunca kopma; yeni ardılla aynı kancada rota kuruldu.
    # 1 selam göndermeyi sürdürür ama 30 s'dir beni listelemiyor: d_f
    # tanımsız, maliyet ∞ (B1 kural 12–13).
    u = _D()
    u.olc(1, 1, 100, oran=0.5, t0=0.0)                  # m 228, FD (1, 228)
    u.olc(2, 1, 200, t0=4.0)                            # m 264: ardıl değil
    assert u.b4.ardil == 1
    for n in range(10, 40):
        u.selam(1, float(n), 1, 100, oran=None, aralik=100.0)
        if u.b4.beyanlar:
            break
    assert u.b4.beyanlar == [("kopma", 1), ("rota_kuruldu", 1)]
    assert u.b4.ardil == 2 and n == 34                  # d_f'nin yaşı 31 > 30
    # İlanın ömrü dolunca kopma.
    v = _D()
    v.komsu(1, 1, 100, aralik=2.0)                      # ömür 7 s
    v.komsu(2, 1, 150, t0=0.0, aralik=100.0)
    v.kanca(7.76)
    assert v.b4.beyanlar == [("kopma", 1), ("rota_kuruldu", 1)]
    assert v.b4.ardil == 2
    # Silinince kopma.
    w = _D()
    w.komsu(1, 1, 100, aralik=100.0)
    w.kanca(0.75 + D.T_SILME)
    assert w.b4.beyanlar == [("kopma", 1)] and w.b4.aclik
    w.komsu(2, 1, 150, t0=31.0)
    assert w.b4.beyanlar == [("rota_kuruldu", 1)]
    # S'ye düşüş, ∞ ilan, daha iyi adaya geçiş: beyan yok.
    x = _D()
    x.olc(1, 1, 100, t0=-20.0)
    x.olc(2, 1, 150, t0=-15.0)
    x.selam(1, 2.0, 1, 100, bit=True, aralik=100.0)     # S
    assert x.b4.ardil == 2 and x.b4.beyanlar == []
    x.selam(1, 2.1, 1, SON, aralik=100.0)
    x.selam(2, 2.2, 1, SON, aralik=100.0)               # ∞: açlık, beyan yok
    assert x.b4.aclik and x.b4.beyanlar == []
    # Kendi aralığımda ilanın ömrüyle kopma yok.
    y = _D()
    y.komsu(1, 1, 100, aralik=2.0)
    y.b2.saniye_adimi(1.0, 2.0, 0.9, 70.0, 0.3)
    y.kanca(10.0)
    assert y.b4.ardil == 1 and y.b4.beyanlar == []
