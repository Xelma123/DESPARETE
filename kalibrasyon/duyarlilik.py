"""Duyarlılık denetimi: hangi parametreler sonucu belirliyor (`v2/07` §11.3).

Üretici:
    PYTHONIOENCODING=utf-8 python -u kalibrasyon/duyarlilik.py statik
    PYTHONIOENCODING=utf-8 python -u kalibrasyon/duyarlilik.py hareketli

Köken defterindeki gerekçesiz parametreler ikiye ayrılır: sonucu etkileyenler
gerekçelendirilir, etkilemeyenler (`DUYARSIZ`) beyan edilir. `DUYARSIZ` yalnız
ölçümle yazılır.

Her koşuda iki kâhin ölçülür:

    y1 = PDR(`en_guvenilir_kahin`)
    y2 = PDR(`en_kisa_yol_kahin`)
    y3 = y1 − y2   (ölçütün bedeli)

İki kâhin aynı dünyayı, trafiği ve kanalı görür, yalnız yönlendirme ölçütleri
farklıdır; bu yüzden y3 protokol sıralamasının duyarlılığı için bir vekildir.
Protokol sıralamasının kendisi burada ölçülmez.

Karşılaştırma eşleştirilmiştir: tohum başına fark alınır, band farkların kendi
2 SE'sidir. Tohumlar arası yayılım kullanılsaydı band 0,13-0,20 olur ve hiçbir
parametre duyarlı çıkmazdı.

    parmak izi aynı               → `OLCULEMEDI` (bu kolda etkisiz)
    farklı, band içinde, |Δ| < R  → `DUYARSIZ`
    band dışında ya da |Δ| ≥ R    → `DUYARLI`

Parmak izi "duyarsız" ile "ölçülemedi"yi ayırır: simülasyon belirlenimci olduğu
için hesaba giren her parametre çıktının bir yerini değiştirir. R
(`R_ESLESTIRILMIS`) deneyin çözünürlüğüdür; yayılımı büyük bir çıktıdaki büyük
etki band testini geçebildiği için ikinci koşul gerekir (`cozunurluk.py`,
K-132).

Beş tohumla 2 SE katı bir %95 testi değildir, ölçüt `DUYARLI` demeye yatkındır;
yanlışlıkla `DUYARSIZ` demek daha pahalı bir hatadır. Her parametre tek başına
oynatılır, birlikte etkiler görülmez. Oynatma ×2 ve ×0,5'tir; tam sayılar
yuvarlanır, geçersiz değerler `GECERSIZ` diye raporlanır.
"""

from __future__ import annotations

import dataclasses
import importlib
import math
import statistics as ist
import sys
import time
from multiprocessing import Pool
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
if str(KOK) not in sys.path:
    sys.path.insert(0, str(KOK))

from sim2.kosum.kosu import Kosu  # noqa: E402
from sim2.kosum.kurulum import kurulum_yap  # noqa: E402
from sim2.olcum.metrikler import metrik_sozlugu  # noqa: E402
from sim2.yapilandirma.konfig import Konfig  # noqa: E402
from kalibrasyon import dunya_secimi as DS  # noqa: E402  (K-183)
from sim2.yapilandirma.kokenler import KOKENLER  # noqa: E402
from kalibrasyon.kahin import (EnGuvenilirKahin,  # noqa: E402
                               EnKisaYolKahin, KanalGrafigi)

TOHUMLAR = (1000, 1001, 1002, 1003, 1004)
CARPANLAR = (0.5, 2.0)

# Deneyin eşleştirilmiş çözünürlüğü (K-132). Karar mantığında kullanılır.
# Üretici: `py -3.11 -u kalibrasyon/cozunurluk.py --dunya referans_2026 --hucre
# birincil --tohum 40`
# Referans dünya, birincil hücre (formasyon-surekli, yere_toplama,
# derin_sizma), 48 örnekli kâhin (K-215, K-223;
# `arsiv/teshis/denetim_duzeltme_2026-10-09/A2_cozunurluk.txt`). Eşleştirilmiş
# değer seçildi, çünkü birincil test (`06` §7) ve bu aletin farkı da
# eşleştirilmiştir. `cozunurluk.py` R'yi yeniden ölçüp bu sabitle
# karşılaştırır.
R_ESLESTIRILMIS: float = 0.0126

# Kısa pencere, tamamen karıştırılmış evrede: sorulan şey bir değer değil, bir
# parametrenin çıktıyı etkileyip etkilemediğidir.
PENCERE = dict(karistirici_baslangic_s=5.0, isinma_s=10.0,
               olcum_bitis_s=40.0, kosu_bitis_s=50.0)

