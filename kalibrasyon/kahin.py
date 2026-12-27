"""Kâhin yönlendiriciler: kıyas aletidir, protokol değildir. `protokoller/`
buradan içe aktarma yapamaz (mimari denetimi D7).

Aşağıdaki sayılar eski, ölçekli dünyadandır; yöntem referans dünyada aynıdır
(`v2/14`).

Kâhin grafiği kanaldan kurulur (K-096, K-097). `nominal_bag_m` yarıçaplı disk
kullanılmaz, çünkü tek bir yarıçap gerçek bağ kümesini temsil edemez: derece
eşitlense bile kenarların yalnız yarısı örtüşür (Jaccard 0,53), gölgeleme σ = 3
dB ve α = 2'de mesafede ±%41 demektir.

    SINR   = sinyal_w(i, j, t) / gurultu_w      (gölgeleme, sönümleme dâhil)
    p      = (1 − PER_veri) · (1 − PER_onay)    (tek deneme başarısı)
    atlama = 1 − (1 − p)^(deneme_siniri + 1)    (yeniden denemelerle)
    ETX    = 1 / p                              (beklenen iletim sayısı)

Sönümleme dâhildir; hesaba katılmazsa eşikli grafikteki bağların %26'sı
gerçekte 0,90'ın altında kalıyordu. Statik kolda sönümleme donmuştur, her bağın
tek bir kazancı vardır. Hareketli kolda ortalaması alınır (sönümleme ~2 ms'de
dekorele olur). Girişim dâhil değildir; grafiği anlık trafikle değiştirirdi.
Yük 8 kat düşürülünce PDR değişmedi (0,511), yani kayıp tıkanıklıktan değil bağ
kalitesindendir.

İki kâhin vardır:

  - `EnKisaYolKahin`: tam topoloji bilgisi, en az atlama.
  - `EnGuvenilirKahin`: tam topoloji bilgisi, en az beklenen iletim (ETX).

Aralarındaki fark atlama sayısı ölçütünün bedelidir; gerçek protokolle
`EnKisaYolKahin` arasındaki fark protokolün bilgi eksiğinin bedelidir.
`EnKisaYolKahin` yalnız `ATLAMA_ESIGI`ni geçen bağlarda çalışır, kötü bağ
seçemez; gerçek bir atlama sayısı protokolünün (AODV) böyle bir koruması yoktur
(K-094).

Ölçüm (`statik-yok`, tohum 1000, 1 560 çift): ortalama atlama 2,17 (atlama
kâhini) ve 2,19 (ETX kâhini); ortalama toplam ETX 2,605 ve 2,421; aynı yolu
seçtikleri çift %63,7.
"""

from __future__ import annotations

import heapq
import math
import sys
from collections import deque
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
if str(KOK) not in sys.path:
    sys.path.insert(0, str(KOK))

from sim2.dunya.geometri import mesafe  # noqa: E402
from sim2.gozlem.karar import Karar  # noqa: E402
from sim2.kanal.cerceve import cerceve_kur  # noqa: E402
from sim2.kanal.tehdit import en_buyuk_hiz_ms  # noqa: E402
from sim2.kanal.yayilim import dbm_to_w  # noqa: E402
from sim2.yapilandirma.konfig import HIZLAR_BPS  # noqa: E402

__all__ = ["KanalGrafigi", "EnKisaYolKahin", "EnGuvenilirKahin",
           "ATLAMA_ESIGI", "dilim_suresi_s", "SONUMLEME_ORNEGI",
           "SONUMLEME_ADIMI_S"]

# Bağın "kullanılabilir" sayılması için gereken atlama başarısı; eşik ve
# kestirici `kalibrasyon/calisma_noktasi.py` ile aynıdır. Yalnız
# `EnKisaYolKahin` kullanır; `EnGuvenilirKahin`de zayıf bağ dışlanmaz, pahalı
# olur.
ATLAMA_ESIGI: float = 0.90

