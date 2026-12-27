"""Kanal: PER hesabı ve SINR izi.

Kâhin ile gerçek alım aynı `Kanal.per(cerceve, sinr_izi)` gövdesini kullanır;
fark yalnız izin uzunluğundadır:

    kâhin        : ((hataya_acik_bit, sinr),)                    tek parça
    gerçek alım  : ((bit₁, sinr₁), (bit₂, sinr₂), …)             çok parça

Parçalı PER sabit γ'da tek parçalı hesaba cebirsel olarak eşittir (`Σ bit_k =
hataya_acik_bit`):

    PER = 1 − Π_k (1 − BER(γ_k))^(bit_k)

Bit paylaşımı süreye göre yapılır, önbelgeye gövde biti düşmez.

2 Mb/s'te DQPSK kullanılır (DBPSK 1 Mb/s'in modülasyonudur):

    Pb = Q₁(a, b) − ½·I₀(ab)·e^(−(a²+b²)/2)
    a = √(2γ(1 − 1/√2)),   b = √(2γ(1 + 1/√2))

Q₁ Marcum-Q, I₀ değiştirilmiş Bessel fonksiyonudur; ikisi scipy'den alınır,
sürümü `ortam_ozeti()` sonuç satırına yazar.
"""

from __future__ import annotations

import math
from typing import Sequence

import numpy as np
from scipy.special import i0e  # type: ignore[import-untyped]
from scipy.stats import ncx2  # type: ignore[import-untyped]

from sim2.cekirdek.degismezler import dogrula
from sim2.dunya.topoloji import Topoloji
from sim2.kanal.cerceve import Cerceve
from sim2.kanal.girisim import Girisim, Ortam
from sim2.kanal.karistirici import karistirici_kur
from sim2.kanal.sonumleme import Sonumleme
from sim2.kanal.tehdit import tehdit_tanimlari
from sim2.kanal.yayilim import Yayilim
from sim2.yapilandirma.konfig import Konfig

__all__ = ["MODULASYONLAR", "cerceve_per", "ber_dbpsk", "ber_dqpsk",
           "ber_dbpsk_dizi", "ber_dqpsk_dizi", "Kanal"]

MODULASYONLAR: tuple[str, ...] = ("dbpsk", "dqpsk", "cck")

_KOK_YARIM = math.sqrt(0.5)


def ber_dbpsk(sinr_lin: float) -> float:
    """Eşevresiz DBPSK, 802.11b'nin 1 Mb/s modülasyonu: Pb = ½·e^(−γ)."""
    if sinr_lin <= 0.0:
        return 0.5
    return 0.5 * math.exp(-sinr_lin)


def ber_dqpsk_dizi(sinr_lin: Sequence[float]) -> "np.ndarray":
    """Diferansiyel eşevresiz QPSK, 802.11b'nin 2 Mb/s modülasyonu.

        Pb = Q₁(a,b) − ½·I₀(ab)·e^(−(a²+b²)/2)

    `I₀(ab)·e^(−(a²+b²)/2)` büyük γ'da taşar. `i0e(x) = I₀(x)·e^(−x)` ile
    çarpım `i0e(ab)·e^(−(a−b)²/2)` biçiminde hesaplanır.

    Dizi üzerinde çalışır, çünkü `ncx2.sf`in çağrı başına sabit maliyeti
    yüksektir ve bir SINR izinde ortalama 6,6 parça vardır.
    """
    g = np.asarray(sinr_lin, dtype=float)
    cikti = np.full(g.shape, 0.5)
    gecerli = g > 0.0
    if not gecerli.any():
        return cikti
    gm = g[gecerli]
    a = np.sqrt(2.0 * gm * (1.0 - _KOK_YARIM))
    b = np.sqrt(2.0 * gm * (1.0 + _KOK_YARIM))
    marcum = ncx2.sf(b * b, 2, a * a)
    duzeltme = 0.5 * i0e(a * b) * np.exp(-0.5 * (a - b) ** 2)
    cikti[gecerli] = np.clip(marcum - duzeltme, 0.0, 0.5)
    return cikti


def ber_dqpsk(sinr_lin: float) -> float:
    """Tek bir SINR için DQPSK BER (`ber_dqpsk_dizi`yi çağırır)."""
    return float(ber_dqpsk_dizi((sinr_lin,))[0])


