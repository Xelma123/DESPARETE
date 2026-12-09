"""U2 ve U4 — OLSRv2 (RFC 7181 · NHDP RFC 6130) ve Babel (RFC 8966) için
uygunluk kapıları (`v2/06` §4.3, §9; K-263).

🔴 BU DOSYA BİR KABUL KAPISIDIR — AODV'nin U2 ve U4'ü `test_aodv.py`'de.

U2 · tek bağ koptuğunda
  OLSRv2: komşunun son HELLO'sunun geçerlilik süresi (VALIDITY_TIME =
          H_HOLD_TIME = 6 s; `06`'nın andığı L_HOLD_TIME'a eşit) dolunca bağ
          LOST olur, komşu düşer, kopma beyan edilir; hedefe başka yol varsa
          (2-atlama kümesi) rota oradan kurulur ve "rota kuruldu" beyan
          edilir.
  Babel:  komşunun Hello'ları kesilince maliyeti artar, en geç IHU tutma
          süresi (3,5 × 12 s = 42 s) dolunca sonsuz olur (§3.4.2). Uygulanabilir
          yedek varsa seçim ona geçer (§3.6), geri çekme ve sıra isteği
          (açlık, §3.8.2.1) gerekmez; yedek yoksa geri çekme gönderilir ve
          yinelenir (§3.7.2). Hello geçmişi boşalınca komşu ve ondan
          öğrenilen rotalar silinir (Ek A.1).

U4 · olay izleri — RFC'nin mesaj sırası ve zamanlayıcıları
  OLSRv2: HELLO her HELLO_INTERVAL'da, TC her TC_INTERVAL'da üretilir;
          aralık RFC 5148 §5.1'e göre en çok MAXJITTER kısalır. Hiç dolu
          TC üretmemiş, ilan edecek komşusu olmayan düğüm TC üretmez (RFC
          7181 §16.2: boş TC yalnız son dolu TC'den sonra A_HOLD_TIME
          boyunca sürer).
  Babel:  açılışta Hello, kendi önekinin duyurusu ve joker rota isteği
          (babeld); sonra Hello her 4 s'de, tam döküm her 16 s'de, RFC 5148
          §5'in titreşimiyle (Ek B).

Protokol dosyalarına dokunulmaz (donmuşlar, `test_donma.py`). Kancalar
doğrudan çağrılır; küçük dünyadaki iz testleri yalnız gözlemci alt sınıf
kullanır.
"""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from protokoller import babel as B
from protokoller import olsrv2 as O
from protokoller.babel import Babel
from protokoller.babel_bicim import (
    GUNCELLEME_ARALIGI_S, HELLO_ARALIGI_S, IHU_TUTMA_KATSAYISI, SONSUZ,
    Guncelleme, Hello, Ihu, RotaIstegi, SiraIstegi, adres, paket_coz)
from protokoller.olsrv2 import OLSRv2
from protokoller.olsrv2_bicim import (
    H_HOLD_TIME_S, HELLO_INTERVAL_S, HP_MAXJITTER_S, TC, TC_INTERVAL_S,
    TP_MAXJITTER_S)
from sim2.gozlem.karar import Beyan
from sim2.gozlem.kontrol import KontrolIstegi, Uyandirma
from sim2.kosum.kosu import Kosu
from sim2.kosum.kurulum import kurulum_yap
from sim2.kosum.sonuc import korunum_bolumu
from sim2.yapilandirma.konfig import Konfig


def _g(t: float):
    return SimpleNamespace(saat_s=t, paket=None)


# ==========================================================================
# U2 · OLSRv2 — bağın tutma süresi dolunca komşu düşer, rota 2-atlamadan
# ==========================================================================
def _olsr_tur(t: float, dugumler: dict, ciftler) -> list:
    """Her gönderen TEK HELLO kurar (çoklu-yayın); `ciftler` (x, y): x'in
    HELLO'su y'ye ulaşır. Döner: (alıcı, beyan)."""
    hello = {x: dugumler[x]._hello_kur(t).yuk for x in {x for x, _ in ciftler}}
    beyan: list = []
    for x, y in ciftler:
        cikti = dugumler[y].kontrol_alindi(_g(t), x, "HELLO", hello[x], True)
        beyan += [(y, b) for b in cikti if isinstance(b, Beyan)]
    return beyan


