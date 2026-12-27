"""Regresyon satırları: bir `sim2` değişikliği ölçülmüş sonuçları değiştirdi mi
(`v2/07` §18 Y0, K-114).

Üretici:
    PYTHONIOENCODING=utf-8 python -u kalibrasyon/regresyon_satirlari.py uret
    <etiket>
    PYTHONIOENCODING=utf-8 python -u kalibrasyon/regresyon_satirlari.py
    karsilastir <a> <b> [--izin onek,onek] [--yeni onek,onek] [--sifir
    alan,alan] [--degisen vaka_onek,...]

`uret` sabit bir vaka matrisini koşar ve her koşunun tam sonuç satırını
`ciktilar2/regresyon/<etiket>.jsonl`e yazar. Dosya varsa durur.

`karsilastir` satırları vaka kimliğiyle (`not_`) eşler, bütün alanları
karşılaştırır ve farkları üçe ayırır: her koşuda değişen (çalışma kimliği,
zaman damgası), kaynak koduna bağlı (araç özeti, koşu kimliği) ve bulgu (geri
kalan her fark). Seçenekler:

  --izin     değişmesi beklenen alan önekleri; fark ayrı basılır
  --yeni     matrise eklenen vakaların kimlik önekleri; yalnız sonraki dosyada
  bulunabilirler
  --sifir    sonraki dosyada her vakada var ve sıfır olması beklenen alanlar
  (K-151)
  --degisen  davranışı bilerek değişen vakaların kimlik önekleri (K-173);
  karşılaştırmadan çıkar, ayrı basılır ve geçerli olmak zorundadır

Vaka matrisi (gerekçeler `vakalar()` içinde):

  a, m, c    statik ve hareketli kollar: döngü/TTL, tek atlama, kâhin grafiği
  h, i       formasyon ve tehdit aileleri
  d, e, j    yüklü beacon, kontrol düzlemi, veri başlığı ve sonuç bildirimi
  f          tam uzunluk: evre metrikleri, ham bölüm, tam pencere
  g, k       yere toplama; gerçek protokoller (eski dünya)
  l, n-q     işlem kazancı, güce dayalı taşıyıcı dinleme, yayılım gecikmesi,
             karıştırıcı gerçekçiliği, hız uyarlaması
  r-t        referans dünya, doluluk, düğüm kaybı
  u          referans dünyada gerçek protokoller (`REFERANS_VAKALARI`)

"Birebir aynı" yalnız bu matrisin yolları için geçerlidir; yeni bir mekanizma
eklenince matrise vakası da eklenir. Vaka süreleri basılır, satıra yazılmaz.
"""

from __future__ import annotations

import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
for _yol in (KOK, KOK / "tests2"):
    if str(_yol) not in sys.path:
        sys.path.insert(0, str(_yol))

from sim2.kosum.kosu import Kosu  # noqa: E402
from sim2.kosum.kurulum import kurulum_yap  # noqa: E402
from sim2.kosum.sonuc import SatirYazici, sonuc_satiri  # noqa: E402
from sim2.yapilandirma.konfig import Konfig  # noqa: E402
from sim2.yapilandirma.senaryolar import (KARISTIRICI_SINIFLARI,  # noqa: E402
                                          MOBILITE_KOLLARI, SENARYOLAR,
                                          TEHDIT_SENARYOLARI)

DIZIN = KOK / "ciktilar2" / "regresyon"

# Her koşuda değişmesi beklenen alanlar.
HER_KOSUDA_DEGISEN = ("kimlik.calisma_kimligi", "kimlik.zaman_damgasi_utc")
# Kaynak kodunun özetine bağlı alanlar. `protokol_hash` `protokoller/`
# paketinin özetini taşır (K-171), herhangi bir protokol dosyası değişince
# değişir.
KOD_KIMLIGI = ("kimlik.arac_hash", "kimlik.kosu_kimligi",
               "kimlik.protokol_hash")

# `teshis.koken_kovalari.*` köken defteri değişince bütün vakalarda değişir.
# Bilerek otomatik izin verilmez: bir parametrenin kovasının değişmesi görünür
# kalmalıdır; gerekiyorsa `--izin teshis.koken_kovalari` verilir (K-127).


