"""Deney kolları: mobilite ekseni × karıştırıcı sınıfı ekseni.

Kol adı `<mobilite>-<sınıf>` biçimindedir; trafik deseni ve tehdit senaryosu
ayrı tedavi eksenleridir, ada girmez. Mobilite kolları, protokol sıralamasının
mobilite modeliyle değişip değişmediğini ölçmek içindir.

Θ ve bölünme tabloları dünyaya özgüdür (K-188): referans dünyanınkiler
`*_REFERANS`, adsızlar eski dünyanındır (regresyonun eski vakaları).
Karıştırıcı gücü referans dünyada 10 W'tır (K-186, `kanal/dunya.py`);
`KARISTIRICI_GUCU_DBM` eski dünyanın ρ kalibrasyonudur.
"""

from __future__ import annotations

from dataclasses import dataclass

from sim2.cekirdek.degismezler import dogrula

__all__ = [
    "MOBILITE_KOLLARI", "MOBILITE_THETA", "TRAFIK_DESENLERI",
    "MOBILITE_BOLUNME", "BOLUNME_OLCULEN_ARALIK", "bolunme_payi",
    "MOBILITE_THETA_REFERANS", "MOBILITE_BOLUNME_REFERANS", "mobilite_theta",
    "TEHDIT_SENARYOLARI", "KARISTIRICI_SINIFLARI",
    "SenaryoTanimi",
    "SENARYOLAR", "UYGULANMAMIS_KARISTIRICI", "KARISTIRICI_GUCU_DBM",
    "senaryo_adi",
]

# --- eksen 1: mobilite ---
# `statik` U1'in kontrol kolu; `bagimsiz` 3B Gauss-Markov, en yüksek bağıl
# hızlı kol; `gorev` koordineli müfrezeler; `formasyon` istasyon tutma,
# birincil hücrenin kolu. Görev ve formasyon istasyon tutma modelini paylaşır
# (`dunya/mobilite.py`).
MOBILITE_KOLLARI: tuple[str, ...] = ("statik", "bagimsiz", "gorev", "formasyon")

# Mobilite kolu başına (Θ_OLSR, Θ_AODV, hiç kopmayan çift oranı) (`v2/07` §4).
# Paydalar OLSR `TOP_HOLD_TIME` 15 s ve AODV `ACTIVE_ROUTE_TIMEOUT` 3 s. Statik
# kolda rota kopmadığı için tanımsızdır. Çiftlerin çoğu kopmuyorsa ölçüme
# yalnız eşiğin kıyısındaki çiftler girer ve sayı bir alt sınırdır.
# Eski dünya. Üretici: `python -u kalibrasyon/theta_kollari.py` (6 tohum × 350
# s × 40 çift).
MOBILITE_THETA: dict[str, tuple[float | None, float | None, float]] = {
    "statik": (None, None, 1.000),
    "bagimsiz": (3.25, 16.27, 0.404),
    "gorev": (3.99, 19.93, 0.275),
    "formasyon": (2.31, 11.53, 0.921),
}

# --- ağ bölünmesi: ana deney tohumlarında, kâhin grafiğinde (K-132) ---
# Bölünmüş bir tohumda teslim protokolden bağımsız düşer. Satır bunu bildirir
# (`kapsam.bolunme_payi`), tohum atılmaz. Karıştırıcısız kolda, dokuz anda
# örneklenir; değer alt sınırdır.
BOLUNME_OLCULEN_ARALIK: tuple[int, int] = (2000, 2040)
# Eski dünya. Üretici: `python -u kalibrasyon/dugum_sayisi.py --bolunme`.
# Yalnız sıfırdan büyük kayıtlar tutulur.
MOBILITE_BOLUNME: dict[str, dict[int, float]] = {
    "statik": {},
    "bagimsiz": {
        2007: 0.1111,
        2011: 0.1111,
        2021: 0.2222,
        2023: 0.1111,
        2028: 0.3333,
        2035: 0.2222,
    },
    "gorev": {
        2001: 0.1111,
        2007: 0.1111,
        2009: 0.3333,
        2019: 0.2222,
        2020: 0.3333,
        2032: 0.2222,
        2034: 0.4444,
    },
    "formasyon": {
        2006: 0.1111,
        2011: 0.7778,
    },
}


# --- referans dünyanın tabloları (K-188) ---
# Θ. Üretici: `python -u kalibrasyon/theta_kollari.py --dunya referans_2026`
# (33 km, gölgeleme 2,5 km; 6 tohum). Formasyonda çiftlerin %99,6'sı hiç
# kopmaz, bu yüzden tanımsız bırakıldı.
MOBILITE_THETA_REFERANS: dict[str, tuple[float | None, float | None, float]] = {
    "statik": (None, None, 1.000),
    "bagimsiz": (5.15, 25.74, 0.883),
    "gorev": (2.79, 13.94, 0.838),
    "formasyon": (None, None, 0.996),
}
# Bölünme. Üretici: `python -u kalibrasyon/dugum_sayisi.py --dunya
# referans_2026 --bolunme` (33 km; 4 kol × 40 ana deney tohumu × 9 an, kâhin
# grafiği). Bölünmüş (kol, tohum) 8/160; çoğunda tek bir kenar düğümü kopar.
MOBILITE_BOLUNME_REFERANS: dict[str, dict[int, float]] = {
    "statik": {2029: 1.0},
    "bagimsiz": {2007: 0.2222, 2029: 0.3333},
    "gorev": {2002: 0.1111, 2019: 0.1111, 2028: 0.1111},
    "formasyon": {2008: 0.1111, 2029: 0.8889},
}


