"""Mobilite kolları: sabit, 3B Gauss-Markov, görev grupları ve formasyon.

Gauss-Markov FANET çalışmalarında yaygın kullanılan modeldir. Random Waypoint
kullanılmadı: ani yön ve hız değişimleri fiziksel değildir, ortalama hızı da
durağan bir değere yakınsamaz.

    v_n = α·v_{n−1} + (1−α)·v̄ + √(1−α²)·σ·x_n

Aynı özyineleme hız, azimut ve pitch için ayrı ayrı koşar. `(v_n − v̄)`nin
otokorelasyonu `α^k`dır; testler bunu denetler. Üç yenilik ayrı akışlardan
çekilir, güncelleme sırası sonucu etkilemez.

`konum(dugum, t)` saf fonksiyondur. Yörünge kurulumda tik çözünürlüğünde
hesaplanır, tikler arasında doğrusal aradeğerleme yapılır (40 düğüm × 700 tik =
28 000 nokta).

Kollar: `Sabit` doğrulama ve U1 kapısı için, `GaussMarkov3B` bağımsız hareket,
`GorevTabanli3B` koordineli sürü, `Formasyon3B` birincil hücrenin kolu.
Bağlantılılık ve bölünme değerleri `yapilandirma/senaryolar.py`
tablolarındadır.
"""

from __future__ import annotations

import math
from typing import Protocol, Sequence

from sim2.cekirdek.degismezler import dogrula
from sim2.cekirdek.rng import Akislar
from sim2.dunya.geometri import Kutu, Nokta3

__all__ = ["Mobilite", "Sabit", "GaussMarkov3B", "GorevTabanli3B",
           "Formasyon3B", "GecitliMobilite", "mobilite_kur"]


# Sınır davranışı: yansımada ortalama yön de aynalanır. Yalnız anlık azimutu
# çevirmek düğümleri duvara yapıştırıyordu, çünkü Gauss-Markov ortalama yöne
# geri çeker. Sınır marjı (Camp, Boleng ve Davies) da denendi; marj çizgisi bir
# çekim yüzeyine dönüştüğü için bırakıldı.


# İstasyon tutma zaman sabiti: üye istasyonuna bu sabitle yaklaşır. 2 s,
# mobilite tikinin (0,5 s) dört katıdır. Daha kısası tik çözünürlüğünde salınım
# üretir, daha uzunu üyeyi merkezin arkasında bırakır (20 m/s'te 2 s, 40 m
# gecikme demektir).
ISTASYON_TUTMA_S: float = 2.0


def _istasyonlari_izle(*, baslangic: Sequence[Nokta3], hedef, kutu: Kutu,
                       rj, tik_sayisi: int, alfa: float, adim_s: float,
                       gurultu_ms: float, hiz_maks_ms: float
                       ) -> tuple[tuple[tuple[Nokta3, ...], ...], int]:
    """İstasyon tutma: görev ve formasyon kollarının ortak hareket modeli.

    Düğüm, `hedef(i, k)`nin verdiği istasyona `ISTASYON_TUTMA_S` zaman
    sabitiyle çekilir. Hız özyinelemesi Gauss-Markov'unkidir (`alfa`,
    `gurultu_ms`), hız `hiz_maks_ms` ile sınırlıdır, düğüm kutuda yansır.

    `(iz, duvar_temasi)` döndürür; `duvar_temasi` yansıyan düğüm-tik sayısıdır.
    Gürültü çekim sırası tik, düğüm, eksen (x, y, z)'dir; sıra değişirse aynı
    tohum başka bir yörünge verir.
    """
    n = len(baslangic)
    kok = math.sqrt(1.0 - alfa * alfa)
    p = list(baslangic)
    v = [[0.0, 0.0, 0.0] for _ in range(n)]
    iz: list[list[Nokta3]] = [[p[i]] for i in range(n)]
    temas = 0
    for k in range(1, tik_sayisi):
        for i in range(n):
            hdf = hedef(i, k)
            simdi = (p[i].x, p[i].y, p[i].z)
            for e in range(3):
                cekim = (hdf[e] - simdi[e]) / ISTASYON_TUTMA_S
                v[i][e] = (alfa * v[i][e] + (1.0 - alfa) * cekim
                           + kok * rj.gauss(0.0, gurultu_ms))
            # Düğüm hız sınırını aşamaz.
            buyukluk = math.sqrt(v[i][0] ** 2 + v[i][1] ** 2 + v[i][2] ** 2)
            if buyukluk > hiz_maks_ms:
                olcek = hiz_maks_ms / buyukluk
                v[i][0] *= olcek
                v[i][1] *= olcek
                v[i][2] *= olcek
            yeni = Nokta3(p[i].x + v[i][0] * adim_s,
                          p[i].y + v[i][1] * adim_s,
                          p[i].z + v[i][2] * adim_s)
            if not kutu.icinde_mi(yeni):
                temas += 1
                x_ayna, y_ayna, z_ayna = kutu.ayna_ekseni(yeni)
                yeni, _, _ = kutu.yansit(yeni, 0.0, 0.0)
                if x_ayna:
                    v[i][0] = -v[i][0]
                if y_ayna:
                    v[i][1] = -v[i][1]
                if z_ayna:
                    v[i][2] = -v[i][2]
            p[i] = yeni
            iz[i].append(yeni)
    return tuple(tuple(satir) for satir in iz), temas


