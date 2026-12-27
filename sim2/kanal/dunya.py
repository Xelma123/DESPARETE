"""Dünyalar (`v2/15` A7, K-178).

`olcek_1_50`: ilk geliştirme dünyası (`Konfig` varsayılanları, K-101, K-102).
Verici gücü menzilden türetilir: menzil sınırında SNR = β.

`referans_2026`: `v2/14`teki 1:1 taktik sürü (K-169). Verici gücü girdidir
(EIRP 20 dBm); menzil ve eşikler PER modelinden türer:

    menzil_snr_db   = SNR(PER %10, 2 Mb/s veri) + 10 dB pay (`bag_butcesi.py`)
    nominal_bag_m   = ortalama SNR'ın menzil_snr_db olduğu mesafe (yerleşim
                      kuralları ve kayıp yeri bantları bunu kullanır)
    sinr_esigi_db β = SNR(PER %50) + 2σ gölgeleme payı (fiziksel kopma
                      sayımı ve kâhin bağ kümesi)

Türetim buradadır, çünkü PER kanal katmanındadır (`kanal.cerceve_per`) ve
`yapilandirma/` kanalı içe aktaramaz. `Yayilim` tutarlılığı ayrıca denetler.

Referans dünyada bütün gerçekçilik anahtarları açıktır (K-181): işlem kazancı,
güce dayalı taşıyıcı dinleme ve ED-CCA, ARF hız uyarlaması, yayılım gecikmesi,
karıştırıcı gerçekçiliği. Deneyler bu dünyada koşar; `Konfig` varsayılanları
eski regresyon vakaları için korunur.
"""

from __future__ import annotations

from dataclasses import fields

from sim2.cekirdek.degismezler import dogrula
from sim2.kanal.cerceve import cerceve_kur, kontrol_kapsulleme_bayt
from sim2.kanal.kanal import cerceve_per
from sim2.kanal.yayilim import Yayilim, lin_to_db
from sim2.yapilandirma.konfig import Konfig

__all__ = ["REFERANS_EIRP_DBM", "REFERANS_PAY_DB", "REFERANS_ALAN_M",
           "REFERANS_GOREV_YARICAPI_M", "REFERANS_TTL", "REFERANS_BEACON_BAYT",
           "referans_2026", "snr_esigi_db"]

REFERANS_EIRP_DBM = 20.0   # AB/TR 2,4 GHz EIRP sınırı (`v2/14` §1; G2, G7)
REFERANS_PAY_DB = 10.0     # nominal bağ: duyarlılığın 10 dB üstü
# Alan kenarı (K-185, K-188). Bağ 1 Mb/s'te 9-10 km'dir (serbest uzay, 50-300 m
# irtifa). 33 km, ağın kopmadığı en büyük sağlam alandır: 35 ve 37 km'de kopma
# görüldü (%0,5 ve %0,3), 33 km ve altında görülmedi.
REFERANS_ALAN_M = 33000.0
# Görev kolunun müfreze yarıçapı (K-188). Ortalama derece bağımsız kola eşit
# olacak biçimde ölçüldü: 16 km'de 8,10, bağımsız kolda 8,16.
REFERANS_GOREV_YARICAPI_M = 16000.0
# Toplam ortalama güç 40 dBm = 10 W, her tehdit ailesinde eşit (K-119, K-186).
# Birincil hücre `derin_sizma`dır (hareketli araç): ρ 0,16, büyük bölünme 2/30.
# 1-5 W'lık hava karıştırıcısı bile sürüyü her geometride böldüğü için
# (`arsiv/teshis/faz4_2026-09-26/b_aile_guc.txt`) `hava_eslik` keşifseldir.
REFERANS_KARISTIRICI_DBM = 40.0
# Veri paketinin TTL'i: IP'nin önerilen varsayılanı (RFC 1700, "IP TIME TO LIVE
# PARAMETER"; ns-3 `Ipv4L3Protocol::DefaultTtl`, `02` G17). Döngüdeki paket
# kanalı doldurduğu için OLSR bu değere duyarlıdır (K-214, K-215).
REFERANS_TTL = 64
# Kâhinin beacon'ı AODV'nin HELLO'suyla aynı boydadır (K-215): HELLO bir
# RREP'tir (RFC 3561 §6.9), RREP 20 B'tır (§5.2) ve kontrol çerçevesi gibi
# kapsüllenir (`KONTROL_KAPSULLEME`, `02` G15, G16). 20 sayısını bir test
# `protokoller/aodv_bicim.py::RREP`e bağlar.
REFERANS_BEACON_BAYT = 20 + kontrol_kapsulleme_bayt()

# Türetilen alanlar `ek` ile verilemez.
_TURETILEN = ("sinr_esigi_db", "menzil_snr_db", "nominal_bag_m")


