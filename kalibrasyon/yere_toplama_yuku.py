"""Yere toplama yükü (`v2/12` §3 C3, `v2/04` K-124, `v2/07` §06.2).

Üretici:
    PYTHONIOENCODING=utf-8 python -u kalibrasyon/yere_toplama_yuku.py

Ölçüt (taramadan önce ilan edildi): karıştırıcısız kolda, kâhin yönlendirmeyle
uçtan uca teslim ≥ 0,95 tutan en büyük telemetri hızı. Komut hızı telemetriye
oranla gider (komut = telemetri × `KOMUT_ORANI`).

Yük tek başına ağı çökertirse karıştırıcının etkisi ölçülemez. Kâhin
kullanılır, çünkü ölçülen şey yükün kapasitesidir, yönlendirmenin kusuru değil.

Ölçüt `statik-yok` kolunda uygulanır: orada kâhin tavanı ≈ 1,000'dir ve PDR'yi
yalnız yük düşürür. Hareketli kolda (`bagimsiz-yok`) kâhinin yüksüz PDR'si
zaten 0,917'dir (`pdr_tavani.py`), ölçüt en düşük yükte bile sağlanamaz.
Seçilen hız o kolda da yan gözlem olarak kısa pencerede koşulur.
"""

from __future__ import annotations

import statistics as ist
import sys
from multiprocessing import Pool
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
if str(KOK) not in sys.path:
    sys.path.insert(0, str(KOK))

from kalibrasyon.kahin import EnGuvenilirKahin, KanalGrafigi  # noqa: E402
from sim2.kosum.kosu import Kosu  # noqa: E402
from sim2.kosum.kurulum import kurulum_yap  # noqa: E402
from sim2.kosum.sonuc import sonuc_satiri  # noqa: E402
from sim2.yapilandirma.konfig import Konfig  # noqa: E402
from kalibrasyon import dunya_secimi as DS  # noqa: E402  (K-183)

# Telemetri hızı taramasının ekseni (pkt/s).
ADAYLAR_HZ: tuple[float, ...] = (0.5, 1.0, 1.5, 2.0, 3.0)
# Komut hızının telemetriye oranı (0,25 / 1,0).
KOMUT_ORANI: float = 0.25
# İlan edilen eşik (K-124).
TESLIM_ESIGI: float = 0.95
TOHUMLAR = range(1000, 1003)
# Ölçütün uygulandığı kol; kâhin tavanı ≈ 1,000.
OLCUT_KOLU = "statik-yok"
# Yan gözlem kolu; tavanı 0,917, ölçüte girmez.
YAN_GOZLEM_KOLU = "bagimsiz-yok"
# Yan gözlem kısa pencerede koşar; tam uzunlukta kâhin koşusu orada 10 dakikayı
# aşar.
YAN_GOZLEM_PENCERESI = {"isinma_s": 10.0, "olcum_bitis_s": 40.0,
                        "kosu_bitis_s": 50.0}

# Marj ölçümü: seçilen hızı değiştirmez, 2,0 ile 3,0 arasında çöküşün yerini
# bulur.
MARJ_HIZLARI: tuple[float, ...] = (2.25, 2.5)
# `trafik_deseni` bir tedavi eksenidir; `esler_arasi` da aynı ölçütle sınanır.
# Bugünkü yük (10 × 4,0 = 40 pkt/s) ve iki katı.
ESLER_HIZLARI: tuple[float, ...] = (4.0, 8.0)


def _is(gorev):
    """Bir (senaryo, hız, tohum, pencere) için kâhin yönlendirmeli koşu.
    `pencere` boşsa tam uzunluk."""
    senaryo, hiz, tohum, pencere = gorev
    try:
        kfg = DS.konfig(kol="yere_toplama_yuku", senaryo=senaryo, tohum=tohum,
                     trafik_deseni="yere_toplama",
                     telemetri_paket_hizi_hz=hiz,
                     komut_paket_hizi_hz=hiz * KOMUT_ORANI, **pencere)
        kur = kurulum_yap(kfg)
        grafik = KanalGrafigi(kur)
        kosu = Kosu(kur, lambda i: EnGuvenilirKahin(i, grafik))
        kosu.kostur()
        satir = sonuc_satiri(kur, kosu.dugumler, "en_guvenilir_kahin")
        return {"senaryo": senaryo, "hiz": hiz, "tohum": tohum,
                "pdr": satir["metrikler"]["pdr"],
                "sunulan": kfg.sunulan_paket_hizi_hz,
                "gecerli": satir["korunum"]["gecerli"]}, None
    except Exception as hata:                       # noqa: BLE001
        return None, f"{type(hata).__name__}: {hata}"


