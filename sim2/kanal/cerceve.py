"""Çerçeve: havadaki süre ve hataya açık bit sayısı.

`sure_s` ve `hataya_acik_bit` yalnız burada hesaplanır; kâhin ile gerçek alım
aynı `Kanal.per()`i kullanır. `test_kanal.py`, `sim2/` altında `bit_hizi_bps`
ya da `onbelge_s` ile yapılan aritmetiği AST ile tarar ve bu dosya dışında
reddeder.

802.11b'de PLCP önbelgesi ve başlığı 1 Mb/s DBPSK ile, gövde veri hızında
gönderilir. Önbelge alıcının kilitlenme aşamasına aittir (`mac/alici.py`):
yakalanamazsa çerçeve hiç alınmaz (`alim_red_onbelge`), gövdenin PER'ine
karışmaz. Önbelge 192 µs × 1 Mb/s = 192 bittir. `sure_s` önbelgeyi içerir,
kanal o süre boyunca da meşguldür.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from sim2.cekirdek.degismezler import dogrula
from sim2.yapilandirma.konfig import Konfig

__all__ = ["CERCEVE_TIPLERI", "KONTROL_KAPSULLEME", "Cerceve", "cerceve_kur",
           "kontrol_kapsulleme_bayt"]

CerceveTipi = Literal["veri", "onay", "beacon", "kontrol"]

# Kapalı küme.
CERCEVE_TIPLERI: tuple[str, ...] = ("veri", "onay", "beacon", "kontrol")

# Veri ve kontrol düzlemi ayrımı (NRL'nin pay ve paydası) buradan gelir.
_VERI_DUZLEMI: frozenset[str] = frozenset({"veri"})

# Kontrol mesajı kapsüllemesi (K-112). Yönlendirme mesajının kendi boyutu RFC
# alanlarından türer (`gozlem/kontrol.py::MesajBicimi`), yığının başlıkları
# buradadır. AODV (RFC 3561 §3: UDP 654), OLSR (RFC 3626 §3.1: UDP 698), OLSRv2
# (RFC 7181, portu RFC 5498) ve Babel (RFC 8966 §4: UDP 6696) UDP/IP üzerinden
# koşar. DSR ailesi (RFC 4728 §6.1, JarmRout) gerçekte IP seçenek başlığı
# kullanır; burada o da aynı yığınla faturalanır (fark mesaj başına 8 B).
#
# `veri`, `onay` ve `beacon` boyutları Konfig'te toplam çerçeve boyutudur ve bu
# tabloyu kullanmaz. Bu, kontrol düzlemini veriye göre en çok bu tablo kadar
# pahalı gösterir.
KONTROL_KAPSULLEME: tuple[tuple[str, int, str], ...] = (
    ("802.11 MAC başlığı (veri, 3 adres)", 24, "IEEE 802.11-2016 §9.3.2.1"),
    ("802.11 FCS", 4, "IEEE 802.11-2016 §9.2.4.8"),
    ("LLC/SNAP", 8, "RFC 1042"),
    ("IPv4 başlığı (seçeneksiz)", 20, "RFC 791 §3.1"),
    ("UDP başlığı", 8, "RFC 768"),
)


def kontrol_kapsulleme_bayt() -> int:
    """Kapsüllemenin toplamı; tablodan türetilir."""
    return sum(b for _, b, _ in KONTROL_KAPSULLEME)


@dataclass(frozen=True, slots=True)
class Cerceve:
    """Havadaki bir çerçeve."""

    tip: str
    bayt: int
    sure_s: float
    hataya_acik_bit: int
    onbelge_s: float
    onbelge_bit: int
    # Eb/N0 = SINR · çarpan (K-173). İşlem kazancı kapalıyken 1,0; açıkken B /
    # bit hızı: gövde 22/2 = 11, önbelge 22/1 = 22.
    govde_ebn0_carpani: float = 1.0
    onbelge_ebn0_carpani: float = 1.0
    # Gövdenin hızı ve modülasyonu (K-177). Hız uyarlaması kapalıyken
    # `Konfig.bit_hizi_bps` ve `Konfig.modulasyon`.
    hiz_bps: float = 0.0
    govde_modulasyonu: str = "dqpsk"

    @property
    def veri_duzlemi_mi(self) -> bool:
        return self.tip in _VERI_DUZLEMI

    @property
    def govde_suresi_s(self) -> float:
        """Önbelgeden sonra gövdenin havada olduğu süre."""
        return self.sure_s - self.onbelge_s

    def onbelge_araligi(self, bas_s: float) -> tuple[float, float]:
        """`bas_s`te başlayan çerçevenin önbelge aralığı `(baş, bitiş)`."""
        return (bas_s, bas_s + self.onbelge_s)

    def govde_araligi(self, bas_s: float) -> tuple[float, float]:
        """`bas_s`te başlayan çerçevenin gövde aralığı `(baş, bitiş)`."""
        return (bas_s + self.onbelge_s, bas_s + self.sure_s)


# Hız → gövde modülasyonu (K-177).
HIZ_MODULASYONU: dict[float, str] = {1e6: "dbpsk", 2e6: "dqpsk",
                                     5.5e6: "cck", 11e6: "cck"}


def cerceve_kur(konfig: Konfig, tip: str, bayt: int | None = None,
                mesaj_bayt: int | None = None,
                hiz_bps: float | None = None) -> Cerceve:
    """Çerçevenin süresini ve hataya açık bit sayısını hesaplar.

    `bayt` verilmezse tipin `Konfig`teki boyutu kullanılır.
    """
    if tip not in CERCEVE_TIPLERI:
        raise ValueError(f"bilinmeyen çerçeve tipi: {tip!r} — "
                         f"seçenekler: {CERCEVE_TIPLERI}")
    if tip == "kontrol":
        # Kontrol çerçevesinin boyutu mesajdan türer; çağıran toplam bayt
        # veremez.
        dogrula(bayt is None, "kontrol çerçevesinde `bayt` verilemez — "
                              "boyut `mesaj_bayt` + kapsüllemeden türer")
        dogrula(isinstance(mesaj_bayt, int) and not isinstance(mesaj_bayt, bool)
                and mesaj_bayt > 0, "kontrol mesaj boyutu pozitif tamsayı")
        bayt = mesaj_bayt + kontrol_kapsulleme_bayt()
    else:
        dogrula(mesaj_bayt is None, "`mesaj_bayt` yalnız kontrol çerçevesinde")
    if bayt is None:
        bayt = {"veri": konfig.paket_bayt,
                "onay": konfig.onay_bayt,
                "beacon": konfig.beacon_bayt}[tip]
    dogrula(bayt > 0, "çerçeve boyutu pozitif olmalı")

    # `bit_hizi_bps` ve `onbelge_s` ile aritmetik yalnız burada yapılır (AST
    # testi). Hız verilmezse, hız uyarlaması açıkken onay ve beacon temel
    # hızda, geri kalanı `bit_hizi_bps`te gönderilir.
    if hiz_bps is None:
        hiz_bps = (konfig.temel_bit_hizi_bps
                   if konfig.hiz_uyarlamasi and tip in ("onay", "beacon")
                   else konfig.bit_hizi_bps)
    sure_s = konfig.onbelge_s + (bayt * 8) / hiz_bps
    hataya_acik_bit = bayt * 8
    # Önbelge temel hızda gönderilir (192 µs × 1 Mb/s = 192 bit).
    onbelge_bit = round(konfig.onbelge_s * konfig.temel_bit_hizi_bps)
    # İşlem kazancı: bit başına enerjinin işaret bandındaki gürültüye oranı.
    govde_carpan = onbelge_carpan = 1.0
    if konfig.islem_kazanci:
        govde_carpan = konfig.bant_genisligi_hz / hiz_bps
        onbelge_carpan = konfig.bant_genisligi_hz / konfig.temel_bit_hizi_bps
    modulasyon = konfig.modulasyon
    if konfig.hiz_uyarlamasi:
        dogrula(hiz_bps in HIZ_MODULASYONU,
                f"802.11b hızı değil: {hiz_bps}")
        modulasyon = HIZ_MODULASYONU[hiz_bps]
    dogrula(onbelge_bit > 0, "önbelge bit sayısı pozitif olmalı")

    return Cerceve(tip=tip, bayt=int(bayt), sure_s=sure_s,
                   hataya_acik_bit=int(hataya_acik_bit),
                   onbelge_s=konfig.onbelge_s, onbelge_bit=int(onbelge_bit),
                   govde_ebn0_carpani=govde_carpan,
                   onbelge_ebn0_carpani=onbelge_carpan,
                   hiz_bps=hiz_bps, govde_modulasyonu=modulasyon)
