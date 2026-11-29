"""
DESPARETE 6 · B1 · komşu ve bağın ölçüsü (`v2/bilesen/B1-KOMSU-VE-BAG.md`;
kural numaraları kâğıdındır).

B1 komşuların kim olduğunu, her bağın iki yönde ve veri için ne kadar iyi
olduğunu ve bu bilgilerin tazeliğini ölçer. Karar vermez: bağın kullanılıp
kullanılmayacağı ve maliyeti B3'ündür (`18` §1.4 sözleşme 3).

🔒 B1 en alttadır, hiçbir bileşenin durumunu okumaz. Durumunu yalnız kabuk
(`desparete6`) gözlemle değiştirir: `zaman_isle`, `selam_al`, `veri_sonucu`,
`cerceve_duyuldu`, `olaylari_bosalt`. Öteki bileşenler yalnız okuma
yöntemlerini çağırır (sözleşme 1–2).

🔒 Selam örnekleri ZAMAN SIRASIYLA tutulur (ileri sarmanın sıfırları geçmişe
yazılır; kural 4). "En yeni", "en eski" ve "son örnekler" zamana göredir; B2
teşhisinin sayımı da böyleydi (`arsiv/teshis/faz5_3_b2_isaretler_2026-11-24/
isaret.py`, `bag_simule`).
"""

from __future__ import annotations

import bisect
from collections import deque
from dataclasses import dataclass

from protokoller.desparete6_bicim import (
    INF, Degerler, aralikta, kesisim_suresi, sira_artir, sira_farki)

__all__ = ["YENI", "SILINEN", "VeriKaydi", "SelamOlcusu", "VeriOlcusu",
           "Tazelik", "KomsuTablosu"]

YENI, SILINEN = "yeni", "silinen"          # kural 18'in olay türleri

_ZAMAN_ASIMI, _SILME = 0, 1                # kural 20: aynı anda önce zaman aşımı


@dataclass(frozen=True, slots=True)
class VeriKaydi:
    """Kural 8'in kaydı. `no` komşu başına artan sıradır: okuyan (B2 kural
    12) her kaydı bir kez ve sırasıyla işler."""

    no: int
    an: float
    deneme: int          # `tekrar + 1`, 1–7; vazgeçmede 7
    onay: bool


@dataclass(frozen=True, slots=True)
class SelamOlcusu:
    """Kural 11–13 (hariç aralıkla); tazelikten `n_s` ve `d_f_t` (kural 15)."""

    d_r: float | None
    n_s: int
    d_f: float | None
    d_f_t: float | None    # d_f'nin dayandığı bildirimin anı
    E_selam: float


@dataclass(frozen=True, slots=True)
class VeriOlcusu:
    """Kural 14 (hariç aralıkla)."""

    n_v: int
    D: int
    G: int
    E_veri: float | None
    vazgecme_payi: float | None


@dataclass(frozen=True, slots=True)
class Tazelik:
    """Kural 15'in anları (sayılar ölçülerin içinde)."""

    ilk_t: float
    son_duyulma_t: float
    son_selam_t: float
    son_veri_t: float | None


class _Komsu:
    """Komşu j'nin kaydı (§3)."""

    __slots__ = ("ilk_t", "son_duyulma_t", "ornekler", "beklenen",
                 "son_selam_t", "a", "asim_t", "veri", "veri_no")

    def __init__(self, t: float, sira: int, a: float, katsayi: float,
                 oran: float | None, veri_sakla: int) -> None:
        self.ilk_t = t
        self.son_duyulma_t = t
        self.ornekler: list[tuple[float, int, float | None]] = [(t, 1, oran)]
        self.beklenen = sira_artir(sira)
        self.son_selam_t = t
        self.a = a
        self.asim_t = t + katsayi * a
        self.veri: deque[VeriKaydi] = deque(maxlen=veri_sakla)
        self.veri_no = 0


def _an(o: tuple) -> float:
    return o[0]


