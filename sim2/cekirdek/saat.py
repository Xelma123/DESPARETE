"""Saat: düğüm başına, senkron olmayan yerel saatler.

Her düğümün saati kurulumda çekilen bir ofset ve kristal sapmasıyla ayrışır:

    ofset ~ U(−0,5, +0,5) s      açılışta rastgele
    sapma ~ N(0, 20) ppm         kristal toleransı

Beacon'a zaman damgası koyan bir protokol, alıcıda bu ofseti ve sapmayı görür;
senkronizasyona ihtiyacı varsa onu kendisi kurmak zorundadır. 350 s'lik koşuda
20 ppm 7 ms eder, ayrışmanın büyük kısmı ofsetten gelir.

`YerelZaman` ayrı bir tiptir; küresel ve yerel zamanı karıştırmak tip
hatasıdır.

`Konfig.saat_senkron = True` ofseti ve sapmayı sıfırlar (ablasyon kolu).
"""

from __future__ import annotations

from typing import NewType

from sim2.cekirdek.degismezler import dogrula
from sim2.cekirdek.rng import Akislar

__all__ = ["YerelZaman", "Saatler"]

# Küresel zamandan ayrı bir tip.
YerelZaman = NewType("YerelZaman", float)


class Saatler:
    """Düğüm başına saat. Ofset ve sapma kurulumda çekilir, koşu boyunca
    değişmez.

    Koşu sırasında çekilseydi çekim sayısı protokole göre değişir ve kollar
    farklı saatler görürdü.
    """

    __slots__ = ("dugum_sayisi", "_ofset", "_sapma", "senkron")

    def __init__(self, *, dugum_sayisi: int, ofset_araligi_s: float,
                 sapma_ppm: float, senkron: bool, akislar: Akislar) -> None:
        """`Konfig` almaz: `cekirdek` katmanı `yapilandirma`yı içe aktaramaz,
        parametreleri `kosum/` katmanı verir."""
        dogrula(dugum_sayisi >= 1, "en az bir düğüm gerekli")
        dogrula(ofset_araligi_s >= 0.0, "saat ofset aralığı negatif olamaz")
        dogrula(sapma_ppm >= 0.0, "saat sapması negatif olamaz")
        self.dugum_sayisi = dugum_sayisi
        self.senkron = senkron
        n = dugum_sayisi
        if senkron:
            # Ablasyon: kusursuz senkron. Öteki kolların rastgeleliği kaymasın
            # diye akışlardan çekim yapılmaz.
            self._ofset = (0.0,) * n
            self._sapma = (0.0,) * n
        else:
            r_ofset = akislar["saat_ofset"]
            r_sapma = akislar["saat_sapma"]
            self._ofset = tuple(
                r_ofset.uniform(-ofset_araligi_s, ofset_araligi_s)
                for _ in range(n))
            # ppm'den orana
            self._sapma = tuple(
                r_sapma.gauss(0.0, sapma_ppm) * 1e-6 for _ in range(n))

    def ofset_s(self, dugum: int) -> float:
        """Açılış ofseti. Yalnız ölçüm içindir, protokol göremez."""
        return self._ofset[dugum]

    def sapma_ppm(self, dugum: int) -> float:
        """Kristal sapması (ppm). Yalnız ölçüm içindir."""
        return self._sapma[dugum] * 1e6

    def yerel(self, dugum: int, t_kuresel: float) -> YerelZaman:
        """Düğümün kendi saatinin gösterdiği an: `t + ofset + sapma · t`.

        Protokolün gördüğü tek zaman budur.
        """
        return YerelZaman(t_kuresel * (1.0 + self._sapma[dugum])
                          + self._ofset[dugum])

    def kuresel(self, dugum: int, t_yerel: float) -> float:
        """Yerel zamandan küresele. Yalnız ölçüm içindir: `gozlem/` yüzeyinde
        yoktur ve `olcum/` dışındaki modüller `Saatler`i içe aktarmaz (AST
        testi)."""
        return (t_yerel - self._ofset[dugum]) / (1.0 + self._sapma[dugum])

    def fark_s(self, a: int, b: int, t_kuresel: float) -> float:
        """İki düğümün saatleri arasındaki fark. Bir protokol `a`nın damgasını
        `b`nin saatiyle karşılaştırırsa bu kadar yanılır."""
        return float(self.yerel(a, t_kuresel)) - float(self.yerel(b, t_kuresel))

    def en_buyuk_fark_s(self, t_kuresel: float) -> float:
        """Ağdaki en büyük saat ayrışması; sonuç satırına yazılır."""
        degerler = [float(self.yerel(i, t_kuresel))
                    for i in range(self.dugum_sayisi)]
        return max(degerler) - min(degerler)
