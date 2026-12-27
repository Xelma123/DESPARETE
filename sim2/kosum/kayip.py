"""Düğüm kaybı (`v2/15` C1, K-180).

Vurulan ya da arızalanan İHA'nın telsizi kapanır. Kuyruğundaki, rota
tamponundaki ve uçuştaki (el değiştirmemiş) veri paketleri `dugum_kaybi` ile
düşer. Onay beklerken ölürse deneme `mac_kayip_askida` sayılır.

Protokole haber verilmez; komşuları onun sessizliğinden anlar. Ölen düğümün
zamanlayıcıları çalışabilir ama ürettiği hiçbir şey havaya çıkmaz.

Ölüm, düğümün son çerçevesinin en uzak alıcıya varışına ertelenir (en çok bir
çerçeve süresi + `maks_gecikme_s`, ~12 ms). Yoksa alıcı çerçeveyi çözer ve
paketi, defterde zaten düşmüş sayılan bir göndericiden devralırdı
(`arsiv/teshis/c_senaryo_eksenleri_2026-09-26/yayin_ortasinda_olum.py`). Yarıda
kesilen çerçeve modellenmez.

Kâhin grafiği ve fiziksel kopma sayımı ölü düğümün bağlarını geometriden
okumaya devam eder.
"""

from __future__ import annotations

from sim2.cekirdek.degismezler import dogrula
from sim2.cekirdek.rng import hash_cekimi

__all__ = ["olum_anlari", "dugum_oldur"]


def olum_anlari(konfig) -> tuple[float | None, ...]:
    """Düğüm başına ölüm anı (`None` = ölmez).

    Ölecek düğümler ve anları hash'ten çekilir; protokolden bağımsızdır. Geçit
    ölmez.
    """
    n = konfig.dugum_sayisi
    if konfig.kayip_dugum_sayisi == 0:
        return (None,) * n
    adaylar = [i for i in range(n) if i != konfig.gecit]
    dogrula(konfig.kayip_dugum_sayisi <= len(adaylar),
            "ölecek düğüm sayısı aday sayısını aşıyor")
    sira = sorted(adaylar, key=lambda i: hash_cekimi(
        "kanal_karar", konfig.tohum, "kayip", i))
    secilen = set(sira[:konfig.kayip_dugum_sayisi])
    bas, bitis = konfig.kayip_bas_s, konfig.kayip_bitis_s
    return tuple(
        (bas + (bitis - bas) * hash_cekimi("kanal_karar", konfig.tohum,
                                           "kayip_an", i))
        if i in secilen else None for i in range(n))


def dugum_oldur(kosu, n: int) -> None:
    d = kosu.dugumler[n]
    t = kosu.olaylar.simdi
    son = d.son_gonderim_bitis_s + kosu.kur.maks_gecikme_s
    if d.alici.gonderiyor or t < son:
        # Aynı andaki alım olayları önce işlensin diye yeniden sıraya girer; o
        # anda gönderim bitmiştir ve ölüm gerçekleşir.
        kosu.olaylar.ekle(max(t, son), dugum_oldur, kosu, n)
        return
    d.mesgul_guncelle(t)
    d.olu = True
    d.olum_s = t
    kosu.kur.paket_defteri.olu_dugumler.add(n)      # K-182
    d.yeni_surum()                      # bekleyen DCF olayları bayatlar
    if d.onay_bekleniyor:
        kosu.kur.sayaclar.artir("mac_kayip_askida")
        d.onay_bekle(False)
    if d.ucustaki is not None:
        if not d.devredildi:
            d.dus("dugum_kaybi", nereden="ucus")
        d.ucustan_indir()
    while not d.kuyruk.bos_mu:
        d.kuyruk.al()
        d.dus("dugum_kaybi", nereden="kuyruk")
    while d.bekleyenler:
        d.bekleyenler.popleft()
        d.dus("dugum_kaybi", nereden="kuyruk")
    d._tampon_son_tarih.clear()
    d._kopya_sonraki.clear()                            # D-23, K-231
    d.alici.kapat(t)