# Referans dünya vakaları: kimlik → (senaryo, protokol, tohum, `referans_2026`e
# ek alanlar). Hepsi kısa pencere; tohum 1003 birincil hücrenin geliştirme
# tohumu (K-200), ötekilerde 1010. OLSR ve AOMDV karşılaştırmada değildir
# (K-229), donmuş kodlarının regresyonu için durur.
_BIRINCIL = {"tehdit_senaryosu": "derin_sizma", "trafik_deseni": "yere_toplama"}
_YT = {"trafik_deseni": "yere_toplama"}
REFERANS_VAKALARI: dict[str, tuple[str, str, int, dict]] = {
    **{f"u-birincil-{p}": ("formasyon-surekli", p, 1003, _BIRINCIL)
       for p in ("aodv", "olsr", "aomdv", "desparete", "en_guvenilir_kahin")},
    **{f"u-statik-{j}-aodv": (f"statik-{j}", "aodv", 1010, _YT)
       for j in ("surekli_darbeli", "reaktif", "aldatici", "taramali")},
    "u-statik-surekli-aodv-cephe_hatti": (
        "statik-surekli", "aodv", 1010,
        {"tehdit_senaryosu": "cephe_hatti", **_YT}),
    "u-bagimsiz-surekli-olsr-dugum_kaybi": (
        "bagimsiz-surekli", "olsr", 1010,
        {"kayip_dugum_sayisi": 5, "kayip_bas_s": 15.0, "kayip_bitis_s": 35.0,
         **_YT}),
    "u-gorev-surekli-aomdv-esler_arasi": (
        "gorev-surekli", "aomdv", 1010, {"trafik_deseni": "esler_arasi"}),
    "u-statik-yok-desparete": ("statik-yok", "desparete", 1010, _YT),
    # K-233, K-235, K-236
    **{f"u-birincil-{p}": ("formasyon-surekli", p, 1003, _BIRINCIL)
       for p in ("jarmrout", "olsrv2")},
    "u-bagimsiz-surekli-jarmrout-esler_arasi": (
        "bagimsiz-surekli", "jarmrout", 1010,
        {"trafik_deseni": "esler_arasi"}),
    "u-bagimsiz-surekli-olsrv2-dugum_kaybi": (
        "bagimsiz-surekli", "olsrv2", 1010,
        {"kayip_dugum_sayisi": 5, "kayip_bas_s": 15.0, "kayip_bitis_s": 35.0,
         **_YT}),
    # Babel (K-242, K-244): birincil hücre ve hareketli kolda düğüm kaybı (geri
    # çekme, sıra isteği, rota isteği, IHU tutmasının dolması).
    "u-birincil-babel": ("formasyon-surekli", "babel", 1003, _BIRINCIL),
    "u-bagimsiz-surekli-babel-dugum_kaybi": (
        "bagimsiz-surekli", "babel", 1010,
        {"kayip_dugum_sayisi": 5, "kayip_bas_s": 15.0, "kayip_bitis_s": 35.0,
         **_YT}),
    # DESPARETE 6, tam sürüm: birincil hücre (karıştırma katmanı, bekletme,
    # geri iz) ve hareketli kolda düğüm kaybı (komşunun unutulması, geri çekme,
    # tur isteği).
    "u-birincil-desparete6": ("formasyon-surekli", "desparete6", 1003,
                              _BIRINCIL),
    "u-bagimsiz-surekli-desparete6-dugum_kaybi": (
        "bagimsiz-surekli", "desparete6", 1010,
        {"kayip_dugum_sayisi": 5, "kayip_bas_s": 15.0, "kayip_bitis_s": 35.0,
         **_YT}),
    # Çizelgeli evre yolu (M1, M2, M4, `pdr_acik`; K-222). Kısa pencerede temiz
    # evre boş kaldığı için kendi penceresini taşır: temiz 10-40 s, karıştırıcı
    # 40 s'de açılır, iki açık/sessiz çevrim.
    "u-birincil-evre-en_guvenilir_kahin": (
        "formasyon-surekli", "en_guvenilir_kahin", 1003,
        {**_BIRINCIL, "karistirici_baslangic_s": 40.0, "isinma_s": 10.0,
         "olcum_bitis_s": 100.0, "kosu_bitis_s": 110.0}),
}