# Senaryo adının taşımadığı tedavi alanlarıyla adlandırılmış hücreler (K-186).
HUCRE_EKLERI: dict[str, dict] = {
    "birincil": {"trafik_deseni": "yere_toplama",
                 "tehdit_senaryosu": "derin_sizma"},
}

# `TEDAVI` kovasındakiler deneyin eksenidir, taranmaz.
ADAYLAR: tuple[str, ...] = tuple(sorted(
    ad for ad, (kova, _) in KOKENLER.items()
    if kova in ("SINANMAMIS", "KOL_TANIMI") and "::" not in ad))

_ALANLAR = {f.name: f for f in dataclasses.fields(Konfig)}

# Oynatmanın tabanı seçili dünyanın değeridir (K-198). Referans dünya pek çok
# alanı değiştirdiği için dataclass varsayılanı taban alınamaz.
_TABAN_KONFIG: list = []


def _taban_degeri(ad: str, varsayilan):
    if not DS.referans_mi():
        return varsayilan
    if not _TABAN_KONFIG:
        _TABAN_KONFIG.append(DS.konfig(kol="duyarlilik",
                                       senaryo="statik-surekli",
                                       tohum=TOHUMLAR[0], **PENCERE))
    return getattr(_TABAN_KONFIG[0], ad)


# Olasılık eşikleri (K-213): 0,90 düz çarpılınca ×2'de 1,8 olurdu. Çarpılan,
# tolere edilen kayıp payıdır (1 − p): ×0,5 → 0,95, ×2 → 0,80.
OLASILIK_SABITLERI: frozenset[str] = frozenset({
    "kalibrasyon/kahin.py::ATLAMA_ESIGI",
})
# Korelasyon katsayıları zaman sabiti üzerinden oynatılır (K-224): α =
# exp(−adım/τ), τ×c ⇔ α^(1/c).
KORELASYON_KATSAYILARI: frozenset[str] = frozenset({"gm_alfa"})


def _modul_sabiti(ad: str):
    """`"sim2/dunya/mobilite.py::ISTASYON_TUTMA_S"` → (modül, ad, değer)."""
    yol, _, sabit = ad.partition("::")
    modul = importlib.import_module(yol.removesuffix(".py").replace("/", "."))
    return modul, sabit, getattr(modul, sabit)


def _oynat(ad: str, carpan: float):
    """Parametrenin oynatılmış değeri; oynatılamıyorsa `None`.

    Tür konfigden okunur. `yol::AD` bir modül sabitidir; türü değerinden
    okunur, işçide koşudan önce değiştirilir ve sonra geri alınır (`_kos`).
    """
    if "::" in ad:
        _m, _a, deger = _modul_sabiti(ad)
        if ad in OLASILIK_SABITLERI:
            return 1.0 - (1.0 - deger) * carpan
        if isinstance(deger, bool):
            return not deger
        if isinstance(deger, int):
            yeni = round(deger * carpan)
            return yeni if yeni != deger else None
        return deger * carpan
    alan = _ALANLAR.get(ad)
    if alan is None:
        return None
    # Oynatma, taramanın kullandığı değere göredir; `PENCERE` üç zaman alanını
    # değiştirir.
    varsayilan = PENCERE.get(ad, _taban_degeri(ad, alan.default))
    if ad in KORELASYON_KATSAYILARI:
        return varsayilan ** (1.0 / carpan)
    tip = str(alan.type)
    if tip == "bool":
        return not varsayilan
    if tip == "int":
        yeni = int(round(varsayilan * carpan))
        return yeni if yeni != varsayilan else None
    if tip == "float":
        return varsayilan * carpan
    if ad == "modulasyon":
        # `str` alan için öteki modülasyon denenir.
        from sim2.kanal.kanal import MODULASYONLAR
        digeri = [m for m in MODULASYONLAR if m != varsayilan]
        return digeri[0] if digeri else None
    if ad == "karistirici_guc_override_dbm":
        # dBm logaritmiktir, çarpılmaz: taban güç (eski dünyada −15,0 dBm,
        # referansta o dünyanın etkin gücü; K-198) ±3 dB oynatılır.
        taban = (_taban_degeri("karistirici_guc_dbm", -15.0)
                 if DS.referans_mi() else -15.0)
        return taban + (3.0 if carpan > 1.0 else -3.0)
    if ad == "karistirici_konum":
        # Varsayılan `None` alan merkezidir. Oynatma, karıştırıcıyı alanın ¼ ya
        # da ¾'üne taşır (K-198).
        en = (_taban_degeri("alan_en_m", 1800.0) if DS.referans_mi()
              else 1800.0)
        return (0.25 * en, 0.25 * en) if carpan > 1.0 else (0.75 * en,
                                                             0.75 * en)
    return None