def test_U2_OLSRv2_bag_tutma_suresi_dolunca_iki_atlamadan_rota():
    """A(0)–B(1)–C(2) üçgeni; A–B bağı kopar, A ile C ve B ile C konuşmayı
    sürdürür. Tutma süresi (6 s) dolmadan A'nın B'ye rotası doğrudan kalır;
    dolunca B A'nın komşusu olmaktan çıkar, kopma beyan edilir ve B'ye rota
    C üzerinden (2 atlama, C'nin HELLO'sundaki 2-atlama kümesinden) kurulur
    (RFC 6130 §12–13, RFC 7181 §19.1 · Ek C.7)."""
    d = {0: OLSRv2(0), 1: OLSRv2(1), 2: OLSRv2(2)}
    hepsi = [(x, y) for x in d for y in d if x != y]
    t = 0.1
    while t < 4.2:
        _olsr_tur(t, d, hepsi)
        t = round(t + 0.5, 3)
    a = d[0]
    son_ab = round(t - 0.5, 3)                    # A–B'nin son HELLO'su
    assert a._rota[1][0] == 1 and a._rota[1][2] == 1, "B'ye doğrudan rota yok"
    assert (2, 1) in a._iki and a._iki[(2, 1)][2] is not None, (
        "C'nin HELLO'su B'yi simetrik komşu olarak bildirmedi")
    kalan = [(x, y) for x, y in hepsi if {x, y} != {0, 1}]
    beyanlar: list = []
    while t < son_ab + H_HOLD_TIME_S - 0.2:
        beyanlar += _olsr_tur(t, d, kalan)
        assert a._rota[1][0] == 1, f"{t}: tutma süresi dolmadan rota değişti"
        t = round(t + 0.5, 3)
    while t < son_ab + H_HOLD_TIME_S + 1.0:
        beyanlar += _olsr_tur(t, d, kalan)
        t = round(t + 0.5, 3)
    assert 1 not in a._komsu, "tutma süresi doldu, B hâlâ komşu"
    sonraki, _metrik, atlama = a._rota[1]
    assert (sonraki, atlama) == (2, 2), a._rota[1]
    a_beyan = [b for y, b in beyanlar if y == 0]
    assert any(b.tip == "kopma" and b.komsu == 1 for b in a_beyan)
    assert any(b.tip == "rota_kuruldu" and b.komsu == 1 for b in a_beyan)


# ==========================================================================
# U2 · Babel — komşu kaybı: yedek varsa geçiş (açlık yok), yoksa geri çekme
# ==========================================================================
def _komsu_hazir(p: Babel, n: int, t: float = 0.0, rx: int = 256) -> None:
    """Komşu n: son 16 Hello alındı (rxcost 256), IHU'su rxcost `rx`
    (`test_babel.py`'deki yardımcının aynısı)."""
    for i in range(16):
        p._hello_al(n, Hello(i, 400), t)
    p._ihu_al(n, Ihu(rx, 1200, p._adres), t)


def _akit(p: Babel, niyetler, t: float) -> list:
    """Kancanın paketleri ve tetiklediği tampon boşaltmaları — boşaltmanın
    kendi kancasının doğurduğu boşaltmalar da — TLV'ler hâlinde."""
    tlv: list = []
    bekleyen = list(niyetler)
    for _ in range(1000):
        if not bekleyen:
            return tlv
        n = bekleyen.pop(0)
        if isinstance(n, KontrolIstegi):
            tlv += paket_coz(bytes(dict(n.yuk)["babel"]))
        elif isinstance(n, Uyandirma) and n.etiket.startswith(B._BOSALT):
            bekleyen += p.uyandi(_g(t), n.etiket)
    raise AssertionError("boşaltma zinciri bitmedi")


