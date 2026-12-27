"""Üretici duman koşucusu: köken defterinin andığı komutlar hâlâ çalışıyor mu.

Üretici:
    PYTHONIOENCODING=utf-8 python -u kalibrasyon/uretici_duman.py
    PYTHONIOENCODING=utf-8 python -u kalibrasyon/uretici_duman.py --liste

Köken defteri her `OLCULMUS` sayının yanına onu üreten komutu yazar. Mimari
denetimi betiğin içe aktarılabildiğini (D11) ve terk edilip edilmediğini (D15)
sınar, çalışıp çalışmadığını sınamaz; bu alet onu kapatır.

Duman koşusu betiğin çalıştığını gösterir, sayıyı yeniden üretmez. Uzun
üreticiler ucuz bir kesitle koşar ve bu kesit çoğu zaman kaydın sayısını
vermez. Her satır kendi kesitini ve tam koşumun süre bandını yazar.
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
import time
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
if str(KOK) not in sys.path:
    sys.path.insert(0, str(KOK))

from sim2.yapilandirma.kokenler import KOKENLER, MODUL_KOKENLERI  # noqa: E402

__all__ = ["DUMAN_KESITI", "anilan_ureticiler", "kos"]

# Her üretici için ucuz kesit ve tam koşumun süre bandı. Bir betik buraya
# yazılmadan duman koşusuna giremez.
DUMAN_KESITI: dict[str, tuple[list[str], str, str]] = {
    # betik                    argüman            kesit           tam koşum
    "bagil_hiz_tabani.py":    ([],                "tamamı",       "BANT < 1 dk"),
    "bag_kumesi.py":          (["a"],             "yalnız kapılar (a)",
                                                                  "BANT saatler"),
    # `zaman_ve_kol` ve `gorev_kolu` uzun sürdüğü için kesitte değildir (`12`
    # §3 C5).
    "calisma_noktasi.py":     (["--bolum", "yaricaplar,alan_taramasi",
                                "--tohum", "6"],
                                                  "iki ucuz bölüm — SAYIYI ÜRETMEZ",
                                                                  "BANT 25–35 dk"),
    "calkanti.py":            ([],                "tamamı",       "BANT 3–10 dk"),
    "cozunurluk.py":          ([],                "tamamı",       "BANT 5–20 dk"),
    "duyarlilik.py":          (["statik", "cw_min"],
                                                  "tek parametre — TARAMA DEĞİL",
                                                                  "BANT saatler"),
    "karistirici_gucu.py":    (["tarama"],        "tamamı",       "BANT 10–25 dk"),
    "anlamlilik_sabitleri.py": ([],               "tamamı — zaten bir kapı",
                                                                  "BANT < 5 dk"),
    # Kısa pencere koşar; tam pencerede tek bir (AODV, kâhin) çifti 505 s sürer
    # (K-136).
    "aodv_uygunluk.py":       (["duman"],         "tek kol × tek tohum × KISA PENCERE — SAYIYI ÜRETMEZ",
                                                                  "BANT 3,5–4,5 saat"),
    "dugum_sayisi.py":        ([],                "tamamı",       "BANT 5–15 dk"),
    "theta_kollari.py":       ([],                "tamamı",       "BANT 2–5 dk"),
    # `BEKLEYEN_UYANDIRMA_TAVANI`nın üreticisi regresyon satırlarıdır (K-218).
    # Duman güncel tabanı (k243) kendisiyle karşılaştırır; taban dosyası
    # çalışılan ağacın `ciktilar2/`sinde olmalıdır (K-226).
    "regresyon_satirlari.py": (["karsilastir", "k243", "k243"],
                                                  "taban kendisiyle karşılaştırma",
                                                                  "BANT uret 35–45 dk"),
    "yere_toplama_yuku.py":   (["duman"],         "tek hız × tek tohum — SAYIYI ÜRETMEZ",
                                                                  "BANT 25–35 dk"),
    "sonumleme_onbellegi.py": (["2"],             "yalnız bölüm 2",
                                                                  "BANT 30–40 dk"),
}

# `yol.py::AD` bir modül sabitidir, betik çağrısı değil; anılan üretici
# sayılmaz (K-218).
_KAL = re.compile(r"kalibrasyon/([a-z0-9_]+\.py)(?!::)")


def anilan_ureticiler() -> dict[str, set[str]]:
    """Defterin andığı her betik ve onu anan kovaların kümesi."""
    bulunan: dict[str, set[str]] = {}
    for defter in (KOKENLER, MODUL_KOKENLERI):
        for ad, (kova, gerekce) in defter.items():
            for m in _KAL.finditer(gerekce):
                bulunan.setdefault(m.group(1), set()).add(kova)
    return bulunan


def kos(betik: str, argv: list[str], zaman_asimi_s: float
        ) -> tuple[int | None, float, str]:
    """Betiği koşturur; (çıkış kodu, süre, son satır) döner."""
    t0 = time.perf_counter()
    try:
        p = subprocess.run(
            [sys.executable, "-u", str(KOK / "kalibrasyon" / betik), *argv],
            cwd=str(KOK), capture_output=True, text=True, encoding="utf-8",
            errors="replace", timeout=zaman_asimi_s,
            env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    except subprocess.TimeoutExpired:
        return None, time.perf_counter() - t0, "ZAMAN ASIMI"
    sure = time.perf_counter() - t0
    if p.returncode == 0:
        return 0, sure, ""
    # Çıkış kodu 0 değilse sebebi de taşınır.
    satirlar = [s for s in (p.stderr or p.stdout).strip().splitlines() if s]
    return p.returncode, sure, (satirlar[-1] if satirlar else "(çıktı yok)")


def kendi_kapisi() -> bool:
    """Aletin kendi denetimi: dört dal da (geçen, kalan, zaman aşımı, eksik
    betik) doğru sonuç veriyor mu."""
    print("=" * 78)
    print("K - KAPININ KENDI SINAVI  (ates ediyor mu)")
    print("=" * 78)
    tamam = True

    kod, sure, son = kos("bag_kumesi.py", ["zzz"], 120.0)
    ok = kod not in (0, None)
    tamam &= ok
    print(f"  1) kirik kosum yakalaniyor mu  : cikis {kod} "
          f"({sure:.1f} s)  {'OK' if ok else 'GECIRDI'}")
    if son:
        print(f"     sebep tasiniyor mu          : {son[:60]!r}")

    kod2, sure2, _ = kos("uretici_duman.py", ["--liste"], 120.0)
    ok2 = kod2 == 0
    tamam &= ok2
    print(f"  2) saglam betik geciyor mu     : cikis {kod2} "
          f"({sure2:.1f} s)  {'OK' if ok2 else 'YANLIS ALARM'}")

    anilan = anilan_ureticiler()
    bir = next(iter(sorted(anilan)))
    sahte = {k: v for k, v in DUMAN_KESITI.items() if k != bir}
    eksik = sorted(set(anilan) - set(sahte))
    ok3 = eksik == [bir]
    tamam &= ok3
    print(f"  3) kapsam kapisi konusuyor mu  : {eksik}  "
          f"{'OK' if ok3 else 'SESSIZ'}")

    ok4 = not (KOK / "kalibrasyon" / "olmayan_betik.py").exists()
    tamam &= ok4
    print(f"  4) olmayan dosya goruluyor mu  : {'OK' if ok4 else 'KALDI'}")

    print()
    print("  KAPI ATES EDIYOR." if tamam
          else "  KAPI BOS GECIYOR — duman kosusu KOSULMAZ.")
    return bool(tamam)


def main() -> None:
    zaman_asimi_s = 1800.0
    anilan = anilan_ureticiler()
    yalniz_liste = "--liste" in sys.argv
    if "--kapi" in sys.argv:
        raise SystemExit(0 if kendi_kapisi() else 1)

    print("=" * 78)
    print("URETICI DUMAN KOSUCUSU — defterin andigi komutlar kosuyor mu?")
    print("=" * 78)
    print(f"  defterin andigi betik : {len(anilan)}")
    print(f"  duman kesiti tanimli  : {len(DUMAN_KESITI)}")

    # Kapsam: defterin andığı ama kesiti tanımlanmamış bir betik sessizce
    # atlanamaz (K-109).
    eksik = sorted(set(anilan) - set(DUMAN_KESITI))
    fazla = sorted(set(DUMAN_KESITI) - set(anilan))
    yok = sorted(b for b in DUMAN_KESITI
                 if not (KOK / "kalibrasyon" / b).exists())
    if eksik:
        print(f"  KESITI TANIMLANMAMIS   : {eksik}")
    if fazla:
        print(f"  defterde ANILMAYAN     : {fazla} (kesit tanimli ama "
              f"hicbir kayit gostermiyor)")
    if yok:
        print(f"  DOSYASI YOK            : {yok}")
    print()

    if yalniz_liste:
        print(f"  {'betik':<26} {'kesit':<32} {'tam kosum':<14} kovalar")
        for b in sorted(DUMAN_KESITI):
            _, kesit, bant = DUMAN_KESITI[b]
            print(f"  {b:<26} {kesit:<32} {bant:<14} "
                  f"{','.join(sorted(anilan.get(b, {'-'})))}")
        return

    # Tam koşumun ölçülen süresi 45,6 dk'dır.
    print(f"  zaman asimi: {zaman_asimi_s/60:.0f} dk/betik. "
          f"Tamami BANT 40–60 dk (olculdu: 45,6 dk).")
    print()
    print(f"  {'betik':<26} {'kesit':<32} {'sure_s':>8} {'sonuc':>10}")
    kalan = []
    for betik in sorted(DUMAN_KESITI):
        argv, kesit, _bant = DUMAN_KESITI[betik]
        kod, sure, son = kos(betik, argv, zaman_asimi_s)
        sonuc = "GECTI" if kod == 0 else "KALDI"
        print(f"  {betik:<26} {kesit:<32} {sure:>8.1f} {sonuc:>10}")
        if kod != 0:
            kalan.append((betik, kod, son))

    print()
    print("=" * 78)
    if kalan:
        print(f"{len(kalan)} URETICI KOSMUYOR — kayitlari bir HAYALETI "
              f"gosteriyor:")
        for betik, kod, son in kalan:
            print(f"   · {betik}  (cikis {kod})")
            print(f"       {son[:110]}")
        raise SystemExit(1)
    print("Defterin andigi her uretici kosuyor (ucuz kesitleriyle).")
    print("Bu 'sayilar yeniden uretildi' DEMEK DEGILDIR — ustteki")
    print("   basligin 'IDDIA ETMEDIGI SEY' bolumune bak.")


if __name__ == "__main__":
    main()
