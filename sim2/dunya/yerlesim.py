"""Başlangıç yerleşimi: düğümlerin hacme dağıtılması.

Yerleşim bağlı olsun diye yeniden çekilmez. Koşullama statik ve hareketli
kolların farklı yerleşim dağılımlarından örneklenmesine yol açardı. Statik
kolda kanal grafiği zaten tek parçadır: alan, kopukluğun sıfır kaldığı en büyük
alan olarak seçildi (referansta 33 km, K-188). Bölünme ana deney tohumlarında
ölçülür ve satırda bildirilir (`senaryolar.py`).

`yerlesim` (x, y) ve `irtifa` (z) ayrı akışlardan çekilir; irtifa bandını
değiştirmek yatay yerleşimi kaydırmaz.
"""

from __future__ import annotations

from typing import Sequence

from sim2.cekirdek.degismezler import dogrula
from sim2.cekirdek.rng import Akislar
from sim2.dunya.geometri import Kutu, Nokta3, mesafe
from sim2.yapilandirma.konfig import Konfig

__all__ = ["kutu_kur", "gecit_noktasi", "yerlesim_kur", "komsuluk_listesi",
           "bilesenler"]


def kutu_kur(konfig: Konfig) -> Kutu:
    """Operasyon hacmi, `Konfig` alanlarından kurulur.

    `yapilandirma` `dunya`yı içe aktaramadığı için dönüşüm buradadır. Kutunun
    dikey sınırı irtifa bandıdır.
    """
    return Kutu(konfig.alan_en_m, konfig.alan_boy_m,
                yukseklik_m=konfig.irtifa_maks_m,
                taban_m=konfig.irtifa_min_m)


def gecit_noktasi(konfig: Konfig) -> Nokta3 | None:
    """Yere toplamada geçidin sabit istasyonu; konfigden türetilir.

    `kenar` batı kenarının ortası, `merkez` alan merkezidir; irtifa bandın
    ortasıdır. Kenarda geçide giden yollar uzar (`v2/07` §06.2). Eşler arası
    desende geçit yoktur.
    """
    if konfig.trafik_deseni != "yere_toplama":
        return None
    x = 0.0 if konfig.gecit_konumu == "kenar" else konfig.alan_en_m / 2.0
    return Nokta3(x, konfig.alan_boy_m / 2.0,
                  (konfig.irtifa_min_m + konfig.irtifa_maks_m) / 2.0)


def yerlesim_kur(konfig: Konfig, akislar: Akislar) -> tuple[Nokta3, ...]:
    """Düğümleri hacme düzgün dağıtır; bağlantı için yeniden çekim yapılmaz."""
    yatay = akislar["yerlesim"]
    dikey = akislar["irtifa"]
    noktalar = tuple(
        Nokta3(yatay.uniform(0.0, konfig.alan_en_m),
               yatay.uniform(0.0, konfig.alan_boy_m),
               dikey.uniform(konfig.irtifa_min_m, konfig.irtifa_maks_m))
        for _ in range(konfig.dugum_sayisi))
    dogrula(len(noktalar) == konfig.dugum_sayisi, "yerleşim eksik düğüm üretti")
    return noktalar


# --- graf yardımcıları ---
# Geometrik graf üretirler (kâhin bilgisi). Yalnız ölçüm ve kalibrasyon
# kullanır; protokol komşularını `gozlem/` üzerinden görür.
def komsuluk_listesi(konumlar: Sequence[Nokta3], menzil_m: float
                     ) -> tuple[tuple[int, ...], ...]:
    n = len(konumlar)
    return tuple(
        tuple(j for j in range(n)
              if j != i and mesafe(konumlar[i], konumlar[j]) <= menzil_m)
        for i in range(n))


def bilesenler(komsular: Sequence[Sequence[int]]) -> tuple[tuple[int, ...], ...]:
    """Bağlı bileşenler, büyükten küçüğe."""
    n = len(komsular)
    gorulen = [False] * n
    cikti: list[tuple[int, ...]] = []
    for s in range(n):
        if gorulen[s]:
            continue
        yigin, uyeler = [s], []
        gorulen[s] = True
        while yigin:
            u = yigin.pop()
            uyeler.append(u)
            for v in komsular[u]:
                if not gorulen[v]:
                    gorulen[v] = True
                    yigin.append(v)
        cikti.append(tuple(sorted(uyeler)))
    cikti.sort(key=len, reverse=True)
    return tuple(cikti)
