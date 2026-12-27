"""Karıştırıcı şiddeti: çalışma noktası dBm ile değil ρ (engellenen bağ oranı)
ile seçilir.

Üretici:
    PYTHONIOENCODING=utf-8 python kalibrasyon/karistirici_gucu.py

    ρ = 1 − (karıştırıcı açıkken kullanılabilir bağ) / (karıştırıcı yokken)

Bir gücün ne kadar bağ yok ettiği alana, yoğunluğa ve yayılım üsteline
bağlıdır; dBm tek başına bir şey söylemez. ρ kâhin grafiğinde ölçülür
(`kalibrasyon/kahin.py`: gölgeleme, sönümleme ve karıştırıcı dâhil).

Ölçüt:

    Kısıt : 30 tohumun hiçbirinde birden fazla çok üyeli bileşen yok (tek tek
    boğulmuş düğümler serbest)
    Amaç  : bu kısıt altında ρ'yu en büyük yapmak

Karıştırıcının dibinde bağlantısını kaybeden düğüm incelenen olgunun
kendisidir; ağın iki büyük parçaya ayrılması ise karşılaştırmayı bozar. İlk
ölçüt ("ulaşılamaz çift yok") ikisini de yasaklıyor ve ρ = 0,058'e, etkisiz bir
karıştırıcıya götürüyordu. Eski dünyada ayrılma −6 dBm'de başlar:

    güç    ulaşılabilirlik  en büyük bileşen  çok üyeli bileşen  yalnız düğüm
    −15         1,000            1,000                1              0,0
    −12         0,942            0,970                1              1,2
     −9         0,876            0,935                1              2,6
     −6         0,647            0,760                2              3,2

Sınıflar ρ ile eşitlenmez, çünkü ρ ölçülen etkidir. Eşitlenen, karıştırıcının
yaydığı ortalama güçtür; `surekli_darbeli` görev çevrimini `tepe_telafisi_db`
ile telafi eder. Tek istisna `taramali`dır: tepe gücü eşit tutar, ortalaması
konak sayısına bölünür (≈ −4,8 dB).

Sınıf başına ρ (−15 dBm taban, 30 tohum × 9 an; eski dünya):

    sınıf              açık   ort_dBm     ρ    boğulan  ayrılan
    surekli           1,000     −15,0  0,258     0,13     0/30
    surekli_darbeli   0,499     −15,0  0,169     0,21     1/30
    reaktif           0,000        −∞  0,000     0,00     0/30
    aldatici          0,978     −15,1  0,258     0,13     0/30
    taramali          0,325     −19,9  0,081     0,04     0/30

ρ trafiksiz bir kanal grafiğinde ölçülür ve her sınıfta aynı şeyi söylemez:
`reaktif` yalnız birileri iletirken yayar, ρ'su tanım gereği 0'dır;
`aldatici`nın asıl etkisi CSMA'dadır, kanal grafiğinde `surekli` ile aynıdır.

Darbeli sınıf 1/30 tohumda kısıtı çiğner, çünkü tepe gücü +3,01 dB daha
yüksektir. Ayrılma yalnız açık evrededir ve en çok 1,35 s sürer; en hızlı taban
protokolün rota geçersizleme süresinden (AODV 3 s, RFC 3561) kısa olduğu için
kabul edilir. Darbe süresi 3 s'yi aşarsa bu gerekçe geçersizdir.

Kâhin PDR'si karıştırma altında 0,998'den 0,959'a iner (3 tohum, çapraz
kontrol; `python kalibrasyon/pdr_tavani.py 4`): ağın yedekliliği bağ kaybının
çoğunu karşılar.

Örnek anları 15,6 s aralıklıdır; 15,6 mod 2,7 = 2,1 = 7 × 0,3 ve gcd(7, 9) = 1
olduğundan dokuz an darbe fazını düzgün örter.

`--dunya referans_2026` (K-183): ölçüt aynıdır. Dünya, güç ızgarası (EIRP,
`karistirici_taban_dbm`) ve ED susturması (`kahin.py`) değişir; `mesafe`
bölümünde güç kaynak bandında sabittir (`v2/14` §4), rejim karıştırıcının
merkezden uzaklığıyla seçilir. Tohumlar 8 işçili havuzda koşar.
"""