def test_U2_Babel_komsu_kaybinda_uygulanabilir_yedege_gecer():
    """Önek o'ya iki rota: 1 üzerinden (ilan 100 → metrik 356, seçili, FD
    356) ve 2 üzerinden (ilan 300 < FD → uygulanabilir, metrik 556). 1
    susar; 2 Hello, IHU ve güncellemeyle sürer. Seçim en geç 1'in IHU tutma
    süresi (42 s) dolunca 2'ye geçer; 1'in Hello geçmişi boşalınca komşu ve
    rotası silinir. Uygulanabilir yedek olduğu için o için ne geri çekme ne
    sıra isteği gönderilir."""
    p = Babel(0)
    o = adres(9)
    _komsu_hazir(p, 1)
    _komsu_hazir(p, 2)
    p._guncelleme_al(1, Guncelleme(o, 32, 1600, 1, 100, o), 0.0)
    _akit(p, p._bitir(0.0), 0.0)
    assert p._secili[o] == 1 and p._kaynak[(o, o)][:2] == [1, 356]
    p._guncelleme_al(2, Guncelleme(o, 32, 1600, 1, 300, o), 0.1)
    _akit(p, p._bitir(0.1), 0.1)
    assert p._secili[o] == 1 and 2 in p._rota[o]
    ihu_son_1 = IHU_TUTMA_KATSAYISI * 12.0       # 1'in son IHU'su t = 0'da
    giden: list = []
    gecis_t = None
    sira = 16
    for k in range(1, 30):                       # t = 4 … 116 s
        t = 4.0 * k
        p._hello_al(2, Hello(sira, 400), t)
        sira += 1
        if k % 3 == 0:
            p._ihu_al(2, Ihu(256, 1200, p._adres), t)
        if k % 4 == 0:
            p._guncelleme_al(2, Guncelleme(o, 32, 1600, 1, 300, o), t)
        giden += _akit(p, p._bitir(t), t)
        if gecis_t is None and p._secili.get(o) == 2:
            gecis_t = t
    assert gecis_t is not None and gecis_t <= ihu_son_1 + 4.0, gecis_t
    assert p._secili.get(o) == 2, "uygulanabilir yedek seçili kalmadı"
    assert 1 not in p._komsu, "1'in Hello geçmişi boşaldı, komşu silinmedi"
    assert 1 not in p._rota[o], "silinen komşunun rotası kaldı"
    assert p._rota_metrigi(2, p._rota[o][2], t) == 300 + 256
    assert not [x for x in giden if isinstance(x, SiraIstegi) and x.onek == o]
    assert not [x for x in giden if isinstance(x, Guncelleme)
                and x.onek == o and x.metrik == SONSUZ]


def test_U2_Babel_komsu_kaybinda_yedek_yoksa_geri_ceker():
    """Önek o'ya tek rota: 1 üzerinden. 1 susar; 2 komşu olarak sürer ama
    o'yu ilan etmez. 1'in maliyeti sonsuz olunca (en geç IHU tutma süresi
    42 s dolunca) seçili rota kalmaz: kopma beyan edilir, o için geri çekme
    (metrik ∞) o anda gönderilir ve yinelenir (§3.7.2; babeld 2 · 4 · 8 s).
    Hello geçmişi boşalınca komşu ve rota silinir."""
    p = Babel(0)
    o = adres(9)
    _komsu_hazir(p, 1)
    _komsu_hazir(p, 2)
    p._guncelleme_al(1, Guncelleme(o, 32, 1600, 1, 100, o), 0.0)
    _akit(p, p._bitir(0.0), 0.0)
    assert p._secili[o] == 1
    ihu_son_1 = IHU_TUTMA_KATSAYISI * 12.0
    geri_cekme: list = []
    beyanlar: list = []
    kayip_t = None
    sira = 16
    for k in range(1, 30):                       # t = 4 … 116 s
        t = 4.0 * k
        p._hello_al(2, Hello(sira, 400), t)
        sira += 1
        if k % 3 == 0:
            p._ihu_al(2, Ihu(256, 1200, p._adres), t)
        niyet = p._bitir(t)
        beyanlar += [b for b in niyet if isinstance(b, Beyan)]
        geri_cekme += [t for x in _akit(p, niyet, t)
                       if isinstance(x, Guncelleme) and x.onek == o
                       and x.metrik == SONSUZ]
        if kayip_t is None and o not in p._secili:
            kayip_t = t
    assert kayip_t is not None and kayip_t <= ihu_son_1 + 4.0, kayip_t
    assert any(b.tip == "kopma" and b.komsu == 1 for b in beyanlar)
    assert geri_cekme and geri_cekme[0] == kayip_t, geri_cekme
    assert len(geri_cekme) >= 2, "geri çekme yinelenmedi"
    assert 1 not in p._komsu, "1'in Hello geçmişi boşaldı, komşu silinmedi"
    assert o not in p._rota and o not in p._secili