# Hareketli kolda sönümleme ortalaması için örnek sayısı ve aralığı. Aralık
# tutarlılık süresinden (~2 ms) büyüktür ki örnekler bağımsız olsun. 6 örnekte
# kâhin yakınsamamıştı (ETX kâhininin PDR'si 48 örnekte birincil hücrede
# +0,039; K-214, K-215). Statik kolda tek örnek alınır.
SONUMLEME_ORNEGI: int = 48
SONUMLEME_ADIMI_S: float = 0.005


def dilim_suresi_s(konfig) -> float:
    """Grafiğin yeniden kurulma aralığı.

    Bağın yavaş kalitesini değiştiren şey gölgeleme hücresinin değişmesidir;
    bağıl hız en kötü hâlde iki düğümün azami hızının toplamıdır:

        dilim = golgeleme_hucre_m / (2 · gm_hiz_maks_ms)

    Referans dünyada ≈ 37,5 s çıkar ve üst sınıra (10 s) kırpılır;
    karıştırıcının açık/sessiz geçişi grafiği ayrıca yeniler (K-195).
    Karıştırıcı hareketliyse paydada düğüm ile karıştırıcının bağıl hızı da
    hesaba katılır (`v2/07` §18 Y5).
    """
    hiz = max(konfig.gm_hiz_maks_ms, 1e-6)
    bagil = max(2.0 * hiz, hiz + en_buyuk_hiz_ms(konfig))
    return min(max(konfig.golgeleme_hucre_m / bagil, 0.1), 10.0)

# p = 0 olan bağlar için ETX'in üst sınırı; bu bağlar hiç seçilmez.
ETX_TAVANI: float = 1e9


