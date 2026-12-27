"""Gözlem penceresi: bir düğümün karar anında görebildikleri.

  1. Dondurulmuştur, protokol gördüğünü değiştiremez.
  2. Simülatöre geri referans taşımaz; `Topoloji`, `Kanal`, `Konfig`, `Paket`
     gibi kâhin tiplere buradan ulaşılamaz (yüzey taraması testi).
  3. Alanlar aşağıdaki izin listesindedir; yeni alan eklemek testi kırar.

`saat_s` düğümün kendi saatidir (`YerelZaman`), küresel zaman değildir. Ofset
(±0,5 s) ve sapma (20 ppm) yüzünden 40 düğümde en büyük ayrışma 915 ms ölçüldü.

Komşunun hızı, yönü ya da konumu pencerede yoktur. Bunları isteyen protokol
`beacon_yuku` ile taşır, `bildirdigi_yuk`tan okur ve bayt bedelini öder.

`bildirdigi_gurultu_w` ve `bildirdigi_kuyruk`, komşu bunları beacon'a
koymadıysa `None`dur; sıfır ölçülmüş bir değerdir.

Paketin doğum anı (`dogum_s`) pencerede yoktur; farklı saatli iki düğüm onu
karşılaştırıp saat farkını bedelsiz öğrenebilirdi.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from sim2.cekirdek.saat import YerelZaman

__all__ = [
    "KomsuKaydi", "PaketGorunumu", "Gozlem",
    "IZINLI_GOZLEM_ALANLARI", "IZINLI_KOMSU_ALANLARI",
    "IZINLI_PAKET_ALANLARI", "YASAK_TIPLER",
]


@dataclass(frozen=True, slots=True)
class KomsuKaydi:
    """Bir komşu hakkında beacon'dan öğrenilenler.

    Kaydın olması komşunun şu an ulaşılabilir olduğunu göstermez. `yas_s()` ham
    yaşı verir, tazelik eşiğini protokol koyar.
    """

    dugum: int
    son_duyulma_s: YerelZaman     # alıcının kendi saatine göre
    duyulan_beacon: int
    # Beacon'ın taşıdığı alanlar; her birinin bayt bedeli vardır. `None`,
    # komşunun bu değeri bildirmediğini gösterir.
    bildirdigi_gurultu_w: float | None
    bildirdigi_kuyruk: int | None
    # Protokolün beacon'a kendi koyduğu alanlar (dondurulmuş, sıralı demet).
    bildirdigi_yuk: tuple[tuple[str, object], ...] = ()

    def yas_s(self, simdi_s: YerelZaman) -> float:
        """Bilginin yaşı, düğümün kendi saatine göre."""
        return float(simdi_s) - float(self.son_duyulma_s)


@dataclass(frozen=True, slots=True)
class PaketGorunumu:
    """Paketin başlığında yazan alanlar.

    `(kaynak, kaynak_sira)` paketi tanır. Küresel paket kimliği verilmez; iki
    kimliğin farkı bütün ağın ürettiği paket sayısını ele verirdi (`v2/05`
    §3.3, K-157).
    """

    hedef: int
    kaynak: int
    ttl: int
    atlama_sayisi: int
    bayt: int
    kaynak_sira: int
    # Kaynak rotası (K-232, DSR ailesi): başlıkta yazan ara düğümler. Rota
    # taşımayan protokolde boş.
    rota: tuple[int, ...] = ()


@dataclass(frozen=True, slots=True)
class Gozlem:
    """Bir düğümün bir karar anında görebildikleri."""

    # --- kimlik ve zaman ---
    dugum: int
    saat_s: YerelZaman            # kendi saati, senkron değil

    # --- kendi donanımının ölçtükleri ---
    olculen_gurultu_w: float
    kanal_mesgul_mu: bool
    kuyruk_uzunlugu: int
    kuyruk_kapasitesi: int

    # --- iletim geçmişi ---
    # Kendi son denemesinin sonucu; bayt bedeli yoktur.
    son_iletim_sonucu: str | None      # "onay" | "zaman_asimi" | None
    son_iletim_hedefi: int | None
    gonderilen_bayt: int
    alinan_bayt: int

    # --- komşular: yalnız beacon'dan ---
    komsular: tuple[KomsuKaydi, ...] = field(default_factory=tuple)

    # --- taşınan paket ---
    paket: PaketGorunumu | None = None

    # --- kendi GPS/INS'i ve telsiz sayaçları (K-179) ---
    # Otopilotun ve telsizin verdikleri (`v2/05` §3.1a): kendi konumu ve hızı
    # (hatalı), CCA'nın meşgul kaldığı toplam süre, gövdesi çözülemeyen ve
    # başarıyla çözülen çerçeve sayıları. `mesgul_sure_s` yalnız
    # `kanal_dolulugu_ister` diyen protokole verilir, ötekinde `None`dur.
    kendi_konum: tuple[float, float, float] | None = None
    kendi_hiz: tuple[float, float, float] | None = None
    mesgul_sure_s: float | None = None
    phy_hata: int = 0
    alinan_cerceve: int = 0

    def komsu(self, dugum: int) -> KomsuKaydi | None:
        for k in self.komsular:
            if k.dugum == dugum:
                return k
        return None

    @property
    def kuyruk_doluluk(self) -> float:
        return self.kuyruk_uzunlugu / self.kuyruk_kapasitesi


# --- izin verilen yüzey ---
# Listede olmayan bir alan eklenirse yüzey testi kırılır.
IZINLI_GOZLEM_ALANLARI: frozenset[str] = frozenset({
    "dugum", "saat_s",
    "olculen_gurultu_w", "kanal_mesgul_mu",
    "kuyruk_uzunlugu", "kuyruk_kapasitesi",
    "son_iletim_sonucu", "son_iletim_hedefi",
    "gonderilen_bayt", "alinan_bayt",
    "komsular", "paket",
    # kendi GPS/INS'i ve telsiz sayaçları (K-179)
    "kendi_konum", "kendi_hiz", "mesgul_sure_s", "phy_hata", "alinan_cerceve",
})

IZINLI_KOMSU_ALANLARI: frozenset[str] = frozenset({
    "dugum", "son_duyulma_s", "duyulan_beacon",
    "bildirdigi_gurultu_w", "bildirdigi_kuyruk",
    "bildirdigi_yuk",
})

IZINLI_PAKET_ALANLARI: frozenset[str] = frozenset({
    "hedef", "kaynak", "ttl", "atlama_sayisi", "bayt", "kaynak_sira",
    "rota",                                             # K-232
})

# Gözlem penceresinden ulaşılamaması gereken kâhin tipler.
YASAK_TIPLER: tuple[str, ...] = (
    # dünya ve yapılandırma
    "Konfig", "Topoloji", "Anlik", "Mobilite", "GaussMarkov3B",
    "GorevTabanli3B", "Kutu",
    # kanal
    "Kanal", "Yayilim", "Sonumleme", "Girisim", "Ortam", "Iletim",
    "Karistirici", "Cerceve",
    # MAC
    "AliciZinciri", "AlimSonucu", "Dcf", "DcfZamanlari",
    # çekirdek ve ölçüm
    "Saatler", "Akislar", "OlayKuyrugu", "KorunumDefteri", "Sayaclar",
    "Kahin", "Paket", "Kuyruk", "TrafikUreteci",
)