# ==========================================================================
# U4 · OLSRv2 — HELLO ve TC zamanlayıcıları, komşusuz düğümde TC yok
# ==========================================================================
def test_U4_OLSRv2_HELLO_ve_TC_zamanlayicilari_RFC5148():
    """İlk tik HELLO ve TC zincirlerini kurar; her uyandırma kendinden
    sonrakini aralık − MAXJITTER + U(0, MAXJITTER) ile çizelgeler (RFC 5148
    §5.1): HELLO 1,5–2 s, TC 4,5–5 s (TP_MAXJITTER = HP_MAXJITTER)."""
    p = OLSRv2(0)
    ilk = {u.etiket: u for u in p.zamanlayici_doldu(_g(0.0), "dat")
           if isinstance(u, Uyandirma)}
    for etiket, aralik, jitter in ((O._HELLO, HELLO_INTERVAL_S, HP_MAXJITTER_S),
                                   (O._TC, TC_INTERVAL_S, TP_MAXJITTER_S)):
        u = ilk[etiket]
        assert u.jitter_s == pytest.approx(jitter)
        assert u.gecikme_s + u.jitter_s == pytest.approx(aralik)
    assert HP_MAXJITTER_S == pytest.approx(HELLO_INTERVAL_S / 4)
    cikti = p.uyandi(_g(1.8), O._HELLO)
    assert [k.bicim.ad for k in cikti if isinstance(k, KontrolIstegi)] == ["HELLO"]
    yeni = [u for u in cikti if isinstance(u, Uyandirma)]
    assert len(yeni) == 1 and yeni[0].etiket == O._HELLO
    assert yeni[0].gecikme_s + yeni[0].jitter_s == pytest.approx(HELLO_INTERVAL_S)
    # Sonraki tik zinciri yeniden kurmaz.
    assert not [u for u in p.zamanlayici_doldu(_g(2.0), "dat")
                if isinstance(u, Uyandirma)]


def test_U4_OLSRv2_komsusuz_dugum_TC_uretmez():
    """İlan edecek komşu yokken TC üretilmez, zincir yine sürer."""
    p = OLSRv2(0)
    p.zamanlayici_doldu(_g(0.0), "dat")
    cikti = p.uyandi(_g(4.8), O._TC)
    assert not [k for k in cikti if isinstance(k, KontrolIstegi)
                and k.bicim is TC]
    yeni = [u for u in cikti if isinstance(u, Uyandirma)]
    assert len(yeni) == 1 and yeni[0].etiket == O._TC
    assert yeni[0].gecikme_s + yeni[0].jitter_s == pytest.approx(TC_INTERVAL_S)


# ==========================================================================
# U4 · Babel — açılış paketi ve zamanlayıcılar
# ==========================================================================
def test_U4_Babel_acilis_paketi_ve_zamanlayicilar():
    """İlk tik açılışı (1 ms + Hello titreşimi) ve tam döküm zincirini (16 s
    − MAXJITTER + U(0, MAXJITTER)) kurar. Açılış paketi sırayla Hello, kendi
    önekinin duyurusu ve joker rota isteği taşır; ardından Hello zinciri 4 s
    − MAXJITTER + U(0, MAXJITTER) ile sürer (babeld; RFC 8966 Ek B, RFC 5148
    §5)."""
    p = Babel(0)
    ilk = {u.etiket: u for u in p.zamanlayici_doldu(_g(0.0), "bakim")
           if isinstance(u, Uyandirma)}
    assert ilk[B._ACILIS].gecikme_s == pytest.approx(1e-3)
    assert ilk[B._ACILIS].jitter_s == pytest.approx(HELLO_ARALIGI_S / 4)
    assert ilk[B._DOKUM].jitter_s == pytest.approx(GUNCELLEME_ARALIGI_S / 4)
    assert (ilk[B._DOKUM].gecikme_s + ilk[B._DOKUM].jitter_s
            == pytest.approx(GUNCELLEME_ARALIGI_S))
    cikti = p.uyandi(_g(0.5), B._ACILIS)
    tlv = [x for k in cikti if isinstance(k, KontrolIstegi)
           for x in paket_coz(bytes(dict(k.yuk)["babel"]))]
    assert isinstance(tlv[0], Hello)
    duyuru = [i for i, x in enumerate(tlv)
              if isinstance(x, Guncelleme) and x.onek == p._adres]
    istek = [i for i, x in enumerate(tlv)
             if isinstance(x, RotaIstegi) and x.joker]
    assert duyuru and istek and duyuru[0] < istek[0]
    hello = [u for u in cikti if isinstance(u, Uyandirma)
             and u.etiket == B._HELLO]
    assert len(hello) == 1
    assert hello[0].gecikme_s + hello[0].jitter_s == pytest.approx(HELLO_ARALIGI_S)
    assert hello[0].jitter_s == pytest.approx(HELLO_ARALIGI_S / 4)


