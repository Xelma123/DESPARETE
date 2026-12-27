"""OLSR (RFC 3626), `OLSR-d` sürümü: §13 kapalı (K-196), §8.2.1'in koşulu
harfiyen (K-223). Denetim kaydı
`arsiv/teshis/olsr_sadakat_2026-10-09/denetim.md`, uygulanmayan özellikler
`olsr_bicim.py` başlığında.

Modül yalnız `sim2/gozlem/`i içe aktarır. Bağ kalitesini kendisi ölçer: bağ
histerezisi (§14) komşunun paket sıra numaralarındaki boşluklardan ve sessizlik
sürelerinden beslenir. Parametreler RFC 3626 §18'in varsayılanlarıdır; tek
istisna süpürme aralığıdır.

Titreşim (§3.5): "Actual message interval = MESSAGE_INTERVAL − jitter", jitter
`U(0, MAXJITTER)`. Ortalama HELLO aralığı 1,75 s olur. Her HELLO sonrakini
`Uyandirma(ARALIK − MAXJITTER, jitter=MAXJITTER)` ile çizelgeler.

Süpürme aralığı `HELLO_INTERVAL / 2` = 1,0 s'dir; RFC periyot tanımlamaz.
Histerezisin uzun sessizlik kuralını işletir ve süresi dolan girdileri
temizler. AODV'nin süpürmesiyle aynı aralıktır. Yönlendirme kararı buna bağlı
değildir, süresi dolmuş girdiler karar anında süzülür.

Paket sıra numarası RFC'de paket havaya çıkarken verilir (§3.3.1). Kontrol
düzleminde ise titreşim, istek oluşturulduktan sonra uygulanır
(`KontrolIstegi.jitter_s`), bu yüzden numaralar havada sıra dışı gelebilir.
Boşluk hemen kayıp sayılmaz, eksik numara titreşimin üst sınırı olan
`MAXJITTER` kadar beklenir; yoksa histerezis sahte kayıplarla sağlam bağları
düşürürdü.

Ölçüm beyanları AODV ile aynı anlamdadır (K-139):

    kopma(K)         simetrik komşu K kaybedildi ve yönlendirme tablosunda en
                     az bir hedefin sonraki atlamasıydı
    rota_kuruldu(K)  K'nin kaybının etkilediği bir hedefe yeniden rota var
    rota_gecersiz    daha önce rotası olan bir hedefe artık rota yok
"""

from __future__ import annotations

from dataclasses import dataclass

from sim2.gozlem.karar import Beyan, Karar
from sim2.gozlem.kontrol import KontrolIstegi, Uyandirma
from sim2.gozlem.pencere import Gozlem
from protokoller.olsr_bicim import (
    ASYM_LINK, DUP_HOLD_TIME_S, HELLO, HELLO_INTERVAL_S, HYST_SCALING,
    HYST_THRESHOLD_HIGH, HYST_THRESHOLD_LOW, LOST_LINK, MAXJITTER_S,
    MPR_NEIGH, NEIGHB_HOLD_TIME_S, NOT_NEIGH, SYM_LINK, SYM_NEIGH, TC,
    TC_INTERVAL_S, TC_TTL, TIP_HELLO, TIP_TC, TOP_HOLD_TIME_S, UNSPEC_LINK,
    WILL_ALWAYS, WILL_DEFAULT, WILL_NEVER, bag_kodu, bag_kodu_coz,
    zaman_coz, zaman_kodla)

__all__ = ["OLSR"]

_ALAN_16 = 0xFFFF
# Süpürme aralığı (modül başlığı); RFC sabiti değildir.
BAKIM_ARALIGI_S: float = HELLO_INTERVAL_S / 2
# Vtime/Htime alanları her mesajda aynıdır, bir kez kodlanır.
_VTIME_HELLO = zaman_kodla(NEIGHB_HOLD_TIME_S)
_VTIME_TC = zaman_kodla(TOP_HOLD_TIME_S)
_HTIME = zaman_kodla(HELLO_INTERVAL_S)


