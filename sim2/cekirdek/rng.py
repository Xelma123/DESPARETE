"""Rastgelelik: iki ayrı mekanizma.

1) Sıralı akışlar (`AKIS_ADLARI`). Durum tutar, çekim sırasına duyarlıdır. Her
   kaynak kendi akışını kullanır; tek akış olsaydı keşif yapan bir protokol
   sonraki bütün çekimleri kaydırır ve protokoller farklı senaryolar görürdü.

Her akış kendi adından tohumlanır (`Random(blake2b(ana_tohum, akış_adı))`), bu
yüzden listeye ad eklemek öteki akışları kaydırmaz. Sırayı bozan şey var olan
bir akıştan fazladan çekim yapmaktır; `protokol_kesif` bu nedenle düğüm başına
alt akış kullanır. Liste değişince `akis_listesi_hash` da değişir; eski
satırlar yenileriyle karşılaştırılamaz.

2) Hash alanları (`HASH_ALANLARI`). Durumsuzdur: çekim `hash(alan, tohum,
   *anahtarlar)` ile yapılır, kaç kez çekildiği önemsizdir. Yeni alan eklemek
   eski çekimleri değiştirmez.

Yeni bir rastgelelik kaynağı önce hash alanı olarak eklenir; sıralı akış yalnız
durum taşımak zorunluysa açılır.
"""

from __future__ import annotations

import hashlib
import math
import random
import struct

import numpy as np

__all__ = [
    "AKIS_ADLARI", "HASH_ALANLARI", "HENUZ_KULLANILMAYAN",
    "Akislar", "hash_cekimi", "normal_cekimi", "blok_anahtari",
    "normal_dizisi",
    "akis_listesi_hash",
]

# --- 1) sıralı akışlar ---
AKIS_ADLARI: tuple[str, ...] = (
    # dünya kurulumu
    "yerlesim",              # düğüm x, y
    "irtifa",                # düğüm z; irtifa bandı bir eksen olduğu için ayrı
    # mobilite: üç yenilik ayrı akışta, güncelleme sırası sonucu etkilemesin
    "mobilite_hiz",
    "mobilite_azimut",
    "mobilite_pitch",
    # görev kolu: müfreze merkezleri, istasyon konumları, üye titreşimi
    "gorev_merkez",
    "gorev_istasyon",
    "gorev_jitter",
    # formasyon kolu: istasyon kayma yönü ve manevra gürültüsü (`v2/07` §18 Y6)
    "formasyon_jitter",
    # saat: düğüm başına ofset ve sapma, kurulumda bir kez
    "saat_ofset",
    "saat_sapma",
    # trafik
    "trafik_ciftleri",
    "trafik_zamani",
    # MAC ve kontrol düzlemi
    "beacon_faz",
    "mac_geri_cekilme",
    # karıştırıcı: kurulumda çekilen konum ve faz; tepki verenler hash alanında
    "karistirici_yerlesim",
    "karistirici_faz",
    # protokol
    "protokol_kesif",  # düğüm başına alt akış zorunlu (bkz. `Akislar.dugum`)
    # ölçüm; protokol kararına girmez
    "olcum_orneklemesi",
)

# Bildirilmiş ama henüz çekim almayan akışlar.
HENUZ_KULLANILMAYAN: tuple[str, ...] = (
    # Karıştırıcının konumu ve fazı şu an sabit (alanın merkezi, faz 0).
    "karistirici_yerlesim", "karistirici_faz",
    "olcum_orneklemesi",
)

# --- 2) hash alanları (durumsuz) ---
HASH_ALANLARI: tuple[str, ...] = (
    "kanal_karar",       # (tohum, gönderen, alan, zaman_dilimi)
    "golgeleme",         # (tohum, min(i,j), max(i,j), hücre_x, hücre_y, hücre_z)
    "sonumleme_i",       # (tohum, i, j, yenilik_indeksi), I bileşeni
    "sonumleme_q",       # (tohum, i, j, yenilik_indeksi), Q bileşeni
    "reaktif_sezme",     # sıralı olamaz, iletim sayısı protokole göre değişir
    "taramali_konak",    # (tohum, konak_indeksi)
    "aldatici_icerik",   # (tohum, sahte_çerçeve_indeksi)
)

_UINT64 = (1 << 64) - 1
_AYIRICI = b"\x1f"


def _hash_bit(*parcalar: bytes, bayt: int = 8) -> int:
    """Parçalardan belirlenimci bir tam sayı üretir.

    Python'un `hash()`i `PYTHONHASHSEED` ile tuzlandığı için `blake2b`
    kullanılır. Parçalar arasına ayırıcı konur; ("ab", "c") ile ("a", "bc")
    farklı özet verir.
    """
    h = hashlib.blake2b(digest_size=bayt)
    for p in parcalar:
        h.update(p)
        h.update(_AYIRICI)
    return int.from_bytes(h.digest(), "big")