def vakalar() -> tuple[tuple[str, str, str, int, bool], ...]:
    """(vaka kimliği, senaryo, protokol, tohum, tam uzunluk mu)."""
    cikti: list[tuple[str, str, str, int, bool]] = []
    # Döngü ve TTL dalları mobilite ve karıştırıcıdan bağımsızdır;
    # `en_yakin_kimlik` hareketli kollarda çok uzun sürdüğü için yalnız üç
    # statik kolda koşar. Mobilite × karıştırıcı `m-`, hareketli kolda çok
    # atlama `c-` vakalarındadır.
    for s in ("statik-yok", "statik-surekli", "statik-surekli_darbeli"):
        cikti.append((f"a-{s}-en_yakin_kimlik", s, "en_yakin_kimlik", 1000,
                      False))
    # Formasyon kolu yalnız mobilite yolunu değiştirir; çapraz çarpıma girmez,
    # `h-` vakalarıyla sınanır (Y6).
    carpimda = tuple(m for m in MOBILITE_KOLLARI if m != "formasyon")
    for s in sorted(SENARYOLAR):
        if (not s.startswith("statik-")
                and SENARYOLAR[s].mobilite_kolu in carpimda):
            cikti.append((f"m-{s}-dogrudan_komsu", s, "dogrudan_komsu", 1000,
                          False))
    for j in KARISTIRICI_SINIFLARI:
        s = f"statik-{j}"
        cikti.append((f"b-{s}-dogrudan_komsu", s, "dogrudan_komsu", 1001,
                      False))
    for m in carpimda:
        s = f"{m}-surekli"
        for k in ("en_guvenilir_kahin", "en_kisa_yol_kahin"):
            cikti.append((f"c-{s}-{k}", s, k, 1002, False))
    # Y6: formasyon; tek atlama ve kâhin grafiği, karıştırıcılı ve kısa.
    for k in ("dogrudan_komsu", "en_guvenilir_kahin"):
        cikti.append((f"h-formasyon-surekli-{k}", "formasyon-surekli", k,
                      1006, False))
    # Y5b: tehdit aileleri; statik kolda tek atlama, kısa. Hava eşlik kâhinle
    # de koşar. Kimliği aile adıyla biter.
    for aile in TEHDIT_SENARYOLARI:
        if aile != "tekli_merkez":
            cikti.append((f"i-statik-surekli-dogrudan_komsu-{aile}",
                          "statik-surekli", "dogrudan_komsu", 1007, False))
    cikti.append(("i-statik-surekli-en_guvenilir_kahin-hava_eslik",
                  "statik-surekli", "en_guvenilir_kahin", 1007, False))
    for s in ("statik-surekli", "bagimsiz-surekli"):
        cikti.append((f"d-{s}-yuklu", s, "yuklu", 1003, False))
        cikti.append((f"e-{s}-kontrol_sinav", s, "kontrol_sinav", 1004, False))
    # Tam uzunluk vakaları süreye göre seçildi (K-114 §2.4): statik kolda ETX
    # kâhini, hareketli kollarda doğrudan komşu. Tam uzunluğun sınadığı evre
    # metrikleri ve ham bölüm protokolden bağımsızdır.
    cikti.append(("f-statik-yok-dogrudan_komsu-tam", "statik-yok",
                  "dogrudan_komsu", 1000, True))
    cikti.append(("f-statik-surekli-en_guvenilir_kahin-tam", "statik-surekli",
                  "en_guvenilir_kahin", 1000, True))
    cikti.append(("f-bagimsiz-surekli-dogrudan_komsu-tam",
                  "bagimsiz-surekli", "dogrudan_komsu", 1001, True))
    cikti.append(("f-gorev-surekli_darbeli-dogrudan_komsu-tam",
                  "gorev-surekli_darbeli", "dogrudan_komsu", 1002, True))
    # Y4: yere toplama. Kimliği `-yere_toplama` ile biten vaka bu desenle koşar
    # (`_kos`).
    cikti.append(("g-statik-surekli-en_guvenilir_kahin-yere_toplama",
                  "statik-surekli", "en_guvenilir_kahin", 1005, False))
    cikti.append(("g-bagimsiz-surekli-dogrudan_komsu-yere_toplama",
                  "bagimsiz-surekli", "dogrudan_komsu", 1005, False))
    # K-151 (Y1, Y2): karıştırıcılı statik kolda hem başarılı hem vazgeçilen
    # sonuç doğar; başlık her veri çerçevesini uzatır.
    cikti.append(("j-statik-surekli-baslikli_sonuc", "statik-surekli",
                  "baslikli_sonuc", 1008, False))
    # K-171: gerçek protokoller, karıştırıcılı statik kol, kısa. DESPARETE yere
    # toplama deseninde ve varsayılan profilde (`aodv_uygunluk._fabrika` ile
    # aynı).
    for p in ("aodv", "olsr", "aomdv"):
        cikti.append((f"k-statik-surekli-{p}", "statik-surekli", p, 1009,
                      False))
    cikti.append(("k-statik-surekli-desparete-yere_toplama", "statik-surekli",
                  "desparete", 1009, False))
    # K-173: işlem kazancı açık (B = 22 MHz, NF 7 dB). Kimliği `-islem_kazanci`
    # ile biten vaka bu anahtarla koşar.
    cikti.append(("l-statik-surekli-dogrudan_komsu-islem_kazanci",
                  "statik-surekli", "dogrudan_komsu", 1010, False))
    # K-174: güce dayalı taşıyıcı dinleme ve ED-CCA; kimliğinde `-tasiyici_guc`
    # geçer. Sabit ve hareketli karıştırıcı.
    cikti.append(("n-statik-surekli-dogrudan_komsu-tasiyici_guc",
                  "statik-surekli", "dogrudan_komsu", 1010, False))
    cikti.append(("n-statik-surekli-dogrudan_komsu-tasiyici_guc-hava_eslik",
                  "statik-surekli", "dogrudan_komsu", 1010, False))
    # K-175: yayılım gecikmesi; kimliğinde `-yayilim_gecikmesi` geçer.
    # Geometrik ve güç kipinde.
    cikti.append(("o-statik-surekli-dogrudan_komsu-yayilim_gecikmesi",
                  "statik-surekli", "dogrudan_komsu", 1010, False))
    cikti.append(("o-statik-surekli-dogrudan_komsu-tasiyici_guc"
                  "-yayilim_gecikmesi",
                  "statik-surekli", "dogrudan_komsu", 1010, False))
    # K-176: karıştırıcı gerçekçiliği; kimliğinde `-karistirici_gercekci`
    # geçer. Yer karıştırıcısı, aldatıcı kilidi (iki kipte), reaktif eşik,
    # hareketli kolda karıştırıcı bağı sönümlemesi.
    for kimlik, senaryo in (
            ("p-statik-surekli-dogrudan_komsu-karistirici_gercekci"
             "-cephe_hatti", "statik-surekli"),
            ("p-statik-aldatici-dogrudan_komsu-karistirici_gercekci",
             "statik-aldatici"),
            ("p-statik-aldatici-dogrudan_komsu-tasiyici_guc"
             "-karistirici_gercekci", "statik-aldatici"),
            ("p-statik-reaktif-dogrudan_komsu-karistirici_gercekci",
             "statik-reaktif"),
            ("p-bagimsiz-surekli-dogrudan_komsu-karistirici_gercekci",
             "bagimsiz-surekli")):
        cikti.append((kimlik, senaryo, "dogrudan_komsu", 1010, False))
    # K-177: hız uyarlaması (işlem kazancıyla); veri yolu tek atlamada, kontrol
    # düzlemi sınav protokolüyle.
    cikti.append(("q-statik-surekli-dogrudan_komsu-islem_kazanci"
                  "-hiz_uyarlamasi", "statik-surekli", "dogrudan_komsu",
                  1010, False))
    cikti.append(("q-bagimsiz-surekli-kontrol_sinav-islem_kazanci"
                  "-hiz_uyarlamasi", "bagimsiz-surekli", "kontrol_sinav",
                  1010, False))
    # K-178: referans dünya. K-181'den beri `referans_2026` bütün anahtarları
    # açar.
    cikti.append(("r-referans-statik-yok-dogrudan_komsu", "statik-yok",
                  "dogrudan_komsu", 1010, False))
    cikti.append(("r-referans-bagimsiz-surekli-dogrudan_komsu",
                  "bagimsiz-surekli", "dogrudan_komsu", 1010, False))
    cikti.append(("r-referans-statik-surekli-aodv", "statik-surekli", "aodv",
                  1010, False))
    # K-179: gözlem v2 alanları; sınav protokolü ister ve teşhise yazar.
    cikti.append(("s-statik-surekli-doluluk_sinav-tasiyici_guc",
                  "statik-surekli", "doluluk_sinav", 1010, False))
    # K-180: düğüm kaybı (5 İHA, 15-35 s). Tohumlar ikiz vakayla aynıdır; ilk
    # kayba kadar ikizle aynı koşudur.
    cikti.append(("t-bagimsiz-surekli-dogrudan_komsu-dugum_kaybi",
                  "bagimsiz-surekli", "dogrudan_komsu", 1000, False))
    cikti.append(("t-statik-surekli-aodv-dugum_kaybi", "statik-surekli",
                  "aodv", 1009, False))
    cikti += [(kimlik, senaryo, protokol, tohum, False)
              for kimlik, (senaryo, protokol, tohum, _ek)
              in REFERANS_VAKALARI.items()]
    return tuple(cikti)


