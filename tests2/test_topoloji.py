"""`sim2/dunya/topoloji.py` testleri: çalışma noktası, hareketin uzay dağılımı
ve bağlantılılığın zaman serisi.

Mobilite iki kusura karşı ayrı testlerle korunur:

  1. Yansımada ortalama yön de aynalanmalıdır; yalnız anlık yön çevrilirse
     düğümler duvara yapışır (`test_mobilite_UZAY_DAGILIMINI_BOZMUYOR`).
  2. Ortalama pitch 0 olmalıdır; değilse düğümler kalıcı tırmanışa geçer
     (`test_ortalama_pitch_SIFIR_kalici_tirmanis_yok`).
"""

from __future__ import annotations

import math
import pathlib
import statistics as ist
import sys

import pytest

KOK = pathlib.Path(__file__).resolve().parent.parent
if str(KOK) not in sys.path:
    sys.path.insert(0, str(KOK))

from sim2.cekirdek.degismezler import DegismezHatasi  # noqa: E402
from sim2.cekirdek.rng import Akislar  # noqa: E402
from sim2.dunya.geometri import mesafe  # noqa: E402
from sim2.dunya.topoloji import Topoloji, topoloji_kur  # noqa: E402
from sim2.dunya.yerlesim import kutu_kur  # noqa: E402
from sim2.yapilandirma.konfig import Konfig  # noqa: E402


# Alan büyüklüğü konfigden okunur.
EN = Konfig(kol="t").alan_en_m


def _top(senaryo: str = "statik-yok", tohum: int = 1, **ek) -> Topoloji:
    return topoloji_kur(Konfig(kol="t", senaryo=senaryo, tohum=tohum, **ek),
                        Akislar(tohum))


# --- kutu: irtifa bandı hem yerleşimin hem kutunun sınırı ---

def test_kutu_dikey_siniri_IRTIFA_BANDI():
    k = Konfig(kol="t")
    kutu = kutu_kur(k)
    assert (kutu.taban_m, kutu.yukseklik_m) == (k.irtifa_min_m, k.irtifa_maks_m)


def test_hareket_boyunca_IRTIFA_BANDINDA_kaliniyor():
    """İrtifa hareket boyunca 20-120 m bandında kalır; tabansız kutuda düğümler
    dakikalar içinde 0 m'ye inerdi."""
    k = Konfig(kol="t", senaryo="bagimsiz-yok")
    top = _top("bagimsiz-yok", 3)
    for a in top.zaman_serisi(0.0, 350.0, 5.0):
        for p in a.konumlar:
            assert k.irtifa_min_m - 1e-9 <= p.z <= k.irtifa_maks_m + 1e-9
            assert 0.0 <= p.x <= k.alan_en_m and 0.0 <= p.y <= k.alan_boy_m


# --- zamana bağlılık ---

def test_statik_kolda_konum_DEGISMIYOR():
    top = _top("statik-yok", 5)
    ilk = top.anlik(0.0)
    for t in (10.0, 100.0, 350.0):
        assert top.anlik(t).konumlar == ilk.konumlar
    assert top.hareketli is False


def test_mobil_kolda_konum_DEGISIYOR():
    top = _top("bagimsiz-yok", 5)
    assert top.hareketli is True
    assert top.anlik(0.0).konumlar != top.anlik(50.0).konumlar


def test_ayni_tohum_BIREBIR_ayni_topoloji():
    for tohum in (1, 7, 42):
        a = _top("bagimsiz-yok", tohum).anlik(123.5)
        b = _top("bagimsiz-yok", tohum).anlik(123.5)
        assert a.konumlar == b.konumlar and a.komsular == b.komsular


def test_statik_kolda_BAG_OLAYI_YOK():
    seri = _top("statik-yok", 9).zaman_serisi(0.0, 100.0, 1.0)
    assert Topoloji.bag_olaylari(seri) == {"acilan": 0, "kapanan": 0}


def test_mobil_kolda_BAG_OLAYI_VAR():
    seri = _top("bagimsiz-yok", 9).zaman_serisi(0.0, 100.0, 1.0)
    olay = Topoloji.bag_olaylari(seri)
    assert olay["acilan"] > 0 and olay["kapanan"] > 0


