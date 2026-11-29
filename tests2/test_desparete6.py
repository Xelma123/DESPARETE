"""DESPARETE 6 · simülatörde uçtan uca (küçük test dünyası; ölçüm değil).

Dünya `test_desparete5.py`ninkiyle aynı ölçekleme (12 düğüm, eski 1:50
dünyasının alanı küçültülmüş); yere toplama deseni, karıştırıcı 20. saniyede
açılır. Sınananlar:
- defter kapanır, rotalar kurulur, teşhis sözleşmeye uyar, koşu belirlenimli;
- bütünlük denetiminin uçtan uca senaryoları (`v2/bilesen/01-BUTUNLUK.md` §5):
  S1 soğuk açılış, S2 karıştırma başlar ve biter, S3 düğüm kopar (düğüm kaybı
  ekseni; simülatörde düğüm geri gelmez), S4 döngü, S5 geçide yakın
  karıştırma (karıştırıcı geçidin altında), S6 komutun yolu;
- B4 §13 madde 12: her niyetli kancadan sonra bütün düğümlerin ardıl grafiği
  döngüsüz; B7 §13 madde 7: hiçbir komut aynı düğüme iki kez uğramaz; B5 §13
  madde 4–5: telemetri kararın anındaki ardıla gider (geç bağlama; simülatör
  kararı çerçeve havaya çıkarken sorar), kopya ve kaynak rotası yok;
- karıştırma katmanı ve alt bayrakları kapalıyken ilgili mekanizmalar
  çalışmaz (`00-DIZIN` bayrak tablosu);
- yasak gözlem alanı okunmaz; bileşenler yalnız kendinden aşağıdakileri okur
  ve hiçbiri başkasının durumuna yazmaz (`18` §1.4 sözleşme 1);
- ölçüm aletine bağlantı (beş kol)."""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

from protokoller.desparete6 import Desparete6
from protokoller.desparete6_bicim import (
    BITSIZ, GONDERICISIZ, HARICSIZ, KATMANSIZ, TAM, Bayraklar)
from sim2.gozlem.teshis import teshis_dogrula
from sim2.kosum.kosu import Kosu
from sim2.kosum.kurulum import kurulum_yap
from sim2.kosum.sonuc import korunum_bolumu, sonuc_satiri
from sim2.yapilandirma.konfig import Konfig

KOK = Path(__file__).resolve().parent.parent
_V = Konfig(kol="t")
_N = 12
_EN = _V.alan_en_m * (_N / _V.dugum_sayisi) ** 0.5
GRUPLAR = ("komsu", "kanit", "bag", "yol", "iletim", "kontrol", "bekletme")


class _Denetlenen(Desparete6):
    """Her niyetli kancadan sonra ardıl grafiğini, paket kararını ve
    komutların yolunu YALNIZ OKUYARAK denetler (davranışı değiştirmez:
    belirlenimlilik testi aynı satırı ister)."""

    __slots__ = ("ag", "kayit")

    def __init__(self, i, gecit, b, ag, kayit):
        super().__init__(i, gecit, bayraklar=b)
        self.ag, self.kayit = ag, kayit

    def _denetle(self):
        self.kayit["denetim"] += 1
        for u in self.ag:
            gorulen, x = set(), u.kimlik
            while x is not None and x != u.gecit:
                if x in gorulen:
                    self.kayit["dongu"] += 1
                    return
                gorulen.add(x)
                x = self.ag[x].b4.ardil

    def zamanlayici_doldu(self, gozlem, etiket):
        r = super().zamanlayici_doldu(gozlem, etiket)
        self._denetle()
        return r

    def uyandi(self, gozlem, etiket):
        r = super().uyandi(gozlem, etiket)
        self._denetle()
        return r

    def kontrol_alindi(self, gozlem, gonderen, bicim, yuk, yayin):
        r = super().kontrol_alindi(gozlem, gonderen, bicim, yuk, yayin)
        self._denetle()
        return r

    def iletim_basarisiz(self, gozlem, hedef, tur):
        r = super().iletim_basarisiz(gozlem, hedef, tur)
        self._denetle()
        return r

    def sonraki_atlama(self, gozlem):
        k = super().sonraki_atlama(gozlem)
        self._denetle()
        p = gozlem.paket
        if p is not None:
            if k.kopyalar or k.rota is not None:
                self.kayit["kopya_rota"] += 1
            if p.hedef != self.gecit:                    # komut
                ziyaret = self.kayit["komut"].setdefault(
                    (p.kaynak, p.kaynak_sira), {})
                if ziyaret.setdefault(self.kimlik, p.atlama_sayisi) \
                        != p.atlama_sayisi:
                    self.kayit["komut_tekrar"] += 1
            elif k.sonraki is not None and k.sonraki != self.b4.ardil:
                self.kayit["ardil_disi"] += 1
        return k