def _is_esler(gorev):
    """`esler_arasi` deseninde bir (hız, tohum) için kâhin yönlendirmeli koşu.
    """
    hiz, tohum = gorev
    try:
        kfg = DS.konfig(kol="esler_arasi_yuku", senaryo=OLCUT_KOLU, tohum=tohum,
                     trafik_deseni="esler_arasi", akis_paket_hizi_hz=hiz)
        kur = kurulum_yap(kfg)
        grafik = KanalGrafigi(kur)
        kosu = Kosu(kur, lambda i: EnGuvenilirKahin(i, grafik))
        kosu.kostur()
        satir = sonuc_satiri(kur, kosu.dugumler, "en_guvenilir_kahin")
        return {"hiz": hiz, "tohum": tohum,
                "pdr": satir["metrikler"]["pdr"],
                "sunulan": kfg.sunulan_paket_hizi_hz,
                "gecerli": satir["korunum"]["gecerli"]}, None
    except Exception as hata:                       # noqa: BLE001
        return None, f"{type(hata).__name__}: {hata}"


def _tablo(ham, hizler, tohumlar, komut: bool) -> None:
    """Hız başına PDR ortalaması, 2·SE ve tohum değerleri."""
    for i, hiz in enumerate(hizler):
        dilim = [s for s, _h in ham[i * len(tohumlar):(i + 1) * len(tohumlar)]]
        pdrler = [s["pdr"] for s in dilim]
        ort = ist.mean(pdrler)
        se2 = (2.0 * ist.stdev(pdrler) / len(pdrler) ** 0.5
               if len(pdrler) > 1 else 0.0)
        tek = " ".join(f"{q:.4f}" for q in pdrler)
        sol = (f"{hiz:>10.2f} {hiz * KOMUT_ORANI:>7.2f}" if komut
               else f"{hiz:>10.2f} {'—':>7}")
        print(f"  {sol} {dilim[0]['sunulan']:>9.1f} {ort:>7.4f} {se2:>7.4f} "
              f"{'GECER' if ort >= TESLIM_ESIGI else 'kalir':>7}  {tek}")


def marj(isci: int = 6) -> int:
    """Çöküşün yeri: seçilen noktanın uzaklığını ölçer, seçimi değiştirmez
    (K-125)."""
    tohumlar = list(TOHUMLAR)
    print("C3 MARJ — ucurum 2,0 ile 3,0 arasinda NEREDE? (KAPI DEGIL)")
    print(f"  kol {OLCUT_KOLU} · tohum {tohumlar} · esik {TESLIM_ESIGI:.2f}")
    print()
    gorevler = [(OLCUT_KOLU, h, t, {}) for h in MARJ_HIZLARI for t in tohumlar]
    with Pool(isci) as havuz:
        ham = havuz.map(_is, gorevler, chunksize=1)
    hata = next((h for _s, h in ham if h is not None), None)
    if hata:
        print(f"  gorev PATLADI: {hata[:200]}")
        return 1
    print(f"  {'telemetri':>10} {'komut':>7} {'sunulan':>9} {'PDR':>7} "
          f"{'2SE':>7} {'olcut':>7}  tohum tek tek")
    _tablo(ham, MARJ_HIZLARI, tohumlar, komut=True)
    return 0


def esler(isci: int = 6) -> int:
    """`esler_arasi` desenini aynı ölçütle sınar (K-124); `yere_toplama`
    seçimini değiştirmez."""
    tohumlar = list(TOHUMLAR)
    print("C3 SIMETRIK YARI — `esler_arasi`, AYNI olcut (K-124)")
    print(f"  kol {OLCUT_KOLU} · tohum {tohumlar} · esik {TESLIM_ESIGI:.2f}")
    print()
    gorevler = [(h, t) for h in ESLER_HIZLARI for t in tohumlar]
    with Pool(isci) as havuz:
        ham = havuz.map(_is_esler, gorevler, chunksize=1)
    hata = next((h for _s, h in ham if h is not None), None)
    if hata:
        print(f"  gorev PATLADI: {hata[:200]}")
        return 1
    print(f"  {'akis hizi':>10} {'komut':>7} {'sunulan':>9} {'PDR':>7} "
          f"{'2SE':>7} {'olcut':>7}  tohum tek tek")
    _tablo(ham, ESLER_HIZLARI, tohumlar, komut=False)
    return 0


