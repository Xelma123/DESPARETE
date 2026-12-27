"""Evre metrikleri: şok, toparlanma, tespit.

Tasarım `v2/08-EVRE-METRIKLERI.md`, doğrulama `python
kalibrasyon/evre_metrikleri_kapilari.py`.

Karıştırıcının bir açılma anı olduğu için ağın ne kadar bozulduğu ve ne kadar
hızlı toparlandığı ayrı ölçülebilir. Evre sınırları ve "toparlandı" ölçütü
önceden tanımlıdır.

Anlamlılık. `ALFA` tek sabittir ve ön-kayıttan gelir. M3'ün bandı `z(1 − α/2)`,
M4'ün eşiği pencere başına `α / taranan pencere`dir (Bonferroni).

Hata payı (K-196). Kayıplar ve kopma beyanları zamanda kümelendiği için iki
moment de koşunun kendi temiz evresinden kestirilir:

    M1, M3   SE = max(Agresti-Caffo, s_L · √(1 + L/T)), bkz. `_kume_se`
    M4       1 s kova sayımlarının ortalaması ve varyansıyla negatif binom
             (varyans ≤ ortalama ise Poisson)

`s_L` temiz evredeki kayan `L` pencerelerinin PDR'lerinin standart sapmasıdır,
`√(1 + L/T)` temizin kendi kestirim hatasıdır. Kümelenen kolda band ve eşik
genişler: gerçek bir etki daha geç tespit edilir, "toparlandı" demek
kolaylaşır.

Zaman sabitleri iki RFC'den gelir:

    ızgara adımı  S = 1 s     RFC 3561, AODV HELLO_INTERVAL
    pencere       L = 15 s    RFC 3626, OLSR TOP_HOLD_TIME

`S` çözünürlüktür; hiçbir taban protokol komşu bilgisini bundan hızlı
tazelemez. `L` ağın kararlı sayılabileceği en kısa süredir. İkisinin ayrı
protokollerden alınmasının gerekçesi `08-EVRE-METRIKLERI.md` §06/1'dedir.

Şok derinliği toparlanma hızından tam ayrılamaz: AODV bağ kopunca MAC yeniden
deneme sınırı dolar dolmaz RERR ürettiği için hiçbir protokolün tepki
veremeyeceği bir pencere yoktur (bkz. `sok_derinligi`).

Paketler doğum anına göre kovalanır: bir evrenin PDR'si o evrede doğan
paketlerin teslim oranıdır. Evre sınırı uçtan uca gecikme kadar bulanıklaşır;
`bulaniklik_orani` bunu her kolda ölçer (G4).

Toparlanmayan koşu `None` döndürür, pencere sonunda toparlanmış sayılmaz.

Çizelgeli karıştırıcı (K-207, K-209), `cizelge=(açık_s, sessiz_s)`. Birincil
hücrenin `derin_sizma`sı böyledir; karıştırıcısız kolda aynı çizelge hayalet
olarak kullanılır:

    M1  ŞOK `[T_j; T_j + min(L, açık))`, yani ilk açık dönem
    M2  `PDR(bütün sessiz dönemler) / PDR(TEMİZ)`
    M3  tanımsız (`None`, sebep `cizelgeli`): sessiz dönem L'den uzun değil
    M4  tarama ilk açık dönemle sınırlı; Bonferroni sayısı ondan türer

Çizelgeli satırda ayrıca betimleyici teşhis bulunur: çevrim başına açık ve
sessiz PDR, katlanmış ızgara profili, evre sızıntısı. Gerekçe
`arsiv/teshis/faz4_kapanis_2026-09-30/evre_cizelgeli_oneri.md`.

Metrikler koşu bittikten sonra paket defteri ve rota defterinden hesaplanır.
"""

from __future__ import annotations

import math
from statistics import NormalDist

from sim2.cekirdek.degismezler import dogrula
from typing import Mapping

