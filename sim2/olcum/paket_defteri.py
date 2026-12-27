"""Paket defteri: doğan ve teslim edilen paketler, gecikmeleri.

Ham listeler (`teslim_gecikmeleri_s`, `teslim_akis_kimlikleri`,
`teslim_dogum_s`) sonuç satırına yazılır; `analiz/` yüzdelikleri bunlardan
yeniden hesaplayıp satırdakilerle karşılaştırır.

Pencere doğuma göredir: bir teslim, paket ölçüm penceresinde doğduysa pencere
ikizine sayılır. `pdr_pencere = pencerede doğup teslim edilen / pencerede
doğan`.

IPDV bir akışın ardışık paketleri arasında tanımlıdır.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Mapping

from sim2.cekirdek.degismezler import dogrula

__all__ = ["TeslimKaydi", "PaketDefteri", "SinifGorunumu"]


@dataclass(frozen=True, slots=True)
class TeslimKaydi:
    """Teslim edilmiş bir paketin ölçüm kaydı."""

    kimlik: int
    akis_kimligi: int
    dogum_s: float
    teslim_s: float

    @property
    def gecikme_s(self) -> float:
        return self.teslim_s - self.dogum_s


@dataclass
class PaketDefteri:
    """Doğum ve teslim kayıtları, paket kimliğiyle.

    Sayaçlar toplamları tutar; yüzdelik ve IPDV için tek tek gecikmeler
    gerekir.
    """

    pencere_bas_s: float
    pencere_bitis_s: float
    _dogum: dict[int, tuple[int, float]] = field(default_factory=dict)
    _teslim: list[TeslimKaydi] = field(default_factory=list)
    _teslim_kimlikleri: set[int] = field(default_factory=set)
    # Düğüm kaybında PDR'nin kohortu (K-182). Doğduğu anda hedefi ölü olan
    # paket PDR'ye girmez; ölüm anları protokolden bağımsız olduğu için her
    # kolda aynı paketler dışarıda kalır. Ölü kaynağın üretemediği paket zaten
    # doğmaz. İkisi de görev teslim oranının paydasındadır (`planlanan`).
    olu_dugumler: set[int] = field(default_factory=set)
    _olu_hedefe_s: list[float] = field(default_factory=list)
    _uretilmeyen_s: list[float] = field(default_factory=list)

    # --- kayıt ---
    def dogdu(self, kimlik: int, akis_kimligi: int, dogum_s: float,
              hedef: int | None = None) -> None:
        dogrula(kimlik not in self._dogum, "aynı paket kimliği iki kez doğdu")
        if hedef is not None and hedef in self.olu_dugumler:
            self._olu_hedefe_s.append(dogum_s)          # kohort dışı (K-182)
            return
        self._dogum[kimlik] = (akis_kimligi, dogum_s)

    def uretilmedi(self, dogum_s: float) -> None:
        """Kaynağı ölü olduğu için doğmayan çizelgeli paket (K-182)."""
        self._uretilmeyen_s.append(dogum_s)

    def teslim_edildi(self, kimlik: int, teslim_s: float) -> None:
        dogrula(kimlik in self._dogum, "doğmamış paket teslim edilemez")
        dogrula(kimlik not in self._teslim_kimlikleri,
                "aynı paket iki kez teslim edilemez — kopya teslim, PDR'yi "
                "1'in üstüne çıkarır ve hata sessiz kalır")
        akis, dogum = self._dogum[kimlik]
        dogrula(teslim_s >= dogum, "teslim doğumdan önce olamaz")
        self._teslim.append(TeslimKaydi(kimlik, akis, dogum, teslim_s))
        self._teslim_kimlikleri.add(kimlik)

    def teslim_edildi_mi(self, kimlik: int) -> bool:
        """Eşi önce varan paket ikinci kez teslim edilmez (D-23, K-231)."""
        return kimlik in self._teslim_kimlikleri

    # --- sorgular ---
    def _penceredeyse(self, dogum_s: float) -> bool:
        return self.pencere_bas_s <= dogum_s < self.pencere_bitis_s

    @property
    def uretilen(self) -> int:
        return len(self._dogum)

    @property
    def pencerede_uretilen(self) -> int:
        return sum(1 for _, d in self._dogum.values() if self._penceredeyse(d))

    @property
    def teslim(self) -> int:
        return len(self._teslim)

    def planlanan(self, yalniz_pencere: bool = False) -> int:
        """Görevin istediği talep: doğan, hedefi ölüyken doğan ve kaynağı ölü
        olduğu için doğmayan paketler (K-182). Kayıp yokken `uretilen`e
        eşittir."""
        if not yalniz_pencere:
            return (self.uretilen + len(self._olu_hedefe_s)
                    + len(self._uretilmeyen_s))
        return (self.pencerede_uretilen
                + sum(1 for d in self._olu_hedefe_s if self._penceredeyse(d))
                + sum(1 for d in self._uretilmeyen_s
                      if self._penceredeyse(d)))

    @property
    def pencerede_teslim(self) -> int:
        return sum(1 for t in self._teslim if self._penceredeyse(t.dogum_s))

    def sinif_sayimi(self, akis_siniflari: Mapping[int, str],
                     yalniz_pencere: bool = False
                     ) -> dict[str, tuple[int, int]]:
        """Akış sınıfı başına `(doğan, teslim)`, kohort doğuma göre (K-171).
        Haritada olmayan akış hatadır."""
        cikti = {s: [0, 0] for s in set(akis_siniflari.values())}
        for akis, dogum in self._dogum.values():
            if yalniz_pencere and not self._penceredeyse(dogum):
                continue
            dogrula(akis in akis_siniflari, "sınıfı bilinmeyen akış")
            cikti[akis_siniflari[akis]][0] += 1
        for t in self.kayitlar(yalniz_pencere):
            cikti[akis_siniflari[t.akis_kimligi]][1] += 1
        return {s: (u, t) for s, (u, t) in cikti.items()}

    def dogumlar(self, yalniz_pencere: bool = False
                 ) -> tuple[tuple[int, int, float], ...]:
        """Doğan paketler: `(kimlik, akış, doğum_s)`, kimliğe göre sıralı.

        `evren_hash` bunu kullanır; sözlük ekleme sırası özeti etkilemez.
        """
        return tuple(sorted(
            (kimlik, akis, dogum)
            for kimlik, (akis, dogum) in self._dogum.items()
            if not yalniz_pencere or self._penceredeyse(dogum)))

    def kayitlar(self, yalniz_pencere: bool = False) -> tuple[TeslimKaydi, ...]:
        if not yalniz_pencere:
            return tuple(self._teslim)
        return tuple(t for t in self._teslim if self._penceredeyse(t.dogum_s))

    def gecikmeler(self, yalniz_pencere: bool = False) -> tuple[float, ...]:
        return tuple(t.gecikme_s for t in self.kayitlar(yalniz_pencere))

    def pencere_kimlik_araligi(self) -> tuple[int, int] | None:
        """Pencerede doğan paketlerin kimlik aralığı; sonuç satırına yazılır.
        """
        kimlikler = [k for k, (_, d) in self._dogum.items()
                     if self._penceredeyse(d)]
        if not kimlikler:
            return None
        return (min(kimlikler), max(kimlikler))

    # --- IPDV ---
    def ipdv(self, yalniz_pencere: bool = False) -> tuple[float, ...]:
        """Akış içi ardışık gecikme farklarının mutlak değeri. Paketler doğum
        sırasına dizilir."""
        akisa_gore: dict[int, list[TeslimKaydi]] = {}
        for t in self.kayitlar(yalniz_pencere):
            akisa_gore.setdefault(t.akis_kimligi, []).append(t)
        cikti: list[float] = []
        for kayitlar in akisa_gore.values():
            kayitlar.sort(key=lambda t: (t.dogum_s, t.kimlik))
            for onceki, simdi in zip(kayitlar, kayitlar[1:]):
                cikti.append(abs(simdi.gecikme_s - onceki.gecikme_s))
        return tuple(cikti)

    # --- ham listeler ---
    def ham_sozluk(self, akis_siniflari: Mapping[int, str] | None = None
                   ) -> dict[str, object]:
        """Sonuç satırının `ham` bölümü. Alanlar sonuç şemasının parçasıdır.

        `dogum_s` evre metriklerinin paydası için pencere değil koşu boyunca
        doğan bütün paketlerin anlarını taşır; `teslim_dogum_s` onun alt
        kümesidir ve `analiz/` bunu denetler. `akis_siniflari` verilirse (yere
        toplama, K-257) `dogum_akis_kimlikleri` (`dogum_s` ile aynı sırada) ve
        `akis_siniflari` (sınıf → sıralı akış kimlikleri) eklenir; eşler arası
        desende ikisi `None`dur.
        """
        kayitlar = self.kayitlar()
        siniflar: dict[str, tuple[int, ...]] | None = None
        dogum_akis: tuple[int, ...] | None = None
        if akis_siniflari is not None:
            siniflar = {s: tuple(sorted(a for a, t in akis_siniflari.items()
                                        if t == s))
                        for s in sorted(set(akis_siniflari.values()))}
            dogum_akis = tuple(a for _, _, a in sorted(
                (d, k, a) for k, a, d in self.dogumlar()))
        return {
            "teslim_kimlikleri": tuple(t.kimlik for t in kayitlar),
            "teslim_gecikmeleri_s": tuple(t.gecikme_s for t in kayitlar),
            "teslim_akis_kimlikleri": tuple(t.akis_kimligi for t in kayitlar),
            "teslim_dogum_s": tuple(t.dogum_s for t in kayitlar),
            # Koşunun tamamında doğan her paketin anı, sıralı. Pencere
            # `kapsam.olcum_penceresi_s` ile süzülerek elde edilir.
            "dogum_s": tuple(sorted(d for _, _, d in self.dogumlar())),
            "pencere_kimlik_araligi": self.pencere_kimlik_araligi(),
            "pencerede_uretilen": self.pencerede_uretilen,
            # Görev teslim oranının paydası ham listeden yeniden üretilebilsin
            # diye (K-182).
            "olu_hedefe_dogum_s": tuple(sorted(self._olu_hedefe_s)),
            "uretilmeyen_dogum_s": tuple(sorted(self._uretilmeyen_s)),
            # yön ayrımı (K-257)
            "dogum_akis_kimlikleri": dogum_akis,
            "akis_siniflari": siniflar,
        }


class SinifGorunumu:
    """Paket defterinin bir akış kümesine süzülmüş, salt okunur görünümü.

    `Evreler` defterden yalnız `dogumlar()` ve `kayitlar()` okur; bu görünüm
    ikisini aynı imzayla verir, böylece sınıf başına dönem oranları bütün
    trafikle aynı kodla hesaplanır (K-257).
    """

    __slots__ = ("_defter", "_akislar")

    def __init__(self, defter: PaketDefteri, akislar: frozenset[int]) -> None:
        self._defter = defter
        self._akislar = frozenset(akislar)

    def dogumlar(self, yalniz_pencere: bool = False
                 ) -> tuple[tuple[int, int, float], ...]:
        return tuple(u for u in self._defter.dogumlar(yalniz_pencere)
                     if u[1] in self._akislar)

    def kayitlar(self, yalniz_pencere: bool = False
                 ) -> tuple[TeslimKaydi, ...]:
        return tuple(t for t in self._defter.kayitlar(yalniz_pencere)
                     if t.akis_kimligi in self._akislar)