from __future__ import annotations

import statistics as ist
import sys
from multiprocessing import Pool
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
if str(KOK) not in sys.path:
    sys.path.insert(0, str(KOK))

from sim2.cekirdek.degismezler import dogrula  # noqa: E402
from sim2.kosum.kurulum import kurulum_yap  # noqa: E402
from sim2.yapilandirma.konfig import Konfig  # noqa: E402
from sim2.yapilandirma.senaryolar import (  # noqa: E402
    KARISTIRICI_GUCU_DBM, KARISTIRICI_SINIFLARI, TEHDIT_SENARYOLARI)
from sim2.kanal.tehdit import tehdit_tanimlari  # noqa: E402
from kalibrasyon.kahin import KanalGrafigi  # noqa: E402
from kalibrasyon import dunya_secimi as DS  # noqa: E402

ISCI = 8
# Büyük bölünme (K-186): ikinci bileşen en az bir müfreze (N/10 = 4 İHA).
# Seyrek referans ağında kenardan kopan 2-3 düğümlük grup bölünme sayılmaz.
# Eski sütun (`AYRILAN`) da basılır ama yönlü grafikte BFS kümelerinden
# sayıldığı için güvenilmezdir; büyük bölünme güçlü bağlı bileşenlerden okunur
# (`kahin.ozet`).
BUYUK_BOLUNME_ORANI = 0.10
# Referans güç ızgarası (EIRP, dBm), 100 mW - 50 W (`v2/14` §4): İHA taşıyıcılı
# 1-5 W (30-37), taşınabilir 10 W (40), araç 50 W (47).
GUCLER_REFERANS = (20.0, 25.0, 30.0, 33.0, 37.0, 40.0, 44.0, 47.0)
# Mesafe ızgarası: karıştırıcının alan merkezinden +x yönünde uzaklığı, alan
# kenarının yarısı cinsinden (0 merkez, 1 kenar, >1 alan dışı).
MESAFE_ORANLARI = (0.0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5)

TOHUMLAR = range(1000, 1030)          # ölçütün gerektirdiği 30 tohum

# Dokuz an, 15,6 s aralıkla: darbe fazını (2,7 s periyot) düzgün örter (modül
# başlığı).
ORNEK_ANLARI = tuple(200.0 + k * 15.6 for k in range(9))   # 200,0 - 324,8 s

# Sınıf listesi kaynağından türetilir.
SINIFLAR = tuple(s for s in KARISTIRICI_SINIFLARI if s != "yok")


def _graf_ozeti(senaryo: str, tohum: int, guc_dbm: float | None,
                t_s: float, aile: str | None = None,
                konum: tuple[float, float] | None = None
                ) -> dict[str, float]:
    ek: dict[str, object] = {}
    if guc_dbm is not None:
        # K-183: referansta taban güç (tepe telafisi korunur)
        ek["karistirici_taban_dbm" if DS.referans_mi()
           else "karistirici_guc_override_dbm"] = guc_dbm
    if aile is not None:
        ek["tehdit_senaryosu"] = aile
    if konum is not None:
        ek["karistirici_konum"] = konum
    kfg = DS.konfig(kol="rho", senaryo=senaryo, tohum=tohum, **ek)
    kur = kurulum_yap(kfg)
    g = KanalGrafigi(kur)
    return g.ozet(t_s)