from sim2.olcum.paket_defteri import PaketDefteri, SinifGorunumu
from sim2.olcum.rota_olaylari import RotaDefteri

__all__ = ["IZGARA_ADIMI_S", "PENCERE_S", "ALFA", "BANT_SE_KATI",
           "Evreler", "evre_sozlugu"]

# AODV HELLO_INTERVAL = 1 000 ms (RFC 3561).
IZGARA_ADIMI_S: float = 1.0

# OLSR TOP_HOLD_TIME = 3 × TC_INTERVAL = 15 s (RFC 3626).
PENCERE_S: float = 15.0

# Tek anlamlılık düzeyi (`v2/07` §18 Y10, `08` §05.3, `04` K-123); ön-kaydın
# (`06` §7) aile düzeyi hedefi.
ALFA: float = 0.05

# M3'ün bandı: iki yanlı `z(1 − α/2)` = 1,95996.
BANT_SE_KATI: float = NormalDist().inv_cdf(1.0 - ALFA / 2.0)


def _negatif_binom_esigi(ort: float, var: float, alfa: float) -> int:
    """P(X > k) ≤ alfa olan en küçük k; X negatif binom, ortalaması `ort`,
    varyansı `var`.

    Momentlerle `r = ort² / (var − ort)`, `p = ort / var`. `var ≤ ort` ise
    aşırı yayılım yoktur ve `_poisson_esigi(ort)` kullanılır. Olasılıklar log
    uzayında toplanır.
    """
    dogrula(ort >= 0.0 and var >= 0.0, "moment negatif olamaz")
    if var <= ort:
        return _poisson_esigi(ort, alfa)
    r = ort * ort / (var - ort)
    # `log1p` yalnız `kanal.py`deki PER gövdesinde kullanılır
    # (`test_TEK_per_govdesi_VAR`), burada `1 − p` doğrudan yazılır.
    log_p, log_q = math.log(ort / var), math.log((var - ort) / var)
    sabit = r * log_p - math.lgamma(r)
    birikim = 0.0
    k = 0
    while True:
        birikim += math.exp(sabit + math.lgamma(k + r) - math.lgamma(k + 1)
                            + k * log_q)
        if 1.0 - birikim <= alfa or k > 100_000:  # sonsuz döngüye karşı sınır
            return k
        k += 1


def _poisson_esigi(lam: float, alfa: float) -> int:
    """P(X > k) ≤ alfa olan en küçük k, X ~ Poisson(lam). `lam = 0` ise 0.

    M4 buraya 0 vermez: temiz evrede hiç beyan yoksa hız için üst güven sınırı
    kullanılır (`Evreler._sifir_gozlem_ust_siniri`, K-249).
    """
    dogrula(lam >= 0.0, "Poisson ortalaması negatif olamaz")
    if lam == 0.0:
        return 0
    terim = math.exp(-lam)
    birikim = terim
    k = 0
    while 1.0 - birikim > alfa:
        k += 1
        terim *= lam / k
        birikim += terim
        if k > 10_000:                     # sonsuz döngüye karşı sınır
            break
    return k


