"""
DESPARETE 6 · B4 · yol (`v2/bilesen/B4-YOL.md`; kural numaraları kâğıdındır).
Kurallar Babel'in belirtiminden uyarlandı (RFC 8966, `protokol_kaynaklari/
rfc8966_babel.txt`; bölüm numaraları kurallarda).

B4 tek bir hedefe, geçide giden yolu tutar: ardıl ve sıralı aday listesi,
kendi maliyetim ve ilanım (tur, maliyet), döngüsüzlük (uygulanabilirlik
koşulu). Paketin yönünü seçmez: o iş B5'in (`18` §1.4 sözleşme 5).

🔒 Yalnız B1'i, B2'yi ve B3'ü okur (sözleşme 1). İletileri B6 taşır: B4
yalnız ilanı, "hemen gönder" olaylarını ve tur isteği iletilerini verir
(sözleşme 6). Ölçüm beyanları (kural 18) burada demet olarak üretilir;
simülatörün `Beyan`ına kabuk çevirir.

🔒 Maliyetler tamsayı birimdedir (B3 kural 2: 1 ETX = 64; 0xFFFF = ∞).
Turlar 16 bit, modüler karşılaştırılır.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from protokoller.desparete6_bag import KULLANILMAZ, OLAGAN, SON_CARE, BagDurumu
from protokoller.desparete6_bicim import (
    INF, MALIYET_SONSUZ, Bayraklar, Degerler, kesisim_suresi, maliyet_topla,
    sira_artir, sira_farki, ust_ile_kes)
from protokoller.desparete6_kanit import YOK, KaristirmaKaniti
from protokoller.desparete6_komsu import SILINEN, KomsuTablosu

__all__ = ["O", "S", "Aday", "TurIstegi", "Yol", "uygulanabilir"]

O, S = "O", "S"                       # aday sınıfları (kural 3)
_SINIF = {OLAGAN: O, SON_CARE: S}


@dataclass(frozen=True, slots=True)
class Aday:
    """Aday listesinin bir üyesi (kural 15)."""

    komsu: int
    m: int            # yol maliyeti, birim (kural 2)
    sinif: str        # O · S
    ardil: bool


@dataclass(frozen=True, slots=True)
class TurIstegi:
    """B6'nın göndereceği tur isteği iletisi (kural 4a, 10, 10a, 11, 12)."""

    hedef: int | None     # None: çoklu yayın (açlık)
    istenen: int
    kalan: int
    tur: str              # aclik · yok_sayma · tercih · sure · iletme


def uygulanabilir(tur: int, c: int, fd: tuple[int, int] | None) -> bool:
    """Kural 1 (RFC 8966 §3.5.1): ∞; FD yok; daha yeni tur; aynı turda FD'den
    kesin küçük maliyet."""
    if c >= MALIYET_SONSUZ or fd is None:
        return True
    f = sira_farki(tur, fd[0])
    return f > 0 or (f == 0 and c < fd[1])


class _Ilan:
    """Komşu j'nin son ilanı ve ona bağlı kayıtlar (§3)."""

    __slots__ = ("tur", "C", "t", "yeni", "ms", "ms_t", "sure_gitti",
                 "aday", "korundu")

    def __init__(self) -> None:
        self.tur = 0
        self.C = MALIYET_SONSUZ
        self.t = -INF
        self.yeni = False           # son kancadan beri gelen ilan
        self.ms: float | None = None    # düzgünleştirilmiş maliyet (kural 6)
        self.ms_t = 0.0
        self.sure_gitti = False     # kural 4a: bu ilan için istek gitti mi
        self.aday = False           # bir önceki seçimde aday mıydı (tanı)
        self.korundu = False        # ilanın yaşı kendi aralığımla korundu (tanı)


class _Bilgi:
    """Bir kancada komşu j'nin değerlendirmesi (kural 1–4)."""

    __slots__ = ("j", "sinif", "M", "sonsuz", "bayat", "uyg", "m", "aday",
                 "C")

    def __init__(self) -> None:
        self.sinif: str | None = None
        self.bayat = False


