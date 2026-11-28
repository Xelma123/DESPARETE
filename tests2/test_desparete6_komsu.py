"""DESPARETE 6 · B1 · komşu ve bağın ölçüsü — birim testleri
(`v2/bilesen/B1-KOMSU-VE-BAG.md` §13; madde numaraları test adlarında)."""

from __future__ import annotations

from dataclasses import replace

import pytest

from protokoller.desparete6_bicim import INF, Degerler
from protokoller.desparete6_komsu import SILINEN, YENI, KomsuTablosu

D = Degerler()
ORAN = 230 / 255            # B6'nın 8 bitlik biçiminden çözülen oran


def _b1(**degisen) -> KomsuTablosu:
    return KomsuTablosu(replace(D, **degisen) if degisen else D)


def _selam(b1: KomsuTablosu, j: int, t: float, sira: int, aralik: float,
           oran=None) -> None:
    """Kabuğun sırası (kural 20): önce zaman olayları, sonra gözlem."""
    b1.zaman_isle(t)
    b1.selam_al(j, t, sira, aralik, oran)


def _geldi(b1: KomsuTablosu, j: int) -> list[int]:
    return [x[1] for x in b1.ornekler(j)]


# --- madde 1 ---------------------------------------------------------------
def test_1_kayit_yalniz_selamla_acilir_duyulma_tazeler():
    b1 = _b1()
    b1.cerceve_duyuldu(5, 1.0, "veri")
    b1.cerceve_duyuldu(5, 1.0, "kontrol")
    b1.veri_sonucu(5, 1.0, True, 0, "veri")
    assert not b1.kayitli_mi(5) and b1.veri_kayitlari(5) == ()
    _selam(b1, 5, 2.0, 0, 2.2)
    assert b1.kayitli_mi(5)
    assert b1.tazelik(5).son_duyulma_t == 2.0
    b1.cerceve_duyuldu(5, 3.0, "kontrol")            # var olan kaydı tazeler
    assert b1.tazelik(5).son_duyulma_t == 3.0
    b1.cerceve_duyuldu(5, 3.5, "veri")
    assert b1.tazelik(5).son_duyulma_t == 3.5
    b1.cerceve_duyuldu(5, 4.0, "onay")               # duyulan onay okunmaz
    b1.cerceve_duyuldu(5, 4.0, "konay")
    assert b1.tazelik(5).son_duyulma_t == 3.5
    b1.veri_sonucu(5, 5.0, True, 0, "kontrol")       # kendi çerçeveme onay
    assert b1.tazelik(5).son_duyulma_t == 5.0
    b1.veri_sonucu(5, 6.0, False, 6, "veri")         # vazgeçme tazelemez
    assert b1.tazelik(5).son_duyulma_t == 5.0


# --- madde 2 ---------------------------------------------------------------
def test_2_sira_fark_sifir_ve_ileri_sarma():
    b1 = _b1()
    _selam(b1, 3, 0.0, 0, 10.0)
    _selam(b1, 3, 1.0, 1, 10.0)
    assert _geldi(b1, 3) == [1, 1]
    # 2 selam kaçtı (zaman aşımı gelmeden, aralık 10 s): sıfırlar son
    # gerçek selam ile şimdi arasına eşit aralıkla yazılır.
    _selam(b1, 3, 4.0, 4, 10.0)
    o = b1.ornekler(3)
    assert [x[1] for x in o] == [1, 1, 0, 0, 1]
    assert o[2][0] == pytest.approx(2.0) and o[3][0] == pytest.approx(3.0)
    assert b1.sayac["ileri_sarilan_sifir"] == 2


def test_2_sira_geri_alma_son_kayitlari_siler():
    b1 = _b1()
    _selam(b1, 3, 0.0, 0, 1.0)                       # zaman aşımı 1,5 s
    b1.zaman_isle(2.6)                               # 1,5 ve 2,5'te iki sıfır
    assert _geldi(b1, 3) == [1, 0, 0]
    _selam(b1, 3, 2.8, 1, 1.0)                       # fark −2
    assert _geldi(b1, 3) == [1, 1]
    assert b1.sayac["geri_alinan_sifir"] == 2