def mobilite_theta(mobilite_kolu: str, dunya: str = "olcek_1_50"
                   ) -> tuple[float | None, float | None, float]:
    """Kolun `(Θ_OLSR, Θ_AODV, kopmayan oran)` değerleri, seçili dünyadan."""
    tablo = (MOBILITE_THETA_REFERANS if dunya == "referans_2026"
             else MOBILITE_THETA)
    return tablo[mobilite_kolu]


def bolunme_payi(mobilite_kolu: str, tohum: int,
                 dunya: str = "olcek_1_50") -> float | None:
    """Bu (kol, tohum) çiftinde ağın bölünmüş olduğu an payı.

    `None`: ölçülmedi (tohum ana deney kümesinde değil). `0.0`: ölçüldü,
    bölünme yok.
    """
    bas, son = BOLUNME_OLCULEN_ARALIK
    if not bas <= tohum < son:
        return None
    tablo = (MOBILITE_BOLUNME_REFERANS if dunya == "referans_2026"
             else MOBILITE_BOLUNME)
    return tablo.get(mobilite_kolu, {}).get(tohum, 0.0)

# Trafik desenleri (`v2/07` §6): `esler_arasi` varsayılan, `yere_toplama`
# birincil.
TRAFIK_DESENLERI: tuple[str, ...] = ("esler_arasi", "yere_toplama")

# Tehdit senaryoları (`v2/07` §5, K-119): karıştırıcı kümesinin biçimi. İlk
# değer varsayılan, birincil hücre `derin_sizma` (K-186). Tanımlar
# `kanal/tehdit.py`dedir.
TEHDIT_SENARYOLARI: tuple[str, ...] = (
    "tekli_merkez", "cephe_hatti", "derin_sizma", "hedef_koruma", "hava_eslik")

# Görev kolunun seçim ölçütü: müfreze başına en az 4 üye ve ortalama dereceyi
# bağımsız kolla eşitleyen (|Δderece| ≤ 0,3) aday. Bağıl hız ve rota ömrü
# sonuçtur.

# --- eksen 2: karıştırıcı sınıfı ---
# Darbeli, sürekli karıştırıcının bir kipidir; ortalama gücü ona eşitlenir.
KARISTIRICI_SINIFLARI: tuple[str, ...] = (
    "yok",             # karıştırma yok
    "surekli",         # sabit güçte kesintisiz gürültü
    "surekli_darbeli", # aynı ortalama güç, darbeli
    "reaktif",         # iletim başlayınca tepki verir
    "aldatici",        # geçerli görünümlü önbelge, CSMA'ya görünür
    "taramali",        # konaklar arasında gezinir
)

# Uygulanmamış karıştırıcı sınıfı yok; ölçülmemiş güçle koşmayı
# `kanal/karistirici.py` engeller.
UYGULANMAMIS_KARISTIRICI: frozenset[str] = frozenset()

# Eski dünyanın karıştırıcı taban gücü (`python kalibrasyon/karistirici_gucu.py
# tarama`): referans sınıfta (`surekli`) −15 dBm, ρ 0,258. Beş sınıfa aynı
# taban verilir. Darbeli sınıfa tepe telafisi eklenir, taramalının ortalaması
# konak sayısına bölünür. Referans dünyada taban
# `Konfig.karistirici_taban_dbm`dir.
KARISTIRICI_GUCU_DBM: dict[str, float | None] = {
    "yok": None,             # karıştırıcı yok
    "surekli": -15.0,        # referans sınıf
    "surekli_darbeli": -15.0,  # taban; tepe telafisi eklenir
    "reaktif": -15.0,
    "aldatici": -15.0,
    "taramali": -15.0,       # tepe eşit, ortalama 1/3
}


@dataclass(frozen=True, slots=True)
class SenaryoTanimi:
    """Bir kolun tanımı."""
    ad: str
    mobilite_kolu: str
    karistirici_sinifi: str

    @property
    def hareketli(self) -> bool:
        """`statik` dışındaki her kol hareketlidir."""
        return self.mobilite_kolu != "statik"

    @property
    def darbeli(self) -> bool:
        return self.karistirici_sinifi == "surekli_darbeli"

    @property
    def karistirici_var_mi(self) -> bool:
        return self.karistirici_sinifi != "yok"


def senaryo_adi(mobilite_kolu: str, karistirici_sinifi: str) -> str:
    return f"{mobilite_kolu}-{karistirici_sinifi}"


SENARYOLAR: dict[str, SenaryoTanimi] = {
    senaryo_adi(m, j): SenaryoTanimi(senaryo_adi(m, j), m, j)
    for m in MOBILITE_KOLLARI
    for j in KARISTIRICI_SINIFLARI
}

# Kurulum denetimi: modül yüklenirken bir kez.
dogrula(len(SENARYOLAR) == len(MOBILITE_KOLLARI) * len(KARISTIRICI_SINIFLARI),
        "senaryo çapraz çarpımı eksik")
dogrula(set(KARISTIRICI_GUCU_DBM) == set(KARISTIRICI_SINIFLARI),
        "güç tablosu ile sınıf listesi ayrışmış — ikinci bir doğru kaynağı")
dogrula("statik-yok" in SENARYOLAR, "U1 sanity kolu (statik-yok) yok")
dogrula(set(MOBILITE_THETA_REFERANS) == set(MOBILITE_KOLLARI),
        "referans Θ tablosu mobilite kollarıyla ayrışmış")
dogrula(set(MOBILITE_THETA) == set(MOBILITE_KOLLARI),
        "Θ tablosu mobilite kollarıyla ayrışmış — bir kol Θ'sız kalırdı")
