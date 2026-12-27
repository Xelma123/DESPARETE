"""Kâhin sarmalayıcı: simülatörün bildiği ama protokolün görmemesi gereken
değerler.

`Kahin[T]` sarılı değeri yalnız `.rapora()` ile verir ve `olcum.kahin`
protokollerin içe aktarabileceği modüller arasında değildir (AST testi).
`__repr__` değeri göstermez. Amaç kazara kullanımı önlemektir, güvenlik
mekanizması değildir.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Generic, TypeVar

__all__ = ["Kahin", "kahin"]

T = TypeVar("T")


@dataclass(frozen=True, slots=True)
class Kahin(Generic[T]):
    """Simülatörün bildiği ama protokolün bilmemesi gereken bir değer."""

    _deger: T

    def rapora(self) -> T:
        """Değeri verir; yalnız `olcum/` ve rapor kullanır."""
        return self._deger

    def __repr__(self) -> str:          # değeri göstermez
        return f"Kahin<{type(self._deger).__name__}>"

    def __str__(self) -> str:
        return self.__repr__()


def kahin(deger: T) -> Kahin[T]:
    """Kısa kurucu."""
    return Kahin(deger)
