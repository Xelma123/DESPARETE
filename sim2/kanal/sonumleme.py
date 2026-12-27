"""Hızlı sönümleme: Rician, parça başına, zaman korelasyonlu, durumsuz.

AR(1) (`h_k = ρ·h_{k−1} + …`) durum tutar; öyle yazılsaydı kanal dizisi
protokolün kaç kez çektiğine bağlı olur ve kollar aynı tohumda farklı kanal
görürdü. Bunun yerine hash'lenmiş yenilikler üzerinde FIR süzgeci kullanılır:

    h_k = c · Σ_{m=0}^{M−1} ρ^m · w_{k−m}
    w_n = normal_cekimi("sonumleme_i" | "sonumleme_q", tohum, i, j, n)
    ρ   = exp(−Δt / T_c)
    c   = 1 / √(Σ_{m=0}^{M−1} ρ^{2m})        varyansı 1 yapar

`k` mutlak zamandan türer (`k = ⌊t/Δt⌋`), `w` yalnız `(bağ, indeks)`e bağlıdır.
İstatistiği AR(1) ile aynıdır, aynı tohumda her protokol aynı sönümleme izini
görür. `√(1−ρ²)` ile ölçeklemek yalnız M → ∞ için doğru olduğundan `c`
kullanılır. M·Δt'den uzun gecikmelerde otokorelasyon kesilir (~12 ms, birkaç
çerçeve).

Parça süresi T_c / 4'tür. Referans dünyada en büyük bağıl hız 2 × 120 km/h =
66,7 m/s, T_c = 0,423·λ/v ≈ 0,78 ms, parça 190 µs (`kokenler.py`). Kanal bir
çerçeve süresince birkaç kez değişir.

İki üreteç vardır (`Konfig.sonumleme_uretec`, K-198). `"tekil"`: her `w_n` bir
blake2b özeti (`normal_cekimi`), eski dünya bunu kullanır. `"blok"`: bağ başına
bir blake2b anahtarı, `w_n` SplitMix64'ün `n`inci çıktısından
(`rng.normal_dizisi`), 64'lük bloklar numpy ile; referans dünya bunu kullanır.
Formül, ρ, M ve `c` aynıdır; dağılım aynı, sayılar farklıdır.

Statik kolda sönümleme donar (bağ başına kalıcı tek çekim): hareket yoksa
Doppler yoktur ve saçıcıların hareketi modellenmez. Statik kolun tek tohumu bu
yüzden sönümleme gerçekleşmesine çok duyarlıdır (K-198).
"""

from __future__ import annotations

import math

import numpy as np

from sim2.cekirdek.degismezler import dogrula
from sim2.cekirdek.rng import blok_anahtari, normal_cekimi, normal_dizisi
from sim2.dunya.topoloji import Topoloji
from sim2.kanal.yayilim import ISIK_HIZI
from sim2.yapilandirma.konfig import Konfig

__all__ = ["FIR_EN_COK_KATSAYI", "BAGIL_HIZ_TABANI_MS", "YENILIK_ONBELLEK_SINIRI",
           "AGIRLIK_ONBELLEK_SINIRI", "BLOK_BOYU", "PENCERE_ONBELLEK_SINIRI",
           "Sonumleme"]

# FIR kesme sınırı. Marjinal varyans `c` ile düzeltildiği için sönümlemenin
# derinliğini değil, korelasyonun ne kadar uzağa taşındığını belirler: 64 × 240
# µs = 15,4 ms ≈ 7 çerçeve.
FIR_EN_COK_KATSAYI: int = 64

# Bağıl hız tabanı. Sıfıra giden hız T_c'yi sonsuza götürür ve M'yi büyütür.
# Taban Doppler hızına uygulanır (`tutarlilik_suresi_s`); orada hız ~32 m/s
# olduğu için nadiren etkilidir.
BAGIL_HIZ_TABANI_MS: float = 1.0