def test_2_sira_yeniden_baslama_ve_tasma():
    b1 = _b1()
    _selam(b1, 3, 0.0, 10, 10.0)
    _selam(b1, 3, 1.0, 11, 10.0)
    _selam(b1, 3, 2.0, 11 + 1 + 65, 10.0)            # |fark| > 64
    assert _geldi(b1, 3) == [1] and b1.kayitli_mi(3)
    assert b1.sayac["yeniden_baslama"] == 1
    b2 = _b1()
    _selam(b2, 4, 0.0, 65535, 10.0)
    _selam(b2, 4, 1.0, 0, 10.0)                      # 65535 → 0: fark 0
    assert _geldi(b2, 4) == [1, 1]


# --- madde 3 ---------------------------------------------------------------
def test_3_zaman_asimi():
    b1 = _b1()
    _selam(b1, 2, 10.0, 0, 2.0)
    b1.zaman_isle(12.999)
    assert _geldi(b1, 2) == [1]
    b1.zaman_isle(13.0)                              # 1,5 · a, sınır dâhil
    b1.zaman_isle(15.0)                              # sonra her a'da
    o = b1.ornekler(2)
    assert [x[1] for x in o] == [1, 0, 0]
    assert [x[0] for x in o[1:]] == pytest.approx([13.0, 15.0])


def test_3_aralik_uzarken_sahte_kayip_yok():
    b1 = _b1()
    _selam(b1, 2, 10.0, 0, 2.0)
    _selam(b1, 2, 11.9, 1, 4.0)                      # aralık uzuyor
    _selam(b1, 2, 15.9, 2, 4.0)
    assert _geldi(b1, 2) == [1, 1, 1]


def test_3_aralik_en_az():
    b1 = _b1()
    _selam(b1, 2, 10.0, 0, 0.0)                      # bozuk girdi: 0 s
    assert b1.aralik(2) == D.ARALIK_EN_AZ
    b1.zaman_isle(10.0351)                           # 10,015 · 10,025 · 10,035
    assert _geldi(b1, 2) == [1, 0, 0, 0]


# --- madde 4 ---------------------------------------------------------------
def test_4_saklama_ve_son_n_selam():
    b1 = _b1()
    _selam(b1, 6, 0.0, 0, 10.0)
    _selam(b1, 6, 1.0, 11, 10.0)                     # 10 sıfır ileri sarılır
    assert b1.selam_olcusu(6, 1.0).d_r == pytest.approx(2 / 12)
    for i in range(1, 140):
        _selam(b1, 6, 1.0 + 0.1 * i, 11 + i, 10.0)
    o = b1.ornekler(6)                               # 151 örnekten 128'i
    assert len(o) == D.SELAM_SAKLA
    assert o[0][0] == pytest.approx(1.0 + 0.1 * 12)  # en eskileri atıldı
    olcu = b1.selam_olcusu(6, 15.0)                  # yalnız son 16'ya bakar
    assert olcu.n_s == D.N_SELAM and olcu.d_r == 1.0


# --- madde 5 ---------------------------------------------------------------
def _bir_dakika(b1: KomsuTablosu) -> None:
    """Komşu 7: 0–19 s her saniye selam; 20–29 s susuyor (sıfırlar);
    30–49 s yine her saniye. Bütün selamlar beni 0,9 ile listeler."""
    for i in range(20):
        _selam(b1, 7, float(i), i, 1.0, 0.9)
    b1.zaman_isle(29.9)                              # 20,5 … 29,5: 10 sıfır
    for i in range(30, 50):
        _selam(b1, 7, float(i), i, 1.0, 0.9)


