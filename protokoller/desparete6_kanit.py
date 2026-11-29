"""
DESPARETE 6 · B2 · karıştırma kanıtı (`v2/bilesen/B2-KARISTIRMA-KANITI.md`;
kural numaraları kâğıdındır). Kuralların ve eşiklerin kaynağı teşhis
ölçümüdür (`arsiv/teshis/faz5_3_b2_isaretler_2026-11-24/`).

B2 iki soruyu cevaplar: ben karıştırılıyor muyum (kendi durumum: yok ·
girişim · kanal kilidi) ve hangi komşumla bağım karıştırılıyor (komşunun
selamındaki bit ve ona gönderdiğim verinin sonucu). Karar vermez: bağın
durumu B3'ün, yol B4'ündür (`18` §1.4 sözleşme 3).

🔒 Yalnız B1'i okur (sözleşme 1): komşu kümesi ve olayları, ham selam
örnekleri, `son_selam_t`, veri kayıtları. Gözlemden yalnız `mesgul_sure_s` ve
`alinan_cerceve` sayaçlarını ve selamın bitini alır (kabuk verir).

🔒 Bütünü karıştırma katmanıdır: `karistirma_katmani` kapalıyken hiçbir kural
çalışmaz; durum hep "yok", bit hep 0, aralık ve kanıt yok (§10).
"""

from __future__ import annotations

from collections import deque

from protokoller.desparete6_bicim import INF, Bayraklar, Degerler, aralikta
from protokoller.desparete6_komsu import SILINEN, KomsuTablosu

__all__ = ["YOK", "GIRISIM", "KILIT", "Isaretler", "KaristirmaKaniti"]

YOK, GIRISIM, KILIT = "yok", "girisim", "kanal_kilidi"


class Isaretler:
    """Kural 2 ve 4–6'nın saf makinesi: bir saniyenin `m`, `c`, `s`'sinden
    iki işaret ve iki alt durum. Zamanı ve simülatörü bilmez. Ölçülen kuralla
    eşdeğerliği §13 madde 17'de sınanır (teşhisin `isaret.py`'si: `g_isareti`
    ve `durum`)."""

    __slots__ = ("d", "_gecmis", "ardisik_var", "ardisik_yok", "girisim",
                 "kilit")

    def __init__(self, d: Degerler) -> None:
        self.d = d
        self._gecmis: deque[float] = deque(maxlen=d.CBAR_SANIYE)
        self.ardisik_var = 0          # ardışık girişim işaretli saniye
        self.ardisik_yok = 0          # ardışık girişim işareti olmayan saniye
        self.girisim = False          # girişim alt durumu
        self.kilit = False            # kanal kilidi alt durumu

    def cbar(self) -> float | None:
        """Kural 4: son `CBAR_SANIYE` işaretsiz saniyenin `c` ortalaması."""
        return sum(self._gecmis) / len(self._gecmis) if self._gecmis else None

    def adim(self, m: float, c: float,
             s: float | None) -> tuple[bool, bool, float | None]:
        """Bir saniye sonu: (kanal kilidi işareti, girişim işareti, o
        saniyenin işaretinden önce okunan c̄)."""
        d = self.d
        cbar = self.cbar()                                  # kural 4
        kilit_is = m >= d.ED_ESIK                           # kural 2
        gir_is = (cbar is not None and s is not None        # kural 5
                  and c < d.G_ALFA * cbar and s >= d.G_BETA)
        if not gir_is and m < d.CBAR_ED_ESIK:               # işaretsiz saniye
            self._gecmis.append(c)
        if gir_is:                                          # kural 6
            self.ardisik_var += 1
            self.ardisik_yok = 0
        else:
            self.ardisik_yok += 1
            self.ardisik_var = 0
        if not self.girisim and self.ardisik_var >= d.G_GIRIS:
            self.girisim = True
        elif self.girisim and self.ardisik_yok >= d.G_CIKIS:
            self.girisim = False
        self.kilit = kilit_is
        return kilit_is, gir_is, cbar


class _KomsuKaniti:
    """Komşu j başına (§3)."""

    __slots__ = ("kb", "kb_t", "bildirim", "sayim", "son_no", "olaylar")

    def __init__(self, sakla: int) -> None:
        self.kb: int | None = None            # henüz selamı yok
        self.kb_t: float | None = None
        self.bildirim: deque[list[float]] = deque(maxlen=sakla)
        self.sayim = 0                        # ardışık tam denemeli kayıt
        self.son_no = 0                       # işlenen son veri kaydı
        self.olaylar: deque[float] = deque(maxlen=sakla)


