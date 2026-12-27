"""3B geometri: konum, mesafe, yükseliş açısı, sınır kutusu.

İrtifa hem bağ geometrisini hem karıştırıcının etki alanını değiştirdiği için
model 3 boyutludur.

Anten deseni (yarım dalga dipol) yükseliş açısına bağlıdır. 1000×1000×120 m
hacimde, menzil içindeki çiftlerde ölçülen:

    yükseliş açısı : ortanca 11,1°   p95 40,6°
    dipol kaybı    : ortanca 0,24 dB  p95 3,27 dB

300 m irtifa bandında dipol kaybının p95'i 9,70 dB'dir.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

__all__ = ["Nokta3", "Kutu", "mesafe", "yatay_mesafe", "yukselis_acisi_rad"]


@dataclass(frozen=True, slots=True)
class Nokta3:
    x: float
    y: float
    z: float

    def __iter__(self):
        yield self.x
        yield self.y
        yield self.z


@dataclass(frozen=True, slots=True)
class Kutu:
    """Operasyon hacmi. Düğümler bunun dışına çıkamaz.

    Sınır kuralı yansımadır (`yansit`). Sarma fiziksel değildir, kelepçeleme
    düğümleri kenarda biriktirir, yeniden çekim yörüngenin sürekliliğini bozar.

    Yansıma tek başına yetmez: Gauss-Markov düğümü ortalama yönüne geri çeker,
    o yön duvarı gösterdikçe düğüm duvara yapışır. Kuralın ikinci yarısı
    `mobilite.py`dedir.

    `taban_m` irtifa bandının alt sınırıdır; düğüm koşu boyunca bandın içinde
    kalır.
    """
    en_m: float
    boy_m: float
    yukseklik_m: float
    taban_m: float = 0.0

    def icinde_mi(self, p: Nokta3) -> bool:
        return (0.0 <= p.x <= self.en_m
                and 0.0 <= p.y <= self.boy_m
                and self.taban_m <= p.z <= self.yukseklik_m)

    def ayna_ekseni(self, p: Nokta3) -> tuple[bool, bool, bool]:
        """`yansit`in hangi eksenlerde aynalayacağı: `(x, y, z)`.

        Yansıma Gauss-Markov'un ortalama yönünü de çevirmelidir (bkz.
        `mobilite.py`); ikisi de aynalama kuralını buradan alır.
        """
        return (p.x < 0.0 or p.x > self.en_m,
                p.y < 0.0 or p.y > self.boy_m,
                p.z < self.taban_m or p.z > self.yukseklik_m)

    @staticmethod
    def aci_aynala(azimut: float, x_ayna: bool, y_ayna: bool) -> float:
        """`yansit`in azimuta uyguladığı dönüşüm."""
        if x_ayna:
            azimut = math.pi - azimut
        if y_ayna:
            azimut = -azimut
        return (azimut + math.pi) % (2 * math.pi) - math.pi

    def yansit(self, p: Nokta3, azimut: float, pitch: float
               ) -> tuple[Nokta3, float, float]:
        """Kutudan taşan konumu içeri yansıtır ve yönü günceller.

        `(yeni_konum, yeni_azimut, yeni_pitch)` döndürür.
        """
        x, y, z = p.x, p.y, p.z
        if x < 0.0:
            x = -x
            azimut = math.pi - azimut
        elif x > self.en_m:
            x = 2.0 * self.en_m - x
            azimut = math.pi - azimut
        if y < 0.0:
            y = -y
            azimut = -azimut
        elif y > self.boy_m:
            y = 2.0 * self.boy_m - y
            azimut = -azimut
        if z < self.taban_m:
            z = 2.0 * self.taban_m - z
            pitch = -pitch
        elif z > self.yukseklik_m:
            z = 2.0 * self.yukseklik_m - z
            pitch = -pitch
        # Çok büyük bir adım iki kez taşarsa kutuya kelepçelenir.
        x = min(max(x, 0.0), self.en_m)
        y = min(max(y, 0.0), self.boy_m)
        z = min(max(z, self.taban_m), self.yukseklik_m)
        return Nokta3(x, y, z), (azimut + math.pi) % (2 * math.pi) - math.pi, pitch


def mesafe(a: Nokta3, b: Nokta3) -> float:
    """3B Öklid mesafesi; menzil ve yol kaybı bunu kullanır."""
    dx = a.x - b.x
    dy = a.y - b.y
    dz = a.z - b.z
    return math.sqrt(dx * dx + dy * dy + dz * dz)


def yatay_mesafe(a: Nokta3, b: Nokta3) -> float:
    return math.hypot(a.x - b.x, a.y - b.y)


def yukselis_acisi_rad(a: Nokta3, b: Nokta3) -> float:
    """`a`dan `b`ye bakış açısının yataya göre yükselişi, `[0, π/2]`.

    Dipol deseni yukarı ve aşağı bakışta simetrik olduğu için işaret taşımaz.
    """
    return math.atan2(abs(a.z - b.z), yatay_mesafe(a, b))