def _kos(senaryo: str, bayraklar: Bayraklar = TAM, denetle: bool = False,
         **ek) -> dict:
    kfg = Konfig(kol="test", senaryo=senaryo, tohum=1000, isinma_s=50.0,
                 olcum_bitis_s=70.0, kosu_bitis_s=75.0, dugum_sayisi=_N,
                 trafik_deseni="yere_toplama", alan_en_m=_EN, alan_boy_m=_EN,
                 gorev_grup_sayisi=2, karistirici_baslangic_s=20.0,
                 gorev_grup_yaricapi_m=(_V.gorev_grup_yaricapi_m * _EN
                                        / _V.alan_en_m), **ek)
    kur = kurulum_yap(kfg)
    pr: list[Desparete6] = []
    kayit = {"denetim": 0, "dongu": 0, "komut": {}, "komut_tekrar": 0,
             "ardil_disi": 0, "kopya_rota": 0}

    def fabrika(i):
        p = (_Denetlenen(i, kfg.gecit, bayraklar, pr, kayit) if denetle
             else Desparete6(i, kfg.gecit, bayraklar=bayraklar))
        pr.append(p)
        return p

    kosu = Kosu(kur, fabrika)
    kosu.kostur()
    assert [p.kimlik for p in pr] == list(range(_N))
    toplam: dict = {}
    for p in pr:
        t = p.teshis(p.kimlik)
        teshis_dogrula(p.kimlik, t)                     # en çok 32 alan
        for ad in GRUPLAR:
            for k, v in zip(t[f"{ad}_adlari"], t[f"{ad}_sayac"]):
                toplam[f"{ad}.{k}"] = toplam.get(f"{ad}.{k}", 0) + v
    return {"korunum": korunum_bolumu(kur, kosu.dugumler),
            "satir": sonuc_satiri(kur, kosu.dugumler, "desparete6"),
            "protokoller": pr, "toplam": toplam, "kayit": kayit}


@pytest.fixture(scope="module")
def sakin():
    return _kos("statik-yok", TAM, denetle=True)


@pytest.fixture(scope="module")
def karisik():
    return _kos("statik-surekli", TAM, denetle=True)


@pytest.fixture(scope="module")
def katmansiz():
    return _kos("statik-surekli", KATMANSIZ)


def _kapandi(s):
    r = s["korunum"]
    assert r["korunum_tamam"] and r["mutabakat_tamam"], r


# --- S1 · soğuk açılış ve sakin ağ ------------------------------------------
def test_SAKIN_dunyada_defter_kapanir_rotalar_kurulur(sakin):
    _kapandi(sakin)
    r = sakin["korunum"]
    assert sakin["satir"]["korunum"]["gecerli"]
    assert r["teslim"] > 0.85 * r["uretilen"]
    pr = sakin["protokoller"]
    assert all(p.b4.ardil is not None for p in pr if p.kimlik != 0)
    assert pr[0].b4.ardil is None and pr[0].b4.C == 0
    t = sakin["toplam"]
    assert t["kontrol.selam"] > 0 and t["bekletme.iz_ogrenilen"] > 0
    assert t["bekletme.dusen_hedef_yok"] > 0            # açılışta yol yok
    assert t["yol.aclik_ilk"] == _N - 1                 # her düğüm bir kez


