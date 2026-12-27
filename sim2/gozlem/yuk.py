"""Yük muhasebesi: protokolün beacon'a koyduğu bilginin bayt bedeli.

`yuk_bayt` bir tarife uygular: bool 1, float 4, int büyüklüğüne göre.
`_tasinan_bilgi_bayt` tarifeyi kullanmaz; `yuku_dondur`un ürettiği demeti okur
ve her değerin genişliğini `to_bytes` ve `struct` ile ölçer. `yuk_bayt` kendi
sonucunu bu ölçüme karşı denetler.

`yuku_dondur` float değerleri tek duyarlığa (4 bayt) kırpar, böylece pencereye
ulaşan değer ödenen bedelle aynı genişliktedir.

Alan adlarının kendisi faturalanır. Gerçek bir uygulama 1 baytlık kimlik
tablosu kullanabilirdi; bu seçim protokolü biraz fazla ücretlendirir. Hizalama
ve dolgu modellenmez.
"""

from __future__ import annotations

import math
import struct

from sim2.cekirdek.degismezler import dogrula

__all__ = ["YUK_BOOL_BAYT", "YUK_FLOAT_BAYT", "YUK_INT_TABAN_BAYT",
           "YukHatasi", "yuk_bayt", "yuku_dondur"]


YUK_BOOL_BAYT = 1
YUK_FLOAT_BAYT = 4          # tek duyarlık
YUK_INT_TABAN_BAYT = 1      # en küçük tamsayı bile bir bayt eder