def ber_dbpsk_dizi(sinr_lin: Sequence[float]) -> list[float]:
    """DBPSK'nın dizi sürümü. `math.exp` ucuz olduğu için vektörleştirilmez,
    sonuç skaler sürümle birebir aynı kalır."""
    return [ber_dbpsk(g) for g in sinr_lin]


# CCK, 5,5 ve 11 Mb/s (K-177). ns-3 `DsssErrorRateModel`in GSL sürümü izlenir
# (G1, Pursley ve Royster). 5,5 Mb/s: Eb/N0 = SINR·4, 16'lık sembol hatası
# SEP₁₆(2·Eb/N0), başarı (1 − SEP)^(bit/4). 11 Mb/s: Eb/N0 = SINR·2, SEP₂₅₆ = 1
# − (1 − SEP₁₆(2·Eb/N0))², başarı (1 − SEP₂₅₆)^(bit/8). İkisi de bit başına
# aynı biçime iner:
#     b = 1 − (1 − SEP₁₆(2·Eb/N0))^(1/4)
# Fark yalnız Eb/N0 çarpanındadır (×4, ×2) ve çerçeveden gelir.
#     SEP₁₆(e) = 1 − ∫_{−β}^{∞} (2Φ(x+β) − 1)^7 φ(x) dx ,  β = √(2e)
# Sayısal kararlılık için Φ(−β) + ∫ [1 − (1 − 2Q(x+β))^7] φ(x) dx biçiminde
# log-ızgarada bir kez hesaplanır ve aradeğerlenir. Doğrudan integralle
# örtüşmesini bir test denetler.
_SEP16_LOG_E = np.linspace(-3.0, 2.5, 1101)
_sep16_log: "np.ndarray | None" = None


def _sep16_tablosu() -> "np.ndarray":
    global _sep16_log
    if _sep16_log is None:
        from scipy.integrate import quad  # type: ignore[import-untyped]
        from scipy.special import ndtr  # type: ignore[import-untyped]
        kok_2pi = math.sqrt(2.0 * math.pi)
        degerler = []
        for le in _SEP16_LOG_E:
            b = math.sqrt(2.0 * 10.0 ** le)

            def f(x: float, b: float = b) -> float:
                q = float(ndtr(-(x + b)))
                return (-math.expm1(7.0 * math.log1p(-2.0 * q))
                        * math.exp(-0.5 * x * x) / kok_2pi)
            ic, _ = quad(f, -b, np.inf, epsabs=0.0, epsrel=1e-10, limit=200)
            degerler.append(max(float(ndtr(-b)) + ic, 1e-300))
        _sep16_log = np.log(np.array(degerler))
    return _sep16_log


def sep16(e: "np.ndarray") -> "np.ndarray":
    """SEP₁₆, tablodan log-ızgarada doğrusal aradeğerleme ile."""
    return np.exp(np.interp(np.log10(e), _SEP16_LOG_E, _sep16_tablosu()))


def ber_cck_dizi(ebn0: Sequence[float]) -> "np.ndarray":
    """CCK'nın bit başına eşdeğer hatası."""
    g = np.asarray(ebn0, dtype=float)
    cikti = np.full(g.shape, 0.5)
    gecerli = g > 0.0
    if gecerli.any():
        sep = sep16(2.0 * g[gecerli])
        cikti[gecerli] = np.clip(-np.expm1(0.25 * np.log1p(-sep)), 0.0, 0.5)
    return cikti


_BER = {"dbpsk": ber_dbpsk_dizi, "dqpsk": ber_dqpsk_dizi,
        "cck": ber_cck_dizi}