class KanalGrafigi:
    """Bütün düğümlerin paylaştığı, kanaldan kurulan kâhin grafiği. Hareketsiz
    topolojide bir kez kurulur."""

    __slots__ = ("kur", "dilim_s", "_dilim", "_komsu", "_etx", "_donuk",
                 "_veri", "_onay", "_kesme_m", "_ornek", "_ed_w", "_imza")

    def __init__(self, kur, dilim_s: float | None = None) -> None:
        self.kur = kur
        self.dilim_s = (dilim_suresi_s(kur.konfig)
                        if dilim_s is None else dilim_s)
        self._dilim = -1
        self._imza: tuple | None = None
        self._komsu: list[list[int]] = []
        self._etx: list[dict[int, float]] = []
        self._donuk = not kur.topoloji.hareketli
        k = kur.konfig
        # Hız uyarlaması açıksa bağ en düşük hızda ölçülür (K-183); zayıf bağ
        # gerçekte oraya iner ve ayakta kalır (K-181).
        self._veri = cerceve_kur(k, "veri", hiz_bps=(
            min(HIZLAR_BPS) if k.hiz_uyarlamasi else None))
        self._onay = cerceve_kur(k, "onay")
        # ED susturması (güç kipi, K-183): karıştırıcıdan aldığı enerji ED
        # eşiğini aşan verici kanalı alamaz, i→j bağı yoktur. Onay kanal
        # dinlemeden SIFS sonra gittiği için yalnız verici kilitlenir ve grafik
        # yönlü olur. Geometrik kipte `None`.
        self._ed_w = (dbm_to_w(k.ed_esigi_dbm)
                      if k.tasiyici_dinleme == "guc" else None)
        # Bu mesafenin ötesinde bağ olamaz. Sınır simülatörün duyma kümesiyle
        # aynıdır (K-183).
        self._kesme_m = kur.duyanlar_menzili_m
        self._ornek = SONUMLEME_ORNEGI

    # --- bağ kalitesi ---
    def _tek_deneme_basarisi(self, i: int, j: int, t_s: float) -> float:
        """Bir atlamanın tek deneme başarısı; sönümleme dâhil, girişim hariç.

        Statik kolda sönümleme donmuştur, tek örnek yeter. Hareketli kolda
        örneklerin ortalaması alınır. `alim_per` kullanılmaz, çünkü o anda
        havada olan iletimleri de sayardı.
        """
        kanal = self.kur.kanal
        girisim = kanal.girisim
        gurultu = kanal.yayilim.gurultu_w
        top = self.kur.topoloji
        kar = kanal.karistirici
        ornek = 1 if self._donuk else self._ornek
        toplam = 0.0
        for adim in range(ornek):
            t = t_s + adim * SONUMLEME_ADIMI_S
            t2 = t + self._veri.sure_s
            if self._susturulmus_mu(i, t):
                continue                    # K-183: verici kanalı alamaz
            # Karıştırıcı paydaya girer; kâhin karıştırılan bölgeyi görmelidir.
            n1 = gurultu + (0.0 if kar is None else
                            kar.alinan_guc_w(j, top.konum(j, t), t))
            n2 = gurultu + (0.0 if kar is None else
                            kar.alinan_guc_w(i, top.konum(i, t2), t2))
            sinr_veri = girisim.sinyal_w(i, j, t) / n1
            sinr_onay = girisim.sinyal_w(j, i, t2) / n2
            toplam += ((1.0 - kanal.kahin_per(self._veri, sinr_veri))
                       * (1.0 - kanal.kahin_per(self._onay, sinr_onay)))
        return toplam / ornek

    def _susturulmus_mu(self, i: int, t_s: float) -> bool:
        """Güç kipinde verici `i` karıştırıcı yüzünden kanalı alamıyor mu
        (K-183).

        `Dugum._guc_mesgul_mu`nun karıştırıcı dalıyla aynı kural: ED eşiği
        aşılmış ya da görünür (aldatıcı) önbelge gürültünün üstünde. Öteki
        iletimler sayılmaz.
        """
        if self._ed_w is None:
            return False
        kar = self.kur.kanal.karistirici
        if kar is None:
            return False
        konum = self.kur.topoloji.konum(i, t_s)
        if (kar.csma_guc_w(i, konum, t_s)
                > self.kur.kanal.yayilim.gurultu_w):
            return True
        return kar.alinan_guc_w(i, konum, t_s) >= self._ed_w

    def _kur(self, t_s: float) -> None:
        n = self.kur.dugum_sayisi
        top = self.kur.topoloji
        konum = [top.konum(i, t_s) for i in range(n)]
        deneme = self.kur.konfig.yeniden_deneme_siniri + 1
        self._komsu = [[] for _ in range(n)]
        self._etx = [dict() for _ in range(n)]
        for i in range(n):
            for j in range(i + 1, n):
                if mesafe(konum[i], konum[j]) > self._kesme_m:
                    continue
                if self._ed_w is not None:
                    # K-183: susturma asimetriktir, iki yön ayrı ölçülür
                    self._yon_ekle(i, j, self._tek_deneme_basarisi(i, j, t_s),
                                   deneme)
                    self._yon_ekle(j, i, self._tek_deneme_basarisi(j, i, t_s),
                                   deneme)
                    continue
                p = self._tek_deneme_basarisi(i, j, t_s)
                if p <= 0.0:
                    continue
                etx = min(1.0 / p, ETX_TAVANI)
                self._etx[i][j] = etx
                self._etx[j][i] = etx
                if 1.0 - (1.0 - p) ** deneme >= ATLAMA_ESIGI:
                    self._komsu[i].append(j)
                    self._komsu[j].append(i)

    def _yon_ekle(self, i: int, j: int, p: float, deneme: int) -> None:
        """Tek yönlü bağ i→j ekler (veri i'den, onay j'den; K-183)."""
        if p <= 0.0:
            return
        self._etx[i][j] = min(1.0 / p, ETX_TAVANI)
        if 1.0 - (1.0 - p) ** deneme >= ATLAMA_ESIGI:
            self._komsu[i].append(j)

    def _tazele(self, t_s: float) -> None:
        # Grafiği bir kez kurup dondurmak yalnız karıştırıcısız kolda
        # geçerlidir; karıştırıcı zamanla değişir.
        if self._donuk and self.kur.kanal.karistirici is None:
            if self._dilim == 0:
                return
            self._dilim = 0
            self._kur(t_s)
            return
        dilim = int(t_s / self.dilim_s)
        imza = self._devrede_imzasi(t_s)
        if dilim == self._dilim and imza == self._imza:
            return
        self._dilim = dilim
        self._imza = imza
        self._kur(t_s)

    def _devrede_imzasi(self, t_s: float) -> tuple:
        """Karıştırıcı üyelerinin devrede olma durumu; değişince grafik yeniden
        kurulur (K-195).

        Karıştırıcının açılma anı ve yayın çizelgesi dilimden bağımsız değişir;
        yoksa kâhin geçişten sonra 10 s'ye kadar eski karıştırma durumunu
        görürdü. `gecis_anlari` yalnız sınıf zamanlamasını (darbe, tarama)
        verdiği için her üyenin `devrede_mi` durumu okunur. Sınıf içi hızlı
        zamanlama (darbe 2,7 s, tarama 0,1 s) imzaya girmez; kâhin onu dilim
        anındaki durumuyla görür.
        """
        kar = self.kur.kanal.karistirici
        if kar is None:
            return ()
        return tuple(u.devrede_mi(t_s)
                     for u in getattr(kar, "uyeler", (kar,)))

    # --- sorgular ---
    def en_kisa_yol_sonraki(self, kaynak: int, hedef: int) -> int | None:
        """En az atlama: kullanılabilir bağ grafiğinde BFS."""
        self._tazele(self.kur.olaylar.simdi)
        if kaynak == hedef:
            return None
        onceki: dict[int, int | None] = {kaynak: None}
        kuyruk = deque([kaynak])
        while kuyruk:
            u = kuyruk.popleft()
            if u == hedef:
                break
            for v in self._komsu[u]:
                if v not in onceki:
                    onceki[v] = u
                    kuyruk.append(v)
        if hedef not in onceki:
            return None
        dugum = hedef
        while onceki[dugum] != kaynak:
            dugum = onceki[dugum]  # type: ignore[assignment]
            if dugum is None:
                return None
        return dugum

    def en_guvenilir_sonraki(self, kaynak: int, hedef: int) -> int | None:
        """En az beklenen iletim: ETX ağırlıklı Dijkstra. Eşik yoktur, zayıf
        bağlar pahalı olur."""
        self._tazele(self.kur.olaylar.simdi)
        if kaynak == hedef:
            return None
        n = self.kur.dugum_sayisi
        uzaklik = [math.inf] * n
        onceki: list[int | None] = [None] * n
        uzaklik[kaynak] = 0.0
        yigin: list[tuple[float, int]] = [(0.0, kaynak)]
        gorulen = [False] * n
        while yigin:
            d, u = heapq.heappop(yigin)
            if gorulen[u]:
                continue
            gorulen[u] = True
            if u == hedef:
                break
            for v, agirlik in self._etx[u].items():
                yeni = d + agirlik
                if yeni < uzaklik[v]:
                    uzaklik[v] = yeni
                    onceki[v] = u
                    heapq.heappush(yigin, (yeni, v))
        if uzaklik[hedef] >= ETX_TAVANI or onceki[hedef] is None:
            return None
        dugum = hedef
        while onceki[dugum] != kaynak:
            dugum = onceki[dugum]  # type: ignore[assignment]
            if dugum is None:
                return None
        return dugum

    # --- teşhis ---
    def ozet(self, t_s: float = 0.0) -> dict[str, float]:
        """Grafiğin durumu; karara girmez, rapora girer."""
        self._tazele(t_s)
        n = self.kur.dugum_sayisi
        derece = sum(len(k) for k in self._komsu) / n
        ulasilan = 0
        bilinen: set[int] = set()
        bilesenler: list[int] = []
        erisim: list[set[int]] = []
        for kaynak in range(n):
            gorulen = {kaynak}
            kuyruk = deque([kaynak])
            while kuyruk:
                u = kuyruk.popleft()
                for v in self._komsu[u]:
                    if v not in gorulen:
                        gorulen.add(v)
                        kuyruk.append(v)
            ulasilan += len(gorulen)
            erisim.append(gorulen)
            if kaynak not in bilinen:
                bilinen |= gorulen
                bilesenler.append(len(gorulen))
        # Bileşen yapısı: karıştırıcının dibinde kalan tek bir düğüm ile ağın
        # iki büyük parçaya ayrılması aynı ulaşılamaz çift sayısını verebilir
        # ama çok farklı durumlardır.
        cok_uyeli = sum(1 for b in bilesenler if b > 1)
        # Yönlü grafikte (ED susturması) BFS kümeleri bileşen değildir, üst
        # üste binebilir (K-186). Güçlü bağlı bileşenler kullanılır; susturulan
        # düğüm tek başına bir bileşendir.
        atandi = [False] * n
        guclu: list[int] = []
        for u in range(n):
            if atandi[u]:
                continue
            uye = [v for v in erisim[u] if u in erisim[v]]
            for v in uye:
                atandi[v] = True
            guclu.append(len(uye))
        guclu.sort(reverse=True)
        return {"derece": derece, "ulasilabilirlik": ulasilan / (n * n),
                "en_buyuk_bilesen": max(bilesenler) / n if bilesenler else 0.0,
                "cok_uyeli_bilesen": float(cok_uyeli),
                "yalniz_dugum": float(sum(1 for b in bilesenler if b == 1)),
                # K-186: güçlü bağlı bileşenler
                "gb_en_buyuk": guclu[0] / n,
                "gb_ikinci": guclu[1] / n if len(guclu) > 1 else 0.0}