def snr_esigi_db(per_fn, hedef: float) -> float:
    """PER = hedef olan SNR (dB). PER SNR'la azaldığı için ikiye bölmeyle
    bulunur."""
    alt, ust = -30.0, 40.0
    for _ in range(90):
        orta = 0.5 * (alt + ust)
        if per_fn(10.0 ** (orta / 10.0)) > hedef:
            alt = orta
        else:
            ust = orta
    return 0.5 * (alt + ust)


def referans_2026(**ek) -> Konfig:
    """`v2/14`teki 1:1 dünyayı kurar.

    `ek` öteki alanları (kol, senaryo, tohum, anahtarlar) verir; türetilen üç
    alan verilemez.
    """
    dogrula(not set(ek) & set(_TURETILEN),
            f"türetilen alanlar verilemez: {sorted(set(ek) & set(_TURETILEN))}")
    v = {f.name: f.default for f in fields(Konfig)}
    hiz_min, hiz_maks = 40.0 / 3.6, 120.0 / 3.6            # `v2/14` §3
    sigma_orani = v["gm_hiz_sigma_ms"] / (0.5 * (v["gm_hiz_min_ms"]
                                                 + v["gm_hiz_maks_ms"]))
    temel = dict(
        dunya="referans_2026", olcek=1.0, dugum_sayisi=40,
        alan_en_m=REFERANS_ALAN_M, alan_boy_m=REFERANS_ALAN_M,
        irtifa_min_m=50.0, irtifa_maks_m=300.0,
        gm_hiz_min_ms=hiz_min, gm_hiz_maks_ms=hiz_maks,
        gm_hiz_sigma_ms=sigma_orani * 0.5 * (hiz_min + hiz_maks),
        gorev_grup_yaricapi_m=REFERANS_GOREV_YARICAPI_M,
        gorev_jitter_hiz_ms=v["gorev_jitter_hiz_ms"] * v["olcek"],
        # Gölgeleme hücresi ölçekle birlikte büyütülür (50 m, 1:1'de 2,5 km;
        # K-188). Ölçeklenmezse gölgeleme 50 kat hızlı değişir ve rota ömrü
        # yapay olarak kısalır. Değerin kaynağı yoktur, dünya tanımıdır;
        # duyarlılığı ölçüldü (K-217, K-220).
        golgeleme_hucre_m=v["golgeleme_hucre_m"] * v["olcek"],
        frekans_hz=2.437e9, bant_genisligi_hz=22e6, gurultu_figuru_db=7.0,
        # Alan yeniden deneme sayısıdır (toplam deneme = sınır + 1,
        # `mac/dcf.py`). dot11ShortRetryLimit = 7 toplam deneme olduğu için
        # (ns-3 `FrameRetryLimit`, G12) burada 6 yazılır (K-223).
        islem_kazanci=True, rician_k_db=10.0, yeniden_deneme_siniri=6,
        tasiyici_dinleme="guc", hiz_uyarlamasi=True,          # K-181
        yayilim_gecikmesi=True, karistirici_gercekci=True,
        sonumleme_uretec="blok",                                # K-198
        cca_s=15e-6, verici_eirp_dbm=REFERANS_EIRP_DBM,
        alici_anten_kazanci_dbi=2.15,  # yarım dalga dipol (`v2/14` §1)
        karistirici_taban_dbm=REFERANS_KARISTIRICI_DBM,
        ttl_baslangic=REFERANS_TTL, beacon_bayt=REFERANS_BEACON_BAYT,  # K-215
    )
    temel.update(ek)
    # Geçici konfig yalnız gürültü, yol kaybı ve PER hesabı içindir.
    gecici = Konfig(**{**temel, "dunya": "olcek_1_50",
                       "verici_eirp_dbm": None, "menzil_snr_db": None})
    yayilim = Yayilim(gecici)
    cerceve = cerceve_kur(gecici, "veri")
    snr10 = snr_esigi_db(lambda s: cerceve_per(cerceve, s), 0.10)
    snr50 = snr_esigi_db(lambda s: cerceve_per(cerceve, s), 0.50)
    beta = snr50 + 2.0 * gecici.golgeleme_sigma_db
    menzil_snr = snr10 + REFERANS_PAY_DB
    kayip_hedef = (temel["verici_eirp_dbm"]
                   + temel["alici_anten_kazanci_dbi"]
                   - (lin_to_db(yayilim.gurultu_w * 1e3) + menzil_snr))
    alt, ust = 1.0, 1e6
    for _ in range(200):
        orta = 0.5 * (alt + ust)
        if yayilim.yol_kaybi_db(orta) < kayip_hedef:
            alt = orta
        else:
            ust = orta
    return Konfig(**{**temel, "sinr_esigi_db": beta,
                     "menzil_snr_db": menzil_snr,
                     "nominal_bag_m": 0.5 * (alt + ust)})