# --- anlık: dondurulmuş ve tutarlı ---

def test_anlik_DONDURULMUS():
    import dataclasses
    a = _top().anlik(0.0)
    with pytest.raises(dataclasses.FrozenInstanceError):
        a.t_s = 1.0  # type: ignore[misc]


def test_komsuluk_SIMETRIK():
    a = _top("bagimsiz-yok", 11).anlik(77.0)
    for i, ks in enumerate(a.komsular):
        for j in ks:
            assert i in a.komsular[j], f"{i}–{j} bağı tek yönlü"


def test_bilesenler_TUM_dugumleri_ortuyor_ve_ORTUSMUYOR():
    a = _top("bagimsiz-yok", 13).anlik(200.0)
    uyeler = [d for b in a.bilesenler for d in b]
    assert sorted(uyeler) == list(range(40))
    assert a.en_buyuk_bilesen == len(a.bilesenler[0])
    assert a.bagli_mi == (len(a.bilesenler) == 1)


def test_bilesenler_BUYUKTEN_KUCUGE():
    a = _top("bagimsiz-yok", 13).anlik(200.0)
    boylar = [len(b) for b in a.bilesenler]
    assert boylar == sorted(boylar, reverse=True)


def test_gecersiz_ornekleme_reddediliyor():
    top = _top()
    with pytest.raises(DegismezHatasi):
        top.zaman_serisi(0.0, 10.0, 0.0)
    with pytest.raises(DegismezHatasi):
        top.zaman_serisi(10.0, 0.0, 1.0)
    with pytest.raises(DegismezHatasi):
        Topoloji.baglantililik_ozeti(())


# --- çalışma noktası ---

def test_KALIBRASYON_calisma_noktasi():
    """`Topoloji`nin komşuluk grafiği bir teşhistir, bağlantılılık modeli
    değildir.

    Grafik `nominal_bag_m` (280 m) yarıçaplı sert bir disktir ve veri yolunda
    kullanılmaz; kimin duyacağını girişim menzili, alınıp alınmadığını SINR
    belirler (K-096). Tek bir yarıçap gerçek bağ kümesini temsil etmez:
    gölgeleme (σ = 3 dB, α = 2) mesafede ±%41 demektir.

    Buradaki sayılar geometrinin sessizce değişmediğini denetler. Gerçek
    çalışma noktası `kalibrasyon/calisma_noktasi.py` ile ölçülür
    (kullanılabilir bağ grafiğinde derece 8,67, statik kolda 30 tohumda
    kopukluk %0).
    """
    dereceler, bagli = [], 0
    for tohum in range(1, 121):
        a = _top("statik-yok", tohum).anlik(0.0)
        dereceler.append(a.ortalama_derece)
        bagli += a.bagli_mi
    ort = ist.mean(dereceler)
    oran = bagli / 120

    # Teşhis grafiğinin analitik beklentisi n·π·r²/L² (kenar etkisi hariç);
    # konfigden türer.
    kfg = Konfig(kol="t")
    beklenen = ((kfg.dugum_sayisi - 1) * math.pi
                * kfg.nominal_bag_m ** 2
                / (kfg.alan_en_m * kfg.alan_boy_m))
    assert 0.60 * beklenen < ort < 1.05 * beklenen, (
        f"teşhis grafiğinin derecesi {ort:.3f}; kenar etkisiz analitik "
        f"beklenti {beklenen:.3f}. Sapma, yerleşimin düzgün olmadığını ya da "
        f"geometrinin kaydığını gösterir.")
    # 280 m'lik disk 1800 m'lik alanda bağlantılılık eşiğinin çok altındadır;
    # bağlı tohum çıkmaması beklenir.
    assert oran < 0.05, (
        f"teşhis grafiğinde bağlı tohum oranı {oran:.3f}. Beklenen ≈ 0: "
        f"derece {ort:.2f}, bağlantılılık eşiği ise ~2·ln(40) ≈ 7,4. "
        f"Bu oran yükselirse geometri ya da alan değişmiş demektir.")