# --- S2 · karıştırma başlıyor ve bitiyor -------------------------------------
def test_KARISTIRMA_YOLLARI_isler_defter_kapanir(karisik):
    _kapandi(karisik)
    t = karisik["toplam"]
    assert t["kanit.girisim_giris"] + t["kanit.kilit_giris"] > 0   # B2
    assert t["kanit.bildirim_araligi"] > 0
    assert t["bag.bildirim_dogdu"] + t["bag.gonderici_dogdu"] > 0  # B3 eki
    assert t["bag.olagan_son_care"] > 0 and t["bag.son_care_olagan"] > 0
    assert t["yol.tur_artisi"] > 0                      # istekle, geçitte
    kd = karisik["satir"]["teshis"]["kontrol_duzlemi"]
    assert kd["tepe_bekleyen_uyandirma"] < 32           # niyet döngüsü yok
    assert kd["defter"]["kuyruk_tasmasi"] == 0


# --- S4 · döngü; S6 · komutun yolu; B5'in kararı ------------------------------
@pytest.mark.parametrize("ad", ["sakin", "karisik"])
def test_ARDIL_GRAFIGI_dongusuz_komutlar_dongusuz(ad, request):
    s = request.getfixturevalue(ad)
    k = s["kayit"]
    assert k["denetim"] > 4_000 and k["dongu"] == 0     # B4 §13 madde 12
    assert k["komut_tekrar"] == 0                       # B7 §13 madde 7
    assert len(k["komut"]) > 50                         # komutlar yol aldı
    assert k["ardil_disi"] == 0 and k["kopya_rota"] == 0    # B5 madde 4–5
    assert s["toplam"]["bekletme.komut_gonderilen"] > 0


# --- S3 · düğüm kopuyor (düğüm kaybı ekseni) ---------------------------------
def test_DUGUM_KAYBI_kopma_ve_silme():
    s = _kos("statik-yok", TAM, kayip_dugum_sayisi=2, kayip_bas_s=25.0,
             kayip_bitis_s=35.0)
    _kapandi(s)
    t = s["toplam"]
    assert t["komsu.silme"] > 0                         # T_SILME'de silinir
    assert t["yol.kopma"] > 0 and t["yol.rota_kuruldu"] > 0   # B4 kural 18
    assert t["bekletme.iz_gecersiz"] > 0                # B7 kural 7


# --- S5 · geçide yakın karıştırma ---------------------------------------------
def test_GECIDE_YAKIN_KARISTIRMA_gecit_istisnasi():
    """Karıştırıcı geçidin altında (geçit batı kenarının ortasında, 70 m
    yükseklikte): geçit 20. saniyeden sonra hiçbir çerçeveyi çözemez. B2
    girişime girer, biti 1 olur; komşular geçide giden bağı bildirim ve
    gönderici sebebiyle SON ÇARE'ye düşürmez (B3 kural 8). Tanıdık komşusu
    kalmayınca geçidin durumu biter (B2 §8, "uzun süren durum"). Sınamanın
    gücü: kural 8 kapatılınca aynı koşuda bildirim sebebi beş kez doğar."""
    s = _kos("statik-surekli", TAM, karistirici_konum=(0.0, _EN / 2.0))
    _kapandi(s)
    g = s["protokoller"][0].b2.sayac
    assert g["girisim_giris"] == 1 and g["bit_degisim"] == 2
    t = s["toplam"]
    assert t["bag.gecit_istisnasi"] > 0
    assert t["bag.bildirim_dogdu"] == 0 and t["bag.gonderici_dogdu"] == 0


# --- Bayraklar -----------------------------------------------------------
def test_KATMAN_KAPALIYKEN_karistirmaya_karsi_mekanizma_calismaz(katmansiz):
    _kapandi(katmansiz)
    t = katmansiz["toplam"]
    assert not any(v for k, v in t.items() if k.startswith("kanit."))
    for k in ("bag.bildirim_dogdu", "bag.gonderici_dogdu",
              "bag.gecit_istisnasi", "yol.kendi_korudu"):
        assert t[k] == 0, k
    assert not any(p.kanal_dolulugu_ister for p in katmansiz["protokoller"])
    assert t["bag.veri_yok_dogdu"] > 0                  # çekirdek çalışıyor