class KomsuTablosu:
    """B1. Komşu tablosu en çok 255 kayıt tutar: selamdaki adres 8 bittir ve
    düğüm kimliği 256'dan küçüktür (kabuk denetler); bir düğüm kendisinin
    komşusu olmadığı için sınır aşılamaz (§3)."""

    __slots__ = ("d", "_k", "_olaylar", "_olay_no", "sayac")

    def __init__(self, d: Degerler) -> None:
        self.d = d
        self._k: dict[int, _Komsu] = {}
        self._olaylar: list[tuple[int, str, int]] = []
        self._olay_no = 0
        # Ölçümde sayılacak tanı (§13)
        self.sayac: dict[str, int] = {
            "kayda_giris": 0, "silme": 0, "yeniden_baslama": 0,
            "geri_alinan_sifir": 0, "ileri_sarilan_sifir": 0,
            "zaman_asimi_sifir": 0}

    # ==================================================================
    # Gözlem — yalnız kabuk çağırır
    # ==================================================================
    def zaman_isle(self, t: float) -> None:
        """Kural 20: o ana kadar gelmiş zaman olayları (kural 3, 5) kendi
        anlarının sırasıyla; aynı anda önce zaman aşımı, sonra silme;
        komşular arasında küçük adres önce."""
        T_SILME = self.d.T_SILME
        while self._k:
            en = None
            for j, k in self._k.items():
                x = (k.asim_t, _ZAMAN_ASIMI, j)
                y = (k.son_duyulma_t + T_SILME, _SILME, j)
                z = x if x <= y else y
                if en is None or z < en:
                    en = z
            if en[0] > t:
                return
            if en[1] == _ZAMAN_ASIMI:
                self._zaman_asimi(en[2])
            else:
                self._sil(en[2])

    def selam_al(self, j: int, t: float, sira: int, aralik: float,
                 oran: float | None) -> None:
        """Kural 1, 2, 4, 7. `oran`: j'nin benim için bildirdiği oran; beni
        listelemiyorsa `None` ("bilinmiyor"; iletiyi B6 çözer)."""
        d = self.d
        a = max(float(aralik), d.ARALIK_EN_AZ)
        k = self._k.get(j)
        if k is None:                                   # kural 1
            self._k[j] = _Komsu(t, sira, a, d.ZAMAN_ASIMI_KATSAYI, oran,
                                d.VERI_SAKLA)
            self._olay(YENI, j)
            self.sayac["kayda_giris"] += 1
            return
        fark = sira_farki(sira, k.beklenen)             # kural 4
        o = k.ornekler
        if fark == 0:
            pass
        elif 0 < fark <= d.BOSLUK_EN_COK:               # ileri sarma
            t0, adim = k.son_selam_t, (t - k.son_selam_t) / (fark + 1)
            for i in range(1, fark + 1):
                self._ekle(o, (t0 + i * adim, 0, None))
            self.sayac["ileri_sarilan_sifir"] += fark
        elif -d.BOSLUK_EN_COK <= fark < 0:              # geri alma
            sil = min(-fark, len(o))
            del o[len(o) - sil:]
            self.sayac["geri_alinan_sifir"] += sil
        else:                                           # yeniden başlama
            o.clear()
            self.sayac["yeniden_baslama"] += 1
        self._ekle(o, (t, 1, oran))
        k.beklenen = sira_artir(sira)
        k.son_selam_t = t
        k.a = a
        k.asim_t = t + d.ZAMAN_ASIMI_KATSAYI * a
        k.son_duyulma_t = t                             # kural 2

    def veri_sonucu(self, j: int, t: float, basarili: bool, tekrar: int,
                    tur: str) -> None:
        """Kural 2 (kendi çerçeveme gelen onay varlık kanıtıdır, her türde)
        ve kural 8–9 (yalnız tür `veri`). Kayıtta olmayan komşunun sonucu
        yazılmaz."""
        k = self._k.get(j)
        if k is None:
            return
        if basarili:
            k.son_duyulma_t = t
        if tur != "veri":
            return
        k.veri_no += 1
        k.veri.append(VeriKaydi(k.veri_no, t, int(tekrar) + 1, bool(basarili)))
        self._veri_buda(k, t)

    def cerceve_duyuldu(self, j: int, t: float, tur: str) -> None:
        """Kural 2: j'den çözülen veri ve kontrol çerçevesi (bana ya da
        başkasına adresli). Onaylar okunmaz: gerçek 802.11 onayı verici adresi
        taşımaz (§2). Kayıtta olmayan göndericinin çerçevesi yok sayılır."""
        if tur not in ("veri", "kontrol"):
            return
        k = self._k.get(j)
        if k is not None:
            k.son_duyulma_t = t

    def olaylari_bosalt(self) -> None:
        """Kural 18: niyetli kancanın sonunda, olay sırasının 7. adımından
        sonra."""
        self._olaylar.clear()

    # ==================================================================
    # Okuma — öteki bileşenler
    # ==================================================================
    def komsu_kumesi(self) -> tuple[int, ...]:
        return tuple(sorted(self._k))

    def kayitli_mi(self, j: int) -> bool:
        return j in self._k

    def son_selam_t(self, j: int) -> float | None:
        k = self._k.get(j)
        return None if k is None else k.son_selam_t

    def aralik(self, j: int) -> float | None:
        """j'nin son ilan ettiği selam aralığı `a` (B4 kural 4)."""
        k = self._k.get(j)
        return None if k is None else k.a

    def ornekler(self, j: int) -> tuple:
        """Ham selam örnekleri (an, geldi, oran), zaman sırasıyla."""
        k = self._k.get(j)
        return () if k is None else tuple(k.ornekler)

    def selam_sayimi(self, j: int, bas: float, son: float) -> tuple[int, int]:
        """Anı (bas, son] içindeki ham örneklerden (gelen, kaçan); hariç
        aralık uygulanmaz (B2 kural 3)."""
        k = self._k.get(j)
        if k is None:
            return 0, 0
        o = k.ornekler
        i = bisect.bisect_right(o, bas, key=_an)
        n = bisect.bisect_right(o, son, key=_an)
        gelen = sum(x[1] for x in o[i:n])
        return gelen, (n - i) - gelen

    def veri_kayitlari(self, j: int, son_no: int = 0) -> tuple[VeriKaydi, ...]:
        """Sırası `son_no`'dan büyük veri kayıtları, zaman sırasıyla."""
        k = self._k.get(j)
        if k is None:
            return ()
        return tuple(r for r in k.veri if r.no > son_no)

    def selam_olcusu(self, j: int, t: float,
                     haric=()) -> SelamOlcusu | None:
        """Kural 10–13. Hesap en yeni örnekten geriye yapılır; gereken sayıda
        sayılan örnek bulununca durur (kural 10)."""
        k = self._k.get(j)
        if k is None:
            return None
        N = self.d.N_SELAM
        n = bir = 0
        d_f = d_f_t = None
        for an, geldi, oran in reversed(k.ornekler):
            if haric and aralikta(an, haric):
                continue
            if n < N:
                n += 1
                bir += geldi
            if d_f_t is None and oran is not None:
                d_f, d_f_t = oran, an
            if n >= N and d_f_t is not None:
                break
        d_r = bir / n if n else None
        if d_f_t is not None:                           # kural 12
            yas = (t - d_f_t) - kesisim_suresi(d_f_t, t, haric)
            if yas > self.d.DF_UNUT_S:
                d_f = None
        E = 1.0 / (d_f * d_r) if d_f and d_r else INF   # kural 13
        return SelamOlcusu(d_r, n, d_f, d_f_t, E)

    def veri_olcusu(self, j: int, t: float, haric=()) -> VeriOlcusu | None:
        """Kural 14: `VERI_PENCERE_S` içindeki, hariç olmayan en yeni
        `VERI_PENCERE` kayıt."""
        k = self._k.get(j)
        if k is None:
            return None
        alt = t - self.d.VERI_PENCERE_S
        n = D = G = 0
        for r in reversed(k.veri):
            if r.an < alt:
                break
            if haric and aralikta(r.an, haric):
                continue
            n += 1
            D += r.deneme
            G += r.onay
            if n >= self.d.VERI_PENCERE:
                break
        if n == 0:
            return VeriOlcusu(0, 0, 0, None, None)
        return VeriOlcusu(n, D, G, D / G if G else INF, (n - G) / n)

    def tazelik(self, j: int) -> Tazelik | None:
        k = self._k.get(j)
        if k is None:
            return None
        return Tazelik(k.ilk_t, k.son_duyulma_t, k.son_selam_t,
                       k.veri[-1].an if k.veri else None)

    def oran_listesi(self, t: float, haric=()) -> tuple[tuple[int, float], ...]:
        """Kural 17: `n_s` ≥ `ORNEK_EN_AZ` olan her komşunun adresi ve
        `d_r`'si, adrese göre sıralı. Hariç aralığı B3 verir (B3 kural 10)."""
        cikti = []
        for j in sorted(self._k):
            o = self.selam_olcusu(j, t, haric)
            if o.n_s >= self.d.ORNEK_EN_AZ:
                cikti.append((j, o.d_r))
        return tuple(cikti)

    def olaylar(self, son_no: int = 0) -> tuple[tuple[int, str, int], ...]:
        """Kural 18'in olayları (no, tür, komşu), oluşma sırasıyla. Okuyan,
        işlediği son numarayı tutar; böylece her olayı bir kez işler."""
        return tuple(e for e in self._olaylar if e[0] > son_no)

    def yeni_komsular(self) -> tuple[int, ...]:
        return tuple(j for _, tur, j in self._olaylar if tur == YENI)

    def silinen_komsular(self) -> tuple[int, ...]:
        return tuple(j for _, tur, j in self._olaylar if tur == SILINEN)

    def son_tarih(self) -> float:
        """Kural 19: bekleyen en erken zaman olayının anı (yoksa ∞)."""
        T = self.d.T_SILME
        return min((min(k.asim_t, k.son_duyulma_t + T)
                    for k in self._k.values()), default=INF)

    # ==================================================================
    # İç işler
    # ==================================================================
    def _ekle(self, o: list, ornek: tuple) -> None:
        """Zaman sırasına ekler; `SELAM_SAKLA`'yı aşan en eski atılır
        (kural 6)."""
        if not o or o[-1][0] <= ornek[0]:
            o.append(ornek)
        else:
            bisect.insort_right(o, ornek, key=_an)
        if len(o) > self.d.SELAM_SAKLA:
            del o[0]

    def _zaman_asimi(self, j: int) -> None:
        """Kural 5: (asim_t, 0) eklenir, `beklenen` bir ilerler, bir sonraki
        zaman aşımı `a` sonra."""
        k = self._k[j]
        self._ekle(k.ornekler, (k.asim_t, 0, None))
        k.beklenen = sira_artir(k.beklenen)
        k.asim_t += k.a
        self.sayac["zaman_asimi_sifir"] += 1

    def _sil(self, j: int) -> None:
        """Kural 3: `T_SILME` boyunca j'den hiç çerçeve duyulmadı."""
        del self._k[j]
        self._olay(SILINEN, j)
        self.sayac["silme"] += 1

    def _veri_buda(self, k: _Komsu, t: float) -> None:
        """Kural 9: `VERI_PENCERE_S`'den eski kayıt atılır (sayı sınırını
        `deque` uygular)."""
        alt = t - self.d.VERI_PENCERE_S
        while k.veri and k.veri[0].an < alt:
            k.veri.popleft()

    def _olay(self, tur: str, j: int) -> None:
        self._olay_no += 1
        self._olaylar.append((self._olay_no, tur, j))
