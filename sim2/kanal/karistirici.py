"""Karıştırıcı: beş sınıf ve küme.

`surekli`, `surekli_darbeli` ve `taramali` yalnız zamana bağlıdır. İki sınıf
farklıdır:

  - `reaktif` kanalı dinler; enerji sürdükçe sezer (16 µs), patlar (144 µs) ve
    yeniden sezer. Sezme başarısı `reaktif_sezme` hash alanından çekilir, çünkü
    iletim sayısı protokole göre değişir ve sıralı akış kolları birbirinden
    koparırdı.
  - `aldatici` geçerli görünümlü önbelge basar; taşıyıcı dinleme onu meşgul
    görür.

Güç eşitlemesi:

  - `surekli_darbeli` ortalama gücü `surekli` ile eşitler
    (`Konfig.tepe_telafisi_db`).
  - `taramali` tepe gücü eşit tutar, ortalaması konak sayısına bölünür (−4,77
    dB, `06` H1.3).

Taban güç referans dünyada `Konfig.karistirici_taban_dbm` (10 W, K-186), eski
dünyada `senaryolar.KARISTIRICI_GUCU_DBM`dir. Güç tanımsızsa (`None`) koşum
durur.

Karıştırıcı `KaristiriciTanimi`dan kurulabilir (K-119): platform, yörünge,
yayın düzeni, sınıf ve güç payı. Birden çok tanım tek karıştırıcının arayüzünü
sunan `KaristiriciKumesi` olur; aileler `kanal/tehdit.py`dedir. Tanım
verilmezse alanın merkezinde tek karıştırıcı kurulur.

  - Konum ve yayın çizelgesi zamanın saf fonksiyonudur.
  - Gölgeleme kimliği üye başına `-(indeks + 1)`dir.
  - Aynı sınıftan üyelerin hash çekimleri bağımsızdır (indeks > 0 anahtara
    eklenir).
  - Taşıyıcı dinleme yalnız CSMA'ya görünen üyelerin gücüne bakar
    (`csma_guc_w`).

Alan yere göre sabit bir görev alanıdır, sürü onun üzerinde kalır; sürünün
ortak transiti modellenmez (`v2/12` §5).
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Protocol

from sim2.cekirdek.degismezler import asla, dogrula
from sim2.cekirdek.rng import hash_cekimi
from sim2.dunya.geometri import Nokta3
from sim2.dunya.topoloji import Topoloji
from sim2.kanal.cerceve import cerceve_kur
from sim2.kanal.girisim import Ortam
from sim2.kanal.yayilim import Yayilim, dbm_to_w
from sim2.kanal.yer_hava import YerHavaKanali
from sim2.yapilandirma.konfig import Konfig

__all__ = ["Karistirici", "KaristiriciTabani", "Surekli", "Darbeli",
           "Reaktif", "Aldatici", "Taramali", "Yorunge", "Yayin",
           "KaristiriciTanimi", "KaristiriciKumesi", "karistirici_kur"]


class Karistirici(Protocol):
    sinif: str
    # Sınıfın taşıyıcı dinlemeyi hiç tetikleyip tetiklemediği.
    # `csma_ya_gorunur(t)` ise anlık durumu söyler. Geri çekilme donması bu
    # bilgiye karıştırıcı kapalıyken de ihtiyaç duyar.
    csma_gorunur: bool

    def alinan_guc_w(self, alici: int, alici_konum: Nokta3,
                     t_s: float) -> float: ...

    def csma_guc_w(self, alici: int, alici_konum: Nokta3,
                   t_s: float) -> float: ...

    def csma_ya_gorunur(self, t_s: float) -> bool: ...

    def gecis_anlari(self, bas_s: float, bitis_s: float
                     ) -> tuple[float, ...]: ...

    def sahte_cerceveler(self, dugum: int, dugum_konum: Nokta3, t_s: float
                         ) -> tuple[tuple[float, float, int], ...]: ...

    @property
    def hareketli(self) -> bool:
        """Konumu zamanla değişiyor mu (K-174)."""
        ...


# --- tanım ---
_PLATFORMLAR: tuple[str, ...] = ("sabit_yer", "arac", "hava")
_YORUNGELER: tuple[str, ...] = ("sabit", "dogrusal", "sessizde")
_YAYIN_DUZENLERI: tuple[str, ...] = ("surekli", "gorev_cevrimli",
                                     "yay_sus_tasin")


@dataclass(frozen=True, slots=True)
class Yorunge:
    """Konumun zaman fonksiyonu.

    `baslangic` alan oranıdır ([0, 1]²); irtifa bandın ortasıdır. `dogrusal`da
    hız ölçekli çerçevededir (m/s) ve hareket koşunun başından başlar;
    karıştırıcı alanın dışına çıkabilir.

    `sessizde` (K-119) yörüngesinde platform yalnız yayın çizelgesinin sessiz
    dönemlerinde ilerler; açılmadan önce ve yayındayken yerinde durur.
    """
    baslangic: tuple[float, float]
    tur: str = "sabit"
    hiz_ms: float = 0.0
    yon_rad: float = 0.0


@dataclass(frozen=True, slots=True)
class Yayin:
    """Görev düzeyinde yayın çizelgesi, senaryonun açılma anına göre.

    `surekli`: `ofset_s`ten sonra hep devrede. `gorev_cevrimli` ve
    `yay_sus_tasin`: `acik_s` devrede, `sessiz_s` sessiz, tekrar. İkisinin
    çizelgesi aynıdır; platformun sessizlikte yer değiştirmesi `Yorunge`den
    gelir.

    Çizelge geçişleri parça sınırlarına eklenmez, en çok bir parça (~190 µs)
    geç çözülür. Fiziksel katmandaki `surekli_darbeli` sınıfından ayrı bir
    desendir.
    """
    duzen: str = "surekli"
    ofset_s: float = 0.0
    acik_s: float = 0.0
    sessiz_s: float = 0.0


@dataclass(frozen=True, slots=True)
class KaristiriciTanimi:
    """Bir karıştırıcı: platform, yörünge, yayın, sinyal sınıfı, güç payı.

    `sinif` boşsa senaryo adındaki sınıf kullanılır. `guc_payi` bu üyenin
    ailenin toplam gücünden aldığı paydır; tek karıştırıcıda 1'dir.
    """
    platform: str
    yorunge: Yorunge
    yayin: Yayin = field(default_factory=Yayin)
    sinif: str | None = None
    guc_payi: float = 1.0


def _tanim_dogrula(t: KaristiriciTanimi) -> None:
    dogrula(t.platform in _PLATFORMLAR, f"bilinmeyen platform: {t.platform!r}")
    bx, by = t.yorunge.baslangic
    dogrula(0.0 <= bx <= 1.0 and 0.0 <= by <= 1.0,
            "başlangıç alan oranı [0, 1] aralığında olmalı")
    dogrula(t.yorunge.tur in _YORUNGELER,
            f"bilinmeyen yörünge: {t.yorunge.tur!r}")
    dogrula(t.yorunge.hiz_ms >= 0.0, "hız negatif olamaz")
    dogrula(t.yorunge.tur != "sabit" or t.yorunge.hiz_ms == 0.0,
            "sabit yörüngede hız sıfır olmalı")
    dogrula(t.platform != "sabit_yer" or t.yorunge.tur == "sabit",
            "sabit yer platformu hareket edemez")
    dogrula(t.yorunge.tur != "sessizde"
            or (t.yayin.duzen != "surekli" and t.yayin.sessiz_s > 0.0),
            "yalnız susarken taşınma, sessiz dönemi olan çevrimli bir yayın "
            "ister")
    y = t.yayin
    dogrula(y.duzen in _YAYIN_DUZENLERI, f"bilinmeyen yayın düzeni: {y.duzen!r}")
    dogrula(y.ofset_s >= 0.0, "yayın ofseti negatif olamaz")
    dogrula(y.duzen == "surekli" or (y.acik_s > 0.0 and y.sessiz_s >= 0.0),
            "çevrimli yayında açık süre pozitif, sessiz süre negatif olmayan "
            "olmalı")
    dogrula(t.guc_payi > 0.0, "güç payı pozitif olmalı")


class KaristiriciTabani:
    """Ortak yayılım: güç karıştırıcının konumundan alıcıya taşınır.

    Varsayılan konum alanın merkezidir; rastgele konum tohumlar arası varyansı
    artırırdı. `tanim` verilirse konum `Yorunge`den, devrede olma `Yayin`dan,
    güç `guc_payi`ndan gelir. `indeks` gölgeleme kimliğini ve hash anahtarını
    ayırır.

    Karıştırıcı `karistirici_baslangic_s`de açılır; ölçüm penceresi temiz ve
    karıştırılmış evrelere ayrılır, şok ve toparlanma böyle ölçülür. Açılma anı
    `gecis_anlari`na eklenmez, en çok bir parça (190 µs) geç çözülür.
    """

    sinif = "taban"

    __slots__ = ("konfig", "yayilim", "topoloji", "ortam", "konum", "tepe_w",
                 "_baslangic_s", "_tanim", "_indeks", "_golge_kimligi",
                 "_sonumleme", "_a2g")

    def __init__(self, konfig: Konfig, yayilim: Yayilim, topoloji: Topoloji,
                 ortam: Ortam, tanim: KaristiriciTanimi | None = None,
                 indeks: int = 0) -> None:
        guc_dbm = konfig.karistirici_guc_dbm
        dogrula(guc_dbm is not None,
                f"'{konfig.karistirici_sinifi}' sınıfının gücü ÖLÇÜLMEDİ: "
                "`senaryolar.KARISTIRICI_GUCU_DBM` bu sınıf için `None`. Ya "
                "orayı bir kalibrasyonla doldurun "
                "(`kalibrasyon/karistirici_gucu.py`) ya da bu koşuma "
                "`karistirici_guc_override_dbm` verin. Sessiz bir varsayılan, "
                "çalışma noktasını ölçmeden seçmek olurdu.")
        dogrula(indeks >= 0, "üye indeksi negatif olamaz")
        self.konfig = konfig
        self.yayilim = yayilim
        self.topoloji = topoloji
        self.ortam = ortam
        if tanim is None:
            x, y = konfig.karistirici_merkez
        else:
            _tanim_dogrula(tanim)
            x = tanim.yorunge.baslangic[0] * konfig.alan_en_m
            y = tanim.yorunge.baslangic[1] * konfig.alan_boy_m
        # Başlangıç konumu; hareketli üyede `konum_t` zamanla değişir.
        self.konum = Nokta3(x, y, 0.5 * (konfig.irtifa_min_m
                                         + konfig.irtifa_maks_m))
        # Gerçekçi kipte (K-176) yer platformu yerdedir ve bağı yer-hava
        # kanalından geçer; sönümlemeyi `karistirici_kur` bağlar.
        self._sonumleme = None
        self._a2g = None
        if (konfig.karistirici_gercekci and tanim is not None
                and tanim.platform in ("sabit_yer", "arac")):
            self.konum = Nokta3(x, y, konfig.yer_karistirici_yukseklik_m)
            self._a2g = YerHavaKanali(konfig.tohum, konfig.a2g_ortam)
        self.tepe_w = dbm_to_w(float(guc_dbm))
        if tanim is not None:
            self.tepe_w *= tanim.guc_payi
        self._baslangic_s = konfig.karistirici_baslangic_s
        self._tanim = tanim
        self._indeks = indeks
        # Üye başına gölgeleme kimliği.
        self._golge_kimligi = -(indeks + 1)

    @property
    def _uye_anahtari(self) -> tuple[int, ...]:
        """Hash anahtarına eklenen üye kimliği; ilk üyede boş."""
        return () if self._indeks == 0 else (self._indeks,)

    @property
    def hareketli(self) -> bool:
        """Konumu zamanla değişiyor mu (K-174)."""
        return self._tanim is not None and self._tanim.yorunge.tur != "sabit"

    def konum_t(self, t_s: float) -> Nokta3:
        """Karıştırıcının `t` anındaki konumu."""
        if self._tanim is None or self._tanim.yorunge.tur == "sabit":
            return self.konum
        y = self._tanim.yorunge
        sure = t_s if y.tur == "dogrusal" else self._sessiz_gecen_s(t_s)
        yol = y.hiz_ms * sure
        return Nokta3(self.konum.x + yol * math.cos(y.yon_rad),
                      self.konum.y + yol * math.sin(y.yon_rad), self.konum.z)

    def _sessiz_gecen_s(self, t_s: float) -> float:
        """Açılmadan `t_s`e kadar sessiz geçen toplam süre (`sessizde`
        yörünge).

        Çizelge `devrede_mi` ile aynıdır; açılmadan önce 0.
        """
        y = self._tanim.yayin
        t0 = self._baslangic_s + y.ofset_s
        if t_s <= t0:
            return 0.0
        tur, faz = divmod(t_s - t0, y.acik_s + y.sessiz_s)
        return tur * y.sessiz_s + max(0.0, faz - y.acik_s)

    def _yayilim_kaybi_w(self, alici: int, alici_konum: Nokta3,
                         t_s: float) -> float:
        """Karıştırıcıdan alıcıya gelen güç, tepe güçte.

        Gölgeleme bağ kimliğine bağlıdır; karıştırıcının kimliği negatiftir ve
        düğüm çiftleriyle çakışmaz.
        """
        g = self.tepe_w / (10.0 ** (self._kayip_db(alici, alici_konum, t_s)
                                    / 10.0))
        if self._sonumleme is not None:                     # K-176
            g *= self._sonumleme.karistirici_kazanci(
                self._golge_kimligi, alici, t_s, self._bagil_hiz_ms(alici, t_s))
        return g

    def _kayip_db(self, dugum: int, dugum_konum: Nokta3, t_s: float) -> float:
        """Yavaş kayıp; yer platformunda yer-hava ek kaybı da eklenir (K-176).
        """
        kaynak = self.konum_t(t_s)
        kayip = self.yayilim.yavas_kayip_db(self._golge_kimligi, dugum,
                                            kaynak, dugum_konum)
        if self._a2g is not None:
            kayip += self._a2g.ek_kayip_db(kaynak, dugum_konum)
        return kayip

    def _bagil_hiz_ms(self, dugum: int, t_s: float) -> float:
        """Karıştırıcı ile düğümün bağıl hız büyüklüğü (sönümlemenin Doppler'i
        için)."""
        h = 1e-3
        a0, a1 = self.konum_t(t_s), self.konum_t(t_s + h)
        b0 = self.topoloji.konum(dugum, t_s)
        b1 = self.topoloji.konum(dugum, t_s + h)
        vx = ((a1.x - a0.x) - (b1.x - b0.x)) / h
        vy = ((a1.y - a0.y) - (b1.y - b0.y)) / h
        vz = ((a1.z - a0.z) - (b1.z - b0.z)) / h
        return math.sqrt(vx * vx + vy * vy + vz * vz)

    def sahte_cerceveler(self, dugum: int, dugum_konum: Nokta3, t_s: float
                         ) -> tuple[tuple[float, float, int], ...]:
        """`t`de süren sahte çerçeveler: `(başlangıç, alınan güç, kimlik)`.
        Yalnız aldatıcı üretir (K-176)."""
        return ()

    def acik_mi(self, t_s: float) -> bool:
        """Sınıfın kendi zamanlaması (darbe, reaktif, taramalı)."""
        raise NotImplementedError

    def devrede_mi(self, t_s: float) -> bool:
        """Karıştırıcı açıldı mı. Sınıf zamanlamasından bağımsızdır.

        `alinan_guc_w` bunu uygular; karıştırıcının girişim ve taşıyıcı dinleme
        etkisi bu güçten geçer. Tanımlı üyede `Yayin` çizelgesi de uygulanır.
        """
        if self._tanim is None:
            return t_s >= self._baslangic_s
        y = self._tanim.yayin
        t0 = self._baslangic_s + y.ofset_s
        if t_s < t0:
            return False
        if y.duzen == "surekli":
            return True
        return ((t_s - t0) % (y.acik_s + y.sessiz_s)) < y.acik_s

    def alinan_guc_w(self, alici: int, alici_konum: Nokta3,
                     t_s: float) -> float:
        if not self.devrede_mi(t_s) or not self.acik_mi(t_s):
            return 0.0
        return self._yayilim_kaybi_w(alici, alici_konum, t_s)

    csma_gorunur: bool = False

    def csma_ya_gorunur(self, t_s: float) -> bool:
        """Varsayılan `False`: gürültü karıştırıcısı geçerli bir önbelge
        basmadığı için taşıyıcı dinleme onu çerçeve olarak görmez."""
        return False

    def csma_guc_w(self, alici: int, alici_konum: Nokta3,
                   t_s: float) -> float:
        """Taşıyıcı dinlemenin gördüğü güç; CSMA'ya görünmüyorsa 0. Kümede
        yalnız görünen üyeler toplanır."""
        if not self.csma_ya_gorunur(t_s):
            return 0.0
        return self.alinan_guc_w(alici, alici_konum, t_s)

    def gecis_anlari(self, bas_s: float, bitis_s: float) -> tuple[float, ...]:
        return ()


class Surekli(KaristiriciTabani):
    """Kesintisiz gürültü; referans sınıf."""

    sinif = "surekli"
    __slots__ = ()

    def acik_mi(self, t_s: float) -> bool:
        return True


class Darbeli(KaristiriciTabani):
    """`surekli` ile aynı ortalama güçte darbeli; tepe gücü görev çevriminden
    telafi edilir.

    Kümede aynı sınıftan üyeler aynı fazda darbelenir.
    """

    sinif = "surekli_darbeli"
    __slots__ = ("_periyot", "_acik_sure")

    def __init__(self, konfig, yayilim, topoloji, ortam, tanim=None,
                 indeks=0) -> None:
        super().__init__(konfig, yayilim, topoloji, ortam, tanim, indeks)
        self._periyot = konfig.darbe_periyodu_s
        self._acik_sure = konfig.darbe_periyodu_s * konfig.darbe_gorev_cevrimi
        dogrula(self._periyot > 0.0, "darbe periyodu pozitif olmalı")

    def acik_mi(self, t_s: float) -> bool:
        return (t_s % self._periyot) < self._acik_sure

    def gecis_anlari(self, bas_s: float, bitis_s: float) -> tuple[float, ...]:
        """Açılma ve kapanma anları; parça sınırlarına eklenir.

        Eklenmeseydi çerçevenin ortasında başlayan darbe ortalamaya karışırdı.
        """
        cikti: list[float] = []
        k = math.floor(bas_s / self._periyot)
        while k * self._periyot <= bitis_s:
            for an in (k * self._periyot, k * self._periyot + self._acik_sure):
                if bas_s < an < bitis_s:
                    cikti.append(an)
            k += 1
        return tuple(sorted(cikti))


class Reaktif(KaristiriciTabani):
    """Ortama tepki verir.

    Bir iletim başladıktan `reaktif_sezme_s` sonra sezer, `reaktif_patlama_s`
    boyunca patlar ve enerji sürdükçe yeniden sezer. Çevrim 160 µs, görev
    çevrimi %90'dır; gövdenin yaklaşık %91'i kapsanır. İletim başına tek
    patlama 192 µs'lik önbelge bitmeden susar ve gövdeye değmezdi.

    Sezme başarısı `reaktif_sezme` hash alanından çekilir (modül başlığı).
    """

    sinif = "reaktif"
    __slots__ = ("_sezme", "_patlama", "_cevrim", "_esik_w")

    def __init__(self, konfig, yayilim, topoloji, ortam, tanim=None,
                 indeks=0) -> None:
        super().__init__(konfig, yayilim, topoloji, ortam, tanim, indeks)
        self._sezme = konfig.reaktif_sezme_s
        self._patlama = konfig.reaktif_patlama_s
        self._cevrim = self._sezme + self._patlama
        self._esik_w = dbm_to_w(konfig.reaktif_esik_dbm)
        dogrula(self._sezme >= 0.0 and self._patlama > 0.0,
                "reaktif sezme/patlama süreleri geçersiz")

    def _sezildi_mi(self, iletim) -> bool:
        """Sezme olasılığını uygular; gerçekçi kipte iletimin karıştırıcıda
        alınan gücü de eşiği aşmalıdır."""
        dilim = int(iletim.baslangic_s / self.konfig.kanal_dilimi_s)
        if hash_cekimi("reaktif_sezme", self.konfig.tohum, iletim.gonderen,
                       "sezme", dilim, *self._uye_anahtari
                       ) >= self.konfig.reaktif_sezme_olasiligi:
            return False
        if not self.konfig.karistirici_gercekci:
            return True
        konum = self.topoloji.konum(iletim.gonderen, iletim.baslangic_s)
        alinan = iletim.guc_w / (10.0 ** (self._kayip_db(
            iletim.gonderen, konum, iletim.baslangic_s) / 10.0))
        return alinan >= self._esik_w

    def acik_mi(self, t_s: float) -> bool:
        for iletim in self.ortam.aktif(t_s):
            if not self._sezildi_mi(iletim):
                continue
            # Çevrim içindeki konum: [0, sezme) sessiz, [sezme, çevrim)
            # patlama.
            faz = (t_s - iletim.baslangic_s) % self._cevrim
            if faz >= self._sezme:
                return True
        return False

    def gecis_anlari(self, bas_s: float, bitis_s: float) -> tuple[float, ...]:
        cikti: list[float] = []
        for iletim in self.ortam.pencerede(bas_s, bitis_s):
            k = 0
            while True:
                cevrim_bas = iletim.baslangic_s + k * self._cevrim
                if cevrim_bas > min(bitis_s, iletim.bitis_s):
                    break
                for an in (cevrim_bas + self._sezme,
                           cevrim_bas + self._cevrim):
                    if bas_s < an < bitis_s and an < iletim.bitis_s:
                        cikti.append(an)
                k += 1
        return tuple(sorted(set(cikti)))


class Aldatici(KaristiriciTabani):
    """CSMA'ya görünür: geçerli görünümlü çerçeve basar.

    Sahte çerçeveler aralarında bir DIFS boşlukla arka arkaya gönderilir;
    kanalı sürekli dolduran bir istasyon taklidi.
    """

    sinif = "aldatici"
    csma_gorunur = True
    __slots__ = ("_cerceve_s", "_bosluk_s", "_periyot")

    def __init__(self, konfig, yayilim, topoloji, ortam, tanim=None,
                 indeks=0) -> None:
        super().__init__(konfig, yayilim, topoloji, ortam, tanim, indeks)
        self._cerceve_s = cerceve_kur(konfig, "veri").sure_s
        self._bosluk_s = konfig.difs_s
        self._periyot = self._cerceve_s + self._bosluk_s

    def _cerceve_indeksi(self, t_s: float) -> int:
        return int(math.floor(t_s / self._periyot))

    def acik_mi(self, t_s: float) -> bool:
        return (t_s % self._periyot) < self._cerceve_s

    def csma_ya_gorunur(self, t_s: float) -> bool:
        return self.acik_mi(t_s)

    def sahte_cerceveler(self, dugum: int, dugum_konum: Nokta3, t_s: float
                         ) -> tuple[tuple[float, float, int], ...]:
        if not self.acik_mi(t_s):
            return ()
        bas = self._cerceve_indeksi(t_s) * self._periyot
        return ((bas, self.alinan_guc_w(dugum, dugum_konum, bas),
                 self._golge_kimligi),)

    def sahte_icerik(self, t_s: float) -> float:
        """Sahte çerçevenin içeriği (`aldatici_icerik` hash alanı); alıcının
        önbelge kilidini etkiler."""
        return hash_cekimi("aldatici_icerik", self.konfig.tohum,
                           self._cerceve_indeksi(t_s), *self._uye_anahtari)

    def gecis_anlari(self, bas_s: float, bitis_s: float) -> tuple[float, ...]:
        cikti: list[float] = []
        k = self._cerceve_indeksi(bas_s)
        while k * self._periyot <= bitis_s:
            for an in (k * self._periyot, k * self._periyot + self._cerceve_s):
                if bas_s < an < bitis_s:
                    cikti.append(an)
            k += 1
        return tuple(sorted(cikti))


class Taramali(KaristiriciTabani):
    """Konaklar arasında gezinir; yalnız bizim kanalımızdayken etkilidir.

    Tepe gücü `surekli` ile eşittir, ortalaması konak sayısına bölünür. Konak
    dizisi `taramali_konak` hash alanından gelir.
    """

    sinif = "taramali"
    __slots__ = ("_konak_s", "_konak_sayisi")

    def __init__(self, konfig, yayilim, topoloji, ortam, tanim=None,
                 indeks=0) -> None:
        super().__init__(konfig, yayilim, topoloji, ortam, tanim, indeks)
        self._konak_s = konfig.taramali_konak_suresi_s
        self._konak_sayisi = konfig.taramali_konak_sayisi
        dogrula(self._konak_s > 0.0, "konak süresi pozitif olmalı")
        dogrula(self._konak_sayisi >= 1, "en az bir konak gerekli")

    def _konak(self, t_s: float) -> int:
        indeks = int(math.floor(t_s / self._konak_s))
        cekim = hash_cekimi("taramali_konak", self.konfig.tohum, indeks,
                            *self._uye_anahtari)
        return int(cekim * self._konak_sayisi)

    def acik_mi(self, t_s: float) -> bool:
        return self._konak(t_s) == 0            # 0 = bizim kanalımız

    def gecis_anlari(self, bas_s: float, bitis_s: float) -> tuple[float, ...]:
        cikti: list[float] = []
        k = int(math.floor(bas_s / self._konak_s))
        while k * self._konak_s <= bitis_s:
            an = k * self._konak_s
            if bas_s < an < bitis_s:
                cikti.append(an)
            k += 1
        return tuple(cikti)


class KaristiriciKumesi:
    """Birden çok karıştırıcı; tek karıştırıcının arayüzünü sunar.

    Şartname `v2/07-SIMULATOR-TASARIMI.md` §18 Y5. Alınan güç üyelerin toplamı,
    geçiş anları birleşimleridir. Taşıyıcı dinleme yalnız CSMA'ya görünen
    üyelerin gücüne bakar (`csma_guc_w`). Tek üyeli küme kurulmaz;
    `karistirici_kur` o üyeyi doğrudan döndürür.
    """

    sinif = "kume"
    __slots__ = ("uyeler", "csma_gorunur")

    def __init__(self, uyeler) -> None:
        dogrula(len(uyeler) >= 2, "küme en az iki üyeli olmalı")
        self.uyeler: tuple[KaristiriciTabani, ...] = tuple(uyeler)
        self.csma_gorunur = any(u.csma_gorunur for u in self.uyeler)

    def alinan_guc_w(self, alici: int, alici_konum: Nokta3,
                     t_s: float) -> float:
        return sum(u.alinan_guc_w(alici, alici_konum, t_s)
                   for u in self.uyeler)

    def csma_guc_w(self, alici: int, alici_konum: Nokta3,
                   t_s: float) -> float:
        return sum(u.csma_guc_w(alici, alici_konum, t_s) for u in self.uyeler)

    def csma_ya_gorunur(self, t_s: float) -> bool:
        return any(u.csma_ya_gorunur(t_s) for u in self.uyeler)

    def gecis_anlari(self, bas_s: float, bitis_s: float) -> tuple[float, ...]:
        anlar: set[float] = set()
        for u in self.uyeler:
            anlar.update(u.gecis_anlari(bas_s, bitis_s))
        return tuple(sorted(anlar))

    def devrede_mi(self, t_s: float) -> bool:
        return any(u.devrede_mi(t_s) for u in self.uyeler)

    def sahte_cerceveler(self, dugum: int, dugum_konum: Nokta3, t_s: float
                         ) -> tuple[tuple[float, float, int], ...]:
        return tuple(c for u in self.uyeler
                     for c in u.sahte_cerceveler(dugum, dugum_konum, t_s))

    @property
    def hareketli(self) -> bool:
        return any(u.hareketli for u in self.uyeler)

    def acik_mi(self, t_s: float) -> bool:
        return any(u.acik_mi(t_s) for u in self.uyeler)


_SINIFLAR = {
    "surekli": Surekli,
    "surekli_darbeli": Darbeli,
    "reaktif": Reaktif,
    "aldatici": Aldatici,
    "taramali": Taramali,
}


def karistirici_kur(konfig: Konfig, yayilim: Yayilim, topoloji: Topoloji,
                    ortam: Ortam,
                    tanimlar: tuple[KaristiriciTanimi, ...] | None = None,
                    sonumleme=None) -> Karistirici | None:
    """Senaryodan karıştırıcıyı kurar; `yok` için `None` döner.

    `tanimlar` verilmezse alanın merkezinde tek karıştırıcı kurulur. Verilirse
    her tanım bir üye olur; birden çok üye `KaristiriciKumesi` olarak döner.
    """
    sinif = konfig.karistirici_sinifi
    if sinif == "yok":
        return None
    if tanimlar is None:
        tip = _SINIFLAR.get(sinif)
        if tip is None:
            asla(f"karıştırıcı sınıfı tanımlı ama kurucusu yok: {sinif!r}")
        uyeler = [tip(konfig, yayilim, topoloji, ortam)]
    else:
        dogrula(len(tanimlar) >= 1, "tanım listesi boş olamaz")
        uyeler = []
        for indeks, tanim in enumerate(tanimlar):
            uye_sinifi = tanim.sinif or sinif
            tip = _SINIFLAR.get(uye_sinifi)
            dogrula(tip is not None,
                    f"bilinmeyen karıştırıcı sınıfı: {uye_sinifi!r}")
            uyeler.append(tip(konfig, yayilim, topoloji, ortam, tanim, indeks))
    # Karıştırıcı bağlarına sönümleme, yalnız gerçekçi kipte (K-176).
    if konfig.karistirici_gercekci:
        for u in uyeler:
            u._sonumleme = sonumleme
    return uyeler[0] if len(uyeler) == 1 else KaristiriciKumesi(uyeler)
