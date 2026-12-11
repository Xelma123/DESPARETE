"""
ANA DENEY — plan, satırların saklanma biçimi, geçerlik denetimi ve analiz
tabloları (`v2/06` §0.4, §1–§3, §5, §7; `v2/12` §3). K-272'nin "görülen
teknik eksik"i: `analiz/` tam satırla çalışır, ölçüm aracı kayda yalnız özet
yazıyordu; ana deneyin verisini analiz tablolarına bağlayan hat budur.

    PYTHONIOENCODING=utf-8 py -3.11 -I analiz/ana_deney.py denetim \
        --dizin <koşum dizini> --tohumlar <tohumlar>
    PYTHONIOENCODING=utf-8 py -3.11 -I analiz/ana_deney.py analiz \
        --dizin <koşum dizini> --tohumlar <tohumlar> [--cikti <yol.md>] \
        [--b-guc 2000]

Koşum (simülasyon) `kalibrasyon/ana_deney_kosum.py`dedir. Bu modül
simülatörden hiçbir şey içe aktarmaz (`tests2/test_analiz.py` tarar).

🔒 PLAN TEK YERDE — hücreler, kollar ve ana deney tohumları burada yazılı;
koşum onları buradan alır, denetim ve analiz aynı listeyle tamlığı sınar.
Kaynak `v2/06` §1 ve `v2/12` §3: birincil 5 kol (dört protokol ve kâhin) ·
ikiz 4 · dayanıklılık 4 · Aile 3'te yalnız kapı kolu, birincilde (K-267) =
14 (hücre, kol) × 40 tohum = 560 koşu. Kâhin (`en_guvenilir_kahin`, ETX)
yalnız birincil hücrede koşulur (K-275): betimleyici referanstır, hiçbir
teste girmez.

🔒 SAKLAMA BİÇİMİ — koşu başına bir dosya, `<dizin>/<hücre>/<kol>/
<tohum>.json.gz`: gzip'li TEK bir JSON nesnesi `{"kosum": …, "satir": …}`.
`satir` simülatörün TAM sonuç satırıdır (`sim2/kosum/sonuc.py`, ham bölümü
dâhil); `kosum` koşumun kaydıdır (hücre, kol, tohum, mod, dünya, onay
çerçevesinin süresi, kod özetleri, duvar süresi, boyut). Yazım atomiktir
(geçici dosya, fsync, yeniden adlandırma): dosya ya tamdır ya yoktur, yarım
satır olmaz; biten koşu dosyanın varlığından bilinir. Hata veren koşu
`<tohum>.hata.json` bırakır ve kendiliğinden yeniden koşulmaz (§7:
geçersiz koşu yeniden koşulmaz, sebebi aranır). Dizin kökündeki
`kosum.json` dizinin modunu ve dünyasını taşır; başka modla yazılamaz.

🔒 EŞLİ FARKLAR KESİRLE (10 Aralık 2026) — birincil ölçünün bütün
testlerinde (H2.x, mekanizma kapısı, dayanıklılık, fark-içinde-fark, H1.1)
tohum başına fark teslim ve doğum sayılarından kesirle üretilir ve bir kez
ondalığa çevrilir (`analiz/hucre.py::acik_oran_kesri`; fark-içinde-farkta
DD-08'den beri): matematikte eşit farklar ve tam sıfırlar Wilcoxon'a aynı
değer olarak gider. Ortalama fark, GA ve güç aynı işlevlerle hesaplanır.

🔒 DURDURMA KURALI (§7, K-270) — `denetim` hipotezlerin hiçbir ölçüsünü
okumaz ya da basmaz: yalnız hata, korunum ve kimlik (parçalar arasında
yapılabilen tek denetim). `analiz` ana deney tohumlarıyla ancak 40 tohumun
tamamı ve planın bütün koşuları (bitmiş ya da hata kaydı bırakmış) varken
çalışır: ara analiz yapılmaz. Geliştirme tohumlarıyla (duman) eksik planla
da çalışır ve raporun başına DUMAN yazar.

🔒 ÖN-KAYDIN AYRINTI VERMEDİĞİ DÖRT YER (`v2/06` §0.4.7, K-276; mühürden
ve ana deneyden önce yazıldı) — gerçeklemesi burada:
  1. Mekanizma kapısının "anlamlı düşer"i: p < α ve ort(tam − kapalı) > 0;
     büyüklük eşiği yok (`analiz/hucre.py::mekanizma_kapisi`).
  2. Dayanıklılık hücresinin ikincil testi: H2.x'in hesabı aynen (eşleştirilmiş
     Wilcoxon, Holm üç rakiplik ailede) ve sayısal koşulu (δ), kapı sorulmaz.
  3. "Ulaşılan güç" (§0.4.2'nin "ayırt edilemedi" satırı): §0.4.3'ün yöntemi
     (B örneklem, ret p < α/m), gürültü karşılaştırmanın KENDİ eşli
     farklarının merkezlenmişi; güç δ'da ve 0,05'te — fark-içinde-farkta
     ve H1.1'de δ_DiD'de. Gözlenen farkta güç hesaplanmaz.
  4. Gecikmenin kesişim oranı (§3): ortak teslim / iki kolun teslimlerinin
     birleşimi, tohum başına.
"""

from __future__ import annotations

import argparse
import array
import gzip
import json
import math
import os
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterable, Sequence

KOK = Path(__file__).resolve().parent.parent
if str(KOK) not in sys.path:
    sys.path.insert(0, str(KOK))

from analiz.hucre import (acik_oran_kesri, aile1_tablosu,  # noqa: E402
                          aile2_tablosu, fark_icinde_fark_tablosu,
                          kayip_dagilimi, mekanizma_kapisi)
from analiz.istatistik import (ALFA, AnalizHatasi, dogrula,  # noqa: E402
                               guc_egrisi, ortalama_fark_ga,
                               wilcoxon_eslestirilmis, yon_hukmu)
from analiz.satir import (BIRINCIL_SINIF,  # noqa: E402
                          GECIKME_TAVANI_DUYARLILIK_S, GECIKME_TAVANI_S,
                          TEMAS_ESIGI_DUYARLILIK_S, TEMAS_ESIGI_S, alan,
                          donem_pdr, eslestir, gecerli_suz, ham_denetimi,
                          kontrol_paylari, temas_kaybi, yuzdelik)

__all__ = ["Hucre", "Kol", "HUCRELER", "KOLLAR", "PLAN", "OZGUN", "KAPI_KOLU",
           "RAKIPLER", "KAHIN", "ANA_DENEY_TOHUMLARI", "DELTA", "DELTA_DID",
           "DELTA_HEDEF", "MODLAR", "tohumlari_oku", "kosu_yolu", "hata_yolu",
           "gz_yaz", "json_yaz", "kayit_oku", "tohum_turu",
           "varsayilan_dizin", "dizin_kimligi", "durum",
           "envanter", "secim", "turet", "SORUN_TURLERI", "denetim",
           "analiz_et", "rapor_metni", "MUAFIYET"]


# ============================================================== PLAN
@dataclass(frozen=True)
class Hucre:
    ad: str
    senaryo: str                                  # `Konfig.senaryo`
    konfig_farki: tuple[tuple[str, object], ...]  # Konfig alanları
    cizelge_s: tuple[float, float] | None         # beklenen; ikizde None
    tanim: str


# 🔒 Hücreler (`v2/06` §0.4.4–§0.4.5; ölçüm aracının hücreleri, büyük
# geliştirme ölçümünün `kosu.sh`'ı): birincil `formasyon-surekli` +
# `derin_sizma`, çizelgesi dünyanın 15/15'i (DÜNYA TANIMI, değiştirilmez,
# yalnız denetlenir) · ikiz karıştırıcısız (`formasyon-yok`), açık dönemleri
# birincilin hayalet çizelgesi (DD-08) · dayanıklılık birincilin aynısı,
# 10 s açık · 20 s sessiz (ortalama güç korunur; denetim D-08).
HUCRELER: dict[str, Hucre] = {
    "birincil": Hucre(
        "birincil", "formasyon-surekli", (("tehdit_senaryosu", "derin_sizma"),),
        (15.0, 15.0), "formasyon · yere toplama · derin sızma · sürekli; "
        "15 s açık · 15 s sessiz (§0.4.4)"),
    "ikiz": Hucre(
        "ikiz", "formasyon-yok", (), None,
        "karıştırıcısız ikiz; açık dönemler birincilin hayalet çizelgesi "
        "(§0.4.5)"),
    "dayaniklilik": Hucre(
        "dayaniklilik", "formasyon-surekli",
        (("tehdit_senaryosu", "derin_sizma"), ("tehdit_acik_s", 10.0),
         ("tehdit_sessiz_s", 20.0)),
        (10.0, 20.0), "birincilin aynısı, 10 s açık · 20 s sessiz "
        "(§0.4.5, denetim D-08)"),
}


@dataclass(frozen=True)
class Kol:
    ad: str          # protokol fabrikasının adı (`kalibrasyon/aodv_uygunluk.py`)
    etiket: str
    rol: str         # "rakip" · "ozgun" · "kapi" · "kahin"


KOLLAR: dict[str, Kol] = {k.ad: k for k in (
    Kol("aodv", "AODV-k", "rakip"),
    Kol("olsrv2", "OLSRv2-b", "rakip"),
    Kol("babel", "Babel-a", "rakip"),
    Kol("desparete6", "DESPARETE 6", "ozgun"),
    Kol("desparete6_katmansiz", "DESPARETE 6, karıştırma katmanı kapalı",
        "kapi"),
    Kol("en_guvenilir_kahin", "kâhin (ETX)", "kahin"),
)}
OZGUN = "desparete6"
KAPI_KOLU = "desparete6_katmansiz"
RAKIPLER: tuple[str, ...] = ("aodv", "olsrv2", "babel")
KAHIN = "en_guvenilir_kahin"
# Kâhin yalnız birincilde (K-275); kapı kolu yalnız birincilde (K-267).
PLAN: dict[str, tuple[str, ...]] = {
    "birincil": (*RAKIPLER, OZGUN, KAPI_KOLU, KAHIN),
    "ikiz": (*RAKIPLER, OZGUN),
    "dayaniklilik": (*RAKIPLER, OZGUN),
}
# `v2/06` §2: ana deney tohumları (10 Eylül); mühürden önce koşulmaz.
ANA_DENEY_TOHUMLARI = range(2000, 2040)

