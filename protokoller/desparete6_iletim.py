"""
DESPARETE 6 · B5 · iletim kararı (`v2/bilesen/B5-ILETIM-KARARI.md`; kural
numaraları kâğıdındır). Kararım A, tek yol (`18` §2.5).

Her veri paketi için, paket havaya çıkarken (atlama başına bir kez): hangi
komşuya (telemetride B4'ün ardılı, komutta B7'nin geri izi), şimdi mi (yol
varsa şimdi; yoksa B7'nin kararıyla bekletilir ya da düşer), kopyalı mı
(hayır). Rota durumunu değiştirmez (sözleşme 5). Karıştırma eki yoktur.

🔒 Durum tutmaz (§3); yalnız tanı sayaçları vardır. Kopya, paket başına
sapma, kurtarma ve kaynak rotası yoktur (kural 4): sonuç yalnız `sonraki`,
`beklet` ve düşmenin sebebini taşır.
"""

from __future__ import annotations

from dataclasses import dataclass

from protokoller.desparete6_bekletme import BEKLET, GONDER, Cevap
from protokoller.desparete6_yol import S, Yol

__all__ = ["Sonuc", "Iletim"]


@dataclass(frozen=True, slots=True)
class Sonuc:
    """Simülatöre giden kararın içeriği (kabuk `Karar`a çevirir)."""

    sonraki: int | None
    beklet: bool
    rota_gecersiz: bool          # düşmede `Beyan("rota_gecersiz")`


class Iletim:
    """B5."""

    __slots__ = ("sayac",)

    def __init__(self) -> None:
        self.sayac: dict[str, int] = {k: 0 for k in (
            "tel_ardil_O", "tel_ardil_S", "tel_aclik_beklet",
            "tel_aclik_dusur", "komut_gonder", "komut_beklet",
            "komut_dusur")}

    def karar(self, telemetri: bool, b4: Yol, cevap: Cevap) -> Sonuc:
        """Kural 1–4 (sıra kural 7: B1–B4 ve B7'nin cevabından sonra)."""
        if telemetri:
            if b4.ardil is not None:                    # kural 1
                sinif = next((a.sinif for a in b4.aday_listesi() if a.ardil),
                             None)
                self.sayac["tel_ardil_S" if sinif == S else "tel_ardil_O"] += 1
                return Sonuc(b4.ardil, False, False)
            on = "tel_aclik_"                           # kural 2: B7'nin kararı
        else:
            if cevap.eylem == GONDER and cevap.sonraki is not None:
                self.sayac["komut_gonder"] += 1         # kural 3
                return Sonuc(cevap.sonraki, False, False)
            on = "komut_"
        if cevap.eylem == BEKLET:
            self.sayac[on + "beklet"] += 1
            return Sonuc(None, True, False)
        self.sayac[on + "dusur"] += 1
        return Sonuc(None, False, cevap.rota_gecersiz)