def _kos(senaryo: str, tohum: int, alet: str, ek: dict):
    # `ek`, `PENCERE` alanlarını değiştirebilir.
    modul_ek = {a: d for a, d in ek.items() if "::" in a}
    ek = {a: d for a, d in ek.items() if "::" not in a}
    eskiler = []
    try:
        for ad, deger in modul_ek.items():
            modul, sabit, eski = _modul_sabiti(ad)
            eskiler.append((modul, sabit, eski))
            setattr(modul, sabit, deger)
        kfg = DS.konfig(kol="duyarlilik", senaryo=senaryo, tohum=tohum,
                        **{**PENCERE, **ek})
        kur = kurulum_yap(kfg)
        if alet == "en_guvenilir_kahin":
            g = KanalGrafigi(kur)
            kosu = Kosu(kur, lambda i: EnGuvenilirKahin(i, g))
        else:
            g = KanalGrafigi(kur)
            kosu = Kosu(kur, lambda i: EnKisaYolKahin(i, g))
        kosu.kostur()
    finally:
        for modul, sabit, eski in reversed(eskiler):
            setattr(modul, sabit, eski)
    s = metrik_sozlugu(kur.sayaclar.disa_ver(), kur.paket_defteri,
                       kur.rota_defteri)
    say = kur.sayaclar
    # Parmak izi: "duyarsız" ile "ölçülemedi"yi ayırır.
    izi = (int(say.oku("teslim_paket")), int(say.oku("mac_deneme")),
           int(say.oku("kontrol_cerceve")),
           repr(s["gecikme_ort_s_pencere"]))
    return (s["pdr_pencere"], izi)


def _is(gorev):
    """Havuz işçisi; Windows `spawn` için modül düzeyinde."""
    senaryo, tohum, alet, ek = gorev
    try:
        return _kos(senaryo, tohum, alet, ek), None
    except Exception as hata:                       # noqa: BLE001
        return None, f"{type(hata).__name__}: {hata}"


CIKTILAR = ("pdr_etx", "pdr_atlama", "olcut_bedeli")


def _esli_fark(bozuk: dict, taban: dict) -> dict[str, tuple[float, float]]:
    """Tohum başına fark; ortalama ve 2 SE. Aynı tohumda iki koşu aynı dünyayı
    görür, tohumlar arası varyans farkta düşer."""
    cikti: dict[str, tuple[float, float]] = {}
    for ad in CIKTILAR:
        farklar = [bozuk[t][ad] - taban[t][ad]
                   for t in sorted(taban) if t in bozuk]
        if not farklar:
            continue
        ort = ist.mean(farklar)
        band = (2.0 * ist.stdev(farklar) / math.sqrt(len(farklar))
                if len(farklar) > 1 else 0.0)
        cikti[ad] = (ort, band)
    return cikti