# 🔒 Eşikler — ölçülmüş, ön-kayıtlı; burada yeniden hesaplanmaz:
#   δ     = 0,0326 (§0.4.2'nin formülü, taban protokoller, 1100–1119; K-261)
#   δ_DiD = 0,0461 = √2 · δ (§0.4.5; K-261) — fark-içinde-fark ve H1.1
#   0,05  tasarım hedefi: hükme girmez, farkın yanında betimleyici (K-264,
#         K-266)
DELTA = 0.0326
DELTA_DID = 0.0461
DELTA_HEDEF = 0.05

# Koşumun modları: `standart` ana deneyin penceresi; `kisa` ve `test`
# yalnız geliştirme tohumlarıyla hattın denemesi (koşum betiğinde tanımlı).
MODLAR: tuple[str, ...] = ("standart", "kisa", "test")

_TAVANLAR = tuple(sorted((GECIKME_TAVANI_S, *GECIKME_TAVANI_DUYARLILIK_S)))
_TEMAS_ESIKLERI = tuple(sorted((TEMAS_ESIGI_S, *TEMAS_ESIGI_DUYARLILIK_S)))
_HAM_DIZILERI = {"dogum_s": "d", "teslim_dogum_s": "d",
                 "teslim_gecikmeleri_s": "d", "dogum_akis_kimlikleri": "q",
                 "teslim_akis_kimlikleri": "q", "teslim_kimlikleri": "q"}


def tohumlari_oku(metin: str) -> list[int]:
    """`1003,1004` · `2000-2039` · ikisi birlikte; sıralı, tekrarsız."""
    cikti: set[int] = set()
    for parca in filter(None, (p.strip() for p in metin.split(","))):
        alt, tire, ust = parca.partition("-")
        if tire:
            a, b = int(alt), int(ust)
            dogrula(a <= b, f"tohum aralığı ters: {parca!r}")
            cikti.update(range(a, b + 1))
        else:
            cikti.add(int(parca))
    dogrula(bool(cikti), "tohum listesi boş")
    return sorted(cikti)


def _ana_deney_tohumu_mu(tohum: int) -> bool:
    return tohum in ANA_DENEY_TOHUMLARI


def secim(hucreler: Iterable[str] | None = None,
          kollar: Iterable[str] | None = None) -> list[tuple[str, str]]:
    """Planın (hücre, kol) kesiti, planın sırasıyla. Planda olmayan bir
    (hücre, kol) çifti seçilemez — plan ön-kayıtlıdır."""
    h = list(HUCRELER) if hucreler is None else list(hucreler)
    k = list(KOLLAR) if kollar is None else list(kollar)
    for ad in h:
        dogrula(ad in HUCRELER, f"bilinmeyen hücre: {ad!r} — {list(HUCRELER)}")
    for ad in k:
        dogrula(ad in KOLLAR, f"bilinmeyen kol: {ad!r} — {list(KOLLAR)}")
    return [(hc, kl) for hc in HUCRELER if hc in h
            for kl in PLAN[hc] if kl in k]


# ============================================================ SAKLAMA
def kosu_yolu(dizin: str | Path, hucre: str, kol: str, tohum: int) -> Path:
    return Path(dizin) / hucre / kol / f"{tohum}.json.gz"


def hata_yolu(dizin: str | Path, hucre: str, kol: str, tohum: int) -> Path:
    return Path(dizin) / hucre / kol / f"{tohum}.hata.json"


def _atomik_yaz(yol: Path, veri: bytes) -> None:
    """Geçici dosyaya yaz, diske indir, yerine koy: dosya ya tam ya yok."""
    yol.parent.mkdir(parents=True, exist_ok=True)
    gecici = yol.with_name(yol.name + ".yazim")
    with open(gecici, "wb") as f:
        f.write(veri)
        f.flush()
        os.fsync(f.fileno())
    os.replace(gecici, yol)


def gz_yaz(yol: str | Path, metin: str) -> int:
    """JSON metnini gzip'leyip atomik yazar; sıkıştırılmış boyutu döner."""
    veri = gzip.compress(metin.encode("utf-8"), compresslevel=6, mtime=0)
    _atomik_yaz(Path(yol), veri)
    return len(veri)


def json_yaz(yol: str | Path, nesne: object) -> None:
    _atomik_yaz(Path(yol), json.dumps(nesne, ensure_ascii=False,
                                      indent=1).encode("utf-8"))


def kayit_oku(yol: str | Path, ince: bool = True) -> dict:
    """Bir koşunun satırı; koşumun kaydı `satir["kosum"]`da.

    `ince`: analizde kullanılmayan `teshis` ve `ortam` bölümleri atılır, ham
    listeler `array`e çevrilir (sayı başına 8 bayt) — planın 560 satırı
    bellekte yaklaşık 0,35 GB tutar (hesap); listeyle birkaç katı. Değerler birebir aynıdır
    (JSON'un ondalığı çifte duyarlıklı sayıya tam döner)."""
    with gzip.open(yol, "rt", encoding="utf-8") as f:
        kayit = json.load(f)
    dogrula(set(kayit) == {"kosum", "satir"},
            f"{yol}: kayıt biçimi tanınmadı ({sorted(kayit)})")
    satir = kayit["satir"]
    satir["kosum"] = kayit["kosum"]
    if ince:
        satir.pop("teshis", None)
        satir.pop("ortam", None)
        ham = satir.get("ham") or {}
        for ad, tip in _HAM_DIZILERI.items():
            if isinstance(ham.get(ad), list):
                ham[ad] = array.array(tip, ham[ad])
    return satir


def tohum_turu(tohumlar: Sequence[int]) -> str:
    """"ana_deney" (hepsi 2000–2039) · "gelistirme" (hiçbiri). İkisi bir
    seçimde karışamaz: geliştirme satırı ana deneyin dizinine girmesin."""
    ana = sum(1 for t in tohumlar if _ana_deney_tohumu_mu(t))
    dogrula(ana in (0, len(tohumlar)),
            "ana deney tohumları geliştirme tohumlarıyla aynı seçimde "
            "olamaz — ayrı komutla ve ayrı dizine")
    return "ana_deney" if ana else "gelistirme"


def varsayilan_dizin(mod: str, tohumlar: Sequence[int]) -> Path:
    """Varsayılan dizin: ana deney `ciktilar2/ana_deney/`; geliştirme
    tohumları standart modda `ciktilar2/ana_deney_gelistirme/`; kısa ve test
    modu `ciktilar2/ana_deney_<mod>/`. Hepsi koşulan kodun kökünde."""
    dogrula(mod in MODLAR, f"bilinmeyen mod: {mod!r}")
    if mod != "standart":
        return KOK / "ciktilar2" / f"ana_deney_{mod}"
    return KOK / "ciktilar2" / ("ana_deney" if tohum_turu(tohumlar)
                                == "ana_deney" else "ana_deney_gelistirme")


def dizin_kimligi(dizin: str | Path, mod: str, dunya: str, tur: str,
                  yaz: bool = True) -> dict:
    """Dizinin modu, dünyası ve tohum türü (`kosum.json`). Başka modla,
    dünyayla ya da tohum türüyle yazılmış dizine yazılmaz: iki tür satır
    (ör. ana deney ve geliştirme) tek dizinde karışmaz."""
    dogrula(mod in MODLAR, f"bilinmeyen mod: {mod!r}")
    dogrula(tur in ("ana_deney", "gelistirme"), f"bilinmeyen tohum türü: {tur!r}")
    yol = Path(dizin) / "kosum.json"
    beklenen = {"mod": mod, "dunya": dunya, "tohum_turu": tur}
    if yol.exists():
        kayitli = json.loads(yol.read_text(encoding="utf-8"))
        dogrula(kayitli == beklenen,
                f"{yol}: dizin {kayitli} için kurulmuş, istenen {beklenen} — "
                f"başka bir dizin ver")
        return kayitli
    if yaz:
        json_yaz(yol, beklenen)
    return beklenen


def durum(dizin: str | Path, hucre: str, kol: str, tohum: int) -> str:
    """"bitti" (satır var) · "hata" (hata kaydı var) · "bekliyor"."""
    if kosu_yolu(dizin, hucre, kol, tohum).exists():
        return "bitti"
    if hata_yolu(dizin, hucre, kol, tohum).exists():
        return "hata"
    return "bekliyor"


def envanter(dizin: str | Path, tohumlar: Sequence[int],
             hucreler: Iterable[str] | None = None,
             kollar: Iterable[str] | None = None
             ) -> list[tuple[str, str, int, str]]:
    """Planın seçilen kesiti: `(hücre, kol, tohum, durum)`."""
    return [(h, k, t, durum(dizin, h, k, t))
            for h, k in secim(hucreler, kollar) for t in tohumlar]


# ========================================================== TÜRETİLEN
def _hayalet(hucre: str) -> tuple[float, float] | None:
    """İkizde açık dönemler birincilin çizelgesidir (§0.4.5, DD-08);
    çizelgeli hücrede satırın kendi çizelgesi (`None`)."""
    return HUCRELER["birincil"].cizelge_s if hucre == "ikiz" else None