def _tohum_olcusu(is_) -> tuple[list, list, list, bool, bool, float]:
    """Havuz işçisi: bir tohumun dokuz anı (K-183). Windows `spawn` için modül
    düzeyindedir; dünya seçimi ortamdan devralınır."""
    senaryo, tohum, guc_dbm, aile, konum, anlar = is_
    temiz = _graf_ozeti("statik-yok", tohum, None, anlar[0])
    rho, ulas, yalniz = [], [], []
    ayrildi = buyuk = False
    en_buyuk_min = 1.0
    for t in anlar:
        o = _graf_ozeti(senaryo, tohum, guc_dbm, t, aile, konum)
        en_buyuk_min = min(en_buyuk_min, o["gb_en_buyuk"])
        if o["gb_ikinci"] >= BUYUK_BOLUNME_ORANI:
            buyuk = True
        rho.append(1.0 - o["derece"] / temiz["derece"]
                   if temiz["derece"] else 0.0)
        ulas.append(o["ulasilabilirlik"])
        yalniz.append(o["yalniz_dugum"])
        # Birden fazla çok üyeli bileşen ayrılmadır; tek tek boğulmuş düğümler
        # değildir.
        if o["cok_uyeli_bilesen"] > 1.0:
            ayrildi = True
    return rho, ulas, yalniz, ayrildi, buyuk, en_buyuk_min


def _olc_tohumlar(senaryo: str, guc_dbm: float | None, aile: str | None,
                  konum: tuple[float, float] | None = None
                  ) -> dict[str, float]:
    """Tohumlar havuzda koşar, sonuçlar tohum sırasıyla toplanır."""
    isler = [(senaryo, tohum, guc_dbm, aile, konum, ORNEK_ANLARI)
             for tohum in TOHUMLAR]
    with Pool(ISCI) as havuz:
        sonuc = havuz.map(_tohum_olcusu, isler, chunksize=1)
    rho = [x for s in sonuc for x in s[0]]
    ulas = [x for s in sonuc for x in s[1]]
    yalniz = [x for s in sonuc for x in s[2]]
    return {"rho": ist.mean(rho), "ulasilabilirlik": ist.mean(ulas),
            "yalniz_dugum": ist.mean(yalniz),
            "ayrilan_tohum": float(sum(s[3] for s in sonuc)),
            # K-186: büyük bölünmeli tohum sayısı ve en kötü anın en büyük
            # bileşeni
            "buyuk_ayrilan_tohum": float(sum(s[4] for s in sonuc)),
            "en_buyuk_min": min(s[5] for s in sonuc)}


def olc(sinif: str, guc_dbm: float | None,
        konum: tuple[float, float] | None = None) -> dict[str, float]:
    """Bir sınıf ve güçte ρ, bağlantılılık ve bileşen yapısı."""
    return _olc_tohumlar(f"statik-{sinif}", guc_dbm, None, konum)


# K-259: kapsam duyarlılığı için tek bir ailenin ρ'su güç ızgarasında (statik
# kol, sürekli sınıf, 30 tohum × 9 an). Alan, düğüm sayısı ve ek kayıp
# `--alan`, `--dugum`, `--ek-kayip` ile, ızgara `--gucler a,b,c` ile verilir.
# Güç referans dünyada taban güçtür.
TARAMA_AILESI = "derin_sizma"


def aile_guc_taramasi(aile: str = TARAMA_AILESI, gucler=None) -> None:
    gucler = GUCLER_REFERANS if gucler is None else tuple(gucler)
    n = len(list(TOHUMLAR))
    print("=" * 78)
    print(f"AILE x GUC TARAMASI — {aile} · {DS.kapsam_ozeti()}")
    print("=" * 78)
    print(f"  {n} tohum x {len(ORNEK_ANLARI)} an · statik kol, surekli sinif")
    print(f"{'aile':>13} {'guc':>5} {'rho':>6} {'ulas':>6} {'AYRILAN':>8} "
          f"{'BUYUK':>6} {'enbuyuk_min':>11}")
    for guc in gucler:
        s = _olc_tohumlar("statik-surekli", guc, aile)
        print(f"{aile:>13} {guc:>5.1f} {s['rho']:>6.3f} "
              f"{s['ulasilabilirlik']:>6.3f} "
              f"{int(s['ayrilan_tohum']):>5}/{n} "
              f"{int(s['buyuk_ayrilan_tohum']):>3}/{n} "
              f"{s['en_buyuk_min']:>11.3f}", flush=True)