def test_3B_gecisi_agi_SEYRELTIYOR():
    """Üçüncü boyut ağı seyreltir (irtifa bandının gerekçesi)."""
    def derece(irtifa_maks):
        return ist.mean(
            _top("statik-yok", t, irtifa_maks_m=irtifa_maks).anlik(0.0)
            .ortalama_derece for t in range(1, 61))
    # Eşik oransaldır; mutlak derece alana göre değişir.
    assert derece(300.0) < derece(120.0) * 0.90, (
        "300 m irtifa bandı ağı SEYRELTMELİ; seyrelmiyorsa çalışma "
        "noktasının gerekçesi düşer")


# --- mobilitenin uzay dağılımı ---

def test_mobilite_UZAY_DAGILIMINI_BOZMUYOR():
    """Mobilite düzgün dağılımı korumalıdır; korumazsa ölçülen şey karıştırma
    değil, mobilite modelinin etkisi olur.

    Dört büyüklük düzgün dağılımın analitik beklentisiyle karşılaştırılır (10
    tohum × 350 s, 5 s örnekleme):

        büyüklük                    ölçülen   düzgün dağılım
        kenardan ortalama uzaklık    166,6         166,7      (= L/6)
        zaman boyunca ort. derece      7,31          7,27      (t = 0)
        irtifa ortalaması             71,0          70,0
        irtifa std                    28,7          28,9
    """
    kenarlar, dereceler, irtifalar = [], [], []
    for tohum in range(1, 11):
        top = _top("bagimsiz-yok", tohum)
        seri = top.zaman_serisi(0.0, 350.0, 5.0)
        dereceler.append(Topoloji.baglantililik_ozeti(seri)["ortalama_derece"])
        for a in seri:
            for p in a.konumlar:
                kenarlar.append(min(p.x, EN - p.x, p.y, EN - p.y))
                irtifalar.append(p.z)

    kenar_ort = ist.mean(kenarlar)
    derece_ort = ist.mean(dereceler)
    irtifa_ort = ist.mean(irtifalar)
    irtifa_std = ist.pstdev(irtifalar)

    # Düzgün dağılımın analitik beklentileri.
    beklenen_kenar = EN / 6.0                           # L/6
    beklenen_irtifa = (20.0 + 120.0) / 2.0              # 70,0
    beklenen_irtifa_std = (120.0 - 20.0) / (12 ** 0.5)  # 28,87

    assert abs(kenar_ort - beklenen_kenar) < 25.0, (
        f"kenardan ortalama uzaklık {kenar_ort:.1f} m, düzgün dağılımda "
        f"{beklenen_kenar:.1f} m olmalı. Düğümler sınıra yapışıyor ya da "
        f"merkeze toplanıyor — mobilite modeli çalışma noktasını kaydırıyor.")
    # Hareketli kolun zaman ortalaması statik referanstan sapmamalıdır;
    # tolerans oransaldır (6,6/7,27 = 0,908 ve 8,2/7,27 = 1,128).
    statik_derece = ist.mean(
        _top("statik-yok", tohum).anlik(0.0).ortalama_derece
        for tohum in range(1, 11))
    assert 0.908 * statik_derece < derece_ort < 1.128 * statik_derece, (
        f"zaman boyunca ortalama derece {derece_ort:.2f}; statik referans "
        f"{statik_derece:.2f}. Sapma, düğümlerin bir bölgede yığıldığını "
        f"gösterir.")
    assert abs(irtifa_ort - beklenen_irtifa) < 10.0, (
        f"ortalama irtifa {irtifa_ort:.1f} m, band ortası "
        f"{beklenen_irtifa:.1f} m. İrtifa boyutu çöküyor.")
    assert irtifa_std > 0.7 * beklenen_irtifa_std, (
        f"irtifa std {irtifa_std:.1f}, düzgün dağılımda "
        f"{beklenen_irtifa_std:.1f}. Düğümler tek bir irtifada toplanıyor — "
        f"3B model tavana yapışmış bir 2B modele dönüşüyor.")