def _fabrika(protokol: str, kur):
    """Protokol fabrikası; işçide kurulur, havuzdan geçmez."""
    if protokol == "dogrudan_komsu":
        from protokoller.kosum_kosumu import DogrudanKomsu
        return lambda i: DogrudanKomsu()
    if protokol == "en_yakin_kimlik":
        from protokoller.kosum_kosumu import EnYakinKimlik
        return lambda i: EnYakinKimlik()
    if protokol in ("en_guvenilir_kahin", "en_kisa_yol_kahin"):
        from kalibrasyon.kahin import (EnGuvenilirKahin, EnKisaYolKahin,
                                       KanalGrafigi)
        grafik = KanalGrafigi(kur)
        tip = (EnGuvenilirKahin if protokol == "en_guvenilir_kahin"
               else EnKisaYolKahin)
        return lambda i: tip(i, grafik)
    if protokol == "yuklu":
        from test_kosum import _YukluProtokol
        return lambda i: _YukluProtokol()
    if protokol == "kontrol_sinav":
        from test_kontrol_duzlemi import SinavProtokolu, yeni_kayit
        kayit = yeni_kayit()
        return lambda i: SinavProtokolu(i, kayit)
    if protokol == "baslikli_sonuc":
        from protokoller.kosum_kosumu import DogrudanKomsu

        class BaslikliSonuc(DogrudanKomsu):
            """K-151: 36 B veri başlığı ve sonuç bildirimi."""
            veri_baslik_bayt = 36

            def iletim_sonucu(self, gozlem, hedef, basarili, tekrar, tur):
                return None
        return lambda i: BaslikliSonuc()
    if protokol == "doluluk_sinav":
        from protokoller.kosum_kosumu import DogrudanKomsu

        class DolulukSinav(DogrudanKomsu):
            """K-179: gözlem v2 alanlarını ister, son gözlemi teşhise yazar
            (kanal doluluğu, PHY hatası, alınan çerçeve, GPS)."""
            kanal_dolulugu_ister = True

            def __init__(self):
                self._son = None

            def sonraki_atlama(self, gozlem):
                self._son = gozlem
                return super().sonraki_atlama(gozlem)

            def teshis(self, dugum):
                g = self._son
                if g is None:
                    return {}
                return {"mesgul_sure_s": g.mesgul_sure_s,
                        "phy_hata": g.phy_hata,
                        "alinan_cerceve": g.alinan_cerceve,
                        "konum_x": g.kendi_konum[0],
                        "hiz_x": g.kendi_hiz[0]}
        return lambda i: DolulukSinav()
    if protokol in ("aodv", "olsr", "aomdv"):
        from protokoller.aodv import AODV
        from protokoller.aomdv import AOMDV
        from protokoller.olsr import OLSR
        tip = {"aodv": AODV, "olsr": OLSR, "aomdv": AOMDV}[protokol]
        return lambda i: tip(i)
    if protokol == "jarmrout":
        from protokoller.jarmrout import JarmRout
        return lambda i: JarmRout(i)
    if protokol == "olsrv2":
        from protokoller.olsrv2 import OLSRv2
        return lambda i: OLSRv2(i)
    if protokol == "babel":
        from protokoller.babel import Babel
        return lambda i: Babel(i)
    if protokol == "desparete":
        from protokoller.desparete import DESPARETE
        from protokoller.desparete_bayrak import PROFIL_V02, SECENEK_V041
        gecit = kur.konfig.gecit
        return lambda i: DESPARETE(i, gecit, bayraklar=PROFIL_V02,
                                   secenekler=SECENEK_V041)
    if protokol == "desparete6":
        # `aodv_uygunluk.py::_fabrika` ile aynı kurulum, tam sürüm.
        from protokoller.desparete6 import Desparete6
        from protokoller.desparete6_bicim import PROFILLER as D6_PROFILLER
        gecit = kur.konfig.gecit
        return lambda i: Desparete6(i, gecit, bayraklar=D6_PROFILLER["tam"])
    raise ValueError(f"bilinmeyen protokol: {protokol!r}")