class Yol:
    """B4."""

    __slots__ = (
        "kimlik", "gecit", "gecit_mi", "d", "b", "_ilan", "ardil", "_kabul",
        "C", "ilan_tur", "fd", "_fd_t", "_yok", "_aclik_sonraki",
        "_aclik_kalan", "_aclik_dizi", "_aclik_bas", "_istek_1011",
        "_son_10a", "_tercih_hedef", "_iletilen", "_gelen", "tur", "_donus",
        "_son_olay_no", "_beyan_ardil", "_kopuk", "_kendi_onceki",
        "_C_onceki", "_son_t", "_simdi", "_adaylar", "_bilgi", "hemen",
        "istekler",
        "ardil_degisti", "onceki_ardil", "beyanlar", "omurle_dusen",
        "sayac")

    def __init__(self, kimlik: int, gecit: int, d: Degerler,
                 b: Bayraklar) -> None:
        self.kimlik = kimlik
        self.gecit = gecit
        self.gecit_mi = kimlik == gecit
        self.d = d
        self.b = b
        self._ilan: dict[int, _Ilan] = {}
        self.ardil: int | None = None
        self._kabul: tuple[int, int] | None = None      # ardılın kabul edilen ilanı
        self.C = 0 if self.gecit_mi else MALIYET_SONSUZ
        self.tur = d.TUR_BASLANGIC                      # geçitte kendi turum
        self.ilan_tur = self.tur if self.gecit_mi else 0
        self.fd: tuple[int, int] | None = None
        self._fd_t = -INF
        self._yok: list | None = None                   # [başlangıç, istek gitti]
        self._aclik_sonraki: float | None = None        # dizinin sonraki gönderimi
        self._aclik_kalan = 0
        self._aclik_dizi = -INF                         # dizinin başladığı an
        self._aclik_bas: float | None = None            # açlık bölümünün başı
        self._istek_1011: list[tuple[int, float]] = []  # kural 10 ve 11 (10a bekler)
        self._son_10a: float | None = None
        self._tercih_hedef: tuple[int, float] | None = None   # tanı
        self._iletilen: list[list] = []                 # [istenen, isteyen, an]
        self._gelen: list[tuple[int, int, int]] = []    # bu kancanın istekleri
        self._donus: dict[int, tuple[int, int]] = {}    # kural 17
        self._son_olay_no = 0
        self._beyan_ardil: int | None = None
        self._kopuk: set[int] = set()
        self._kendi_onceki = False
        self._C_onceki = self.C
        self._son_t: float | None = None                # önceki niyetli kanca
        self._simdi = 0.0                               # bu kanca
        self._adaylar: tuple[Aday, ...] = ()
        self._bilgi: dict[int, _Bilgi] = {}
        # Kanca başına olaylar (§3): bir sonraki kancanın başında boşalır.
        self.hemen: set[str] = set()
        self.istekler: list[TurIstegi] = []
        self.ardil_degisti = False
        self.onceki_ardil: int | None = None
        self.beyanlar: list[tuple[str, int]] = []
        self.omurle_dusen: list[tuple[int, bool]] = []
        self.sayac: dict[str, float] = {k: 0 for k in (
            "aclik_bolum", "aclik_ilk", "aclik_kok_sonsuz", "aclik_kok_omur",
            "aclik_kok_uygulanamaz", "aclik_kok_kullanilmaz",
            "aclik_kok_silindi", "tur_artisi", "istek_aclik",
            "istek_yok_sayma", "istek_tercih", "istek_sure", "istek_iletme",
            "istek_bastirilan", "istek_alicisiz", "yok_sayma",
            "yok_sayma_kabul", "yok_sayma_doldu", "ardil_zorunlu",
            "ardil_istege_bagli", "ardil_s_dusme", "s_secim",
            "omurle_dusen_aday", "omurle_dusen_ardil", "sure_tazeledi",
            "sure_yanitsiz", "tercih_acti", "kendi_korudu",
            "ayni_dugume_donus", "kopma", "rota_kuruldu", "hemen_gonder")}
        for k in ("aclik_sure", "s_ardil_sure", "tercih_acilma_sure",
                  "maliyet_toplam", "maliyet_ornek"):
            self.sayac[k] = 0.0

    # ==================================================================
    # Gözlem — kabuk çağırır (kural 16 adım 1, kural 17)
    # ==================================================================
    def kanca_basi(self) -> None:
        self.hemen.clear()
        self.istekler.clear()
        self.ardil_degisti = False
        self.onceki_ardil = None
        self.beyanlar.clear()
        self.omurle_dusen.clear()

    def ilan_al(self, j: int, t: float, tur: int, C: int,
                b1: KomsuTablosu) -> None:
        """Selamdaki ilan (B6 çözer). B1'in olayları önce işlenir: j aynı
        kancada silinip bu selamla yeniden kaydedildiyse eski kayıt gider,
        yeni ilan kalır."""
        self._b1_olaylari(b1)
        r = self._ilan.get(j)
        if r is None:
            r = self._ilan[j] = _Ilan()
        elif r.sure_gitti and r.C < MALIYET_SONSUZ:
            self.sayac["sure_tazeledi"] += 1
        r.tur, r.C, r.t = int(tur), int(C), t
        r.yeni = True
        r.sure_gitti = False                        # kural 4a: yeni ilanla baştan
        r.korundu = False

    def istek_al(self, g: int, t: float, istenen: int, kalan: int) -> None:
        """Tur isteği (B6 çözer); kural 12 bu kancanın 9. adımında."""
        self._gelen.append((g, int(istenen), int(kalan)))

    def paket_gordu(self, kaynak: int, kaynak_sira: int, atlama: int) -> None:
        """Kural 17 (yalnız tanı): aynı paket daha büyük atlama sayısıyla
        yeniden gelirse sayılır; kaynak başına en yeni paket tutulur."""
        k = self._donus.get(kaynak)
        if k is None or sira_farki(kaynak_sira, k[0]) > 0:
            self._donus[kaynak] = (kaynak_sira, atlama)
        elif kaynak_sira == k[0] and atlama > k[1]:
            self.sayac["ayni_dugume_donus"] += 1
            self._donus[kaynak] = (kaynak_sira, atlama)

    # ==================================================================
    # Kural 16: her niyetli kancada, B3'ten sonra
    # ==================================================================
    def guncelle(self, t: float, b1: KomsuTablosu, b2: KaristirmaKaniti,
                 b3: BagDurumu) -> None:
        d, b = self.d, self.b
        dt = 0.0 if self._son_t is None else max(0.0, t - self._son_t)
        self._simdi = t
        self._b1_olaylari(b1)
        self._temizle(t)
        kendi = b.katman_etkin and b2.durum != YOK
        kendi_ar = (ust_ile_kes(b2.kendi_araliklar(), d.HARIC_UST_S)
                    if b.katman_etkin else ())
        if self.gecit_mi:
            self.C, self.ilan_tur = 0, self.tur
            self._istekleri_isle(t)                      # adım 9
            self._son_t = t
            return
        # Adım 2–3: ilanın ömrü, uygulanabilirlik, aday kümesi.
        bilgi = self._degerlendir(t, b1, b3, kendi_ar)
        # Adım 4: ardıldan gelen ilan ve yok sayma (kural 10).
        self._yok_sayma(t, bilgi, kendi)
        # Adım 5: seçim (kural 5–7).
        self._sec(t, bilgi)
        # Adım 6: ilan ve FD (kural 8–9).
        self._ilan_ver(t, bilgi)
        # Adım 7: açlık (kural 11).
        self._aclik(t, bilgi, kendi)
        # Adım 8: süre dolmadan istek (4a) ve tercih edilir ilan (10a).
        if self.ardil is not None and not kendi:
            self._sure_istegi(t, b1, kendi_ar)
            self._tercih_istegi(t, bilgi)
        # Adım 9: istekler (kural 12).
        self._istekleri_isle(t)
        # Adım 10: ölçüm beyanları (kural 18).
        self._beyan(bilgi)
        self._tanilar(t, dt, bilgi)
        if (self.C >= MALIYET_SONSUZ) != (self._C_onceki >= MALIYET_SONSUZ):
            self._hemen("sonsuz_sonlu")                  # kural 15
        self._C_onceki = self.C
        self._kendi_onceki = kendi
        self._son_t = t
        for r in self._ilan.values():
            r.yeni = False

    # ==================================================================
    # Çıktılar (kural 15)
    # ==================================================================
    def ilan(self) -> tuple[int, int]:
        """(tur, C) — B6 selama koyar."""
        return self.ilan_tur, self.C

    @property
    def aclik(self) -> bool:
        """Açlık (B7): geçit değilim ve ardılım yok."""
        return not self.gecit_mi and self.ardil is None

    def aday_listesi(self) -> tuple[Aday, ...]:
        """O sınıfı `m_j` sırasıyla, sonra S sınıfı."""
        return self._adaylar

    def sure_istegi_ani(self, t: float, b1: KomsuTablosu,
                        b2: KaristirmaKaniti) -> float:
        """B4 Ö-5, B6 kural 13: ardılın ilanının yaşının (`ILAN_OMUR_KAT` −
        `SURE_ISTEK_PAYI`) · a'ya ulaşacağı an. İstek gittiyse, ardıl yoksa
        ya da kendi aralığım sürüyorsa (yaş durur) ∞."""
        d, b = self.d, self.b
        if not b.sure_istegi_etkin or self.ardil is None or self.gecit_mi:
            return INF
        r = self._ilan.get(self.ardil)
        a = b1.aralik(self.ardil)
        if r is None or a is None or r.C >= MALIYET_SONSUZ or r.sure_gitti:
            return INF
        kendi_ar = (ust_ile_kes(b2.kendi_araliklar(), d.HARIC_UST_S)
                    if b.katman_etkin else ())
        hedef = (d.ILAN_OMUR_KAT - d.SURE_ISTEK_PAYI) * a
        return max(t, _yas_ani(r.t, hedef, kendi_ar))

    # ==================================================================
    # Adımlar
    # ==================================================================
    def _degerlendir(self, t, b1, b3, kendi_ar) -> dict[int, _Bilgi]:
        """Kural 1–4. Ardılda uygulanabilirlik ve maliyet kabul edilen
        ilanla, tazelik son ilanla (kural 3); öteki komşularda son ilanla."""
        d, b = self.d, self.b
        cikti: dict[int, _Bilgi] = {}
        for j in b1.komsu_kumesi():
            r = self._ilan.get(j)
            if r is None:
                continue
            x = _Bilgi()
            x.j = j
            durum = b3.durum(j)
            x.sinif = _SINIF.get(durum)
            x.M = b3.maliyet(j)[1]
            x.sonsuz = r.C >= MALIYET_SONSUZ
            if b.ilan_omru and not x.sonsuz:
                sinir = d.ILAN_OMUR_KAT * b1.aralik(j)
                ham = t - r.t
                if ham > sinir and kendi_ar:
                    yas = ham - kesisim_suresi(r.t, t, kendi_ar)
                    if yas <= sinir and not r.korundu:
                        r.korundu = True
                        self.sayac["kendi_korudu"] += 1
                else:
                    yas = ham
                x.bayat = yas > sinir
            if j == self.ardil and self._kabul is not None:
                tur, c = self._kabul
            else:
                tur, c = r.tur, r.C
            x.C = c
            x.uyg = uygulanabilir(tur, c, self.fd)
            x.m = maliyet_topla(x.M, c)
            x.aday = (durum != KULLANILMAZ and not x.sonsuz and not x.bayat
                      and x.uyg)
            cikti[j] = x
        self._bilgi = cikti
        return cikti

    def _yok_sayma(self, t: float, bilgi, kendi: bool) -> None:
        """Kural 10: ardıldan gelen ilan. Uygulanabilir: kabul. ∞: yok
        sayılmaz (ardıl aday olmaktan çıkar). Sonlu ve uygulanamaz: yok
        sayılır; ilk yok saymada ardıla tek alıcılı tur isteği. Yok sayma en
        çok `YOK_SAYMA_S` sürer; süre dolunca son ilan uygulanır, uygulanamıyorsa
        ardıl aday olmaktan çıkar."""
        if self.ardil is None:
            self._yok = None
            return
        x = bilgi.get(self.ardil)
        r = self._ilan.get(self.ardil)
        if x is None or r is None:
            self._yok = None
            return
        son_uyg = uygulanabilir(r.tur, r.C, self.fd)
        if r.yeni and not x.sonsuz:
            if son_uyg:
                if self._yok is not None:
                    self.sayac["yok_sayma_kabul"] += 1
                self._kabul_et(r, x)
                self._yok = None
            elif self._yok is None:
                self._yok = [r.t, False]
                self.sayac["yok_sayma"] += 1
                if not kendi:                           # kural 14
                    self._istek(self.ardil, self._istenen(), self.d.ISTEK_ATLAMA,
                                "yok_sayma")
                    self._yok[1] = True
        if self._yok is not None and t >= self._yok[0] + self.d.YOK_SAYMA_S:
            self.sayac["yok_sayma_doldu"] += 1
            self._yok = None
            if son_uyg and not x.sonsuz:
                self._kabul_et(r, x)
            else:
                x.aday = False                          # ardıl aday değil

    def _kabul_et(self, r: _Ilan, x: _Bilgi) -> None:
        self._kabul = (r.tur, r.C)
        x.C = r.C
        x.uyg = True
        x.m = maliyet_topla(x.M, r.C)
        x.aday = x.sinif is not None and not x.bayat and not x.sonsuz

    def _sec(self, t: float, bilgi) -> None:
        """Kural 5–7."""
        d, b = self.d, self.b
        adaylar = [x for x in bilgi.values() if x.aday]
        # Kural 6: düzgünleştirilmiş maliyet, her seçimde her aday için.
        for j, r in self._ilan.items():
            x = bilgi.get(j)
            if x is not None and x.aday:
                if r.ms is None:
                    r.ms = float(x.m)
                else:
                    dt = max(0.0, t - r.ms_t)
                    r.ms += (x.m - r.ms) * (1.0 - math.exp(-dt / d.DUZ_S))
                r.ms_t = t
            else:
                r.ms = None
        o = [x for x in adaylar if x.sinif == O]
        s = [x for x in adaylar if x.sinif == S]
        ard = bilgi.get(self.ardil) if self.ardil is not None else None
        ard_aday = ard is not None and ard.aday
        if not ard_aday or (ard.sinif == S and o):
            havuz = o or s
            yeni = (min(havuz, key=lambda x: (x.m, x.j != self.ardil, x.M,
                                              x.j)).j if havuz else None)
            if yeni is not None and yeni != self.ardil:
                if ard_aday:
                    self.sayac["ardil_s_dusme"] += 1     # S'deki ardıldan O'ya
                else:
                    self.sayac["ardil_zorunlu"] += 1
        else:
            havuz = [x for x in (o if ard.sinif == O else s)
                     if x.j != self.ardil and x.m < ard.m
                     and (not b.duzgun_gecis
                          or self._ilan[x.j].ms < self._ilan[self.ardil].ms)]
            yeni = (min(havuz, key=lambda x: (x.m, x.M, x.j)).j if havuz
                    else self.ardil)
            if yeni != self.ardil:
                self.sayac["ardil_istege_bagli"] += 1
        if yeni != self.ardil:
            self.onceki_ardil = self.ardil
            self.ardil_degisti = True
            self.ardil = yeni
            self._yok = None
            if yeni is not None:
                r = self._ilan[yeni]
                self._kabul = (r.tur, r.C)
                r.sure_gitti = False                    # ardıl değişince silinir
                if bilgi[yeni].sinif == S:
                    self.sayac["s_secim"] += 1
            else:
                self._kabul = None
        # Aday listesi (kural 15): O `m_j` sırasıyla, sonra S.
        sirali = sorted(o, key=lambda x: (x.m, x.M, x.j)) + sorted(
            s, key=lambda x: (x.m, x.M, x.j))
        self._adaylar = tuple(Aday(x.j, x.m, x.sinif, x.j == self.ardil)
                              for x in sirali)

    def _ilan_ver(self, t: float, bilgi) -> None:
        """Kural 7–9."""
        if self.ardil is None:
            self.C = MALIYET_SONSUZ
            self.ilan_tur = self.fd[0] if self.fd is not None else 0
            return
        x = bilgi[self.ardil]
        tur, c = self._kabul
        self.C = maliyet_topla(x.M, c)
        self.ilan_tur = tur
        if self.C < MALIYET_SONSUZ:                     # kural 9
            if self.fd is None or sira_farki(tur, self.fd[0]) > 0:
                self.fd = (tur, self.C)
            elif tur == self.fd[0] and self.C < self.fd[1]:
                self.fd = (tur, self.C)
            self._fd_t = t

    def _aclik(self, t: float, bilgi, kendi: bool) -> None:
        """Kural 11 ve 14: aday yoksa ∞ ilan edilir (adım 6). Tur isteği
        yalnız en az bir komşunun ilanı sonlu ve taze ama uygulanamazsa ve o
        bağ KULLANILMAZ değilse; hemen ve `ISTEK_YINELEME` kez
        `ISTEK_ARALIK_S` arayla; açlık sürerse dizi `ISTEK_ARA_S`'de bir."""
        d = self.d
        if self.ardil is not None:
            self._aclik_sonraki = None
            return
        kosul = any(x.sinif is not None and not x.sonsuz and not x.bayat
                    and not x.uyg for x in bilgi.values())
        if not kosul:
            self._aclik_sonraki = None
            return
        if kendi:                                       # kural 14: bekler
            return
        cikis = self._kendi_onceki                      # kendi durumumdan çıkış
        if self._aclik_sonraki is None or cikis:
            self._aclik_baslat(t)
        elif self._aclik_kalan > 0 and t >= self._aclik_sonraki:
            self._aclik_gonder(t)
            self._aclik_kalan -= 1
        elif self._aclik_kalan == 0 and t >= self._aclik_dizi + d.ISTEK_ARA_S:
            self._aclik_baslat(t)

    def _aclik_baslat(self, t: float) -> None:
        self._aclik_dizi = t
        self._aclik_kalan = self.d.ISTEK_YINELEME
        self._aclik_gonder(t)

    def _aclik_gonder(self, t: float) -> None:
        self._istek(None, self._istenen(), self.d.ISTEK_ATLAMA, "aclik")
        self._aclik_sonraki = t + self.d.ISTEK_ARALIK_S

    def _sure_istegi(self, t: float, b1: KomsuTablosu, kendi_ar) -> None:
        """Kural 4a: ardılın son ilanı sonlu ve yaşı (`ILAN_OMUR_KAT` −
        `SURE_ISTEK_PAYI`) · a'ya ulaştıysa, ilan başına bir rota isteği:
        istenen tur ilanın turu, kalan atlama 1."""
        d = self.d
        if not self.b.sure_istegi_etkin:
            return
        r = self._ilan.get(self.ardil)
        a = b1.aralik(self.ardil)
        if r is None or a is None or r.C >= MALIYET_SONSUZ or r.sure_gitti:
            return
        yas = (t - r.t) - (kesisim_suresi(r.t, t, kendi_ar) if kendi_ar else 0.0)
        if yas >= (d.ILAN_OMUR_KAT - d.SURE_ISTEK_PAYI) * a:
            self._istek(self.ardil, r.tur, 1, "sure")
            r.sure_gitti = True

    def _tercih_istegi(self, t: float, bilgi) -> None:
        """Kural 10a: aday olmayan, sıralamada ardıldan önce gelen ve ilan
        ettiği maliyet benimkinden küçük komşuya tek alıcılı tur isteği."""
        d = self.d
        if not self.b.tercih_istegi:
            return
        istenen = self._istenen()
        if self._son_10a is not None and t - self._son_10a <= d.YOK_SAYMA_S:
            return
        if any(sira_farki(x, istenen) >= 0 for x, _ in self._istek_1011):
            return
        ard = bilgi.get(self.ardil)
        if ard is None:
            return
        uygun = []
        for x in bilgi.values():
            if (x.j == self.ardil or x.aday or x.sinif is None or x.sonsuz
                    or x.bayat or x.uyg):
                continue
            once = ((x.sinif == O and ard.sinif == S)
                    or (x.sinif == ard.sinif
                        and x.m + d.TERCIH_FARKI <= ard.m))
            if once and x.C < self.C:
                uygun.append(x)
        if not uygun:
            return
        hedef = min(uygun, key=lambda x: (x.sinif != O, x.m, x.M, x.j))
        self._istek(hedef.j, istenen, d.ISTEK_ATLAMA, "tercih")
        self._son_10a = t
        self._tercih_hedef = (hedef.j, t)

    def _istekleri_isle(self, t: float) -> None:
        """Kural 12 (RFC 8966 §3.8.1)."""
        d = self.d
        sonlu = self.gecit_mi or self.C < MALIYET_SONSUZ
        rota_tur = self.tur if self.gecit_mi else self.ilan_tur
        for g, istenen, kalan in self._gelen:
            if sonlu and sira_farki(rota_tur, istenen) >= 0:
                self._hemen("istek_yaniti")
            elif kalan == 1 and not sonlu:
                self._hemen("rota_istegi_sonsuz")      # RFC §3.8.1.1, MUST
            elif self.gecit_mi:
                self.tur = sira_artir(self.tur)          # bir istekle en çok bir
                self.ilan_tur = self.tur
                rota_tur = self.tur
                self.sayac["tur_artisi"] += 1
                self._hemen("tur_artti")
            elif sonlu and kalan >= 2:
                self._ilet(t, g, istenen, kalan)
        self._gelen.clear()
        # Tutulan bir istek varken rotamın turu ≥ t olursa yanıt geri yayılır.
        if sonlu:
            kalanlar = []
            for x in self._iletilen:
                if sira_farki(rota_tur, x[0]) >= 0:
                    self._hemen("tutulan_istek")
                else:
                    kalanlar.append(x)
            self._iletilen = kalanlar

    def _ilet(self, t: float, g: int, istenen: int, kalan: int) -> None:
        d = self.d
        for x in self._iletilen:                        # yinelenen istek
            if (sira_farki(x[0], istenen) >= 0
                    and t - x[2] <= d.ISTEK_BASTIRMA_S):
                x[2] = t
                self.sayac["istek_bastirilan"] += 1
                return
        alici = None
        if self.ardil is not None and self.ardil != g:
            alici = self.ardil
        else:
            for a in self._adaylar:
                if a.komsu != g:
                    alici = a.komsu
                    break
        if alici is None:
            yedek = [x for x in self._bilgi.values()
                     if x.j != g and x.sinif is not None and not x.sonsuz
                     and not x.bayat and not x.uyg]
            if yedek:
                alici = min(yedek, key=lambda x: (x.sinif != O, x.m, x.M,
                                                  x.j)).j
        if alici is None:
            self.sayac["istek_alicisiz"] += 1
            return
        self._istek(alici, istenen, kalan - 1, "iletme")
        self._iletilen.append([istenen, g, t])

    def _beyan(self, bilgi) -> None:
        """Kural 18: kopma ve rota kuruldu (anlamları Babel-a'nınkiyle aynı)."""
        k = self._beyan_ardil
        if k is not None and (k not in bilgi or not bilgi[k].aday):
            x = bilgi.get(k)
            if x is None:
                sebep = "silindi"
            elif x.sinif is None:
                sebep = "kullanilmaz"
            elif x.bayat and not x.sonsuz:
                sebep = "omur"
            else:
                sebep = None                            # S, ∞, uygulanamaz
            if sebep is not None:
                self.beyanlar.append(("kopma", k))
                self._kopuk.add(k)
                self.sayac["kopma"] += 1
        if self.ardil is not None and self._kopuk:
            for j in sorted(self._kopuk):
                self.beyanlar.append(("rota_kuruldu", j))
                self.sayac["rota_kuruldu"] += 1
            self._kopuk.clear()
        self._beyan_ardil = self.ardil

    # ==================================================================
    # Yardımcılar
    # ==================================================================
    def _istenen(self) -> int:
        """FD.tur + 1 (FD yoksa 1)."""
        return sira_artir(self.fd[0]) if self.fd is not None else 1

    def _istek(self, hedef, istenen: int, kalan: int, tur: str) -> None:
        self.istekler.append(TurIstegi(hedef, istenen, kalan, tur))
        self.sayac[f"istek_{tur}"] += 1
        if tur in ("aclik", "yok_sayma"):
            self._istek_1011.append((istenen, self._simdi))

    def _hemen(self, sebep: str) -> None:
        self.hemen.add(sebep)
        self.sayac["hemen_gonder"] += 1

    def _temizle(self, t: float) -> None:
        d = self.d
        self._istek_1011 = [x for x in self._istek_1011
                            if t - x[1] <= d.YOK_SAYMA_S]
        if self._son_10a is not None and t - self._son_10a > d.YOK_SAYMA_S:
            self._son_10a = None
        self._iletilen = [x for x in self._iletilen
                          if t - x[2] <= d.ISTEK_ANIMSA_S]
        if self.fd is not None and t - self._fd_t > d.FD_UNUT_S:
            self.fd = None                              # kural 9

    def _tanilar(self, t: float, dt: float, bilgi) -> None:
        """Ölçümde sayılacak tanı (§13); dt, önceki niyetli kancadan beri."""
        if self.ardil is None:
            if self._aclik_bas is None:
                self._aclik_bas = t
                self.sayac["aclik_bolum"] += 1
                kok = self._aclik_koku(bilgi)
                self.sayac[f"aclik_{kok}"] += 1
            self.sayac["aclik_sure"] += dt
        else:
            self._aclik_bas = None
            if bilgi[self.ardil].sinif == S:
                self.sayac["s_ardil_sure"] += dt
            self.sayac["maliyet_toplam"] += self.C
            self.sayac["maliyet_ornek"] += 1
        for j, r in self._ilan.items():
            x = bilgi.get(j)
            aday = x is not None and x.aday
            if r.aday and not aday and x is not None and x.bayat \
                    and not x.sonsuz:
                ardil_mi = j == self.onceki_ardil
                self.omurle_dusen.append((j, ardil_mi))
                self.sayac["omurle_dusen_aday"] += 1
                if ardil_mi:
                    self.sayac["omurle_dusen_ardil"] += 1
                if r.sure_gitti:
                    self.sayac["sure_yanitsiz"] += 1
            r.aday = aday
        if self._tercih_hedef is not None:
            j, t0 = self._tercih_hedef
            x = bilgi.get(j)
            if x is not None and x.aday:
                self.sayac["tercih_acti"] += 1
                self.sayac["tercih_acilma_sure"] += t - t0
                self._tercih_hedef = None
            elif t - t0 > self.d.YOK_SAYMA_S:
                self._tercih_hedef = None

    def _aclik_koku(self, bilgi) -> str:
        k = self.onceki_ardil
        if k is None:
            return "ilk"
        x = bilgi.get(k)
        if x is None:
            return "kok_silindi"
        if x.sinif is None:
            return "kok_kullanilmaz"
        if x.sonsuz:
            return "kok_sonsuz"
        if x.bayat:
            return "kok_omur"
        return "kok_uygulanamaz"

    def _b1_olaylari(self, b1: KomsuTablosu) -> None:
        for no, tur, j in b1.olaylar(self._son_olay_no):
            self._son_olay_no = no
            if tur == SILINEN:
                self._ilan.pop(j, None)


def _yas_ani(t0: float, hedef: float, araliklar) -> float:
    """Yaşın (t0'dan beri, `araliklar`a düşen süre çıkarılarak) `hedef`e
    ulaştığı an; sürmekteki bir aralık yaşı durdurursa ∞."""
    parcalar = sorted(araliklar)
    x, kalan = t0, hedef
    i = 0
    birlesik: list[list[float]] = []
    for b, s in parcalar:                               # birleşim
        if birlesik and b <= birlesik[-1][1]:
            birlesik[-1][1] = max(birlesik[-1][1], s)
        else:
            birlesik.append([b, s])
    while i < len(birlesik):
        b, s = birlesik[i]
        i += 1
        if s <= x:
            continue
        if b > x:
            if b - x >= kalan:
                return x + kalan
            kalan -= b - x
        x = max(x, s)
        if x == INF:
            return INF
    return x + kalan
