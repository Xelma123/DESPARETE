"""Trafik: sabit bit hızlı (CBR) akışlar, yere toplama (birincil) ve eşler
arası.

Yere toplamada her düğümden geçide telemetri (1 pkt/s, 512 B) ve geçitten
birkaç düğüme komut (0,25 pkt/s) gider. Eşler arasında 10 akış, akış başına 4
pkt/s vardır. İki desenin de toplam yükü 40 pkt/s'dir (K-126).

Bütün doğum anları kurulumda hesaplanır, koşu sırasında trafik için rastgele
sayı çekilmez. Böylece aynı tohumda her protokol aynı paketleri aynı anlarda
görür.

Eşler arasında kaynak-hedef çiftleri düzgün rastgele seçilir, erişilebilirliğe
göre koşullanmaz. Bir düğüm en çok bir akışta yer alır (`2 × akış_sayısı ≤
düğüm_sayısı`, `Konfig`te denetlenir).

Doğumların kilitlenip her periyotta çarpışmaması için faz akış başına
rastgeledir ve her doğum anına ± `cbr_titresim_s` eklenir.
"""

from __future__ import annotations

from dataclasses import dataclass

from sim2.ag.paket import Paket, PaketSayaci
from sim2.cekirdek.degismezler import dogrula
from sim2.cekirdek.rng import Akislar
from sim2.yapilandirma.konfig import Konfig

__all__ = ["Akis", "Dogum", "TrafikUreteci"]


@dataclass(frozen=True, slots=True)
class Akis:
    """Bir kaynak-hedef çifti ve onun CBR üretimi."""
    kimlik: int
    kaynak: int
    hedef: int


@dataclass(frozen=True, slots=True)
class Dogum:
    """Çizelgelenmiş bir paket doğumu."""
    t_s: float
    akis_kimligi: int


class TrafikUreteci:
    """CBR akışları ve doğum çizelgesi. Kurulumda tam olarak belirlenir."""

    __slots__ = ("konfig", "akislar", "_hizlar", "_cizelge", "_kaynak_sira")

    @staticmethod
    def _yere_toplama(konfig: Konfig, r_cift
                      ) -> tuple[tuple[Akis, ...], tuple[float, ...]]:
        """Geçit dışındaki her düğümden geçide telemetri, geçitten
        `komut_akis_sayisi` düğüme komut (`v2/07` §06.2, §18 Y4).

        Bu desende bir düğüm birden çok akışta yer alabilir: geçit bütün
        telemetrinin hedefi ve komutların kaynağıdır.
        """
        gecit = konfig.gecit
        digerleri = [i for i in range(konfig.dugum_sayisi) if i != gecit]
        akislar = [Akis(kimlik=k, kaynak=i, hedef=gecit)
                   for k, i in enumerate(digerleri)]
        hizlar = [konfig.telemetri_paket_hizi_hz] * len(akislar)
        for hedef in r_cift.sample(digerleri, konfig.komut_akis_sayisi):
            akislar.append(Akis(kimlik=len(akislar), kaynak=gecit, hedef=hedef))
            hizlar.append(konfig.komut_paket_hizi_hz)
        return tuple(akislar), tuple(hizlar)

    def __init__(self, konfig: Konfig, akislar: Akislar) -> None:
        self.konfig = konfig
        # kaynak → sıradaki `kaynak_sira` (K-157). Akış başına değil kaynak
        # başına tutulur; yere toplamada geçit birden çok komut akışının
        # kaynağıdır.
        self._kaynak_sira: dict[int, int] = {}
        r_cift = akislar["trafik_ciftleri"]
        r_zaman = akislar["trafik_zamani"]

        if konfig.trafik_deseni == "yere_toplama":
            self.akislar, self._hizlar = self._yere_toplama(konfig, r_cift)
        else:
            dogrula(2 * konfig.akis_sayisi <= konfig.dugum_sayisi,
                    "her düğüm en çok bir akışta yer alabilir")
            # çiftler: 2N ayrık düğüm, ikişer eşlenir
            secilen = r_cift.sample(range(konfig.dugum_sayisi),
                                    2 * konfig.akis_sayisi)
            self.akislar = tuple(
                Akis(kimlik=n, kaynak=secilen[2 * n], hedef=secilen[2 * n + 1])
                for n in range(konfig.akis_sayisi))
            self._hizlar = (konfig.akis_paket_hizi_hz,) * konfig.akis_sayisi
        for hiz in set(self._hizlar):
            dogrula(2.0 * konfig.cbr_titresim_s < 1.0 / hiz,
                    "titreşim periyodun yarısını aşamaz — doğumlar akış içinde "
                    "sıra değiştirir ve IPDV ölçümü anlamını yitirir")

        # doğum çizelgesi
        cizelge: list[Dogum] = []
        for akis in self.akislar:
            periyot = 1.0 / self._hizlar[akis.kimlik]
            faz = r_zaman.uniform(0.0, periyot)
            k = 0
            while True:
                temel = faz + k * periyot
                if temel >= konfig.olcum_bitis_s:
                    break
                t = temel + r_zaman.uniform(-konfig.cbr_titresim_s,
                                            konfig.cbr_titresim_s)
                if 0.0 <= t < konfig.olcum_bitis_s:
                    cizelge.append(Dogum(t, akis.kimlik))
                k += 1
        # Aynı ana düşen doğumların sırası belirlenimci olsun diye (zaman,
        # akış) ile sıralanır.
        cizelge.sort(key=lambda d: (d.t_s, d.akis_kimligi))
        self._cizelge = tuple(cizelge)

    @property
    def cizelge(self) -> tuple[Dogum, ...]:
        return self._cizelge

    @property
    def toplam_dogum(self) -> int:
        return len(self._cizelge)

    def akis(self, kimlik: int) -> Akis:
        return self.akislar[kimlik]

    def paket_kur(self, dogum: Dogum, sayac: PaketSayaci) -> Paket:
        """Çizelgelenmiş bir doğumdan paket üretir."""
        akis = self.akislar[dogum.akis_kimligi]
        sira = self._kaynak_sira.get(akis.kaynak, 0)
        self._kaynak_sira[akis.kaynak] = sira + 1
        return Paket(kimlik=sayac.yeni(), akis_kimligi=akis.kimlik,
                     kaynak=akis.kaynak, hedef=akis.hedef,
                     dogum_s=dogum.t_s, boyut_bayt=self.konfig.paket_bayt,
                     ttl_kalan=self.konfig.ttl_baslangic, kaynak_sira=sira)

    def sunulan_hiz_hz(self) -> float:
        """Üretilen paket hızı (ilan edilen hızla karşılaştırmak için)."""
        if self.konfig.olcum_bitis_s <= 0.0:
            return 0.0
        return self.toplam_dogum / self.konfig.olcum_bitis_s

    def penceredeki_dogum(self) -> int:
        bas, bitis = self.konfig.olcum_penceresi
        return sum(1 for d in self._cizelge if bas <= d.t_s < bitis)