def test_ortalama_pitch_SIFIR_kalici_tirmanis_yok():
    """Ortalama pitch 0 olmazsa her düğüm kalıcı tırmanışa geçer. Tavansız
    bandda 350 s sonunda ortalama irtifa artışı sıfıra yakın kalmalıdır."""
    k = Konfig(kol="t")
    assert k.gm_pitch_ort_rad == 0.0, (
        "ortalama pitch sıfırdan farklı — v·sin(pitch) kadar KALICI düşey "
        "hız demektir; ölçüldü, t = 350 s'de irtifa tavana yapışıyordu")
    # Geniş bir bandda tavan/taban etkisi olmadan sürüklenme ölçülür.
    top = _top("bagimsiz-yok", 4, irtifa_min_m=0.0, irtifa_maks_m=5000.0)
    bas = ist.mean(p.z for p in top.anlik(0.0).konumlar)
    son = ist.mean(p.z for p in top.anlik(350.0).konumlar)
    assert abs(son - bas) < 150.0, (
        f"350 s'de ortalama irtifa {bas:.0f} → {son:.0f} m sürükleniyor; "
        f"sistematik bir tırmanış/alçalma var")


def test_yansimada_ORTALAMA_yon_de_aynalaniyor():
    """Yalnız anlık yön aynalansaydı düğüm duvara yapışırdı. Kutunun dış onda
    birlik kabuğunda geçirilen zaman payı o kabuğun hacim payını çok
    aşmamalıdır."""
    kabuk_hacim_payi = 1.0 - 0.8 ** 2      # x ve y'de %10'ar kabuk → 0,36
    icerde = disarda = 0
    for tohum in range(1, 8):
        for a in _top("bagimsiz-yok", tohum).zaman_serisi(0.0, 350.0, 5.0):
            for p in a.konumlar:
                if min(p.x, EN - p.x, p.y, EN - p.y) < 0.1 * EN:
                    disarda += 1
                else:
                    icerde += 1
    pay = disarda / (icerde + disarda)
    assert pay < kabuk_hacim_payi * 1.35, (
        f"zamanın %{100*pay:.1f}'i dış kabukta geçiyor; düzgün dağılımda "
        f"%{100*kabuk_hacim_payi:.1f}. Düğümler duvara yapışıyor.")


# --- bağlantılılık zaman serisi ---

def test_statik_kol_IKI_UCLU_mobil_kol_FASILALI():
    """Teşhis grafiğinin (280 m) zaman davranışı: statik kolda konumlar
    değişmez ve bağlantılılık 0 ya da 1'dir, hareketli kolda ara değerler
    görünür.

    Bağlantılılığın kendisi `kalibrasyon/calisma_noktasi.py`de, kullanılabilir
    bağ grafiğinde ölçülür:

        statik-yok    30 tohumun hiçbirinde ulaşılamaz çift yok
        bagimsiz-yok  10 tohumun 3'ü en az bir anda kopuyor; en kötü anda
                      çiftlerin %9,7'si ulaşılamaz

    U1 bu yüzden yalnız statik kolda koşar.
    """
    statik, mobil = [], []
    for tohum in range(1, 16):
        statik.append(Topoloji.baglantililik_ozeti(
            _top("statik-yok", tohum).zaman_serisi(0.0, 200.0, 5.0)
        )["tam_bagli_zaman_orani"])
        mobil.append(Topoloji.baglantililik_ozeti(
            _top("bagimsiz-yok", tohum).zaman_serisi(0.0, 200.0, 5.0)
        )["tam_bagli_zaman_orani"])

    assert all(o in (0.0, 1.0) for o in statik), (
        "statik kolda ara değer çıktı — konumlar değişmediğine göre "
        "bağlantılılık de değişemez")
    # Hareketli kolda grafik zamanla değişmelidir. Teşhis grafiğinde tam
    # bağlılık görülmeyebilir, bu yüzden bağ sayısına bakılır.
    seri = _top("bagimsiz-yok", 1).zaman_serisi(0.0, 200.0, 5.0)
    dereceler = {round(a.ortalama_derece, 6) for a in seri}
    assert len(dereceler) > 1, (
        "hareketli kolda topoloji hiç değişmiyor — mobilite ya kapalı ya "
        "da konumlar donmuş")
    durgun = {round(a.ortalama_derece, 6)
              for a in _top("statik-yok", 1).zaman_serisi(0.0, 200.0, 5.0)}
    assert len(durgun) == 1, (
        "statik kolda topoloji değişiyor — konumlar sabit olmalıydı")