def _katla(deger: float, alt: float, ust: float) -> float:
    """`deger`i `[alt, ust]` aralığına yansıtarak katlar (üçgen dalga).

    Formasyonun istasyon kayması için: istasyon kenara gelince geri döner.
    """
    genislik = ust - alt
    if genislik <= 0.0:
        return alt
    u = (deger - alt) % (2.0 * genislik)
    return alt + (u if u <= genislik else 2.0 * genislik - u)


def _sarmala(aci: float) -> float:
    """Açıyı `(−π, π]` aralığına indirger."""
    return (aci + math.pi) % (2 * math.pi) - math.pi


def _aci_farki(hedef: float, simdi: float) -> float:
    """En kısa yoldan `hedef − simdi`.

    Ham çıkarma ±π sınırında uzun yolu seçer: azimut +3,0 ve ortalama −3,0 iken
    kısa yol 0,28 rad, uzun yol 6,0 rad'dır.
    """
    return _sarmala(hedef - simdi)


class Mobilite(Protocol):
    """Düğüm konumunun zaman fonksiyonu."""

    hareketli: bool
    mobilite_kolu: str

    def konum(self, dugum: int, t_s: float) -> Nokta3: ...


class Sabit:
    """Konumlar koşu boyunca değişmez; doğrulama ve U1 kolu."""

    __slots__ = ("_konumlar", "hareketli", "mobilite_kolu")

    def __init__(self, konumlar: Sequence[Nokta3]) -> None:
        self._konumlar = tuple(konumlar)
        self.hareketli = False
        self.mobilite_kolu = "statik"

    def konum(self, dugum: int, t_s: float) -> Nokta3:
        return self._konumlar[dugum]


