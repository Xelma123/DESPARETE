"""
DESPARETE 6 · ortak biçim: değerler, bayraklar ve ortak birimler.

Yeni tasarımın kodu (`v2/18-YENI-TASARIM.md`, kâğıtlar `v2/bilesen/B1`…`B7`).
Değerler, bayraklar ve ortak birimler YALNIZ `v2/bilesen/00-DIZIN.md`de
tanımlıdır; bu dosya onların kod karşılığıdır ve adlar aynıdır. İletilerin
biçimi B6'nındır (`desparete6_kontrol`; `18` §1.4 sözleşme 6).

🔒 Yalnız izinli standart kütüphaneyi içe aktarır (`tests2/test_kosum.py`'nin
izin listesi). Simülatöre hiçbir yoldan ulaşmaz.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, fields

__all__ = ["INF", "Degerler", "Bayraklar", "TAM", "KATMANSIZ", "BITSIZ",
           "GONDERICISIZ", "HARICSIZ", "PROFILLER", "sira_artir",
           "sira_farki", "sira_yeni_mi", "MALIYET_SONSUZ", "MALIYET_TAVAN",
           "maliyet_tamsayi", "maliyet_topla", "aralikta", "kesisim_suresi",
           "ust_ile_kes", "UYANDIRMA_EN_KISA_S"]

INF = math.inf

# "Hemen" ve "en kısa gecikmeli" uyandırma (B6 kural 4, 8, 13; B7 kural 3).
# Kâğıtlar sayı vermez: simülatörün alt sınırı bir MAC yuvasıdır (`13`
# §03.5; 802.11b'de 20 µs). 1 ms bu sınırın üstündedir ve önceki iki
# gerçeklemenin değeridir (`protokoller/desparete5_selam.py`,
# `protokoller/babel.py`). Kodlamada netleştirme (29 Kasım): `00-DIZIN`
# "Donmadan sonraki değişiklikler".
UYANDIRMA_EN_KISA_S = 1e-3


# ==========================================================================
# Değerler — `00-DIZIN` "Değerler (tek yer)"; 54 değer, adlar birebir
# ==========================================================================
@dataclass(frozen=True, slots=True)
class Degerler:
    """Bütün değerler. Kaynağı, gerekçesi, küçük ve büyük olursa ne olacağı
    ve taranıp taranmayacağı `00-DIZIN`'in değer tablosundadır; burada
    yalnız kuralın atfı durur."""

    # --- B1 · komşu ve bağın ölçüsü (11) ----------------------------------
    N_SELAM: int = 16                 # B1/11
    SELAM_SAKLA: int = 128            # B1/6
    ZAMAN_ASIMI_KATSAYI: float = 1.5  # B1/4–5 (× a)
    ARALIK_EN_AZ: float = 0.01        # B1/4 (s)
    BOSLUK_EN_COK: int = 64           # B1/4 (selam)
    ORNEK_EN_AZ: int = 4              # B1/17
    DF_UNUT_S: float = 30.0           # B1/12
    T_SILME: float = 30.0             # B1/3
    VERI_PENCERE: int = 16            # B1/14 (kayıt)
    VERI_PENCERE_S: float = 30.0      # B1/14
    VERI_SAKLA: int = 64              # B1/9 (kayıt)
    # --- B2 · karıştırma kanıtı (13) --------------------------------------
    TIK_S: float = 1.0                # B2/1
    ED_ESIK: float = 0.55             # B2/2 (kanal meşgul payı)
    G_ALFA: float = 0.4               # B2/5
    G_BETA: float = 0.6               # B2/5
    G_GIRIS: int = 2                  # B2/6 (ardışık saniye)
    G_CIKIS: int = 1                  # B2/6 (ardışık saniye)
    CBAR_SANIYE: int = 30             # B2/4 (işaretsiz saniye)
    CBAR_ED_ESIK: float = 0.62        # B2/4 (kanal meşgul payı)
    KAYIP_PENCERE_S: float = 4.0      # B2/3
    TANIDIK_S: float = 16.0           # B2/3
    GK_DENEME: int = 7                # B2/12
    GK_ARDISIK: int = 3               # B2/12
    KANIT_SAKLA: int = 128            # B2/8, 10, 12 (aralık ya da olay)
    # --- B3 · bağın durumu (5) --------------------------------------------
    MALIYET_BIRIM: int = 64           # B3/2 (1 ETX = 64 birim)
    KANIT_OMUR_S: float = 5.0         # B3/6–7
    VERI_YOK_N: int = 4               # B3/7 (kayıt)
    BILDIRIM_PAYI_S: float = 3.0      # B3/9
    HARIC_UST_S: float = 30.0         # B3/9–10 · B4/4
    # --- B4 · yol (13) ----------------------------------------------------
    ILAN_OMUR_KAT: float = 3.5        # B4/4 (× a)
    SURE_ISTEK_PAYI: float = 1.0      # B4/4a (× a)
    TERCIH_FARKI: int = 128           # B4/10a (birim; 2 ETX)
    DUZ_S: float = 6.0                # B4/6
    YOK_SAYMA_S: float = 5.0          # B4/10, 10a
    ISTEK_YINELEME: int = 3           # B4/11
    ISTEK_ARALIK_S: float = 0.5       # B4/11
    ISTEK_ARA_S: float = 5.0          # B4/11
    ISTEK_ANIMSA_S: float = 4.0       # B4/12
    ISTEK_BASTIRMA_S: float = 1.0     # B4/12
    ISTEK_ATLAMA: int = 64            # B4/12
    FD_UNUT_S: float = 180.0          # B4/9
    TUR_BASLANGIC: int = 1            # B4/13
    # --- B6 · kontrol iletileri (8) ---------------------------------------
    I_MIN: float = 0.5                # B6/4–5, 8
    I_MAX: float = 2.0                # B6/5
    ARALIK_PAYI: float = 1.1          # B6/6
    TITRESIM_ORANI: float = 0.1       # B6/9
    SELAM_ARASI_EN_AZ: float = 0.5    # B6/8 (= `I_MIN`)
    ILAN_ESIGI: float = 0.15          # B6/7
    ARALIK_BIRIMI_S: float = 0.01     # B6/1, 6
    ORAN_OLCEK: int = 255             # B6/1
    # --- B7 · bekletme ve komut (4) ---------------------------------------
    TUTMA_EN_COK_S: float = 1.0       # B7/1–2
    YENIDEN_SOR_S: float = 0.5        # B7/3
    IZ_TAZELIK_S: float = 3.0         # B7/8
    BEKLEME_KAYIT_PAYI_S: float = 1.0  # B7/5

    def __post_init__(self) -> None:
        for f in fields(self):
            v = getattr(self, f.name)
            if isinstance(v, bool) or not isinstance(v, (int, float)) \
                    or not math.isfinite(v) or v <= 0:
                raise ValueError(f"{f.name}: pozitif sonlu sayı olmalı ({v!r})")
        for ad in ("N_SELAM", "SELAM_SAKLA", "BOSLUK_EN_COK", "ORNEK_EN_AZ",
                   "VERI_PENCERE", "VERI_SAKLA", "G_GIRIS", "G_CIKIS",
                   "CBAR_SANIYE", "GK_DENEME", "GK_ARDISIK", "KANIT_SAKLA",
                   "MALIYET_BIRIM", "VERI_YOK_N", "TERCIH_FARKI",
                   "ISTEK_YINELEME", "ISTEK_ATLAMA", "TUR_BASLANGIC",
                   "ORAN_OLCEK"):
            if not isinstance(getattr(self, ad), int):
                raise ValueError(f"{ad}: tamsayı olmalı")
        if self.SELAM_SAKLA < self.N_SELAM:
            raise ValueError("`SELAM_SAKLA` en az `N_SELAM` olmalı")
        if self.VERI_SAKLA < self.VERI_PENCERE:
            raise ValueError("`VERI_SAKLA` en az `VERI_PENCERE` olmalı")
        if self.I_MAX < self.I_MIN:
            raise ValueError("`I_MAX` en az `I_MIN` olmalı")
        if self.SURE_ISTEK_PAYI >= self.ILAN_OMUR_KAT:
            raise ValueError("`SURE_ISTEK_PAYI` `ILAN_OMUR_KAT`'tan küçük olmalı")

    @classmethod
    def adlar(cls) -> tuple[str, ...]:
        return tuple(f.name for f in fields(cls))

    def degerler(self) -> tuple:
        return tuple(getattr(self, ad) for ad in self.adlar())


# ==========================================================================
# Bayraklar — `00-DIZIN` "Bayraklar ve sınıflar"
# ==========================================================================
@dataclass(frozen=True, slots=True)
class Bayraklar:
    """Açık = mekanizma çalışır. Kapalıyken davranış `00-DIZIN`'in bayrak
    tablosunun "kapalıyken" sütunu ve kâğıtların §10'udur.

    🔒 Grup kapalıyken alt bayraklar ETKİSİZDİR (`00-DIZIN`, B2 §10); bu
    yüzden kurallar ham alanı değil `*_etkin` özelliklerini okur. Ham alanlar
    koşu kimliğine olduğu gibi girer."""

    # karıştırmaya karşı (grup ve alt bayrakları)
    karistirma_katmani: bool = True   # B2 1–9, 14, 17 · B3 5–6, 8 · B4 4 (yaş), 14
    alici_bildirimi: bool = True      # B2 9–11
    gonderici_kaniti: bool = True     # B2 12–13
    haric_aralik: bool = True         # B3 9–10
    # genel
    veri_yok: bool = True             # B3 7
    duzgun_gecis: bool = True         # B4 5–6
    ilan_omru: bool = True            # B4 4
    sure_istegi: bool = True          # B4 4a
    tercih_istegi: bool = True        # B4 10a
    uyarlanir_aralik: bool = True     # B6 5
    bekletme: bool = True             # B7 1–5

    def __post_init__(self) -> None:
        for f in fields(self):
            if not isinstance(getattr(self, f.name), bool):
                raise ValueError(f"{f.name}: bayrak bool olmalı")

    @property
    def katman_etkin(self) -> bool:
        return self.karistirma_katmani

    @property
    def bit_etkin(self) -> bool:
        return self.karistirma_katmani and self.alici_bildirimi

    @property
    def gonderici_etkin(self) -> bool:
        return self.karistirma_katmani and self.gonderici_kaniti

    @property
    def haric_etkin(self) -> bool:
        return self.karistirma_katmani and self.haric_aralik

    @property
    def sure_istegi_etkin(self) -> bool:
        """B4 §10: `ilan_omru` kapalıyken dolacak bir süre yoktur, 4a da
        çalışmaz."""
        return self.ilan_omru and self.sure_istegi

    @classmethod
    def adlar(cls) -> tuple[str, ...]:
        return tuple(f.name for f in fields(cls))

    def degerler(self) -> tuple[bool, ...]:
        return tuple(getattr(self, ad) for ad in self.adlar())


# Büyük ölçümün kolları (`arsiv/teshis/faz5_3_buyuk_olcum_2026-11-28/
# beklenti.md` "Kollar"): tam sürüm, kapı kolu ve katmanın üç alt bayrağı.
TAM = Bayraklar()
KATMANSIZ = Bayraklar(karistirma_katmani=False)
BITSIZ = Bayraklar(alici_bildirimi=False)
GONDERICISIZ = Bayraklar(gonderici_kaniti=False)
HARICSIZ = Bayraklar(haric_aralik=False)
PROFILLER: dict[str, Bayraklar] = {
    "tam": TAM, "katmansiz": KATMANSIZ, "bitsiz": BITSIZ,
    "gondericisiz": GONDERICISIZ, "haricsiz": HARICSIZ}


# ==========================================================================
# Ortak birimler — `00-DIZIN` "Ortak birimler"
# ==========================================================================
def sira_artir(s: int, n: int = 1) -> int:
    """16 bitlik sıra numarası, modüler."""
    return (s + n) & 0xFFFF


def sira_farki(yeni: int, eski: int) -> int:
    """(yeni − eski) mod 2^16, [−32768, 32767] aralığına çevrilmiş."""
    f = (yeni - eski) & 0xFFFF
    return f - 0x10000 if f >= 0x8000 else f


def sira_yeni_mi(a: int, b: int) -> bool:
    """a, b'den yeni mi (modüler karşılaştırma)."""
    return sira_farki(a, b) > 0