def test_bag_olayi_sayimi_ORNEKLEME_ADIMINA_kaba_duyarli():
    """Adımdan kısa süren kopma sayımda görünmez, sayım adım küçüldükçe artar.

    Ölçülen (5 tohum): 2,0 s → 2570, 1,0 s → 2601, 0,5 s → 2619 kapanan. Artış
    %1,9'dur ve rapora adım da yazılır.
    """
    top = _top("bagimsiz-yok", 2)
    kaba = Topoloji.bag_olaylari(top.zaman_serisi(0.0, 200.0, 2.0))["kapanan"]
    ince = Topoloji.bag_olaylari(top.zaman_serisi(0.0, 200.0, 0.5))["kapanan"]
    assert ince >= kaba, "ince örnekleme daha AZ olay göremez"
    assert ince < kaba * 1.5, (
        f"sayım örnekleme adımına aşırı duyarlı ({kaba} → {ince}); "
        f"bu adımlarda raporlanan olay sayısı anlamsız olurdu")


# --- görev tabanlı kol ---

def test_uc_kol_da_kuruluyor_ve_AYRI_davraniyor():
    for senaryo, hareketli in (("statik-yok", False), ("bagimsiz-yok", True),
                               ("gorev-yok", True)):
        top = _top(senaryo, 3)
        assert top.hareketli is hareketli
        assert (top.anlik(0.0).konumlar != top.anlik(120.0).konumlar) is hareketli


def test_gorev_kolu_SEKTOR_tutuyor():
    """Her müfreze harekât alanının bir bölümünü tutar. Serbest dolaşan
    merkezler üst üste biner ve ortalama derece 10-17 arasında gezerdi (hedef
    7,45)."""
    top = _top("gorev-yok", 5)
    mob = top.mobilite
    grup_of = mob.grup_of
    kokenler = mob.sektor_kokeni
    # Her üye koşu boyunca kendi sektörünün yakınında kalmalıdır.
    k = Konfig(kol="t")
    sutun = math.ceil(math.sqrt(k.gorev_grup_sayisi))
    satir = math.ceil(k.gorev_grup_sayisi / sutun)
    sek_en, sek_boy = k.alan_en_m / sutun, k.alan_boy_m / satir
    tasma = []
    for a in top.zaman_serisi(0.0, 350.0, 10.0):
        for i, p in enumerate(a.konumlar):
            ox, oy = kokenler[grup_of[i]]
            dx = max(ox - p.x, p.x - (ox + sek_en), 0.0)
            dy = max(oy - p.y, p.y - (oy + sek_boy), 0.0)
            tasma.append(math.hypot(dx, dy))
    ort = ist.mean(tasma)
    assert ort < k.gorev_grup_yaricapi_m, (
        f"üyeler sektörlerinden ortalama {ort:.0f} m taşıyor "
        f"(grup yarıçapı {k.gorev_grup_yaricapi_m:.0f} m). Sektör yapısı "
        f"çözülmüşse kol, bağımsız kolun gürültülü bir kopyasıdır.")


def test_gorev_kolu_KOORDINELI_bagimsiz_koldan_yavas():
    """Görev kolunda komşular arası bağıl hız daha düşüktür: bağımsız 26,0 m/s,
    görev 16,6 m/s (0,66×). Oran 1'e yaklaşırsa kolun anlamı kalmaz."""
    def bagil_hiz_ortancasi(senaryo):
        h = []
        for tohum in (1, 2, 3):
            top = _top(senaryo, tohum)
            for t in (50.0, 150.0, 250.0):
                a, b = top.anlik(t), top.anlik(t + 0.5)
                for i in range(40):
                    for j in range(i + 1, 40):
                        if mesafe(a.konumlar[i], a.konumlar[j]) > 280.0:
                            continue
                        vx = ((b.konumlar[i].x - a.konumlar[i].x)
                              - (b.konumlar[j].x - a.konumlar[j].x)) / 0.5
                        vy = ((b.konumlar[i].y - a.konumlar[i].y)
                              - (b.konumlar[j].y - a.konumlar[j].y)) / 0.5
                        vz = ((b.konumlar[i].z - a.konumlar[i].z)
                              - (b.konumlar[j].z - a.konumlar[j].z)) / 0.5
                        h.append(math.sqrt(vx * vx + vy * vy + vz * vz))
        return ist.median(h)

    bagimsiz = bagil_hiz_ortancasi("bagimsiz-yok")
    gorev = bagil_hiz_ortancasi("gorev-yok")
    assert gorev < 0.85 * bagimsiz, (
        f"görev kolu koordineli DEĞİL: bağıl hız {gorev:.1f} ↔ bağımsız "
        f"{bagimsiz:.1f} m/s. Kol bağımsız kola dönmüş.")