def tarama(sinif: str = "surekli", gucler=None) -> None:
    if gucler is None:
        gucler = (GUCLER_REFERANS if DS.referans_mi() else
                  (-30.0, -24.0, -18.0, -15.0, -12.0, -9.0, -6.0))
    print("=" * 78)
    print(f"RHO TARAMASI — sinif '{sinif}' · dunya {DS.secili()}")
    print("=" * 78)
    print(f"  OLCUT: {len(list(TOHUMLAR))} tohumun hicbirinde BIRDEN FAZLA "
          f"COK UYELI bilesen YOK")
    print("         (tek tek bogulmus dugumler SERBEST — olgunun kendisi)")
    print("         bu kisit altinda rho EN BUYUK")
    print(f"  ornek anlari (acilmadan SONRA): {ORNEK_ANLARI}\n")
    print(f"  {'guc_dBm':>9} {'rho':>7} {'ulas':>7} {'bogulan':>8} "
          f"{'AYRILAN tohum':>15} {'olcut':>8}")
    secilen = None
    for guc in gucler:
        s = olc(sinif, guc)
        gecti = s["ayrilan_tohum"] == 0.0
        if gecti:
            secilen = (guc, s["rho"])
        print(f"  {guc:>9.1f} {s['rho']:>7.3f} {s['ulasilabilirlik']:>7.3f} "
              f"{s['yalniz_dugum']:>8.2f} "
              f"{int(s['ayrilan_tohum']):>10}/{len(list(TOHUMLAR))} "
              f"{'GECER' if gecti else 'kalir':>8}")
    print()
    if secilen is None:
        print("  HICBIR GUC OLCUTU SAGLAMADI — tarama araligi zayif")
        print("     guclere dogru genisletilmeli.")
    else:
        guc, rho = secilen
        print(f"  SECILEN: {guc:.1f} dBm  ·  rho = {rho:.3f}")
        print("     Agin AYRILMADIGI EN GUCLU karistirici.")
        print("     Sayi ELLE KONMADI: sert kisit ile amacin kesistigi nokta.")


def _taban_dbm(sinif: str) -> float:
    """Rapor başlığının taban gücü, seçili dünyadan (K-186)."""
    if DS.referans_mi():
        return DS.konfig(kol="rho", senaryo=f"statik-{sinif}",
                         tohum=1000).karistirici_taban_dbm
    return KARISTIRICI_GUCU_DBM[sinif]


def _acik_orani(sinif: str) -> tuple[float, float]:
    """Sınıfın örnek anlarında açık kalma oranı ve yayılan ortalama güç. Açık
    oranı ~0 ise ρ o sınıfın şiddetini göstermez."""
    # Güç `senaryolar.KARISTIRICI_GUCU_DBM`den okunur; override darbeli sınıfta
    # tepe telafisini atlardı.
    kfg = DS.konfig(kol="rho", senaryo=f"statik-{sinif}", tohum=1000)
    kar = kurulum_yap(kfg).kanal.karistirici
    dogrula(kar is not None, f"'{sinif}' icin karistirici kurulmadi")
    # İnce ızgara: açık oranı örnek anlarından değil sürekli taramadan.
    izgara = [150.0 + k * 0.01 for k in range(20_000)]      # 150 → 350 s
    acik = sum(kar.acik_mi(t) for t in izgara) / len(izgara)
    import math
    ort_dbm = (kfg.karistirici_guc_dbm + 10.0 * math.log10(acik)
               if acik > 0.0 else float("-inf"))
    return acik, ort_dbm


