"""
DESPARETE 6 · B7 · bekletme ve komut (`v2/bilesen/B7-BEKLETME-KOMUT.md`;
kural numaraları kâğıdındır).

B7 iki soruyu cevaplar: yol yokken paket ne kadar tutulur, ne zaman yeniden
sorulur, ne zaman düşer (H1, kısa bekletme); geçitten bir İHA'ya giden komut
hangi komşuya verilir (K1, geri iz). B5'e bu iki cevabı verir; paketi
kendisi göndermez. Cevap B5'ten önce hesaplanır (kural 10; `18` §1.4
sözleşme 1: bu iş için B7 B5'in altında sayılır).

🔒 Yalnız B1'i (silinen komşu), B3'ü (izin komşusunun durumu) ve B4'ü (ardıl
var mı, açlıktan çıkış) okur. Gözlemden paket başlığını (kaynak, hedef,
`kaynak_sira`) ve `cerceve_duyuldu`'da bana adresli veri çerçevesinin
göndereni ile başlığını alır (kabuk verir).
"""

from __future__ import annotations

from dataclasses import dataclass

from protokoller.desparete6_bag import KULLANILMAZ, SON_CARE, BagDurumu
from protokoller.desparete6_bicim import (
    UYANDIRMA_EN_KISA_S, Bayraklar, Degerler, sira_farki)
from protokoller.desparete6_komsu import SILINEN, KomsuTablosu
from protokoller.desparete6_yol import Yol

__all__ = ["GONDER", "BEKLET", "DUSUR", "Cevap", "Bekletme", "ETIKET"]

GONDER, BEKLET, DUSUR = "gonder", "beklet", "dusur"
ETIKET = "b7:"                      # yeniden sorma uyandırmasının etiketi


@dataclass(frozen=True, slots=True)
class Cevap:
    """B7'nin B5'e cevabı (kural 1–2, 4, 8)."""

    eylem: str                   # GONDER · BEKLET · DUSUR
    sonraki: int | None          # komutun sonraki atlaması; telemetride None
    rota_gecersiz: bool          # düşmede: hedef biliniyordu (kural 4)


class _Iz:
    """Geri iz (kural 6): kaynak başına."""

    __slots__ = ("komsu", "sira", "an", "gecerli")

    def __init__(self, komsu: int, sira: int, an: float) -> None:
        self.komsu = komsu
        self.sira = sira
        self.an = an
        self.gecerli = True


