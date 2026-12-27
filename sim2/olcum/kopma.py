"""Fiziksel kopma: `kopma_fiziksel` sayacı, algılama duyarlılığının paydası.

    algilama_duyarliligi = kopma_algilanan / kopma_fiziksel

Hiç beyan etmeyen protokolün kopma sayacı 0 çıkar; bu oran onu hiç kopma
yaşamayan protokolden ayırır.

Bir bağ, yavaş SINR'i (yol kaybı + anten deseni + gölgeleme) eşiğin altına
inince kopar. Hızlı sönümleme, girişim ve karıştırıcı dâhil değildir: hızlı
sönümleme saniyede yüzlerce kez eşiği geçer, darbeli karıştırıcının her
salınımı da kopma sayılırdı. Oran bu yüzden topoloji değişimini algılama
ölçüsüdür; karıştırmanın etkisi evre metrikleriyle ölçülür.

Izgara `olcum/evre.py::IZGARA_ADIMI_S` ile aynıdır (1 s, AODV
`HELLO_INTERVAL`). Izgaradan kısa süren kopma sayılmaz. Sayım koşu bittikten
sonra yapılır; ilk ızgara noktası durumu kurar, kopma saymaz (`[baş + ızgara,
bitiş)`). Statik kolda sonuç sıfırdır.

Yavaş SINR grafiği erişilebilir grafikten (kâhin grafiği) çok seyrektir, bu
yüzden ağ bölünmesi buradan okunmaz (`kalibrasyon/dugum_sayisi.py --bolunme`).
"""

from __future__ import annotations

from sim2.cekirdek.degismezler import dogrula
from sim2.olcum.evre import IZGARA_ADIMI_S

__all__ = ["fiziksel_kopma_say"]


def fiziksel_kopma_say(*, yayilim, topoloji, dugum_sayisi: int,
                       sinr_esigi_db: float, bas_s: float, bitis_s: float,
                       izgara_s: float = IZGARA_ADIMI_S) -> dict[str, int]:
    """Izgara üzerinde yavaş SINR'i eşiğin altına inen bağların geçiş sayısı.

    `yayilim` ve `topoloji` argüman olarak alınır, `olcum/` kanalı içe
    aktarmaz. Bağ simetrik olduğu için tek yön yeterlidir (`kanal/yayilim.py`).
    `{"kopma": …, "acilma": …, "izgara_noktasi": …}` döndürür; `acilma`
    sağlamadır.
    """
    dogrula(izgara_s > 0.0, "ızgara adımı pozitif olmalı")
    dogrula(bas_s < bitis_s, "ölçüm aralığı ters")

    kopma = acilma = 0
    onceki: set[tuple[int, int]] | None = None
    nokta = 0
    t = bas_s
    while t < bitis_s:
        konum = [topoloji.konum(i, t) for i in range(dugum_sayisi)]
        simdi: set[tuple[int, int]] = set()
        for i in range(dugum_sayisi):
            for j in range(i + 1, dugum_sayisi):
                if yayilim.yavas_sinr_db(i, j, konum[i],
                                         konum[j]) >= sinr_esigi_db:
                    simdi.add((i, j))
        if onceki is not None:
            kopma += len(onceki - simdi)
            acilma += len(simdi - onceki)
        onceki = simdi
        nokta += 1
        t += izgara_s
    return {"kopma": kopma, "acilma": acilma, "izgara_noktasi": nokta}
