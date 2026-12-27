"""Ön-kaydın aile tabloları (`v2/06` §0.4.1-§0.4.2, §5).

  δ      taban protokollerin geliştirme tohumlarındaki eşleştirilmiş
         farklarının en gürültülü çiftinden (§0.4.2); özgün protokolün hiçbir
         koşusu girmez
  H2.x   özgün ile rakip, ana deney tohumlarında eşleştirilmiş çift yönlü
         Wilcoxon; Holm aile içinde (§0.4.1)
  hüküm  üstün; fark var, mekanizmaya bağlanamadı; aşağı; ayırt edilemedi
         (§0.4.6, K-264)
  kapı   Aile 3: tam sürüm ile karıştırma katmanı kapalı sürüm, tek test (§5.3,
         K-267; `mekanizma_kapisi`)
  H1.1   Aile 1: taban protokollerin kayıplarının farkı, Holm m = 2 (§5.1,
         K-270; `aile1_tablosu`)

Girdi JSONL satırlarıdır. Her kol bir satır listesidir; eşleştirme, kimlik
denetimi ve geçerlilik süzgeci `satir.py`dedir. Dışlanan satırlar ve eşi düşen
tohumlar tabloya yazılır.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations
from typing import Callable, Mapping, Sequence

from analiz.istatistik import (ALFA, dogrula, delta_esigi, holm, hukum,
                               ortalama_fark_ga, wilcoxon_eslestirilmis,
                               yon_hukmu)
from analiz.satir import (BIRINCIL_SINIF, _tohum_indeksi, alan, donem_pdr,
                          donem_sayim, eslestir, gecerli_suz)

__all__ = ["KarsilastirmaSatiri", "delta_gelistirme", "aile2_tablosu",
           "FarkIcindeFark", "fark_icinde_fark_tablosu", "KapiSonucu",
           "mekanizma_kapisi", "KayipKarsilastirmasi", "aile1_tablosu",
           "kayip_dagilimi", "acik_oran_kesri"]


@dataclass(frozen=True)
class KarsilastirmaSatiri:
    rakip: str
    n: int
    ort_fark: float
    ga_alt: float
    ga_ust: float
    p: float
    p_holm: float
    yontem: str
    hukum: str
    dislanan: tuple
    esi_dusen: tuple
    farklar: tuple = ()      # tohum başına özgün − rakip, `tohum` sırasıyla


def delta_gelistirme(taban: Mapping[str, Sequence[dict]], metrik: str,
                     n_ana: int) -> float:
    """δ = 2 · max SD(d_XY) / √n_ana (§0.4.2), taban protokollerin geliştirme
    tohumlarındaki eşleştirilmiş farklarından."""
    dogrula(len(taban) >= 2, "δ en az iki taban protokol ister")
    farklar: dict[str, list[float]] = {}
    for a, b in combinations(sorted(taban), 2):
        ga, _ = gecerli_suz(taban[a])
        gb, _ = gecerli_suz(taban[b])
        _, x, y, _ = eslestir(ga, gb, metrik)
        farklar[f"{a}-{b}"] = [xi - yi for xi, yi in zip(x, y)]
    return delta_esigi(farklar, n_ana)


def _eslestir_kesirle(a: Sequence[dict], b: Sequence[dict], metrik: str,
                      kesir: Callable[[dict], Fraction] | None
                      ) -> tuple[list[int], list[float], list[float], list[int]]:
    """Tohumları eşler ve eşli farkları üretir. `kesir` verilmezse `(x, y)`
    ondalık ölçünün kendisidir.

    `kesir` verilirse fark tohum başına teslim ve doğum sayılarından kesirle
    (`kesir(a) − kesir(b)`) üretilir, bir kez ondalığa çevrilir ve `(fark, 0)`
    döner. Ondalık çıkarmada eşit büyüklükler son basamakta ayrışıp Wilcoxon'un
    bağlarını bozabilir (DD-08). `float(kesir) == ölçü` her satırda denetlenir.
    """
    tohum, x, y, dusen = eslestir(a, b, metrik)
    if kesir is None:
        return tohum, x, y, dusen
    ia, ib = _tohum_indeksi(a), _tohum_indeksi(b)
    fark = []
    for t, xa, yb in zip(tohum, x, y):
        ka, kb = kesir(ia[t]), kesir(ib[t])
        dogrula(float(ka) == xa and float(kb) == yb,
                f"tohum {t}: kesir {metrik} ölçüsünün aynısı değil")
        fark.append(float(ka - kb))
    return tohum, fark, [0.0] * len(fark), dusen


def aile2_tablosu(ozgun: Sequence[dict], rakipler: Mapping[str, Sequence[dict]],
                  metrik: str, delta: float, mekanizma_kapisi: bool,
                  kesir: Callable[[dict], Fraction] | None = None
                  ) -> list[KarsilastirmaSatiri]:
    """H2.a-c: özgün ile her rakip. Holm, rakip sayısı kadar testlik ailede.
    `kesir` verilirse eşli farklar kesirle üretilir (ana deneyde
    `acik_oran_kesri`)."""
    dogrula(len(rakipler) >= 1 and delta > 0.0, "rakip ve δ > 0 gerekli")
    go, do = gecerli_suz(ozgun)
    ara = []
    for ad in sorted(rakipler):
        gr, dr = gecerli_suz(rakipler[ad])
        tohum, x, y, dusen = _eslestir_kesirle(go, gr, metrik, kesir)
        w = wilcoxon_eslestirilmis(x, y)
        ort, alt, ust = ortalama_fark_ga(x, y)
        ara.append((ad, len(tohum), ort, alt, ust, w, tuple(do + dr),
                    tuple(dusen), tuple(a - b for a, b in zip(x, y))))
    p_holm = holm([s[5].p for s in ara])
    return [KarsilastirmaSatiri(
        rakip=ad, n=n, ort_fark=ort, ga_alt=alt, ga_ust=ust, p=w.p,
        p_holm=ph, yontem=w.yontem,
        hukum=hukum(ph, ort, delta, mekanizma_kapisi),
        dislanan=dis, esi_dusen=dusen, farklar=fark)
        for (ad, n, ort, alt, ust, w, dis, dusen, fark), ph
        in zip(ara, p_holm)]


@dataclass(frozen=True)
class FarkIcindeFark:
    rakip: str
    n: int
    ort: float
    ga_alt: float
    ga_ust: float
    p: float
    p_holm: float
    yontem: str
    esi_dusen: tuple
    farklar: tuple = ()      # tohum başına DiD, ortak tohum sırasıyla


def _acik_pdr_ekle(satirlar: Sequence[dict],
                   cizelge: Sequence[float] | None) -> list[dict]:
    """Birincil `pdr_acik` yalnız telemetridir (K-257); bütün trafik
    (`pdr_acik_butun`) yanında taşınır."""
    return [{**s, "turetilen": {
                "pdr_acik": donem_pdr(s, True, cizelge, sinif=BIRINCIL_SINIF),
                "pdr_acik_butun": donem_pdr(s, True, cizelge)}}
            for s in satirlar]


def _acik_oran(satir: dict, cizelge: Sequence[float] | None) -> Fraction:
    """Birincil `PDR_açık`, tam sayılardan kesir olarak; yalnız telemetri
    (K-257)."""
    teslim, dogan = donem_sayim(satir, True, cizelge, sinif=BIRINCIL_SINIF)
    dogrula(dogan > 0, "açık dönemde doğan paket yok — oran tanımsız")
    return Fraction(teslim, dogan)


def acik_oran_kesri(satir: dict) -> Fraction:
    """Satırın kendi çizelgesindeki birincil `PDR_açık`, kesir olarak. H2.x,
    mekanizma kapısı ve dayanıklılık testinin `kesir`idir; ondalığı
    `donem_pdr(satir, True, sinif="telemetri")`ninkiyle aynıdır."""
    return _acik_oran(satir, None)


def _ikiz_cizelgesi(birincil: Sequence[dict],
                    cizelge: Sequence[float] | None) -> tuple[float, ...]:
    """İkizde kullanılan çizelge, birincil hücrenin kendi çizelgesidir (DD-08).
    """
    cizelgeler = {tuple(alan(s, "metrikler.evre_cizelge_s")) for s in birincil}
    dogrula(len(cizelgeler) == 1,
            f"birincil satırların çizelgesi tek değil: {sorted(cizelgeler)}")
    kendi = cizelgeler.pop()
    dogrula(cizelge is None or tuple(cizelge) == kendi,
            f"verilen çizelge {tuple(cizelge or ())} birincilinkinden "
            f"{kendi} farklı")
    return kendi


def _ikiz_uyumu(birincil: Sequence[dict], ikiz: Sequence[dict]) -> None:
    """Birincil ve ikiz hücrenin uyumunu denetler (DD-08, K-242): aynı
    simülatör kodu, aynı açılma anı ve ölçüm penceresi, her tohumda aynı paket
    evreni."""
    for yol in ("kimlik.arac_hash", "konfig.karistirici_baslangic_s"):
        degerler = {alan(s, yol) for s in [*birincil, *ikiz]}
        dogrula(len(degerler) == 1,
                f"{yol} birincil ve ikiz arasında farklı: {sorted(map(str, degerler))}")
    pencereler = {tuple(alan(s, "kapsam.olcum_penceresi_s"))
                  for s in [*birincil, *ikiz]}
    dogrula(len(pencereler) == 1,
            f"ölçüm penceresi birincil ve ikiz arasında farklı: {pencereler}")
    evren: dict[int, set[str]] = {}
    for s in [*birincil, *ikiz]:
        evren.setdefault(alan(s, "kimlik.tohum"), set()).add(
            alan(s, "kimlik.evren_hash"))
    farkli = sorted(t for t, e in evren.items() if len(e) > 1)
    dogrula(not farkli, f"tohum {farkli}: birincil ve ikizin paket evreni "
            f"farklı — ikiz aynı dünya değil")


def fark_icinde_fark_tablosu(ozgun: Sequence[dict],
                             rakipler: Mapping[str, Sequence[dict]],
                             ozgun_ikiz: Sequence[dict],
                             rakipler_ikiz: Mapping[str, Sequence[dict]],
                             cizelge: Sequence[float] | None = None
                             ) -> list[FarkIcindeFark]:
    """Fark-içinde-fark (K-222): karıştırmaya özgü kazanç, ön-kayıtlı ikincil
    test. Tohum başına

        DiD(s) = [PDR_açık(D) − PDR_açık(R)]_birincil
               − [PDR_açık(D) − PDR_açık(R)]_ikiz

    İkiz, aynı tohumlarda karıştırıcısız hücredir; "açık" orada aynı çizelgenin
    dönemleridir. Eşleştirilmiş çift yönlü Wilcoxon (DiD ile 0), Holm rakip
    sayısı kadar testlik ailede. Bir tohum dört satırın hepsinde yoksa düşer ve
    yazılır.

    Çizelge birincil satırlardan okunur (`cizelge` verilirse onunla aynı
    olmalı), birincil ve ikizin uyumu denetlenir ve DiD kesirle hesaplanır
    (DD-08, K-242); matematiksel sıfır tam sıfır kalır.
    """
    dogrula(len(rakipler) >= 1 and set(rakipler) == set(rakipler_ikiz),
            "her rakibin birincil ve ikiz kolu olmalı")
    go = _acik_pdr_ekle(gecerli_suz(ozgun)[0], None)
    cizelge = _ikiz_cizelgesi(go, cizelge)
    goi = _acik_pdr_ekle(gecerli_suz(ozgun_ikiz)[0], cizelge)
    ara = []
    for ad in sorted(rakipler):
        gr = _acik_pdr_ekle(gecerli_suz(rakipler[ad])[0], None)
        gri = _acik_pdr_ekle(gecerli_suz(rakipler_ikiz[ad])[0], cizelge)
        _ikiz_uyumu([*go, *gr], [*goi, *gri])
        tb, _, _, db = eslestir(go, gr, "turetilen.pdr_acik")
        ti, _, _, di = eslestir(goi, gri, "turetilen.pdr_acik")
        tohum = {k: {alan(s, "kimlik.tohum"): s for s in v} for k, v in
                 (("ob", go), ("rb", gr), ("oi", goi), ("ri", gri))}
        fb = {t: _acik_oran(tohum["ob"][t], None)
              - _acik_oran(tohum["rb"][t], None) for t in tb}
        fi = {t: _acik_oran(tohum["oi"][t], cizelge)
              - _acik_oran(tohum["ri"][t], cizelge) for t in ti}
        ortak = sorted(set(fb) & set(fi))
        dogrula(len(ortak) > 0, f"{ad}: birincil ve ikizin ortak tohumu yok")
        did = [float(fb[t] - fi[t]) for t in ortak]
        sifir = [0.0] * len(did)
        w = wilcoxon_eslestirilmis(did, sifir)
        ort, alt, ust = ortalama_fark_ga(did, sifir)
        dusen = tuple(sorted(set(db) | set(di) | (set(fb) ^ set(fi))))
        ara.append((ad, len(ortak), ort, alt, ust, w, dusen, tuple(did)))
    p_holm = holm([a[5].p for a in ara])
    return [FarkIcindeFark(rakip=ad, n=n, ort=ort, ga_alt=alt, ga_ust=ust,
                           p=w.p, p_holm=ph, yontem=w.yontem, esi_dusen=d,
                           farklar=did)
            for (ad, n, ort, alt, ust, w, d, did), ph in zip(ara, p_holm)]


@dataclass(frozen=True)
class KapiSonucu:
    n: int
    ort_fark: float          # tam − karıştırma katmanı kapalı
    ga_alt: float
    ga_ust: float
    p: float
    yontem: str
    gecti: bool
    dislanan: tuple
    esi_dusen: tuple


def mekanizma_kapisi(tam: Sequence[dict], katmansiz: Sequence[dict],
                     metrik: str,
                     kesir: Callable[[dict], Fraction] | None = None
                     ) -> KapiSonucu:
    """Aile 3: mekanizma kapısı (`v2/06` §0.4.5, §5.3; K-267).

    Tam DESPARETE ile karıştırma katmanı kapalı kol, birincil hücrede,
    eşleştirilmiş çift yönlü Wilcoxon ile karşılaştırılır (α = 0,05, tek test).
    Kapı, katman kapalıyken teslim anlamlı düşerse geçer: p < α ve
    eşleştirilmiş ortalama fark (tam − katman kapalı) > 0. Ters yönlü anlamlı
    fark kapıyı geçirmez. Etki büyüklüğü, %95 GA, geçersiz ve eşi düşen
    tohumlar yazılır. `kesir` verilirse eşli farklar kesirle üretilir.
    """
    gt, dt = gecerli_suz(tam)
    gk, dk = gecerli_suz(katmansiz)
    tohum, x, y, dusen = _eslestir_kesirle(gt, gk, metrik, kesir)
    w = wilcoxon_eslestirilmis(x, y)
    ort, alt, ust = ortalama_fark_ga(x, y)
    return KapiSonucu(n=len(tohum), ort_fark=ort, ga_alt=alt, ga_ust=ust,
                      p=w.p, yontem=w.yontem,
                      gecti=bool(w.p < ALFA and ort > 0.0),
                      dislanan=tuple(dt + dk), esi_dusen=tuple(dusen))


@dataclass(frozen=True)
class KayipKarsilastirmasi:
    a: str
    b: str
    n: int
    ort: float               # ortalama [kayıp(a) − kayıp(b)]
    ga_alt: float
    ga_ust: float
    p: float
    p_holm: float | None     # betimleyici çiftte None (Holm'a girmez)
    yontem: str
    # "farkli_kayip" ya da "ayirt_edilemedi"; betimleyicide None
    hukum: str | None
    esi_dusen: tuple
    farklar: tuple = ()      # tohum başına kayıp(a) − kayıp(b)


def aile1_tablosu(birincil: Mapping[str, Sequence[dict]],
                  ikiz: Mapping[str, Sequence[dict]], esik: float,
                  testler: Sequence[tuple[str, str]] = (("aodv", "olsrv2"),
                                                        ("aodv", "babel")),
                  betimleyici: Sequence[tuple[str, str]] = (("olsrv2",
                                                             "babel"),),
                  cizelge: Sequence[float] | None = None
                  ) -> list[KayipKarsilastirmasi]:
    """Aile 1, H1.1 (`v2/06` §5.1; K-258, K-270): karşılaştırma protokolleri
    aynı karıştırmada farklı kayıp yaşar.

        kayıp(X, s) = PDR_açık_ikiz(X, s) − PDR_açık_birincil(X, s)

    Yalnız telemetri; ikizde birincilin çizelgesi kullanılır. İki protokolün
    kaybının farkı yapı olarak fark-içinde-farktır (K-261):

        kayıp(A) − kayıp(B) = [B − A]_birincil − [B − A]_ikiz

    Bu yüzden hesap `fark_icinde_fark_tablosu` ile yapılır (B özgün, A rakip
    yerinde). Testler eşleştirilmiş çift yönlü Wilcoxon'dur, Holm
    `len(testler)` testlik ailede. Hüküm "farkli_kayip": p_holm < α ve |ort| ≥
    `esik` (δ_DiD = 0,0461). `betimleyici` çiftlerde test yoktur; ortalama ve
    GA yazılır, p Holm'a girmez.
    """
    dogrula(esik > 0.0 and len(testler) > 0, "eşik > 0 ve en az bir test")
    ara = []
    for a, b in (*testler, *betimleyici):
        f = fark_icinde_fark_tablosu(birincil[b], {a: birincil[a]}, ikiz[b],
                                     {a: ikiz[a]}, cizelge)[0]
        ara.append((a, b, f))
    p_holm = holm([f.p for _, _, f in ara[:len(testler)]])
    cikti = []
    for i, (a, b, f) in enumerate(ara):
        test_mi = i < len(testler)
        ph = p_holm[i] if test_mi else None
        cikti.append(KayipKarsilastirmasi(
            a=a, b=b, n=f.n, ort=f.ort, ga_alt=f.ga_alt, ga_ust=f.ga_ust,
            p=f.p, p_holm=ph, yontem=f.yontem,
            hukum=(None if not test_mi else
                   "ayirt_edilemedi" if yon_hukmu(ph, f.ort, esik)
                   == "ayirt_edilemedi" else "farkli_kayip"),
            esi_dusen=f.esi_dusen, farklar=f.farklar))
    return cikti


def kayip_dagilimi(birincil: Sequence[dict], ikiz: Sequence[dict],
                   cizelge: Sequence[float] | None = None
                   ) -> tuple[list[int], list[float], tuple]:
    """Bir protokolün tohum başına kaybı; H1.1'in betimleyicisi (§5.1).

    `kayıp(s) = PDR_açık_ikiz(s) − PDR_açık_birincil(s)`: telemetri, ikizde
    birincilin çizelgesi, kesirle (DD-08). Geçersiz satır düşer; birincil ve
    ikizin uyumu denetlenir. Döner: `(tohumlar, kayıplar, eşi_düşen_tohumlar)`.
    """
    gb = gecerli_suz(birincil)[0]
    gi = gecerli_suz(ikiz)[0]
    cizelge = _ikiz_cizelgesi(gb, cizelge)
    _ikiz_uyumu(gb, gi)
    b, i = _tohum_indeksi(gb), _tohum_indeksi(gi)
    ortak = sorted(set(b) & set(i))
    dogrula(len(ortak) > 0, "birincil ve ikizin ortak tohumu yok")
    kayip = [float(_acik_oran(i[t], cizelge) - _acik_oran(b[t], None))
             for t in ortak]
    return ortak, kayip, tuple(sorted(set(b) ^ set(i)))
