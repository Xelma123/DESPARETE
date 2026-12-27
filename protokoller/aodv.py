"""AODV (RFC 3561), `AODV-k` sürümü.

RFC'den sapmalar ve ns-3'ün izlendiği yerler `aodv_bicim.py` başlığındadır.
Denetim kayıtları: `arsiv/teshis/aodv_sadakat_2026-09-30/denetim.md`,
`arsiv/teshis/aodv_sadakat_2026-10-14/denetim.md`.

Modül yalnız `sim2/gozlem/`i içe aktarır; bildiği her şey aldığı mesajlardan ve
kendi donanımının ölçümlerinden gelir (`v2/05` §2). Parametreler RFC
varsayılanlarıdır (`06` §4.4).

Düğüm kendi HELLO'sunu gönderir (`kosum_beaconi = False`, `13` §03.8): AODV 1
s, OLSR 2 s aralıkla, her biri kendi RFC'sindeki hızda. Bu yüzden komşu tablosu
`gozlem.komsular`dan değil `kontrol_alindi`den kurulur.

Rota beklerken paketler tamponlanır (RFC 3561 §6.3, `Karar(beklet=True)`);
tamponun sınırlarını simülatör uygular.

Zamanlayıcılar:

    hello   1,0 s   §6.9, `HELLO_INTERVAL`
    bakim   1,0 s   rota ve komşu ömrü süpürmesi (RFC ayrı periyot vermez)

Keşif zaman aşımları periyodik değildir, `Uyandirma` ile kurulur (§6.3,
`RING_TRAVERSAL_TIME`).
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

from sim2.gozlem.karar import Beyan, Karar
from sim2.gozlem.kontrol import KontrolIstegi, Uyandirma
from sim2.gozlem.pencere import Gozlem
from protokoller.aodv_bicim import (
    ACTIVE_ROUTE_TIMEOUT_S, ALLOWED_HELLO_LOSS, BAYRAK_G, BAYRAK_U,
    BLACKLIST_TIMEOUT_S, DELETE_PERIOD_S,
    HELLO_INTERVAL_S, MY_ROUTE_TIMEOUT_S, NET_DIAMETER, NET_TRAVERSAL_TIME_S,
    NODE_TRAVERSAL_TIME_S,
    PATH_DISCOVERY_TIME_S, RERR, RERR_RATELIMIT, RREP, RREQ, RREQ_RATELIMIT,
    RREQ_RETRIES, SONSUZ_SIRA, TIP_RERR, TIP_RREP, TIP_RREQ, TTL_INCREMENT,
    TTL_START, TTL_THRESHOLD, YAYIN_TITRESIMI_S, halka_suresi_s)

__all__ = ["AODV", "Rota"]

# Sıra numarası ve RREQ kimliği 32 bitte sarmalanır (RFC §6.1). Alanı aşan
# değeri `KontrolIstegi` reddeder.
_ALAN_32 = (1 << 32) - 1


@dataclass(slots=True)
class Rota:
    """Rota tablosu girdisi (RFC 3561 §6.2).

    Geçersiz girdi hemen silinmez: `DELETE_PERIOD` boyunca tutulur, çünkü sıra
    numarası bayat rotaların yeniden kabul edilmesini önler (§6.11).
    """

    sonraki: int
    atlama: int
    hedef_sira: int
    gecerli: bool = True
    son_gecerli_s: float = 0.0          # ömrün bittiği an (yerel saat)
    silme_s: float = 0.0                # geçersizken silinme anı
    oncular: set[int] = field(default_factory=set)


@dataclass(slots=True)
class _Kesif:
    """Süren bir rota keşfi (§6.3)."""

    deneme: int
    ttl: int
    baslangic_s: float
    # Zamanlayıcı iptal edilemez; biten bir keşfin zaman aşımı aynı hedefin
    # yeni keşfini ilerletmesin diye etiket nesli taşınır (K-208).
    nesil: int = 0
    # Bu keşif sürerken tampona alınan kendi paketlerinin sırası; keşif
    # başarısız olursa düşürülürler (§6.3, K-242).
    bekletilen: set = field(default_factory=set)


class AODV:
    """Ad hoc On-Demand Distance Vector (RFC 3561)."""

    ad = "aodv"
    # Kendi HELLO'sunu gönderir, koşum beacon'ını kapatır (`13` §03.8).
    kosum_beaconi = False

    __slots__ = ("kimlik", "_sira", "_rreq_kimlik", "_rota", "_komsu",
                 "_gorulen_rreq", "_kesif", "_son_yayin_s", "_rreq_pencere",
                 "_rerr_pencere", "_sayac", "_kopuk", "_bekleyen_beyan",
                 "_kara_liste", "_kesif_nesli", "_dusurulecek",
                 "_tek_yayin", "_son_sonuc")

    def __init__(self, kimlik: int) -> None:
        self.kimlik = kimlik
        # Kendi sıra numarası (§6.1). 1'den başlar, 0 "bilinmiyor" demektir.
        self._sira = 1
        self._rreq_kimlik = 0
        self._rota: dict[int, Rota] = {}
        # Komşu → son HELLO'nun duyulduğu an.
        self._komsu: dict[int, float] = {}
        # (kaynak, rreq_kimlik) → görülme anı; tekrar bastırma (§6.5).
        self._gorulen_rreq: dict[tuple[int, int], float] = {}
        self._kesif: dict[int, _Kesif] = {}
        self._kesif_nesli = 0
        # Başarısız keşfin tampondaki paketleri `(hedef, kaynak_sira)`; yeniden
        # sorulduklarında düşerler (§6.3, K-242).
        self._dusurulecek: set[tuple[int, int]] = set()
        # HELLO yalnız son aralıkta başka yayın yapılmadıysa gönderilir (§6.9).
        # Hız sınırları (§10): (pencere başı, o pencerede gönderilen).
        # Başlangıç −∞'dur, sonuç saat ofsetine bağlı olmaz (K-215).
        self._son_yayin_s = -math.inf
        self._rreq_pencere: list[float] = [-math.inf, 0.0]
        self._rerr_pencere: list[float] = [-math.inf, 0.0]
        # Ölçüm durumu, karara girmez (K-139). Kopan komşu → o bağ koptuğunda
        # üzerinden geçen hedefler. Bu hedeflerden birine rota yeniden
        # kurulunca `rota_kuruldu(komşu)` beyan edilir ve defter Δ'yı kapatır.
        self._kopuk: dict[int, set[int]] = {}
        # Rota kuran yardımcılar beyanlarını burada biriktirir,
        # `kontrol_alindi` boşaltır.
        self._bekleyen_beyan: list = []
        # Kara liste (§6.8, K-194): RREP'i bağ katmanında onaylanmayan komşu →
        # listeden çıkış anı. Listedeki komşunun RREQ'leri yok sayılır.
        self._kara_liste: dict[int, float] = {}
        # Unicast kontrol mesajlarının türü ("rrep", "rerr"), komşu başına
        # gönderim sırasıyla (K-244). `iletim_sonucu` sıradakini eşler;
        # `iletim_basarisiz` kara listeyi yalnız RREP'te kurar (§6.8).
        self._tek_yayin: dict[int, list[str]] = {}
        self._son_sonuc: str | None = None
        self._sayac: dict[str, int] = {
            "rreq_uretilen": 0, "rreq_iletilen": 0, "rreq_bastirilan": 0,
            "rrep_uretilen": 0, "rrep_iletilen": 0, "rerr_uretilen": 0,
            "kesif_basarili": 0, "kesif_basarisiz": 0,
            "kesif_basarisiz_dusen": 0,
            "komsu_zaman_asimi": 0, "rota_gecersizlestirilen": 0,
            "hiz_siniri_engelledi": 0, "rerr_onculsuz": 0,
            "kara_liste_eklenen": 0, "rreq_kara_listeden": 0,
            "rreq_ertelenen": 0, "rrep_karsiliksiz": 0,
            "rerr_tek_yayin": 0,
        }

    # --- yardımcılar ---
    def _taze_mi(self, r: Rota, simdi_s: float) -> bool:
        return r.gecerli and r.son_gecerli_s > simdi_s

    def _rota_al(self, hedef: int, simdi_s: float) -> Rota | None:
        r = self._rota.get(hedef)
        return r if r is not None and self._taze_mi(r, simdi_s) else None

    def _sira_artir(self) -> None:
        self._sira = (self._sira + 1) & _ALAN_32

    def _hiz_sinirli_mi(self, pencere: list[float], sinir: int,
                        simdi_s: float) -> bool:
        """`RREQ_RATELIMIT` ve `RERR_RATELIMIT` (RFC §10): saniyede en çok n.

        Sabit bir saniyelik pencere kullanılır. Engellenenler
        `hiz_siniri_engelledi` ile sayılır.
        """
        if simdi_s - pencere[0] >= 1.0:
            pencere[0] = simdi_s
            pencere[1] = 0.0
        if pencere[1] >= sinir:
            self._sayac["hiz_siniri_engelledi"] += 1
            return True
        pencere[1] += 1.0
        return False

    def _rreq_kur(self, hedef: int, ttl: int, simdi_s: float) -> KontrolIstegi:
        """RREQ üretimi (§6.3): kendi sırası ve RREQ kimliği artar."""
        self._rreq_kimlik = (self._rreq_kimlik + 1) & _ALAN_32
        self._sira_artir()
        bilinen = self._rota.get(hedef)
        hedef_sira = bilinen.hedef_sira if bilinen else SONSUZ_SIRA
        self._gorulen_rreq[(self.kimlik, self._rreq_kimlik)] = simdi_s
        self._son_yayin_s = simdi_s
        self._sayac["rreq_uretilen"] += 1
        return KontrolIstegi.kur(None, RREQ, jitter_s=YAYIN_TITRESIMI_S, yuk={
            "tip": TIP_RREQ,
            # G bayrağı (§6.3, ns-3 `GratuitousReply` varsayılanı) ve hedefin
            # sırası bilinmiyorsa U bayrağı.
            "bayraklar": BAYRAK_G | (BAYRAK_U if hedef_sira == SONSUZ_SIRA
                                     else 0),
            "ayrilmis": 0,
            "atlama": 0,
            "rreq_kimlik": self._rreq_kimlik,
            "hedef": hedef,
            "hedef_sira": hedef_sira,
            "kaynak": self.kimlik,
            "kaynak_sira": self._sira,
            "ttl": ttl,
        })

    def _rrep_kur(self, hedef_adres: int, hedef_sira: int, atlama: int,
                  kaynak: int, omur_s: float,
                  sonraki: int | None) -> KontrolIstegi:
        """RREP (§5.2). `sonraki=None` ise yayındır (HELLO, §6.9) ve
        titreşimlidir; unicast RREP titreşimsizdir (ns-3 ile aynı)."""
        if sonraki is not None:
            self._tek_yayin.setdefault(sonraki, []).append("rrep")
        return KontrolIstegi.kur(
            sonraki, RREP,
            jitter_s=YAYIN_TITRESIMI_S if sonraki is None else 0.0, yuk={
            "tip": TIP_RREP,
            "bayraklar": 0,
            "ayrilmis": 0,
            "onek_boyu": 0,
            "atlama": atlama,
            "hedef": hedef_adres,
            "hedef_sira": hedef_sira,
            "kaynak": kaynak,
            "omur_ms": int(omur_s * 1000.0),
        })

    # --- kanca: sonraki_atlama ---
    def sonraki_atlama(self, gozlem: Gozlem) -> Karar:
        """Rota varsa gönderir, yoksa paketi bekletir ve keşfi başlatır (§6.3,
        §6.11)."""
        if gozlem.paket is None:
            return Karar()
        simdi = float(gozlem.saat_s)
        hedef = gozlem.paket.hedef
        if ((hedef, gozlem.paket.kaynak_sira) in self._dusurulecek
                and gozlem.paket.kaynak == self.kimlik):
            # §6.3: keşfi başarısız olan hedefin tampondaki paketleri düşürülür
            # (ns-3 `DropPacketWithDst`). Sebep `hedef_yok`tur.
            self._dusurulecek.discard((hedef, gozlem.paket.kaynak_sira))
            self._sayac["kesif_basarisiz_dusen"] += 1
            return Karar(sonraki=None)
        r = self._rota_al(hedef, simdi)
        if r is not None and r.sonraki in self._komsu:
            # §6.2: kullanılan rotanın ömrü tazelenir.
            r.son_gecerli_s = max(r.son_gecerli_s,
                                  simdi + ACTIVE_ROUTE_TIMEOUT_S)
            # §6.9: komşudan `ALLOWED_HELLO_LOSS * HELLO_INTERVAL` boyunca
            # hiçbir paket ("Hello messages or otherwise") alınmazsa bağ koptu
            # sayılır. Paketi komşuya devretmek de temas sayılır: MAC ya onay
            # alır ya da vazgeçer, vazgeçerse `iletim_basarisiz` komşuyu zaten
            # düşürür. Yalnız kontrol mesajlarıyla tazelemek, HELLO'su çakışan
            # sağlam bağları ölü gösteriyordu.
            self._komsu[r.sonraki] = simdi
            # §6.2: veri iletilirken kaynağın, hedefin ve sonraki atlamanın
            # girdilerinin ömrü tazelenir. Kaynağa giden girdi RERR ve RREP'in
            # dönüş yoludur.
            for komsu_hedef in (r.sonraki, gozlem.paket.kaynak):
                rk = self._rota.get(komsu_hedef)
                if rk is not None and rk.gecerli:
                    rk.son_gecerli_s = max(rk.son_gecerli_s,
                                           simdi + ACTIVE_ROUTE_TIMEOUT_S)
            # §6.2: önceki atlamanın ömrü de tazelenir (K-242). Önceki atlama,
            # kaynağa giden girdinin sonraki atlamasıdır (ns-3
            # `toOrigin.GetNextHop()`). Komşuluk yalnız zaten komşuysa
            # tazelenir.
            ters = self._rota.get(gozlem.paket.kaynak)
            if ters is not None and ters.gecerli:
                onceki = ters.sonraki
                ro = self._rota.get(onceki)
                if ro is not None and ro.gecerli:
                    ro.son_gecerli_s = max(ro.son_gecerli_s,
                                           simdi + ACTIVE_ROUTE_TIMEOUT_S)
                if onceki in self._komsu:
                    self._komsu[onceki] = simdi
            return Karar(sonraki=r.sonraki)

        eski = self._rota.get(hedef)
        if eski is not None and not eski.gecerli:
            # §6.11: geçersiz rotaya veri gelirse silme anı `şimdi +
            # DELETE_PERIOD` olur.
            eski.silme_s = simdi + DELETE_PERIOD_S
        if gozlem.paket.kaynak != self.kimlik:
            # §6.11 (ii): ara düğümün etkin rotası yoksa RERR gönderilir ve
            # paket düşer; keşfi kaynak yapar (K-208). Düşme sebebi rota
            # vardıysa `rota_gecersiz`, hiç yoksa `hedef_yok`tur (K-134). Bu
            # RERR öncül listesine bakmadan gider (K-210): RFC'nin süzme
            # cümlesi normatif değildir, ns-2 ve ns-3 de bu durumda süzmez.
            # Süzülseydi, ters yoldan öğrenilmiş rotayla gönderen düğüm hiç
            # haber almazdı. (i)'de süzme uygulanır (K-143).
            if eski is None:
                return Karar(sonraki=None, niyetler=self._rerr_kur(
                    (hedef,), simdi, oncul_suz=False,
                    veri_kaynagi=gozlem.paket.kaynak))
            if eski.gecerli:
                self._gecersizlestir(eski, simdi)       # (ii): sıra artar
            niyet = self._rerr_kur((hedef,), simdi, oncul_suz=False,
                                   veri_kaynagi=gozlem.paket.kaynak)
            return Karar(sonraki=None,
                         beyan=(Beyan("rota_gecersiz", komsu=hedef),),
                         niyetler=niyet)

        # Kaynakta rota yok: paket tampona gider, keşif başlar (§6.3).
        niyetler: tuple = ()
        if hedef not in self._kesif:
            niyetler = self._kesif_baslat(hedef, simdi)
        if hedef in self._kesif:
            self._kesif[hedef].bekletilen.add(gozlem.paket.kaynak_sira)
        return Karar(beklet=True, niyetler=niyetler)

    def _son_atlama(self, r) -> int | None:
        """Girdinin son bilinen atlama sayısı (§6.4). AOMDV'de yolu kalmayan
        geçersiz girdi bunu bilmez."""
        return r.atlama

    def _kesif_baslat(self, hedef: int, simdi_s: float) -> tuple:
        """Genişleyen halka aramasıyla RREQ (§6.3, §6.4).

        Geçersiz bir girdi varsa ilk TTL "the Hop Count plus TTL_INCREMENT",
        yoksa `TTL_START`tır.
        """
        bilinen = self._rota.get(hedef)
        atlama = None if bilinen is None else self._son_atlama(bilinen)
        ttl = (TTL_START if atlama is None
               else min(atlama + TTL_INCREMENT, NET_DIAMETER))
        self._kesif_nesli += 1
        self._kesif[hedef] = _Kesif(deneme=1 if ttl >= NET_DIAMETER else 0,
                                    ttl=ttl, baslangic_s=simdi_s,
                                    nesil=self._kesif_nesli)
        return self._kesif_gonder(hedef, simdi_s)

    def _kesif_gonder(self, hedef: int, simdi_s: float) -> tuple:
        """Süren keşfin RREQ'ini gönderir ve zaman aşımını kurar.

        `RREQ_RATELIMIT` aşılırsa RREQ ertelenir (ns-3 `SendRequest`). Bekleme
        (§6.3, §6.4): halkada `RING_TRAVERSAL_TIME`; ağ çapında
        `NET_TRAVERSAL_TIME`, her ek denemede iki katı.
        """
        k = self._kesif[hedef]
        if self._hiz_sinirli_mi(self._rreq_pencere, RREQ_RATELIMIT, simdi_s):
            self._sayac["rreq_ertelenen"] += 1
            kalan = max(self._rreq_pencere[0] + 1.0 - simdi_s, 0.0)
            return (Uyandirma(kalan + 1e-4, f"kesif_ertele:{hedef}:{k.nesil}"),)
        bekleme = (NET_TRAVERSAL_TIME_S * (2 ** (k.deneme - 1))
                   if k.ttl >= NET_DIAMETER else halka_suresi_s(k.ttl))
        return (self._rreq_kur(hedef, k.ttl, simdi_s),
                Uyandirma(bekleme, f"kesif:{hedef}:{k.nesil}"))

    def _rerr_kur(self, hedefler: tuple[int, ...], simdi_s: float,
                  oncul_suz: bool = True,
                  veri_kaynagi: int | None = None) -> tuple:
        """RERR (§6.11): ulaşılamaz hedefler ve sıra numaraları.

        Öncülü olmayan hedef için RERR gönderilmez (K-143): "...have a
        non-empty precursor list". Süzme hız sınırından önce yapılır.

        İletim biçimi (§6.11, ns-3 `SendRerrMessage` ve
        `SendRerrWhenNoRouteToForward`; K-244):

          - (i), (iii): öncüllerin birleşimi tek komşuysa ve ona geçerli tek
            atlamalı rota varsa unicast, yoksa gönderilmez. Birden çok öncülden
            en az birine geçerli rota varsa yayın.
          - (ii) (`veri_kaynagi` verilir): veri kaynağına geçerli rota varsa
            onun sonraki atlamasına unicast, yoksa yayın.
        """
        onculu = (tuple(h for h in hedefler
                        if h in self._rota and self._rota[h].oncular)
                  if oncul_suz else tuple(hedefler))
        self._sayac["rerr_onculsuz"] += len(hedefler) - len(onculu)
        hedefler = onculu
        if not hedefler:
            return ()
        alici: int | None | bool
        if oncul_suz:
            oncular = set().union(*(self._rota[h].oncular for h in hedefler))
            if len(oncular) == 1:
                o = next(iter(oncular))
                ro = self._rota_al(o, simdi_s)
                alici = o if ro is not None and ro.sonraki == o else False
            else:
                gecerli = any(self._rota_al(o, simdi_s) is not None
                              for o in oncular)
                alici = None if gecerli else False
        else:
            rk = (self._rota_al(veri_kaynagi, simdi_s)
                  if veri_kaynagi is not None else None)
            alici = rk.sonraki if rk is not None else None
        if alici is False or self._hiz_sinirli_mi(self._rerr_pencere,
                                                  RERR_RATELIMIT, simdi_s):
            return ()
        siralar = tuple(self._rota[h].hedef_sira if h in self._rota
                        else SONSUZ_SIRA for h in hedefler)
        self._sayac["rerr_uretilen"] += 1
        if alici is None:
            self._son_yayin_s = simdi_s
        else:
            self._sayac["rerr_tek_yayin"] += 1
            self._tek_yayin.setdefault(alici, []).append("rerr")
        # Titreşim ns-3 `SendRerrMessage` ile aynıdır, unicast'ta da uygulanır
        # (K-242).
        return (KontrolIstegi.kur(alici, RERR, jitter_s=YAYIN_TITRESIMI_S, yuk={
            "tip": TIP_RERR,
            "bayraklar": 0,
            "ayrilmis": 0,
            "hedef_sayisi": len(hedefler),
            "ulasilamaz": hedefler,
            "ulasilamaz_sira": siralar,
        }),)

    # --- kanca: beacon (koşum beacon'ı kapalı, kancalar boş) ---
    def beacon_yuku(self, gozlem: Gozlem) -> dict:
        return {}

    def beacon_alindi(self, gozlem: Gozlem, komsu: int, yuk) -> None:
        return None

    # --- kanca: zamanlayıcılar ---
    def zamanlayicilar(self) -> dict:
        return {"hello": HELLO_INTERVAL_S, "bakim": HELLO_INTERVAL_S}

    def zamanlayici_doldu(self, gozlem: Gozlem, etiket: str) -> tuple:
        simdi = float(gozlem.saat_s)
        if etiket == "hello":
            return self._hello(simdi)
        return self._bakim(simdi)

    def _hello(self, simdi_s: float) -> tuple:
        """HELLO (§6.9): TTL'i 1 olan, hedefi kendisi olan bir RREP.

        Yalnız son `HELLO_INTERVAL` içinde başka yayın gönderilmediyse
        gönderilir; RREQ yayını da komşulara varlığını duyurur.
        """
        if simdi_s - self._son_yayin_s < HELLO_INTERVAL_S:
            return ()
        self._son_yayin_s = simdi_s
        return (self._rrep_kur(
            hedef_adres=self.kimlik, hedef_sira=self._sira, atlama=0,
            kaynak=self.kimlik,
            omur_s=ALLOWED_HELLO_LOSS * HELLO_INTERVAL_S, sonraki=None),)

    def _bakim(self, simdi_s: float) -> tuple:
        """Komşu ömrü ve rota ömrü süpürmesi (§6.2, §6.9, §6.11)."""
        niyetler: list = []
        omur = ALLOWED_HELLO_LOSS * HELLO_INTERVAL_S
        kayip = [n for n, t in self._komsu.items() if simdi_s - t > omur]
        for n in kayip:
            del self._komsu[n]
            self._sayac["komsu_zaman_asimi"] += 1
            niyetler.extend(self._bag_koptu(n, simdi_s))
        # §6.11: süresi dolan geçerli rotalar geçersizleşir, `DELETE_PERIOD`
        # dolunca silinir. Ömür dolması RERR durumu değildir, sıra numarası
        # artmaz (K-208).
        for hedef, r in list(self._rota.items()):
            if r.gecerli and r.son_gecerli_s <= simdi_s:
                self._gecersizlestir(r, simdi_s, suresi_doldu=True)
            elif not r.gecerli and r.silme_s <= simdi_s:
                del self._rota[hedef]
        # §6.5: tekrar bastırma kayıtları `PATH_DISCOVERY_TIME` yaşar.
        for anahtar, t in list(self._gorulen_rreq.items()):
            if simdi_s - t > PATH_DISCOVERY_TIME_S:
                del self._gorulen_rreq[anahtar]
        return tuple(niyetler)

    def _gecersizlestir(self, r: Rota, simdi_s: float,
                        rerr_sira: int | None = None,
                        suresi_doldu: bool = False) -> None:
        """Geçersizleştirme (§6.11); girdi silinmez.

        Sıra numarası biliniyorsa yerel kopmada bir artar, RERR ile öğrenilen
        kopmada RERR'den kopyalanır. Bilinmeyen sıra (`SONSUZ_SIRA`) bilinmeyen
        kalır (K-205).
        """
        r.gecerli = False
        if r.hedef_sira != SONSUZ_SIRA and not suresi_doldu:
            if rerr_sira is None:
                r.hedef_sira = (r.hedef_sira + 1) & _ALAN_32
            elif rerr_sira != SONSUZ_SIRA:
                r.hedef_sira = rerr_sira
        r.silme_s = simdi_s + DELETE_PERIOD_S
        self._sayac["rota_gecersizlestirilen"] += 1

    def _bag_koptu(self, komsu: int, simdi_s: float) -> tuple:
        """Bir komşu kayboldu: onu sonraki atlama yapan rotalar düşer. Kopma
        beyanı da buradan gelir (K-134)."""
        etkilenen = tuple(h for h, r in self._rota.items()
                          if r.sonraki == komsu and r.gecerli)
        for h in etkilenen:
            self._gecersizlestir(self._rota[h], simdi_s)
        # Kopma yalnız etkin rota taşıyan bağda beyan edilir (§6.11, K-139).
        # Boştaki komşunun HELLO bastırması yüzünden tablodan düşmesi kopma
        # sayılmaz.
        if not etkilenen:
            return ()
        self._kopuk.setdefault(komsu, set()).update(etkilenen)
        beyanlar: tuple = (Beyan("kopma", komsu=komsu),)
        return beyanlar + self._rerr_kur(etkilenen, simdi_s)

    def _kurtarma(self, hedef: int) -> None:
        """Bir hedefe geçerli rota kuruldu; bekleyen bir kopmayı kapatıyorsa
        beyan eder.

        Δ'nın anahtarı `(düğüm, kopan komşu)`dur, rotanın hedefi değil
        (`olcum/rota_olaylari.py`). İlk kurtarılan hedef Δ'yı kapatır.
        """
        for komsu in [k for k, h in self._kopuk.items() if hedef in h]:
            del self._kopuk[komsu]
            self._bekleyen_beyan.append(Beyan("rota_kuruldu", komsu=komsu))

    def _beyan_bosalt(self) -> tuple:
        cikti = tuple(self._bekleyen_beyan)
        self._bekleyen_beyan.clear()
        return cikti

    # --- kanca: uyandi (keşif zaman aşımları) ---
    def uyandi(self, gozlem: Gozlem, etiket: str) -> tuple:
        # "tampon" etiketi yalnız simülatörün bekleyen paketleri yeniden
        # sormasını sağlar (`kosum/kontrol.py`, K-135).
        tur, _, geri = etiket.partition(":")
        if tur not in ("kesif", "kesif_ertele"):
            return ()
        hedef_s, _, nesil_s = geri.partition(":")
        hedef = int(hedef_s)
        k = self._kesif.get(hedef)
        simdi = float(gozlem.saat_s)
        if k is None or (nesil_s and int(nesil_s) != k.nesil):
            return ()                  # keşif bitmiş ya da eski nesil
        if self._rota_al(hedef, simdi) is not None:
            del self._kesif[hedef]
            return ()
        if tur == "kesif_ertele":
            return self._kesif_gonder(hedef, simdi)   # aynı adımı yeniden dene
        # §6.4, genişleyen halka: TTL eşiği aşınca NET_DIAMETER'a geçilir.
        if k.ttl < TTL_THRESHOLD:
            k.ttl = min(k.ttl + TTL_INCREMENT, TTL_THRESHOLD)
        else:
            k.ttl = NET_DIAMETER
            k.deneme += 1
        if k.deneme > RREQ_RETRIES:
            del self._kesif[hedef]
            self._sayac["kesif_basarisiz"] += 1
            # §6.3: keşfi başarısız olan hedefin tampondaki paketleri düşürülür
            # (ns-3 `RouteRequestTimerExpire`, `DropPacketWithDst`; K-242).
            # Simülatör bu uyandırmadan sonra tamponu yeniden sorar, işaretli
            # paketler `sonraki_atlama`da düşer.
            self._dusurulecek |= {(hedef, s) for s in k.bekletilen}
            return ()
        return self._kesif_gonder(hedef, simdi)

    # --- kanca: kontrol mesajı alındı ---
    def kontrol_alindi(self, gozlem: Gozlem, gonderen: int, bicim: str,
                       yuk, yayin: bool) -> tuple:
        simdi = float(gozlem.saat_s)
        y = dict(yuk)
        # §6.8: kara listedeki komşunun RREQ'i hiç alınmamış gibi işlenir
        # (K-194).
        if bicim == "RREQ" and self._kara_listede(gonderen, simdi):
            self._sayac["rreq_kara_listeden"] += 1
            return self._beyan_bosalt()
        # Alınan her kontrol mesajı komşuluğu tazeler (§6.9).
        self._komsu[gonderen] = simdi
        self._komsu_rotasi(gonderen, simdi)
        if bicim == "RREQ":
            niyet = self._rreq_isle(gonderen, y, simdi)
        elif bicim == "RREP":
            niyet = self._rrep_isle(gonderen, y, simdi)
        else:
            niyet = self._rerr_isle(gonderen, y, simdi)
        # Rota kuran yardımcıların biriktirdiği kurtarma beyanları sona
        # eklenir; niyetlerin sırası değişmez.
        return niyet + self._beyan_bosalt()

    def _komsu_rotasi(self, komsu: int, simdi_s: float) -> None:
        """Bir atlamalık rota (§6.2), `ACTIVE_ROUTE_TIMEOUT` ömürlü.

        Önceki atlamaya rota geçerli sıra numarası olmadan kurulur (§6.2, §6.5,
        §6.7; ns-3 `UpdateRouteToNeighbor`). Eski sıra taşınsaydı, yerelde
        artırılmış bir sıra hedefin kendi RREP'ini bayat gösterirdi (K-205).
        """
        r = self._rota.get(komsu)
        if r is None or not r.gecerli or r.atlama > 1:
            self._rota[komsu] = Rota(
                sonraki=komsu, atlama=1, hedef_sira=SONSUZ_SIRA,
                son_gecerli_s=simdi_s + ACTIVE_ROUTE_TIMEOUT_S,
                oncular=(r.oncular if r else set()))
            self._kurtarma(komsu)
        else:
            r.son_gecerli_s = max(r.son_gecerli_s,
                                  simdi_s + ACTIVE_ROUTE_TIMEOUT_S)

    def _ters_rota(self, kaynak: int, kaynak_sira: int, atlama: int,
                   sonraki: int, simdi_s: float) -> None:
        """RREQ'in kaynağına doğru ters rota (§6.5); tekrar olmayan her RREQ'te
        oluşturulur ya da güncellenir.

        Sıra büyükse kopyalanır, sonraki atlama gönderendir, atlama RREQ'ten
        alınır, ömür `max(mevcut, şimdi + 2·NET_TRAVERSAL_TIME −
        2·atlama·NODE_TRAVERSAL_TIME)` olur.
        """
        r = self._rota.get(kaynak)
        sira = (kaynak_sira if r is None or r.hedef_sira == SONSUZ_SIRA
                else max(r.hedef_sira, kaynak_sira))
        omur = (simdi_s + 2 * NET_TRAVERSAL_TIME_S
                - 2 * atlama * NODE_TRAVERSAL_TIME_S)
        if r is not None and r.gecerli:
            omur = max(omur, r.son_gecerli_s)
        self._rota[kaynak] = Rota(
            sonraki=sonraki, atlama=atlama, hedef_sira=sira,
            son_gecerli_s=omur, oncular=(r.oncular if r else set()))
        self._kurtarma(kaynak)

    def _rreq_isle(self, gonderen: int, y: dict, simdi_s: float) -> tuple:
        """RREQ işleme (§6.5)."""
        # §6.5: önceki atlamaya rota geçerli sıra numarası olmadan kurulur
        # (ns-3 `toNeighbor.SetValidSeqNo(false)`). Rota `kontrol_alindi`de
        # kuruldu, burada sırası düşürülür (K-208).
        onceki = self._rota.get(gonderen)
        if onceki is not None and onceki.atlama == 1 \
                and onceki.sonraki == gonderen:
            onceki.hedef_sira = SONSUZ_SIRA
        kaynak, kimlik = y["kaynak"], y["rreq_kimlik"]
        if (kaynak, kimlik) in self._gorulen_rreq:
            self._sayac["rreq_bastirilan"] += 1
            return ()
        self._gorulen_rreq[(kaynak, kimlik)] = simdi_s
        atlama = y["atlama"] + 1
        self._ters_rota(kaynak, y["kaynak_sira"], atlama, gonderen, simdi_s)

        hedef = y["hedef"]
        if hedef == self.kimlik:
            # §6.6.1: hedefin kendisi RREP üretir.
            if y["hedef_sira"] == self._sira + 1:
                self._sira_artir()
            self._sayac["rrep_uretilen"] += 1
            return (self._rrep_kur(
                hedef_adres=self.kimlik, hedef_sira=self._sira, atlama=0,
                kaynak=kaynak, omur_s=MY_ROUTE_TIMEOUT_S,
                sonraki=gonderen),)

        r = self._rota_al(hedef, simdi_s)
        bilinmiyor = y["hedef_sira"] == SONSUZ_SIRA          # U bayrağı
        if (r is not None and r.hedef_sira != SONSUZ_SIRA
                and (bilinmiyor or r.hedef_sira >= y["hedef_sira"])):
            # §6.6.2: etkin rotası ve yeterince büyük, geçerli sırası olan ara
            # düğüm RREP üretir, U bayraklı RREQ'e de (ns-3). Öncüller: ileri
            # rotaya gönderen, ters rotaya hedefe doğru sonraki atlama (K-208).
            r.oncular.add(gonderen)
            ters = self._rota.get(kaynak)
            if ters is not None:
                ters.oncular.add(r.sonraki)
            self._sayac["rrep_uretilen"] += 1
            yanit = (self._rrep_kur(
                hedef_adres=hedef, hedef_sira=r.hedef_sira, atlama=r.atlama,
                kaynak=kaynak, omur_s=max(0.0, r.son_gecerli_s - simdi_s),
                sonraki=gonderen),)
            if y["bayraklar"] & BAYRAK_G and ters is not None:
                # §6.6.3: G bayrağı kuruluysa hedefe karşılıksız RREP
                # gönderilir (K-244, ns-3 `SendReplyByIntermediateNode`).
                # Atlama ve ömür kaynağa giden girdiden, hedef = RREQ'in
                # kaynağı, sıra RREQ'in kaynak sırası, kaynak = RREQ'in hedefi.
                self._sayac["rrep_karsiliksiz"] += 1
                yanit += (self._rrep_kur(
                    hedef_adres=kaynak, hedef_sira=y["kaynak_sira"],
                    atlama=ters.atlama, kaynak=hedef,
                    omur_s=max(0.0, ters.son_gecerli_s - simdi_s),
                    sonraki=r.sonraki),)
            return yanit

        ttl = y["ttl"] - 1
        if ttl <= 0:
            return ()
        # §6.5: iletilen RREQ'in hedef sırası, gelen değer ile bu düğümün
        # bildiği geçerli sıranın büyüğüdür; düğümün kendi değeri değişmez
        # (K-208).
        bildigi = self._rota.get(hedef)
        yeni = dict(y, atlama=atlama, ttl=ttl)
        if bildigi is not None and bildigi.hedef_sira != SONSUZ_SIRA and (
                bilinmiyor or bildigi.hedef_sira > y["hedef_sira"]):
            yeni["hedef_sira"] = bildigi.hedef_sira
            yeni["bayraklar"] = y["bayraklar"] & ~BAYRAK_U   # U iner, G kalır
        self._sayac["rreq_iletilen"] += 1
        self._son_yayin_s = simdi_s
        return (KontrolIstegi.kur(None, RREQ, yeni,
                                  jitter_s=YAYIN_TITRESIMI_S),)

    def _rrep_isle(self, gonderen: int, y: dict, simdi_s: float) -> tuple:
        """RREP işleme (§6.7); HELLO da buraya gelir (§6.9).

        HELLO, düğümün kendisi hakkında yayınladığı RREP'tir: `kaynak == hedef
        == gönderen`. Gerçek RREP'te `kaynak` RREQ'i başlatan düğümdür.
        """
        # HELLO iletilmez. §6.9: komşuya etkin rota, ömür ≥ `ALLOWED_HELLO_LOSS
        # × HELLO_INTERVAL`, sıra HELLO'dan alınır (ns-3 `ProcessHello`). Rota
        # `kontrol_alindi`de kuruldu, burada sırası ve ömrü yazılır (K-208).
        if y["kaynak"] == y["hedef"]:
            k = self._rota.get(gonderen)
            if k is not None and k.gecerli and k.atlama == 1:
                k.hedef_sira = y["hedef_sira"]
                k.son_gecerli_s = max(
                    k.son_gecerli_s,
                    simdi_s + ALLOWED_HELLO_LOSS * HELLO_INTERVAL_S)
            return ()
        hedef, hedef_sira = y["hedef"], y["hedef_sira"]
        atlama = y["atlama"] + 1
        omur = simdi_s + y["omur_ms"] / 1000.0

        r = self._rota.get(hedef)
        # §6.7 (i)-(iv), ns-3 `RecvReply` ile aynı: sıra bilinmiyor; daha
        # büyük; eşit ve rota etkin değil; eşit ve daha az atlama. Rota
        # geçersiz olsa da daha küçük sıralı (bayat) RREP kabul edilmez, yoksa
        # döngü oluşur (K-205, `arsiv/teshis/u1_2026-09-29/aciklama/`).
        daha_iyi = (r is None
                    or r.hedef_sira == SONSUZ_SIRA                  # (i)
                    or hedef_sira > r.hedef_sira                    # (ii)
                    or (hedef_sira == r.hedef_sira
                        and (not r.gecerli or atlama < r.atlama)))  # (iii-iv)
        if daha_iyi:
            self._rota[hedef] = Rota(
                sonraki=gonderen, atlama=atlama, hedef_sira=hedef_sira,
                son_gecerli_s=omur,
                oncular=(r.oncular if r else set()))
            self._kurtarma(hedef)
            # Ara düğümde de rota kuruldu; bekleyen paketler için uyandırma
            # aşağıda, iletme dalında eklenir.
        # Reddedilen RREP mevcut rotanın ömrünü uzatmaz (K-208).

        kaynak = y["kaynak"]
        if kaynak == self.kimlik:
            # Keşif yalnız kullanılabilir bir rota varsa biter; bayat bir RREP
            # keşfi kapatırsa tampondaki paketler rotasız beklerdi.
            if (hedef in self._kesif
                    and self._rota_al(hedef, simdi_s) is not None):
                del self._kesif[hedef]
                self._sayac["kesif_basarili"] += 1
            if not daha_iyi:
                return ()
            # Tamponu bu uyandırma yeniden sordurur (K-135). Kurtarma beyanı
            # burada değil `_kurtarma`dadır: Δ'nın anahtarı hedef değil kopan
            # komşudur (K-139).
            return (Uyandirma(NODE_TRAVERSAL_TIME_S, "tampon"),)
        # §6.7: RREP yalnız ileri rota oluşturulduysa ya da güncellendiyse
        # iletilir (K-208). ns-3 koşulsuz iletir, bu alınmadı.
        if not daha_iyi:
            return ()
        geri = self._rota_al(kaynak, simdi_s)
        if geri is None:
            return ()
        # §6.7: ileri rotanın öncülüne kaynağa doğru sonraki atlama eklenir;
        # ters rotanın ömrü `max(mevcut, şimdi + ACTIVE_ROUTE_TIMEOUT)` olur;
        # gönderenin girdisinin öncülüne kaynağa doğru sonraki atlama eklenir.
        self._rota[hedef].oncular.add(geri.sonraki)
        geri.son_gecerli_s = max(geri.son_gecerli_s,
                                 simdi_s + ACTIVE_ROUTE_TIMEOUT_S)
        komsu = self._rota.get(gonderen)
        if komsu is not None:
            komsu.oncular.add(geri.sonraki)
        self._sayac["rrep_iletilen"] += 1
        iletim = self._rrep_kur(
            hedef_adres=hedef, hedef_sira=hedef_sira, atlama=atlama,
            kaynak=kaynak, omur_s=max(0.0, omur - simdi_s),
            sonraki=geri.sonraki)
        return (iletim, Uyandirma(NODE_TRAVERSAL_TIME_S, "tampon"))

    def _rerr_isle(self, gonderen: int, y: dict, simdi_s: float) -> tuple:
        """RERR işleme (§6.11): etkilenen rotalar geçersizleşir."""
        ulasilamaz = y["ulasilamaz"]
        etkilenen: list[int] = []
        for h, sira in zip(ulasilamaz, y["ulasilamaz_sira"], strict=True):
            r = self._rota.get(h)
            if r is not None and r.gecerli and r.sonraki == gonderen:
                self._gecersizlestir(r, simdi_s, rerr_sira=sira)
                etkilenen.append(h)
        if not etkilenen:
            return ()
        # RERR kopma beyanı üretmez (K-139); uzaktaki bir bağın haberidir, bu
        # düğümün kendi bağı sağlamdır.
        return self._rerr_kur(tuple(etkilenen), simdi_s)

    # --- kanca: iletim sonucu ve başarısızlık ---
    def iletim_sonucu(self, gozlem: Gozlem, hedef: int, basarili: bool,
                      tekrar: int, tur: str) -> None:
        """Sonuçlanan unicast kontrol çerçevesinin türünü gönderim sırasından
        bulur (K-244).

        Eşleme kayarsa (kontrol kuyruğu taşması, titreşimin sırayı
        değiştirmesi) tür bilinmez ve RREP sayılır.
        """
        if tur != "kontrol":
            return None
        sira = self._tek_yayin.get(hedef)
        self._son_sonuc = sira.pop(0) if sira else None
        if sira is not None and not sira:
            del self._tek_yayin[hedef]
        return None

    def iletim_basarisiz(self, gozlem: Gozlem, hedef: int | None,
                         tur: str) -> tuple:
        """MAC vazgeçti, bağ koptu (§6.11)."""
        if hedef is None:
            return ()
        simdi = float(gozlem.saat_s)
        if tur == "kontrol":
            tur_mesaj = self._son_sonuc or "rrep"
            self._son_sonuc = None
            # §6.8: RREP'in iletimi başarısız oldu, karşılıksız RREP dâhil
            # (K-194, K-244). Unicast RERR'in başarısızlığı yalnız bağ
            # kopmasıdır.
            if tur_mesaj == "rrep":
                self._kara_liste[hedef] = simdi + BLACKLIST_TIMEOUT_S
                self._sayac["kara_liste_eklenen"] += 1
        self._komsu.pop(hedef, None)
        return self._bag_koptu(hedef, simdi)

    def _kara_listede(self, komsu: int, simdi_s: float) -> bool:
        """`BLACKLIST_TIMEOUT` dolmadıysa listededir, dolmuşsa çıkarılır
        (§6.8)."""
        bitis = self._kara_liste.get(komsu)
        if bitis is None:
            return False
        if simdi_s >= bitis:
            del self._kara_liste[komsu]
            return False
        return True

    # --- kanca: teşhis ---
    def teshis(self, dugum: int) -> dict:
        """Yalnız sonuç satırına yazılır."""
        gecerli = sum(1 for r in self._rota.values() if r.gecerli)
        return {**self._sayac,
                "rota_girdisi": len(self._rota),
                "rota_gecerli": gecerli,
                "komsu": len(self._komsu),
                "suren_kesif": len(self._kesif)}