class Bekletme:
    """B7."""

    __slots__ = ("kimlik", "gecit", "d", "b", "_ilk", "_iz", "_komut_bilinen",
                 "_tel_bilinen", "_hemen", "_plan_t", "_nesil",
                 "_son_olay_no", "sayac")

    def __init__(self, kimlik: int, gecit: int, d: Degerler,
                 b: Bayraklar) -> None:
        self.kimlik = kimlik
        self.gecit = gecit
        self.d = d
        self.b = b
        # İlk bekletme anı (kural 1): (kaynak, kaynak_sira) → (an, hedef, telemetri)
        self._ilk: dict[tuple[int, int], tuple[float, int, bool]] = {}
        self._iz: dict[int, _Iz] = {}
        self._komut_bilinen: set[int] = set()   # izi bir kez öğrenilen hedefler
        self._tel_bilinen = False               # B4 bir kez ardıl kurdu mu
        self._hemen = False                     # kural 3: yol geldi, hemen sor
        self._plan_t: float | None = None       # yeniden sorma planı (kural 3)
        self._nesil = 0
        self._son_olay_no = 0
        self.sayac: dict[str, float] = {k: 0 for k in (
            "tel_gonderilen", "tel_bekletilen", "tel_bekleyip_giden",
            "tel_suresi_dolan", "tel_dusen", "komut_gonderilen",
            "komut_izi_s", "komut_bekletilen", "komut_bekleyip_giden",
            "komut_suresi_dolan", "komut_dusen", "dusen_rota_gecersiz",
            "dusen_hedef_yok", "iz_ogrenilen", "iz_gecersiz",
            "hemen_sorma", "kayit_temizlenen")}
        self.sayac["bekleme_toplam_s"] = 0.0

    # ==================================================================
    # Gözlem — kabuk çağırır
    # ==================================================================
    def cerceve_duyuldu(self, t: float, gonderen: int, tur: str,
                        hedef: int | None, kaynak: int | None,
                        paket_hedef: int | None,
                        kaynak_sira: int | None) -> None:
        """Kural 6 ve 11 (niyetsiz kanca): bana adresli, hedefi geçit olan bir
        telemetri çerçevesi geldiyse (kaynak ben değilken) ve paketin sırası
        izdekinden yeniyse iz[kaynak] ← (gönderen, sıra, şimdi). Geçit de izi
        kendisine gelen telemetriden öğrenir."""
        if (tur != "veri" or hedef != self.kimlik or kaynak is None
                or paket_hedef != self.gecit or kaynak == self.kimlik):
            return
        iz = self._iz.get(kaynak)
        if iz is not None and sira_farki(kaynak_sira, iz.sira) <= 0:
            return
        self._iz[kaynak] = _Iz(gonderen, kaynak_sira, t)
        self._komut_bilinen.add(kaynak)
        self.sayac["iz_ogrenilen"] += 1
        # Bekleyen bir komutun hedefine iz doğduysa bir sonraki niyetli
        # kancada hemen yeniden sorulur (kural 3, 6).
        if any(not tel and h == kaynak for _, h, tel in self._ilk.values()):
            self._hemen = True

    def guncelle(self, t: float, b1: KomsuTablosu, b4: Yol) -> None:
        """Her niyetli kancada, B4'ten sonra ve B5'ten önce: kural 7 (silinen
        komşunun izi geçersiz), açlıktan çıkış (kural 3), kaydın temizlenmesi
        (kural 5) ve telemetride "hedef biliniyor" (kural 4)."""
        d = self.d
        for no, tur, j in b1.olaylar(self._son_olay_no):
            self._son_olay_no = no
            if tur == SILINEN:
                for iz in self._iz.values():
                    if iz.komsu == j and iz.gecerli:
                        iz.gecerli = False
                        self.sayac["iz_gecersiz"] += 1
        if b4.ardil is not None:
            self._tel_bilinen = True
            if b4.ardil_degisti and b4.onceki_ardil is None and self._ilk:
                self._hemen = True                      # açlıktan çıkış
        sinir = d.TUTMA_EN_COK_S + d.BEKLEME_KAYIT_PAYI_S
        for k in [k for k, v in self._ilk.items() if t - v[0] > sinir]:
            del self._ilk[k]
            self.sayac["kayit_temizlenen"] += 1

    # ==================================================================
    # Cevap (kural 1–2, 4, 8): `sonraki_atlama` kancasında, B5'ten önce
    # ==================================================================
    def cevap(self, t: float, kaynak: int, hedef: int, kaynak_sira: int,
              b3: BagDurumu, b4: Yol) -> Cevap:
        d = self.d
        telemetri = hedef == self.gecit
        if telemetri:
            sonraki = None
            yol = b4.ardil is not None
            biliniyor = self._tel_bilinen
            on = "tel"
        else:
            sonraki = self.komut_sonraki(t, hedef, b3)
            yol = sonraki is not None
            biliniyor = hedef in self._komut_bilinen
            on = "komut"
        anahtar = (kaynak, kaynak_sira)
        if yol:
            ilk = self._ilk.pop(anahtar, None)
            if ilk is not None:
                self.sayac[f"{on}_bekleyip_giden"] += 1
                self.sayac["bekleme_toplam_s"] += t - ilk[0]
            self.sayac[f"{on}_gonderilen"] += 1
            if not telemetri and b3.durum(sonraki) == SON_CARE:
                self.sayac["komut_izi_s"] += 1
            return Cevap(GONDER, sonraki, False)
        if not self.b.bekletme:                         # H3: hemen düşer
            return self._dusur(on, biliniyor)
        ilk = self._ilk.get(anahtar)
        if ilk is None:                                 # kural 1
            self._ilk[anahtar] = (t, hedef, telemetri)
            self.sayac[f"{on}_bekletilen"] += 1
            return Cevap(BEKLET, None, False)
        if t - ilk[0] >= d.TUTMA_EN_COK_S:              # kural 2 (eşitlik dâhil)
            del self._ilk[anahtar]
            self.sayac[f"{on}_suresi_dolan"] += 1
            return self._dusur(on, biliniyor)
        return Cevap(BEKLET, None, False)

    def komut_sonraki(self, t: float, hedef: int,
                      b3: BagDurumu) -> int | None:
        """Kural 8: iz var, `IZ_TAZELIK_S` içinde ve gösterdiği komşu
        KULLANILMAZ değilse o komşu. Son çaredeki (S) komşuya da gider."""
        iz = self._iz.get(hedef)
        if iz is None or not iz.gecerli or t - iz.an > self.d.IZ_TAZELIK_S:
            return None
        if b3.durum(iz.komsu) == KULLANILMAZ:
            return None
        return iz.komsu

    def biliniyor(self, hedef: int) -> bool:
        """Kural 4: hedef bu düğümde daha önce biliniyor muydu."""
        if hedef == self.gecit:
            return self._tel_bilinen
        return hedef in self._komut_bilinen

    def _dusur(self, on: str, biliniyor: bool) -> Cevap:
        self.sayac[f"{on}_dusen"] += 1
        self.sayac["dusen_rota_gecersiz" if biliniyor
                   else "dusen_hedef_yok"] += 1
        return Cevap(DUSUR, None, biliniyor)

    # ==================================================================
    # Kural 3: yeniden sorma (olay sırasının 6. adımı)
    # ==================================================================
    def uyandirma(self, t: float) -> tuple[float, str] | None:
        """Kurulacak uyandırma (gecikme, etiket) ya da `None`.
        - Yol gelince (açlıktan çıkış ya da bekleyen komutun hedefine taze
          iz) en kısa gecikmeyle;
        - tamponda paket varken her `YENIDEN_SOR_S`'de bir.
        Plan nesil numaralıdır; daha erken bir plan varken yenisi kurulmaz;
        plan dolunca paket kaldıysa bir sonraki kurulur."""
        if not self._ilk:
            self._hemen = False
            return None
        if self._hemen:
            self._hemen = False
            self.sayac["hemen_sorma"] += 1
            gecikme = UYANDIRMA_EN_KISA_S
        else:
            gecikme = self.d.YENIDEN_SOR_S
        if self._plan_t is not None and t < self._plan_t <= t + gecikme:
            return None
        self._nesil += 1
        self._plan_t = t + gecikme
        return gecikme, f"{ETIKET}{self._nesil}"

    def uyandi(self, etiket: str) -> None:
        """Plan doldu (güncel nesil). Tampon simülatörce dökülür."""
        if etiket == f"{ETIKET}{self._nesil}":
            self._plan_t = None

    @property
    def bekleyen_var(self) -> bool:
        return bool(self._ilk)