def test_gorev_kolu_STATIK_kolun_kopyasi_DEGIL():
    """Rijit bir formasyon statik koldan farksız olurdu; bağ olayı sayısı bunu
    denetler."""
    # Ölçülen (7 tohum, 200 s): statik-yok 0,0, gorev-yok 11,1, bagimsiz-yok
    # 14,6 kapanan bağ. Eşik ölçülen 11,1'in yarısıdır. "görev < bağımsız"
    # sınanmaz, çünkü bağıl hız ve rota ömrü modelin ölçütü değil sonucudur.
    seri = _top("gorev-yok", 7).zaman_serisi(0.0, 200.0, 2.0)
    olay = Topoloji.bag_olaylari(seri)
    durgun = Topoloji.bag_olaylari(
        _top("statik-yok", 7).zaman_serisi(0.0, 200.0, 2.0))
    assert durgun["kapanan"] == 0, "statik kolda bağ olayı olmamalı"
    assert olay["kapanan"] >= 5, (
        f"görev kolunda yalnız {olay['kapanan']} bağ kopuyor — topoloji "
        f"neredeyse donmuş, kol statik kolun kopyası")


def test_gorev_kolu_KALIBRE_derece_bagimsiz_kolla_esit():
    """Kolları karşılaştırılabilir yapan yoğunluğun eşitliğidir; eşitlenmezse
    ölçülen fark koordinasyonun değil, ağın seyrekliğinin farkı olur.

    Yarıçap kullanılabilir bağ grafiğinde seçilir
    (`kalibrasyon/calisma_noktasi.py`, bölüm 4). Bu test teşhis grafiğinde
    koşar ve kalibrasyonun değişmediğini denetler; tolerans oransaldır, ±%11.
    """
    def zaman_ortalamasi(senaryo):
        return ist.mean(
            Topoloji.baglantililik_ozeti(
                _top(senaryo, t).zaman_serisi(0.0, 350.0, 5.0)
            )["ortalama_derece"] for t in range(1, 8))

    bagimsiz = zaman_ortalamasi("bagimsiz-yok")
    gorev = zaman_ortalamasi("gorev-yok")
    assert abs(gorev - bagimsiz) < 0.11 * bagimsiz, (
        f"derece eşitliği bozuldu: bağımsız {bagimsiz:.2f} ↔ görev "
        f"{gorev:.2f} (oran {gorev / bagimsiz:.3f}). Ölçülen fark "
        f"koordinasyonun değil yoğunluğun farkı olur.")


def test_gorev_kolu_belirlenimci_ve_KUTUDA():
    k = Konfig(kol="t")
    for tohum in (1, 9):
        a = _top("gorev-yok", tohum).anlik(211.5)
        b = _top("gorev-yok", tohum).anlik(211.5)
        assert a.konumlar == b.konumlar
    for a in _top("gorev-yok", 4).zaman_serisi(0.0, 350.0, 7.0):
        for p in a.konumlar:
            assert 0.0 <= p.x <= k.alan_en_m and 0.0 <= p.y <= k.alan_boy_m
            assert k.irtifa_min_m - 1e-9 <= p.z <= k.irtifa_maks_m + 1e-9


def test_bilinmeyen_mobilite_kolu_REDDEDILIYOR():
    from sim2.dunya.mobilite import mobilite_kur
    from sim2.dunya.geometri import Kutu, Nokta3
    with pytest.raises(ValueError):
        mobilite_kur(kol="ucan_hali", baslangic=[Nokta3(0, 0, 0)],
                     kutu=Kutu(100, 100, 100), akislar=Akislar(1),
                     kosu_bitis_s=1.0)
