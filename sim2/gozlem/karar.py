"""Karar: protokolün bir gözleme verdiği cevap.

Paketin yolunu yalnız `Karar.sonraki` belirler. `Karar.beyan` protokolün "rotam
koptu", "rotayı kurdum" gibi bildirimlerini taşır; kopma sayaçları, Δ (rota
kurtarma gecikmesi) ve COR bundan hesaplanır.

Hiç beyan etmeyen bir protokolün kopma sayacı 0 çıkar, ama bu hiç kopma
yaşamadığını göstermez. Bu yüzden `algilama_duyarliligi = kopma_algilanan /
kopma_fiziksel` her koşuda raporlanır (payda kâhin sayaçtır) ve beyan yoksa Δ
`None` döner. `olcum/` dışındaki modüller `Beyan`ı kullanmaz (AST testi).
"""

from __future__ import annotations

from dataclasses import dataclass, field

from sim2.cekirdek.degismezler import dogrula
from sim2.gozlem.kontrol import (BEYAN_TIPLERI, Beyan,  # noqa: F401
                                 niyetleri_dogrula)

# `Beyan` ve `BEYAN_TIPLERI` `gozlem/kontrol.py`dedir: kontrol kancaları da
# beyan döndürür (K-134). Buradan yeniden dışa verilir.
__all__ = ["BEYAN_TIPLERI", "Beyan", "Karar"]


@dataclass(frozen=True, slots=True)
class Karar:
    """Protokolün bir gözleme verdiği cevap.

        sonraki = n              paketi n komşusuna gönder
        sonraki = None           gönderme, paket düşer
        beklet  = True           bekleme tamponunda tut, sonra yeniden sor

    Düşme sebebi beyana göre seçilir:

        sonraki=None                              `hedef_yok`
        sonraki=None + Beyan("rota_gecersiz")     `rota_gecersiz`
        sonraki=None + Beyan("politika")          `politika`

    `hedef_yok` rotanın hiç bulunamadığını, `rota_gecersiz` var olan rotanın
    koptuğunu gösterir (RFC 3561 §6.11). Bekletme RFC 3561 §6.3'ün gereğidir:
    tamponsuz tepkisel protokol keşif bitene kadar doğan paketleri kaybederdi.
    """

    sonraki: int | None = None
    beyan: tuple[Beyan, ...] = field(default_factory=tuple)
    # Kontrol düzlemi niyetleri: `KontrolIstegi` ya da `Uyandirma` (K-112,
    # `gozlem/kontrol.py`). Varsayılan boş. Doldurmak kontrol kancalarının
    # hepsini gerektirir (`kosum/kontrol.py`).
    niyetler: tuple = field(default_factory=tuple)

    # Paket düşmez, düğümün rota bekleme tamponuna geçer. Paket sayısı ve süre
    # sınırını simülatör uygular; aşımda paket `tampon_asimi` ile düşer.
    beklet: bool = False

    # Uçtan uca kopya (D-23, K-231, `13` §07). Paketin eşleri bu komşulara da
    # gider: her eş kuyruğun sonuna girer, sırası gelince protokole yeniden
    # sorulmadan iletilir. Hedefte ilk varan teslim sayılır; eşlerin yayın
    # süresi veri yüküdür.
    kopyalar: tuple[int, ...] = ()

    # Kaynak rotası (K-232, DSR ailesi, RFC 4728 §6.7). `rota` paketin
    # başlığındaki rotadır, `kopya_rotalari` (boş ya da `kopyalar` kadar)
    # eşlerinkini verir. Adres başına bayt çerçeveyi uzatır ve yönlendirme ek
    # yüküne sayılır. `None` paketin rotasını değiştirmez.
    rota: tuple[int, ...] | None = None
    kopya_rotalari: tuple[tuple[int, ...], ...] = ()

    def __post_init__(self) -> None:
        niyetleri_dogrula(self.niyetler)
        if self.kopyalar:
            dogrula(self.sonraki is not None and not self.beklet,
                    "`kopyalar` yalnız gönderilen pakette verilir "
                    "(`sonraki` dolu, `beklet` değil)")
            dogrula(len(set(self.kopyalar)) == len(self.kopyalar)
                    and self.sonraki not in self.kopyalar,
                    "kopya komşuları tekil ve `sonraki`den farklı olmalı")
        if self.rota is not None:
            dogrula(self.sonraki is not None and not self.beklet,
                    "`rota` yalnız gönderilen pakette verilir")
        if self.kopya_rotalari:
            dogrula(len(self.kopya_rotalari) == len(self.kopyalar),
                    "`kopya_rotalari` her eş için bir rota vermeli")
        # Hem gönder hem beklet anlamsızdır.
        dogrula(not (self.beklet and self.sonraki is not None),
                "`beklet` ve `sonraki` birlikte verilemez — bekleyen paket "
                "gönderilmez")
        # `politika` paketi düşürür (K-171); `sonraki`, `beklet` ya da
        # `rota_gecersiz` ile birlikte verilemez.
        if any(b.tip == "politika" for b in self.beyan):
            dogrula(self.sonraki is None and not self.beklet,
                    "`Beyan('politika')` yalnız `sonraki=None` ve "
                    "`beklet=False` ile verilir — paket düşer")
            dogrula(not any(b.tip == "rota_gecersiz" for b in self.beyan),
                    "`politika` ve `rota_gecersiz` aynı kararda verilemez — "
                    "düşme sebebi tek olmalı")

    @property
    def beyan_var_mi(self) -> bool:
        return bool(self.beyan)

    def beyanlar(self, tip: str) -> tuple[Beyan, ...]:
        dogrula(tip in BEYAN_TIPLERI, "bilinmeyen beyan tipi")
        return tuple(b for b in self.beyan if b.tip == tip)


dogrula(len(set(BEYAN_TIPLERI)) == len(BEYAN_TIPLERI), "beyan tipi tekrarlı")
