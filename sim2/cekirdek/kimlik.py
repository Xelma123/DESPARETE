"""Kimlik: bir sonuç satırının hangi koşudan, hangi koddan ve hangi araçtan
geldiği.

`kosu_kimligi` belirlenimcidir: aynı girdi aynı kimliği verir. İki satır aynı
kimliği taşıyorsa ikisi de aynı koşudur ve biri kopyadır.

`calisma_kimligi` fiziksel çalıştırmayı gösterir, her `python` çağrısında
yenilenir ve hiçbir parmak izine girmez.
"""

from __future__ import annotations

import hashlib
import os
import platform
import struct
import sys
import time
import uuid
from pathlib import Path
from typing import Iterable, Mapping, Sequence

__all__ = [
    "PAKET_KOKU", "arac_hash", "dosya_hash", "calisma_kimligi",
    "zaman_damgasi_utc",
    "kosu_kimligi", "kurulum_hash", "tedavi_hash", "protokol_hash",
    "evren_hash", "ortam_ozeti",
]

PAKET_KOKU = Path(__file__).resolve().parent.parent   # .../sim2
_AYIRICI = b"\x1f"

# Süreç ömrü boyunca sabit, her `python` çağrısında yeni.
_CALISMA = uuid.uuid4().hex[:16]


def _ozet(*parcalar: bytes, bayt: int = 16) -> str:
    h = hashlib.blake2b(digest_size=bayt)
    for p in parcalar:
        h.update(p)
        h.update(_AYIRICI)  # gerçek bir ayırıcı bayt; b"" hiçbir şeyi ayırmaz
    return h.hexdigest()


def arac_hash(kok: Path | None = None) -> str:
    """`sim2/` altındaki tüm `.py` dosyalarının içerik özeti.

    Dosya adı da özete girer; yeniden adlandırma da kod değişikliğidir.
    `protokoller/` ve `analiz/` bu özete girmez, kendi özetlerini taşırlar.

    Satır sonları LF'ye normalleştirilir (K-171). Yoksa git'in `autocrlf` ayarı
    aynı koda farklı makinelerde farklı özet verirdi.
    """
    kok = kok or PAKET_KOKU
    h = hashlib.blake2b(digest_size=16)
    for yol in sorted(kok.rglob("*.py")):
        if "__pycache__" in yol.parts:
            continue
        h.update(yol.relative_to(kok).as_posix().encode())
        h.update(_AYIRICI)
        h.update(yol.read_bytes().replace(b"\r\n", b"\n"))
        h.update(_AYIRICI)
    return h.hexdigest()


def dosya_hash(yol: Path) -> str:
    """Tek bir kaynak dosyanın özeti; `arac_hash` ile aynı normalleştirme."""
    return _ozet(yol.read_bytes().replace(b"\r\n", b"\n"))


def calisma_kimligi() -> str:
    """Bu Python sürecinin kimliği. Parmak izlerine girmez."""
    return _CALISMA


def zaman_damgasi_utc() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def ortam_ozeti() -> dict[str, str]:
    """Yeniden üretilebilirlik için çalışma ortamı."""
    ozet = {
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "islemci": platform.machine(),
        "hashseed": os.environ.get("PYTHONHASHSEED", "(ayarsız)"),
    }
    # Kütüphane sürümleri de yazılır: `kanal/kanal.py` scipy'nin Marcum-Q ve
    # Bessel fonksiyonlarını kullanıyor, sürüm değişirse PER'in son basamakları
    # değişebilir.
    for ad, modul in (("numpy", "numpy"), ("scipy", "scipy")):
        try:
            ozet[ad] = __import__(modul).__version__
        except Exception:
            ozet[ad] = "(yok)"
    return ozet


def kurulum_hash(konfig_sozlugu: Mapping[str, object],
                 tedavi_alanlari: Iterable[str]) -> str:
    """Deneyin kurulumu: tedavi alanları hariç her şey.

    İki kol yalnız tedavide (kol adı, senaryo, ablasyon bayrakları)
    ayrılabilir. Başka bir alan farklıysa kollar karşılaştırılamaz.

    Konumlar özete girmez, mobilite açıkken zamanla değişirler. Yerleşimi
    belirleyen tohum ve alan boyutları zaten konfigdedir.
    """
    haric = set(tedavi_alanlari)
    parcalar: list[bytes] = []
    for ad in sorted(konfig_sozlugu):
        if ad in haric:
            continue
        parcalar.append(f"{ad}={konfig_sozlugu[ad]!r}".encode())
    return _ozet(*parcalar)


def tedavi_hash(konfig_sozlugu: Mapping[str, object],
                tedavi_alanlari: Iterable[str]) -> str:
    """`kurulum_hash`ın tümleyeni: yalnız tedavi alanları (K-171).

    Kurulum ile tedavi özeti birlikte konfigürasyonun tamamını kapsar.
    """
    parcalar: list[bytes] = []
    for ad in sorted(set(tedavi_alanlari)):
        if ad not in konfig_sozlugu:
            raise KeyError(f"tedavi alanı konfigde yok: {ad}")
        parcalar.append(f"{ad}={konfig_sozlugu[ad]!r}".encode())
    return _ozet(*parcalar)


def protokol_hash(*, ad: str, kod: Iterable[str],
                  parametreler: Iterable[str]) -> str:
    """Protokolün parmak izi: ad, kod özeti ve bildirdiği parametreler (K-171).

    `kod`: protokol sınıflarının paketlerinin özetleri (çağıran
    `arac_hash(paket_kökü)` ile üretir). `parametreler`: kurucuya verilen ve
    davranışı değiştiren değerlerin `repr`leri. İkisi de sıralanır, düğümlerin
    sırası özeti değiştirmez.
    """
    return _ozet(ad.encode(), *(k.encode() for k in sorted(set(kod))),
                 b"--", *(p.encode() for p in sorted(set(parametreler))))


def evren_hash(paketler: Sequence[tuple[int, float, int, int]]) -> str:
    """Ölçüm penceresindeki paket evreninin parmak izi.

    Girdi `(kimlik, doğum_s, kaynak, hedef)` dörtlüleridir. İki kolun ortak alt
    kümesi ancak aynı evrenden geliyorsa anlamlıdır. Kayan noktalı doğum anı
    metne çevrilmesin diye sabit genişlikli `struct` kullanılır.
    """
    h = hashlib.blake2b(digest_size=16)
    for kimlik, dogum_s, kaynak, hedef in paketler:
        h.update(struct.pack("<qdii", int(kimlik), float(dogum_s),
                             int(kaynak), int(hedef)))
    return h.hexdigest()


def kosu_kimligi(*, arac: str, kurulum: str, tedavi: str, protokol: str,
                 kol: str, tohum: int, sayac_semasi: str,
                 akis_listesi: str) -> str:
    """Bu koşunun belirlenimci kimliği.

    Araç, kurulum, tedavi ve protokol (kodu ve parametreleriyle) aynıysa kimlik
    de aynıdır; analiz tekrar eden kimliği dışlar. `kol` ve `tohum` tedavi
    özetinde de vardır, burada yalnız okunurluk için ayrıca geçilir.
    `calisma_kimligi` ve zaman damgası kimliğe girmez.
    """
    return _ozet(arac.encode(), kurulum.encode(), tedavi.encode(),
                 protokol.encode(), kol.encode(),
                 struct.pack("<q", int(tohum)),
                 sayac_semasi.encode(), akis_listesi.encode(), bayt=12)