def sinif_raporu() -> None:
    """Sınıf başına ρ'yu raporlar. Taban güç beş sınıfta da aynıdır
    (`senaryolar.KARISTIRICI_GUCU_DBM`); fark sınıf mekanizmasındandır."""
    print("=" * 78)
    taban = _taban_dbm("surekli")
    print(f"SINIF RAPORU — hepsi {taban:.1f} dBm TABAN gucunde "
          f"(senaryolar.KARISTIRICI_GUCU_DBM)")
    print("=" * 78)
    print("  rho bir SONUCTUR, hedef degil. Siniflar YAYILAN ORTALAMA")
    print("     GUC uzerinden esitlenir; etkiyi esitlemek dongusel olurdu.")
    print(f"  {len(list(TOHUMLAR))} tohum x {len(ORNEK_ANLARI)} an "
          f"(darbe fazi duzgun ortulu)\n")
    print(f"  {'sinif':>17} {'acik':>7} {'ort_dBm':>9} {'rho':>7} "
          f"{'ulas':>7} {'bogulan':>8} {'AYRILAN':>9} {'rho okunur mu':>15}")
    for sinif in SINIFLAR:
        acik, ort = _acik_orani(sinif)
        s = olc(sinif, None)
        if acik < 0.01:
            yorum = "HAYIR"
        elif sinif == "aldatici":
            yorum = "eksik"
        else:
            yorum = "evet"
        ort_yazi = "—∞" if ort == float("-inf") else f"{ort:>9.1f}"
        print(f"  {sinif:>17} {acik:>7.3f} {ort_yazi:>9} {s['rho']:>7.3f} "
              f"{s['ulasilabilirlik']:>7.3f} {s['yalniz_dugum']:>8.2f} "
              f"{int(s['ayrilan_tohum']):>6}/{len(list(TOHUMLAR))} "
              f"{yorum:>15}")
    print()
    print("  'reaktif' icin acik orani 0 BEKLENIR: trafiksiz probda")
    print("     patlayacagi bir iletim yoktur. Kusur degil, TANIM.")
    print("  'aldatici' icin rho eksiktir: zarari CSMA'yi mesgul etmek,")
    print("     ve o kanal grafiginde gorunmez.")


def _aile_gucu(aile: str) -> tuple[int, float]:
    """Ailenin üye sayısı ve toplam ortalama güç payı.

    `tehdit.py::_guc_payi` 1/(K × açık oranı) verdiği için toplam pay her
    ailede 1,0 olmalıdır; değilse aileler farklı şiddettedir.
    """
    kfg = DS.konfig(kol="rho", senaryo="statik-surekli", tohum=1000,
                    tehdit_senaryosu=aile)
    tanimlar = tehdit_tanimlari(kfg)
    if tanimlar is None:
        return 1, 1.0
    toplam = 0.0
    for t in tanimlar:
        y = t.yayin
        oran = (1.0 if y.duzen == "surekli"
                else y.acik_s / (y.acik_s + y.sessiz_s))
        toplam += t.guc_payi * oran
    return len(tanimlar), toplam


def olc_aile(aile: str, sinif: str = "surekli") -> dict[str, float]:
    """Bir ailede ρ, bağlantılılık ve bileşen yapısı.

    `olc` ile aynı gövde; yalnız karıştırıcı kümesinin biçimi değişir. Temiz
    referans grafiği aileden bağımsızdır, payda ortaktır.
    """
    return _olc_tohumlar(f"statik-{sinif}", None, aile)


