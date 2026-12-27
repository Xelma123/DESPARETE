"""Ön-kaydın istatistik planı (`v2/06` §0.4, §7).

  - Wilcoxon işaretli sıralar testi, eşleştirilmiş ve çift yönlü (§7)
  - Holm-Bonferroni, aile içinde, yalnız birincil testlere (§7)
  - δ = 2 · SD_ref / √n, taban protokollerin en gürültülü çiftinden (§0.4.2)
  - Hüküm: üstün; fark var, mekanizmaya bağlanamadı; aşağı; ayırt edilemedi
    (§0.4.6, K-264)
  - Yön hükmü: kapı sorulmayan testler için hükmün sayısal yarısı
  - Güç: gürültü farklarından yeniden örnekleme, B = 2 000, ret p < α/m,
    `MDE₈₀` (§0.4.3)
  - Güven aralığı: eşleştirilmiş ortalama farkın yüzdelik bootstrap'ı (§7
    yöntemi söylemez, burada seçildi; K-184)

`scipy.stats.wilcoxon` bütün farklar sıfırken NaN döndürür ve Holm NaN'ı doğru
sıralamaz. Bu yüzden bütün farklar sıfırsa test çağrılmaz, `p = 1,0` ve
`tum_sifir = True` yazılır; Holm'a sonlu olmayan bir p girerse hata verilir.

Wilcoxon'un yöntemi `auto`ya bırakılmaz: sıfır olmayan fark ≤ 50 ve bağ yoksa
kesin dağılım, değilse normal yaklaşım (süreklilik düzeltmesi yok, bağ
düzeltmeli). Seçilen yöntem sonuca yazılır.

`analiz/` simülatörden hiçbir şey içe aktarmaz; hata sınıfı da burada
tanımlıdır.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Mapping, Sequence

import numpy as np
from scipy import stats

__all__ = ["AnalizHatasi", "ALFA", "WilcoxonSonucu", "wilcoxon_eslestirilmis", "holm",
           "delta_esigi", "ortalama_fark_ga", "hukum", "yon_hukmu",
           "guc_egrisi", "mde80"]

ALFA: float = 0.05          # `v2/06` §7: tek α
KESIN_TAVAN: int = 50       # bu kadar sıfır olmayan farka kadar kesin dağılım


class AnalizHatasi(ValueError):
    """Analiz girdisi sözleşmeye uymuyor."""


def dogrula(kosul: bool, mesaj: str) -> None:
    if not kosul:
        raise AnalizHatasi(mesaj)


@dataclass(frozen=True)
class WilcoxonSonucu:
    n: int                   # eşleştirilmiş çift sayısı
    n_sifir_disi: int        # teste giren (sıfır olmayan) fark sayısı
    istatistik: float | None
    p: float
    yontem: str              # "kesin", "yaklasik", "tum_sifir"
    ort_fark: float          # ortalama(x − y)
    tum_sifir: bool


def _farklar(x: Sequence[float], y: Sequence[float]) -> np.ndarray:
    dogrula(len(x) == len(y) and len(x) > 0,
            "eşleştirilmiş test aynı uzunlukta boş olmayan iki dizi ister")
    d = np.asarray(x, dtype=float) - np.asarray(y, dtype=float)
    dogrula(bool(np.all(np.isfinite(d))),
            "sonlu olmayan fark — geçersiz satır teste giremez (önce süz)")
    return d


def wilcoxon_eslestirilmis(x: Sequence[float],
                           y: Sequence[float]) -> WilcoxonSonucu:
    """Çift yönlü Wilcoxon işaretli sıralar testi, fark = x − y."""
    d = _farklar(x, y)
    ort = float(d.mean())
    sifir_disi = d[d != 0.0]
    if sifir_disi.size == 0:
        # scipy burada NaN döndürürdü; test çağrılmaz, fark yoktur.
        return WilcoxonSonucu(n=int(d.size), n_sifir_disi=0, istatistik=None,
                              p=1.0, yontem="tum_sifir", ort_fark=ort,
                              tum_sifir=True)
    mutlak = np.abs(sifir_disi)
    bag_var = np.unique(mutlak).size < mutlak.size
    kesin = sifir_disi.size <= KESIN_TAVAN and not bag_var
    r = stats.wilcoxon(sifir_disi, alternative="two-sided",
                       zero_method="wilcox", correction=False,
                       method="exact" if kesin else "asymptotic")
    p = float(r.pvalue)
    dogrula(math.isfinite(p) and 0.0 <= p <= 1.0,
            f"Wilcoxon sonlu bir p döndürmedi: {p!r}")
    return WilcoxonSonucu(n=int(d.size), n_sifir_disi=int(sifir_disi.size),
                          istatistik=float(r.statistic), p=p,
                          yontem="kesin" if kesin else "yaklasik",
                          ort_fark=ort, tum_sifir=False)


def holm(p_degerleri: Sequence[float]) -> list[float]:
    """Holm-Bonferroni düzeltilmiş p'ler: p_(k)' = max_{j ≤ k} min(1, (m − j +
    1) · p_(j)), özgün sırada döner."""
    m = len(p_degerleri)
    dogrula(m > 0, "Holm boş bir aile alamaz")
    for p in p_degerleri:
        dogrula(isinstance(p, (int, float)) and math.isfinite(p)
                and 0.0 <= p <= 1.0,
                f"Holm'a geçersiz p girdi: {p!r} — NaN tuzağı (§7)")
    sira = sorted(range(m), key=lambda i: p_degerleri[i])
    duzeltilmis = [0.0] * m
    onceki = 0.0
    for k, i in enumerate(sira):
        onceki = max(onceki, min(1.0, (m - k) * p_degerleri[i]))
        duzeltilmis[i] = onceki
    return duzeltilmis


def delta_esigi(farklar: Mapping[str, Sequence[float]], n: int) -> float:
    """δ = 2 · SD_ref / √n (§0.4.2). SD_ref, en gürültülü taban çiftinin
    eşleştirilmiş fark standart sapmasıdır (örneklem SD, n − 1)."""
    dogrula(n > 0 and len(farklar) > 0, "δ en az bir çift ve n > 0 ister")
    sd = []
    for ad, d in farklar.items():
        dogrula(len(d) >= 2, f"{ad}: SD için en az iki fark gerekir")
        sd.append(float(np.std(np.asarray(d, dtype=float), ddof=1)))
    return 2.0 * max(sd) / math.sqrt(n)


def ortalama_fark_ga(x: Sequence[float], y: Sequence[float], *,
                     duzey: float = 0.95, b: int = 10_000,
                     tohum: int = 0) -> tuple[float, float, float]:
    """Eşleştirilmiş ortalama fark ve yüzdelik bootstrap GA'sı: `(ortalama,
    alt, üst)`. Tohum sabittir."""
    d = _farklar(x, y)
    dogrula(0.0 < duzey < 1.0 and b > 0, "GA düzeyi (0, 1), b > 0")
    rng = np.random.default_rng(tohum)
    ornek = rng.choice(d, size=(b, d.size), replace=True).mean(axis=1)
    kuyruk = (1.0 - duzey) / 2.0
    return (float(d.mean()), float(np.quantile(ornek, kuyruk)),
            float(np.quantile(ornek, 1.0 - kuyruk)))


def hukum(p_holm: float, ort_fark: float, delta: float,
          mekanizma_kapisi: bool) -> str:
    """§0.4.6'nın birleşik hüküm tablosu (K-264). `ort_fark` = özgün − rakip
    (büyük iyi, ör. PDR).

      üstün                              p_holm < α ve fark ≥ δ ve mekanizma
                                         kapısı geçer
      fark var, mekanizmaya bağlanamadı  p_holm < α ve fark ≥ δ, kapı geçmez
                                         (§0.4.5)
      aşağı                              p_holm < α ve fark ≤ −δ (kapı
                                         sorulmaz)
      ayırt edilemedi                    geri kalan her durum

    Eşik δ'dır; tasarım hedefi (0,05) hükme girmez.
    """
    dogrula(math.isfinite(p_holm) and delta > 0.0, "geçersiz hüküm girdisi")
    if p_holm < ALFA and ort_fark >= delta:
        return "ustun" if mekanizma_kapisi else "fark_var_mekanizmaya_baglanamadi"
    if p_holm < ALFA and ort_fark <= -delta:
        return "asagi"
    return "ayirt_edilemedi"


def yon_hukmu(p_holm: float, ort_fark: float, esik: float) -> str:
    """Hükmün sayısal yarısı; mekanizma kapısı sorulmaz.

      lehine           p_holm < α ve fark ≥ eşik
      aleyhine         p_holm < α ve fark ≤ −eşik
      ayirt_edilemedi  geri kalan her durum

    Kapısız okunan testler içindir: fark-içinde-fark (eşik δ_DiD, §0.4.5), H1.1
    (eşik δ_DiD, §5.1) ve dayanıklılık hücresinin ikincil testi. H2.x'in hükmü
    `hukum`dur.
    """
    dogrula(math.isfinite(p_holm) and esik > 0.0, "geçersiz hüküm girdisi")
    if p_holm < ALFA and ort_fark >= esik:
        return "lehine"
    if p_holm < ALFA and ort_fark <= -esik:
        return "aleyhine"
    return "ayirt_edilemedi"


def guc_egrisi(gurultu: Sequence[float], n: int,
               etkiler: Sequence[float], *, m: int = 3, b: int = 2_000,
               tohum: int = 0) -> dict[float, float]:
    """Güç eğrisi (§0.4.3): gürültüden yerine koyarak `n` fark + Δ, çift yönlü
    Wilcoxon, ret `p < α/m`. Gürültü merkezlenmiş olmalıdır (denetlenir)."""
    g = np.asarray(gurultu, dtype=float)
    dogrula(g.size >= 2 and abs(float(g.mean())) < 1e-9 * max(
        1.0, float(np.abs(g).max())) + 1e-12,
        "gürültü merkezlenmemiş — ortalama fark güce SIZAR (§0.4.3 (1))")
    rng = np.random.default_rng(tohum)
    sinir = ALFA / m
    cikti: dict[float, float] = {}
    for etki in etkiler:
        ret = 0
        for _ in range(b):
            d = rng.choice(g, size=n, replace=True) + etki
            ret += wilcoxon_eslestirilmis(d, np.zeros(n)).p < sinir
        cikti[float(etki)] = ret / b
    return cikti


def mde80(egri: Mapping[float, float]) -> float | None:
    """Gücün 0,80'i ilk geçtiği etki, ızgara üzerinde doğrusal ara değerlemeyle
    (§0.4.3 (4)). Hiçbir noktada geçilmiyorsa `None`."""
    noktalar = sorted(egri.items())
    for (e0, g0), (e1, g1) in zip(noktalar, noktalar[1:]):
        if g0 < 0.80 <= g1:
            return e0 + (0.80 - g0) * (e1 - e0) / (g1 - g0)
    if noktalar and noktalar[0][1] >= 0.80:
        return noktalar[0][0]
    return None