def test_5_haric_aralik():
    b1 = _b1()
    _bir_dakika(b1)
    ham = b1.selam_olcusu(7, 49.0)
    assert ham.d_r == 1.0                            # son 16 selamın hepsi geldi
    b1.zaman_isle(59.6)                              # 50,5 … 59,5: 10 sıfır
    ham = b1.selam_olcusu(7, 59.6)
    assert ham.d_r == pytest.approx(6 / 16)
    # Bitişi açık aralık: 50 s'den sonrası sayılmaz.
    haric = b1.selam_olcusu(7, 59.6, ((50.0, INF),))
    assert haric.d_r == 1.0 and haric.n_s == 16
    # Aralıktaki örnek sayılmaz; aralıktan sonra öncesinin kalitesi geri gelir.
    for i in range(60, 66):
        _selam(b1, 7, float(i), i, 1.0, 0.9)
    once = b1.selam_olcusu(7, 65.0, ((50.0, 59.9),))
    assert once.d_r == 1.0
    assert b1.selam_olcusu(7, 65.0).d_r < 1.0       # liste boşken ham ölçü


def test_5_haric_aralik_veri_kayitlarinda():
    b1 = _b1()
    _selam(b1, 8, 0.0, 0, 2.0)
    for i in range(10):
        b1.veri_sonucu(8, 1.0 + i, i < 5, 0 if i < 5 else 6, "veri")
    tam = b1.veri_olcusu(8, 11.0)
    assert (tam.n_v, tam.G) == (10, 5)
    haric = b1.veri_olcusu(8, 11.0, ((5.5, 11.0),))  # vazgeçmeler aralıkta
    assert (haric.n_v, haric.G, haric.vazgecme_payi) == (5, 5, 0.0)


# --- madde 6 ---------------------------------------------------------------
def test_6_df_listelemeyen_selam_ve_yas():
    b1 = _b1()
    _selam(b1, 9, 0.0, 0, 1.0, 0.8)
    _selam(b1, 9, 1.0, 1, 1.0, None)                 # beni listelemiyor
    assert b1.selam_olcusu(9, 1.0).d_f == 0.8
    for i in range(2, 31):
        _selam(b1, 9, float(i), i, 1.0, None)
    assert b1.selam_olcusu(9, 30.0).d_f == 0.8       # yaş 30: tanımlı
    o = b1.selam_olcusu(9, 30.01)
    assert o.d_f is None and o.d_f_t == 0.0 and o.E_selam == INF


def test_6_df_haric_aralikta_bildirim_sayilmaz_yas_islemez():
    b1 = _b1()
    _selam(b1, 9, 0.0, 0, 1.0, 0.8)
    _selam(b1, 9, 10.0, 10, 1.0, 0.5)                # aralıktaki bildirim
    assert b1.selam_olcusu(9, 10.0, ((9.0, 11.0),)).d_f == 0.8
    # 39 s'lik hariç aralık: yaş yalnız aralık dışında işler.
    b = _b1()
    _selam(b, 9, 0.0, 0, 1.0, 0.8)
    for i in range(1, 46):
        _selam(b, 9, float(i), i, 1.0, None)
    o = b.selam_olcusu(9, 45.0, ((1.0, 40.0),))
    assert o.d_f == 0.8                              # yaş 45 − 39 = 6 s
    assert b.selam_olcusu(9, 45.0).d_f is None       # ham yaş 45 s


# --- madde 7 ---------------------------------------------------------------
def test_7_e_selam_sonsuz():
    b1 = _b1()
    _selam(b1, 1, 0.0, 0, 1.0, None)
    assert b1.selam_olcusu(1, 0.0).E_selam == INF    # d_f tanımsız
    _selam(b1, 1, 1.0, 1, 1.0, 0.0)
    assert b1.selam_olcusu(1, 1.0).E_selam == INF    # d_f = 0
    o = b1.selam_olcusu(1, 1.0, ((-1.0, 2.0),))      # sayılan örnek yok
    assert o.d_r is None and o.n_s == 0 and o.E_selam == INF
    _selam(b1, 1, 2.0, 2, 1.0, 0.5)
    assert b1.selam_olcusu(1, 2.0).E_selam == pytest.approx(2.0)


