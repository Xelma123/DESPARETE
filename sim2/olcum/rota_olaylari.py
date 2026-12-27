"""Rota olayları: kopma sayaçları, Δ ve COR.

Hiç beyan etmeyen bir protokolün `kopma_algilanan` sayacı 0 çıkar. Bunu hiç
kopma yaşamayandan ayırmak için `algilama_duyarliligi = kopma_algilanan /
kopma_fiziksel` her koşuda raporlanır (payda kâhin sayaçtır); beyan yoksa kol
`beyan_etmiyor=True` olur ve Δ `None` döner. Beyan sayısı ile PDR'nin ilişkisi
`analiz/`de incelenir.

Δ = T_r − T_d: kopmanın beyan edildiği an ile rotanın yeniden kurulduğu an
arasındaki fark. Protokolün kendi gördüğü kesintiyi ölçer.

COR = rota_kurtarildi / rota_etkilendi: iletişim kurtarma oranı. Pay ve payda
kopma döngülerini sayar (K-141): `kapanan + kapanmamış == açılan`. Etkilenen
rotaları protokol bildirdiği için `algilama_duyarliligi` ile birlikte okunur.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from sim2.cekirdek.degismezler import dogrula
from sim2.gozlem.karar import Beyan
from sim2.olcum.kahin import Kahin, kahin

__all__ = ["RotaOlayi", "RotaDefteri"]


@dataclass(frozen=True, slots=True)
class RotaOlayi:
    """Beyan edilmiş bir rota olayı."""

    tip: str
    dugum: int
    komsu: int | None
    t_s: float


@dataclass
class RotaDefteri:
    """Kopma ve kurtarma olayları; Δ, COR ve duyarlılık bunlardan türer."""

    _olaylar: list[RotaOlayi] = field(default_factory=list)
    # Açılan kopma döngüsü sayısı, COR'un paydası (K-141).
    _acilan: int = 0
    # Kâhin bilgisi: gerçekte kopan bağ sayısı.
    _fiziksel_kopma: int = 0
    _bekleyen: dict[tuple[int, int | None], float] = field(default_factory=dict)
    _delta: list[float] = field(default_factory=list)

    # --- kayıt ---
    def fiziksel_kopma(self, adet: int = 1) -> None:
        """Simülatörün gördüğü gerçek kopmaları ekler (yavaş SINR eşiğin altına
        indi)."""
        dogrula(adet >= 0, "kopma sayısı negatif olamaz")
        self._fiziksel_kopma += adet

    def beyan_isle(self, dugum: int, beyan: Beyan, t_s: float) -> str | None:
        """Protokolün beyanını deftere geçirir.

        `kopma` bir bekleyen kayıt açar; aynı `(düğüm, komşu)` için gelen ilk
        `rota_kuruldu` onu kapatır ve Δ üretir. Yeni döngü açıldıysa
        `"acildi"`, Δ üretildiyse `"kapandi"`, değilse `None` döner; COR
        sayaçları bu dönüşten beslenir (K-141).
        """
        self._olaylar.append(RotaOlayi(beyan.tip, dugum, beyan.komsu, t_s))
        anahtar = (dugum, beyan.komsu)
        if beyan.tip == "kopma":
            # Aynı bağ için ikinci kopma beyanı ilkinin yerine geçmez; ölçülen
            # ilk kesintinin süresidir.
            if anahtar in self._bekleyen:
                return None
            self._bekleyen[anahtar] = t_s
            self._acilan += 1
            return "acildi"
        if beyan.tip == "rota_kuruldu":
            baslangic = self._bekleyen.pop(anahtar, None)
            if baslangic is not None:
                dogrula(t_s >= baslangic, "kurtarma kopmadan önce olamaz")
                self._delta.append(t_s - baslangic)
                return "kapandi"
        return None

    # --- sayımlar ---
    def sayim(self, tip: str) -> int:
        return sum(1 for o in self._olaylar if o.tip == tip)

    def beyan_anlari(self, tip: str) -> tuple[float, ...]:
        """Bir beyan tipinin zaman damgaları (evre metrikleri için). İçerik
        protokolün kendi beyanıdır, kâhin bilgisi değildir."""
        return tuple(o.t_s for o in self._olaylar if o.tip == tip)

    @property
    def kopma_algilanan(self) -> int:
        return self.sayim("kopma")

    @property
    def kopma_rota_gecersiz(self) -> int:
        return self.sayim("rota_gecersiz")

    @property
    def rota_kurtarildi(self) -> int:
        return len(self._delta)

    @property
    def rota_etkilendi(self) -> int:
        """COR'un paydası: açılan kopma döngüsü sayısı (K-141)."""
        return self._acilan

    def kopma_fiziksel(self) -> Kahin[int]:
        """Kâhin sarmalayıcıyla döner, protokol okuyamaz."""
        return kahin(self._fiziksel_kopma)

    # --- türetilenler ---
    @property
    def beyan_etmiyor(self) -> bool:
        """Protokol hiç kopma beyan etmediyse `True`."""
        return self.kopma_algilanan == 0

    def algilama_duyarliligi(self) -> float | None:
        """Protokolün beyan ettiği kopmaların gerçek kopmalara oranı. Fiziksel
        kopma hiç olmadıysa `None`."""
        if self._fiziksel_kopma == 0:
            return None
        return self.kopma_algilanan / self._fiziksel_kopma

    def delta_ler(self) -> tuple[float, ...]:
        """Δ değerleri. Hiç beyan yoksa boştur."""
        return tuple(self._delta)

    def cor(self) -> float | None:
        payda = self.rota_etkilendi
        # Değişmez: her açılan döngü ya kapandı ya bekliyor.
        dogrula(self.rota_kurtarildi + len(self._bekleyen) == payda,
                "kopma döngüsü muhasebesi ayrıştı — kapanan + bekleyen ≠ açılan")
        if payda == 0:
            return None
        return self.rota_kurtarildi / payda

    def kapanmamis_kopma(self) -> int:
        """Beyan edilip hiç kurtarılmamış kopmalar.

        Süreleri bilinmediği için Δ ortalamasına girmezler, sayıları
        raporlanır.
        """
        return len(self._bekleyen)