def tarama(senaryo: str, isci: int = 8, adaylar=None,
           taban_ek: dict | None = None) -> None:
    adaylar = tuple(adaylar or ADAYLAR)
    taban_ek = dict(taban_ek or {})
    aletler = ("en_guvenilir_kahin", "en_kisa_yol_kahin")
    print("=" * 100)
    print(f"DUYARLILIK TARAMASI — senaryo '{senaryo}' · {len(adaylar)} aday "
          f"· {len(TOHUMLAR)} tohum · carpanlar {CARPANLAR}")
    print("=" * 100)
    print("  OLCUT — IKI AYAK, biri yeterse DUYARLI (`cozunurluk.py`):")
    print("    band : etki KENDI hata payindan buyuk mu (istatistiksel)")
    print(f"    R    : |D| >= {R_ESLESTIRILMIS:.4f} mi — deneyin gorebilecegi")
    print("           en kucuk ESLESTIRILMIS fark (pratik)")
    print("  parmak izi BIREBIR ayniysa 'DUYARSIZ' DEGIL 'OLCULEMEDI'")
    print()

    gorevler, etiketler = [], []
    for alet in aletler:
        for tohum in TOHUMLAR:
            gorevler.append((senaryo, tohum, alet, dict(taban_ek)))
            etiketler.append(("__taban__", 1.0, alet, tohum))
    for ad in adaylar:
        for carpan in CARPANLAR:
            deger = _oynat(ad, carpan)
            if deger is None:
                continue
            for alet in aletler:
                for tohum in TOHUMLAR:
                    gorevler.append((senaryo, tohum, alet,
                                     {**taban_ek, ad: deger}))
                    etiketler.append((ad, carpan, alet, tohum))

    print(f"  toplam kosu: {len(gorevler)}  ·  {isci} isci")
    t0 = time.perf_counter()
    with Pool(isci) as havuz:
        ham = havuz.map(_is, gorevler, chunksize=1)
    print(f"  kosum suresi: {(time.perf_counter() - t0) / 60:.1f} dk\n")

    # Topla: (parametre, çarpan, alet, tohum)
    pdr: dict[tuple, float] = {}
    izler: dict[tuple, tuple] = {}
    hatalar: dict[tuple, str] = {}
    for (ad, carpan, alet, tohum), (sonuc, hata) in zip(etiketler, ham):
        if hata is not None:
            hatalar.setdefault((ad, carpan), hata)
            continue
        pdr[(ad, carpan, alet, tohum)] = sonuc[0]
        izler[(ad, carpan, alet, tohum)] = sonuc[1]

    def _tohumlar(ad, carpan):
        """`{tohum: {cikti: deger}}`: tohum başına üç çıktı."""
        cikti = {}
        for tohum in TOHUMLAR:
            a = pdr.get((ad, carpan, "en_guvenilir_kahin", tohum))
            b = pdr.get((ad, carpan, "en_kisa_yol_kahin", tohum))
            if a is None or b is None:
                continue
            cikti[tohum] = {"pdr_etx": a, "pdr_atlama": b,
                            "olcut_bedeli": a - b}
        return cikti

    taban = _tohumlar("__taban__", 1.0)
    taban_izi = {(alet, tohum): izler[("__taban__", 1.0, alet, tohum)]
                 for alet in aletler for tohum in TOHUMLAR
                 if ("__taban__", 1.0, alet, tohum) in izler}
    ort_taban = {k: ist.mean(t[k] for t in taban.values()) for k in CIKTILAR}

    print(f"  TABAN: " + " · ".join(f"{k} {v:.4f}"
                                    for k, v in ort_taban.items()))
    print("  Band artik TOHUM BASINA FARKLARIN yayilimindan; ortalamalarin")
    print("     yayilimindan DEGIL. Esleştirme yapisal oldugu icin tohumlar")
    print("     arasi varyans ortak-mod olarak dusuyor.")
    print()
    print(f"  {'parametre':<30} {'carpan':>7} {'d_pdr_etx':>10} "
          f"{'d_atlama':>10} {'d_bedel':>10} {'|D|/band':>10} "
          f"{'|D|/R':>8} {'karar':>12}")

    # `GECERSIZ` en yüksek önceliktir: koşulamayan bir parametre "bu kolda
    # etkisiz" diye raporlanmamalıdır.
    ONCELIK = {"OLCULEMEDI": 0, "duyarsiz": 1, "DUYARLI": 2, "GECERSIZ": 3}
    kararlar: dict[str, str] = {}
    satirlar = []
    for ad in adaylar:
        en = "OLCULEMEDI"
        for carpan in CARPANLAR:
            if (ad, carpan) in hatalar:
                satirlar.append((ad, carpan, None, "GECERSIZ"))
                en = "GECERSIZ"
                continue
            bozuk = _tohumlar(ad, carpan)
            if not bozuk:
                # Oynatma üretilemediyse parametre sınanmamıştır, etkisiz
                # sayılmaz.
                satirlar.append((ad, carpan, None, "OYNATILAMADI"))
                en = "GECERSIZ"
                continue
            farklar = _esli_fark(bozuk, taban)
            ayni = all(
                izler.get((ad, carpan, alet, tohum)) == taban_izi[(alet, tohum)]
                for (alet, tohum) in taban_izi
                if (ad, carpan, alet, tohum) in izler)
            # En büyük etki/band oranı. Band sıfırsa sıfırdan farklı her etki
            # duyarlıdır.
            oran = 0.0
            en_buyuk = 0.0
            for k, (fark, band) in farklar.items():
                en_buyuk = max(en_buyuk, abs(fark))
                if band > 0.0:
                    oran = max(oran, abs(fark) / band)
                elif abs(fark) > 0.0:
                    oran = float("inf")
            if ayni:
                karar = "OLCULEMEDI"
            elif oran > 1.0 or en_buyuk >= R_ESLESTIRILMIS:
                # İki koşuldan biri yeterse `DUYARLI`: etki kendi hata payından
                # büyük (band) ya da deneyin çözünürlüğünden büyük (R).
                karar = "DUYARLI"
            else:
                karar = "duyarsiz"
            satirlar.append((ad, carpan, (farklar, oran, en_buyuk), karar))
            if ONCELIK[karar] > ONCELIK[en]:
                en = karar
        kararlar[ad] = en

    for ad, carpan, veri, karar in satirlar:
        isaret = "* " if karar == "DUYARLI" else ""
        if veri is None:
            print(f"  {ad:<30} {carpan:>7.2f} {'—':>10} {'—':>10} "
                  f"{'—':>10} {'—':>15} {isaret + karar:>12}")
            continue
        farklar, oran, en_buyuk = veri
        o = "∞" if oran == float("inf") else f"{oran:.1f}x"
        r = f"{en_buyuk / R_ESLESTIRILMIS:.1f}R"
        print(f"  {ad:<30} {carpan:>7.2f} "
              f"{farklar['pdr_etx'][0]:>+10.5f} "
              f"{farklar['pdr_atlama'][0]:>+10.5f} "
              f"{farklar['olcut_bedeli'][0]:>+10.5f} {o:>10} {r:>8} "
              f"{isaret + karar:>12}")

    print()
    print("=" * 100)
    print("OZET")
    print("=" * 100)
    for etiket in ("GECERSIZ", "DUYARLI", "duyarsiz", "OLCULEMEDI"):
        adlar = sorted(a for a, k in kararlar.items() if k == etiket)
        isaret = "* " if etiket in ("DUYARLI", "GECERSIZ") else ""
        print()
        print(f"  {isaret}{etiket}  ({len(adlar)})")
        for a in adlar:
            print(f"    · {a}")
    if hatalar:
        print()
        print(f"  GECERSIZ OYNATMA ({len(hatalar)}) — bastirilmadi:")
        for (ad, carpan), h in sorted(hatalar.items()):
            print(f"    · {ad} x{carpan}: {h[:90]}")
    print()
    print("  'OLCULEMEDI' AKLAMA DEGILDIR: o parametre bu kolda hesaba")
    print("     hic girmedi. Canli oldugu bir kolda YENIDEN taranmali.")
    print("  'duyarsiz' = TEK BASINA oynatinca duyarsiz (OAT sinirlamasi)")
    print("     ve YALNIZ calisma noktasi ciktilarina. Protokol SIRALAMASININ")
    print("     duyarliligi gercek protokoller gerektirir — Faz 3.")