def aile_raporu(sinif: str = "surekli") -> bool:
    """Tehdit ailelerini aynı kısıtta sınar; sonuç çıkış kodunu belirler.

    Ailelerde kısıt daha serttir: `cephe_hatti` sürekli yayar, çevrimli
    ailelerde açık evre 15 s'dir; ikisi de en hızlı tabanın rota geçersizleme
    süresinden (3 s) uzundur. Bu yüzden tek bir örnek anında görülen bölünme
    kısıtı çiğner. ρ yalnız `surekli` sınıfında temiz okunduğu için o
    kullanılır.
    """
    print("=" * 78)
    taban = _taban_dbm(sinif)
    print(f"AILE RAPORU — bes tehdit ailesi, hepsi {taban:.1f} dBm TABAN "
          f"toplam gucunde")
    print("=" * 78)
    print("  SERT KISIT: 30 tohumun hicbirinde BIRDEN FAZLA COK UYELI")
    print("     bilesen YOK. Ailelerde bolunme 3 s'den (RFC 3561) uzun")
    print("     surer, cunku acik evre 15 s ya da sureklidir.")
    print("  rho bir SONUCTUR, hedef degil: aileler YAYILAN ORTALAMA GUC")
    print("     uzerinden esitlenir. Asagidaki 'pay' sutunu bunu DOGRULAR.")
    print(f"  {len(list(TOHUMLAR))} tohum x {len(ORNEK_ANLARI)} an")
    print()
    print(f"  {'aile':>14} {'K':>3} {'toplam pay':>11} {'rho':>7} "
          f"{'ulas':>7} {'bogulan':>8} {'AYRILAN':>9} {'olcut':>8}")
    bozan = []
    for aile in TEHDIT_SENARYOLARI:
        k, pay = _aile_gucu(aile)
        s = olc_aile(aile, sinif)
        gecti = s["ayrilan_tohum"] == 0.0
        if not gecti:
            bozan.append(aile)
        print(f"  {aile:>14} {k:>3} {pay:>11.3f} {s['rho']:>7.3f} "
              f"{s['ulasilabilirlik']:>7.3f} {s['yalniz_dugum']:>8.2f} "
              f"{int(s['ayrilan_tohum']):>6}/{len(list(TOHUMLAR))} "
              f"{'GECER' if gecti else 'KALIR':>8}")
    print()
    print("  'toplam pay' her ailede 1,000 olmali — esitleme dogrulamasi.")
    if bozan:
        print(f"  SERT KISITI CIGNEYEN AILE(LER): {', '.join(bozan)}")
        print("     Bu bir BULGUDUR: o ailede ag boluniyor ve olculen sey")
        print("     yonlendirme degil bolunme olur. Karar ogrenciye gider.")
    else:
        print("  BES AILE DE SERT KISITI GECIYOR — calisma noktasi,")
        print("     tehdit kumesi eklendikten SONRA da gecerli.")
    return not bozan


# Çevrimli ailelerin periyodu 30 s'dir ve `ORNEK_ANLARI`nın yalnız 4'ü açık
# evreye düşer; bölünme yalnız açık evrede olabilir. Burada dokuz anın hepsi
# açıktır: üç çevrim × evre başı, ortası, sonu.
ACIK_EVRE_ANLARI = tuple(150.0 + 30.0 * m + u
                         for m in (2, 3, 4) for u in (1.0, 7.0, 13.0))
# Teşhis varyantının batıya kaydırılmış x'i (0,75 yerine).
TESHIS_X = 0.60
CEVRIMLI_AILELER = ("hedef_koruma", "derin_sizma")