# --- madde 8 ---------------------------------------------------------------
def test_8_veri_kaydi_ve_olcusu():
    b1 = _b1()
    assert b1.veri_olcusu(4, 0.0) is None
    _selam(b1, 4, 0.0, 0, 2.0)
    o = b1.veri_olcusu(4, 0.0)
    assert o.n_v == 0 and o.E_veri is None and o.vazgecme_payi is None
    b1.veri_sonucu(4, 1.0, False, 6, "veri")         # vazgeçme: 7 deneme
    r = b1.veri_kayitlari(4)
    assert [(x.deneme, x.onay) for x in r] == [(7, False)]
    o = b1.veri_olcusu(4, 1.0)
    assert o.E_veri == INF and o.vazgecme_payi == 1.0
    b1.veri_sonucu(4, 2.0, True, 2, "veri")          # 3 deneme
    o = b1.veri_olcusu(4, 2.0)
    assert (o.D, o.G) == (10, 1) and o.E_veri == 10.0
    b1.veri_sonucu(4, 3.0, False, 6, "kontrol")      # yazılmaz
    b1.veri_sonucu(77, 3.0, True, 0, "veri")         # kayıtsız komşu
    assert len(b1.veri_kayitlari(4)) == 2 and b1.veri_kayitlari(77) == ()


def test_8_veri_penceresinin_sinirlari():
    b1 = _b1()
    _selam(b1, 4, 0.0, 0, 2.0)
    for i in range(20):                              # 20 kayıt, son 16 sayılır
        b1.veri_sonucu(4, 1.0 + 0.1 * i, True, 1 if i < 4 else 0, "veri")
    o = b1.veri_olcusu(4, 3.0)
    assert o.n_v == D.VERI_PENCERE and o.D == 16
    # 30 s'den eski kayıt sayılmaz.
    o = b1.veri_olcusu(4, D.VERI_PENCERE_S + 1.95)
    assert o.n_v == 10                               # 2,0 s ve sonrası
    assert b1.veri_olcusu(4, 40.0).n_v == 0


# --- madde 10 --------------------------------------------------------------
def test_10_oran_listesi():
    b1 = _b1()
    for i in range(4):
        _selam(b1, 20, float(i), i, 1.0)
    for i in range(3):                               # zaman aşımı yok
        _selam(b1, 3, float(i) + 0.5, i, 10.0)
    for i in range(5):
        _selam(b1, 11, float(i) + 0.2, i, 1.0)
    liste = b1.oran_listesi(4.5)
    assert [j for j, _ in liste] == [11, 20]         # 3'ün 3 örneği var
    assert all(dr == 1.0 for _, dr in liste)


# --- madde 11 --------------------------------------------------------------
def test_11_olaylar_niyetli_kancanin_sonunda_bosalir():
    b1 = _b1()
    _selam(b1, 2, 0.0, 0, 1.0)
    _selam(b1, 5, 0.1, 0, 1.0)
    assert b1.yeni_komsular() == (2, 5)
    ilk = b1.olaylar()
    assert [t for _, t, _ in ilk] == [YENI, YENI]
    assert b1.olaylar(ilk[0][0]) == ilk[1:]          # okuyan bir kez işler
    b1.olaylari_bosalt()
    assert b1.olaylar() == () and b1.yeni_komsular() == ()
    # Niyetsiz bir kancada işlenen silme bir sonraki niyetli kancaya kadar
    # listede kalır (kural 18, 28 Kasım).
    b1.cerceve_duyuldu(5, 20.0, "veri")
    b1.zaman_isle(30.0)                              # 2 silinir (son 0,0)
    assert b1.silinen_komsular() == (2,)
    b1.zaman_isle(30.5)
    assert b1.silinen_komsular() == (2,)
    b1.olaylari_bosalt()
    assert b1.silinen_komsular() == ()