def turet(satir: dict, hucre: str) -> dict:
    """Analizin satır başına değerleri — `satir["turetilen"]`. Hepsi
    `analiz/satir.py`nin işlevleriyle, satırın `ham`ından.

      pdr_acik            birincil ölçü (telemetri; K-257)
      pdr_sessiz          sessiz dönemler (telemetri), betimleyici
      pdr_acik_butun      bütün trafik — ön-kayıtlı ikincil (K-257)
      pdr_acik_komut      komutlar — betimleyici (K-257)
      pdr_acik_tavan_<T>  gecikme tavanlı, telemetri (K-242, K-246)
      temas_<T>_*         temas kaybı (K-272)
      kontrol_*           kontrol yükü payları (K-269); beacon gönderen
                          kolda (kâhin) tanımsız
      gecikme_tel         penceredeki telemetri teslimleri: (kimlik, gecikme)
    """
    c = _hayalet(hucre)
    t: dict = {
        "pdr_acik": donem_pdr(satir, True, c, sinif=BIRINCIL_SINIF),
        "pdr_sessiz": donem_pdr(satir, False, c, sinif=BIRINCIL_SINIF),
        "pdr_acik_butun": donem_pdr(satir, True, c),
        "pdr_acik_komut": donem_pdr(satir, True, c, sinif="komut"),
    }
    for tavan in _TAVANLAR:
        t[f"pdr_acik_tavan_{tavan:g}"] = donem_pdr(satir, True, c, tavan_s=tavan,
                                                   sinif=BIRINCIL_SINIF)
    for esik in _TEMAS_ESIKLERI:
        tk = temas_kaybi(satir, esik)
        t[f"temas_{esik:g}_iha_basina_s"] = tk["iha_basina_s"]
        t[f"temas_{esik:g}_kayip_yasayan"] = tk["kayip_yasayan"]
        t[f"temas_{esik:g}_olay"] = tk["olay"]
    m = satir["metrikler"]
    if m.get("beacon_gonderilen"):
        t.update(kontrol_protokol=None, kontrol_onay=None, kontrol_toplam=None)
    else:
        k = kontrol_paylari(m, alan(satir, "kosum.onay_sure_s"))
        t.update(kontrol_protokol=k["protokol"], kontrol_onay=k["onay"],
                 kontrol_toplam=k["toplam"])
    bas, bitis = alan(satir, "kapsam.olcum_penceresi_s")
    ham = satir["ham"]
    tel = set(ham["akis_siniflari"][BIRINCIL_SINIF])
    secili = [(k, g) for k, a, d, g in zip(
        ham["teslim_kimlikleri"], ham["teslim_akis_kimlikleri"],
        ham["teslim_dogum_s"], ham["teslim_gecikmeleri_s"])
        if a in tel and bas <= d < bitis]
    t["gecikme_tel"] = (array.array("q", (k for k, _ in secili)),
                        array.array("d", (g for _, g in secili)))
    satir["turetilen"] = t
    return t


# ============================================================ DENETİM
def _kisa(h: object) -> str:
    return "—" if h is None else str(h)[:12]


# Sorunların türleri: "hata" ve "gecersiz" koşunun kendisidir (§7: yeniden
# koşulmaz, tohum eşleriyle dışlanır, sebebi aranır); "butunluk" verinin
# kendisidir (kimlik, plan, ham denetimi) — analiz onunla yapılmaz; "uyari"
# bilgi içindir, denetimi ve analizi durdurmaz.
SORUN_TURLERI: tuple[str, ...] = ("hata", "gecersiz", "butunluk", "uyari")

# 🔒 KOD ÖZETİ KAPISI (`v2/06` §8 koşul 3–4): ön-kayıt simülatörün ve
# protokollerin kodunun tek olmasını ister — bütünlük kapısı `arac_hash`
# (simülatör) ve kol başına `protokol_hash`tır. Ölçüm aletlerinin
# (`kalibrasyon/`) ve analizin kodunun özeti bilgi olarak yazılır; tek
# değilse uyarı verir, durdurmaz. Dünyanın ve pencerenin kimliği (mod, dünya,
# ölçüm penceresi, açılma anı, hücre başına kurulum, tohum başına paket
# evreni) ve hücre/kol/tohum/çizelge denetimleri bütünlük kapısıdır.
_TEKIL_BUTUNLUK = ("arac_hash", "mod", "dunya", "olcum_penceresi_s",
                   "karistirici_baslangic_s")
_TEKIL_BILGI = ("kalibrasyon_hash", "analiz_hash")


def denetim(dizin: str | Path, tohumlar: Sequence[int],
            hucreler: Iterable[str] | None = None,
            kollar: Iterable[str] | None = None
            ) -> tuple[list[str], list[tuple[str, str]]]:
    """Parçalar arasındaki geçerlik denetimi (§7, K-270): hata, korunum,
    kimlik. Hipotezlerin hiçbir ölçüsü okunmaz ve basılmaz.

    Döner: `(rapor satırları, sorunlar)`; sorun `(tür, metin)`, tür
    `SORUN_TURLERI`nden. Bütünlük sorunu: kaydın yeriyle kimliğinin
    ayrışması, planın hücre tanımından sapma (senaryo, Konfig farkı,
    çizelge), ham denetiminin tutmaması, tek olması gereken bir özetin
    (simülatör kodu, kol başına protokol kodu, mod, dünya, ölçüm penceresi,
    açılma anı, hücre başına kurulum, tohum başına paket evreni) birden çok
    değer taşıması, ana deney tohumunun standart dışı modla koşulması.
    Uyarı: ölçüm aletlerinin ya da analizin kod özetinin tek olmaması
    (`_TEKIL_BILGI`; bilgi, durdurmaz)."""
    env = envanter(dizin, tohumlar, hucreler, kollar)
    satirlar: list[str] = []
    sorunlar: list[tuple[str, str]] = []
    kimlik_dizin = Path(dizin) / "kosum.json"
    satirlar.append("# Ana deney koşumunun geçerlik denetimi")
    satirlar.append("")
    satirlar.append(f"- dizin: `{Path(dizin)}`")
    if kimlik_dizin.exists():
        satirlar.append("- dizinin kimliği: " + json.dumps(json.loads(
            kimlik_dizin.read_text(encoding="utf-8")), ensure_ascii=False))
    satirlar.append(f"- tohumlar: {_tohum_metni(tohumlar)}")
    satirlar.append(f"- seçilen koşu: {len(env)} · bitti "
                    f"{sum(1 for e in env if e[3] == 'bitti')} · hata "
                    f"{sum(1 for e in env if e[3] == 'hata')} · bekliyor "
                    f"{sum(1 for e in env if e[3] == 'bekliyor')}")
    satirlar.append("- Bu denetim hipotezlerin hiçbir ölçüsünü okumaz "
                    "(`v2/06` §7, K-270).")
    satirlar.append("")

    tekil: dict[str, set] = {a: set() for a in (*_TEKIL_BUTUNLUK,
                                               *_TEKIL_BILGI)}
    protokol: dict[str, set] = {}
    kurulum: dict[str, set] = {}
    evren: dict[int, set] = {}
    ozet: dict[tuple[str, str], dict] = {}
    ana_standart_disi = False
    for h, k, t, d in env:
        o = ozet.setdefault((h, k), {"bitti": 0, "hata": [], "bekliyor": [],
                                     "gecersiz": [], "sure": [], "gz": [],
                                     "satir": [], "kuyrukta": []})
        if d == "bekliyor":
            o["bekliyor"].append(t)
            continue
        if d == "hata":
            kayit = json.loads(hata_yolu(dizin, h, k, t).read_text(
                encoding="utf-8"))
            o["hata"].append(t)
            sorunlar.append(("hata", f"{h}/{k}/{t}: hata kaydı — "
                                     f"{str(kayit.get('hata'))[:160]}"))
            continue
        o["bitti"] += 1
        yol = kosu_yolu(dizin, h, k, t)
        s = kayit_oku(yol)
        ks = s["kosum"]
        yer = (ks.get("hucre"), ks.get("kol"), ks.get("tohum"),
               alan(s, "kimlik.protokol"), alan(s, "kimlik.tohum"))
        if yer != (h, k, t, k, t):
            sorunlar.append(("butunluk", f"{h}/{k}/{t}: kaydın kimliği "
                                         f"yeriyle ayrışıyor {yer}"))
        hc = HUCRELER[h]
        konfig = s["konfig"]
        # Test dünyası hareketliliği durağana çevirir (koşum betiği).
        if konfig.get("senaryo") != hc.senaryo and ks.get("mod") != "test":
            sorunlar.append(("butunluk", f"{h}/{k}/{t}: senaryo "
                             f"{konfig.get('senaryo')!r}, plan {hc.senaryo!r}"))
        for ad, deger in hc.konfig_farki:
            if konfig.get(ad) != deger:
                sorunlar.append(("butunluk", f"{h}/{k}/{t}: {ad} = "
                                 f"{konfig.get(ad)!r}, plan {deger!r}"))
        cizelge = s["metrikler"].get("evre_cizelge_s")
        cizelge = None if cizelge is None else tuple(cizelge)
        if cizelge != hc.cizelge_s:
            sorunlar.append(("butunluk", f"{h}/{k}/{t}: çizelge {cizelge}, "
                                         f"plan {hc.cizelge_s}"))
        if not alan(s, "korunum.gecerli"):
            sebep = gecerli_suz([s])[1][0]["sebep"]
            o["gecersiz"].append((t, sebep))
            sorunlar.append(("gecersiz", f"{h}/{k}/{t}: geçersiz satır — "
                                         f"{sebep}"))
        tutmayan = [ad for ad, (_, _, tut) in ham_denetimi(s).items()
                    if not tut]
        if tutmayan:
            sorunlar.append(("butunluk", f"{h}/{k}/{t}: ham denetimi "
                                         f"tutmuyor — {tutmayan}"))
        if _ana_deney_tohumu_mu(t) and ks.get("mod") != "standart":
            ana_standart_disi = True
        for ad, deger in (("arac_hash", alan(s, "kimlik.arac_hash")),
                          ("kalibrasyon_hash", ks.get("kalibrasyon_hash")),
                          ("analiz_hash", ks.get("analiz_hash")),
                          ("mod", ks.get("mod")), ("dunya", ks.get("dunya")),
                          ("olcum_penceresi_s",
                           tuple(alan(s, "kapsam.olcum_penceresi_s"))),
                          ("karistirici_baslangic_s",
                           konfig.get("karistirici_baslangic_s"))):
            tekil[ad].add(deger)
        protokol.setdefault(k, set()).add(alan(s, "kimlik.protokol_hash"))
        kurulum.setdefault(h, set()).add(alan(s, "kimlik.kurulum_hash"))
        evren.setdefault(t, set()).add(alan(s, "kimlik.evren_hash"))
        o["sure"].append(float(ks.get("sure_s") or 0.0))
        o["gz"].append(yol.stat().st_size)
        o["satir"].append(int(ks.get("satir_bayt") or 0))
        o["kuyrukta"].append(int(alan(s, "korunum.kuyrukta")))
        del s

    satirlar.append("## Kapsam ve geçerlik")
    satirlar.append("")
    satirlar.append("| hücre | kol | bitti | hata | bekliyor | geçersiz | "
                    "süre ort. / en çok (sa) | dosya ort. (MB) | "
                    "satır ort. (MB) | koşu sonu kuyrukta, en çok |")
    satirlar.append("|---|---|---|---|---|---|---|---|---|---|")
    for (h, k), o in ozet.items():
        sure = (f"{sum(o['sure']) / len(o['sure']) / 3600:.2f} / "
                f"{max(o['sure']) / 3600:.2f}") if o["sure"] else "—"
        gz = f"{sum(o['gz']) / len(o['gz']) / 1e6:.3f}" if o["gz"] else "—"
        sb = (f"{sum(o['satir']) / len(o['satir']) / 1e6:.3f}"
              if o["satir"] else "—")
        if o["kuyrukta"]:
            en = max(o["kuyrukta"])
            kuy = f"{en}" + (" (dikkat: ≥ 50)" if en >= 50 else "")
        else:
            kuy = "—"
        gecersiz = ", ".join(f"{t} {s}" for t, s in o["gecersiz"]) or "0"
        satirlar.append(
            f"| {h} | {k} | {o['bitti']} | {_tohum_metni(o['hata']) or 0} | "
            f"{len(o['bekliyor'])} | {gecersiz} | {sure} | {gz} | {sb} | "
            f"{kuy} |")
    satirlar.append("")

    satirlar.append("## Kimlik özetleri (her biri tek olmalı)")
    satirlar.append("")
    for ad, degerler in tekil.items():
        bilgi = ad in _TEKIL_BILGI
        satirlar.append(f"- {ad}: {len(degerler)} değer "
                        f"({', '.join(sorted(_kisa(v) for v in degerler))})"
                        + (" — bilgi, kapı değil" if bilgi else ""))
        if len(degerler) > 1:
            sorunlar.append(("uyari" if bilgi else "butunluk",
                             f"{ad} tek değil: {sorted(map(str, degerler))}"))
    for k, degerler in protokol.items():
        satirlar.append(f"- protokol_hash, {k}: {len(degerler)} değer")
        if len(degerler) > 1:
            sorunlar.append(("butunluk", f"{k}: protokol kodu satırlar "
                                         f"arasında farklı"))
    for h, degerler in kurulum.items():
        satirlar.append(f"- kurulum_hash, {h}: {len(degerler)} değer")
        if len(degerler) > 1:
            sorunlar.append(("butunluk", f"{h}: kurulum satırlar arasında "
                                         f"farklı"))
    farkli = sorted(t for t, e in evren.items() if len(e) > 1)
    satirlar.append(f"- paket evreni (tohum başına, bütün hücre ve kollarda): "
                    f"{len(evren)} tohum, farklı olan {len(farkli)}")
    if farkli:
        sorunlar.append(("butunluk", f"paket evreni tohum içinde farklı: "
                                     f"{farkli}"))
    if ana_standart_disi:
        sorunlar.append(("butunluk", "ana deney tohumu standart dışı modla "
                                     "koşulmuş"))
    satirlar.append("")
    satirlar.append("## Sonuç")
    satirlar.append("")
    if any(t != "uyari" for t, _ in sorunlar):
        for tur in SORUN_TURLERI:
            n = sum(1 for t, _ in sorunlar if t == tur)
            if n:
                satirlar.append(f"- {tur}: {n}")
        satirlar.append("")
        satirlar.extend(f"- [{t}] {m}" for t, m in sorunlar)
    else:
        satirlar.append("Sorun yok: hata kaydı yok, bütün satırlar geçerli, "
                        "ham denetimi tutuyor, kimlik özetleri tek.")
        satirlar.extend(f"- [{t}] {m}" for t, m in sorunlar)
    return satirlar, sorunlar