def _kos(vaka: tuple[str, str, str, int, bool]) -> dict:
    kimlik, senaryo, protokol, tohum, tam = vaka
    pencere = {} if tam else dict(karistirici_baslangic_s=5.0, isinma_s=10.0,
                                  olcum_bitis_s=40.0, kosu_bitis_s=50.0)
    if kimlik in REFERANS_VAKALARI:
        from sim2.kanal.dunya import referans_2026
        ek = REFERANS_VAKALARI[kimlik][3]
        kur = kurulum_yap(referans_2026(kol="regresyon", senaryo=senaryo,
                                        tohum=tohum, not_=kimlik,
                                        **{**pencere, **ek}))
        kosu = Kosu(kur, _fabrika(protokol, kur))
        kosu.kostur()
        return sonuc_satiri(kur, kosu.dugumler, protokol)
    # Kimliği `-yere_toplama` ile biten vaka o desenle koşar.
    desen = ({"trafik_deseni": "yere_toplama"}
             if kimlik.endswith("-yere_toplama") else {})
    # Kimliği bir tehdit ailesinin adıyla biten vaka o aileyle koşar.
    tehdit = next(({"tehdit_senaryosu": a} for a in TEHDIT_SENARYOLARI
                   if a != "tekli_merkez" and kimlik.endswith(f"-{a}")), {})
    # K-173: işlem kazancı
    kazanc = ({"islem_kazanci": True, "bant_genisligi_hz": 22e6,
               "gurultu_figuru_db": 7.0}
              if "-islem_kazanci" in kimlik else {})
    # K-177: hız uyarlaması (işlem kazancı ister)
    if "-hiz_uyarlamasi" in kimlik:
        kazanc["hiz_uyarlamasi"] = True
    # K-174: güç kipi
    dinleme = ({"tasiyici_dinleme": "guc"} if "-tasiyici_guc" in kimlik
               else {})
    # K-175: yayılım gecikmesi
    if "-yayilim_gecikmesi" in kimlik:
        dinleme["yayilim_gecikmesi"] = True
    # K-180: düğüm kaybı
    if "-dugum_kaybi" in kimlik:
        dinleme.update(kayip_dugum_sayisi=5, kayip_bas_s=15.0,
                       kayip_bitis_s=35.0)
    # K-176: karıştırıcı gerçekçiliği
    if "-karistirici_gercekci" in kimlik:
        dinleme["karistirici_gercekci"] = True
    # K-178: `r-referans-` önekli vaka referans dünyada koşar.
    if kimlik.startswith("r-referans-"):
        from sim2.kanal.dunya import referans_2026
        kazanc.pop("islem_kazanci", None)
        kazanc.pop("bant_genisligi_hz", None)
        kazanc.pop("gurultu_figuru_db", None)
        kfg = referans_2026(kol="regresyon", senaryo=senaryo, tohum=tohum,
                            not_=kimlik, **pencere, **desen, **tehdit,
                            **kazanc, **dinleme)
    else:
        kfg = Konfig(kol="regresyon", senaryo=senaryo, tohum=tohum,
                     not_=kimlik, **pencere, **desen, **tehdit, **kazanc,
                     **dinleme)
    kur = kurulum_yap(kfg)
    kosu = Kosu(kur, _fabrika(protokol, kur))
    kosu.kostur()
    return sonuc_satiri(kur, kosu.dugumler, protokol)