MALIYET_SONSUZ = 0xFFFF       # B3 kural 2: ∞
MALIYET_TAVAN = 0xFFFE        # B3 kural 2: sonlu maliyetin doyduğu değer
# Kayan nokta payı: E tam bir 1/64'ün katıyken (ör. E = 1,0) 1/(d_f · d_r)
# hesabının artığı yukarı yuvarlamayı bir birim büyütmesin. Ölçüye etkisi
# 1/64 ETX'in milyarda birinden küçüktür.
_YUVARLAMA_PAYI = 1e-9


def maliyet_tamsayi(E: float, birim: int) -> int:
    """B3 kural 2: M = min(⌈birim · E⌉, 0xFFFE); E = ∞ ise 0xFFFF."""
    if not math.isfinite(E):
        return MALIYET_SONSUZ
    return min(math.ceil(birim * E - _YUVARLAMA_PAYI), MALIYET_TAVAN)


def maliyet_topla(a: int, b: int) -> int:
    """B4 kural 2: tamsayı toplam, 0xFFFE'de doyar; biri ∞ ise ∞."""
    if a >= MALIYET_SONSUZ or b >= MALIYET_SONSUZ:
        return MALIYET_SONSUZ
    return min(a + b, MALIYET_TAVAN)


def aralikta(t: float, araliklar) -> bool:
    """t kapalı aralıklardan birine düşüyor mu ([başlangıç, bitiş]; bitiş ∞
    olabilir; B1 kural 10)."""
    for b, s in araliklar:
        if b <= t <= s:
            return True
    return False


def kesisim_suresi(t0: float, t1: float, araliklar) -> float:
    """[t0, t1] ile aralıkların BİRLEŞİMİNİN kesişim uzunluğu. Aralıklar
    çakışabilir (kendi aralıklarım ile bildirim aralıkları, B3 kural 9); bir
    an iki kez sayılmaz. Yaşın hariç süresi buradan (B1 kural 12, B4 kural 4)."""
    if t1 <= t0:
        return 0.0
    parcalar = sorted((max(b, t0), min(s, t1)) for b, s in araliklar
                      if s > t0 and b < t1)
    toplam = 0.0
    bas = son = None
    for b, s in parcalar:
        if bas is None:
            bas, son = b, s
        elif b <= son:
            son = max(son, s)
        else:
            toplam += son - bas
            bas, son = b, s
    if bas is not None:
        toplam += son - bas
    return toplam


def ust_ile_kes(araliklar, ust_s: float) -> tuple[tuple[float, float], ...]:
    """Her aralık en çok `ust_s` uzunluğunda: [b, s] yerine
    [b, min(s, b + ust_s)] (B3 kural 9, B4 kural 4)."""
    return tuple((b, min(s, b + ust_s)) for b, s in araliklar)