# Yenilik önbelleğinin sınırı. Hareketli kolda önbellek saniyede yaklaşık 400
# 000 girdi biriktirir (girdi başına ~190 bayt); sınırsız hâli 350 s'lik koşuda
# ~25 GB isterdi.
#
# Sınır sonucu değiştirmez: `_yenilik` saf bir fonksiyonun memo'sudur, atılan
# girdi yeniden hesaplanır. Üç senaryoda ve üç sınırda (1 000 000, 250 000, 100
# 000) sonuç satırı sınırsız hâlle birebir aynı çıktı. Dolunca tamamen
# boşaltılır; ıskalama artışı 250 000'de %0,36'dır.
#
# Önbellek koşum başınadır: anahtar tohumu içermediği için koşumlar arasında
# paylaşılamaz. Sınırın yetip yetmediği her koşuda raporlanır
# (`onbellek_raporu`).
#
# Üretici: `python kalibrasyon/sonumleme_onbellegi.py`
YENILIK_ONBELLEK_SINIRI: int = 250_000

# FIR ağırlık önbelleğinin tavanı; yalnız hızı etkiler. Girdi başına en çok 64
# kayan nokta.
AGIRLIK_ONBELLEK_SINIRI: int = 20_000

# Blok üreteci (K-198). Yenilikler `BLOK_BOYU`luk bloklarla üretilir. Blok
# `b`nin penceresi `[bB − B; bB + B)` indekslerini tutar; `k`de biten her FIR
# penceresi (en çok `B` dokunuş, `k ∈ [bB; bB + B)`) tek bir pencerenin içinde
# kalır. Bunun için blok boyu FIR sınırına eşit olmalıdır.
BLOK_BOYU: int = FIR_EN_COK_KATSAYI

# Pencere önbelleğinin tavanı; yalnız hızı etkiler. Girdi ~2,3 KB (I ve Q × 2B
# kayan nokta), tavanda ~46 MB.
PENCERE_ONBELLEK_SINIRI: int = 20_000