def _anahtar_baytlari(anahtarlar: tuple) -> list[bytes]:
    """Anahtarları sabit genişlikli bayta çevirir.

    Metin olarak birleştirilselerdi `(1, 23)` ile `(12, 3)` aynı diziyi
    verirdi.
    """
    cikti: list[bytes] = []
    for a in anahtarlar:
        if isinstance(a, bool):
            cikti.append(struct.pack("<?", a))
        elif isinstance(a, int):
            cikti.append(struct.pack("<q", a))
        elif isinstance(a, float):
            cikti.append(struct.pack("<d", a))
        elif isinstance(a, str):
            cikti.append(a.encode("utf-8"))
        else:
            raise TypeError(
                f"hash anahtarı int/float/str/bool olmalı: {type(a).__name__}")
    return cikti


# --- sıralı ---
class Akislar:
    """Ayrık, sıralı rastgelelik akışları.

        akislar = Akislar(ana_tohum=1000)
        akislar["yerlesim"].uniform(0, 1000)
        akislar.dugum("protokol_kesif", 7).random()
    """

    __slots__ = ("ana_tohum", "_akislar", "_dugum_akislari")

    def __init__(self, ana_tohum: int) -> None:
        self.ana_tohum = int(ana_tohum)
        self._akislar: dict[str, random.Random] = {}
        self._dugum_akislari: dict[tuple[str, int], random.Random] = {}
        for ad in AKIS_ADLARI:
            self._akislar[ad] = random.Random(
                _hash_bit(struct.pack("<q", self.ana_tohum), ad.encode()))

    def __getitem__(self, ad: str) -> random.Random:
        try:
            return self._akislar[ad]
        except KeyError:
            # Listede olmayan akış, belgelenmemiş bir rastgelelik kaynağıdır.
            raise KeyError(
                f"bilinmeyen akış: {ad!r}. Önce HASH_ALANLARI'nı dene; "
                f"gerçekten durum gerekiyorsa AKIS_ADLARI'na ekle — ve bunun "
                f"daha önce ölçülmüş her sayıyı bayatlattığını bil.") from None

    def __contains__(self, ad: str) -> bool:
        return ad in self._akislar

    def dugum(self, ad: str, dugum: int) -> random.Random:
        """Düğüm başına alt akış.

        `protokol_kesif` için zorunludur: tek akışta bir düğümün çekimleri
        öteki düğümlerin dizisini kaydırırdı.
        """
        if ad not in self._akislar:
            raise KeyError(f"bilinmeyen akış: {ad!r}")
        anahtar = (ad, int(dugum))
        akis = self._dugum_akislari.get(anahtar)
        if akis is None:
            akis = random.Random(_hash_bit(
                struct.pack("<q", self.ana_tohum), ad.encode(),
                struct.pack("<q", int(dugum))))
            self._dugum_akislari[anahtar] = akis
        return akis


# --- durumsuz ---
def hash_cekimi(alan: str, ana_tohum: int, *anahtarlar) -> float:
    """`[0, 1)` aralığında durumsuz çekim.

    Aynı `(alan, tohum, anahtarlar)` her zaman aynı sayıyı verir; koşan
    protokolden ve çekim sayısından bağımsızdır. Alan adı özete girer, farklı
    alanlar aynı anahtarlarla çakışmaz.
    """
    if alan not in HASH_ALANLARI:
        raise KeyError(
            f"bilinmeyen hash alanı: {alan!r}. HASH_ALANLARI'na eklemek "
            f"serbesttir ve eski çekimleri KAYDIRMAZ.")
    ham = _hash_bit(alan.encode(), struct.pack("<q", int(ana_tohum)),
                    *_anahtar_baytlari(anahtarlar))
    return ham / (_UINT64 + 1)


def normal_cekimi(alan: str, ana_tohum: int, *anahtarlar) -> float:
    """Standart normal `N(0, 1)`: durumsuz, Box-Muller.

    İki düzgün çekim tek bir 128 bitlik özetin iki yarısından alınır. Gölgeleme
    ve sönümleme yenilikleri bunu kullanır.
    """
    if alan not in HASH_ALANLARI:
        raise KeyError(f"bilinmeyen hash alanı: {alan!r}")
    ham = _hash_bit(alan.encode(), struct.pack("<q", int(ana_tohum)),
                    *_anahtar_baytlari(anahtarlar), bayt=16)
    ust = (ham >> 64) & _UINT64
    alt = ham & _UINT64
    # log(0) olmasın diye en küçük pozitif değerle sınırlanır.
    u1 = max(ust / (_UINT64 + 1), 1.0 / (_UINT64 + 1))
    u2 = alt / (_UINT64 + 1)
    return math.sqrt(-2.0 * math.log(u1)) * math.cos(2.0 * math.pi * u2)


