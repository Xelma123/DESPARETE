"""Kontrol düzlemi niyetleri: protokolün simülatörden isteyebildikleri.

Sözleşme `v2/13-KONTROL-DUZLEMI.md`dedir (K-111 §3, K-112). `gozlem/pencere.py`
protokolün ne göreceğini, bu dosya ne yapabileceğini tanımlar. Protokol
simülatör nesnelerine dokunmaz; kontrol mesajını ya da uyandırmayı dondurulmuş
bir değer olarak döndürür, simülatör uygular.

Mesaj boyutu RFC alanlarından türer. `MesajBicimi` alanları bit genişliğiyle
listeler, boyut bu listeden hesaplanır; protokol toplam bayt yazamaz ve her
değer kendi alanına sığmak zorundadır. Kapsülleme (IP/UDP/LLC/MAC/FCS) ve PHY
önbelgesi `kanal/cerceve.py::cerceve_kur()` içindedir.

İki zamanlayıcı türü vardır:

  - Periyodik: `zamanlayicilar()` ile kurulumda bir kez ilan edilir,
    `zamanlayici_doldu()` kancasına gelir. Düğüm ve etiket başına tek bekleyen
    olay vardır.
  - Dinamik: `Uyandirma` niyetiyle istenir, `uyandi()` kancasına gelir. Düğüm
    başına bekleyen sayısı sınırlıdır; aşımda koşu durur (`kosum/kontrol.py`).

`KontrolIstegi` ve `Uyandirma` isteğe bağlı `jitter_s` taşır. `U(0, jitter_s)`
gecikmesini simülatör `protokol_kesif` akışının düğüm alt akışından çeker;
titreşim kullanmayan protokolde bu akıştan çekim yapılmaz.

Kancalar isteğe bağlıdır ama ya hepsi ya hiçbiri yazılır; birini taşıyıp
ötekini taşımayan protokol kurulumda reddedilir.
"""

from __future__ import annotations

import math
import struct
from dataclasses import dataclass
from typing import Literal

from sim2.cekirdek.degismezler import dogrula
from sim2.gozlem.yuk import yuku_dondur

__all__ = ["KONTROL_KANCALARI", "KontrolHatasi", "MesajBicimi",
           "KontrolIstegi", "Uyandirma", "niyetleri_dogrula",
           "BEYAN_TIPLERI", "Beyan"]

KONTROL_KANCALARI: tuple[str, ...] = (
    "zamanlayicilar",    # () -> dict[str, float], bir kez
    "zamanlayici_doldu",     # (dugum, etiket, saat_s) -> tuple[niyet, ...]
    "uyandi",            # (dugum, etiket, saat_s) -> tuple[niyet, ...]
    "kontrol_alindi",    # (dugum, gonderen, bicim, yuk, yayin, saat_s)
                         #   -> tuple[niyet, ...]
    "iletim_basarisiz",  # (dugum, hedef, tur, saat_s) -> tuple[niyet, ...]
)


class KontrolHatasi(ValueError):
    """Kontrol düzlemi sözleşmesi ihlal edildi."""


def _tek_duyarlik_sigar_mi(v: float) -> bool:
    if not math.isfinite(v):
        return True
    try:
        return math.isfinite(struct.unpack("<f", struct.pack("<f", v))[0])
    except OverflowError:
        return False


@dataclass(frozen=True, slots=True)
class MesajBicimi:
    """Bir kontrol mesajının tel biçimi (RFC paket tablosunun karşılığı).

    `alanlar`: `(ad, bit)`, sabit genişlikli alanlar.
    `tekrarli`: `(ad, eleman_basina_bit)`, değeri sayı demeti olan alanlar
    (RERR'in ulaşılamaz hedef listesi, OLSR HELLO'nun komşu listesi). Boyuta
    `eleman_sayisi × bit` olarak girer.
    """

    ad: str
    alanlar: tuple[tuple[str, int], ...]
    tekrarli: tuple[tuple[str, int], ...] = ()

    def __post_init__(self) -> None:
        dogrula(isinstance(self.ad, str) and bool(self.ad),
                "mesaj biçiminin adı boş olamaz")
        adlar = [a for a, _ in self.alanlar] + [a for a, _ in self.tekrarli]
        dogrula(bool(adlar), "alansız mesaj biçimi olamaz")
        dogrula(len(set(adlar)) == len(adlar), "mesaj alan adı tekrarlı")
        for ad, bit in self.alanlar + self.tekrarli:
            dogrula(isinstance(ad, str) and bool(ad), "alan adı boş olamaz")
            dogrula(isinstance(bit, int) and not isinstance(bit, bool)
                    and bit > 0, f"{ad!r}: bit genişliği pozitif tamsayı")

    @property
    def sabit_bit(self) -> int:
        return sum(b for _, b in self.alanlar)

    def bit(self, yuk: dict) -> int:
        return self.sabit_bit + sum(len(yuk[a]) * b for a, b in self.tekrarli)

    def bayt(self, yuk: dict) -> int:
        """Mesajın boyutu; bitler sekize yukarı yuvarlanır."""
        return (self.bit(yuk) + 7) // 8