def _tohum_metni(tohumlar: Sequence[int]) -> str:
    """`2000–2039` gibi ardışık aralıkları kısaltır."""
    ts = sorted(set(tohumlar))
    if not ts:
        return ""
    parca, bas, onceki = [], ts[0], ts[0]
    for t in ts[1:] + [None]:
        if t is not None and t == onceki + 1:
            onceki = t
            continue
        parca.append(f"{bas}" if bas == onceki else f"{bas}–{onceki}")
        if t is not None:
            bas = onceki = t
    return ", ".join(parca)


# ============================================================= ANALİZ
def _tek(satirlar: Sequence[dict], deger: Callable[[dict], object]) -> dict:
    """Bir kolun geçerli satırlarında bir değerin ortalaması ve %95 GA'sı
    (tohum birimdir; ortalamanın bootstrap'ı, K-268). Tanımsız (`None`)
    değer sayılır ve yazılır, ortalamaya girmez."""
    gecerli = gecerli_suz(satirlar)[0]
    v = [deger(s) for s in gecerli]
    tanimli = [float(x) for x in v if x is not None]
    if not tanimli:
        return {"n": 0, "tanimsiz": len(v), "ort": None, "ga": None}
    ort, alt, ust = ortalama_fark_ga(tanimli, [0.0] * len(tanimli))
    return {"n": len(tanimli), "tanimsiz": len(v) - len(tanimli),
            "ort": ort, "ga": [alt, ust]}


def _esli(a: Sequence[dict], b: Sequence[dict], deger: Callable[[dict], object]
          ) -> dict:
    """İki kolun tohum başına farkı `a − b`: ortalama, %95 GA, eşleştirilmiş
    Wilcoxon'un düzeltmesiz p'si (betimleyici). Kimlik denetimi birincil
    ölçüyle `eslestir`den; bir kolda tanımsız olan tohum sayılır, girmez."""
    ga, gb = gecerli_suz(a)[0], gecerli_suz(b)[0]
    tohum, _, _, dusen = eslestir(ga, gb, "turetilen.pdr_acik")
    ia = {alan(s, "kimlik.tohum"): s for s in ga}
    ib = {alan(s, "kimlik.tohum"): s for s in gb}
    x, y, tanimsiz = [], [], []
    for t in tohum:
        va, vb = deger(ia[t]), deger(ib[t])
        if va is None or vb is None:
            tanimsiz.append(t)
            continue
        x.append(float(va))
        y.append(float(vb))
    if not x:
        return {"n": 0, "tanimsiz": tanimsiz, "esi_dusen": dusen, "ort": None,
                "ga": None, "p": None, "yontem": None}
    w = wilcoxon_eslestirilmis(x, y)
    ort, alt, ust = ortalama_fark_ga(x, y)
    return {"n": len(x), "tanimsiz": tanimsiz, "esi_dusen": dusen, "ort": ort,
            "ga": [alt, ust], "p": w.p, "yontem": w.yontem}


def _guc(farklar: Sequence[float], m: int, etkiler: Sequence[float],
         b: int) -> dict | None:
    """Ulaşılan güç: §0.4.3'ün yöntemi (her Δ için `b` örneklem, gürültüden
    yerine koyarak n fark + Δ, çift yönlü Wilcoxon, ret p < α/m); gürültü
    karşılaştırmanın kendi eşli farklarının merkezlenmişi. İki farktan azsa
    ya da farkların hepsi aynıysa tanımsız."""
    if b <= 0 or len(farklar) < 2:
        return None
    ort = sum(farklar) / len(farklar)
    g = [f - ort for f in farklar]
    if max(abs(x) for x in g) == 0.0:
        return None
    egri = guc_egrisi(g, len(g), list(etkiler), m=m, b=b)
    return {f"{e:g}": egri[float(e)] for e in etkiler}


