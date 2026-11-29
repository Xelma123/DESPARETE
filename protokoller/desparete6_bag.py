"""
DESPARETE 6 · B3 · bağın durumu (`v2/bilesen/B3-BAG-DURUMU.md`; kural
numaraları kâğıdındır).

B3 her komşu bağı için iki şey verir: durum (OLAĞAN · SON ÇARE · KULLANILMAZ)
ve maliyet (beklenen deneme sayısı, ETX; tamsayısı × 64). Maliyet yalnız
burada hesaplanır (`18` §1.4 sözleşme 3). Yolu seçmez: o iş B4'ün.

- **Çekirdek (genel):** maliyet selamdan, eşikle düşürme yok (kural 1–3);
  "veri yok" güvenlik ağı (kural 7, `veri_yok`).
- **Karıştırma eki:** B2'nin kanıtıyla SON ÇARE (kural 5–6, 8) ve hariç
  aralık (kural 9–10); karıştırma katmanının bayrak grubuyla kapanır (§10).

🔒 Yalnız B1'i ve B2'yi okur (sözleşme 1); gözlem sözleşmesinin hiçbir
alanını doğrudan okumaz. Durum her niyetli kancada kanıttan yeniden
hesaplanır; geçmişe bağlı bir histerezisi yoktur (§4).
"""

from __future__ import annotations

from protokoller.desparete6_bicim import (
    INF, MALIYET_SONSUZ, Bayraklar, Degerler, aralikta, maliyet_tamsayi,
    ust_ile_kes)
from protokoller.desparete6_kanit import KaristirmaKaniti
from protokoller.desparete6_komsu import SILINEN, KomsuTablosu

__all__ = ["OLAGAN", "SON_CARE", "KULLANILMAZ", "BILDIRIM", "GONDERICI",
           "VERI_YOK", "BagDurumu"]

OLAGAN, SON_CARE, KULLANILMAZ = "olagan", "son_care", "kullanilmaz"
BILDIRIM, GONDERICI, VERI_YOK = "bildirim", "gonderici", "veri_yok"
_SEBEPLER = (BILDIRIM, GONDERICI, VERI_YOK)


class _Bag:
    """Komşu j'nin bağı (§3)."""

    __slots__ = ("durum", "sebepler", "durum_t", "E", "M", "son_t",
                 "istisna")

    def __init__(self, t: float) -> None:
        self.durum = KULLANILMAZ
        self.sebepler: frozenset[str] = frozenset()
        self.durum_t = t                  # kayda giriş
        self.E = INF
        self.M = MALIYET_SONSUZ
        self.son_t = t                    # son güncelleme (tanının süresi)
        self.istisna = False              # geçit istisnası sürüyor mu (tanı)