def _int_bayt(v: int) -> int:
    """Bir tamsayının büyüklüğüne göre bayt maliyeti."""
    return max(YUK_INT_TABAN_BAYT, (int(v).bit_length() + 7) // 8)


def _tek_duyarliga_kirp(v: float) -> float:
    """Bir float'ı tel biçimine (tek duyarlık, 4 bayt) indirger."""
    try:
        return struct.unpack("<f", struct.pack("<f", v))[0]
    except OverflowError:                    # tek duyarlığa sığmıyor
        return math.inf if v > 0 else -math.inf


def _olculen_int_bayt(v: int) -> int:
    """Bir tamsayının kapladığı bayt, deneyerek ölçülür. `_int_bayt`ten
    bağımsız bir yol olması için onun formülünü kullanmaz."""
    m = abs(int(v))
    alt = ust = 1
    while True:                              # üstel arama: sığan bir genişlik
        try:
            m.to_bytes(ust, "little")
            break
        except OverflowError:
            alt = ust + 1
            ust *= 2
    while alt < ust:                         # ikili arama: en küçüğü
        orta = (alt + ust) // 2
        try:
            m.to_bytes(orta, "little")
            ust = orta
        except OverflowError:
            alt = orta + 1
    return alt


def _olculen_deger_bayt(deger) -> int:
    """Gözlem penceresine ulaşan bir değerin ölçülen genişliği."""
    if isinstance(deger, bool):
        return len(struct.pack("<?", deger))
    if isinstance(deger, int):
        return _olculen_int_bayt(deger)
    if isinstance(deger, float):
        # `yuku_dondur` her float'ı kırptığı için değer burada tek duyarlığa
        # sığmak zorundadır.
        dogrula(math.isnan(deger) or deger == _tek_duyarliga_kirp(deger),
                "kırpılmamış bir float ölçüm yoluna ulaştı — "
                "`yuku_dondur`un kırpması kalkmış olabilir")
        return len(struct.pack("<f", deger))         # tel biçimi
    if isinstance(deger, tuple):
        return sum(_olculen_deger_bayt(x) for x in deger)
    return 0


def _tasinan_bilgi_bayt(yuk: dict) -> int:
    """Gözlem penceresine ulaşan bilginin ölçülen genişliği.

    `yuku_dondur`un ürettiği demetten okur; `yuk_bayt` sonucunu buna karşı
    denetler.
    """
    toplam = 0
    for ad, deger in yuku_dondur(yuk):
        toplam += len(ad.encode("utf-8"))
        toplam += _olculen_deger_bayt(deger)
    return toplam


class YukHatasi(ValueError):
    """Protokolün beacon'a koymaya çalıştığı yük sözleşmeye uymuyor."""


def _tel_bicimine_sigmali(ad: str, v: float) -> None:
    """Tek duyarlığa sığmayan değer taşınamaz; kırpılınca sonsuza dönerdi."""
    if math.isfinite(v) and not math.isfinite(_tek_duyarliga_kirp(v)):
        raise YukHatasi(
            f"{ad!r}: {v!r} tel biçimine (tek duyarlık, {YUK_FLOAT_BAYT} "
            f"bayt) sığmıyor — kırpılınca sonsuza taşar. "
            f"Sözleşme: |v| <= ~3,4e38.")


def yuk_bayt(yuk: dict) -> int:
    """Bir beacon yükünün tel üzerindeki bayt maliyeti.

    Sözleşme dışı değer 0 bayt sayılmaz, `YukHatasi` fırlatır.
    """
    if not isinstance(yuk, dict):
        raise YukHatasi(f"yük bir sözlük olmalı, {type(yuk).__name__} geldi")
    toplam = 0
    for ad, deger in yuk.items():
        if not isinstance(ad, str) or not ad:
            raise YukHatasi(f"alan adı boş olmayan bir dizgi olmalı: {ad!r}")
        # Alan adı uzunluğuyla faturalanır.
        toplam += len(ad.encode("utf-8"))
        if isinstance(deger, bool):
            toplam += YUK_BOOL_BAYT
        elif isinstance(deger, int):
            toplam += _int_bayt(deger)
        elif isinstance(deger, float):
            _tel_bicimine_sigmali(ad, deger)
            toplam += YUK_FLOAT_BAYT
        elif isinstance(deger, tuple):
            if not deger:
                raise YukHatasi(f"{ad!r}: boş demet taşınamaz")
            for x in deger:
                if isinstance(x, bool) or not isinstance(x, (int, float)):
                    raise YukHatasi(
                        f"{ad!r}: demet yalnızca sayı taşıyabilir, "
                        f"{type(x).__name__} var")
                if isinstance(x, float):
                    _tel_bicimine_sigmali(ad, x)
                    toplam += YUK_FLOAT_BAYT
                else:
                    toplam += _int_bayt(x)
        else:
            raise YukHatasi(
                f"{ad!r}: taşınamaz tip {type(deger).__name__}. "
                f"İzinli: bool · int · float · sayı demeti")

    # Ödenen bayt, taşınan bilgiden az olamaz (iki bağımsız hesap).
    tasinan = _tasinan_bilgi_bayt(yuk)
    if toplam < tasinan:
        raise YukHatasi(
            f"BEDEL KAÇAĞI: {toplam} bayt ödeniyor ama en az {tasinan} bayt "
            f"bilgi taşınıyor ({tasinan/max(toplam,1):.0f}×). `05` §A2 kural 1 "
            f"ihlal edilir ve K-009'un eşit bütçe şartı denetlenemez olur.")
    return toplam


def yuku_dondur(yuk: dict) -> tuple[tuple[str, object], ...]:
    """Yükü sıralı, dondurulmuş bir demete çevirir; gözlem yüzeyine öyle girer.

    `float` değerler tel biçimine (tek duyarlık) kırpılır, ödenen 4 bayta
    karşılık gelsin diye.
    """
    def kirp(d):
        if isinstance(d, bool) or isinstance(d, int):
            return d
        if isinstance(d, float):
            return _tek_duyarliga_kirp(d)
        if isinstance(d, tuple):
            return tuple(kirp(x) for x in d)
        return d

    return tuple(sorted(((ad, kirp(d)) for ad, d in yuk.items()),
                        key=lambda p: p[0]))