# --- durumsuz, blok ---
# Sayaç tabanlı blok üreteci (K-198). Sönümleme yenilikleri için her çekimde
# bir blake2b özeti hesaplamak koşunun yaklaşık %30'unu alıyordu. Burada bağ
# başına tek bir özet anahtar olur; `n`inci değer SplitMix64'ün `n`inci
# çıktısıdır: `karıştır(anahtar + (n + 1)·γ)`. Rastgele erişimlidir ve sıraya
# duyarsızdır.
# Normal değerler ardışık iki indeksin çiftinden Box-Muller'ın cos ve sin
# kollarıyla üretilir. Çift `(2p, 2p+1)` hep birlikte üretilir; bir indeksin
# değeri hangi pencereden okunursa okunsun aynıdır, bu yüzden pencere başı çift
# olmalıdır.
# SplitMix64: Steele, Lea ve Flood, OOPSLA 2014, "Fast splittable pseudorandom
# number generators" (Java `SplittableRandom`).
_GAMA = np.uint64(0x9E3779B97F4A7C15)
_KARISTIR_1 = np.uint64(0xBF58476D1CE4E5B9)
_KARISTIR_2 = np.uint64(0x94D049BB133111EB)
_KAYDIR = (np.uint64(30), np.uint64(27), np.uint64(31), np.uint64(11))
_IKI_UZERI_53 = 1.0 / 9007199254740992.0


def blok_anahtari(alan: str, ana_tohum: int, *anahtarlar) -> int:
    """Bir bağın blok üreteci anahtarı: 64 bit, blake2b.

    Alan adı ve `b"blok"` etiketi özete girer; `normal_cekimi` çekimleriyle ve
    öteki bağların anahtarlarıyla çakışmaz.
    """
    if alan not in HASH_ALANLARI:
        raise KeyError(f"bilinmeyen hash alanı: {alan!r}")
    return _hash_bit(alan.encode(), struct.pack("<q", int(ana_tohum)), b"blok",
                     *_anahtar_baytlari(anahtarlar))


def normal_dizisi(anahtarlar: np.ndarray, bas: int, uzunluk: int
                  ) -> np.ndarray:
    """`bas … bas + uzunluk − 1` indeksleri için `N(0, 1)` yenilikler.

    `anahtarlar` `(s, 1)` biçiminde `uint64`tür (her satır bir akış, ör. I ve
    Q); dönüş `(s, uzunluk)`. Box-Muller çifti bölünmesin diye `bas` ve
    `uzunluk` çift olmalıdır. `bas` negatif olabilir, 64 bitte sarılır.
    """
    if bas % 2 or uzunluk % 2:
        raise ValueError("blok başı ve uzunluğu çift olmalı (Box-Muller çifti)")
    sayac = (np.arange(uzunluk, dtype=np.uint64)
             + np.uint64(bas & _UINT64) + np.uint64(1))
    z = anahtarlar + sayac * _GAMA
    z = (z ^ (z >> _KAYDIR[0])) * _KARISTIR_1
    z = (z ^ (z >> _KAYDIR[1])) * _KARISTIR_2
    z = z ^ (z >> _KAYDIR[2])
    u = (z >> _KAYDIR[3]).astype(np.float64) * _IKI_UZERI_53     # [0, 1)
    r = np.sqrt(-2.0 * np.log(1.0 - u[:, 0::2]))                 # (0, 1]
    teta = (2.0 * math.pi) * u[:, 1::2]
    cikti = np.empty(u.shape, dtype=np.float64)
    cikti[:, 0::2] = r * np.cos(teta)
    cikti[:, 1::2] = r * np.sin(teta)
    return cikti


def akis_listesi_hash() -> str:
    """İki listenin parmak izi; sonuç satırına yazılır.

    Özeti farklı olan iki satır karşılaştırılamaz.
    """
    h = hashlib.blake2b(digest_size=8)
    for ad in AKIS_ADLARI:
        h.update(b"S")
        h.update(ad.encode())
        h.update(_AYIRICI)
    for ad in HASH_ALANLARI:
        h.update(b"H")
        h.update(ad.encode())
        h.update(_AYIRICI)
    return h.hexdigest()