class _KahinTabani:
    """Protokol arayüzünün kâhin karşılığı."""

    __slots__ = ("kimlik", "_grafik")

    def __init__(self, kimlik: int, grafik: KanalGrafigi) -> None:
        self.kimlik = kimlik
        self._grafik = grafik

    def beacon_yuku(self, gozlem) -> dict:
        return {}

    def beacon_alindi(self, gozlem, komsu, yuk) -> None:
        return None

    def teshis(self, dugum: int) -> dict:
        return {}


class EnKisaYolKahin(_KahinTabani):
    """Kâhin: tam topoloji bilgisi, en az atlama ölçütü. En az atlama en uzun,
    yani en zayıf bağları seçer; üst referans için `EnGuvenilirKahin`
    kullanılır."""

    ad = "en_kisa_yol_kahin"
    __slots__ = ()

    def sonraki_atlama(self, gozlem) -> Karar:
        if gozlem.paket is None:
            return Karar()
        return Karar(sonraki=self._grafik.en_kisa_yol_sonraki(
            self.kimlik, gozlem.paket.hedef))


class EnGuvenilirKahin(_KahinTabani):
    """Kâhin: tam topoloji bilgisi, en az beklenen iletim (ETX).

    Kesin bir üst sınır değildir: ETX beklenen iletim sayısını küçültür,
    teslimi değil. Yeniden deneme sınırı sonlu olduğu için ikisi ayrışır; bağ
    eşiği 0,99 iken 15 tohumun 6'sında `EnKisaYolKahin` onu geçti
    (`bag_kumesi.py d`, `statik-surekli`). Kol ortalamasında her eşikte
    öndedir. Karıştırıcı gücü bu kolda kalibre edilir, çünkü böylece çalışma
    noktası hiçbir protokolün ölçütüne bağlı olmaz.
    """

    ad = "en_guvenilir_kahin"
    __slots__ = ()

    def sonraki_atlama(self, gozlem) -> Karar:
        if gozlem.paket is None:
            return Karar()
        return Karar(sonraki=self._grafik.en_guvenilir_sonraki(
            self.kimlik, gozlem.paket.hedef))