def _sira_buyuk(s1: int, s2: int) -> bool:
    """Sarmalı karşılaştırma (§19): `s1`, `s2`den büyük mü."""
    return ((s1 > s2 and s1 - s2 <= _ALAN_16 // 2)
            or (s2 > s1 and s2 - s1 > _ALAN_16 // 2))


@dataclass(slots=True)
class _Bag:
    """Bağ girdisi (§4.2.1). Tek arayüz: komşu arayüzü = komşu."""
    sym_bitis: float                # L_SYM_time
    asym_bitis: float               # L_ASYM_time
    bitis: float                    # L_time, dolunca girdi silinir


@dataclass(slots=True)
class _Hist:
    """Histerezis alanları (§14.1); komşu ilk duyulduğunda kurulur.

    Bağ girdisinden ayrı tutulur: komşudan HELLO'dan önce TC gelebilir, bağ
    girdisini ise yalnız HELLO kurar (§7.1.1). Bağ girdisi silinip yeniden
    kurulsa da kalite sürer.
    """
    kalite: float                   # L_link_quality
    bekleyen: bool                  # L_link_pending
    kayip_bitis: float              # L_LOST_LINK_time
    son_psn: int
    son_duyulma_s: float
    htime_s: float                  # komşunun HELLO aralığı (son Htime)
    sessiz_sayilan: int             # bu sessizlik döneminde sayılmış kayıp
    # Sessizlik kuralının önceden saydığı, sıra numarasından henüz
    # doğrulanmamış kayıp. Kayıp kesinleşince önce buradan düşülür, iki kez
    # sayılmaz.
    sessiz_kredi: int
    # Eksik sıra numarası → kesinleşme anı (`MAXJITTER` sonra).
    eksik: dict[int, float]


class OLSR:
    """Optimized Link State Routing (RFC 3626)."""

    ad = "olsr"
    # Kendi HELLO'sunu kendi RFC hızında (2 s) gönderir (`13` §03.8).
    kosum_beaconi = False

    __slots__ = ("kimlik", "_psn", "_msn", "_ansn", "_bag", "_hist", "_istek",
                 "_iki", "_mpr", "_secici", "_topoloji", "_tekrar", "_rota",
                 "_kirli", "_yenile_s", "_sym_onceki", "_kopuk", "_bilinen",
                 "_ilan", "_bos_tc_bitis", "_erken_tc_verildi", "_basladi",
                 "_sayac", "_s13")

    def __init__(self, kimlik: int, s13: bool = False) -> None:
        """`s13`: RFC 3626 §13 bağ katmanı bildirimi (MAY). Varsayılan kapalı
        (K-196); referans dünyada OLSR'a zarar veriyor (K-193: §13'süz +0,031,
        +0,028, +0,105). `s13=True` `OLSR-b`yi verir."""
        self.kimlik = kimlik
        self._s13 = bool(s13)
        self._psn = 0                   # §3.3.1, paket sıra numarası
        self._msn = 0                   # §3.3.2, mesaj sıra numarası
        self._ansn = 0                  # §9.2, ilan edilen komşu sırası
        self._bag: dict[int, _Bag] = {}
        self._hist: dict[int, _Hist] = {}
        self._istek: dict[int, int] = {}            # N_willingness
        self._iki: dict[tuple[int, int], float] = {}  # (N, 2-atlama) → N_time
        self._mpr: frozenset[int] = frozenset()
        self._secici: dict[int, float] = {}         # MS_main_addr → MS_time
        # (T_dest, T_last) → (T_seq, T_time)
        self._topoloji: dict[tuple[int, int], tuple[int, float]] = {}
        # (D_addr, D_seq_num) → (D_retransmitted, D_time)
        self._tekrar: dict[tuple[int, int], tuple[bool, float]] = {}
        self._rota: dict[int, tuple[int, int]] = {}  # hedef → (sonraki, uzaklık)
        self._kirli = True
        self._yenile_s = float("inf")   # en erken girdi bitişi (tembel süzme)
        self._sym_onceki: frozenset[int] = frozenset()
        # Ölçüm durumu, karara girmez (K-139).
        self._kopuk: dict[int, set[int]] = {}
        self._bilinen: set[int] = set()
        self._ilan: frozenset[int] = frozenset()
        self._bos_tc_bitis = float("-inf")
        self._erken_tc_verildi = False
        self._basladi = False
        self._sayac: dict[str, int] = {
            "hello_uretilen": 0, "tc_uretilen": 0, "tc_iletilen": 0,
            "tc_islenen": 0, "tc_sira_disi": 0, "tc_tekrar": 0,
            "tc_simetriksiz": 0, "erken_tc": 0, "rota_hesap": 0,
            "hist_kayip_psn": 0, "hist_kayip_sessiz": 0,
            "komsu_kaybi": 0, "bag_katmani_kopma": 0,
        }

    # --- sıra numaraları ---
    def _psn_al(self) -> int:
        self._psn = (self._psn + 1) & _ALAN_16
        return self._psn

    def _msn_al(self) -> int:
        self._msn = (self._msn + 1) & _ALAN_16
        return self._msn

    # --- §14: bağ histerezisi ---
    def _histerezis_paket(self, ni: int, psn: int, simdi_s: float) -> None:
        """Komşudan bir OLSR paketi alındı: kayıplar ve kararlılık kuralı
        (§14.3)."""
        h = self._hist.get(ni)
        if h is None:
            # İlk duyuluş alanları kurar: kalite HYST_SCALING, bekleyen,
            # L_LOST_LINK_time = şimdi − 1. Kararlılık kuralı bir sonraki
            # paketten itibaren uygulanır.
            self._hist[ni] = _Hist(
                kalite=HYST_SCALING, bekleyen=True, kayip_bitis=simdi_s - 1,
                son_psn=psn, son_duyulma_s=simdi_s,
                htime_s=HELLO_INTERVAL_S, sessiz_sayilan=0,
                sessiz_kredi=0, eksik={})
            self._kirli = True
            return
        if psn in h.eksik:
            del h.eksik[psn]  # titreşim yüzünden geç geldi, kayıp değil
        elif _sira_buyuk(psn, h.son_psn):
            # Aradaki numaralar eksik; `MAXJITTER` sonra kesinleşir.
            p = (h.son_psn + 1) & _ALAN_16
            while p != psn:
                h.eksik[p] = simdi_s + MAXJITTER_S
                p = (p + 1) & _ALAN_16
            h.son_psn = psn
        self._eksik_kesinlestir(h, simdi_s)
        h.kalite = (1.0 - HYST_SCALING) * h.kalite + HYST_SCALING  # kararlılık
        h.son_duyulma_s = simdi_s
        h.sessiz_sayilan = 0
        self._histerezis_esik(ni, simdi_s)

    def _eksik_kesinlestir(self, h: _Hist, simdi_s: float) -> None:
        """Süresi dolan eksik sıra numaraları kayıptır (kararsızlık kuralı,
        §14.3).

        Sessizlik kuralının önceden saydığı kayıplar düşülür.
        """
        biten = [p for p, t in h.eksik.items() if t <= simdi_s]
        if not biten:
            return
        for p in biten:
            del h.eksik[p]
        yeni = len(biten)
        dus = min(yeni, h.sessiz_kredi)
        h.sessiz_kredi -= dus
        yeni -= dus
        for _ in range(yeni):
            h.kalite *= (1.0 - HYST_SCALING)           # kararsızlık kuralı
        self._sayac["hist_kayip_psn"] += yeni

    def _histerezis_sessizlik(self, simdi_s: float) -> None:
        """§14.3, "long period of silence": her Htime'lık sessizlik bir kayıp
        sayılır."""
        for ni, h in self._hist.items():
            self._eksik_kesinlestir(h, simdi_s)
            donem = int((simdi_s - h.son_duyulma_s) // h.htime_s)
            yeni = donem - h.sessiz_sayilan
            if yeni > 0:
                for _ in range(yeni):
                    h.kalite *= (1.0 - HYST_SCALING)
                h.sessiz_sayilan = donem
                h.sessiz_kredi += yeni
                self._sayac["hist_kayip_sessiz"] += yeni
            self._histerezis_esik(ni, simdi_s)

    def _histerezis_esik(self, ni: int, simdi_s: float) -> None:
        """Kalite eşiklerle karşılaştırılır (§14.3); aradaki bant değişiklik
        yapmaz."""
        h = self._hist[ni]
        onceki = (h.bekleyen, h.kayip_bitis >= simdi_s)
        if h.kalite > HYST_THRESHOLD_HIGH:
            h.bekleyen = False
            h.kayip_bitis = simdi_s - 1
        elif h.kalite < HYST_THRESHOLD_LOW:
            h.bekleyen = True
            b = self._bag.get(ni)
            sinir = simdi_s + NEIGHB_HOLD_TIME_S
            h.kayip_bitis = min(b.bitis, sinir) if b is not None else sinir
        if (h.bekleyen, h.kayip_bitis >= simdi_s) != onceki:
            self._kirli = True

    # --- komşuluk: §14.2'nin simetrik bağ tanımı ---
    def _simetrik_mi(self, n: int, simdi_s: float) -> bool:
        """§14.2: LOST_LINK dolmuş, bekleyen değil, L_SYM_time dolmamış."""
        b = self._bag.get(n)
        if b is None or b.bitis < simdi_s or b.sym_bitis < simdi_s:
            return False
        h = self._hist.get(n)
        return h is not None and not h.bekleyen and h.kayip_bitis < simdi_s

    def _simetrik_komsular(self, simdi_s: float) -> frozenset[int]:
        return frozenset(n for n in self._bag if self._simetrik_mi(n, simdi_s))

    # --- §8.3.1: MPR seçimi, tek arayüz ---
    def _mpr_hesapla(self, simdi_s: float, sym: frozenset[int]) -> None:
        ulasim: dict[int, set[int]] = {}
        for (y, z), t in self._iki.items():
            if t < simdi_s or y not in sym:
                continue
            if self._istek.get(y, WILL_DEFAULT) == WILL_NEVER:
                continue
            if z == self.kimlik or z in sym:
                continue
            ulasim.setdefault(y, set()).add(z)
        n2: set[int] = set().union(*ulasim.values()) if ulasim else set()
        # D(y): y'nin simetrik komşuları; N ve kendimiz hariç.
        derece = {y: sum(1 for (yy, z), t in self._iki.items()
                         if yy == y and t >= simdi_s and z != self.kimlik
                         and z not in sym)
                  for y in sym}
        # Adım 1: WILL_ALWAYS olanlar.
        mpr = {y for y in sym if self._istek.get(y) == WILL_ALWAYS}
        kapsanan: set[int] = set()
        for y in mpr:
            kapsanan |= ulasim.get(y, set())
        # Adım 3: bir N2 düğümüne tek başına erişen N üyeleri.
        for z in sorted(n2 - kapsanan):
            saglayan = [y for y in ulasim if z in ulasim[y]]
            if len(saglayan) == 1 and saglayan[0] not in mpr:
                mpr.add(saglayan[0])
                kapsanan |= ulasim[saglayan[0]]
        # Adım 4: istek, erişim, derece; eşitlikte küçük kimlik (RFC
        # belirtmez).
        while n2 - kapsanan:
            kalan = n2 - kapsanan
            _, _, _, eksi = max(
                (self._istek.get(y, WILL_DEFAULT), len(ulasim[y] & kalan),
                 derece.get(y, 0), -y)
                for y in ulasim if y not in mpr and ulasim[y] & kalan)
            mpr.add(-eksi)
            kapsanan |= ulasim[-eksi]
        # Adım 5 (fazla MPR'yi eleme) MAY'dir, uygulanmaz.
        self._mpr = frozenset(mpr)

    # --- §10: yönlendirme tablosu; en kısa yol, h = 1, 2, sonra topoloji ---
    def _rota_hesapla(self, simdi_s: float, sym: frozenset[int]) -> None:
        rota: dict[int, tuple[int, int]] = {n: (n, 1) for n in sorted(sym)}
        for (n, z), t in sorted(self._iki.items()):
            if t < simdi_s or n not in sym:
                continue
            if self._istek.get(n, WILL_DEFAULT) == WILL_NEVER:
                continue
            if z == self.kimlik or z in rota:
                continue
            rota[z] = (rota[n][0], 2)
        h = 2
        while True:
            eklenen = False
            for (d, son), (_seq, t) in sorted(self._topoloji.items()):
                if t < simdi_s or d == self.kimlik or d in rota:
                    continue
                r = rota.get(son)
                if r is not None and r[1] == h:
                    rota[d] = (r[0], h + 1)
                    eklenen = True
            if not eklenen:
                break
            h += 1
        self._rota = rota
        self._sayac["rota_hesap"] += 1

    # --- güncelleme: §8.5 komşuluk değişimi, MPR, rota, beyanlar ---
    def _en_erken_bitis(self, simdi_s: float) -> float:
        """Bir sonraki girdinin dolacağı an (tembel süzme için)."""
        adaylar = [x for b in self._bag.values()
                   for x in (b.sym_bitis, b.bitis) if x >= simdi_s]
        adaylar += [h.kayip_bitis for h in self._hist.values()
                    if h.kayip_bitis >= simdi_s]
        adaylar += [t for t in self._iki.values() if t >= simdi_s]
        adaylar += [t for _s, t in self._topoloji.values() if t >= simdi_s]
        adaylar += [t for t in self._secici.values() if t >= simdi_s]
        return min(adaylar) if adaylar else float("inf")

    def _guncelle(self, simdi_s: float) -> tuple[tuple, tuple]:
        """Gerekiyorsa her şeyi yeniden hesaplar; (beyanlar, niyetler)
        döndürür."""
        if not self._kirli and simdi_s < self._yenile_s:
            return (), ()
        self._kirli = False
        beyanlar: list = []
        niyetler: list = []
        sym = self._simetrik_komsular(simdi_s)
        kaybolan = self._sym_onceki - sym
        secici_kayip = False
        for n in sorted(kaybolan):
            # §8.5, komşu kaybı: 2-atlama girdileri ve MPR seçici silinir.
            self._sayac["komsu_kaybi"] += 1
            for k in [k for k in self._iki if k[0] == n]:
                del self._iki[k]
            if self._secici.pop(n, None) is not None:
                secici_kayip = True
            etkilenen = {d for d, (s, _u) in self._rota.items() if s == n}
            if etkilenen:
                self._kopuk.setdefault(n, set()).update(etkilenen)
                beyanlar.append(Beyan("kopma", komsu=n))
        self._mpr_hesapla(simdi_s, sym)
        self._rota_hesapla(simdi_s, sym)
        # Kopan komşunun etkilediği bir hedefe yeniden rota var (K-139).
        for n in [n for n, h in self._kopuk.items() if h & self._rota.keys()]:
            del self._kopuk[n]
            beyanlar.append(Beyan("rota_kuruldu", komsu=n))
        self._bilinen |= self._rota.keys()
        self._sym_onceki = sym
        # §9.3: bağ kaybına bağlı MPR seçici değişikliğinde TC_INTERVAL'dan
        # önce TC gönderilir (SHOULD). RFC sıklık belirtmez; iki düzenli TC
        # arasında en çok bir erken TC gönderilir.
        if secici_kayip and not self._erken_tc_verildi:
            tc = self._tc_kur(simdi_s, erken=True)
            if tc:
                self._erken_tc_verildi = True
                self._sayac["erken_tc"] += 1
                niyetler.extend(tc)
        self._yenile_s = self._en_erken_bitis(simdi_s)
        return tuple(beyanlar), tuple(niyetler)

    # --- §6.2: HELLO üretimi ---
    def _hello_kur(self, simdi_s: float) -> KontrolIstegi:
        bloklar: dict[int, list[int]] = {}
        ilan_edilen: set[int] = set()
        for n, b in self._bag.items():
            if b.bitis < simdi_s:
                continue
            h = self._hist.get(n)
            if h is not None and h.kayip_bitis >= simdi_s:
                bt = LOST_LINK                          # §14.2 (1)
            elif h is None or h.bekleyen:
                continue                                # §14.2 (2)
            elif b.sym_bitis >= simdi_s:
                bt = SYM_LINK
            elif b.asym_bitis >= simdi_s:
                bt = ASYM_LINK
            else:
                bt = LOST_LINK
            bloklar.setdefault(bag_kodu(self._komsu_tipi(n, simdi_s), bt),
                               []).append(n)
            ilan_edilen.add(n)
        # §6.2: bağı ilan edilmemiş komşular UNSPEC_LINK ile.
        for n, b in self._bag.items():
            if b.bitis >= simdi_s and n not in ilan_edilen:
                bloklar.setdefault(
                    bag_kodu(self._komsu_tipi(n, simdi_s), UNSPEC_LINK),
                    []).append(n)
        kodlar = sorted(bloklar)
        adresler = tuple(a for k in kodlar for a in sorted(bloklar[k]))
        mesaj_boyu = 12 + 4 + 4 * len(kodlar) + 4 * len(adresler)
        self._sayac["hello_uretilen"] += 1
        return KontrolIstegi.kur(None, HELLO, {
            "paket_boyu": mesaj_boyu + 4, "paket_sira": self._psn_al(),
            "mesaj_tipi": TIP_HELLO, "vtime": _VTIME_HELLO,
            "mesaj_boyu": mesaj_boyu, "kaynak": self.kimlik,
            "ttl": 1, "atlama": 0, "mesaj_sira": self._msn_al(),
            "ayrilmis": 0, "htime": _HTIME, "istek": WILL_DEFAULT,
            "blok_kodu": tuple(kodlar),
            "blok_ayrilmis": tuple(0 for _ in kodlar),
            "blok_boyu": tuple(4 + 4 * len(bloklar[k]) for k in kodlar),
            "komsu_adresi": adresler,
        })

    def _komsu_tipi(self, n: int, simdi_s: float) -> int:
        if n in self._mpr:
            return MPR_NEIGH
        return SYM_NEIGH if self._simetrik_mi(n, simdi_s) else NOT_NEIGH

    # --- §9.2, §9.3: TC üretimi ---
    def _tc_kur(self, simdi_s: float, erken: bool = False) -> tuple:
        ilan = frozenset(n for n, t in self._secici.items() if t >= simdi_s)
        if ilan != self._ilan:
            # §9.2: ANSN kaldırmada (MUST) ve eklemede (SHOULD) artar.
            self._ansn = (self._ansn + 1) & _ALAN_16
            self._ilan = ilan
        if ilan:
            self._bos_tc_bitis = simdi_s + TOP_HOLD_TIME_S
        elif simdi_s > self._bos_tc_bitis:
            return ()      # §9.3: küme boş, geçerlilik süresi doldu
        adresler = tuple(sorted(ilan))
        mesaj_boyu = 12 + 4 + 4 * len(adresler)
        self._sayac["tc_uretilen"] += 1
        return (KontrolIstegi.kur(None, TC, {
            "paket_boyu": mesaj_boyu + 4, "paket_sira": self._psn_al(),
            "mesaj_tipi": TIP_TC, "vtime": _VTIME_TC,
            "mesaj_boyu": mesaj_boyu, "kaynak": self.kimlik,
            "ttl": TC_TTL, "atlama": 0, "mesaj_sira": self._msn_al(),
            "ansn": self._ansn, "ayrilmis": 0, "komsu_adresi": adresler,
        # Erken TC iletme titreşimiyle gönderilir.
        }, jitter_s=MAXJITTER_S if erken else 0.0),)

    # --- §7.1.1, §8.2.1, §8.4.1: HELLO işleme ---
    def _hello_isle(self, ni: int, y: dict, gecerlilik: float,
                    simdi_s: float) -> None:
        liste: list[tuple[int, int, int]] = []  # (adres, komşu t., bağ t.)
        i = 0
        for kod, boy in zip(y["blok_kodu"], y["blok_boyu"]):
            n = (boy - 4) // 4
            kt, bt = bag_kodu_coz(kod)
            liste.extend((a, kt, bt) for a in y["komsu_adresi"][i:i + n])
            i += n
        self._istek[ni] = y["istek"]
        self._hist[ni].htime_s = zaman_coz(y["htime"])
        # §7.1.1, bağ algılama
        b = self._bag.get(ni)
        if b is None:
            b = _Bag(sym_bitis=simdi_s - 1, asym_bitis=simdi_s - 1,
                     bitis=simdi_s + gecerlilik)
            self._bag[ni] = b
        b.asym_bitis = simdi_s + gecerlilik
        for adres, _kt, bt in liste:
            if adres != self.kimlik:
                continue
            if bt == LOST_LINK:
                b.sym_bitis = simdi_s - 1
            elif bt in (SYM_LINK, ASYM_LINK):
                b.sym_bitis = simdi_s + gecerlilik
                b.bitis = b.sym_bitis + NEIGHB_HOLD_TIME_S
            break
        b.bitis = max(b.bitis, b.asym_bitis)
        # §8.2.1, 2-atlama kümesi: L_SYM_time'ı dolmamış bağı olan komşunun
        # HELLO'sundan (K-223). §14.2'nin histerezisli simetri tanımı yalnız
        # N_status, MPR kümesi ve rota tablosu içindir; küme de yalnız onlar
        # üzerinden kullanılır.
        if b.sym_bitis >= simdi_s:
            for adres, kt, _bt in liste:
                if kt in (SYM_NEIGH, MPR_NEIGH):
                    if adres != self.kimlik:
                        self._iki[(ni, adres)] = simdi_s + gecerlilik
                elif kt == NOT_NEIGH:
                    self._iki.pop((ni, adres), None)
        # §8.4.1: beni MPR seçti mi
        for adres, kt, _bt in liste:
            if adres == self.kimlik and kt == MPR_NEIGH:
                self._secici[ni] = simdi_s + gecerlilik
        self._kirli = True

    # --- §3.4, §9.5: TC işleme; §3.4.1: varsayılan iletme ---
    def _tc_isle(self, gonderen: int, y: dict, gecerlilik: float,
                 simdi_s: float) -> tuple:
        anahtar = (y["kaynak"], y["mesaj_sira"])
        kayit = self._tekrar.get(anahtar)
        taze_kayit = kayit is not None and kayit[1] >= simdi_s
        if taze_kayit:
            # §3.4 3.1 ve 4.1, tek arayüzde: işlendi ve iletme için
            # değerlendirildi.
            self._sayac["tc_tekrar"] += 1
            return ()
        simetrik = self._simetrik_mi(gonderen, simdi_s)
        if simetrik:
            self._topoloji_guncelle(y, gecerlilik, simdi_s)
        else:
            # §9.5 adım 1, §3.4.1 adım 1: işlenmez, iletilmez ve tekrar
            # kümesine yazılmaz; sonraki kopya simetrik komşudan gelirse
            # işlenebilir.
            self._sayac["tc_simetriksiz"] += 1
            return ()
        s = self._secici.get(gonderen)
        ilet = s is not None and s >= simdi_s and y["ttl"] > 1
        self._tekrar[anahtar] = (ilet, simdi_s + DUP_HOLD_TIME_S)
        if not ilet:
            return ()
        # §3.4.1 adım 6-8: TTL −1, atlama +1, mesaj başlığının geri kalanı
        # değişmez. Paket başlığı atlama başınadır, kendi paket sıramız
        # yazılır.
        yeni = dict(y)
        yeni["ttl"] = y["ttl"] - 1
        yeni["atlama"] = y["atlama"] + 1
        yeni["paket_sira"] = self._psn_al()
        self._sayac["tc_iletilen"] += 1
        # §3.5, iletme titreşimi
        return (KontrolIstegi.kur(None, TC, yeni, jitter_s=MAXJITTER_S),)

    def _topoloji_guncelle(self, y: dict, gecerlilik: float,
                           simdi_s: float) -> None:
        """Topoloji kümesini günceller (§9.5 adım 2-4)."""
        son, ansn = y["kaynak"], y["ansn"]
        for (_d, l), (seq, t) in self._topoloji.items():
            if l == son and t >= simdi_s and _sira_buyuk(seq, ansn):
                self._sayac["tc_sira_disi"] += 1
                return                              # adım 2, sıra dışı
        for k in [k for k, (seq, _t) in self._topoloji.items()
                  if k[1] == son and _sira_buyuk(ansn, seq)]:
            del self._topoloji[k]                   # adım 3
        for d in y["komsu_adresi"]:
            self._topoloji[(d, son)] = (ansn, simdi_s + gecerlilik)
        self._sayac["tc_islenen"] += 1
        self._kirli = True

    # --- kanca: veri gönderme kararı ---
    def sonraki_atlama(self, gozlem: Gozlem) -> Karar:
        if gozlem.paket is None:
            return Karar()
        simdi = float(gozlem.saat_s)
        beyanlar, niyetler = self._guncelle(simdi)
        hedef = gozlem.paket.hedef
        r = self._rota.get(hedef)
        if r is not None:
            return Karar(sonraki=r[0], beyan=beyanlar, niyetler=niyetler)
        # Proaktif protokol tamponlamaz, rota yoksa paket düşer. Daha önce
        # rotası olan hedefte sebep `rota_gecersiz`dir (K-134).
        if hedef in self._bilinen:
            beyanlar = beyanlar + (Beyan("rota_gecersiz", komsu=hedef),)
        return Karar(sonraki=None, beyan=beyanlar, niyetler=niyetler)

    # --- kanca: beacon (koşum beacon'ı kapalı) ---
    def beacon_yuku(self, gozlem: Gozlem) -> dict:
        return {}

    def beacon_alindi(self, gozlem: Gozlem, komsu: int, yuk) -> None:
        return None

    # --- kanca: zamanlayıcılar ---
    def zamanlayicilar(self) -> dict:
        return {"bakim": BAKIM_ARALIGI_S}

    def zamanlayici_doldu(self, gozlem: Gozlem, etiket: str) -> tuple:
        simdi = float(gozlem.saat_s)
        niyet: tuple = ()
        if not self._basladi:
            # HELLO ve TC zincirleri ilk süpürmede başlar; her biri sonrakini
            # RFC'nin titreşim dağılımıyla çizelgeler.
            self._basladi = True
            niyet = (Uyandirma(HELLO_INTERVAL_S - MAXJITTER_S, "hello",
                               jitter_s=MAXJITTER_S),
                     Uyandirma(TC_INTERVAL_S - MAXJITTER_S, "tc",
                               jitter_s=MAXJITTER_S))
        self._histerezis_sessizlik(simdi)
        self._temizle(simdi)
        beyanlar, ek = self._guncelle(simdi)
        return niyet + beyanlar + ek

    def _temizle(self, simdi_s: float) -> None:
        """Süresi dolan girdileri siler (§4)."""
        for n in [n for n, b in self._bag.items() if b.bitis < simdi_s]:
            del self._bag[n]
            self._kirli = True
        for k in [k for k, t in self._iki.items() if t < simdi_s]:
            del self._iki[k]
            self._kirli = True
        for k in [k for k, (_s, t) in self._topoloji.items() if t < simdi_s]:
            del self._topoloji[k]
            self._kirli = True
        for n in [n for n, t in self._secici.items() if t < simdi_s]:
            del self._secici[n]
        for k in [k for k, (_r, t) in self._tekrar.items() if t < simdi_s]:
            del self._tekrar[k]

    def uyandi(self, gozlem: Gozlem, etiket: str) -> tuple:
        simdi = float(gozlem.saat_s)
        beyanlar, ek = self._guncelle(simdi)
        if etiket == "hello":
            return (self._hello_kur(simdi),
                    Uyandirma(HELLO_INTERVAL_S - MAXJITTER_S, "hello",
                              jitter_s=MAXJITTER_S)) + beyanlar + ek
        if etiket == "tc":
            self._erken_tc_verildi = False
            return self._tc_kur(simdi) + (
                Uyandirma(TC_INTERVAL_S - MAXJITTER_S, "tc",
                          jitter_s=MAXJITTER_S),) + beyanlar + ek
        return beyanlar + ek

    # --- kanca: kontrol mesajı alındı ---
    def kontrol_alindi(self, gozlem: Gozlem, gonderen: int, bicim: str,
                       yuk, yayin: bool) -> tuple:
        simdi = float(gozlem.saat_s)
        y = dict(yuk)
        # §14.3: her OLSR paketi bağ kalitesini besler, HELLO da TC de.
        self._histerezis_paket(gonderen, y["paket_sira"], simdi)
        niyet: tuple = ()
        # §3.4 adım 2: TTL tükendi ya da kendi mesajımız.
        if y["ttl"] > 0 and y["kaynak"] != self.kimlik:
            gecerlilik = zaman_coz(y["vtime"])
            if bicim == "HELLO":
                # §7.1.1: HELLO iletilmez, tekrar kümesine yazılmaz.
                self._hello_isle(gonderen, y, gecerlilik, simdi)
            else:
                niyet = self._tc_isle(gonderen, y, gecerlilik, simdi)
        beyanlar, ek = self._guncelle(simdi)
        return niyet + beyanlar + ek

    # --- kanca: iletim başarısız ---
    def iletim_basarisiz(self, gozlem: Gozlem, hedef: int | None,
                         tur: str) -> tuple:
        """§13 bağ katmanı bildirimi (MAY); varsayılan kapalı (K-196),
        `s13=True` ile açılır (K-147).

        §13'ün üç maddesi: (1) `L_LOST_LINK_time` dolmamışsa bağ HELLO'da
        LOST_LINK ilan edilir ve simetrik sayılmaz (`_hello_kur`,
        `_simetrik_mi`); (2) aşağıda; (3) §8.5 kaybı `_guncelle`dedir.
        Histerezisle birlikte çalışır: kalite eşiği aşan sonraki paket
        `L_LOST_LINK_time`ı geri alır.

        Kapalı olmasının sebebi: referans dünyada bildirimlerin %99,7'si ~0,5
        s'de geri alınıyor, ama o arada komşu kaybı 2-atlama kayıtlarını silip
        geçide giden rotayı boşaltıyor (K-193). Birincil hücrede §13'süz sürüm
        ortalama +0,052 iyi (K-200).
        """
        if not self._s13:
            return ()
        simdi = float(gozlem.saat_s)
        b = self._bag.get(hedef) if hedef is not None else None
        if b is None:
            return ()
        # (2) L_LOST_LINK_time ve L_time = şimdi + NEIGHB_HOLD_TIME.
        sinir = simdi + NEIGHB_HOLD_TIME_S
        b.bitis = sinir
        h = self._hist.get(hedef)
        if h is not None:
            h.kayip_bitis = sinir
        self._kirli = True
        self._sayac["bag_katmani_kopma"] += 1
        beyanlar, ek = self._guncelle(simdi)
        return beyanlar + ek

    # --- kanca: teşhis ---
    def kimlik_parametreleri(self) -> dict:
        """Koşu kimliğine giren seçim (K-171): §13 açık mı."""
        return {"s13": self._s13}

    def teshis(self, dugum: int) -> dict:
        """Yalnız sonuç satırına yazılır."""
        # Teşhis saat almaz; protokolün son hesapladığı simetrik küme
        # raporlanır.
        return {**self._sayac,
                "komsu_simetrik": len(self._sym_onceki),
                "komsu_bekleyen": sum(1 for h in self._hist.values()
                                      if h.bekleyen),
                "iki_atlama": len(self._iki),
                "mpr": len(self._mpr),
                "mpr_secici": len(self._secici),
                "topoloji": len(self._topoloji),
                "rota": len(self._rota)}