def _jitter_dogrula(jitter_s: float) -> None:
    """Titreşim negatif olmayan ve sonlu olmalı; sıfır, titreşim yok demektir.
    """
    dogrula(isinstance(jitter_s, (int, float))
            and not isinstance(jitter_s, bool)
            and math.isfinite(jitter_s) and jitter_s >= 0.0,
            "titreşim negatif olmayan ve sonlu olmalı")


def _deger_sigar_mi(ad: str, deger, bit: int) -> None:
    if isinstance(deger, bool):
        return
    if isinstance(deger, int):
        if not 0 <= deger < (1 << bit):
            raise KontrolHatasi(
                f"{ad!r}: {deger.bit_length()} bitlik değer {bit} bitlik "
                f"alana sığmıyor (işaretsiz, [0, 2^{bit}))")
        return
    if isinstance(deger, float):
        if bit != 32:
            raise KontrolHatasi(
                f"{ad!r}: float yalnız 32 bitlik alanda taşınır, alan {bit} bit")
        if not _tek_duyarlik_sigar_mi(deger):
            raise KontrolHatasi(f"{ad!r}: {deger!r} tek duyarlığa sığmıyor")
        return
    raise KontrolHatasi(f"{ad!r}: taşınamaz tip {type(deger).__name__}")


def _yuku_dogrula(bicim: MesajBicimi, yuk: dict) -> None:
    """Yükün alanları biçimle aynı mı ve her değer kendi alanına sığıyor mu.

    `kur()` ve doğrudan kurulum (`__post_init__`) aynı denetimden geçer
    (K-242).
    """
    beklenen = {a for a, _ in bicim.alanlar} | {a for a, _ in bicim.tekrarli}
    if set(yuk) != beklenen:
        raise KontrolHatasi(
            f"{bicim.ad}: yük alanları biçimle aynı olmalı — eksik "
            f"{sorted(beklenen - set(yuk))} · fazla "
            f"{sorted(set(yuk) - beklenen)}")
    for ad, bit in bicim.alanlar:
        _deger_sigar_mi(ad, yuk[ad], bit)
    for ad, bit in bicim.tekrarli:
        if not isinstance(yuk[ad], tuple):
            raise KontrolHatasi(f"{ad!r}: tekrarlı alan bir demet olmalı")
        for x in yuk[ad]:
            _deger_sigar_mi(ad, x, bit)


@dataclass(frozen=True, slots=True)
class KontrolIstegi:
    """"Bu mesajı gönder." `hedef=None` yayın, `hedef=n` unicast.

    Doğrudan kurulmaz; `KontrolIstegi.kur(...)` alanları doğrular, boyutu
    biçimden türetir ve yükü dondurur.
    """

    hedef: int | None
    bicim: MesajBicimi
    yuk: tuple[tuple[str, object], ...]
    mesaj_bayt: int
    # Kuyruğa girmeden önceki `U(0, jitter_s)` gecikmesi.
    jitter_s: float = 0.0

    @staticmethod
    def kur(hedef: int | None, bicim: MesajBicimi, yuk: dict,
            jitter_s: float = 0.0) -> "KontrolIstegi":
        if not isinstance(bicim, MesajBicimi):
            raise KontrolHatasi("biçim bir `MesajBicimi` olmalı")
        if not isinstance(yuk, dict):
            raise KontrolHatasi("yük bir sözlük olmalı")
        _yuku_dogrula(bicim, yuk)
        return KontrolIstegi(hedef=hedef, bicim=bicim, yuk=yuku_dondur(yuk),
                             mesaj_bayt=bicim.bayt(yuk), jitter_s=jitter_s)

    def __post_init__(self) -> None:
        dogrula(self.hedef is None or (isinstance(self.hedef, int)
                                       and not isinstance(self.hedef, bool)
                                       and self.hedef >= 0),
                "kontrol hedefi None (yayın) ya da negatif olmayan düğüm")
        dogrula(isinstance(self.bicim, MesajBicimi),
                "biçim bir `MesajBicimi` olmalı")
        dogrula(isinstance(self.yuk, tuple)
                and all(isinstance(p, tuple) and len(p) == 2 for p in self.yuk),
                "yük dondurulmuş olmalı")
        yuk = dict(self.yuk)
        dogrula(len(yuk) == len(self.yuk), "yük alan adı tekrarlı")
        _yuku_dogrula(self.bicim, yuk)
        dogrula(self.mesaj_bayt == self.bicim.bayt(yuk),
                "mesaj boyutu biçimden türetilmemiş — `KontrolIstegi.kur` kullan")
        _jitter_dogrula(self.jitter_s)

    @property
    def yayin_mi(self) -> bool:
        return self.hedef is None