def _gecikme_esli(a: Sequence[dict], b: Sequence[dict]) -> dict:
    """Gecikme, ORTAK ALT KÜME üzerinden (§3): tohum başına iki kolun da
    teslim ettiği, penceredeki telemetri paketleri; her kolun p50 · p95 · p99'u
    o kümede (`analiz/satir.py::yuzdelik`), fark `a − b`. Kesişim oranı =
    ortak / birleşim, tohum başına (hayatta kalan yanlılığı)."""
    ga, gb = gecerli_suz(a)[0], gecerli_suz(b)[0]
    tohum, _, _, dusen = eslestir(ga, gb, "turetilen.pdr_acik")
    ia = {alan(s, "kimlik.tohum"): s for s in ga}
    ib = {alan(s, "kimlik.tohum"): s for s in gb}
    fark: dict[int, list[float]] = {50: [], 95: [], 99: []}
    kesisim, bos = [], []
    for t in tohum:
        ka, la = ia[t]["turetilen"]["gecikme_tel"]
        kb, lb = ib[t]["turetilen"]["gecikme_tel"]
        sa, sb = dict(zip(ka, la)), dict(zip(kb, lb))
        ortak = sorted(set(sa) & set(sb))
        birlesim = len(set(sa) | set(sb))
        if not ortak:
            bos.append(t)
            continue
        kesisim.append(len(ortak) / birlesim)
        xa, xb = [sa[k] for k in ortak], [sb[k] for k in ortak]
        for p in fark:
            fark[p].append(yuzdelik(xa, p) - yuzdelik(xb, p))
    cikti: dict = {"n": len(kesisim), "ortaksiz": bos, "esi_dusen": dusen,
                   "kesisim_ort": (sum(kesisim) / len(kesisim)
                                   if kesisim else None),
                   "kesisim_en_az": min(kesisim) if kesisim else None}
    for p, d in fark.items():
        if d:
            ort, alt, ust = ortalama_fark_ga(d, [0.0] * len(d))
            cikti[f"p{p}"] = {"ort": ort, "ga": [alt, ust]}
        else:
            cikti[f"p{p}"] = None
    return cikti


def _kendi_gecikme(s: dict, p: int) -> float | None:
    """Kolun KENDİ penceredeki telemetri teslimlerinin yüzdeliği —
    hayatta kalan yanlılığı taşır, yalnız betimleyici."""
    return yuzdelik(list(s["turetilen"]["gecikme_tel"][1]), p)


def _m(ad: str) -> Callable[[dict], object]:
    return lambda s: s["metrikler"].get(ad)


def _t(ad: str) -> Callable[[dict], object]:
    return lambda s: s["turetilen"].get(ad)


# Hücre başına kol betimleyicileri (`v2/06` §3; evre `08`).
_BETIMLEYICILER: tuple[tuple[str, Callable[[dict], object]], ...] = (
    ("PDR_açık (telemetri)", _t("pdr_acik")),
    ("PDR_sessiz (telemetri)", _t("pdr_sessiz")),
    ("PDR pencere (bütün trafik)", _m("pdr_pencere")),
    ("PSR (pencere)", _m("psr_pencere")),
    ("NRL, kanal süresi (pencere)", _m("nrl_airtime_pencere")),
    ("şok derinliği", _m("sok_derinligi")),
    ("tespit gecikmesi (s)", _m("tespit_gecikmesi_s")),
    ("kopma, fiziksel (pencere)", _m("kopma_fiziksel_pencere")),
    ("kopma, algılanan (pencere)", _m("kopma_algilanan_pencere")),
    ("COR (pencere)", _m("cor_pencere")),
    ("Δ p50 (s)", _m("rota_kurtarma_delta_p50_s")),
)

# 🔒 KAYITLI MUAFİYET (`v2/08` §08, K-239): kaydın kendisi ölçüm aracındadır
# (`kalibrasyon/evre_metrikleri_kapilari.py::EVRE_YORUMLANAMAZ`, protokol
# kodunun özetine bağlı); `analiz/` onu içe aktarmaz, test ikisini eşler.
# DESPARETE 6, G1-P'nin M4 maddesi (K-256, 1 Aralık 2026): tespit gecikmesi
# "yorumlanamaz"; öteki evre ölçüleri ve `PDR_açık` bu kayıttan etkilenmez.
# Etiket yalnız kayıtlı kolun hücresine basılır.
MUAFIYET: dict[str, dict[str, str]] = {
    OZGUN: {"tespit gecikmesi (s)": "yorumlanamaz — G1-P'nin M4 maddesinde "
                                    "kayıtlı muafiyet (K-256, `v2/08` §08)"},
}


def _yukle(dizin: str | Path, env: Sequence[tuple[str, str, int, str]]
           ) -> dict[tuple[str, str], list[dict]]:
    satirlar: dict[tuple[str, str], list[dict]] = {}
    for h, k, t, d in env:
        liste = satirlar.setdefault((h, k), [])
        if d == "bitti":
            s = kayit_oku(kosu_yolu(dizin, h, k, t))
            turet(s, h)
            liste.append(s)
    return satirlar


def _dislanan(liste: Sequence[dict]) -> list:
    return [(d["tohum"], d["protokol"], d["sebep"]) for d in liste]


def _hata_kayitlari(dizin: str | Path,
                    env: Sequence[tuple[str, str, int, str]]) -> list[dict]:
    """Hata kaydı bırakan koşular — raporda tek tek listelenir."""
    cikti = []
    for h, k, t, d in env:
        if d == "hata":
            kayit = json.loads(hata_yolu(dizin, h, k, t).read_text(
                encoding="utf-8"))
            cikti.append({"hucre": h, "kol": k, "tohum": t,
                          "hata": str(kayit.get("hata"))})
    return cikti


