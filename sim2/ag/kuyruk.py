from __future__ import annotations

from collections import deque

from sim2.ag.paket import Paket
from sim2.cekirdek.degismezler import dogrula

__all__ = ["Kuyruk"]


class Kuyruk:
    """Sonlu FIFO. Dolu kuyruğa gelen paket kabul edilmez (kuyruk sonu atma).

    Baştan atma gecikme dağılımını sıkıştırıp p95'i olduğundan iyi gösterir;
    RED ise bir tıkanıklık denetimi mekanizmasıdır. İkisi de bu yüzden
    kullanılmadı.
    """

    __slots__ = ("kapasite", "_sira")

    def __init__(self, kapasite: int) -> None:
        dogrula(kapasite > 0, "kuyruk kapasitesi sonlu ve pozitif olmalı")
        self.kapasite = kapasite
        self._sira: deque[Paket] = deque()

    def __len__(self) -> int:
        return len(self._sira)

    @property
    def dolu_mu(self) -> bool:
        return len(self._sira) >= self.kapasite

    @property
    def bos_mu(self) -> bool:
        return not self._sira

    def ekle(self, paket: Paket) -> bool:
        """Paketi kuyruğa alır. Kuyruk doluysa `False` döner; paketi çağıran
        düşürür ve deftere yazar."""
        if self.dolu_mu:
            return False
        self._sira.append(paket)
        return True

    def al(self) -> Paket:
        """Sıradaki paketi çıkarır. Boş kuyruktan almak değişmez ihlalidir."""
        dogrula(bool(self._sira), "boş kuyruktan paket alınamaz")
        return self._sira.popleft()

    def bak(self) -> Paket:
        """Sıradaki pakete çıkarmadan bakar (MAC iletime hazırlanırken)."""
        dogrula(bool(self._sira), "boş kuyrukta bakılacak paket yok")
        return self._sira[0]

    def tumu(self) -> tuple[Paket, ...]:
        """Koşu sonunda kuyrukta kalan paketler (korunum denklemi için)."""
        return tuple(self._sira)

    def bosalt(self) -> tuple[Paket, ...]:
        kalan = tuple(self._sira)
        self._sira.clear()
        return kalan
