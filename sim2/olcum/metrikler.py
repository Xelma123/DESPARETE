"""Metrikler: gecikme yüzdelikleri, IPDV, Δ, PDR ve evre metrikleri.

`psr`, `nrl_*`, `cor`, `algilama_duyarliligi` ve pencere ikizleri
`cekirdek/sayaclar.py`nin `Turev` kayıtlarından gelir ve burada yeniden
hesaplanmaz. Burada yalnız ham liste gerektiren metrikler hesaplanır.

`analiz/` simülatörü içe aktaramadığı için yüzdelikleri kendisi hesaplar;
sonuçları satırdaki ham listeyle karşılaştırarak denetler.

Örneklem boşsa metrik `None`dur.
"""

from __future__ import annotations

import math
import statistics as ist
from typing import Mapping, Sequence

from sim2.cekirdek.degismezler import dogrula
from sim2.olcum.evre import evre_sozlugu
from sim2.olcum.paket_defteri import PaketDefteri
from sim2.olcum.rota_olaylari import RotaDefteri

__all__ = ["YUZDELIKLER", "yuzdelik", "ozet_istatistik", "metrik_sozlugu"]

# Sonuç şemasındaki yüzdelikler. Liste kapalıdır; eklemek şemayı değiştirir.
YUZDELIKLER: tuple[int, ...] = (50, 95, 99)


def yuzdelik(ornekler: Sequence[float], p: int) -> float | None:
    """`p`. yüzdelik, doğrusal aradeğerlemeli. Boş örneklemde `None`.

        sirali = sorted(ornekler)
        k      = (n − 1) · p/100
        sonuc  = sirali[⌊k⌋] + (k − ⌊k⌋) · (sirali[⌈k⌉] − sirali[⌊k⌋])

    `analiz/`in ikinci gerçeklemesi de bu tanımı kullanır.
    """
    dogrula(0 <= p <= 100, "yüzdelik [0, 100] aralığında olmalı")
    if not ornekler:
        return None
    sirali = sorted(ornekler)
    if len(sirali) == 1:
        return sirali[0]
    k = (len(sirali) - 1) * (p / 100.0)
    alt = math.floor(k)
    ust = math.ceil(k)
    if alt == ust:
        return sirali[alt]
    return sirali[alt] + (k - alt) * (sirali[ust] - sirali[alt])


def ozet_istatistik(ornekler: Sequence[float], onek: str
                    ) -> dict[str, float | None]:
    """Ortalama ve istenen yüzdelikler. Boş örneklemde hepsi `None`."""
    if not ornekler:
        return {f"{onek}_ort_s": None,
                **{f"{onek}_p{p}_s": None for p in YUZDELIKLER}}
    return {f"{onek}_ort_s": ist.mean(ornekler),
            **{f"{onek}_p{p}_s": yuzdelik(ornekler, p) for p in YUZDELIKLER}}