def analiz_et(dizin: str | Path, tohumlar: Sequence[int], b_guc: int = 2000,
              hatalari_kabul: bool = False) -> dict:
    """Ana deneyin bütün ön-kayıtlı testleri ve betimleyicileri — JSON'a
    yazılabilir bir sözlük; raporu `rapor_metni` kurar.

    Ana deney tohumlarıyla plan tam olmalıdır (durdurma kuralı, başlıkta);
    hata kaydı bırakmış koşu varsa analiz ancak `hatalari_kabul` ile yapılır
    (komut satırında `--hatalari-kabul`) ve rapor kayıtları listeler.
    Geliştirme tohumlarıyla (duman) planın bir kesiti de yeter: kolları
    eksik olan bölüm `None` yazılır ve raporda "bu kesitte veri yok" der.
    Bütünlük sorunu (denetim) varsa analiz yapılmaz.

    🔒 DIŞLAMA KARŞILAŞTIRMA BAŞINADIR (§7): geçersiz ya da hata veren bir
    koşunun tohumu yalnız o koşunun girdiği karşılaştırmalardan düşer
    (eşleştirme bozulmasın diye eşiyle birlikte); başka karşılaştırmalar o
    tohumu kullanmaya devam eder. Her karşılaştırmanın `n`'i ve düşen
    tohumları (`esi_dusen`) sonuçta ve raporda yazılır."""
    tohumlar = sorted(set(tohumlar))
    env = envanter(dizin, tohumlar)
    ana = [t for t in tohumlar if _ana_deney_tohumu_mu(t)]
    duman = not ana
    hatalar = _hata_kayitlari(dizin, env)
    if ana:
        dogrula(tohumlar == list(ANA_DENEY_TOHUMLARI),
                "ana deneyin analizi 40 tohumun tamamıyla ve yalnız onlarla "
                "yapılır (§7, K-270)")
        bekleyen = [e for e in env if e[3] == "bekliyor"]
        dogrula(not bekleyen,
                f"planın {len(bekleyen)} koşusu henüz yok — ana deneyin "
                f"analizi plan tamamlanınca yapılır (§7, K-270: ara analiz "
                f"yapılmaz)")
        dogrula(not hatalar or hatalari_kabul,
                f"{len(hatalar)} koşu hata kaydı bıraktı — sebebi aranmadan "
                f"analiz yapılmaz; aranıp kabul edildiyse --hatalari-kabul "
                f"(§7: geçersiz koşu yeniden koşulmaz, tohum eşleriyle "
                f"dışlanır)")
    _, sorunlar = denetim(dizin, tohumlar)
    butunluk = [m for t, m in sorunlar if t == "butunluk"]
    dogrula(not butunluk, "denetim bütünlük sorunu buldu, analiz yapılmaz: "
            + " · ".join(butunluk[:5]))
    S = _yukle(dizin, env)
    dogrula(any(S.values()), "seçilen tohumlarda hiç satır yok")

    def var(h: str, *kollar: str) -> bool:
        return all(S.get((h, k)) for k in kollar)

    tum = [s for v in S.values() for s in v]
    sonuc: dict = {
        "kapsam": {"dizin": str(Path(dizin)), "tohumlar": tohumlar,
                   "duman": duman,
                   "mod": sorted({str(s["kosum"].get("mod")) for s in tum}),
                   "dunya": sorted({str(s["kosum"].get("dunya")) for s in tum}),
                   "arac_hash": sorted({alan(s, "kimlik.arac_hash")
                                        for s in tum}),
                   # Bilgi (kapı değil): ölçüm aletlerinin ve analizin kodu.
                   "kalibrasyon_hash": sorted({str(s["kosum"].get(
                       "kalibrasyon_hash")) for s in tum}),
                   "analiz_hash": sorted({str(s["kosum"].get("analiz_hash"))
                                          for s in tum}),
                   "hatalari_kabul": hatalari_kabul,
                   "uretim_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ",
                                               time.gmtime()),
                   "esikler": {"delta": DELTA, "delta_did": DELTA_DID,
                               "delta_hedef": DELTA_HEDEF, "alfa": ALFA},
                   "b_guc": b_guc},
        "gecerlik": [], "sorunlar": [list(s) for s in sorunlar],
        "hatalar": hatalar,
        "muafiyet": {k: dict(v) for k, v in MUAFIYET.items()}}
    for h, k in secim():
        e = [x for x in env if x[0] == h and x[1] == k]
        sonuc["gecerlik"].append({
            "hucre": h, "kol": k,
            "bitti": sum(1 for x in e if x[3] == "bitti"),
            "hata": [x[2] for x in e if x[3] == "hata"],
            "bekliyor": [x[2] for x in e if x[3] == "bekliyor"],
            "gecersiz": [[d["tohum"], d["sebep"]]
                         for d in gecerli_suz(S[(h, k)])[1]]})
    metrik = "turetilen.pdr_acik"
    B = {k: S[("birincil", k)] for k in PLAN["birincil"]}
    I = {k: S[("ikiz", k)] for k in PLAN["ikiz"]}
    Y = {k: S[("dayaniklilik", k)] for k in PLAN["dayaniklilik"]}
    cizelge = HUCRELER["birincil"].cizelge_s
    rak_b = [r for r in RAKIPLER if B[r]]

    # --- Aile 3: mekanizma kapısı (H2.x'in "üstün"ü için şart) ----------
    kapi = None
    sonuc["aile3"] = None
    if var("birincil", OZGUN, KAPI_KOLU):
        kapi = mekanizma_kapisi(B[OZGUN], B[KAPI_KOLU], metrik,
                                kesir=acik_oran_kesri)
        sonuc["aile3"] = {"n": kapi.n, "ort_fark": kapi.ort_fark,
                          "ga": [kapi.ga_alt, kapi.ga_ust], "p": kapi.p,
                          "yontem": kapi.yontem, "gecti": kapi.gecti,
                          "dislanan": _dislanan(kapi.dislanan),
                          "esi_dusen": list(kapi.esi_dusen)}

    # --- Aile 2: H2.a–c ve fark-içinde-fark ------------------------------
    sonuc["aile2"] = sonuc["fark_icinde_fark"] = None
    if B[OZGUN] and rak_b:
        h2 = aile2_tablosu(B[OZGUN], {r: B[r] for r in rak_b}, metrik, DELTA,
                           bool(kapi and kapi.gecti), kesir=acik_oran_kesri)
        rak_i = [r for r in rak_b if I[r]]
        did = {}
        if I[OZGUN] and rak_i:
            did = {f.rakip: f for f in fark_icinde_fark_tablosu(
                B[OZGUN], {r: B[r] for r in rak_i}, I[OZGUN],
                {r: I[r] for r in rak_i}, cizelge)}
            sonuc["fark_icinde_fark"] = []
            for f in did.values():
                yon = yon_hukmu(f.p_holm, f.ort, DELTA_DID)
                sonuc["fark_icinde_fark"].append({
                    "rakip": f.rakip, "n": f.n, "ort": f.ort,
                    "ga": [f.ga_alt, f.ga_ust], "p": f.p, "p_holm": f.p_holm,
                    "yontem": f.yontem, "anlamli_pozitif": yon == "lehine",
                    "yon": yon,
                    "ulasilan_guc": _guc(f.farklar, len(rak_i), (DELTA_DID,),
                                         b_guc),
                    "esi_dusen": list(f.esi_dusen)})
        sonuc["aile2"] = []
        for s in h2:
            f = did.get(s.rakip)
            did_pozitif = bool(f and yon_hukmu(f.p_holm, f.ort, DELTA_DID)
                               == "lehine")
            iddia = (("karıştırmaya özgü kazanç" if did_pozitif else
                      "karıştırma altında daha yüksek teslim")
                     if s.hukum == "ustun" else None)
            sonuc["aile2"].append({
                "rakip": s.rakip, "n": s.n, "ort_fark": s.ort_fark,
                "ga": [s.ga_alt, s.ga_ust], "p": s.p, "p_holm": s.p_holm,
                "yontem": s.yontem,
                "hukum": s.hukum if kapi is not None else
                f"{s.hukum} (kapı ölçülmedi)",
                "hedefe_gore": {"fark_0_05_ustu": s.ort_fark >= DELTA_HEDEF,
                                "ga_0_05_i_icerir":
                                    s.ga_alt <= DELTA_HEDEF <= s.ga_ust},
                "ulasilan_guc": _guc(s.farklar, len(rak_b),
                                     (DELTA, DELTA_HEDEF), b_guc),
                "iddia_dili": iddia, "dislanan": _dislanan(s.dislanan),
                "esi_dusen": list(s.esi_dusen)})

    # Tablolar H2.a–c'nin sırasıyla (aile tabloları rakipleri adla dizer).
    for bolum in ("aile2", "fark_icinde_fark"):
        if sonuc[bolum] is not None:
            sonuc[bolum].sort(key=lambda s: RAKIPLER.index(s["rakip"]))

    # --- dayanıklılık hücresi: ön-kayıtlı ikincil test ---------------------
    sonuc["dayaniklilik"] = None
    rak_y = [r for r in RAKIPLER if Y[r]]
    if Y[OZGUN] and rak_y:
        sonuc["dayaniklilik"] = [{
            "rakip": s.rakip, "n": s.n, "ort_fark": s.ort_fark,
            "ga": [s.ga_alt, s.ga_ust], "p": s.p, "p_holm": s.p_holm,
            "yontem": s.yontem, "yon": yon_hukmu(s.p_holm, s.ort_fark, DELTA),
            "ulasilan_guc": _guc(s.farklar, len(rak_y), (DELTA, DELTA_HEDEF),
                                 b_guc),
            "dislanan": _dislanan(s.dislanan),
            "esi_dusen": list(s.esi_dusen)}
            for s in sorted(aile2_tablosu(Y[OZGUN], {r: Y[r] for r in rak_y},
                                          metrik, DELTA, False,
                                          kesir=acik_oran_kesri),
                            key=lambda s: RAKIPLER.index(s.rakip))]

    # --- Aile 1: H1.1 ----------------------------------------------------
    sonuc["aile1"] = None
    if var("birincil", *RAKIPLER) and var("ikiz", *RAKIPLER):
        a1 = aile1_tablosu({r: B[r] for r in RAKIPLER},
                           {r: I[r] for r in RAKIPLER}, DELTA_DID,
                           cizelge=cizelge)
        sonuc["aile1"] = {"karsilastirma": [{
            "a": x.a, "b": x.b, "n": x.n, "ort": x.ort,
            "ga": [x.ga_alt, x.ga_ust], "p": x.p, "p_holm": x.p_holm,
            "yontem": x.yontem, "hukum": x.hukum,
            "ulasilan_guc": (_guc(x.farklar, 2, (DELTA_DID,), b_guc)
                             if x.hukum is not None else None),
            "esi_dusen": list(x.esi_dusen)} for x in a1], "kayip": {}}
        for r in RAKIPLER:
            _, kayip, dusen = kayip_dagilimi(B[r], I[r], cizelge)
            ort, alt, ust = ortalama_fark_ga(kayip, [0.0] * len(kayip))
            sonuc["aile1"]["kayip"][r] = {"n": len(kayip), "ort": ort,
                                          "ga": [alt, ust],
                                          "esi_dusen": list(dusen)}

    # --- ikincil ve betimleyici teslim ölçüleri, birincil hücre -----------
    ikincil = [("PDR_açık, bütün trafik (ikincil)", "pdr_acik_butun")]
    ikincil += [(f"PDR_açık, gecikme tavanı {t:g} s (ikincil"
                 f"{', ana tavan' if t == GECIKME_TAVANI_S else ''})",
                 f"pdr_acik_tavan_{t:g}") for t in _TAVANLAR]
    ikincil += [("PDR_açık, komutlar (betimleyici)", "pdr_acik_komut")]
    sonuc["ikincil"] = [{
        "olcu": etiket, "ad": ad,
        "kol": {k: _tek(B[k], _t(ad)) for k in PLAN["birincil"]},
        "fark": {r: _esli(B[OZGUN], B[r], _t(ad)) for r in rak_b
                 if B[OZGUN]}} for etiket, ad in ikincil]

    # --- gecikme, kontrol yükü, temas kaybı, betimleyiciler (her hücre) ---
    sonuc["gecikme"], sonuc["kontrol"], sonuc["temas"] = {}, {}, {}
    sonuc["betimleyici"] = {}
    for h in HUCRELER:
        H = {k: S[(h, k)] for k in PLAN[h]}
        rak = [r for r in RAKIPLER if H[r]] if H[OZGUN] else []
        sonuc["gecikme"][h] = {
            "fark": {r: _gecikme_esli(H[OZGUN], H[r]) for r in rak},
            "kendi": {k: {f"p{p}": _tek(H[k], lambda s, p=p:
                                        _kendi_gecikme(s, p))
                          for p in (50, 95, 99)} for k in PLAN[h]}}
        sonuc["kontrol"][h] = {
            "kol": {k: {a: _tek(H[k], _t(f"kontrol_{a}"))
                        for a in ("protokol", "onay", "toplam")}
                    for k in PLAN[h]},
            "fark": {r: _esli(H[OZGUN], H[r], _t("kontrol_protokol"))
                     for r in rak}}
        sonuc["temas"][h] = {
            "kol": {k: {f"{e:g}": {
                "iha_basina_s": _tek(H[k], _t(f"temas_{e:g}_iha_basina_s")),
                "kayip_yasayan": _tek(H[k], _t(f"temas_{e:g}_kayip_yasayan")),
                "olay": _tek(H[k], _t(f"temas_{e:g}_olay"))}
                for e in _TEMAS_ESIKLERI} for k in PLAN[h]},
            "fark": {r: _esli(H[OZGUN], H[r],
                              _t(f"temas_{TEMAS_ESIGI_S:g}_iha_basina_s"))
                     for r in rak}}
        sonuc["betimleyici"][h] = {
            etiket: {k: _tek(H[k], fn) for k in PLAN[h]}
            for etiket, fn in _BETIMLEYICILER}
    return sonuc


# ============================================================== RAPOR
def _f(x: float | None, n: int = 4) -> str:
    return "—" if x is None else f"{x:.{n}f}"


def _ga(g: Sequence[float] | None, n: int = 4) -> str:
    return "—" if g is None else f"[{g[0]:.{n}f}, {g[1]:.{n}f}]"


def _p(p: float | None) -> str:
    if p is None:
        return "—"
    return "<0.0001" if p < 1e-4 else f"{p:.4f}"


def _o(d: dict | None, n: int = 4) -> str:
    """`_tek`in çıktısı: ortalama [GA] (n; tanımsız)."""
    if d is None or d.get("ort") is None:
        return "—" + (f" (tanımsız {d['tanimsiz']})"
                      if d and d.get("tanimsiz") else "")
    ek = f"; tanımsız {d['tanimsiz']}" if d.get("tanimsiz") else ""
    return f"{d['ort']:.{n}f} {_ga(d['ga'], n)} (n {d['n']}{ek})"


