"""Olay kuyruğu: kesikli olay simülasyonunun çekirdeği.

Sabit zaman adımı yoktur. En erken olay çıkarılır, çalıştırılır, doğurduğu yeni
olaylar kuyruğa eklenir.

Kuyruk anahtarı `(zaman, sıra_no)` ikilisidir. `sıra_no` monoton artar, eşit
zamanlı olaylar eklenme sırasıyla koşar ve sonuç belirlenimci kalır. Yığın
elemanı bir demettir; olay nesnelerinin kendisi hiç karşılaştırılmaz.

`kostur()` parça parça çağrılabilir (ısınma, pencere, boşalma) ve tek çağrıyla
aynı sonucu verir. Sonda `simdi = bitis_s` atanır; kuyruk erken boşalsa da
bütün kollar aynı anda biter.
"""

from __future__ import annotations

import heapq
from typing import Any, Callable

from sim2.cekirdek.degismezler import dogrula

__all__ = ["GecmisZamanHatasi", "OlayKuyrugu"]


class GecmisZamanHatasi(RuntimeError):
    """Şimdiki zamandan önceye olay eklenmeye çalışıldı."""


class OlayKuyrugu:
    __slots__ = ("_yigin", "_sira", "simdi", "islenen_olay")

    def __init__(self) -> None:
        self._yigin: list[tuple[float, int, Callable[..., Any], tuple]] = []
        self._sira: int = 0
        self.simdi: float = 0.0
        self.islenen_olay: int = 0

    def ekle(self, zaman: float, geri_cagri: Callable[..., Any],
             *args: Any) -> None:
        """Verilen anda çalışacak bir olay ekler. Geçmişe olay eklemek hatadır.
        """
        if zaman < self.simdi:
            raise GecmisZamanHatasi(
                f"geçmişe olay eklenemez: t={zaman!r} < şimdi={self.simdi!r}")
        heapq.heappush(self._yigin, (zaman, self._sira, geri_cagri, args))
        self._sira += 1

    def gecikmeyle_ekle(self, gecikme: float, geri_cagri: Callable[..., Any],
                        *args: Any) -> None:
        """Şimdiden `gecikme` saniye sonrasına olay ekler."""
        if gecikme < 0.0:
            raise GecmisZamanHatasi(f"negatif gecikme: {gecikme!r}")
        self.ekle(self.simdi + gecikme, geri_cagri, *args)

    def kostur(self, bitis_s: float) -> None:
        """Kuyruğu `bitis_s` anına kadar işler. Daha sonraki olaylar kuyrukta
        kalır."""
        yigin = self._yigin
        while yigin and yigin[0][0] <= bitis_s:
            zaman, _sira, geri_cagri, args = heapq.heappop(yigin)
            # Değişmez: işlenen olayların zamanı azalmaz.
            dogrula(zaman >= self.simdi, "olay zamanı geriye gitti")
            self.simdi = zaman
            geri_cagri(*args)
            self.islenen_olay += 1
        self.simdi = bitis_s

    def bekleyen_olay_sayisi(self) -> int:
        return len(self._yigin)

    def bos_mu(self) -> bool:
        return not self._yigin
