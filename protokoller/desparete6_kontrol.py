"""
DESPARETE 6 · B6 · kontrol iletileri (`v2/bilesen/B6-KONTROL-ILETILERI.md`;
kural numaraları kâğıdındır). Kararım Z1, uyarlanır aralık (`18` §2.6).
Kurallar Babel'den (RFC 8966) ve Trickle'dan (RFC 6206) uyarlandı.

B6 kontrol iletilerinin biçimini ve gönderimini tek yerde toplar (sözleşme
6): selam ve tur isteği; selamın uyarlanır aralığı ve onu öne çeken olaylar;
alınan iletinin çözülmesi. Neyin taşınacağına karar vermez: değerler ve
"hemen gönder" olayları B1–B4'ten gelir.

🔒 Yalnız B1'i (yeni komşu olayı), B2'yi (bit ve "bit değişti"), B3'ü
(bildirilecek oran listesi) ve B4'ü (ilan, "hemen gönder", tur istekleri,
kural 4a'nın anı) okur. Selam uyandırmanın anında, o anki bilgiyle kurulur
(kural 10); titreşimi simülatör çeker (`Uyandirma.jitter_s`).
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from sim2.gozlem.kontrol import KontrolIstegi, MesajBicimi, Uyandirma
from protokoller.desparete6_bag import BagDurumu
from protokoller.desparete6_bicim import (
    INF, MALIYET_SONSUZ, UYANDIRMA_EN_KISA_S, Bayraklar, Degerler, sira_artir)
from protokoller.desparete6_kanit import KILIT, KaristirmaKaniti
from protokoller.desparete6_komsu import KomsuTablosu
from protokoller.desparete6_yol import Yol

__all__ = ["SELAM", "TUR_ISTEGI", "ETIKET_SELAM", "ETIKET_SON_TARIH",
           "SelamIcerigi", "KontrolIletileri"]

ADRES_BIT = 8                     # düğüm kimliği < 256 (kabuk denetler)

# Kural 1: sabit alanlar 65 bit (9 bayt), komşu başına 16 bit (2 bayt);
# kapsülleme (64 bayt) simülatörün `cerceve_kur`'undadır.
SELAM = MesajBicimi(
    "D6_SELAM",
    alanlar=(("sira", 16), ("aralik", 16), ("tur", 16), ("maliyet", 16),
             ("bit", 1)),
    tekrarli=(("komsu", ADRES_BIT), ("oran", 8)))
# Kural 2: 24 bit, 3 bayt.
TUR_ISTEGI = MesajBicimi(
    "D6_TUR_ISTEGI", alanlar=(("istenen", 16), ("kalan", 8)))

ETIKET_SELAM, ETIKET_SON_TARIH = "b6s:", "b6t:"
_PAY = 1e-9                        # yuvarlamada kayan nokta payı


@dataclass(frozen=True, slots=True)
class SelamIcerigi:
    """Kural 3: çözülen selam."""

    sira: int
    aralik_s: float
    tur: int
    maliyet: int
    bit: bool
    oran: float | None             # gönderenin benim için bildirdiği oran


class KontrolIletileri:
    """B6."""

    __slots__ = ("kimlik", "d", "b", "I", "sira", "son_selam_t", "_olay",
                 "C_ilan", "tur_ilan", "_plan_t", "_nesil", "_st_t",
                 "_st_nesil", "_basladi", "sayac")

    def __init__(self, kimlik: int, d: Degerler, b: Bayraklar) -> None:
        self.kimlik = kimlik
        self.d = d
        self.b = b
        self.I = d.I_MIN if b.uyarlanir_aralik else d.I_MAX     # kural 4–5
        self.sira = 0
        self.son_selam_t: float | None = None
        self._olay = False             # son selamdan beri olay oldu mu
        self.C_ilan: int | None = None
        self.tur_ilan: int | None = None
        self._plan_t: float | None = None   # selam planı (kural 13)
        self._nesil = 0
        self._st_t: float | None = None     # son tarih planı (kural 4a'nın anı)
        self._st_nesil = 0
        self._basladi = False
        self.sayac: dict[str, float] = {k: 0 for k in (
            "selam", "olay_selami", "olay_bit", "olay_yeni_komsu",
            "olay_maliyet", "olay_sonsuz_sonlu", "olay_istek",
            "kilitte_kurulan", "istek_coklu", "istek_tek")}
        self.sayac["aralik_toplam_s"] = 0.0

    # ==================================================================
    # Kural 3: alınan iletinin çözülmesi (olay sırasının 2. adımı)
    # ==================================================================
    def selam_coz(self, yuk) -> SelamIcerigi:
        y = dict(yuk)
        oran = None
        for j, r in zip(y["komsu"], y["oran"]):
            if j == self.kimlik:
                oran = r / self.d.ORAN_OLCEK
                break
        return SelamIcerigi(int(y["sira"]), y["aralik"] * self.d.ARALIK_BIRIMI_S,
                            int(y["tur"]), int(y["maliyet"]), bool(y["bit"]),
                            oran)

    @staticmethod
    def istek_coz(yuk) -> tuple[int, int]:
        y = dict(yuk)
        return int(y["istenen"]), int(y["kalan"])

    # ==================================================================
    # Kural 4–10, 13–14: her niyetli kancada, B1–B5'ten sonra
    # ==================================================================
    def adim(self, t: float, b1: KomsuTablosu, b2: KaristirmaKaniti,
             b3: BagDurumu, b4: Yol, etiket: str | None = None) -> list:
        """Bu kancanın niyetleri: selam, tur istekleri, uyandırmalar.
        `etiket`, kanca B6'nın bir uyandırmasıysa onun etiketidir."""
        d, b = self.d, self.b
        niyet: list = []
        selam_zamani = etiket == f"{ETIKET_SELAM}{self._nesil}"
        if etiket == f"{ETIKET_SON_TARIH}{self._st_nesil}":
            self._st_t = None                            # plan doldu
        if not self._basladi:                            # kural 4: açılış
            self._basladi = True
            niyet.append(self._planla(t, t))
        sebepler = self._olaylar(b1, b2, b4)             # kural 7
        if sebepler:
            self._olay = True
            if b.uyarlanir_aralik:
                self.I = d.I_MIN                         # kural 5
            for s in sebepler:
                self.sayac[f"olay_{s}"] += 1
        if selam_zamani:                                 # kural 10
            niyet.append(self._selam_kur(t, b1, b2, b3, b4))
            niyet.append(self._planla(t + self.I, t))    # sonraki planlı selam
        elif sebepler:                                   # kural 8: en kısa ara
            en_erken = (t if self.son_selam_t is None
                        else max(t, self.son_selam_t + d.SELAM_ARASI_EN_AZ))
            if self._plan_t is None or en_erken < self._plan_t:
                niyet.append(self._planla(en_erken, t))
        for x in b4.istekler:                            # kural 2, 9
            coklu = x.hedef is None
            niyet.append(KontrolIstegi.kur(
                x.hedef, TUR_ISTEGI,
                {"istenen": x.istenen & 0xFFFF, "kalan": min(int(x.kalan), 255)},
                jitter_s=d.TITRESIM_ORANI * d.ISTEK_ARALIK_S if coklu else 0.0))
            self.sayac["istek_coklu" if coklu else "istek_tek"] += 1
        # Kural 13: kural 4a'nın son tarihi, selam planından önceyse.
        a = b4.sure_istegi_ani(t, b1, b2)
        if (a < INF and self._plan_t is not None and a < self._plan_t
                and a != self._st_t):
            self._st_nesil += 1
            self._st_t = a
            niyet.append(Uyandirma(max(a - t, UYANDIRMA_EN_KISA_S),
                                   f"{ETIKET_SON_TARIH}{self._st_nesil}"))
        return niyet

    # ==================================================================
    # İç işler
    # ==================================================================
    def _olaylar(self, b1: KomsuTablosu, b2: KaristirmaKaniti,
                 b4: Yol) -> set[str]:
        """Kural 7. Olay olmayanlar: tek başına ardıl değişimi, isteği
        karşılamayan tur değişimi, komşunun durum değişimi (B4 ve B3 bunları
        olay diye vermez; maliyeti önemli değiştiriyorlarsa maliyet maddesi)."""
        cikti: set[str] = set()
        for s in b4.hemen:
            cikti.add("sonsuz_sonlu" if s == "sonsuz_sonlu" else "istek")
        # Önemli maliyet değişimi iki sonlu maliyet arasındadır; ∞ ↔ sonlu
        # B4'ün olayıdır (yukarıda), tanıda iki kez sayılmasın.
        _, C = b4.ilan()
        if (self.C_ilan is not None and C != self.C_ilan
                and C < MALIYET_SONSUZ and self.C_ilan < MALIYET_SONSUZ
                and abs(C - self.C_ilan) >= self.d.ILAN_ESIGI * self.C_ilan - _PAY):
            cikti.add("maliyet")
        if b2.bit_degisti:
            cikti.add("bit")
        if b1.yeni_komsular():
            cikti.add("yeni_komsu")
        return cikti

    def _planla(self, hedef_t: float, t: float) -> Uyandirma:
        """Selam planı (kural 13): nesil numaralı; titreşim U(0, 0,1 · I)."""
        self._nesil += 1
        self._plan_t = hedef_t
        return Uyandirma(max(hedef_t - t, UYANDIRMA_EN_KISA_S),
                         f"{ETIKET_SELAM}{self._nesil}",
                         jitter_s=self.d.TITRESIM_ORANI * self.I)

    def _selam_kur(self, t: float, b1: KomsuTablosu, b2: KaristirmaKaniti,
                   b3: BagDurumu, b4: Yol) -> KontrolIstegi:
        """Kural 1, 5, 6, 10: selam o anki bilgiyle kurulur."""
        d, b = self.d, self.b
        if not self._olay and b.uyarlanir_aralik:
            self.I = min(2.0 * self.I, d.I_MAX)          # olaysız: iki katı
        else:
            self.sayac["olay_selami"] += self._olay
        tur, C = b4.ilan()
        liste = b3.oran_listesi(t, b1, b2)
        alan = min(0xFFFF, max(1, math.ceil(
            d.ARALIK_PAYI * self.I / d.ARALIK_BIRIMI_S - _PAY)))
        yuk = {"sira": self.sira, "aralik": alan, "tur": tur & 0xFFFF,
               "maliyet": min(int(C), MALIYET_SONSUZ), "bit": bool(b2.bit),
               "komsu": tuple(j for j, _ in liste),
               "oran": tuple(min(d.ORAN_OLCEK,
                                 int(math.floor(dr * d.ORAN_OLCEK + _PAY)))
                             for _, dr in liste)}
        self.sira = sira_artir(self.sira)
        self.son_selam_t = t
        self.C_ilan, self.tur_ilan = C, tur
        self._olay = False
        self.sayac["selam"] += 1
        self.sayac["aralik_toplam_s"] += self.I
        if b2.durum == KILIT:
            self.sayac["kilitte_kurulan"] += 1
        return KontrolIstegi.kur(None, SELAM, yuk)