class Kanal:
    """Kanalın giriş noktası: PER, SINR izi, karıştırıcı."""

    __slots__ = ("konfig", "topoloji", "yayilim", "sonumleme", "ortam",
                 "girisim", "karistirici", "_ber")

    def __init__(self, konfig: Konfig, topoloji: Topoloji,
                 ortam: Ortam | None = None) -> None:
        if konfig.modulasyon not in MODULASYONLAR:
            raise ValueError(
                f"bilinmeyen modülasyon: {konfig.modulasyon!r} — "
                f"seçenekler: {MODULASYONLAR}")
        self.konfig = konfig
        self.topoloji = topoloji
        self.yayilim = Yayilim(konfig)
        self.sonumleme = Sonumleme(konfig, topoloji)
        self.ortam = Ortam() if ortam is None else ortam
        # Karıştırıcı senaryodan kurulur, dışarıdan verilmez; böylece sonuç
        # satırındaki etiket koşan karıştırıcıyı gösterir. Kümenin biçimi
        # `tehdit_senaryosu`ndan gelir (`kanal/tehdit.py`).
        self.karistirici = karistirici_kur(konfig, self.yayilim, topoloji,
                                           self.ortam,
                                           tanimlar=tehdit_tanimlari(konfig),
                                           sonumleme=self.sonumleme)
        self.girisim = Girisim(konfig, topoloji, self.yayilim, self.sonumleme,
                               self.ortam, self.karistirici)
        self._ber = _BER[konfig.modulasyon]

    # --- PER ---
    @staticmethod
    def _hata_olasiligi(sinr_izi: Sequence[tuple[float, float]],
                        beklenen_bit: int, ber_dizi_fn,
                        ebn0_carpani: float = 1.0) -> float:
        """Hata olasılığı: `1 − Π_k (1 − BER(γ_k))^(bit_k)`.

        Gövde (`per`), önbelge (`onbelge_per`) ve kâhin (`kahin_per`) PER'i
        buradan hesaplanır; aralarında yalnız bit sayısı ve BER fonksiyonu
        değişir. Bit toplamı `beklenen_bit`e eşit olmalıdır. BER'in girdisi
        Eb/N0 = SINR · `ebn0_carpani`dır (K-173); çarpan çerçeveden gelir,
        işlem kazancı kapalıyken 1,0'dır.
        """
        dogrula(len(sinr_izi) > 0, "boş SINR izi ile hata olasılığı hesaplanamaz")
        toplam_bit = math.fsum(bit for bit, _ in sinr_izi)
        dogrula(abs(toplam_bit - beklenen_bit) < 1e-6,
                "SINR izindeki bit toplamı beklenen bit sayısına eşit değil")
        gecerli = [(bit, sinr) for bit, sinr in sinr_izi if bit > 0.0]
        if not gecerli:
            return 0.0
        berler = ber_dizi_fn([sinr * ebn0_carpani for _, sinr in gecerli])
        log_basari = 0.0
        for (bit, _), ber in zip(gecerli, berler):
            if ber >= 0.5:
                return 1.0
            log_basari += bit * math.log1p(-ber)
            if log_basari < -50.0:            # e^(−50) ≈ 2e−22
                return 1.0
        return -math.expm1(log_basari)

    def per(self, cerceve: Cerceve,
            sinr_izi: Sequence[tuple[float, float]]) -> float:
        """Gövde PER'i, çerçevenin modülasyonuyla."""
        return self._hata_olasiligi(sinr_izi, cerceve.hataya_acik_bit,
                                    _BER[cerceve.govde_modulasyonu],
                                    cerceve.govde_ebn0_carpani)

    def onbelge_per(self, cerceve: Cerceve,
                    sinr_izi: Sequence[tuple[float, float]]) -> float:
        """Önbelge PER'i: 192 bit, temel hızda DBPSK.

        SINR 10 dB'de önbelge %99,6 kilitlenir, gövde %75 hata alır;
        `alim_red_onbelge` ile `alim_red_per` bu yüzden ayrı sayılır.
        """
        return self._hata_olasiligi(sinr_izi, cerceve.onbelge_bit,
                                    ber_dbpsk_dizi,
                                    cerceve.onbelge_ebn0_carpani)

    def sahte_onbelge_per(self, cerceve: Cerceve, guc_w: float) -> float:
        """Aldatıcının sahte önbelgesinin PER'i (K-176). Yalnız gürültüye karşı
        hesaplanır, öteki girişim ihmal edilir."""
        return self.onbelge_per(
            cerceve, ((float(cerceve.onbelge_bit), guc_w / self.yayilim.gurultu_w),))

    def kahin_per(self, cerceve: Cerceve, sinr_lin: float) -> float:
        """Tek parçalı kâhin PER; gerçek alımla aynı gövdeyi kullanır."""
        return self.per(cerceve, ((float(cerceve.hataya_acik_bit), sinr_lin),))

    # --- SINR izi ---
    def _iz(self, gonderen: int, alici: int, cerceve: Cerceve, bas_s: float,
            aralik: tuple[float, float], toplam_bit: int,
            verici_w: float | None) -> tuple[tuple[float, float], ...]:
        """SINR izini üretir (gövde ve önbelge için ortak).

        Çerçevenin tamamı parçalanır, bit payı yalnız `aralik` içinde
        dağıtılır. Aralık dışındaki parçaların payı sıfırdır; bit toplamı her
        zaman `toplam_bit`tir.
        """
        dogrula(gonderen != alici, "düğüm kendine gönderemez")
        aralik_bas, aralik_bitis = aralik
        aralik_sure = aralik_bitis - aralik_bas
        dogrula(aralik_sure > 0.0, "iz aralığı pozitif süreli olmalı")
        sinirlar = self.girisim.parca_sinirlari(bas_s, cerceve.sure_s)
        gurultu = self.yayilim.gurultu_w

        iz: list[tuple[float, float]] = []
        for parca_bas, parca_bitis in zip(sinirlar, sinirlar[1:]):
            ortusme = min(parca_bitis, aralik_bitis) - max(parca_bas, aralik_bas)
            if ortusme <= 0.0:
                continue
            ortasi = 0.5 * (parca_bas + parca_bitis)
            bit = toplam_bit * (ortusme / aralik_sure)
            s = self.girisim.sinyal_w(gonderen, alici, ortasi, verici_w)
            g = self.girisim.girisim_w(alici, ortasi, haric=gonderen)
            iz.append((bit, s / (gurultu + g)))
        # Kayan nokta artığı son parçaya eklenir, bit toplamı tam olsun.
        if iz:
            fark = toplam_bit - math.fsum(b for b, _ in iz)
            bit, sinr = iz[-1]
            iz[-1] = (bit + fark, sinr)
        return tuple(iz)

    def sinr_izi(self, gonderen: int, alici: int, cerceve: Cerceve,
                 bas_s: float, verici_w: float | None = None
                 ) -> tuple[tuple[float, float], ...]:
        """Gövde izi: bit payı gövde aralığında dağıtılır."""
        return self._iz(gonderen, alici, cerceve, bas_s,
                        cerceve.govde_araligi(bas_s),
                        cerceve.hataya_acik_bit, verici_w)

    def onbelge_izi(self, gonderen: int, alici: int, cerceve: Cerceve,
                    bas_s: float, verici_w: float | None = None
                    ) -> tuple[tuple[float, float], ...]:
        """Önbelge izi: bit payı yalnız önbelge aralığında.

        Alıcı zinciri kilidi bununla kurar; önbelge çözülemezse çerçeve alınmaz
        (`alim_red_onbelge`).
        """
        return self._iz(gonderen, alici, cerceve, bas_s,
                        cerceve.onbelge_araligi(bas_s),
                        cerceve.onbelge_bit, verici_w)

    def onbelge_alim_per(self, gonderen: int, alici: int, cerceve: Cerceve,
                         bas_s: float, verici_w: float | None = None) -> float:
        return self.onbelge_per(
            cerceve, self.onbelge_izi(gonderen, alici, cerceve, bas_s,
                                      verici_w))

    def alim_per(self, gonderen: int, alici: int, cerceve: Cerceve,
                 bas_s: float, verici_w: float | None = None) -> float:
        """Gerçek alım PER'i: izi kurar, `per()`e verir."""
        return self.per(cerceve, self.sinr_izi(gonderen, alici, cerceve,
                                               bas_s, verici_w))

    # --- teşhis ---
    def menzilde_per(self, cerceve: Cerceve) -> float:
        """Menzil sınırında, girişimsiz ve sönümlemesiz PER (analitik hedef).
        """
        return self.kahin_per(cerceve, 10.0 ** (self.konfig.sinr_esigi_db / 10.0))


def cerceve_per(cerceve: Cerceve, sinr_lin: float) -> float:
    """Kanal nesnesi olmadan tek parçalı PER (`Kanal.per` ile aynı gövde).

    Referans dünyanın türetimleri (`kanal/dunya.py`) bunu kullanır (K-178).
    """
    return Kanal._hata_olasiligi(
        ((float(cerceve.hataya_acik_bit), sinr_lin),),
        cerceve.hataya_acik_bit, _BER[cerceve.govde_modulasyonu],
        cerceve.govde_ebn0_carpani)