def acik_evre_raporu() -> bool:
    """Çevrimli aileler, örneklem açık evreye kilitlenmiş. Ölçüt aynıdır;
    buradaki ρ açık evre ρ'sudur ve karma ızgaradaki değerle kıyaslanamaz
    (karma × 9/4 ≈ açık evre). Sonuç çıkış kodunu belirler."""
    global ORNEK_ANLARI
    print("=" * 78)
    print("CEVRIMLI AILELER — dokuz anin dokuzu da ACIK EVREDE")
    print("=" * 78)
    print(f"  anlar: {ACIK_EVRE_ANLARI}")
    print(f"  {'aile':>14} {'acik evre rho':>14} {'ulas':>7} {'bogulan':>8} "
          f"{'AYRILAN':>9} {'olcut':>8}")
    onceki = ORNEK_ANLARI
    ORNEK_ANLARI = ACIK_EVRE_ANLARI
    hepsi = True
    try:
        for aile in CEVRIMLI_AILELER:
            s = olc_aile(aile)
            gecti = s["ayrilan_tohum"] == 0.0
            hepsi &= gecti
            print(f"  {aile:>14} {s['rho']:>14.3f} {s['ulasilabilirlik']:>7.3f} "
                  f"{s['yalniz_dugum']:>8.2f} "
                  f"{int(s['ayrilan_tohum']):>6}/{len(list(TOHUMLAR))} "
                  f"{'GECER' if gecti else 'KALIR':>8}")
    finally:
        ORNEK_ANLARI = onceki
    return hepsi


def hedef_teshisi() -> None:
    """`hedef_koruma` ailesinin kısıtı neden çiğnediğini araştırır (K-127).

    Aile `tekli_merkez`den iki şeyde ayrılır: çevrim (açıkken toplam tepe güç
    tabanın iki katı) ve konum (iki üye x = 0,75'te). Sürekli yayında 0/30,
    çevrim kalıp x = 0,60 olunca 2/30 tohum çiğner; belirleyici olan tepe
    güçtür. Bölüm `sim2.kanal.kanal.tehdit_tanimlari`yı geçici olarak
    değiştirir ve `finally` ile geri alır.
    """
    import sim2.kanal.kanal as kanal_mod
    from sim2.kanal.karistirici import KaristiriciTanimi, Yayin, Yorunge

    def uretici(surekli: bool, x: float, ozgun):
        def yenisi(konfig):
            if konfig.tehdit_senaryosu != "hedef_koruma":
                return ozgun(konfig)
            if surekli:
                yayin, pay = Yayin(), 0.5
            else:
                yarim = 15.0
                yayin = Yayin(duzen="gorev_cevrimli", acik_s=yarim,
                              sessiz_s=yarim)
                pay = 1.0
            return tuple(KaristiriciTanimi(
                platform="sabit_yer",
                yorunge=Yorunge(baslangic=(x, (2 * i + 1) / 4)),
                yayin=yayin, guc_payi=pay) for i in range(2))
        return yenisi

    global ORNEK_ANLARI
    print("=" * 78)
    print("hedef_koruma TESHISI — sert kisiti ne cigniyordu?")
    print("=" * 78)
    print("  V0 KALDIRILAN TASARIMDIR (cevrim, x=0,75) ve burada YASIYOR:")
    print("     depodan silinen bir sayinin ureticisi de silinmis olurdu.")
    print("  Iki izgara: 'karma' = ORNEK_ANLARI (9 anin 4'u acik evrede),")
    print("              'acik'  = ACIK_EVRE_ANLARI (dokuzu da acik evrede).")
    print()
    print(f"  {'varyant':>34} {'izgara':>7} {'rho':>7} {'ulas':>7} "
          f"{'bogulan':>8} {'AYRILAN':>9}")
    ozgun = kanal_mod.tehdit_tanimlari
    onceki = ORNEK_ANLARI
    try:
        for etiket, surekli, x in (
                ("V0 KALDIRILAN (cevrim, x=0,75)", False, 0.75),
                ("V1 surekli yayin (tepe = taban)", True, 0.75),
                (f"V2 cevrim kalir, x={TESHIS_X:.2f}", False, TESHIS_X)):
            kanal_mod.tehdit_tanimlari = uretici(surekli, x, ozgun)
            for izgara, anlar in (("karma", onceki),
                                  ("acik", ACIK_EVRE_ANLARI)):
                ORNEK_ANLARI = anlar
                s = olc_aile("hedef_koruma")
                print(f"  {etiket:>34} {izgara:>7} {s['rho']:>7.3f} "
                      f"{s['ulasilabilirlik']:>7.3f} {s['yalniz_dugum']:>8.2f} "
                      f"{int(s['ayrilan_tohum']):>6}/{len(list(TOHUMLAR))}")
            print()
    finally:
        kanal_mod.tehdit_tanimlari = ozgun
        ORNEK_ANLARI = onceki
    print("  Surekli varyantta iki izgara AYNI sayiyi vermeli: hep acik")
    print("     olan bir karistiricida 'acik evre' diye ayri bir evre yoktur.")