# --- madde 12 --------------------------------------------------------------
def test_12_silme_ve_yeniden_acilma():
    b1 = _b1()
    _selam(b1, 2, 0.0, 0, 2.0, 0.9)
    b1.veri_sonucu(2, 1.0, True, 0, "veri")
    b1.cerceve_duyuldu(2, 5.0, "kontrol")
    b1.zaman_isle(34.999)
    assert b1.kayitli_mi(2)
    b1.zaman_isle(35.0)                              # 5,0 + T_SILME
    assert not b1.kayitli_mi(2)
    assert b1.ornekler(2) == () and b1.veri_kayitlari(2) == ()
    assert b1.olaylar()[-1][1:] == (SILINEN, 2)
    _selam(b1, 2, 40.0, 900, 2.0)                    # yeniden açılır
    assert _geldi(b1, 2) == [1] and b1.tazelik(2).ilk_t == 40.0
    assert b1.sayac["silme"] == 1 and b1.sayac["kayda_giris"] == 2


# --- madde 13 --------------------------------------------------------------
def test_13_zaman_olaylari_gozlemden_once_net_etki_yok():
    b1 = _b1()
    _selam(b1, 2, 0.0, 0, 2.0)                       # zaman aşımı 3,0'da
    _selam(b1, 2, 3.0, 1, 2.0)                       # tam o anda selam
    assert _geldi(b1, 2) == [1, 1]
    assert b1.sayac["zaman_asimi_sifir"] == 1
    assert b1.sayac["geri_alinan_sifir"] == 1


def test_13_ayni_anda_once_zaman_asimi_sonra_silme():
    b1 = _b1()
    _selam(b1, 2, 0.0, 0, 20.0)                      # 1,5 · 20 = T_SILME
    b1.zaman_isle(30.0)
    assert b1.sayac["zaman_asimi_sifir"] == 1 and b1.sayac["silme"] == 1


def test_19_son_tarih():
    b1 = _b1()
    assert b1.son_tarih() == INF
    _selam(b1, 2, 0.0, 0, 2.0)
    _selam(b1, 3, 1.0, 0, 0.5)
    assert b1.son_tarih() == pytest.approx(1.75)    # 3'ün zaman aşımı


# --- madde 14 --------------------------------------------------------------
def test_14_bellek_sinirlari():
    b1 = _b1()
    _selam(b1, 4, 0.0, 0, 2.0)
    for i in range(200):
        b1.veri_sonucu(4, 0.01 * i, True, 0, "veri")
    assert len(b1.veri_kayitlari(4)) == D.VERI_SAKLA
    for i in range(1, 300):
        _selam(b1, 4, 2.0 + 0.5 * i, i, 0.55)
    assert len(b1.ornekler(4)) == D.SELAM_SAKLA