def test_ALT_BAYRAKLAR_kapaliyken():
    bitsiz = _kos("statik-surekli", BITSIZ)
    gondericisiz = _kos("statik-surekli", GONDERICISIZ)
    haricsiz = _kos("statik-surekli", HARICSIZ)
    for s in (bitsiz, gondericisiz, haricsiz):
        _kapandi(s)
    t = bitsiz["toplam"]
    assert t["kanit.bit_degisim"] == 0 and t["kanit.bildirim_araligi"] == 0
    assert t["bag.bildirim_dogdu"] == 0
    t = gondericisiz["toplam"]
    assert t["kanit.gonderici_olayi"] == 0 and t["bag.gonderici_dogdu"] == 0
    assert all(p.kanal_dolulugu_ister for p in haricsiz["protokoller"])


# --- Belirlenimlilik ---------------------------------------------------------
def test_BELIRLENIMCI_ayni_tohum_ayni_satir(sakin):
    """Denetleyen sarmalayıcı yalnız okur: denetimsiz koşu birebir aynı."""
    ikinci = _kos("statik-yok", TAM)
    assert ikinci["toplam"] == sakin["toplam"]
    assert ikinci["satir"]["metrikler"] == sakin["satir"]["metrikler"]


# --- Gözlemin kullanımı ve tek yönlü akış ------------------------------------
_DOSYALAR = sorted((KOK / "protokoller").glob("desparete6*.py"))


def test_YASAK_GOZLEM_ALANI_okunmaz():
    """`00-DIZIN` "gözlemin kullanımı": RSSI, ölçülen gürültü, konum, hız,
    simülatörün komşu listesi, PHY hatası, anlık kanal ve kuyruk göstergeleri,
    son iletim alanları ve başlığın TTL'i okunmaz (mimari denetiminin D17'si
    yalnız dördüne bakar)."""
    yasak = {"rssi_dbm", "olculen_gurultu_w", "kendi_konum", "kendi_hiz",
             "komsular", "phy_hata", "kanal_mesgul_mu", "kuyruk_uzunlugu",
             "kuyruk_kapasitesi", "kuyruk_doluluk", "son_iletim_sonucu",
             "son_iletim_hedefi", "gonderilen_bayt", "alinan_bayt", "ttl"}
    assert len(_DOSYALAR) == 9
    bulunan = []
    for yol in _DOSYALAR:
        for n in ast.walk(ast.parse(yol.read_text(encoding="utf-8"))):
            ad = (n.attr if isinstance(n, ast.Attribute)
                  else n.id if isinstance(n, ast.Name)
                  and isinstance(n.ctx, ast.Load) else None)
            if ad in yasak:
                bulunan.append(f"{yol.name}:{n.lineno} {ad}")
    assert not bulunan, bulunan


# Bileşen → içe aktarabileceği bileşenler (sözleşme 1: yalnız aşağıdakiler;
# B7'nin B5'e cevabı B5'ten önce hesaplanır, bu iş için B7 B5'in altındadır).
_ALTI = {
    "desparete6_bicim": set(),
    "desparete6_komsu": {"desparete6_bicim"},
    "desparete6_kanit": {"desparete6_bicim", "desparete6_komsu"},
    "desparete6_bag": {"desparete6_bicim", "desparete6_komsu",
                       "desparete6_kanit"},
    "desparete6_yol": {"desparete6_bicim", "desparete6_komsu",
                       "desparete6_kanit", "desparete6_bag"},
    "desparete6_bekletme": {"desparete6_bicim", "desparete6_komsu",
                            "desparete6_bag", "desparete6_yol"},
    "desparete6_iletim": {"desparete6_bekletme", "desparete6_yol"},
    "desparete6_kontrol": {"desparete6_bicim", "desparete6_komsu",
                           "desparete6_kanit", "desparete6_bag",
                           "desparete6_yol"},
}
# Bileşenlerin birbirinden çağırabileceği okuma yöntemleri ve öznitelikleri.
# Durumu değiştirenler (gözlem: `selam_al`, `veri_sonucu`, `zaman_isle`,
# `guncelle`, `kanca_basi`, `olaylari_bosalt`, `ilan_al`, `istek_al`,
# `paket_gordu`, `saniye`, `kayitlari_isle`…) yalnız kabukta çağrılır.
_OKUMA = {
    "b1": {"komsu_kumesi", "kayitli_mi", "son_selam_t", "aralik", "ornekler",
           "selam_sayimi", "veri_kayitlari", "selam_olcusu", "veri_olcusu",
           "tazelik", "oran_listesi", "olaylar", "yeni_komsular",
           "silinen_komsular", "son_tarih"},
    "b2": {"kendi_araliklar", "bildirim", "bildirim_araliklari",
           "gonderici_olayi", "durum", "bit", "bit_degisti",
           "aciklanan_olay_sayisi", "selam_kaybi"},
    "b3": {"durum", "sebepler", "durum_t", "maliyet", "haric_listesi",
           "oran_listesi", "komsu_kumesi", "degisenler"},
    "b4": {"ardil", "C", "ilan", "aclik", "aday_listesi", "hemen",
           "istekler", "ardil_degisti", "onceki_ardil", "beyanlar",
           "sure_istegi_ani", "gecit_mi"},
}