def mesafe_taramasi(sinif: str = "surekli") -> None:
    """Güç kaynaktan, rejim mesafeden (`v2/14` §4, K-183).

    Güç seçili dünyanın taban gücünde sabittir (referansta 30 dBm); karıştırıcı
    alan merkezinden +x yönünde uzaklaşır. Ölçüt aynıdır: kısıtı sağlayan en
    yakın mesafe seçilir.
    """
    kfg = DS.konfig(kol="rho", senaryo=f"statik-{sinif}", tohum=1000)
    cx, cy = kfg.alan_en_m / 2.0, kfg.alan_boy_m / 2.0
    print("=" * 78)
    print(f"MESAFE TARAMASI — sinif '{sinif}' · {kfg.karistirici_guc_dbm:.1f} "
          f"dBm · dunya {DS.secili()} · alan {kfg.alan_en_m:.0f} m")
    print("=" * 78)
    print(f"  {'mesafe_m':>9} {'rho':>7} {'ulas':>7} {'bogulan':>8} "
          f"{'AYRILAN tohum':>15} {'olcut':>8}")
    secilen = None
    for oran in MESAFE_ORANLARI:
        d = oran * cx
        s = olc(sinif, None, (cx + d, cy))
        gecti = s["ayrilan_tohum"] == 0.0
        if gecti and secilen is None:
            secilen = (d, s["rho"])
        print(f"  {d:>9.0f} {s['rho']:>7.3f} {s['ulasilabilirlik']:>7.3f} "
              f"{s['yalniz_dugum']:>8.2f} "
              f"{int(s['ayrilan_tohum']):>10}/{len(list(TOHUMLAR))} "
              f"{'GECER' if gecti else 'kalir':>8}")
    print()
    if secilen is None:
        print("  HICBIR MESAFE OLCUTU SAGLAMADI — izgara uzaga genisletilmeli.")
    else:
        print(f"  SECILEN: merkezden {secilen[0]:.0f} m · rho = "
              f"{secilen[1]:.3f} — ayrilmanin olmadigi EN YAKIN konum.")


if __name__ == "__main__":
    DS.secimi_oku()                         # K-183
    # `tarama`, `sinif` ve `hedef_teshis` ölçümdür, `None` döner. `aile` ve
    # `acik_evre` kısıtı sınar ve çıkış kodunu belirler. `--gucler a,b,c`
    # yalnız `aile_tarama` bölümünün ızgarasıdır (K-259).
    _gucler = None
    if "--gucler" in sys.argv:
        _i = sys.argv.index("--gucler")
        _gucler = tuple(float(g) for g in sys.argv[_i + 1].split(",") if g)
        del sys.argv[_i:_i + 2]
    BOLUMLER = {"tarama": lambda: tarama("surekli"),
                "mesafe": lambda: mesafe_taramasi("surekli"),
                "sinif": sinif_raporu, "aile": aile_raporu,
                "acik_evre": acik_evre_raporu,
                "hedef_teshis": hedef_teshisi,
                "aile_tarama": lambda: aile_guc_taramasi(gucler=_gucler)}
    _verdiktler = [BOLUMLER[s]() for s in (sys.argv[1:] or ["sinif"])]
    _kapilar = [v for v in _verdiktler if isinstance(v, bool)]
    if _kapilar and not all(_kapilar):
        raise SystemExit("KAPI KALDI — yukarıdaki sert kısıt ihlali okunmalı")