# ==========================================================================
# U4 · küçük dünyada gerçekleşen aralıklar
# ==========================================================================
_V = Konfig(kol="t")
_N = 8
_EN = _V.alan_en_m * (_N / _V.dugum_sayisi) ** 0.5


def _kucuk_dunya() -> object:
    return kurulum_yap(Konfig(
        kol="test", senaryo="statik-yok", tohum=1000, isinma_s=8.0,
        olcum_bitis_s=38.0, kosu_bitis_s=40.0, dugum_sayisi=_N,
        akis_sayisi=2, alan_en_m=_EN, alan_boy_m=_EN, gorev_grup_sayisi=2,
        gorev_grup_yaricapi_m=(_V.gorev_grup_yaricapi_m * _EN
                               / _V.alan_en_m)))


def _iz_kos(sinif, etiketler) -> dict:
    """Gözlemci alt sınıf: uyandırma anlarını (düğümün kendi saati)
    kaydeder. Döner: (düğüm, etiket) → anlar."""
    iz: dict = {}

    class Gozlemci(sinif):
        def uyandi(self, gozlem, etiket):
            if etiket in etiketler:
                iz.setdefault((self.kimlik, etiket), []).append(
                    float(gozlem.saat_s))
            return super().uyandi(gozlem, etiket)

    kur = _kucuk_dunya()
    kosu = Kosu(kur, Gozlemci)
    kosu.kostur()
    r = korunum_bolumu(kur, kosu.dugumler)
    assert r["korunum_tamam"] and r["mutabakat_tamam"], r
    return iz


def _araliklar(iz: dict, etiket: str) -> list:
    return [b - a for (_n, e), t in iz.items() if e == etiket
            for a, b in zip(t, t[1:])]


def test_U4_OLSRv2_kucuk_dunyada_HELLO_ve_TC_araliklari():
    iz = _iz_kos(OLSRv2, (O._HELLO, O._TC))
    hello, tc = _araliklar(iz, O._HELLO), _araliklar(iz, O._TC)
    assert len(hello) >= _N * 10 and len(tc) >= _N * 4
    e = 1e-3                                     # saat sapması payı
    assert all(HELLO_INTERVAL_S - HP_MAXJITTER_S - e <= x <= HELLO_INTERVAL_S + e
               for x in hello), (min(hello), max(hello))
    assert all(TC_INTERVAL_S - TP_MAXJITTER_S - e <= x <= TC_INTERVAL_S + e
               for x in tc), (min(tc), max(tc))
    # Titreşim gerçekten kullanılıyor: aralıklar tek değere yığılmıyor.
    assert max(hello) - min(hello) > HP_MAXJITTER_S / 2


def test_U4_Babel_kucuk_dunyada_Hello_ve_dokum_araliklari():
    iz = _iz_kos(Babel, (B._HELLO, B._DOKUM, B._ACILIS))
    hello, dokum = _araliklar(iz, B._HELLO), _araliklar(iz, B._DOKUM)
    assert all(len(iz.get((n, B._ACILIS), ())) == 1 for n in range(_N))
    assert len(hello) >= _N * 6 and len(dokum) >= _N
    e = 1e-3
    j_h, j_d = HELLO_ARALIGI_S / 4, GUNCELLEME_ARALIGI_S / 4
    assert all(HELLO_ARALIGI_S - j_h - e <= x <= HELLO_ARALIGI_S + e
               for x in hello), (min(hello), max(hello))
    assert all(GUNCELLEME_ARALIGI_S - j_d - e <= x <= GUNCELLEME_ARALIGI_S + e
               for x in dokum), (min(dokum), max(dokum))
    assert max(hello) - min(hello) > j_h / 2
    # Açılış ilk Hello'dan önce gelir.
    for n in range(_N):
        assert iz[(n, B._ACILIS)][0] < iz[(n, B._HELLO)][0]