def duman() -> int:
    """Duman koşusu için ucuz kesit: tek hız, tek tohum, kısa pencere. Sayıyı
    üretmez."""
    tohum = list(TOHUMLAR)[0]
    print("YERE TOPLAMA YUKU — DUMAN KESITI (sayiyi URETMEZ)")
    print(f"  tek hiz {1.0:.2f} · tek tohum {tohum} · KISA pencere")
    s, hata = _is((OLCUT_KOLU, 1.0, tohum, YAN_GOZLEM_PENCERESI))
    if hata:
        print(f"  PATLADI: {hata[:200]}")
        return 1
    print(f"  PDR {s['pdr']:.4f} · sunulan {s['sunulan']:.1f} pkt/s · "
          f"gecerli {s['gecerli']}")
    print("  uretici kosuyor.")
    return 0 if s["gecerli"] else 1


def main(isci: int = 6) -> int:
    tohumlar = list(TOHUMLAR)
    print("YERE TOPLAMA YUKU — C3 (olcut taramadan ONCE ilan edildi, K-124)")
    print(f"  OLCUT: karistiricisiz kolda kahin PDR >= {TESLIM_ESIGI:.2f} "
          f"tutan EN BUYUK telemetri hizi")
    print(f"  olcut kolu {OLCUT_KOLU} (kahin tavani ~1,000) · "
          f"{len(tohumlar)} tohum · komut = telemetri x {KOMUT_ORANI}")
    print(f"  yan gozlem {YAN_GOZLEM_KOLU} (tavan 0,917) — KAPI DEGIL")
    print()

    gorevler = [(OLCUT_KOLU, h, t, {}) for h in ADAYLAR_HZ
                for t in tohumlar]
    with Pool(isci) as havuz:
        ham = havuz.map(_is, gorevler, chunksize=1)
    hata = next((h for _s, h in ham if h is not None), None)
    if hata:
        print(f"  gorev PATLADI: {hata[:200]}")
        return 1

    print(f"  {'telemetri':>10} {'komut':>7} {'sunulan pkt/s':>14} "
          f"{'PDR':>7} {'2SE':>7} {'gecerli':>8} {'olcut':>7}")
    gecen: list[float] = []
    for i, hiz in enumerate(ADAYLAR_HZ):
        dilim = [s for s, _h in ham[i * len(tohumlar):(i + 1) * len(tohumlar)]]
        pdrler = [s["pdr"] for s in dilim]
        ort = ist.mean(pdrler)
        se2 = (2.0 * ist.stdev(pdrler) / len(pdrler) ** 0.5
               if len(pdrler) > 1 else 0.0)
        tamam = all(s["gecerli"] for s in dilim)
        if ort >= TESLIM_ESIGI and tamam:
            gecen.append(hiz)
        print(f"  {hiz:>10.2f} {hiz * KOMUT_ORANI:>7.2f} "
              f"{dilim[0]['sunulan']:>14.1f} {ort:>7.4f} {se2:>7.4f} "
              f"{'EVET' if tamam else 'HAYIR':>8} "
              f"{'GECER' if ort >= TESLIM_ESIGI else 'kalir':>7}")

    print()
    if not gecen:
        print("  HICBIR ADAY OLCUTU GECMEDI — bu bir BULGUDUR: bu calisma")
        print("     noktasinda yere toplama deseni kahinle bile 0,95'i")
        print("     tutturamiyor. Yuk degil, calisma noktasi sorgulanmali.")
        return 1
    secilen = max(gecen)
    print(f"  SECILEN: telemetri {secilen:.2f} pkt/s · komut "
          f"{secilen * KOMUT_ORANI:.2f} pkt/s — olcutu gecen EN BUYUK hiz.")

    yan = [(YAN_GOZLEM_KOLU, secilen, t, YAN_GOZLEM_PENCERESI)
           for t in tohumlar]
    with Pool(min(isci, len(yan))) as havuz:
        ham2 = havuz.map(_is, yan, chunksize=1)
    hata = next((h for _s, h in ham2 if h is not None), None)
    if hata:
        print(f"  yan gozlem PATLADI: {hata[:200]}")
        return 1
    ort2 = ist.mean(s["pdr"] for s, _h in ham2)
    print(f"  YAN GOZLEM ({YAN_GOZLEM_KOLU}, kisa pencere): PDR {ort2:.4f}")
    print("     KAPI DEGIL: o koldaki tavan (0,917) yukun degil,")
    print("        mobilitenin sinuridir.")
    return 0


if __name__ == "__main__":
    DS.secimi_oku()                         # K-183
    print(f"  DUNYA: {DS.secili()}")
    # Windows `spawn` için: havuz bu blok dışında açılmaz.
    BOLUMLER = {"tarama": main, "marj": marj, "esler": esler,
                "duman": duman}
    _secim = sys.argv[1:] or ["tarama"]
    raise SystemExit(max(BOLUMLER[_a]() for _a in _secim))