# --- madde 15 --------------------------------------------------------------
def test_15_ornek_senaryo():
    """§12'nin sayıları (komşu j = 1; aralıklar örnek)."""
    b1 = _b1()
    j = 1
    # 1 · Tanışma.
    _selam(b1, j, 10.0, 0, 0.55)
    o = b1.selam_olcusu(j, 10.0)
    assert (o.d_r, o.n_s, o.d_f, o.E_selam) == (1.0, 1, None, INF)
    assert b1.yeni_komsular() == (j,)
    b1.olaylari_bosalt()
    _selam(b1, j, 10.5, 1, 1.1)
    _selam(b1, j, 11.5, 2, 2.2)
    _selam(b1, j, 13.5, 3, 2.2, ORAN)
    o = b1.selam_olcusu(j, 13.5)
    assert o.n_s == 4 and o.d_f == pytest.approx(0.90, abs=0.005)
    assert o.E_selam == pytest.approx(1.11, abs=0.005)
    # 2 · Bir kayıp: sıra 4 kaybolur; 16,8'de sıfır, 17,5'te sıra 5.
    b1.zaman_isle(16.8)
    assert b1.ornekler(j)[-1][:2] == (pytest.approx(16.8), 0)
    _selam(b1, j, 17.5, 5, 2.2, ORAN)
    assert _geldi(b1, j) == [1, 1, 1, 1, 0, 1]
    o = b1.selam_olcusu(j, 17.5)
    assert o.d_r == pytest.approx(5 / 6)
    assert o.E_selam == pytest.approx(1.33, abs=0.005)
    # 3 · Veri: 12 kayıt ilk denemede, 2 ikincide, 1 üçüncüde, 1 vazgeçme.
    for i, tekrar in enumerate([0] * 12 + [1, 1, 2]):
        b1.veri_sonucu(j, 17.6 + 0.1 * i, True, tekrar, "veri")
    b1.veri_sonucu(j, 19.2, False, 6, "veri")
    v = b1.veri_olcusu(j, 19.2)
    assert (v.D, v.G) == (26, 15)
    assert v.E_veri == pytest.approx(1.73, abs=0.005)
    assert v.vazgecme_payi == pytest.approx(0.06, abs=0.005)
    # 4 · Komşu kanal kilidinde (40,0–55,0): son selam 39,5 (sıra s = 16).
    for i, t in enumerate(range(195, 400, 20)):      # 19,5 … 39,5
        _selam(b1, j, t / 10.0, 6 + i, 2.2, ORAN)
    once = b1.selam_olcusu(j, 39.5).d_r
    b1.zaman_isle(55.3)
    asimlar = [x[0] for x in b1.ornekler(j)[-6:]]
    assert asimlar == pytest.approx([42.8, 45.0, 47.2, 49.4, 51.6, 53.8])
    _selam(b1, j, 55.3, 17, 2.2, ORAN)              # fark −6
    assert _geldi(b1, j)[-7:] == [1] * 7
    assert b1.sayac["geri_alinan_sifir"] == 6
    for i in range(1, 3):                            # kuyruktaki öteki selamlar
        _selam(b1, j, 55.3 + 0.01 * i, 17 + i, 2.2, ORAN)
    assert b1.selam_olcusu(j, 55.4).d_r == pytest.approx(once)
    # 5 · Kendim girişimde (70,0–85,0): j göndermeyi sürdürür, ben çözemem.
    for i, t in enumerate(range(573, 700, 20)):      # 57,3 … 69,3
        _selam(b1, j, t / 10.0, 20 + i, 2.0, ORAN)
    _selam(b1, j, 85.3, 34, 2.0, ORAN)               # 71,3 … 83,3 kayboldu
    ham = b1.selam_olcusu(j, 85.3)
    assert ham.d_r == pytest.approx(9 / 16)          # son 16'da 7 sıfır
    assert ham.E_selam == pytest.approx(1.98, abs=0.02)
    for t, sira in ((87.3, 35), (89.3, 36)):
        _selam(b1, j, t, sira, 2.0, ORAN)
    haric = b1.selam_olcusu(j, 89.3, ((70.0, 88.0),))
    assert haric.d_r == 1.0                          # öncesi ve sonrası
    # 6 · Komşu ölür: son duyulma 100,0 s; 130,0'da kayıt silinir.
    for t, sira in ((91.3, 37), (93.3, 38), (95.3, 39), (97.3, 40),
                    (99.3, 41)):
        _selam(b1, j, t, sira, 2.0, ORAN)
    b1.cerceve_duyuldu(j, 100.0, "veri")
    b1.olaylari_bosalt()
    b1.zaman_isle(129.99)
    assert b1.kayitli_mi(j)
    b1.zaman_isle(130.0)
    assert not b1.kayitli_mi(j) and b1.silinen_komsular() == (j,)