class Evreler:
    """Ölçüm penceresinin üç evresi ve üstünde tanımlı dört metrik.

    Sınırlar konfigden türer ve boşluk bırakmaz:

        TEMİZ       [ölçüm başı; T_j)
        ŞOK         [T_j; T_j + L)
        TOPARLANMA  [T_j + L; ölçüm sonu)
    """

    __slots__ = ("bas_s", "acilma_s", "bitis_s", "izgara_s", "pencere_s",
                 "cizelge", "_dogum", "_teslim", "_teslim_cift")

    def __init__(self, paket_defteri: PaketDefteri, bas_s: float,
                 acilma_s: float, bitis_s: float,
                 izgara_s: float = IZGARA_ADIMI_S,
                 pencere_s: float = PENCERE_S,
                 cizelge: tuple[float, float] | None = None) -> None:
        dogrula(bas_s <= acilma_s < bitis_s,
                f"açılma anı ölçüm penceresinde olmalı: "
                f"[{bas_s}; {bitis_s}) içinde {acilma_s}")
        dogrula(izgara_s > 0.0 and pencere_s > 0.0,
                "ızgara ve pencere pozitif olmalı")
        self.bas_s = bas_s
        self.acilma_s = acilma_s
        self.bitis_s = bitis_s
        self.izgara_s = izgara_s
        self.pencere_s = pencere_s
        if cizelge is not None:
            dogrula(cizelge[0] > 0.0 and cizelge[1] > 0.0,
                    f"çizelgede açık ve sessiz süre pozitif olmalı: {cizelge}")
        self.cizelge = cizelge
        # Doğum anları (payda) ve teslim edilenlerin doğum anları (pay); ikisi
        # aynı kümeden türer.
        self._dogum = sorted(d for _, _, d in paket_defteri.dogumlar())
        self._teslim = sorted(t.dogum_s for t in paket_defteri.kayitlar())
        self._teslim_cift = tuple((t.dogum_s, t.teslim_s)
                                  for t in paket_defteri.kayitlar())

    # --- yardımcı ---
    @staticmethod
    def _aralikta(sirali: list[float], a: float, b: float) -> int:
        from bisect import bisect_left
        return bisect_left(sirali, b) - bisect_left(sirali, a)

    def pdr(self, a: float, b: float) -> tuple[float | None, int]:
        """`[a; b)` aralığında doğan paketlerin teslim oranı ve payda. Payda 0
        ise oran `None`."""
        payda = self._aralikta(self._dogum, a, b)
        if payda == 0:
            return None, 0
        return self._aralikta(self._teslim, a, b) / payda, payda

    @staticmethod
    def _se(p1: float, n1: int, p2: float, n2: int) -> float:
        """İki oranın farkının standart hatası (Agresti-Caffo).

        Wald kestiricisi p = 1'de tam sıfır verir; karıştırıcısız kolda kâhin
        PDR'si 1,000 olduğu için kullanılamaz. Agresti-Caffo her örneğe bir
        başarı ve bir başarısızlık ekler. Band Wald'a göre biraz geniştir.
        """
        x1, x2 = p1 * n1, p2 * n2
        m1, m2 = n1 + 2, n2 + 2
        t1, t2 = (x1 + 1.0) / m1, (x2 + 1.0) / m2
        return math.sqrt(t1 * (1.0 - t1) / m1 + t2 * (1.0 - t2) / m2)

    def _kume_se(self) -> float | None:
        """TEMİZ ile tek bir `L` penceresinin PDR farkının kümelenmeye
        dayanıklı standart hatası: `s_L · √(1 + L/T)` (K-196).

        `s_L` temiz evredeki kayan pencerelerin (ızgara adımıyla, `[t; t+L)`
        temizin içinde) PDR'lerinin örneklem standart sapmasıdır. `L/T` temizin
        kendi kestirim hatasıdır. Temizde iki pencere yoksa `None` döner,
        yalnız Agresti-Caffo kullanılır.

        Kayan pencereler örtüştüğü için s_L'nin kendisi gürültülüdür. Temiz
        evre kümelenme süresinden kısaysa s_L küçük çıkar. Pencere ile temiz
        arasındaki ilinti yok sayılır; pozitifse band gereğinden geniştir.
        """
        uzunluk = self.acilma_s - self.bas_s
        pdrler: list[float] = []
        k = 0
        while True:
            t = self.bas_s + k * self.izgara_s
            if t + self.pencere_s > self.acilma_s:
                break
            p, _ = self.pdr(t, t + self.pencere_s)
            if p is not None:
                pdrler.append(p)
            k += 1
        if len(pdrler) < 2:
            return None
        ort = math.fsum(pdrler) / len(pdrler)
        s = math.sqrt(math.fsum((p - ort) ** 2 for p in pdrler)
                      / (len(pdrler) - 1))
        return s * math.sqrt(1.0 + self.pencere_s / uzunluk)

    def _fark_se(self, p1: float, n1: int, p2: float, n2: int,
                 kume: float | None) -> float:
        """M1 ve M3'ün hata payı: Agresti-Caffo ile kümelenmeye dayanıklı
        SE'nin büyüğü. Temizde PDR = 1 ise `s_L = 0`dır."""
        se = self._se(p1, n1, p2, n2)
        return se if kume is None else max(se, kume)

    def donemler(self, acik: bool) -> tuple[tuple[float, float], ...]:
        """Çizelgenin açık ya da sessiz dönemleri, `[T_j; ölçüm sonu)`na
        kırpılmış; son kısmi dönem dâhil. Çizelge yoksa boş."""
        if self.cizelge is None:
            return ()
        acik_s, sessiz_s = self.cizelge
        periyot = acik_s + sessiz_s
        cikti: list[tuple[float, float]] = []
        k = 0
        while self.acilma_s + k * periyot < self.bitis_s:
            t0 = self.acilma_s + k * periyot
            a, b = (t0, t0 + acik_s) if acik else (t0 + acik_s, t0 + periyot)
            a, b = min(a, self.bitis_s), min(b, self.bitis_s)
            if b > a:
                cikti.append((a, b))
            k += 1
        return tuple(cikti)

    def pdr_birlesim(self, araliklar) -> tuple[float | None, int]:
        """Birden çok aralıkta doğan paketlerin havuzlanmış teslim oranı."""
        payda = sum(self._aralikta(self._dogum, a, b) for a, b in araliklar)
        if payda == 0:
            return None, 0
        pay = sum(self._aralikta(self._teslim, a, b) for a, b in araliklar)
        return pay / payda, payda

    def izgara(self) -> tuple[float, ...]:
        """Açılmadan sonraki ızgara anları; pencere ölçüm sonunu aşmaz."""
        anlar: list[float] = []
        k = 0
        while True:
            t = self.acilma_s + k * self.izgara_s
            if t + self.pencere_s > self.bitis_s:
                break
            anlar.append(t)
            k += 1
        return tuple(anlar)

    # --- evreler ---
    @property
    def sok_araligi(self) -> tuple[float, float]:
        # Çizelgede ŞOK ilk açık dönemden taşmaz (`min(L, açık)`).
        uzunluk = (self.pencere_s if self.cizelge is None
                   else min(self.pencere_s, self.cizelge[0]))
        return (self.acilma_s, min(self.acilma_s + uzunluk, self.bitis_s))

    @property
    def toparlanma_araligi(self) -> tuple[float, float]:
        return (min(self.acilma_s + self.pencere_s, self.bitis_s),
                self.bitis_s)

    # --- metrikler ---
    def sok_derinligi(self) -> tuple[float | None, float | None]:
        """M1: `PDR(temiz) − PDR(şok)` ve farkın standart hatası.

        Darbenin sertliği ile ilk `L` saniyedeki toparlanmayı birlikte ölçer;
        `toparlanma_suresi` ile birlikte okunur. Pencere PDR'lerinin en küçüğü
        aşağı yanlı bir kestirici olduğu için burada kullanılmaz, teşhis olarak
        `en_dip()`tedir.
        """
        temiz, n_t = self.pdr(self.bas_s, self.acilma_s)
        sok, n_s = self.pdr(*self.sok_araligi)
        if temiz is None or sok is None:
            return None, None
        return temiz - sok, self._fark_se(temiz, n_t, sok, n_s,
                                          self._kume_se())

    def toparlanma_tamligi(self) -> float | None:
        """M2: `PDR(toparlanma) / PDR(temiz)`. 1'in üstündeki değer kırpılmaz.
        """
        temiz, _ = self.pdr(self.bas_s, self.acilma_s)
        # Çizelgede TOPARLANMA bütün sessiz dönemlerin birleşimidir (K-209).
        top, _ = (self.pdr(*self.toparlanma_araligi) if self.cizelge is None
                  else self.pdr_birlesim(self.donemler(acik=False)))
        if temiz is None or top is None or temiz == 0.0:
            return None
        return top / temiz

    def toparlanma_suresi(self) -> float | None:
        """M3: PDR'nin temizin `z(1−α/2)·SE` bandına döndüğü ilk an; dönmezse
        `None`.

        Band koşunun kendi paket sayımlarından hesaplanır, serbest bir eşik
        kullanılmaz. Gürültülü kolda band genişler ve "toparlandı" demek
        kolaylaşır; bu yüzden şok derinliğinin SE'si de sonuçta verilir.
        """
        # Çizelgede tanımsızdır (K-209): sessiz dönem `L`den uzun değil. Sebep
        # `toparlanma_suresi_tanimsiz` alanındadır.
        if self.cizelge is not None:
            return None
        temiz, n_t = self.pdr(self.bas_s, self.acilma_s)
        if temiz is None:
            return None
        kume = self._kume_se()
        for t in self.izgara():
            p, n = self.pdr(t, t + self.pencere_s)
            if p is None:
                continue
            if p >= temiz - BANT_SE_KATI * self._fark_se(temiz, n_t, p, n,
                                                         kume):
                return t - self.acilma_s
        return None

    def en_dip(self) -> tuple[float | None, int]:
        """Izgara üzerindeki en düşük pencere PDR'si ve pencere sayısı (yalnız
        teşhis).

        Kestirici aşağı yanlıdır ve yanlılığı pencere sayısına bağlıdır.
        """
        degerler = [p for p in (self.pdr(t, t + self.pencere_s)[0]
                                for t in self.izgara()) if p is not None]
        if not degerler:
            return None, 0
        return min(degerler), len(degerler)

    def tespit_gecikmesi(self, rota_defteri: RotaDefteri) -> float | None:
        """M4: beyan hızının temiz evredeki dağılımın kuyruğunu aştığı ilk an.

        Protokoller karıştırıcı olmadan da kopma beyan eder (sönümleme,
        hareket), bu yüzden açılmadan sonraki ilk beyan yetmez; boş hipotez
        aynı koşunun temiz evresinden kestirilir. Beyanlar kümelenebildiği için
        negatif binom kullanılır (K-196). Hiç beyan etmeyen protokolde `None`
        döner.
        """
        if rota_defteri.beyan_etmiyor:
            return None
        sirali = sorted(rota_defteri.beyan_anlari("kopma"))
        ort, var = self._kova_momentleri(sirali)
        if ort == 0.0:
            # Temizde hiç beyan yoksa hız 0 alınmaz, sıfır gözlemle uyumlu üst
            # sınır kullanılır (Poisson, var = ort; K-249).
            ort = var = self._sifir_gozlem_ust_siniri()
        # Bonferroni: eşik pencere başına `α / taranan pencere`. Tek pencerenin
        # α'sı ~170 pencerede aile düzeyi yanlış alarmı %37-70'e çıkarırdı
        # (`kalibrasyon/anlamlilik_sabitleri.py`). Çizelgede tarama ilk açık
        # dönemle sınırlıdır (K-209).
        son = (self.bitis_s if self.cizelge is None
               else min(self.acilma_s + self.cizelge[0], self.bitis_s))
        taranan = max(int((son - self.acilma_s) / self.izgara_s), 1)
        esik = _negatif_binom_esigi(ort, var, ALFA / taranan)
        k = 1
        while True:
            t = self.acilma_s + k * self.izgara_s
            if t > son:
                return None
            if self._aralikta(sirali, t - self.izgara_s, t) > esik:
                return t - self.acilma_s
            k += 1

    def cizelge_teshisi(self) -> dict[str, object]:
        """Çizelgeli satırın betimleyici teşhisi (K-209).

        Çevrim başına açık ve sessiz PDR, katlanmış ızgara profili (çevrimler
        özdeş varsayılıp havuzlanır) ve evre sızıntısı: teslim edilen
        paketlerden doğduğu evreden başka evrede teslim edilenlerin oranı.
        """
        acik_s, sessiz_s = self.cizelge
        periyot = acik_s + sessiz_s
        acik, sessiz = self.donemler(True), self.donemler(False)
        cevrim = []
        for i, a in enumerate(acik):
            s_ = sessiz[i] if i < len(sessiz) else None
            cevrim.append([self.pdr(*a)[0],
                           None if s_ is None else self.pdr(*s_)[0]])
        kova = round(periyot / self.izgara_s)
        profil = []
        for j in range(kova):
            araliklar = []
            k = 0
            while True:
                a = self.acilma_s + k * periyot + j * self.izgara_s
                if a >= self.bitis_s:
                    break
                araliklar.append((a, min(a + self.izgara_s, self.bitis_s)))
                k += 1
            profil.append(self.pdr_birlesim(araliklar)[0])

        def evre(t: float) -> str | None:
            if t < self.acilma_s:
                return None
            return "acik" if (t - self.acilma_s) % periyot < acik_s else "sessiz"
        sayilan = [(evre(d), evre(t)) for d, t in self._teslim_cift
                   if self.acilma_s <= d < self.bitis_s]
        sizinti = (sum(1 for a, b in sayilan if a != b) / len(sayilan)
                   if sayilan else None)
        return {"evre_cevrim_pdr": cevrim, "evre_katli_profil": profil,
                "evre_sizinti": sizinti}

    def _sifir_gozlem_ust_siniri(self) -> float:
        """Temiz evrede sıfır beyan varken kova başına hızın tek yanlı (1 − α)
        üst güven sınırı: `−ln α / n` (Poisson, n = temiz evrenin kova sayısı).

        100 kovada λ ≈ 0,030 ve eşik 2'dir; bir saniyede en az üç beyan tespit
        sayılır.
        """
        n = max((self.acilma_s - self.bas_s) / self.izgara_s, 1.0)
        return -math.log(ALFA) / n

    def _kova_momentleri(self, sirali: list[float]) -> tuple[float, float]:
        """TEMİZ evrenin ızgara kovalarındaki beyan sayısının ortalaması ve
        örneklem varyansı (n − 1).

        Yalnız tam kovalar sayılır. İki tam kova yoksa varyans kestirilemez,
        varyans = ortalama döner (Poisson).
        """
        tam = int((self.acilma_s - self.bas_s) / self.izgara_s + 1e-9)
        if tam < 2:
            temiz_sayi = self._aralikta(sirali, self.bas_s, self.acilma_s)
            kova_sayisi = max((self.acilma_s - self.bas_s) / self.izgara_s,
                              1.0)
            ort = temiz_sayi / kova_sayisi
            return ort, ort
        sayimlar = [self._aralikta(sirali, self.bas_s + i * self.izgara_s,
                                   self.bas_s + (i + 1) * self.izgara_s)
                    for i in range(tam)]
        ort = math.fsum(sayimlar) / tam
        var = math.fsum((c - ort) ** 2 for c in sayimlar) / (tam - 1)
        return ort, var