class BagDurumu:
    """B3."""

    __slots__ = ("d", "b", "gecit", "_bag", "_son_olay_no", "degisenler",
                 "sayac")

    def __init__(self, d: Degerler, b: Bayraklar, gecit: int) -> None:
        self.d = d
        self.b = b
        self.gecit = gecit
        self._bag: dict[int, _Bag] = {}
        self._son_olay_no = 0
        # Kanca başına "durum değişti" olayları (kural 4); bir sonraki
        # kancanın başında boşalır (§3).
        self.degisenler: list[int] = []
        # Ölçümde sayılacak tanı (§13); süreler saniye.
        self.sayac: dict[str, float] = {
            "olagan_son_care": 0, "son_care_olagan": 0, "kullanilmaz_giris": 0,
            "kullanilmaz_cikis": 0, "bildirim_dogdu": 0, "gonderici_dogdu": 0,
            "veri_yok_dogdu": 0, "gecit_istisnasi": 0,
            "sure_son_care": 0.0, "sure_bildirim": 0.0, "sure_gonderici": 0.0,
            "sure_veri_yok": 0.0}

    # ==================================================================
    # Kanca
    # ==================================================================
    def kanca_basi(self) -> None:
        self.degisenler.clear()

    def guncelle(self, t: float, b1: KomsuTablosu,
                 b2: KaristirmaKaniti) -> None:
        """Kural 11: her niyetli kancada, B2'den sonra ve B4'ten önce; önce
        maliyet (kural 1–2), sonra sebepler (kural 5–8), sonra durum (kural
        4). Yeni ve silinen komşu olayıyla (B1) kayıt açılır ve silinir."""
        d, b = self.d, self.b
        self._b1_olaylari(b1)
        kendi = b2.kendi_araliklar() if b.katman_etkin else ()
        kendi_kes = self._kes(kendi) if b.haric_etkin else ()
        for j in b1.komsu_kumesi():
            bag = self._bag.get(j)
            if bag is None:
                bag = self._bag[j] = _Bag(b1.tazelik(j).ilk_t)
            self._sureleri_yaz(bag, t)
            # A · maliyet (kural 1–2, hariç aralıkla kural 9)
            olcu = b1.selam_olcusu(j, t, self.haric_listesi(j, b2, kendi_kes))
            bag.E = INF if olcu.n_s < d.ORNEK_EN_AZ else olcu.E_selam
            bag.M = maliyet_tamsayi(bag.E, d.MALIYET_BIRIM)
            # B · sebepler (kural 5–8)
            sebepler = set()
            if b.katman_etkin:
                kat = []
                if b2.bildirim(j)[0] == 1:                       # kural 5
                    kat.append(BILDIRIM)
                if b.gonderici_etkin and self._gonderici(j, t, b1, b2,
                                                         kendi):  # kural 6
                    kat.append(GONDERICI)
                if j == self.gecit:                              # kural 8
                    if kat and not bag.istisna:
                        self.sayac["gecit_istisnasi"] += 1
                    bag.istisna = bool(kat)
                else:
                    sebepler.update(kat)
            if b.veri_yok and self._veri_yok(j, t, b1, kendi):   # kural 7
                sebepler.add(VERI_YOK)
            for s in _SEBEPLER:
                if s in sebepler and s not in bag.sebepler:
                    self.sayac[f"{s}_dogdu"] += 1
            # Kural 4: durum
            if bag.M >= MALIYET_SONSUZ:
                durum = KULLANILMAZ
            elif sebepler:
                durum = SON_CARE
            else:
                durum = OLAGAN
            bag.sebepler = frozenset(sebepler)
            if durum != bag.durum:
                self._gecis_say(bag.durum, durum)
                bag.durum = durum
                bag.durum_t = t
                self.degisenler.append(j)

    # ==================================================================
    # Çıktılar (kural 12)
    # ==================================================================
    def komsu_kumesi(self) -> tuple[int, ...]:
        return tuple(sorted(self._bag))

    def durum(self, j: int) -> str:
        """Kaydı olmayan komşu KULLANILMAZ'dır."""
        bag = self._bag.get(j)
        return KULLANILMAZ if bag is None else bag.durum

    def sebepler(self, j: int) -> frozenset[str]:
        bag = self._bag.get(j)
        return frozenset() if bag is None else bag.sebepler

    def durum_t(self, j: int) -> float | None:
        bag = self._bag.get(j)
        return None if bag is None else bag.durum_t

    def maliyet(self, j: int) -> tuple[float, int]:
        """(E, M); kaydı olmayan komşuda (∞, 0xFFFF)."""
        bag = self._bag.get(j)
        return (INF, MALIYET_SONSUZ) if bag is None else (bag.E, bag.M)

    def haric_listesi(self, j: int, b2: KaristirmaKaniti,
                      kendi_kes=None) -> tuple[tuple[float, float], ...]:
        """Kural 9: j'nin ölçüsü için hariç aralıklar. Kendi aralıklarım ve
        j'nin bildirim aralıkları (başlangıcı `BILDIRIM_PAYI_S` öne çekilerek);
        her aralık en çok `HARIC_UST_S`. Grup ya da `haric_aralik` kapalıyken
        boş."""
        if not self.b.haric_etkin:
            return ()
        if kendi_kes is None:
            kendi_kes = self._kes(b2.kendi_araliklar())
        pay = self.d.BILDIRIM_PAYI_S
        bildirim = self._kes(tuple((bas - pay, son) for bas, son
                                   in b2.bildirim_araliklari(j)))
        return kendi_kes + bildirim

    def oran_listesi(self, t: float, b1: KomsuTablosu,
                     b2: KaristirmaKaniti) -> tuple[tuple[int, float], ...]:
        """Kural 10: komşulara bildirilecek oranlar, yalnız kendi
        aralıklarımla ve aynı üst süreyle; karıştırma eki kapalıyken ham."""
        haric = self._kes(b2.kendi_araliklar()) if self.b.haric_etkin else ()
        return b1.oran_listesi(t, haric)

    # ==================================================================
    # İç işler
    # ==================================================================
    def _kes(self, araliklar) -> tuple[tuple[float, float], ...]:
        """Üst süre (kural 9): [b, s] yerine [b, min(s, b + HARIC_UST_S)].
        Kesilen aralıkların tanısı B2'nin aralıklarından sayılır (kabuk)."""
        return ust_ile_kes(araliklar, self.d.HARIC_UST_S)

    def _gonderici(self, j: int, t: float, b1: KomsuTablosu,
                   b2: KaristirmaKaniti, kendi) -> bool:
        """Kural 6: geçerli bir gönderici olayı (anı e) var; e'den sonra j'ye
        giden bütün veri kayıtları tam denemeli (kendi aralıklarıma düşenler
        sayılmaz) ve şimdi − max(e, bu kayıtların en yenisi) ≤ `KANIT_OMUR_S`.
        Başarılı bir çerçeve sebebi hemen kaldırır."""
        e, _ = b2.gonderici_olayi(j)
        if e is None:
            return False
        son = e
        for r in b1.veri_kayitlari(j):
            if r.an <= e or aralikta(r.an, kendi):
                continue
            if r.deneme < self.d.GK_DENEME:
                return False
            son = max(son, r.an)
        return t - son <= self.d.KANIT_OMUR_S

    def _veri_yok(self, j: int, t: float, b1: KomsuTablosu, kendi) -> bool:
        """Kural 7: son `VERI_PENCERE_S` içinde, kendi aralıklarım dışında en
        az `VERI_YOK_N` kayıt; son `VERI_YOK_N`'inin hepsi vazgeçme; en
        yenisinden beri en çok `KANIT_OMUR_S`."""
        d = self.d
        alt = t - d.VERI_PENCERE_S
        kayitlar = [r for r in b1.veri_kayitlari(j)
                    if r.an >= alt and not aralikta(r.an, kendi)]
        if len(kayitlar) < d.VERI_YOK_N:
            return False
        son = kayitlar[-d.VERI_YOK_N:]
        return (not any(r.onay for r in son)
                and t - son[-1].an <= d.KANIT_OMUR_S)

    def _sureleri_yaz(self, bag: _Bag, t: float) -> None:
        """Tanı: SON ÇARE'de, sebebe göre geçen süre."""
        dt = t - bag.son_t
        if dt > 0 and bag.durum == SON_CARE:
            self.sayac["sure_son_care"] += dt
            for s in bag.sebepler:
                self.sayac[f"sure_{s}"] += dt
        bag.son_t = t

    def _gecis_say(self, eski: str, yeni: str) -> None:
        if yeni == KULLANILMAZ:
            self.sayac["kullanilmaz_giris"] += 1
        elif eski == KULLANILMAZ:
            self.sayac["kullanilmaz_cikis"] += 1
        elif eski == OLAGAN and yeni == SON_CARE:
            self.sayac["olagan_son_care"] += 1
        elif eski == SON_CARE and yeni == OLAGAN:
            self.sayac["son_care_olagan"] += 1

    def _b1_olaylari(self, b1: KomsuTablosu) -> None:
        for no, tur, j in b1.olaylar(self._son_olay_no):
            self._son_olay_no = no
            if tur == SILINEN:
                self._bag.pop(j, None)