class GaussMarkov3B:
    """3B Gauss-Markov mobilite.

    Hız sınırları ve α `Konfig`ten gelir (referansta 40-120 km/h; α 0,983,
    yaklaşık 30 s hız korelasyonu). Pitch ortalaması 0, σ'sı 0,05 rad'dır
    (tipik |pitch| ≈ 2,3°). Sıfırdan farklı bir ortalama kalıcı tırmanış
    demektir: 0,05 rad, 350 s'de +299 m eder.
    """

    __slots__ = ("_kutu", "_adim_s", "_iz", "_tik_sayisi", "hareketli", "mobilite_kolu")

    def __init__(self, *, baslangic: Sequence[Nokta3], kutu: Kutu,
                 akislar: Akislar, kosu_bitis_s: float,
                 alfa: float = 0.85, adim_s: float = 0.5,
                 hiz_min_ms: float = 10.0, hiz_maks_ms: float = 30.0,
                 hiz_sigma_ms: float = 3.0,
                 azimut_sigma_rad: float = 0.3,
                 pitch_ort_rad: float = 0.0,
                 pitch_sigma_rad: float = 0.05) -> None:
        dogrula(0.0 <= alfa < 1.0, "alfa [0, 1) aralığında olmalı")
        dogrula(adim_s > 0.0, "mobilite adımı pozitif olmalı")
        self.hareketli = True
        self.mobilite_kolu = "bagimsiz"
        self._kutu = kutu
        self._adim_s = adim_s
        n = len(baslangic)
        # Son tik koşu bitişini aşar; aradeğerleme sınırda kalmaz.
        self._tik_sayisi = int(math.ceil(kosu_bitis_s / adim_s)) + 2

        r_h = akislar["mobilite_hiz"]
        r_a = akislar["mobilite_azimut"]
        r_p = akislar["mobilite_pitch"]

        # Düğüm başına ortalama yön; hepsi aynı yöne gitmesin.
        hiz_ort = [r_h.uniform(hiz_min_ms, hiz_maks_ms) for _ in range(n)]
        azimut_ort = [r_a.uniform(-math.pi, math.pi) for _ in range(n)]

        hiz = list(hiz_ort)
        azimut = list(azimut_ort)
        pitch = [pitch_ort_rad] * n
        # Ortalama azimut ve pitch düğüm başına tutulur, yansımada anlık yönle
        # birlikte aynalanır.
        pitch_ort = [pitch_ort_rad] * n

        kok = math.sqrt(1.0 - alfa * alfa)
        iz: list[list[Nokta3]] = [[p] for p in baslangic]
        p_simdi = list(baslangic)

        for _ in range(self._tik_sayisi - 1):
            for i in range(n):
                p_once = p_simdi[i]
                hiz[i] = (alfa * hiz[i] + (1 - alfa) * hiz_ort[i]
                          + kok * r_h.gauss(0.0, hiz_sigma_ms))
                # Yön azimutta taşınır, hız büyüklüktür; negatife düşmez.
                hiz[i] = abs(hiz[i])
                # Açı farkı sarmalanır (bkz. `_aci_farki`).
                azimut[i] = _sarmala(
                    azimut[i] + (1 - alfa) * _aci_farki(azimut_ort[i], azimut[i])
                    + kok * r_a.gauss(0.0, azimut_sigma_rad))
                pitch[i] = (alfa * pitch[i] + (1 - alfa) * pitch_ort[i]
                            + kok * r_p.gauss(0.0, pitch_sigma_rad))

                yol = hiz[i] * adim_s
                yatay = yol * math.cos(pitch[i])
                yeni = Nokta3(p_once.x + yatay * math.cos(azimut[i]),
                              p_once.y + yatay * math.sin(azimut[i]),
                              p_once.z + yol * math.sin(pitch[i]))
                if not kutu.icinde_mi(yeni):
                    x_ayna, y_ayna, z_ayna = kutu.ayna_ekseni(yeni)
                    yeni, azimut[i], pitch[i] = kutu.yansit(
                        yeni, azimut[i], pitch[i])
                    # Ortalama yön de aynalanır, yoksa düğüm duvara yapışır.
                    azimut_ort[i] = Kutu.aci_aynala(
                        azimut_ort[i], x_ayna, y_ayna)
                    if z_ayna:
                        pitch_ort[i] = -pitch_ort[i]
                p_simdi[i] = yeni
                iz[i].append(yeni)

        self._iz = tuple(tuple(satir) for satir in iz)

    # --- okuma ---
    def konum(self, dugum: int, t_s: float) -> Nokta3:
        """Tikler arası doğrusal aradeğerleme (tik boyunca sabit hız)."""
        if t_s <= 0.0:
            return self._iz[dugum][0]
        ham = t_s / self._adim_s
        k = int(ham)
        if k >= self._tik_sayisi - 1:
            return self._iz[dugum][self._tik_sayisi - 1]
        f = ham - k
        a = self._iz[dugum][k]
        b = self._iz[dugum][k + 1]
        return Nokta3(a.x + f * (b.x - a.x),
                      a.y + f * (b.y - a.y),
                      a.z + f * (b.z - a.z))

    def tik_konumlari(self, dugum: int) -> tuple[Nokta3, ...]:
        """Doğrulama için ham tik dizisi (aradeğerlemesiz)."""
        return self._iz[dugum]

    @property
    def tik_sayisi(self) -> int:
        return self._tik_sayisi