def evre_sozlugu(paket_defteri: PaketDefteri, rota_defteri: RotaDefteri,
                 bas_s: float, acilma_s: float, bitis_s: float,
                 gecikme_p99_s: float | None = None,
                 izgara_s: float = IZGARA_ADIMI_S,
                 pencere_s: float = PENCERE_S,
                 cizelge: tuple[float, float] | None = None,
                 akis_siniflari: Mapping[int, str] | None = None
                 ) -> dict[str, object]:
    """Sonuç satırına giren evre metrikleri.

    Karıştırıcısız kolda da hesaplanır; metriklerin orada sıfıra yakın çıkması
    beklenir (G1).
    """
    e = Evreler(paket_defteri, bas_s, acilma_s, bitis_s, izgara_s, pencere_s,
                cizelge)
    derinlik, derinlik_se = e.sok_derinligi()
    # Çizelgede en dip, açık ve sessizi karıştıran pencerelerden oluşurdu;
    # verilmez.
    dip, dip_pencere = e.en_dip() if cizelge is None else (None, 0)
    temiz, temiz_n = e.pdr(bas_s, acilma_s)
    sok, sok_n = e.pdr(*e.sok_araligi)
    top, top_n = e.pdr(*e.toparlanma_araligi)
    cikti: dict[str, object] = {
        "evre_izgara_s": izgara_s,
        "evre_pencere_s": pencere_s,
        "evre_acilma_s": acilma_s,
        "pdr_temiz": temiz, "pdr_temiz_n": temiz_n,
        "pdr_sok": sok, "pdr_sok_n": sok_n,
        "pdr_toparlanma": top, "pdr_toparlanma_n": top_n,
        "sok_derinligi": derinlik,
        "sok_derinligi_se": derinlik_se,
        "toparlanma_tamligi": e.toparlanma_tamligi(),
        "toparlanma_suresi_s": e.toparlanma_suresi(),
        "tespit_gecikmesi_s": e.tespit_gecikmesi(rota_defteri),
        # Teşhis; yanlılığı pencere sayısına bağlı.
        "en_dip_pdr": dip,
        "en_dip_pencere_sayisi": dip_pencere,
        # G4: doğum anına göre kovalamanın bulanıklığı. 1'i aşarsa evre atfetme
        # kuralı geçersizdir.
        "bulaniklik_orani": (None if gecikme_p99_s is None
                             else gecikme_p99_s / izgara_s),
    }
    if cizelge is not None:
        # Yalnız çizelgeli satırda.
        acik_p, acik_n = e.pdr_birlesim(e.donemler(acik=True))
        sessiz_p, sessiz_n = e.pdr_birlesim(e.donemler(acik=False))
        cikti.update({
            "evre_cizelge_s": list(cizelge),
            "pdr_acik": acik_p, "pdr_acik_n": acik_n,
            "pdr_sessiz": sessiz_p, "pdr_sessiz_n": sessiz_n,
            "toparlanma_suresi_tanimsiz": "cizelgeli",
            # M1 ve M2 bütün evre toplamlarıdır; ölçüt p99 < açık süre.
            "bulaniklik_orani_evre": (None if gecikme_p99_s is None
                                      else gecikme_p99_s / cizelge[0]),
            **e.cizelge_teshisi(),
        })
        # Birincil metrik yalnız telemetridir (K-257). Sınıf başına açık ve
        # sessiz dönem oranları aynı çizelgeyle, defterin sınıfa süzülmüş
        # görünümünden (`SinifGorunumu`) hesaplanır. Bütün trafiğin `pdr_acik`ı
        # ikincildir. Eşler arası desende sınıf yoktur.
        if akis_siniflari is not None:
            for sinif in sorted(set(akis_siniflari.values())):
                akislar = frozenset(a for a, s in akis_siniflari.items()
                                    if s == sinif)
                es = Evreler(SinifGorunumu(paket_defteri, akislar), bas_s,
                             acilma_s, bitis_s, izgara_s, pencere_s, cizelge)
                a_p, a_n = es.pdr_birlesim(es.donemler(acik=True))
                s_p, s_n = es.pdr_birlesim(es.donemler(acik=False))
                cikti.update({
                    f"pdr_acik_{sinif}": a_p, f"pdr_acik_{sinif}_n": a_n,
                    f"pdr_sessiz_{sinif}": s_p,
                    f"pdr_sessiz_{sinif}_n": s_n,
                })
    return cikti