@dataclass(frozen=True, slots=True)
class Uyandirma:
    """"Beni `gecikme_s` sonra `etiket` ile uyandır" (dinamik zamanlayıcı).

    Alt sınırı (bir MAC slotu) ve düğüm başına bekleyen tavanını simülatör
    uygular; ihlal koşuyu durdurur.
    """

    gecikme_s: float
    etiket: str
    # Gecikmenin üstüne eklenen `U(0, jitter_s)`.
    jitter_s: float = 0.0

    def __post_init__(self) -> None:
        _jitter_dogrula(self.jitter_s)
        dogrula(isinstance(self.etiket, str) and bool(self.etiket),
                "uyandırma etiketi boş olamaz")
        dogrula(isinstance(self.gecikme_s, (int, float))
                and not isinstance(self.gecikme_s, bool)
                and math.isfinite(self.gecikme_s) and self.gecikme_s > 0.0,
                "uyandırma gecikmesi pozitif ve sonlu olmalı")


def niyetleri_dogrula(niyetler, beyan_izinli: bool = False) -> tuple:
    """Kanca dönüşünü denetler: `KontrolIstegi | Uyandirma`, kancalarda ayrıca
    `Beyan`.

    Protokol bağ kopmasını çoğu zaman veri gönderirken değil, MAC vazgeçince ya
    da HELLO kesilince öğrenir; bu yüzden kancalar da beyan döndürebilir
    (K-134). `Karar.niyetler` içinde beyan kabul edilmez, `Karar`ın kendi
    `beyan` alanı vardır.
    """
    if not isinstance(niyetler, tuple):
        raise KontrolHatasi(
            f"kontrol kancası bir demet döndürmeli, "
            f"{type(niyetler).__name__} döndü (boşsa `()`)")
    izinli = ((KontrolIstegi, Uyandirma, Beyan) if beyan_izinli
              else (KontrolIstegi, Uyandirma))
    for n in niyetler:
        if not isinstance(n, izinli):
            if isinstance(n, Beyan):
                raise KontrolHatasi(
                    "`Karar.niyetler` içinde `Beyan` olamaz — `Karar.beyan` "
                    "alanını kullan. Beyan yalnız KANCA dönüşlerinde niyet "
                    "demetine girebilir.")
            raise KontrolHatasi(
                f"bilinmeyen niyet tipi: {type(n).__name__}")
        if isinstance(n, Beyan) and n.tip == "politika":
            raise KontrolHatasi(
                "`Beyan('politika')` kancada verilemez — elde düşürülecek "
                "paket yok; yalnız `Karar.beyan`da, `sonraki=None` ile.")
    return niyetler

# --- Beyan: protokolün bildirdiği olay, yalnız ölçüme gider ---
# `gozlem/karar.py` bu tipi yeniden dışa verir.
BeyanTipi = Literal["kopma", "rota_kuruldu", "rota_gecersiz", "politika"]

# Kapalı küme; protokol kendi olay adını ekleyemez, yoksa sonuç şeması
# protokole göre değişirdi. `politika` ("bu paketi bilerek taşımıyorum", K-171)
# bir rota olayı değildir: yalnız `Karar`da `sonraki=None` ile gelir ve düşme
# sebebini `politika` yapar. Kancada reddedilir.
BEYAN_TIPLERI: tuple[str, ...] = ("kopma", "rota_kuruldu", "rota_gecersiz",
                                  "politika")


@dataclass(frozen=True, slots=True)
class Beyan:
    """Protokolün bildirdiği olay; yalnız ölçüme gider.

    Simülatörün davranışını değiştirmez, yalnız düşme sebebini seçebilir:
    `sonraki is None` ile birlikte verilen `rota_gecersiz` paketi `hedef_yok`
    yerine `rota_gecersiz` sebebiyle düşürür (K-134); `politika` için yukarıya
    bakın.
    """

    tip: str
    komsu: int | None = None      # hangi bağ ya da komşu hakkında

    def __post_init__(self) -> None:
        dogrula(self.tip in BEYAN_TIPLERI,
                "bilinmeyen beyan tipi — küme kapalıdır")


dogrula(len(set(BEYAN_TIPLERI)) == len(BEYAN_TIPLERI), "beyan tipi tekrarlı")

