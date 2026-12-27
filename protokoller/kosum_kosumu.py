"""Simülatörün olay döngüsünü sınamak için iki basit protokol.

Paketin aktığını, defterin tuttuğunu ve düşme sebeplerinin çalıştığını görmek
için kullanılırlar. Taban protokol değildirler, sonuç tablosuna girmezler.
İkisi de yalnız `Gozlem`i görür: beacon'dan gelen komşu tablosu, kendi kuyruğu
ve kendi saati.
"""

from __future__ import annotations

from sim2.gozlem.karar import Karar
from sim2.gozlem.pencere import Gozlem

__all__ = ["DogrudanKomsu", "EnYakinKimlik"]


class DogrudanKomsu:
    """Hedef doğrudan komşuysa gönderir, değilse `hedef_yok`.

    Tek atlamalı teslimi, kuyruk taşmasını ve `hedef_yok` dalını sınar.
    """

    ad = "dogrudan_komsu"
    __slots__ = ()

    def sonraki_atlama(self, gozlem: Gozlem) -> Karar:
        if gozlem.paket is None:
            return Karar()
        hedef = gozlem.paket.hedef
        for komsu in gozlem.komsular:
            if komsu.dugum == hedef:
                return Karar(sonraki=hedef)
        return Karar()

    def beacon_yuku(self, gozlem: Gozlem) -> dict:
        return {}

    def beacon_alindi(self, gozlem: Gozlem, komsu: int,
                      yuk: tuple[tuple[str, object], ...]) -> None:
        return None

    def teshis(self, dugum: int) -> dict:
        return {}


class EnYakinKimlik:
    """Hedef komşu değilse kimliği hedefe en yakın komşuya iletir.

    Düğüm numaralarının uzayda anlamı olmadığı için yol seçimi rastgeleye
    yakındır ve döngü üretir. TTL ölümü, tekrar bastırma ve `aktarilan_paket`
    dalları böyle sınanır.
    """

    ad = "en_yakin_kimlik"
    __slots__ = ()

    def sonraki_atlama(self, gozlem: Gozlem) -> Karar:
        if gozlem.paket is None or not gozlem.komsular:
            return Karar()
        hedef = gozlem.paket.hedef
        adaylar = [k.dugum for k in gozlem.komsular]
        if hedef in adaylar:
            return Karar(sonraki=hedef)
        return Karar(sonraki=min(adaylar, key=lambda n: (abs(n - hedef), n)))

    def beacon_yuku(self, gozlem: Gozlem) -> dict:
        return {}

    def beacon_alindi(self, gozlem: Gozlem, komsu: int,
                      yuk: tuple[tuple[str, object], ...]) -> None:
        return None

    def teshis(self, dugum: int) -> dict:
        return {}