def _is(vaka):
    """Havuz işçisi; Windows `spawn` için modül düzeyinde. Duvar saati satıra
    yazılmaz, yalnız basılır."""
    t0 = time.perf_counter()
    try:
        return vaka, _kos(vaka), None, time.perf_counter() - t0
    except Exception as hata:                       # noqa: BLE001
        return (vaka, None, f"{type(hata).__name__}: {hata}",
                time.perf_counter() - t0)


def uret(etiket: str, isci: int) -> int:
    yol = DIZIN / f"{etiket}.jsonl"
    if yol.exists():
        print(f"  {yol} zaten var — üstüne yazılmaz, satırlar çoğalırdı. "
              f"Başka bir etiket seçin.")
        return 1
    liste = vakalar()
    print(f"REGRESYON SATIRLARI — {len(liste)} vaka → {yol}")
    t0 = time.perf_counter()
    hatalar = 0
    en_uzun = (0.0, "")
    with SatirYazici(yol) as yazici, Pool(isci) as havuz:
        for i, (vaka, satir, hata, sure) in enumerate(
                havuz.imap_unordered(_is, liste, chunksize=1), start=1):
            en_uzun = max(en_uzun, (sure, vaka[0]))
            if hata is not None:
                hatalar += 1
                print(f"  HATA {vaka[0]}: {hata}")
                continue
            yazici.yaz(satir)
            print(f"  {i:>3}/{len(liste)} {vaka[0]:<52} "
                  f"gecerli={satir['korunum']['gecerli']} · {sure:.0f} s",
                  flush=True)
    print(f"  sure: {(time.perf_counter() - t0) / 60.0:.1f} dk · en uzun vaka: "
          f"{en_uzun[1]} {en_uzun[0]:.0f} s · hata: {hatalar}")
    return 1 if hatalar else 0


