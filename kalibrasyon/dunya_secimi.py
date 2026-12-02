"""
Kalibrasyon araçlarının DÜNYA seçimi — Faz 4.0 (K-183).

Araç `--dunya referans_2026` alır. `secimi_oku()` argümanı listeden çıkarır
ve ortam değişkenine yazar: havuz işçileri (Windows `spawn`) onu devralır.
Verilmezse `olcek_1_50` — araçların bugüne kadarki bütün çıktıları birebir.

🔒 Ölçütler dünyaya göre DEĞİŞMEZ; değişen yalnız konfigürasyon ve tarama
aralıklarıdır (her araçta `--dunya`ya bağlı, gerekçeli).
"""

from __future__ import annotations

import os
import sys

from sim2.cekirdek.degismezler import dogrula
from sim2.yapilandirma.konfig import Konfig

__all__ = ["ORTAM", "ALAN_ORTAM", "DUGUM_ORTAM", "EK_KAYIP_ORTAM",
           "DUNYALAR", "secimi_oku", "secili", "referans_mi", "konfig",
           "etiket", "kapsam_ozeti"]

ORTAM = "DESPARETE_DUNYA"
# Faz 4.1 (K-185): alan × güç ortak taraması için referans alanını geçersiz
# kılar (yalnız referans dünyada; kare alan). Verilmezse `REFERANS_ALAN_M`.
ALAN_ORTAM = "DESPARETE_ALAN_M"
# 🔒 K-259 (2 Aralık 2026) · iki kapsam duyarlılığı: `--dugum N` düğüm
# sayısını, `--ek-kayip X` alımdaki ek kaybı (dB, `Konfig.ek_alim_kaybi_db`)
# değiştirir. `--alan` gibi ortama yazılır, havuz işçileri devralır; her iki
# dünyada geçerlidir. Verilmezse araçlar birebir eskisidir.
DUGUM_ORTAM = "DESPARETE_DUGUM"
EK_KAYIP_ORTAM = "DESPARETE_EK_KAYIP_DB"
DUNYALAR = ("olcek_1_50", "referans_2026")


def secimi_oku(argv: list[str] | None = None) -> str:
    """`--dunya X`i (ve `--alan`, `--dugum`, `--ek-kayip` seçeneklerini)
    argüman listesinden çıkarır ve ortama yazar."""
    argv = sys.argv if argv is None else argv
    if "--dunya" in argv:
        i = argv.index("--dunya")
        dogrula(i + 1 < len(argv), "--dunya bir ad ister")
        ad = argv[i + 1]
        dogrula(ad in DUNYALAR, f"bilinmeyen dünya: {ad!r} — {DUNYALAR}")
        del argv[i:i + 2]
        os.environ[ORTAM] = ad
    if "--alan" in argv:
        i = argv.index("--alan")
        dogrula(i + 1 < len(argv), "--alan bir metre değeri ister")
        alan = float(argv[i + 1])
        dogrula(alan > 0.0, "alan pozitif olmalı")
        del argv[i:i + 2]
        os.environ[ALAN_ORTAM] = repr(alan)
    if "--dugum" in argv:
        i = argv.index("--dugum")
        dogrula(i + 1 < len(argv), "--dugum bir düğüm sayısı ister")
        dugum = int(argv[i + 1])
        dogrula(dugum >= 2, "en az iki düğüm gerekli")
        del argv[i:i + 2]
        os.environ[DUGUM_ORTAM] = str(dugum)
    if "--ek-kayip" in argv:
        i = argv.index("--ek-kayip")
        dogrula(i + 1 < len(argv), "--ek-kayip bir dB değeri ister")
        ek_kayip = float(argv[i + 1])
        dogrula(ek_kayip >= 0.0, "ek alım kaybı negatif olamaz")
        del argv[i:i + 2]
        os.environ[EK_KAYIP_ORTAM] = repr(ek_kayip)
    return secili()


def _kapsam_ekleri(ek: dict) -> dict:
    """K-259: ortamdaki düğüm sayısı ve ek kayıp — çağrıda açıkça verilen
    değer önce gelir (aracın kendi taraması ezilmez)."""
    cikti = dict(ek)
    dugum = os.environ.get(DUGUM_ORTAM)
    if dugum is not None and "dugum_sayisi" not in cikti:
        cikti["dugum_sayisi"] = int(dugum)
    ek_kayip = os.environ.get(EK_KAYIP_ORTAM)
    if ek_kayip is not None and "ek_alim_kaybi_db" not in cikti:
        cikti["ek_alim_kaybi_db"] = float(ek_kayip)
    return cikti


def secili() -> str:
    ad = os.environ.get(ORTAM, "olcek_1_50")
    dogrula(ad in DUNYALAR, f"bilinmeyen dünya: {ad!r}")
    return ad


def referans_mi() -> bool:
    return secili() == "referans_2026"


def konfig(**ek) -> Konfig:
    """Seçili dünyanın konfigürasyonu — `Konfig(**ek)` ya da
    `referans_2026(**ek)` (türetilen alanlar verilemez)."""
    ek = _kapsam_ekleri(ek)
    if referans_mi():
        from sim2.kanal.dunya import referans_2026
        alan = os.environ.get(ALAN_ORTAM)
        if alan is not None and "alan_en_m" not in ek:
            # Görev yarıçapı `referans_2026`daki gibi eski dünyanın alan
            # oranıyla (650/1800) ölçeklenir; yoksa küçük alana sığmaz.
            v = Konfig.__dataclass_fields__
            oran = (v["gorev_grup_yaricapi_m"].default
                    / v["alan_en_m"].default)
            ek = {"gorev_grup_yaricapi_m": oran * float(alan), **ek,
                  "alan_en_m": float(alan), "alan_boy_m": float(alan)}
        return referans_2026(**ek)
    return Konfig(**ek)


def kapsam_ozeti() -> str:
    """Araçların başlığına yazılan tek satır: dünya ve verilmişse alan,
    düğüm sayısı, ek kayıp (K-259). Çıktı dosyası kendi ayarını taşısın."""
    parca = [f"DUNYA: {secili()}"]
    for ad, ortam in (("alan_m", ALAN_ORTAM), ("dugum", DUGUM_ORTAM),
                      ("ek_alim_kaybi_db", EK_KAYIP_ORTAM)):
        deger = os.environ.get(ortam)
        if deger is not None:
            parca.append(f"{ad}={deger}")
    return " · ".join(parca)


def etiket(ad: str) -> str:
    """Çıktı adı — referans dünyada sonek alır, eski çıktılar ezilmez.
    K-259: düğüm sayısı ve ek kayıp verilmişse onlar da soneke girer."""
    kapsam = ""
    dugum = os.environ.get(DUGUM_ORTAM)
    if dugum is not None:
        kapsam += f"_dugum{int(dugum)}"
    ek_kayip = os.environ.get(EK_KAYIP_ORTAM)
    if ek_kayip is not None:
        kapsam += f"_ek{float(ek_kayip):g}db"
    if not referans_mi():
        return ad + kapsam
    alan = os.environ.get(ALAN_ORTAM)
    return (f"{ad}_referans_2026" if alan is None
            else f"{ad}_referans_2026_alan{float(alan):.0f}") + kapsam