def _e(d: dict | None, n: int = 4) -> str:
    """`_esli`nin çıktısı: fark [GA] p (n)."""
    if d is None or d.get("ort") is None:
        return "—"
    ek = f"; tanımsız {len(d['tanimsiz'])}" if d.get("tanimsiz") else ""
    ek += f"; düşen {_tohum_metni(d['esi_dusen'])}" if d.get("esi_dusen") else ""
    return (f"{d['ort']:+.{n}f} {_ga(d['ga'], n)} p {_p(d['p'])} "
            f"(n {d['n']}{ek})")


def _dusen(tohumlar: Sequence[int] | None) -> str:
    """Karşılaştırmadan düşen tohumlar (§7: dışlama karşılaştırma başına)."""
    return _tohum_metni(tohumlar) if tohumlar else "—"


def _guc_metni(g: dict | None) -> str:
    return "—" if not g else " · ".join(f"{k}: {v:.2f}" for k, v in g.items())


def _etiket(k: str) -> str:
    return KOLLAR[k].etiket


_VERI_YOK = "Bu kesitte bölümün kolları yok; hesaplanmadı."
_HARF = {"aodv": "a", "olsrv2": "b", "babel": "c"}


def rapor_metni(sonuc: dict) -> list[str]:
    """`analiz_et`in sözlüğünden Markdown raporu."""
    k = sonuc["kapsam"]
    r: list[str] = ["# Ana deneyin analizi", ""]
    if k["duman"]:
        r += ["> **DUMAN — geliştirme tohumları. Tablolar hüküm değildir; "
              "hattın uçtan uca çalıştığını gösterir.**", ""]
    e = k["esikler"]
    r += [f"- dizin: `{k['dizin']}` · mod {', '.join(k['mod'])} · dünya "
          f"{', '.join(k['dunya'])}",
          f"- tohumlar: {_tohum_metni(k['tohumlar'])} "
          f"({len(k['tohumlar'])} tohum)",
          f"- simülatör kodu (`arac_hash`): {', '.join(k['arac_hash'])}",
          f"- bilgi (kapı değil): ölçüm aletlerinin kodu (`kalibrasyon_hash`) "
          f"{', '.join(k['kalibrasyon_hash'])} · analizin kodu (`analiz_hash`) "
          f"{', '.join(k['analiz_hash'])}"
          + ("" if len(k["kalibrasyon_hash"]) == len(k["analiz_hash"]) == 1
             else " — UYARI: tek değil"),
          f"- eşikler: δ = {e['delta']} (K-261) · δ_DiD = {e['delta_did']} "
          f"(K-261) · tasarım hedefi {e['delta_hedef']} (betimleyici, K-264) "
          f"· α = {e['alfa']}",
          "- güven aralığı: %95, eşli farkların yüzdelik bootstrap'ı, 10 000 "
          "örneklem, sabit tohum (K-268) · ulaşılan güç: §0.4.3'ün yöntemi, "
          f"karşılaştırmanın kendi merkezlenmiş farklarıyla (§0.4.7, K-276), "
          f"B = {k['b_guc']}",
          f"- üretim: {k['uretim_utc']}", ""]

    r += ["## Kapsam ve geçerlik", "",
          "| hücre | kol | bitti | hata | bekliyor | geçersiz |",
          "|---|---|---|---|---|---|"]
    for g in sonuc["gecerlik"]:
        gecersiz = ", ".join(f"{t} {s}" for t, s in g["gecersiz"]) or "0"
        r.append(f"| {g['hucre']} | {_etiket(g['kol'])} | {g['bitti']} | "
                 f"{_tohum_metni(g['hata']) or 0} | "
                 f"{_tohum_metni(g['bekliyor']) or 0} | {gecersiz} |")
    r += ["", "Dışlama karşılaştırma başınadır (§7): geçersiz ya da hata "
          "veren koşunun tohumu yalnız o koşunun girdiği karşılaştırmalardan, "
          "eşiyle birlikte düşer. Her tablo kendi n'ini ve düşen tohumlarını "
          "yazar."]
    if sonuc["hatalar"]:
        r += ["", "Hata kayıtları" + (" (analiz `--hatalari-kabul` ile "
                                       "yapıldı)" if k.get("hatalari_kabul")
                                       else "") + ":"]
        r += [f"- {x['hucre']}/{x['kol']}/{x['tohum']}: {x['hata']}"
              for x in sonuc["hatalar"]]
    if sonuc["sorunlar"]:
        r += ["", "Denetimin sorunları ve uyarıları:"]
        r += [f"- [{t}] {m}" for t, m in sonuc["sorunlar"]]
    r.append("")

    a3 = sonuc["aile3"]
    r += ["## Aile 3 — mekanizma kapısı (birincil, tek test)", "",
          "Tam DESPARETE 6 ↔ karıştırma katmanı kapalı; `PDR_açık` "
          "(telemetri); eşleştirilmiş çift yönlü Wilcoxon, α = 0,05, m = 1. "
          "Geçer: p < α ve ortalama fark (tam − kapalı) > 0.", ""]
    if a3 is None:
        r += [_VERI_YOK, ""]
    else:
        r += ["| n | ort. fark | %95 GA | p | yöntem | kapı | düşen tohumlar |",
              "|---|---|---|---|---|---|---|",
              f"| {a3['n']} | {a3['ort_fark']:+.4f} | {_ga(a3['ga'])} | "
              f"{_p(a3['p'])} | {a3['yontem']} | "
              f"{'GEÇTİ' if a3['gecti'] else 'GEÇMEDİ'} | "
              f"{_dusen(a3['esi_dusen'])} |", ""]

    r += ["## Aile 2 — H2.a–c (birincil hücre, birincil ölçü)", "",
          "DESPARETE 6 − rakip, `PDR_açık` (telemetri); eşleştirilmiş çift "
          "yönlü Wilcoxon, Holm üç rakipte; hüküm `v2/06` §0.4.6 "
          "(`analiz/istatistik.py::hukum`).", ""]
    if sonuc["aile2"] is None:
        r += [_VERI_YOK, ""]
    else:
        r += ["| H2 | rakip | n | ort. fark | %95 GA | p | p (Holm) | hüküm "
              "| 0,05'e göre | ulaşılan güç (δ · 0,05) | düşen tohumlar |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
        for s in sonuc["aile2"]:
            hd = s["hedefe_gore"]
            r.append(
                f"| H2.{_HARF.get(s['rakip'], '?')} | {_etiket(s['rakip'])} | "
                f"{s['n']} | {s['ort_fark']:+.4f} | {_ga(s['ga'])} | "
                f"{_p(s['p'])} | {_p(s['p_holm'])} | {s['hukum']} | "
                f"{'≥' if hd['fark_0_05_ustu'] else '<'} 0,05; GA "
                f"{'içerir' if hd['ga_0_05_i_icerir'] else 'içermez'} | "
                f"{_guc_metni(s['ulasilan_guc'])} | "
                f"{_dusen(s['esi_dusen'])} |")
        r += ["", "İddia dili (§0.4.5): " + " · ".join(
            f"{_etiket(s['rakip'])}: {s['iddia_dili'] or 'iddia yok'}"
            for s in sonuc["aile2"]), ""]

    r += ["## İkincil test — fark-içinde-fark (birincil ↔ ikiz)", "",
          "DiD(s) = [D − R]_birincil − [D − R]_ikiz, `PDR_açık` (telemetri), "
          "ikizde birincilin hayalet çizelgesi; Holm üç rakipte; anlamlı "
          f"pozitif: p (Holm) < α ve ort. ≥ δ_DiD = {DELTA_DID}.", ""]
    if sonuc["fark_icinde_fark"] is None:
        r += [_VERI_YOK, ""]
    else:
        r += ["| rakip | n | ort. DiD | %95 GA | p | p (Holm) | anlamlı "
              "pozitif | ulaşılan güç (δ_DiD) | düşen tohumlar |",
              "|---|---|---|---|---|---|---|---|---|"]
        for f in sonuc["fark_icinde_fark"]:
            r.append(f"| {_etiket(f['rakip'])} | {f['n']} | {f['ort']:+.4f} "
                     f"| {_ga(f['ga'])} | {_p(f['p'])} | {_p(f['p_holm'])} | "
                     f"{'evet' if f['anlamli_pozitif'] else 'hayır'} "
                     f"({f['yon']}) | {_guc_metni(f['ulasilan_guc'])} | "
                     f"{_dusen(f['esi_dusen'])} |")
        r.append("")

    r += ["## İkincil test — dayanıklılık hücresi (10 s açık · 20 s sessiz)",
          "", "DESPARETE 6 − rakip, `PDR_açık` (telemetri); H2.x'in hesabı "
          "(Wilcoxon, Holm üç rakipte) ve sayısal koşulu (δ); kapı "
          "sorulmaz.", ""]
    if sonuc["dayaniklilik"] is None:
        r += [_VERI_YOK, ""]
    else:
        r += ["| rakip | n | ort. fark | %95 GA | p | p (Holm) | yön | "
              "ulaşılan güç (δ · 0,05) | düşen tohumlar |",
              "|---|---|---|---|---|---|---|---|---|"]
        for s in sonuc["dayaniklilik"]:
            r.append(f"| {_etiket(s['rakip'])} | {s['n']} | "
                     f"{s['ort_fark']:+.4f} | {_ga(s['ga'])} | {_p(s['p'])} | "
                     f"{_p(s['p_holm'])} | {s['yon']} | "
                     f"{_guc_metni(s['ulasilan_guc'])} | "
                     f"{_dusen(s['esi_dusen'])} |")
        r.append("")

    a1 = sonuc["aile1"]
    r += ["## Aile 1 — H1.1 (taban protokollerin kaybı)", "",
          "kayıp(X, s) = PDR_açık_ikiz − PDR_açık_birincil (telemetri, "
          "hayalet çizelge). Testler AODV ↔ OLSRv2 ve AODV ↔ Babel, Holm "
          f"m = 2; farklı kayıp: p (Holm) < α ve |ort.| ≥ δ_DiD = "
          f"{DELTA_DID}. OLSRv2 ↔ Babel betimleyici.", ""]
    if a1 is None:
        r += [_VERI_YOK, ""]
    else:
        r += ["| karşılaştırma | n | ort. kayıp farkı | %95 GA | p | p (Holm) "
              "| hüküm | ulaşılan güç (δ_DiD) | düşen tohumlar |",
              "|---|---|---|---|---|---|---|---|---|"]
        for x in a1["karsilastirma"]:
            ph = (_p(x["p_holm"]) if x["p_holm"] is not None
                  else "betimleyici")
            r.append(f"| {_etiket(x['a'])} − {_etiket(x['b'])} | {x['n']} | "
                     f"{x['ort']:+.4f} | {_ga(x['ga'])} | {_p(x['p'])} | {ph} "
                     f"| {x['hukum'] or '—'} | "
                     f"{_guc_metni(x['ulasilan_guc'])} | "
                     f"{_dusen(x['esi_dusen'])} |")
        r += ["", "Protokol başına kayıp: " + " · ".join(
            f"{_etiket(p)} {v['ort']:+.4f} {_ga(v['ga'])} (n {v['n']}"
            + (f"; düşen {_tohum_metni(v['esi_dusen'])}" if v["esi_dusen"]
               else "") + ")"
            for p, v in a1["kayip"].items()), ""]

    r += ["## İkincil ve betimleyici teslim ölçüleri (birincil hücre)", "",
          "Kolların ortalaması [%95 GA] ve DESPARETE 6 − kol farkı (p "
          "düzeltmesiz, yalnız betimleyici).", ""]
    for o in sonuc["ikincil"]:
        r += [f"### {o['olcu']}", "", "| kol | ortalama [%95 GA] | "
              "DESPARETE 6 − kol |", "|---|---|---|"]
        for kol, d in o["kol"].items():
            r.append(f"| {_etiket(kol)} | {_o(d)} | {_e(o['fark'].get(kol))} |")
        r.append("")

    r += ["## Gecikme — ortak alt küme (betimleyici)", "",
          "Tohum başına iki kolun da teslim ettiği penceredeki telemetri; "
          "fark DESPARETE 6 − rakip (s); kesişim = ortak / birleşim.", ""]
    for h, g in sonuc["gecikme"].items():
        r += [f"### {h}", "", "| rakip | n | p50 farkı | p95 farkı | "
              "p99 farkı | kesişim ort. (en az) | düşen tohumlar |",
              "|---|---|---|---|---|---|---|"]
        for rk, d in g["fark"].items():
            yuzde = " | ".join(
                "—" if d[f"p{p}"] is None else
                f"{d[f'p{p}']['ort']:+.4f} {_ga(d[f'p{p}']['ga'])}"
                for p in (50, 95, 99))
            r.append(f"| {_etiket(rk)} | {d['n']} | {yuzde} | "
                     f"{_f(d['kesisim_ort'], 3)} ({_f(d['kesisim_en_az'], 3)}) "
                     f"| {_dusen(sorted({*d['esi_dusen'], *d['ortaksiz']}))} |")
        r += ["", "Kolların kendi teslimleri (hayatta kalan yanlılığı taşır, "
              "s): " + " · ".join(
                  f"{_etiket(kol)} p50 {_f(v['p50']['ort'])} · p95 "
                  f"{_f(v['p95']['ort'])} · p99 {_f(v['p99']['ort'])}"
                  for kol, v in g["kendi"].items()), ""]

    r += ["## Kontrol yükü (K-269, betimleyici)", "",
          "Kanal süresi payları, ölçüm penceresi: protokolün kendi yükü (ana "
          "ölçü), MAC onayları ve toplam. Kâhin ölçüm beacon'ı gönderdiği "
          "için tanımsızdır.", ""]
    for h, g in sonuc["kontrol"].items():
        r += [f"### {h}", "", "| kol | protokol | onay | toplam | "
              "DESPARETE 6 − kol (protokol) |", "|---|---|---|---|---|"]
        for kol, d in g["kol"].items():
            r.append(f"| {_etiket(kol)} | {_o(d['protokol'])} | "
                     f"{_o(d['onay'])} | {_o(d['toplam'])} | "
                     f"{_e(g['fark'].get(kol))} |")
        r.append("")

    r += ["## Temas kaybı (K-272, betimleyici)", "",
          "İHA başına temas kaybı süresi (s), en az bir olay yaşayan İHA ve "
          "olay sayısı; eşik 5 s ana, 3,5 ve 10 s duyarlılık.", ""]
    for h, g in sonuc["temas"].items():
        r += [f"### {h}", "", "| kol | eşik (s) | İHA başına (s) | olay "
              "yaşayan İHA | olay |", "|---|---|---|---|---|"]
        for kol, esikler in g["kol"].items():
            for es, d in esikler.items():
                r.append(f"| {_etiket(kol)} | {es} | "
                         f"{_o(d['iha_basina_s'], 2)} | "
                         f"{_o(d['kayip_yasayan'], 2)} | {_o(d['olay'], 2)} |")
        r += ["", "DESPARETE 6 − rakip, İHA başına (5 s): " + (" · ".join(
            f"{_etiket(rk)} {_e(d, 2)}" for rk, d in g["fark"].items())
            or "—"), ""]

    r += ["## Kolların betimleyicileri (hücre başına)", ""]
    muaf = sonuc.get("muafiyet") or {}
    for h, olculer in sonuc["betimleyici"].items():
        kollar = list(next(iter(olculer.values())))
        r += [f"### {h}", "",
              "| ölçü | " + " | ".join(_etiket(x) for x in kollar) + " |",
              "|---|" + "---|" * len(kollar)]
        for etiket, v in olculer.items():
            r.append(f"| {etiket} | " + " | ".join(
                _o(v[x]) + (" — yorumlanamaz" if etiket in muaf.get(x, {})
                            else "") for x in kollar) + " |")
        r.append("")
    if muaf:
        r += ["Kayıtlı muafiyet (`v2/08` §08): " + " · ".join(
            f"{_etiket(kol)}, {etiket}: {neden}"
            for kol, m in muaf.items() for etiket, neden in m.items()), ""]
    return r


def _json_uyumlu(nesne):
    if isinstance(nesne, dict):
        return {str(k): _json_uyumlu(v) for k, v in nesne.items()}
    if isinstance(nesne, (list, tuple)):
        return [_json_uyumlu(v) for v in nesne]
    if isinstance(nesne, float) and not math.isfinite(nesne):
        return None
    return nesne


# ================================================================ CLI
def main(argv: list[str] | None = None) -> int:
    """Komut satırı; sözleşme ihlali (ör. ana deneyde eksik plan) tek
    satırlık mesajla ve çıkış 2 ile döner."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        return _main(argv)
    except AnalizHatasi as hata:
        print(f"🔴 {hata}")
        return 2


def _main(argv: list[str] | None) -> int:
    ap = argparse.ArgumentParser(description="Ana deneyin denetimi ve analizi")
    ap.add_argument("komut", choices=("denetim", "analiz"))
    ap.add_argument("--dizin", default=None,
                    help="varsayılan: ana deney tohumlarında "
                         "ciktilar2/ana_deney, geliştirme tohumlarında "
                         "ciktilar2/ana_deney_gelistirme (standart mod)")
    ap.add_argument("--tohumlar", required=True)
    ap.add_argument("--hucreler", default=None)
    ap.add_argument("--kollar", default=None)
    ap.add_argument("--cikti", default=None,
                    help="raporun yolu (.md); yanına aynı adla .json")
    ap.add_argument("--b-guc", type=int, default=2000)
    ap.add_argument("--hatalari-kabul", action="store_true",
                    help="ana deneyde hata kaydı bırakmış koşu varken analiz "
                         "(sebebi arandıktan sonra; rapor kayıtları listeler)")
    a = ap.parse_args(argv)
    tohumlar = tohumlari_oku(a.tohumlar)
    if a.dizin is None:
        a.dizin = str(varsayilan_dizin("standart", tohumlar))
    hucreler = a.hucreler.split(",") if a.hucreler else None
    kollar = a.kollar.split(",") if a.kollar else None
    if a.komut == "denetim":
        satirlar, sorunlar = denetim(a.dizin, tohumlar, hucreler, kollar)
        print("\n".join(satirlar))
        # Uyarı (ölçüm aletlerinin ya da analizin kodu) çıkışı bozmaz.
        return 1 if any(t != "uyari" for t, _ in sorunlar) else 0
    dogrula(hucreler is None and kollar is None,
            "analiz planın tamamıyla yapılır; --hucreler/--kollar yalnız "
            "denetimde")
    sonuc = analiz_et(a.dizin, tohumlar, a.b_guc, a.hatalari_kabul)
    cikti = Path(a.cikti) if a.cikti else (
        Path(a.dizin) / f"analiz_{tohumlar[0]}-{tohumlar[-1]}.md")
    metin = "\n".join(rapor_metni(sonuc)) + "\n"
    cikti.parent.mkdir(parents=True, exist_ok=True)
    cikti.write_text(metin, encoding="utf-8")
    cikti.with_suffix(".json").write_text(
        json.dumps(_json_uyumlu(sonuc), ensure_ascii=False, indent=1),
        encoding="utf-8")
    print(metin)
    print(f"yazıldı: {cikti} · {cikti.with_suffix('.json')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