# Başkasının kabına yazan yöntemler (`b4.hemen.add(…)` gibi).
_YAZAN = {"add", "append", "clear", "discard", "extend", "insert", "pop",
          "popitem", "remove", "reverse", "setdefault", "sort", "update"}


def _baskasinin(d) -> bool:
    """`b1.x` biçiminde başka bir bileşenin özniteliği mi."""
    return (isinstance(d, ast.Attribute) and isinstance(d.value, ast.Name)
            and d.value.id in _OKUMA)


def test_TEK_YONLU_AKIS_bilesenler_yalniz_asagidakini_okur():
    """İçe aktarma yalnız aşağıdakilerden; başka bileşenden yalnız okuma
    yöntemleri; başkasının özniteliğine, öğesine ya da kabına yazma yok."""
    ihlal = []
    for yol in _DOSYALAR:
        ad = yol.stem
        if ad == "desparete6":
            continue                                    # kabuk hepsini sürer
        agac = ast.parse(yol.read_text(encoding="utf-8"))
        for n in ast.walk(agac):
            if isinstance(n, ast.ImportFrom) and n.module \
                    and n.module.startswith("protokoller.desparete6"):
                alt = n.module.split(".")[1]
                if alt not in _ALTI[ad]:
                    ihlal.append(f"{ad}: {alt}'i içe aktarıyor")
            if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) \
                    and n.value.id in _OKUMA:
                if n.attr not in _OKUMA[n.value.id]:
                    ihlal.append(f"{ad}:{n.lineno} {n.value.id}.{n.attr}")
                if isinstance(n.ctx, (ast.Store, ast.Del)):
                    ihlal.append(f"{ad}:{n.lineno} {n.value.id}.{n.attr} yazılıyor")
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) \
                    and _baskasinin(n.func.value) and n.func.attr in _YAZAN:
                ihlal.append(f"{ad}:{n.lineno} {n.func.attr} ile yazıyor")
            if isinstance(n, ast.Subscript) and _baskasinin(n.value) \
                    and isinstance(n.ctx, (ast.Store, ast.Del)):
                ihlal.append(f"{ad}:{n.lineno} öğesine yazıyor")
    assert not ihlal, ihlal


# --- Kurulum ve bağlantı -------------------------------------------------------
def test_GECITSIZ_desende_ve_adres_disinda_kurulmaz():
    with pytest.raises(ValueError):
        Desparete6(1, None)
    with pytest.raises(ValueError):
        Desparete6(256, 0)


def test_OLCUM_ALETINE_bes_kol_bagli():
    import kalibrasyon.aodv_uygunluk as U
    beklenen = {"desparete6": TAM, "desparete6_katmansiz": KATMANSIZ,
                "desparete6_bitsiz": BITSIZ,
                "desparete6_gondericisiz": GONDERICISIZ,
                "desparete6_haricsiz": HARICSIZ}
    assert U.DESPARETE6_PROFILLERI == beklenen
    kfg = Konfig(kol="t", trafik_deseni="yere_toplama")
    assert kfg.gecit == 0
    for ad, b in beklenen.items():
        assert U.PROTOKOLLER[ad] is Desparete6
        assert U.TRAFIK_DESENI[ad] == "yere_toplama"
        assert ad in U.ACIKLANMIS_DUSUK and ad in U.ACIKLANMIS_DUSUK_REFERANS
        p = U._fabrika(ad, kfg)(3)
        assert isinstance(p, Desparete6) and p.b == b and p.gecit == kfg.gecit
