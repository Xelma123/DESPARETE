

from __future__ import annotations

from dataclasses import dataclass, replace

from sim2.cekirdek.degismezler import dogrula

__all__ = ["Paket", "PaketSayaci"]


@dataclass(frozen=True, slots=True)
class Paket:
    """Tek bir veri paketi. Kimliği koşu boyunca değişmez."""

    kimlik: int
    akis_kimligi: int
    kaynak: int
    hedef: int
    dogum_s: float
    boyut_bayt: int
    ttl_kalan: int
    kaynak_sira: int = 0
    kopya: int = 0
    rota: tuple[int, ...] = ()

    def __post_init__(self) -> None:
        dogrula(self.kaynak != self.hedef,
                "paketin kaynağı ve hedefi aynı olamaz")
        dogrula(self.boyut_bayt > 0, "paket boyutu pozitif olmalı")
        dogrula(self.ttl_kalan >= 0, "TTL negatif olamaz")
        dogrula(self.kaynak_sira >= 0, "kaynak sırası negatif olamaz")
        dogrula(self.kopya >= 0, "kopya numarası negatif olamaz")
        dogrula(len(set(self.rota)) == len(self.rota),
                "kaynak rotası bir düğümü iki kez içeremez")

    # ------------------------------------------------------------------
    def ttl_azalt(self) -> "Paket":
        """TTL'i bir azaltılmış YENİ paket — kimlik aynı kalır.

        Yerinde değiştirmek yerine yeni nesne: paket dondurulmuş olduğu için
        bir katman ötekinin gördüğü TTL'i sessizce değiştiremez.
        """
        dogrula(self.ttl_kalan > 0, "TTL tükenmiş paketin TTL'i azaltılamaz")
        return replace(self, ttl_kalan=self.ttl_kalan - 1)

    @property
    def ttl_tukendi_mi(self) -> bool:
        return self.ttl_kalan <= 0

    def gecikme_s(self, teslim_ani_s: float) -> float:
        """Uçtan uca gecikme — DOĞUMDAN teslime.

        Kuyruğa giriş anından değil: kuyrukta beklemek gecikmenin parçasıdır
        ve onu dışarıda bırakmak yükü gizler.
        """
        dogrula(teslim_ani_s >= self.dogum_s,
                "teslim anı doğumdan önce olamaz")
        return teslim_ani_s - self.dogum_s


class PaketSayaci:
    """Koşu boyunca artan benzersiz paket kimliği.

    🔒 Tek örnek: iki sayaç olsaydı iki paket aynı kimliği taşıyabilir ve
    teslim defteri sessizce yanlış sayardı.
    """

    __slots__ = ("_sonraki",)

    def __init__(self) -> None:
        self._sonraki = 0

    def yeni(self) -> int:
        kimlik = self._sonraki
        self._sonraki += 1
        return kimlik

    @property
    def uretilen_toplam(self) -> int:
        return self._sonraki