def _duzlestir(nesne, onek: str = "") -> dict[str, object]:
    """İç içe sözlüğü noktalı yollara açar; listeler değer olarak kalır."""
    cikti: dict[str, object] = {}
    if isinstance(nesne, dict):
        for anahtar, deger in nesne.items():
            yol = f"{onek}.{anahtar}" if onek else str(anahtar)
            cikti.update(_duzlestir(deger, yol))
    else:
        cikti[onek] = nesne
    return cikti


def _oku(etiket: str) -> dict[str, dict]:
    yol = DIZIN / f"{etiket}.jsonl"
    satirlar: dict[str, dict] = {}
    with open(yol, encoding="utf-8") as dosya:
        for no, metin in enumerate(dosya, start=1):
            satir = json.loads(metin)
            kimlik = satir["kimlik"]["not_"]
            if kimlik in satirlar:
                raise ValueError(f"{yol}:{no} vaka iki kez yazılmış: {kimlik}")
            satirlar[kimlik] = satir
    return satirlar


def _eslesir(alan: str, onek: str) -> bool:
    """Yıldızsız önek yalnız tam bir yol bölümüyle eşleşir (`metrikler.psr`,
    `metrikler.psr_pencere`yi kapsamaz); `*` ile biten önek düz metin önekidir
    (`metrikler.kontrol_*`)."""
    if onek.endswith("*"):
        return alan.startswith(onek[:-1])
    return alan == onek or alan.startswith(onek + ".")