def metrik_sozlugu(sayaclar: dict[str, float | None],
                   paket_defteri: PaketDefteri,
                   rota_defteri: RotaDefteri,
                   acilma_s: float | None = None,
                   akis_siniflari: Mapping[int, str] | None = None,
                   enerji_j: Sequence[float] | None = None,
                   cizelge: tuple[float, float] | None = None
                   ) -> dict[str, object]:
    """Sonuç satırının `metrikler` bölümü.

    `sayaclar` olduğu gibi geçer, ham liste gerektiren metrikler eklenir.
    `acilma_s` karıştırıcının açılma anıdır; verilirse evre metrikleri (şok,
    toparlanma, tespit) eklenir, verilmezse bu alanlar hiç yer almaz.
    `akis_siniflari` (K-171) verilirse sınıf başına `pdr_<sınıf>` ve pencere
    ikizi eklenir.
    """
    cikti: dict[str, object] = dict(sayaclar)

    # PDR, kohort doğuma göre: pay ve payda pencerede doğan paketlerden gelir.
    # Pencere kapandıktan sonra teslim edilen paket de teslim sayılır.
    cikti["pdr"] = (paket_defteri.teslim / paket_defteri.uretilen
                    if paket_defteri.uretilen else None)
    cikti["pdr_pencere"] = (
        paket_defteri.pencerede_teslim / paket_defteri.pencerede_uretilen
        if paket_defteri.pencerede_uretilen else None)
    # Görev teslim oranı (K-182): payda planlanan taleptir. Birincil metrik
    # PDR'nin kohortu, doğumda iki ucu yaşayan paketlerdir; bu ikincil oran
    # düğüm kaybının bedelini de içerir. Kayıp yokken ikisi eşittir.
    for yalniz_pencere, sonek in ((False, ""), (True, "_pencere")):
        plan = paket_defteri.planlanan(yalniz_pencere)
        teslim = (paket_defteri.pencerede_teslim if yalniz_pencere
                  else paket_defteri.teslim)
        cikti[f"gorev_teslim_orani{sonek}"] = teslim / plan if plan else None
    # sınıf başına PDR (K-171)
    if akis_siniflari is not None:
        for yalniz_pencere, sonek in ((False, ""), (True, "_pencere")):
            sayim = paket_defteri.sinif_sayimi(akis_siniflari, yalniz_pencere)
            for sinif in sorted(sayim):
                uretilen, teslim = sayim[sinif]
                cikti[f"pdr_{sinif}{sonek}"] = (teslim / uretilen
                                                if uretilen else None)

    # enerji: ağ toplamı ve düğüm başına dağılım (K-180)
    if enerji_j is not None:
        cikti["enerji_toplam_j"] = math.fsum(enerji_j)
        cikti["enerji_dugum_p50_j"] = yuzdelik(enerji_j, 50)
        cikti["enerji_dugum_p95_j"] = yuzdelik(enerji_j, 95)
        cikti["enerji_dugum_maks_j"] = max(enerji_j) if enerji_j else None

    # gecikme ve IPDV: tam koşu ve pencere ikizi
    for yalniz_pencere, sonek in ((False, ""), (True, "_pencere")):
        gecikme = paket_defteri.gecikmeler(yalniz_pencere)
        for ad, deger in ozet_istatistik(gecikme, "gecikme").items():
            cikti[ad + sonek] = deger
        ipdv = paket_defteri.ipdv(yalniz_pencere)
        cikti[f"ipdv_ort_s{sonek}"] = ist.mean(ipdv) if ipdv else None
        cikti[f"ipdv_p95_s{sonek}"] = yuzdelik(ipdv, 95)
        cikti[f"teslim_sayisi{sonek}"] = (paket_defteri.pencerede_teslim
                                          if yalniz_pencere
                                          else paket_defteri.teslim)

    # rota olayları: Δ, COR, duyarlılık
    delta = rota_defteri.delta_ler()
    # Protokol hiç beyan etmiyorsa Δ `None`dur.
    for ad, deger in ozet_istatistik(delta, "rota_kurtarma_delta").items():
        cikti[ad] = deger
    cikti["kopma_algilanan_olcum"] = rota_defteri.kopma_algilanan
    cikti["kopma_rota_gecersiz_olcum"] = rota_defteri.kopma_rota_gecersiz
    cikti["kopma_fiziksel_olcum"] = rota_defteri.kopma_fiziksel().rapora()
    cikti["rota_kurtarildi_olcum"] = rota_defteri.rota_kurtarildi
    cikti["rota_etkilendi_olcum"] = rota_defteri.rota_etkilendi
    cikti["kapanmamis_kopma"] = rota_defteri.kapanmamis_kopma()
    cikti["algilama_duyarliligi_olcum"] = rota_defteri.algilama_duyarliligi()
    cikti["cor_olcum"] = rota_defteri.cor()
    # Hiç beyan etmeyen kol işaretlenir.
    cikti["beyan_etmiyor"] = rota_defteri.beyan_etmiyor

    # Evre metrikleri. Sınırlar ölçüm penceresinden ve açılma anından türer;
    # gecikme p99 bulanıklık oranı (G4) için geçer.
    bas_s, bitis_s = (paket_defteri.pencere_bas_s,
                      paket_defteri.pencere_bitis_s)
    if acilma_s is None:
        pass
    elif bas_s <= acilma_s < bitis_s:
        cikti.update(evre_sozlugu(
            paket_defteri, rota_defteri, bas_s=bas_s, acilma_s=acilma_s,
            bitis_s=bitis_s,
            gecikme_p99_s=cikti.get("gecikme_p99_s_pencere"),
            cizelge=cizelge, akis_siniflari=akis_siniflari))
    else:
        # Açılma anı pencerenin dışındaysa evreler tanımsızdır; sebep satıra
        # yazılır.
        cikti["evre_metrikleri_yok"] = (
            f"acilma ani {acilma_s} olcum penceresinin "
            f"[{bas_s}; {bitis_s}) disinda")
    return cikti