class Sonumleme:
    """Rician sönümleme. Saf ve durumsuz; memo yalnız hızlandırır."""

    __slots__ = ("konfig", "topoloji", "_lambda", "_dt", "_acik",
                 "_k_lin", "_los", "_dagilan", "_memo", "_donuk",
                 "_sinir", "_tahliye", "_olcek", "_agirlik", "_blok",
                 "_pencereler", "_bag_anahtari", "_pencere_sinir", "_usler")

    def __init__(self, konfig: Konfig, topoloji: Topoloji) -> None:
        dogrula(konfig.sonumleme_parca_suresi_s > 0.0,
                "parça süresi pozitif olmalı")
        self.konfig = konfig
        self.topoloji = topoloji
        self._lambda = ISIK_HIZI / konfig.frekans_hz
        self._dt = konfig.sonumleme_parca_suresi_s
        # Doppler tam ölçek hızından hesaplanır (`tutarlilik_suresi_s`).
        self._olcek = konfig.olcek
        self._acik = konfig.sonumleme_acik
        # Rician K: doğrudan görüş bileşeninin dağılan bileşene oranı.
        self._k_lin = 10.0 ** (konfig.rician_k_db / 10.0)
        self._los = math.sqrt(self._k_lin / (self._k_lin + 1.0))
        self._dagilan = math.sqrt(1.0 / (2.0 * (self._k_lin + 1.0)))
        # Hareketsiz kolda sönümleme donar (modül başlığı).
        self._donuk = not topoloji.hareketli
        # (alan, i, j, indeks) → yenilik. Saf memo, koşum başına ve sınırlı
        # (`YENILIK_ONBELLEK_SINIRI`).
        self._memo: dict[tuple[str, int, int, int], float] = {}
        self._sinir = YENILIK_ONBELLEK_SINIRI
        self._tahliye = 0
        # (ρ, M) → (ağırlıklar, √Σ ağırlık²), `_fir`in ağırlıkları.
        self._agirlik: dict[tuple[float, int], tuple[tuple[float, ...],
                                                      float]] = {}
        # Blok üreteci (K-198). (i, j, blok) → (2, 2B) pencere [I; Q]; (i, j) →
        # (2, 1) uint64 anahtar. İkisi de koşum başınadır.
        self._blok = konfig.sonumleme_uretec == "blok"
        self._pencereler: dict[tuple[int, int, int], np.ndarray] = {}
        self._bag_anahtari: dict[tuple[int, int], np.ndarray] = {}
        self._pencere_sinir = PENCERE_ONBELLEK_SINIRI
        # FIR ağırlıklarının üsleri, artan indeks sırasıyla: `k − m + 1 … k`
        # indeksinin ağırlığı `ρ^(m−1) … ρ^0`, yani `_usler[B − m:]`.
        self._usler = np.arange(BLOK_BOYU - 1, -1, -1, dtype=np.float64)

    # --- yardımcı ---
    def bagil_hiz_ms(self, i: int, j: int, t_s: float) -> float:
        """Bağın anlık bağıl hız büyüklüğü (Doppler için)."""
        # Yanal hareket de Doppler yayılımı üretir; yalnız menzil değişimi
        # sayılmaz.
        h = 1e-3
        a0 = self.topoloji.konum(i, t_s)
        b0 = self.topoloji.konum(j, t_s)
        a1 = self.topoloji.konum(i, t_s + h)
        b1 = self.topoloji.konum(j, t_s + h)
        vx = ((a1.x - a0.x) - (b1.x - b0.x)) / h
        vy = ((a1.y - a0.y) - (b1.y - b0.y)) / h
        vz = ((a1.z - a0.z) - (b1.z - b0.z)) / h
        return math.sqrt(vx * vx + vy * vy + vz * vz)

    def tutarlilik_suresi_s(self, i: int, j: int, t_s: float) -> float:
        """T_c = 0,423 / f_d,  f_d = v / λ.  v tam ölçek hızıdır.

        Simülatör 1:`olcek` geometrik ölçek modelidir: mesafe ve hız
        ölçeklenir, 2,4 GHz'in dalga boyu ölçeklenemez. Ölçekli hız
        kullanılsaydı sönümleme `olcek` kat yavaşlar ve kanal çerçeve boyunca
        donardı:

            ölçekli hız (0,64 m/s) : T_c 83,1 ms, çerçeve/T_c 0,03
            tam ölçek  (31,8 m/s)  : T_c  1,66 ms, çerçeve/T_c 1,35

        Böylece kanalın çerçeveye göre değişim hızı korunur; sönümlemenin
        mutlak zaman ölçeği korunmaz.
        """
        v = max(self.bagil_hiz_ms(i, j, t_s) * self._olcek,
                BAGIL_HIZ_TABANI_MS)
        return 0.423 * self._lambda / v

    def _yenilik(self, alan: str, i: int, j: int, indeks: int) -> float:
        """Bir yeniliğin değeri. Önbellek dolunca boşaltılır, değer yeniden
        hesaplanır."""
        anahtar = (alan, i, j, indeks)
        deger = self._memo.get(anahtar)
        if deger is None:
            if len(self._memo) >= self._sinir:
                self._memo.clear()
                self._tahliye += 1
            deger = normal_cekimi(alan, self.konfig.tohum, i, j, indeks)
            self._memo[anahtar] = deger
        return deger

    def onbellek_raporu(self) -> dict[str, int]:
        """Önbellek teşhisi; yalnız rapora girer.

        `iskalama_tahmini` tahliye başına tavan kadar ıskalama varsayar ve
        kalan girdiyi ekler (gerçek değerden %0,4 sapar). Tam sayım %11 CPU
        isterdi.
        """
        if self._blok:
            # Blok kipinde aynı dört alan pencere önbelleğini anlatır (K-198).
            return {"sinir": self._pencere_sinir, "tahliye": self._tahliye,
                    "girdi": len(self._pencereler),
                    "iskalama_tahmini": self._tahliye * self._pencere_sinir
                    + len(self._pencereler)}
        return {"sinir": self._sinir, "tahliye": self._tahliye,
                "girdi": len(self._memo),
                "iskalama_tahmini": self._tahliye * self._sinir
                + len(self._memo)}

    def _agirliklar(self, ro: float, m: int
                    ) -> tuple[tuple[float, ...], float]:
        """FIR ağırlıkları `ρ^adım` ve `√Σ ağırlık²` (saf memo).

        Ağırlık ardışık çarpımla üretilir, kare toplamı aynı sırayla birikir;
        memo'suz hesapla aynı kayan nokta sayılarını verir.
        """
        anahtar = (ro, m)
        a = self._agirlik.get(anahtar)
        if a is None:
            agirliklar = []
            agirlik = 1.0
            kare = 0.0
            for _ in range(m):
                agirliklar.append(agirlik)
                kare += agirlik * agirlik
                agirlik *= ro
            if len(self._agirlik) >= AGIRLIK_ONBELLEK_SINIRI:
                self._agirlik.clear()
            a = self._agirlik[anahtar] = (tuple(agirliklar), math.sqrt(kare))
        return a

    def _fir(self, alan: str, i: int, j: int, k: int, ro: float, m: int
             ) -> float:
        # Önbellek isabetinde `_yenilik` çağrısı atlanır. Toplam aynı
        # ağırlıklarla aynı sırada birikir.
        agirliklar, kok = self._agirliklar(ro, m)
        al = self._memo.get
        toplam = 0.0
        for adim in range(m):
            deger = al((alan, i, j, k - adim))
            if deger is None:
                deger = self._yenilik(alan, i, j, k - adim)
            toplam += agirliklar[adim] * deger
        return toplam / kok

    def _pencere(self, i: int, j: int, blok: int) -> np.ndarray:
        """`(2, 2B)` pencere: I ve Q yenilikleri, indeks `[blok·B − B; blok·B +
        B)` (K-198). Saf memo."""
        anahtar = (i, j, blok)
        p = self._pencereler.get(anahtar)
        if p is None:
            bag = self._bag_anahtari.get((i, j))
            if bag is None:
                tohum = self.konfig.tohum
                bag = self._bag_anahtari[(i, j)] = np.array(
                    [[blok_anahtari("sonumleme_i", tohum, i, j)],
                     [blok_anahtari("sonumleme_q", tohum, i, j)]],
                    dtype=np.uint64)
            if len(self._pencereler) >= self._pencere_sinir:
                self._pencereler.clear()
                self._tahliye += 1
            p = self._pencereler[anahtar] = normal_dizisi(
                bag, blok * BLOK_BOYU - BLOK_BOYU, 2 * BLOK_BOYU)
        return p

    def _fir_blok(self, i: int, j: int, k: int, ro: float, m: int
                  ) -> tuple[float, float]:
        """`_fir`in blok karşılığı, I ve Q birlikte (K-198).

        `h_k = c · Σ_{a<m} ρ^a · w_{k−a}`, `c = 1/√Σ ρ^{2a}`. `c` kapalı
        formdan hesaplanır: `(1 − ρ^{2m}) / (1 − ρ²)`; ρ = 0'da 1.
        """
        blok = k // BLOK_BOYU
        p = self._pencere(i, j, blok)
        bas = k - m + 1 - (blok * BLOK_BOYU - BLOK_BOYU)
        h = p[:, bas:bas + m] @ (ro ** self._usler[BLOK_BOYU - m:])
        kok = (1.0 if ro == 0.0 else
               math.sqrt((1.0 - ro ** (2 * m)) / (1.0 - ro * ro)))
        return float(h[0]) / kok, float(h[1]) / kok

    # --- ana API ---
    def guc_kazanci(self, i: int, j: int, t_s: float) -> float:
        """`|g|²`: ortalaması 1 olan Rician güç kazancı.

        K → ∞'da 1'e gider, K = 0'da Rayleigh olur.
        """
        if not self._acik:
            return 1.0
        alt, ust = (i, j) if i <= j else (j, i)
        if self._donuk:
            k = 0
            ro = 0.0                       # tek çekim, zamanla değişmez
            m = 1
        else:
            k = int(math.floor(t_s / self._dt))
            tc = self.tutarlilik_suresi_s(alt, ust, t_s)
            ro = math.exp(-self._dt / tc)
            m = FIR_EN_COK_KATSAYI if ro >= 1.0 else min(
                FIR_EN_COK_KATSAYI,
                max(1, math.ceil(math.log(0.01) / (2.0 * math.log(ro)))))
        if self._blok:
            hi, hq = self._fir_blok(alt, ust, k, ro, m)
        else:
            hi = self._fir("sonumleme_i", alt, ust, k, ro, m)
            hq = self._fir("sonumleme_q", alt, ust, k, ro, m)
        gi = self._los + self._dagilan * hi
        gq = self._dagilan * hq
        return gi * gi + gq * gq

    def karistirici_kazanci(self, kimlik: int, dugum: int, t_s: float,
                            bagil_hiz_ms: float) -> float:
        """Karıştırıcı ile düğüm arasındaki bağın Rician kazancı (K-176).

        Düğüm bağıyla aynı model ve aynı hash alanları kullanılır. Bağıl hızı
        çağıran verir; anahtarın ilk üyesi negatif karıştırıcı kimliğidir. İki
        uç da duruyorsa kanal donar.
        """
        if not self._acik:
            return 1.0
        if self._donuk and bagil_hiz_ms == 0.0:
            k, ro, m = 0, 0.0, 1
        else:
            k = int(math.floor(t_s / self._dt))
            v = max(bagil_hiz_ms * self._olcek, BAGIL_HIZ_TABANI_MS)
            ro = math.exp(-self._dt / (0.423 * self._lambda / v))
            m = FIR_EN_COK_KATSAYI if ro >= 1.0 else min(
                FIR_EN_COK_KATSAYI,
                max(1, math.ceil(math.log(0.01) / (2.0 * math.log(ro)))))
        if self._blok:
            hi, hq = self._fir_blok(kimlik, dugum, k, ro, m)
        else:
            hi = self._fir("sonumleme_i", kimlik, dugum, k, ro, m)
            hq = self._fir("sonumleme_q", kimlik, dugum, k, ro, m)
        gi = self._los + self._dagilan * hi
        gq = self._dagilan * hq
        return gi * gi + gq * gq

    def parca_sinirlari(self, bas_s: float, sure_s: float) -> tuple[float, ...]:
        """Çerçeveyi sönümleme ızgarasına göre parçalara böler.

        Kanal bir çerçeve süresince ortancada 1,06, p95'te 1,98 kez değişir.
        Dönen sınırlar `[bas, …, bas+süre]`dir; girişim olayları sonradan
        `Girisim.parca_sinirlari`nda eklenir.
        """
        dogrula(sure_s > 0.0, "çerçeve süresi pozitif olmalı")
        bitis = bas_s + sure_s
        sinirlar = [bas_s]
        ilk = int(math.floor(bas_s / self._dt)) + 1
        kenar = ilk * self._dt
        while kenar < bitis:
            sinirlar.append(kenar)
            kenar += self._dt
        sinirlar.append(bitis)
        return tuple(sinirlar)

    def parca_sayisi(self, sure_s: float) -> int:
        return len(self.parca_sinirlari(0.0, sure_s)) - 1