class GorevTabanli3B:
    """Görev tabanlı grup mobilitesi: koordineli sürü (RPGM benzeri).

    Alan ızgaraya bölünür ve her müfreze bir sektör tutar. Müfrezenin görev
    merkezi kendi sektöründe, bağımsız kolla aynı Gauss-Markov koduyla dolaşır.
    Üyeler merkezin çevresinde birer istasyon tutar (küre içinde düzgün,
    yarıçap `grup_yaricapi_m`, dikey yarıçap yatayın dörtte biri) ve
    istasyonlarının çevresinde küçük bir titreşim yapar.

    Bu kol öteki kollarla aynı t=0 yerleşimini paylaşamaz. Kolları
    karşılaştırılabilir yapan yoğunluğun eşitliğidir; parametreler ortalama
    dereceyi eşitleyecek biçimde seçildi (ölçüt
    `yapilandirma/senaryolar.py`de).
    """

    __slots__ = ("_iz", "_adim_s", "_tik_sayisi", "hareketli", "mobilite_kolu",
                 "grup_of", "sektor_kokeni")

    def __init__(self, *, dugum_sayisi: int, kutu: Kutu, akislar: Akislar,
                 kosu_bitis_s: float, grup_sayisi: int = 8,
                 grup_yaricapi_m: float = 100.0,
                 jitter_hiz_ms: float = 2.0,
                 alfa: float = 0.85, adim_s: float = 0.5,
                 hiz_min_ms: float = 10.0, hiz_maks_ms: float = 30.0,
                 hiz_sigma_ms: float = 3.0,
                 azimut_sigma_rad: float = 0.3,
                 pitch_ort_rad: float = 0.0,
                 pitch_sigma_rad: float = 0.05) -> None:
        dogrula(grup_sayisi >= 1, "en az bir müfreze gerekli")
        dogrula(grup_sayisi <= dugum_sayisi,
                "müfreze sayısı düğüm sayısını aşamaz")
        dogrula(grup_yaricapi_m > 0.0, "grup yarıçapı pozitif olmalı")
        dogrula(jitter_hiz_ms >= 0.0, "titreşim hızı negatif olamaz")
        self.hareketli = True
        self.mobilite_kolu = "gorev"
        self._adim_s = adim_s

        # Formasyon yatıktır: dikey yayılım, yatay yayılımın ve irtifa bandının
        # dörtte birini aşamaz.
        bant = kutu.yukseklik_m - kutu.taban_m
        yaricap_dikey = min(grup_yaricapi_m, bant) / 4.0
        dogrula(2.0 * grup_yaricapi_m < min(kutu.en_m, kutu.boy_m),
                "grup çapı alandan büyük olamaz")
        dogrula(2.0 * yaricap_dikey < bant,
                "grup dikey çapı irtifa bandından büyük olamaz")

        # --- müfreze merkezleri: tam kutuda, aynı Gauss-Markov koduyla ---
        # Her müfreze bir sektör tutar. Daraltılmış ortak kutu sürüyü
        # sıkıştırıyor, serbest dolaşan merkezler ise üst üste binip dereceyi
        # 10-17 arasında oynatıyordu.
        sutun = math.ceil(math.sqrt(grup_sayisi))
        satir = math.ceil(grup_sayisi / sutun)
        sektor_en = kutu.en_m / sutun
        sektor_boy = kutu.boy_m / satir
        sektor_kutu = Kutu(sektor_en, sektor_boy,
                           yukseklik_m=kutu.yukseklik_m, taban_m=kutu.taban_m)
        self.sektor_kokeni = tuple(
            ((g % sutun) * sektor_en, (g // sutun) * sektor_boy)
            for g in range(grup_sayisi))

        rm = akislar["gorev_merkez"]
        merkez_baslangic = [
            Nokta3(rm.uniform(0.0, sektor_en), rm.uniform(0.0, sektor_boy),
                   rm.uniform(kutu.taban_m, kutu.yukseklik_m))
            for _ in range(grup_sayisi)]
        yerel = GaussMarkov3B(
            baslangic=merkez_baslangic, kutu=sektor_kutu, akislar=akislar,
            kosu_bitis_s=kosu_bitis_s, alfa=alfa, adim_s=adim_s,
            hiz_min_ms=hiz_min_ms, hiz_maks_ms=hiz_maks_ms,
            hiz_sigma_ms=hiz_sigma_ms, azimut_sigma_rad=azimut_sigma_rad,
            pitch_ort_rad=pitch_ort_rad, pitch_sigma_rad=pitch_sigma_rad)
        self._tik_sayisi = yerel.tik_sayisi
        # Sektör koordinatından dünya koordinatına.
        merkez_izi = tuple(
            tuple(Nokta3(p.x + self.sektor_kokeni[g][0],
                         p.y + self.sektor_kokeni[g][1], p.z)
                  for p in yerel.tik_konumlari(g))
            for g in range(grup_sayisi))

        # --- üye istasyonları: küre içinde düzgün ---
        ri = akislar["gorev_istasyon"]
        self.grup_of = tuple(i % grup_sayisi for i in range(dugum_sayisi))
        istasyon: list[tuple[float, float, float]] = []
        for _ in range(dugum_sayisi):
            # Yarıçap küp kökle ölçeklenir; düz `uniform` üyeleri merkeze
            # yığardı.
            u = ri.random() ** (1.0 / 3.0)
            aci = ri.uniform(-math.pi, math.pi)
            kos = ri.uniform(-1.0, 1.0)
            sin = math.sqrt(max(0.0, 1.0 - kos * kos))
            istasyon.append((grup_yaricapi_m * u * sin * math.cos(aci),
                             grup_yaricapi_m * u * sin * math.sin(aci),
                             yaricap_dikey * u * kos))

        # --- üyeler ---
        # Üye istasyonuna uçar, oraya yerleştirilmez: kendi konumu ve hızı
        # vardır, istasyonuna `ISTASYON_TUTMA_S` ile çekilir ve kutuda yansır.
        # Böylece konum sürekli kalır, üye kutudan taşmaz ve formasyon rijit
        # olmaz.
        rj = akislar["gorev_jitter"]
        p = [Nokta3(
            min(max(merkez_izi[self.grup_of[i]][0].x
                    + istasyon[i][0], 0.0), kutu.en_m),
            min(max(merkez_izi[self.grup_of[i]][0].y
                    + istasyon[i][1], 0.0), kutu.boy_m),
            min(max(merkez_izi[self.grup_of[i]][0].z
                    + istasyon[i][2], kutu.taban_m), kutu.yukseklik_m))
            for i in range(dugum_sayisi)]

        def hedef(i: int, k: int) -> tuple[float, float, float]:
            m = merkez_izi[self.grup_of[i]][k]
            dx, dy, dz = istasyon[i]
            return (m.x + dx, m.y + dy, m.z + dz)

        # Hareket modeli formasyon koluyla ortaktır.
        self._iz, _ = _istasyonlari_izle(
            baslangic=p, hedef=hedef, kutu=kutu, rj=rj,
            tik_sayisi=self._tik_sayisi, alfa=alfa, adim_s=adim_s,
            gurultu_ms=jitter_hiz_ms, hiz_maks_ms=hiz_maks_ms)

    def konum(self, dugum: int, t_s: float) -> Nokta3:
        """Tikler arası doğrusal aradeğerleme."""
        if t_s <= 0.0:
            return self._iz[dugum][0]
        ham = t_s / self._adim_s
        k = int(ham)
        if k >= self._tik_sayisi - 1:
            return self._iz[dugum][self._tik_sayisi - 1]
        f = ham - k
        a, b = self._iz[dugum][k], self._iz[dugum][k + 1]
        return Nokta3(a.x + f * (b.x - a.x), a.y + f * (b.y - a.y),
                      a.z + f * (b.z - a.z))

    def tik_konumlari(self, dugum: int) -> tuple[Nokta3, ...]:
        return self._iz[dugum]


class GecitliMobilite:
    """Yere toplama: geçit düğümü sabit istasyonda, öteki düğümler iç modelde.

    Geçit, konum tutan bir röle İHA'dır (`v2/07-SIMULATOR-TASARIMI.md` §18 Y4).
    Yerleşim ve yörünge çekimleri kullanılmasa da iç modelde tüketilir; öteki
    düğümlerin yörüngeleri aynı tohumdaki eşler arası kolla birebir aynı kalır.
    """

    __slots__ = ("_ic", "_gecit", "_nokta", "hareketli", "mobilite_kolu")

    def __init__(self, ic: Mobilite, gecit: int, nokta: Nokta3) -> None:
        self._ic = ic
        self._gecit = gecit
        self._nokta = nokta
        self.hareketli = ic.hareketli
        self.mobilite_kolu = ic.mobilite_kolu

    def konum(self, dugum: int, t_s: float) -> Nokta3:
        if dugum == self._gecit:
            return self._nokta
        return self._ic.konum(dugum, t_s)

    def tik_konumlari(self, dugum: int) -> tuple[Nokta3, ...]:
        """Doğrulama için: iç modelin tik dizisi, geçit için sabit nokta."""
        iz = self._ic.tik_konumlari(dugum)
        return (self._nokta,) * len(iz) if dugum == self._gecit else iz


class Formasyon3B:
    """Formasyon: her düğüm yerleşimdeki noktasını istasyon olarak tutar.

    Birincil hücrenin kolu (`v2/07-SIMULATOR-TASARIMI.md` §18 Y6). Sürü görev
    alanı üzerinde konum tutar; görünen hareket düğümün istasyonu çevresindeki
    manevrasıdır. İstasyon yerleşim çekiminden gelir, bu yüzden t=0 konumları
    statik kolla aynıdır. Manevra gürültüsü `gm_alfa` ve `gm_hiz_sigma_ms`ten
    türer.

    `formasyon_jitter` çekim sırası: önce düğüm başına kayma yönü (kayma sıfır
    olsa da), sonra tik, düğüm, eksen gürültüsü. `istasyon_kayma_hiz_ms`
    değişse de gürültü dizisi aynı kalır.

    İstasyonu tabana ya da tavana birkaç metre kalan düğüm arada bir sınıra
    değer ve yansır (K-118); `duvar_temasi` bu düğüm-tik sayısıdır.
    """

    __slots__ = ("_iz", "_adim_s", "_tik_sayisi", "_istasyon", "_kutu",
                 "_kayma_hiz_ms", "_kayma_yonu", "duvar_temasi", "hareketli",
                 "mobilite_kolu")

    def __init__(self, *, baslangic: Sequence[Nokta3], kutu: Kutu,
                 akislar: Akislar, kosu_bitis_s: float,
                 alfa: float = 0.85, adim_s: float = 0.5,
                 hiz_maks_ms: float = 30.0, hiz_sigma_ms: float = 3.0,
                 kayma_hiz_ms: float = 0.0) -> None:
        dogrula(0.0 <= alfa < 1.0, "alfa [0, 1) aralığında olmalı")
        dogrula(adim_s > 0.0, "mobilite adımı pozitif olmalı")
        dogrula(kayma_hiz_ms >= 0.0, "istasyon kayma hızı negatif olamaz")
        self.hareketli = True
        self.mobilite_kolu = "formasyon"
        self._adim_s = adim_s
        self._kutu = kutu
        # Son tik koşu bitişini aşar; aradeğerleme sınırda kalmaz.
        self._tik_sayisi = int(math.ceil(kosu_bitis_s / adim_s)) + 2
        self._istasyon = tuple(baslangic)
        self._kayma_hiz_ms = kayma_hiz_ms
        rj = akislar["formasyon_jitter"]
        self._kayma_yonu = tuple(
            (math.cos(a), math.sin(a))
            for a in [rj.uniform(-math.pi, math.pi) for _ in self._istasyon])
        self._iz, self.duvar_temasi = _istasyonlari_izle(
            baslangic=self._istasyon,
            hedef=lambda i, k: self._istasyon_xyz(i, k * adim_s),
            kutu=kutu, rj=rj, tik_sayisi=self._tik_sayisi, alfa=alfa,
            adim_s=adim_s, gurultu_ms=hiz_sigma_ms, hiz_maks_ms=hiz_maks_ms)

    def _istasyon_xyz(self, dugum: int, t_s: float
                      ) -> tuple[float, float, float]:
        b = self._istasyon[dugum]
        if self._kayma_hiz_ms == 0.0:
            return (b.x, b.y, b.z)
        yol = self._kayma_hiz_ms * max(t_s, 0.0)
        cos_a, sin_a = self._kayma_yonu[dugum]
        return (_katla(b.x + yol * cos_a, 0.0, self._kutu.en_m),
                _katla(b.y + yol * sin_a, 0.0, self._kutu.boy_m), b.z)

    def istasyon_konumu(self, dugum: int, t_s: float) -> Nokta3:
        """Düğümün `t_s` anındaki istasyonu (saf fonksiyon)."""
        return Nokta3(*self._istasyon_xyz(dugum, t_s))

    def konum(self, dugum: int, t_s: float) -> Nokta3:
        """Tikler arası doğrusal aradeğerleme."""
        if t_s <= 0.0:
            return self._iz[dugum][0]
        ham = t_s / self._adim_s
        k = int(ham)
        if k >= self._tik_sayisi - 1:
            return self._iz[dugum][self._tik_sayisi - 1]
        f = ham - k
        a, b = self._iz[dugum][k], self._iz[dugum][k + 1]
        return Nokta3(a.x + f * (b.x - a.x), a.y + f * (b.y - a.y),
                      a.z + f * (b.z - a.z))

    def tik_konumlari(self, dugum: int) -> tuple[Nokta3, ...]:
        return self._iz[dugum]

    @property
    def tik_sayisi(self) -> int:
        return self._tik_sayisi


def mobilite_kur(*, kol: str, baslangic: Sequence[Nokta3],
                 kutu: Kutu, akislar: Akislar, kosu_bitis_s: float,
                 grup_sayisi: int = 8, grup_yaricapi_m: float = 100.0,
                 jitter_hiz_ms: float = 2.0,
                 istasyon_kayma_hiz_ms: float = 0.0, **gm) -> Mobilite:
    """Konfigürasyondaki kola göre mobilite modelini kurar."""
    if kol == "statik":
        return Sabit(baslangic)
    if kol == "bagimsiz":
        return GaussMarkov3B(baslangic=baslangic, kutu=kutu, akislar=akislar,
                             kosu_bitis_s=kosu_bitis_s, **gm)
    if kol == "gorev":
        return GorevTabanli3B(
            dugum_sayisi=len(baslangic), kutu=kutu, akislar=akislar,
            kosu_bitis_s=kosu_bitis_s, grup_sayisi=grup_sayisi,
            grup_yaricapi_m=grup_yaricapi_m, jitter_hiz_ms=jitter_hiz_ms, **gm)
    if kol == "formasyon":
        # Yalnız istasyon tutmanın kullandığı araç dinamiği değerleri geçer.
        return Formasyon3B(
            baslangic=baslangic, kutu=kutu, akislar=akislar,
            kosu_bitis_s=kosu_bitis_s, kayma_hiz_ms=istasyon_kayma_hiz_ms,
            **{a: gm[a] for a in ("alfa", "adim_s", "hiz_maks_ms",
                                  "hiz_sigma_ms") if a in gm})
    raise ValueError(f"bilinmeyen mobilite kolu: {kol!r}")
