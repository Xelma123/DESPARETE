"""AOMDV: Marina ve Das (ICNP 2001), RFC 3561 üzerinde.

Makale AOMDV'yi AODV'nin uzantısı olarak tanımlar, bu yüzden sınıf `AODV`den
türer. HELLO (§6.9), genişleyen halka araması ve yeniden deneme (§6.3, §6.4),
rota bekleme tamponu, hız sınırları (§10), RERR'in öncül kuralı (§6.11), sıra
numarası kuralları ve zaman aşımları miras alınır.

Burada yalnız makalenin değiştirdiği yerler yazılıdır: rota girdisi (Şekil 2b),
güncelleme kuralı (Şekil 3), RREQ'in `ilk_atlama` alanı ve yinelenen kopyaların
işlenmesi, hedefin k kopyaya cevabı, RREP'in farklı ters yollardan dönmesi
(§3.2) ve rota bakımı (§1).

AODV'nin beyanlı sapmaları (`aodv_bicim.py`) burada da geçerlidir.

Makalede ve RFC 3561'de olmayan seçimler (`v2/02` §R4.1):

  S1. Veri tek yoldan gider: en az atlamalı yol, eşitlikte küçük komşu kimliği.
  O yol düşünce sıradakine geçilir. Makale §3.2 yük dengelemeyi değil hata
  dayanıklılığını inceler.
  S2. Yol başına zaman aşımı yoktur, girdi başına tek ömür vardır (Şekil 2b).
  Yedek yol bayatlayabilir ve geçiş bir MAC vazgeçmesine mal olabilir; bu
  AOMDV'yi zayıflatabilir.
  S3. Bağ kopunca o komşudan geçen yollar silinir. Yolu kalmayan hedef
  geçersizleşir ve RERR'e girer (§6.11); yolu kalan hedef için RERR
  gönderilmez.
  S4. RERR alınca yalnız gönderenden geçen yol silinir; devamı S3 gibidir.
  S5. RREP'i ileten ara düğüm kendi ilanını (sıra, ilan edilen atlama) taşır ve
  RREP'i bu keşifte henüz kullanılmamış bir ters yoldan gönderir; hepsi
  kullanıldıysa birincilden (§3.1, §3.2).
  S6. `ilk_atlama` alanı 32 bittir (`aomdv_bicim.py`).
  S7. Hedefte ters rotayı yalnız yeni `ilk_atlama` taşıyan kopya kurar; cevap
  ise ilk atlamadan bağımsız olarak k ayrı komşuya gider (§3.2).
  S8. Kontrol mesajı alınan komşuya `(n, 1)` yolu güncelleme kuralının dışından
  eklenir (AODV §6.2). Sonraki atlaması hedefin kendisi olan yol döngü kuramaz.
  S9. Ölçüm beyanı (K-139): `kopma(K)`, geçerli bir girdinin birincil yolu
  K'dan geçiyorsa; `rota_kuruldu(K)`, etkilenen hedeflerden birine yol kaldıysa
  aynı anda (Δ = 0). Yedek yolu düşen hedef etkilenmiş sayılmaz.
  S10. Geçersiz girdiye gelen ilan sıra karşılaştırılmadan kabul edilir. Şekil
  3 bu durumu ele almaz; gerekçe `_kural`dadır.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from sim2.gozlem.karar import Beyan
from sim2.gozlem.kontrol import KontrolIstegi, Uyandirma
from protokoller.aodv import AODV
from protokoller.aodv_bicim import (
    ACTIVE_ROUTE_TIMEOUT_S, ALLOWED_HELLO_LOSS, HELLO_INTERVAL_S,
    MY_ROUTE_TIMEOUT_S, NET_TRAVERSAL_TIME_S, NODE_TRAVERSAL_TIME_S,
    PATH_DISCOVERY_TIME_S, SONSUZ_SIRA)
from protokoller.aomdv_bicim import K_CEVAP, RREQ

__all__ = ["AOMDV", "CokluRota"]

# Şekil 3'ün ∞'u: bu sıra numarasıyla henüz ilan edilmedi.
_SONSUZ = float("inf")


@dataclass(slots=True)
class CokluRota:
    """AOMDV rota girdisi (Şekil 2b): RFC 3561 §6.2 alanları ve yol listesi.

    `sonraki` ve `atlama` birincil yolu verir (S1); AODV'nin veri gönderme kodu
    bunları okur. Geçerli bir girdinin en az bir yolu vardır, yolu kalmayan
    girdi geçersizleştirilir.
    """

    hedef_sira: int
    yollar: dict[int, int] = field(default_factory=dict)   # sonraki → atlama
    ilan_atlama: float = _SONSUZ  # advertised_hopcount
    gecerli: bool = True
    son_gecerli_s: float = 0.0
    silme_s: float = 0.0
    oncular: set[int] = field(default_factory=set)

    def _sirali(self) -> list[tuple[int, int]]:
        return sorted((a, s) for s, a in self.yollar.items())

    @property
    def sonraki(self) -> int:
        return self._sirali()[0][1]

    @property
    def atlama(self) -> int:
        return self._sirali()[0][0]

    def ilan_et(self) -> int:
        """İlan edilen atlama sayısını günceller ve döndürür (§3.1): yolların
        atlama sayılarının en büyüğü."""
        self.ilan_atlama = max(self.yollar.values())
        return int(self.ilan_atlama)


class AOMDV(AODV):
    """Ad hoc On-demand Multipath Distance Vector (Marina ve Das 2001)."""

    ad = "aomdv"

    __slots__ = ("_ilk_atlama", "_cevaplanan", "_rrep_yolu")

    def __init__(self, kimlik: int) -> None:
        super().__init__(kimlik)
        # (kaynak, rreq_kimlik) → RREQ'in geldiği ilk atlamalar (§3.2).
        self._ilk_atlama: dict[tuple[int, int], set[int]] = {}
        # Hedefte: (kaynak, rreq_kimlik) → cevap verilen komşular (§3.2).
        self._cevaplanan: dict[tuple[int, int], set[int]] = {}
        # (kaynak, hedef, sıra) → [ilk görülme, kullanılan ters yollar] (S5).
        self._rrep_yolu: dict[tuple[int, int, int], tuple[float, set[int]]] = {}
        self._sayac.update({"rreq_yeni_yol": 0, "yol_dusen": 0,
                            "yedek_yola_gecis": 0, "cevap_siniri": 0})

    # --- Şekil 3: güncelleme kuralı ---
    def _kural(self, hedef: int, sira_j: int, ilan_j: int, j: int,
               omur_s: float) -> bool:
        """Şekil 3'ün güncelleme kuralı. j üzerinden yeni bir yol kurulduysa
        `True` döner.

            (1) if seq_i < seq_j:            (2) seq_i := seq_j
            (3)   if i ≠ d: (4) adv_i := ∞   (5) route_list := NULL
                            (6) insert (j, adv_j + 1)
            (7)   else: (8) adv_i := 0
            (9) elif seq_i = seq_j and (adv_i, i) > (adv_j, j):
            (10)  insert (j, adv_j + 1)

        (9) sözlük sırasıyla karşılaştırır. Yol listesi girdisi yoksa (1) dalı
        işler. Düğüm kendine rota tutmaz (7, 8).

        Geçersiz girdide de (1) dalı işler (S10). RFC 3561 §6.7 bu durumda
        yalnız eşit ya da büyük sırayı kabul eder ve `AODV` öyle yapar.
        AOMDV'de kural harfiyen uygulanınca, yerelde artırılan sıra (§6.11)
        hedefin gerçek sırasını geçiyor ve kaynak hedefin cevabını bayat diye
        reddediyordu (küçük dünyada `bagimsiz-yok`: PDR 0,323, AODV 0,510). Bu
        seçimin AOMDV'deki döngü etkisi ayrıca ölçülmedi.
        """
        if hedef == self.kimlik:
            return False
        r = self._rota.get(hedef)
        if r is None or not r.gecerli or r.hedef_sira < sira_j:
            onculer = r.oncular if r is not None else set()
            self._rota[hedef] = CokluRota(
                hedef_sira=sira_j, yollar={j: ilan_j + 1},
                son_gecerli_s=omur_s, oncular=onculer)
            return True
        if r.hedef_sira == sira_j and (r.ilan_atlama, self.kimlik) > (ilan_j, j):
            yeni = j not in r.yollar
            r.yollar[j] = ilan_j + 1
            r.son_gecerli_s = max(r.son_gecerli_s, omur_s)
            return yeni
        return False

    def _gecersizlestir(self, r, simdi_s: float, **kosul) -> None:
        """RFC §6.11'e ek olarak yol listesini ve ilanı boşaltır; girdi
        silinmez. Sıra numarası kuralı AODV'den miras alınır (K-205, K-208)."""
        super()._gecersizlestir(r, simdi_s, **kosul)
        r.yollar.clear()
        r.ilan_atlama = _SONSUZ

    def _son_atlama(self, r) -> int | None:
        """Yolu kalmayan geçersiz girdi son atlamayı bilmez, keşif
        `TTL_START`tan başlar (§6.4)."""
        return r.atlama if r.yollar else None

    # --- RREQ ---
    def _rreq_kur(self, hedef: int, ttl: int, simdi_s: float) -> KontrolIstegi:
        """RFC §6.3'ün RREQ'ine `ilk_atlama` alanını ekler.

        Kaynağın kendi RREQ'inde alan anlamsızdır, kaynak kendi kimliğini
        yazar; ilk atlama RREQ'i kaynaktan duyan komşudur (`_rreq_isle`).
        """
        ist = super()._rreq_kur(hedef, ttl, simdi_s)
        return KontrolIstegi.kur(None, RREQ, {**dict(ist.yuk),
                                              "ilk_atlama": self.kimlik})

    def _ters_omur(self, atlama: int, simdi_s: float) -> float:
        """Ters rota ömrü (§6.5); `AODV._ters_rota` ile aynı formül."""
        omur = simdi_s + 2 * NET_TRAVERSAL_TIME_S - 2 * atlama * NODE_TRAVERSAL_TIME_S
        return max(omur, simdi_s + ACTIVE_ROUTE_TIMEOUT_S)

    def _rreq_isle(self, gonderen: int, y: dict, simdi_s: float) -> tuple:
        """RREQ işleme (§3.2); yinelenen kopyalar hemen atılmaz."""
        # §6.5: önceki atlamaya rota geçerli sıra numarası olmadan kurulur
        # (K-210).
        onceki = self._rota.get(gonderen)
        if onceki is not None and onceki.yollar.get(gonderen) == 1:
            onceki.hedef_sira = SONSUZ_SIRA
        kaynak, kimlik, hedef = y["kaynak"], y["rreq_kimlik"], y["hedef"]
        anahtar = (kaynak, kimlik)
        if kaynak == self.kimlik:
            self._sayac["rreq_bastirilan"] += 1
            return ()
        # RREQ kaynağın kendisinden duyulduysa ilk atlama bu düğümdür.
        ilk = self.kimlik if gonderen == kaynak else y["ilk_atlama"]
        ilk_kopya = anahtar not in self._gorulen_rreq
        gorulen = self._ilk_atlama.setdefault(anahtar, set())
        yeni_ilk = ilk not in gorulen
        if ilk_kopya:
            self._gorulen_rreq[anahtar] = simdi_s
        elif not yeni_ilk and hedef != self.kimlik:
            self._sayac["rreq_bastirilan"] += 1
            return ()
        yeni_yol = False
        if yeni_ilk:
            gorulen.add(ilk)
            yeni_yol = self._kural(kaynak, y["kaynak_sira"], y["atlama"], gonderen,
                                   self._ters_omur(y["atlama"] + 1, simdi_s))
            if yeni_yol:
                self._kurtarma(kaynak)
                if not ilk_kopya:
                    self._sayac["rreq_yeni_yol"] += 1

        if hedef == self.kimlik:
            # §3.2, "looser reply policy": en çok k ayrı komşuya, ilk atlamadan
            # bağımsız. RFC §6.6.1'in sıra kuralı geçerlidir.
            cevap = self._cevaplanan.setdefault(anahtar, set())
            if gonderen in cevap or len(cevap) >= K_CEVAP:
                self._sayac["cevap_siniri"] += 1
                return ()
            cevap.add(gonderen)
            if y["hedef_sira"] == self._sira + 1:
                self._sira_artir()
            self._sayac["rrep_uretilen"] += 1
            return (self._rrep_kur(
                hedef_adres=self.kimlik, hedef_sira=self._sira, atlama=0,
                kaynak=kaynak, omur_s=MY_ROUTE_TIMEOUT_S, sonraki=gonderen),)

        r = self._rota_al(hedef, simdi_s)
        # RFC §6.6.2 (K-210): kendi sırası geçerli ve RREQ'inkinden büyük ya da
        # eşit olmalı; U bayraklı RREQ'e de yanıt verilir (ns-3).
        bilinmiyor = y["hedef_sira"] == SONSUZ_SIRA
        taze = (r is not None and r.hedef_sira != SONSUZ_SIRA
                and (bilinmiyor or r.hedef_sira >= y["hedef_sira"]))
        if taze and (ilk_kopya or yeni_yol):
            # §3.2: ters yol kurulduysa ve hedefe taze bir rota varsa ara düğüm
            # RREP gönderir.
            r.oncular.add(gonderen)
            # RFC §6.6.2: ters rotanın öncülüne hedefe doğru sonraki atlama
            # eklenir, yol koparsa RERR kaynağa ulaşsın (K-210).
            ters = self._rota.get(kaynak)
            if ters is not None:
                ters.oncular.add(r.sonraki)
            self._sayac["rrep_uretilen"] += 1
            return (self._rrep_kur(
                hedef_adres=hedef, hedef_sira=r.hedef_sira, atlama=r.ilan_et(),
                kaynak=kaynak, omur_s=max(0.0, r.son_gecerli_s - simdi_s),
                sonraki=gonderen),)
        # §3.2: yalnız ilk gelen RREQ kopyası iletilir.
        if not ilk_kopya:
            return ()
        ttl = y["ttl"] - 1
        if ttl <= 0:
            return ()
        geri = self._rota.get(kaynak)
        if geri is None or not geri.gecerli:
            return ()
        self._sayac["rreq_iletilen"] += 1
        self._son_yayin_s = simdi_s
        # §3.1: RREQ kaynak için bir ilandır, `atlama` ilan edilen atlamadır.
        yeni_y = {**y, "atlama": geri.ilan_et(), "ttl": ttl, "ilk_atlama": ilk}
        # RFC §6.5: hedef sırası gelen değer ile bilinen geçerli sıranın
        # büyüğüdür, U bayrağı iner (K-210).
        bildigi = self._rota.get(hedef)
        if bildigi is not None and bildigi.hedef_sira != SONSUZ_SIRA and (
                bilinmiyor or bildigi.hedef_sira > y["hedef_sira"]):
            yeni_y["hedef_sira"] = bildigi.hedef_sira
            yeni_y["bayraklar"] = 0
        return (KontrolIstegi.kur(None, RREQ, yeni_y),)

    # --- RREP ---
    def _rrep_isle(self, gonderen: int, y: dict, simdi_s: float) -> tuple:
        """RREP işleme (§3.1, §3.2): RREP bir hedef ilanıdır, güncelleme
        kuralından geçer."""
        if y["kaynak"] == y["hedef"]:
            # HELLO (§6.9) iletilmez. Komşu rotası HELLO'nun sırasını taşır
            # (K-210): komşunun kendisi hakkındaki atlama-0 ilanı olarak Şekil
            # 3'ün kuralından geçer; ömür ≥ ALLOWED_HELLO_LOSS ×
            # HELLO_INTERVAL.
            self._kural(gonderen, y["hedef_sira"], 0, gonderen,
                        simdi_s + ALLOWED_HELLO_LOSS * HELLO_INTERVAL_S)
            return ()
        hedef, kaynak = y["hedef"], y["kaynak"]
        omur = simdi_s + y["omur_ms"] / 1000.0
        yeni = self._kural(hedef, y["hedef_sira"], y["atlama"], gonderen, omur)
        if yeni:
            self._kurtarma(hedef)
        if kaynak == self.kimlik:
            # Keşif yalnız kullanılabilir rota varsa biter (K-210).
            if (hedef in self._kesif
                    and self._rota_al(hedef, simdi_s) is not None):
                del self._kesif[hedef]
                self._sayac["kesif_basarili"] += 1
            if not yeni:
                return ()
            return (Uyandirma(NODE_TRAVERSAL_TIME_S, "tampon"),)
        r = self._rota_al(hedef, simdi_s)
        geri = self._rota_al(kaynak, simdi_s)
        if r is None or geri is None:
            return ()
        # S5: bu keşifte henüz kullanılmamış bir ters yol.
        anahtar = (kaynak, hedef, r.hedef_sira)
        _t, kullanilan = self._rrep_yolu.setdefault(anahtar, (simdi_s, set()))
        adaylar = [s for _a, s in geri._sirali()
                   if s in self._komsu and s not in kullanilan]
        yol = adaylar[0] if adaylar else geri.sonraki
        kullanilan.add(yol)
        r.oncular.add(yol)
        # RFC §6.7 (K-210): iletimde kullanılan ters yolun ömrü `max(mevcut,
        # şimdi + ACTIVE_ROUTE_TIMEOUT)` olur; gönderenin girdisinin öncülüne
        # kaynağa doğru sonraki atlama eklenir.
        geri.son_gecerli_s = max(geri.son_gecerli_s,
                                 simdi_s + ACTIVE_ROUTE_TIMEOUT_S)
        komsu = self._rota.get(gonderen)
        if komsu is not None:
            komsu.oncular.add(yol)
        self._sayac["rrep_iletilen"] += 1
        iletim = self._rrep_kur(
            hedef_adres=hedef, hedef_sira=r.hedef_sira, atlama=r.ilan_et(),
            kaynak=kaynak, omur_s=max(0.0, r.son_gecerli_s - simdi_s),
            sonraki=yol)
        if yeni:
            return (iletim, Uyandirma(NODE_TRAVERSAL_TIME_S, "tampon"))
        return (iletim,)

    # --- komşu rotası, bağ kopması, RERR ---
    def _komsu_rotasi(self, komsu: int, simdi_s: float) -> None:
        """Tek atlamalı yol, `ACTIVE_ROUTE_TIMEOUT` ömürlü (RFC §6.2, S8).

        Yeniden kurulan girdi geçerli sıra numarası taşımaz (ns-3
        `UpdateRouteToNeighbor`, K-210).
        """
        r = self._rota.get(komsu)
        if r is None or not r.gecerli:
            self._rota[komsu] = CokluRota(
                hedef_sira=SONSUZ_SIRA,
                yollar={komsu: 1},
                son_gecerli_s=simdi_s + ACTIVE_ROUTE_TIMEOUT_S,
                oncular=(r.oncular if r else set()))
            self._kurtarma(komsu)
            return
        r.yollar.setdefault(komsu, 1)
        r.son_gecerli_s = max(r.son_gecerli_s, simdi_s + ACTIVE_ROUTE_TIMEOUT_S)

    def _bag_koptu(self, komsu: int, simdi_s: float) -> tuple:
        """Kopan komşudan geçen yollar düşer (S3, S9)."""
        etkilenen: list[int] = []
        olen: list[int] = []
        for h, r in self._rota.items():
            if not r.gecerli or komsu not in r.yollar:
                continue
            birincil = r.sonraki == komsu
            del r.yollar[komsu]
            self._sayac["yol_dusen"] += 1
            if birincil:
                etkilenen.append(h)
            if not r.yollar:
                self._gecersizlestir(r, simdi_s)
                olen.append(h)
        if not etkilenen:
            return ()
        self._kopuk.setdefault(komsu, set()).update(etkilenen)
        beyanlar: tuple = (Beyan("kopma", komsu=komsu),)
        if any(self._rota[h].gecerli for h in etkilenen):
            # Yedek yol zaten varsa kurtarma aynı anda beyan edilir (S9).
            del self._kopuk[komsu]
            self._sayac["yedek_yola_gecis"] += 1
            beyanlar += (Beyan("rota_kuruldu", komsu=komsu),)
        return beyanlar + self._rerr_kur(tuple(olen), simdi_s)

    def _rerr_isle(self, gonderen: int, y: dict, simdi_s: float) -> tuple:
        """Yalnız gönderenden geçen yol düşer (S4). RERR kopma beyanı değildir
        (K-139)."""
        olen: list[int] = []
        for h, sira in zip(y["ulasilamaz"], y["ulasilamaz_sira"], strict=True):
            r = self._rota.get(h)
            if r is None or not r.gecerli or gonderen not in r.yollar:
                continue
            del r.yollar[gonderen]
            self._sayac["yol_dusen"] += 1
            if not r.yollar:
                # RFC §6.11 (iii): sıra RERR'den kopyalanır (K-210).
                self._gecersizlestir(r, simdi_s, rerr_sira=sira)
                olen.append(h)
        if not olen:
            return ()
        return self._rerr_kur(tuple(olen), simdi_s)

    # --- bakım ---
    def _bakim(self, simdi_s: float) -> tuple:
        """Miras alınan süpürmeye ek olarak §3.2'nin kopya kayıtlarını
        temizler; kayıtlar `PATH_DISCOVERY_TIME` yaşar."""
        niyetler = super()._bakim(simdi_s)
        for d in (self._ilk_atlama, self._cevaplanan):
            for k in [k for k in d if k not in self._gorulen_rreq]:
                del d[k]
        for k in [k for k, (t, _) in self._rrep_yolu.items()
                  if simdi_s - t > PATH_DISCOVERY_TIME_S]:
            del self._rrep_yolu[k]
        return niyetler

    def teshis(self, dugum: int) -> dict:
        """Yalnız sonuç satırına yazılır."""
        t = super().teshis(dugum)
        gecerli = [r for r in self._rota.values() if r.gecerli]
        t["yol_toplam"] = sum(len(r.yollar) for r in gecerli)
        t["cok_yollu_girdi"] = sum(1 for r in gecerli if len(r.yollar) > 1)
        return t