def karsilastir(a: str, b: str, izin: tuple[str, ...],
                yeni: tuple[str, ...] = (), sifir: tuple[str, ...] = (),
                degisen: tuple[str, ...] = ()) -> int:
    sa, sb = _oku(a), _oku(b)
    print(f"REGRESYON KARSILASTIRMASI — {a} ({len(sa)} satir) ↔ "
          f"{b} ({len(sb)} satir)")
    # `--yeni`: vaka yalnız sonraki dosyada olabilir, ayrı basılır; geçersizse
    # bulgudur. Önceki dosyada olup sonrakinde olmayan vaka her zaman bulgudur.
    eksik: list[str] = []
    for kimlik in sorted(set(sa) ^ set(sb)):
        if kimlik in sb and any(kimlik.startswith(o) for o in yeni):
            gecerli = sb[kimlik]["korunum"]["gecerli"]
            print(f"  (yeni vaka) yalniz {b}: {kimlik} · gecerli={gecerli}")
            if gecerli:
                continue
        eksik.append(kimlik)
        print(f"  yalniz bir dosyada ya da gecersiz: {kimlik}")
    birebir = 0
    bulgu: dict[str, list[str]] = {}
    izinli: dict[str, list[str]] = {}
    beklenen: dict[str, int] = {}
    sifir_ihlal: dict[str, list[str]] = {}
    sifir_sayi: dict[str, int] = {}
    # `--degisen` (K-173): vaka alan karşılaştırmasından çıkar, ayrı basılır ve
    # geçerli olmak zorundadır.
    degisen_vaka: list[str] = []
    for kimlik in sorted(set(sa) & set(sb)):
        if any(kimlik.startswith(o) for o in degisen):
            da, db = _duzlestir(sa[kimlik]), _duzlestir(sb[kimlik])
            n = sum(1 for alan in set(da) | set(db)
                    if alan not in HER_KOSUDA_DEGISEN
                    and da.get(alan, "<yok>") != db.get(alan, "<yok>"))
            gecerli = sb[kimlik]["korunum"]["gecerli"]
            print(f"  (ilan edilmis degisen vaka) {kimlik} · {n} alan farkli "
                  f"· gecerli={gecerli}")
            if not gecerli:
                eksik.append(kimlik)
            degisen_vaka.append(kimlik)
    for kimlik in sorted(set(sa) & set(sb)):
        if kimlik in degisen_vaka:
            continue
        da, db = _duzlestir(sa[kimlik]), _duzlestir(sb[kimlik])
        vaka_bulgu = False
        for alan in sorted(set(da) | set(db)):
            if da.get(alan, "<yok>") == db.get(alan, "<yok>"):
                continue
            if alan in HER_KOSUDA_DEGISEN or alan in KOD_KIMLIGI:
                beklenen[alan] = beklenen.get(alan, 0) + 1
                continue
            if any(_eslesir(alan, o) for o in izin):
                izinli.setdefault(alan, []).append(kimlik)
                continue
            bulgu.setdefault(alan, []).append(kimlik)
            vaka_bulgu = True
        birebir += 0 if vaka_bulgu else 1
        # `--sifir`: alan sonraki dosyada var ve sıfır olmalıdır.
        for onek in sifir:
            eslesen = [alan for alan in db if _eslesir(alan, onek)]
            if not eslesen:
                sifir_ihlal.setdefault(f"{onek} <yok>", []).append(kimlik)
            for alan in eslesen:
                sifir_sayi[alan] = sifir_sayi.get(alan, 0) + 1
                if db[alan] != 0:
                    sifir_ihlal.setdefault(alan, []).append(kimlik)
    print()
    print(f"  bulgusuz vaka : {birebir}/"
          f"{len(set(sa) & set(sb)) - len(degisen_vaka)}"
          + (f" (+{len(degisen_vaka)} ilan edilmis degisen)"
             if degisen_vaka else ""))
    for alan, n in sorted(beklenen.items()):
        print(f"  (beklenen) {alan:<48} {n} vakada farkli")
    for alan, vakalar_ in sorted(izinli.items()):
        print(f"  (izinli)   {alan:<48} {len(vakalar_)} vakada farkli")
    for alan, vakalar_ in sorted(bulgu.items()):
        print(f"  BULGU   {alan:<48} {len(vakalar_)} vakada farkli "
              f"· ilk: {vakalar_[0]}")
    ortak = len(set(sa) & set(sb)) - len(degisen_vaka)
    for alan, n in sorted(sifir_sayi.items()):
        if alan not in sifir_ihlal:
            print(f"  (sifir)    {alan:<48} {n}/{ortak} vakada 0")
    for alan, vakalar_ in sorted(sifir_ihlal.items()):
        print(f"  SIFIR DEGIL {alan:<44} {len(vakalar_)} vakada "
              f"· ilk: {vakalar_[0]}")
    temiz = not bulgu and not eksik and not sifir_ihlal
    print()
    print(f"  {'BIREBIR (izinli farklar disinda)' if temiz else 'FARK VAR'}")
    return 0 if temiz else 1


if __name__ == "__main__":
    # Windows `spawn` için: havuz bu blok dışında açılmaz.
    arguman = sys.argv[1:]
    if len(arguman) >= 2 and arguman[0] == "uret":
        # Varsayılan 8 işçi; başka sayı `--isci N` ile verilir.
        isci = 8
        if "--isci" in arguman:
            isci = int(arguman[arguman.index("--isci") + 1])
        raise SystemExit(uret(arguman[1], isci=isci))
    if len(arguman) >= 3 and arguman[0] == "karsilastir":
        def _onekler(bayrak: str) -> tuple[str, ...]:
            if bayrak not in arguman:
                return ()
            return tuple(o for o in arguman[arguman.index(bayrak) + 1]
                         .split(",") if o)
        raise SystemExit(karsilastir(arguman[1], arguman[2],
                                     _onekler("--izin"), _onekler("--yeni"),
                                     _onekler("--sifir"),
                                     _onekler("--degisen")))
    print(__doc__)
    raise SystemExit(2)