if __name__ == "__main__":
    # `_kos` dünyayı seçimden kurar (K-183); işçilere ortam değişkeniyle geçer.
    DS.secimi_oku()
    print(f"  DUNYA: {DS.secili()}")
    # Her parametre, etkin olduğu kolda taranır; `statik-surekli`de darbeli,
    # taramalı ve reaktif sabitleri hesaba girmez ve `OLCULEMEDI` çıkar.
    SENARYOLAR = {"statik": "statik-surekli",
                  "darbeli": "statik-surekli_darbeli",
                  "taramali": "statik-taramali",
                  "reaktif": "statik-reaktif",
                  "hareketli": "bagimsiz-surekli",
                  "gorev": "gorev-surekli",
                  "birincil": "formasyon-surekli"}
    argv = sys.argv[1:] or ["statik"]
    # `--tohum N`: eşiğe yakın kayıtlar daha çok tohumla yeniden ölçülebilir.
    # İlk tohum aynı kalır.
    if "--tohum" in argv:
        i = argv.index("--tohum")
        TOHUMLAR = tuple(range(TOHUMLAR[0], TOHUMLAR[0] + int(argv[i + 1])))
        argv = argv[:i] + argv[i + 2:]
    anahtar = argv[0]
    if anahtar not in SENARYOLAR:
        raise SystemExit(f"bilinmeyen: {anahtar} — {list(SENARYOLAR)}")
    secili = argv[1:] or None
    print(f"  tohum sayisi: {len(TOHUMLAR)} "
          f"({TOHUMLAR[0]}–{TOHUMLAR[-1]})")
    tarama(SENARYOLAR[anahtar], adaylar=secili,
           taban_ek=HUCRE_EKLERI.get(anahtar))
