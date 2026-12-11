"""
ANA DENEYİN KOŞUMU — `v2/06` ve `v2/12` §3'ün planı; K-272'nin "görülen
teknik eksik"i (tam satırı saklayan koşum).

Üretici:
    PYTHONIOENCODING=utf-8 py -3.11 -u kalibrasyon/ana_deney_kosum.py <komut> \
        --tohumlar <1003,1004 | 2000-2039> [--hucreler birincil,ikiz,dayaniklilik] \
        [--kollar aodv,olsrv2,babel,desparete6,desparete6_katmansiz,en_guvenilir_kahin] \
        [--isci 8] [--dizin <yol>] [--mod standart|kisa|test] \
        [--ana-deney] [--hatalari-yeniden]

    komut  plan     planın seçilen kesiti ve durumu; simülasyon yok
           kos      bekleyen koşuları koşar, sonunda geçerlik denetimi
           denetim  yalnız geçerlik denetimi (`analiz/ana_deney.py`)

Plan, hücreler, kollar ve saklama biçimi `analiz/ana_deney.py`dedir (tek
yer); analiz de oradadır. Bölme planı dayatılmaz: hücre, kol ve tohum
listesi parametredir, her alt küme koşulabilir; seçilen kesit planın dışına
çıkamaz: katman kapalı kol (K-267) ve kâhin (K-275) yalnız birincilde;
plan 14 (hücre, kol) × 40 tohum = 560 koşu.

🔒 KONFİG VE FABRİKA MEVCUT ARAÇLARDAN — konfig ölçüm aracının yoludur
(`kalibrasyon/kayip_anatomisi.py::_is`: `DS.konfig(senaryo="formasyon-
<sınıf>", trafik_deseni="yere_toplama", tehdit_senaryosu=…)`, dayanıklılık
hücresinde `tehdit_acik_s`/`tehdit_sessiz_s`); protokol fabrikası
`kalibrasyon/aodv_uygunluk.py::_fabrika` (DESPARETE 6'nın tam ve katman
kapalı kolu dâhil), kâhin `kalibrasyon/kahin.py::EnGuvenilirKahin` (ölçüm
aracındaki gibi). Koşu yalındır: `Kosu(kur, fabrika).kostur()` ve
`sonuc_satiri`. Ölçüm aracının kancaları (kayıp anatomisi) yoktur;
simülasyon aynıdır (`tests2/test_ana_deney.py` sınar). Bir koşunun
anatomisi gerekirse aynı tohum aynı dondurulmuş kopyadan
`kayip_anatomisi.py` ile yeniden koşulur: simülasyon belirlenimcidir.

🔒 TAM SATIR SAKLANIR — `analiz/ana_deney.py`nin biçimiyle: koşu başına
`<dizin>/<hücre>/<kol>/<tohum>.json.gz`, atomik yazım. Satırın yanına
koşumun kaydı (`kosum`) girer: onay çerçevesinin süresi (`analiz/` kanal
süresini hesaplamaz, K-269), ölçüm aletlerinin ve analizin kod özetleri,
duvar süresi, satırın boyutu.

🔒 BİTEN ATLANIR, KESİLEN SÜRER — biten koşu dosyasının varlığından
bilinir; aynı komut kaldığı yerden sürer, yarım dosya olmaz. Hata veren koşu
hata kaydı bırakır ve kendiliğinden YENİDEN KOŞULMAZ (§7: geçersiz koşu
yeniden koşulmaz, sebebi aranır); `--hatalari-yeniden` kaydı silmeden
kenara alır (adına zaman eklenir) ve koşuyu yeniden koşar — dış sebeple
kesilen koşu için (§7: aynı tohumla tamamlanır).

🔒 HER KOŞU AYRI SÜREÇTE (`maxtasksperchild=1`) — bir koşunun önbellekleri
ve süreç durumu sonrakine taşınmaz; sonuç, koşunun hangi işçide hangi
koşudan sonra koştuğuna bağlı olamaz.

🔒 SONUÇ BASILMAZ (§7, K-270) — ilerleme satırı ve sondaki denetim yalnız
geçerliği, süreyi ve boyutu basar; hipotezlerin hiçbir ölçüsünü basmaz.
Parçalar arasında yalnız geçerlik denetimi yapılır.

🔒 ANA DENEY TOHUMLARI (2000–2039) mühürden önce koşulmaz (`v2/06` §0.2):
`kos` onları `--ana-deney` verilmeden reddeder; kısa ve test modunda hiç
koşulmaz. `plan` ve `denetim` simülasyon yapmadığı için ana deney
tohumlarını bayraksız listeler ve denetler. Ana deney tohumları geliştirme
tohumlarıyla aynı seçimde olamaz ve varsayılan dizinleri ayrıdır: ana deney
`ciktilar2/ana_deney/`, geliştirme tohumları standart modda
`ciktilar2/ana_deney_gelistirme/` (`analiz/ana_deney.py::varsayilan_dizin`);
dizinin kimliği tohum türünü taşır, iki tür tek dizinde karışmaz. Uzun koşu
dondurulmuş kopyadan yapılır (`arsiv/teshis/faz4_2026-09-26/dondur.py`):
betik kendi kök dizininin kodunu kullanır ve sonuçları varsayılan olarak o
kökün `ciktilar2/` dizinine yazar.

🔒 BEKÇİ — bir işçi dışarıdan öldürülürse havuz onun sonucunu sonsuza dek
bekleyebilir. `--bekci-sa` saat (varsayılan 6; en uzun tek koşu ~3,7 sa)
boyunca hiçbir koşu bitmezse havuz sonlandırılır ve betik 3 ile çıkar; aynı
komut yeniden çalıştırılınca kaldığı yerden sürer (biten koşular diskte).

Modlar: `standart` ana deneyin dünyası ve penceresi (referans dünya; ısınma
50 · ölçüm bitişi 320 · koşu bitişi 350 s, `Konfig` varsayılanı) · `kisa`
referans dünyada ölçüm aracının kısa penceresi (açılma 5 · ısınma 10 ·
ölçüm bitişi 40 · koşu bitişi 50 s; hattın hızlı denemesi) · `test` küçük
test dünyası (`tests2/test_kosum.py::KUCUK`, durağan, 8 s; yalnız hattın
mekaniği). Kısa ve test modu yalnız geliştirme tohumlarıyla, ayrı dizine.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import traceback
from multiprocessing import Pool
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
if str(KOK) not in sys.path:
    sys.path.insert(0, str(KOK))

from analiz.ana_deney import (ANA_DENEY_TOHUMLARI, HUCRELER, MODLAR,  # noqa: E402
                              denetim, dizin_kimligi, envanter,
                              gz_yaz, hata_yolu, json_yaz, kosu_yolu, secim,
                              tohum_turu, tohumlari_oku,
                              varsayilan_dizin)
from kalibrasyon import dunya_secimi as DS  # noqa: E402  (K-183)
from sim2.cekirdek.degismezler import dogrula  # noqa: E402

__all__ = ["konfig_kur", "fabrika_kur", "kos_is", "kos", "plan_metni"]

# Modun dünyası.
_DUNYA = {"standart": "referans_2026", "kisa": "referans_2026",
          "test": "olcek_1_50"}
# Uzun koşuları öne almak için sıra (en uzun önce; `v2/12` §3'ün ölçülen
# adım süreleri: AODV-k en uzun, kâhin en kısa; birincil en uzun hücre).
# Yalnız duvar süresini etkiler, sonucu değil.
_SIRA_KOL = ("aodv", "babel", "desparete6", "desparete6_katmansiz", "olsrv2",
             "en_guvenilir_kahin")
_SIRA_HUCRE = ("birincil", "dayaniklilik", "ikiz")
# Dünyayı değiştiren ortam değişkenleri (K-185, K-259 duyarlılıkları):
# ana deneyin koşumunda tanımlı olamaz.
_DUNYA_DEGISTIRENLER = (DS.ALAN_ORTAM, DS.DUGUM_ORTAM, DS.EK_KAYIP_ORTAM)


def _dunya_ortamini_denetle() -> None:
    for ortam in _DUNYA_DEGISTIRENLER:
        dogrula(ortam not in os.environ,
                f"{ortam} tanımlı — dünyayı değiştirir, ana deneyin "
                f"koşumunda kullanılamaz")


def _mod_farki(mod: str) -> dict:
    """Modun konfig farkı (standart modda yok)."""
    if mod == "standart":
        return {}
    if mod == "kisa":
        # Ölçüm aracının kısa penceresi (`kayip_anatomisi.py`, `--kisa`):
        # karıştırıcı 5 s'de açılır, pencere `aodv_uygunluk.DUMAN_PENCERESI`.
        from kalibrasyon.aodv_uygunluk import DUMAN_PENCERESI
        return {"karistirici_baslangic_s": 5.0, **DUMAN_PENCERESI}
    dogrula(mod == "test", f"bilinmeyen mod: {mod!r}")
    if str(KOK / "tests2") not in sys.path:
        sys.path.insert(0, str(KOK / "tests2"))
    from test_kosum import KUCUK
    # Küçük test dünyası, 8 s: birincilin açık dönemi pencerede başlar
    # (açılma 2 s), sessiz dönemi pencereye girmez. Hattın mekaniği için.
    return {**KUCUK, "karistirici_baslangic_s": 2.0, "isinma_s": 1.0,
            "olcum_bitis_s": 7.0, "kosu_bitis_s": 8.0}


def konfig_kur(hucre: str, tohum: int, mod: str = "standart"):
    """Bir (hücre, tohum) koşusunun konfigürasyonu — ölçüm aracının yolu
    (`kayip_anatomisi.py::_is`): `DS.konfig(kol=…, senaryo=…, tohum=…,
    trafik_deseni="yere_toplama", tehdit_senaryosu=…)`. `kol` yalnız
    etikettir (tedavi alanı; kurulum özetine ve simülasyona girmez)."""
    dogrula(mod in MODLAR, f"bilinmeyen mod: {mod!r}")
    _dunya_ortamini_denetle()
    h = HUCRELER[hucre]
    os.environ[DS.ORTAM] = _DUNYA[mod]
    parametre = dict(kol="ana_deney", senaryo=h.senaryo, tohum=tohum,
                     trafik_deseni="yere_toplama", **dict(h.konfig_farki))
    parametre.update(_mod_farki(mod))
    if mod == "test":
        parametre["senaryo"] = h.senaryo.replace("formasyon", "statik", 1)
    kfg = DS.konfig(**parametre)
    dogrula(kfg.dunya == _DUNYA[mod], f"dünya {kfg.dunya}, beklenen "
            f"{_DUNYA[mod]}")
    return kfg


def fabrika_kur(kol: str, kur, kfg):
    """Kolun protokol fabrikası — ölçüm aracındaki gibi: kâhin kanal
    grafiğiyle, öteki kollar `aodv_uygunluk._fabrika`dan."""
    if kol == "en_guvenilir_kahin":
        from kalibrasyon.kahin import EnGuvenilirKahin, KanalGrafigi
        grafik = KanalGrafigi(kur)
        return lambda i: EnGuvenilirKahin(i, grafik)
    from kalibrasyon.aodv_uygunluk import DESPARETE6_PROFILLERI, _fabrika
    dogrula(kol in ("aodv", "olsrv2", "babel")
            or kol in DESPARETE6_PROFILLERI, f"planda olmayan kol: {kol!r}")
    return _fabrika(kol, kfg)


def _utc() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def kos_is(is_: dict) -> dict:
    """Havuz işçisi — bir (hücre, kol, tohum) koşusu. Satırı kendi yazar;
    ana sürece yalnız kısa bir durum döner (sonuç ölçüsü yok)."""
    from sim2.cekirdek import kimlik as K
    from sim2.kanal.cerceve import cerceve_kur
    from sim2.kosum.kosu import Kosu
    from sim2.kosum.kurulum import kurulum_yap
    from sim2.kosum.sonuc import _donustur, sonuc_satiri

    t0 = time.perf_counter()
    h, k, t, mod, dizin = (is_["hucre"], is_["kol"], is_["tohum"], is_["mod"],
                           is_["dizin"])
    ozet = {"hucre": h, "kol": k, "tohum": t}
    meta = {**ozet, "mod": mod, "dunya": _DUNYA[mod], "kod_koku": str(KOK),
            "kalibrasyon_hash": K.arac_hash(KOK / "kalibrasyon"),
            "analiz_hash": K.arac_hash(KOK / "analiz"),
            "baslangic_utc": _utc(), "pid": os.getpid()}
    try:
        kfg = konfig_kur(h, t, mod)
        kur = kurulum_yap(kfg)
        kosu = Kosu(kur, fabrika_kur(k, kur, kfg))
        kosu.kostur()
        satir = sonuc_satiri(kur, kosu.dugumler, k)
        meta["onay_sure_s"] = cerceve_kur(kfg, "onay").sure_s
        metin = json.dumps(satir, ensure_ascii=False, default=_donustur)
        meta["satir_bayt"] = len(metin.encode("utf-8"))
        meta["sure_s"] = round(time.perf_counter() - t0, 1)
        meta["bitis_utc"] = _utc()
        gz = gz_yaz(kosu_yolu(dizin, h, k, t),
                    '{"kosum":' + json.dumps(meta, ensure_ascii=False)
                    + ',"satir":' + metin + "}")
        return {**ozet, "gecerli": bool(satir["korunum"]["gecerli"]),
                "kuyrukta": satir["korunum"]["kuyrukta"],
                "sure_s": meta["sure_s"], "satir_bayt": meta["satir_bayt"],
                "gz_bayt": gz}
    except Exception as hata:                                   # noqa: BLE001
        meta["sure_s"] = round(time.perf_counter() - t0, 1)
        kayit = {"kosum": meta, "hata": f"{type(hata).__name__}: {hata}",
                 "iz": traceback.format_exc()[-4000:]}
        json_yaz(hata_yolu(dizin, h, k, t), kayit)
        return {**ozet, "hata": kayit["hata"], "sure_s": meta["sure_s"]}


def _sira(is_: dict) -> tuple:
    return (_SIRA_KOL.index(is_["kol"]), _SIRA_HUCRE.index(is_["hucre"]),
            is_["tohum"])


def _gunluk(dizin: Path, metin: str) -> None:
    dizin.mkdir(parents=True, exist_ok=True)
    with open(dizin / "gunluk.txt", "a", encoding="utf-8") as f:
        f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {metin}\n")


def _denetle_secim(tohumlar: list[int], mod: str, ana_deney: bool) -> None:
    dogrula(mod in MODLAR, f"bilinmeyen mod: {mod!r} — {MODLAR}")
    ana = [t for t in tohumlar if t in ANA_DENEY_TOHUMLARI]
    if ana:
        dogrula(mod == "standart",
                "ana deney tohumları yalnız standart modda koşulur")
        dogrula(ana_deney,
                f"ana deney tohumları ({len(ana)} tohum) mühürden önce "
                f"koşulmaz (`v2/06` §0.2); mühürden sonra `--ana-deney` ile")


def plan_metni(dizin: str | Path, tohumlar: list[int], hucreler=None,
               kollar=None) -> list[str]:
    env = envanter(dizin, tohumlar, hucreler, kollar)
    cikti = [f"dizin {Path(dizin)} · tohumlar {len(tohumlar)} · koşu "
             f"{len(env)}"]
    for h, k in secim(hucreler, kollar):
        e = [x[3] for x in env if x[0] == h and x[1] == k]
        cikti.append(f"  {h:<13} {k:<22} bitti {e.count('bitti'):>3} · hata "
                     f"{e.count('hata'):>3} · bekliyor {e.count('bekliyor'):>3}")
    cikti.append(f"  toplam: bitti {sum(1 for x in env if x[3] == 'bitti')} · "
                 f"hata {sum(1 for x in env if x[3] == 'hata')} · bekliyor "
                 f"{sum(1 for x in env if x[3] == 'bekliyor')}")
    return cikti


def _sonuclari_topla(it, toplam: int, bekci_s: float, bildir) -> bool:
    """Havuzun sonuçlarını bekçiyle toplar. `bekci_s` boyunca hiçbir koşu
    bitmezse `False` döner: havuz takılmıştır (ör. bir işçi dışarıdan
    öldürüldü ve sonucu hiç gelmeyecek). Bütün sonuçlar geldiyse `True`."""
    from multiprocessing import TimeoutError as ZamanAsimi
    for n in range(1, toplam + 1):
        try:
            r = it.next(timeout=bekci_s)
        except ZamanAsimi:
            return False
        bildir(n, r)
    return True


def kos(tohumlar: list[int], hucreler=None, kollar=None, isci: int = 8,
        dizin: str | Path | None = None, mod: str = "standart",
        ana_deney: bool = False, hatalari_yeniden: bool = False,
        yaz=print, bekci_s: float = 6 * 3600.0) -> int:
    """Seçilen kesitin bekleyen koşularını koşar, sonunda denetler. Çıkış:
    0 bu partide hata yok ve denetim temiz (uyarılar bozmaz); 1 hata ya da
    denetim sorunu; 3 bekçi havuzu sonlandırdı (aynı komut kaldığı yerden
    sürer). `isci = 0` koşuları aynı süreçte sırayla koşar (test ve hata
    ayıklama için; bekçi yok)."""
    from sim2.cekirdek.kimlik import arac_hash

    tohumlar = sorted(set(tohumlar))
    _denetle_secim(tohumlar, mod, ana_deney)
    tur = tohum_turu(tohumlar)
    _dunya_ortamini_denetle()
    dogrula(isci >= 0, "işçi sayısı negatif olamaz")
    dogrula(bekci_s > 0.0, "bekçinin süresi pozitif olmalı")
    dizin = Path(dizin) if dizin is not None else varsayilan_dizin(mod,
                                                                    tohumlar)
    dizin_kimligi(dizin, mod, _DUNYA[mod], tur)
    env = envanter(dizin, tohumlar, hucreler, kollar)
    dogrula(bool(env), "seçilen kesit planda hiç koşu içermiyor")
    if hatalari_yeniden:
        damga = time.strftime("%Y%m%dT%H%M%S")
        for h, k, t, d in env:
            if d == "hata":
                eski = hata_yolu(dizin, h, k, t)
                os.replace(eski, eski.with_name(f"{t}.hata.{damga}.json"))
        env = envanter(dizin, tohumlar, hucreler, kollar)
    isler = sorted(({"hucre": h, "kol": k, "tohum": t, "mod": mod,
                     "dizin": str(dizin)} for h, k, t, d in env
                    if d == "bekliyor"), key=_sira)
    yaz("=" * 78)
    yaz(f"ANA DENEY KOŞUMU — mod {mod} · dünya {_DUNYA[mod]} · dizin {dizin}")
    yaz(f"  kod kökü {KOK}" + ("" if "kopya" in KOK.name else
                               " (asıl ağaç; uzun koşu dondurulmuş kopyadan)"))
    yaz(f"  arac_hash {arac_hash()} · işçi {isci} · koşu: seçilen "
        f"{len(env)}, bitmiş {sum(1 for e in env if e[3] == 'bitti')}, hata "
        f"kaydı {sum(1 for e in env if e[3] == 'hata')}, koşulacak "
        f"{len(isler)}")
    yaz("=" * 78)
    _gunluk(dizin, f"parti basla · mod {mod} · tohum {tohumlar[0]}–"
                   f"{tohumlar[-1]} ({len(tohumlar)}) · hücre "
                   f"{hucreler or 'hepsi'} · kol {kollar or 'hepsi'} · "
                   f"koşulacak {len(isler)} · işçi {isci}")
    t0 = time.perf_counter()
    hatali = 0

    def bildir(n: int, r: dict) -> None:
        nonlocal hatali
        ad = f"{r['hucre']:<13} {r['kol']:<22} {r['tohum']}"
        if "hata" in r:
            hatali += 1
            yaz(f"  🔴 {n:>4}/{len(isler)} {ad}: {r['hata']}")
            _gunluk(dizin, f"hata {ad.split()} {r['hata'][:200]}")
            return
        yaz(f"  {n:>4}/{len(isler)} {ad} · "
            f"{'geçerli' if r['gecerli'] else '🔴 GEÇERSİZ'} · "
            f"{r['sure_s'] / 60:.1f} dk · satır {r['satir_bayt'] / 1e6:.2f} MB"
            f" · dosya {r['gz_bayt'] / 1e6:.2f} MB · kuyrukta {r['kuyrukta']}")
        _gunluk(dizin, f"bitti {r['hucre']} {r['kol']} {r['tohum']} · "
                       f"{'gecerli' if r['gecerli'] else 'GECERSIZ'} · "
                       f"{r['sure_s']:.0f} s")

    tamam = True
    if isler:
        if isci == 0:
            for n, is_ in enumerate(isler, 1):
                bildir(n, kos_is(is_))
        else:
            with Pool(min(isci, len(isler)), maxtasksperchild=1) as havuz:
                tamam = _sonuclari_topla(
                    havuz.imap_unordered(kos_is, isler, chunksize=1),
                    len(isler), bekci_s, bildir)
                if not tamam:
                    havuz.terminate()
    sure = time.perf_counter() - t0
    if not tamam:
        yaz(f"  🔴 bekçi: {bekci_s / 3600:.1f} sa boyunca hiçbir koşu bitmedi "
            f"— havuz sonlandırıldı. Biten koşular diskte; aynı komut kaldığı "
            f"yerden sürer.")
        _gunluk(dizin, f"bekci · {bekci_s:.0f} s boyunca koşu bitmedi · "
                       f"havuz sonlandırıldı · {sure / 3600:.2f} sa")
        return 3
    _gunluk(dizin, f"parti bitti · {len(isler)} koşu · hata {hatali} · "
                   f"{sure / 3600:.2f} sa")
    satirlar, sorunlar = denetim(dizin, tohumlar, hucreler, kollar)
    yaz("")
    yaz("\n".join(satirlar))
    yaz(f"\n  partinin duvar süresi {sure / 3600:.2f} sa · bu partide hata "
        f"{hatali}")
    return 0 if hatali == 0 and all(t == "uyari" for t, _ in sorunlar) else 1


def main(argv: list[str] | None = None) -> int:
    """Komut satırı; sözleşme ihlali (ör. bayraksız ana deney tohumu) tek
    satırlık mesajla ve çıkış 2 ile döner."""
    from analiz.istatistik import AnalizHatasi
    from sim2.cekirdek.degismezler import DegismezHatasi
    try:
        return _main(argv)
    except (AnalizHatasi, DegismezHatasi) as hata:
        print(f"🔴 {hata}")
        return 2


def _main(argv: list[str] | None) -> int:
    ap = argparse.ArgumentParser(description="Ana deneyin koşumu")
    ap.add_argument("komut", choices=("plan", "kos", "denetim"))
    ap.add_argument("--tohumlar", required=True)
    ap.add_argument("--hucreler", default=None)
    ap.add_argument("--kollar", default=None)
    ap.add_argument("--isci", type=int, default=8)
    ap.add_argument("--dizin", default=None)
    ap.add_argument("--mod", default="standart", choices=MODLAR)
    ap.add_argument("--ana-deney", action="store_true",
                    help="ana deney tohumlarına izin — yalnız mühürden sonra")
    ap.add_argument("--hatalari-yeniden", action="store_true")
    ap.add_argument("--bekci-sa", type=float, default=6.0,
                    help="bu kadar saat hiçbir koşu bitmezse havuzu "
                         "sonlandır (en uzun tek koşu ~3,7 sa)")
    a = ap.parse_args(argv)
    tohumlar = tohumlari_oku(a.tohumlar)
    hucreler = a.hucreler.split(",") if a.hucreler else None
    kollar = a.kollar.split(",") if a.kollar else None
    dizin = Path(a.dizin) if a.dizin else varsayilan_dizin(a.mod, tohumlar)
    if a.komut == "plan":
        # `plan` simülasyon yapmaz: bayrak kuralı (`--ana-deney`) yalnız
        # `kos` içindir; burada yalnız mod denetlenir.
        _denetle_secim(tohumlar, a.mod, True)
        print("\n".join(plan_metni(dizin, tohumlar, hucreler, kollar)))
        return 0
    if a.komut == "denetim":
        satirlar, sorunlar = denetim(dizin, tohumlar, hucreler, kollar)
        print("\n".join(satirlar))
        return 1 if any(t != "uyari" for t, _ in sorunlar) else 0
    return kos(tohumlar, hucreler, kollar, a.isci, dizin, a.mod, a.ana_deney,
               a.hatalari_yeniden, bekci_s=a.bekci_sa * 3600.0)


if __name__ == "__main__":
    raise SystemExit(main())