class KaristirmaKaniti:
    """B2."""

    __slots__ = ("d", "b", "isaret", "_onceki", "durum", "durum_t",
                 "_araliklar", "_kosu_bas", "_son_isaretli", "_komsu",
                 "_son_olay_no", "bit", "bit_degisti", "son", "sayac")

    def __init__(self, d: Degerler, b: Bayraklar) -> None:
        self.d = d
        self.b = b
        self.isaret = Isaretler(d)
        self._onceki: tuple[float, float, float] | None = None
        self.durum = YOK
        self.durum_t: float | None = None
        self._araliklar: deque[list[float]] = deque(maxlen=d.KANIT_SAKLA)
        self._kosu_bas: float | None = None
        self._son_isaretli: float | None = None
        self._komsu: dict[int, _KomsuKaniti] = {}
        self._son_olay_no = 0
        self.bit = False
        self.bit_degisti = False
        # Son işaretler (kural 17): yalnız tanı, hiçbir kararın girdisi değil.
        self.son: tuple | None = None
        self.sayac: dict[str, int] = {
            "kilit_giris": 0, "girisim_giris": 0, "aralik": 0,
            "bit_degisim": 0, "bildirim_araligi": 0, "gonderici_olayi": 0,
            "atlanan_saniye": 0}

    # ==================================================================
    # Kancalar (kabuk çağırır; sıra kural 18)
    # ==================================================================
    def kanca_basi(self) -> None:
        """"Bit değişti" olayı bir sonraki kancanın başında boşalır (§3)."""
        self.bit_degisti = False

    def saniye(self, t: float, mesgul_sure_s: float | None,
               alinan_cerceve: int, b1: KomsuTablosu) -> None:
        """Kural 1 ve 3; sonra kural 4–9 (`saniye_adimi`)."""
        if not self.b.katman_etkin:
            return
        self._b1_olaylari(b1)
        if self._onceki is None or mesgul_sure_s is None:
            self._onceki = (mesgul_sure_s, alinan_cerceve, t)
            return                                      # ilk saniye: yalnız okunur
        m0, a0, t0 = self._onceki
        self._onceki = (mesgul_sure_s, alinan_cerceve, t)
        if m0 is None or mesgul_sure_s < m0 or alinan_cerceve < a0 \
                or t <= t0:
            self.sayac["atlanan_saniye"] += 1           # sayaç azaldı: atla
            return
        dt = t - t0
        m = min(max((mesgul_sure_s - m0) / dt, 0.0), 1.0)
        c = (alinan_cerceve - a0) / dt
        self.saniye_adimi(t0, t, m, c, self.selam_kaybi(t, b1))

    def saniye_adimi(self, t0: float, t: float, m: float, c: float,
                     s: float | None) -> None:
        """Kural 4–9: (t0, t] saniyesinin işaretleri, alt durumlar, kendi
        durumum, aralıklar ve bit."""
        if not self.b.katman_etkin:
            return
        kilit_once, gir_once = self.isaret.kilit, self.isaret.girisim
        kilit_is, gir_is, cbar = self.isaret.adim(m, c, s)
        self.son = (m, c, cbar, s, kilit_is, gir_is)
        # Girişim işaretli ardışık saniyelerin ilkinin başı (kural 8).
        if gir_is:
            if self._kosu_bas is None:
                self._kosu_bas = t0
        else:
            self._kosu_bas = None
        kilit, girisim = self.isaret.kilit, self.isaret.girisim
        yeni = KILIT if kilit else (GIRISIM if girisim else YOK)   # kural 7
        if kilit and not kilit_once:
            self.sayac["kilit_giris"] += 1
        if girisim and not gir_once:
            self.sayac["girisim_giris"] += 1
        # Son işaretli saniye: etkin bir alt durumu taşıyan işaret.
        if kilit_is or (gir_is and girisim):
            self._son_isaretli = t
        if self.durum == YOK and yeni != YOK:               # kural 8
            adaylar = []
            if kilit and not kilit_once:
                adaylar.append(t0)                      # girişten 1 s geri
            if girisim and not gir_once:
                adaylar.append(self._kosu_bas if self._kosu_bas is not None
                               else t0)                 # `G_GIRIS` s geri
            self._aralik_ac(min(adaylar))
        elif self.durum != YOK and yeni == YOK:
            self._araliklar[-1][1] = self._son_isaretli
        if yeni != self.durum:
            self.durum = yeni
            self.durum_t = t
        bit = self.b.bit_etkin and self.durum != YOK        # kural 9
        if bit != self.bit:
            self.bit = bit
            self.bit_degisti = True
            self.sayac["bit_degisim"] += 1

    def selam_al(self, j: int, t: float, bit: bool, b1: KomsuTablosu) -> None:
        """Kural 10: j'nin selamı geldi (B1 selamı işledikten sonra)."""
        if not self.b.katman_etkin:
            return
        self._b1_olaylari(b1)
        k = self._komsu_al(j)
        if not self.b.bit_etkin:
            return                                      # bit okunmaz, kb 0 kalır
        if bit and k.kb != 1:
            k.bildirim.append([t, INF])
            self.sayac["bildirim_araligi"] += 1
        elif not bit and k.kb == 1 and k.bildirim:
            k.bildirim[-1][1] = t
        k.kb = 1 if bit else 0
        k.kb_t = t

    def kayitlari_isle(self, b1: KomsuTablosu) -> None:
        """Kural 12: yeni veri kayıtları, zaman sırasıyla ve her biri bir kez;
        B1'in silinen komşu olayıyla budama (her niyetli kancada)."""
        if not self.b.katman_etkin:
            return
        self._b1_olaylari(b1)
        if not self.b.gonderici_etkin:
            return
        d = self.d
        for j in b1.komsu_kumesi():
            k = self._komsu_al(j)
            for r in b1.veri_kayitlari(j, k.son_no):
                k.son_no = r.no
                if aralikta(r.an, self._araliklar):
                    k.sayim = 0
                    continue
                k.sayim = k.sayim + 1 if r.deneme >= d.GK_DENEME else 0
                if k.sayim == d.GK_ARDISIK:
                    k.olaylar.append(r.an)
                    self.sayac["gonderici_olayi"] += 1

    # ==================================================================
    # Çıktılar (kural 14–17)
    # ==================================================================
    def selam_kaybi(self, t: float, b1: KomsuTablosu) -> float | None:
        """Kural 3: tanıdık komşuların (şimdi − `KAYIP_PENCERE_S`, şimdi]
        içindeki ham örneklerinde sıfırların payı."""
        d = self.d
        alt = t - d.TANIDIK_S
        gelen = kacan = 0
        for j in b1.komsu_kumesi():
            ss = b1.son_selam_t(j)
            if ss is None or ss < alt:
                continue
            g, k = b1.selam_sayimi(j, t - d.KAYIP_PENCERE_S, t)
            gelen += g
            kacan += k
        toplam = gelen + kacan
        return kacan / toplam if toplam else None

    def kendi_araliklar(self) -> tuple[tuple[float, float], ...]:
        """Kural 8 ve 14; sürmekteki aralığın bitişi ∞."""
        return tuple((b, s) for b, s in self._araliklar)

    def bildirim(self, j: int) -> tuple[int, float | None]:
        """Kural 15: (`kb`, `kb_t`)."""
        k = self._komsu.get(j)
        if k is None or k.kb is None:
            return 0, None
        return k.kb, k.kb_t

    def bildirim_araliklari(self, j: int) -> tuple[tuple[float, float], ...]:
        k = self._komsu.get(j)
        return () if k is None else tuple((b, s) for b, s in k.bildirim)

    def gonderici_olayi(self, j: int) -> tuple[float | None, int]:
        """Kural 13 ve 15: (en yeni geçerli gönderici olayının anı, geçerli
        olayların sayısı). Anı kendi aralıklarımdan birine düşen olay
        "kendimle açıklandı" sayılır ve çıktıda yer almaz."""
        k = self._komsu.get(j)
        if k is None:
            return None, 0
        gecerli = [e for e in k.olaylar if not aralikta(e, self._araliklar)]
        return (gecerli[-1] if gecerli else None), len(gecerli)

    def aciklanan_olay_sayisi(self) -> int:
        """Tanı (§13): kendi aralığımla açıklanan gönderici olayları."""
        return sum(1 for k in self._komsu.values() for e in k.olaylar
                   if aralikta(e, self._araliklar))

    # ==================================================================
    # İç işler
    # ==================================================================
    def _aralik_ac(self, bas: float) -> None:
        """Kural 8: önceki aralıkla çakışan ya da bitişik aralık onunla
        birleşir. Kural 12'nin son maddesi: aralık açılınca (geriye dönük
        açılan dâhil) göndericinin bütün sayımları sıfırlanır."""
        if self._araliklar and bas <= self._araliklar[-1][1]:
            self._araliklar[-1][1] = INF
        else:
            self._araliklar.append([bas, INF])
            self.sayac["aralik"] += 1
        for k in self._komsu.values():
            k.sayim = 0

    def _komsu_al(self, j: int) -> _KomsuKaniti:
        k = self._komsu.get(j)
        if k is None:
            k = self._komsu[j] = _KomsuKaniti(self.d.KANIT_SAKLA)
        return k

    def _b1_olaylari(self, b1: KomsuTablosu) -> None:
        """B1'in olaylarını oluşma sırasıyla bir kez işler: silinen komşunun
        bütün kayıtları gider (kural 11); yeniden gelen komşunun kaydı ilk
        okumada boş açılır."""
        for no, tur, j in b1.olaylar(self._son_olay_no):
            self._son_olay_no = no
            if tur == SILINEN:
                self._komsu.pop(j, None)
