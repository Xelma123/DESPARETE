"""Değişmezler: `assert` yerine geçen denetimler.

`python -O` altında `assert` satırları derlenmez. Buradaki `dogrula()` her
zaman çalışır. Sıcak yolda pahalı kalan denetimler silinmek yerine
`dogrula_ayrintili` ile yazılır; `AYRINTILI_DOGRULAMA` kapalıyken atlanırlar.
"""

from __future__ import annotations

import os
from typing import Any, Callable, NoReturn

__all__ = [
    "DegismezHatasi",
    "AYRINTILI_DOGRULAMA",
    "dogrula",
    "dogrula_ayrintili",
    "asla",
]


class DegismezHatasi(RuntimeError):
    """Bir değişmez kırıldı; koşu geçersizdir."""


# Pahalı denetimler yalnız bu açıkken koşar. Varsayılan açık.
AYRINTILI_DOGRULAMA: bool = os.environ.get("SIM2_AYRINTILI", "1") != "0"


def dogrula(kosul: Any, mesaj: str) -> None:
    """Değişmezi denetler, kırıksa `DegismezHatasi` fırlatır.

    `mesaj` sabit dizgi olmalıdır; f-string her çağrıda kurulur ve sıcak yolu
    yavaşlatır. Değişken içeren mesaj için `asla()` kullanılır.
    """
    if not kosul:
        raise DegismezHatasi(mesaj)


def dogrula_ayrintili(kosul_uretici: Callable[[], Any], mesaj: str) -> None:
    """Pahalı değişmez; yalnız `AYRINTILI_DOGRULAMA` açıkken koşar.

    Koşul fonksiyon olarak alınır, kapalıyken hiç hesaplanmaz.
    """
    if AYRINTILI_DOGRULAMA and not kosul_uretici():
        raise DegismezHatasi(mesaj)


def asla(mesaj: str) -> NoReturn:
    """Ulaşılmaması gereken dal; ulaşıldıysa değişmez kırılmıştır."""
    raise DegismezHatasi(f"ulaşılamaz dal: {mesaj}")
