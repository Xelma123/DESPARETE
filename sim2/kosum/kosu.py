"""Koşu: olay döngüsü ve çekişme.

Olaylar: dogum, beacon, geri_cekilme_bitti, difs_bitti, iletim_bitti,
cerceve_geldi, cerceve_bitti, onay_penceresi.

Yayılım gecikmesi `yayilim_gecikmesi` anahtarıyla modellenir (K-175; referans
dünyada açık): alım ve taşıyıcı dinleme varış anına göre yapılır.

Dosyaların görevleri:

    kosu.py      olayı al, durumu ilerlet, çekişmeyi sür
    gonderim.py  çerçeveyi havaya ver, yeniden dene, vazgeç
    teslim.py    paketi el değiştir, onayla, deftere yaz

`OlayKuyrugu` iptal desteklemez. Her zamanlanmış geri çekilme bitişi bir sürüm
taşır; düğümün güncel sürümünden eskiyse yok sayılır.

Bir iletim başladığında onu duyan ve geri sayan düğümler dondurulur. Donan
düğüm, meşguliyetin biteceği an hesaplanarak (`Dugum.mesgul_bitisi_s`) DIFS
sonrasına uyandırılır; düzenli yoklama yapılmaz.

Beacon, düğüm gönderiyorsa ya da kanal meşgulse atlanır; `beacon_gonderilen`
yalnız gönderilenleri sayar.
"""

from __future__ import annotations

from sim2.kanal.girisim import Iletim
from sim2.kosum import alim, kayip, kontrol
from sim2.kosum.dugum import Dugum
from sim2.kosum.gonderim import (beacon_gonder, iletime_basla,
                                 rota_adres_bayti, vazgec,
                                 veri_cercevesi_kur)
from sim2.kosum.kurulum import Kurulum
from sim2.olcum.kopma import fiziksel_kopma_say

__all__ = ["Kosu"]


class Kosu:
    """Tek bir koşu. `kostur()` bir kez çağrılır, sonra sonuç okunur."""

    __slots__ = ("kur", "dugumler", "olaylar", "_temizleme_s",
                 "_cerceve_onbellegi", "veri_cercevesi", "veri_baslik_bayt",
                 "veri_baslik_sure_s", "kopya_no", "rota_adres_bayt")

    def __init__(self, kur: Kurulum, protokol_fabrikasi) -> None:
        self.kur = kur
        self.olaylar = kur.olaylar
        self.dugumler = tuple(Dugum(i, kur, protokol_fabrikasi(i))
                              for i in range(kur.dugum_sayisi))
        # Protokolün veri başlığı (K-151, `gonderim.py`).
        (self.veri_cercevesi, self.veri_baslik_bayt,
         self.veri_baslik_sure_s) = veri_cercevesi_kur(kur, self.dugumler)
        # Kaynak rotasında adres başına bayt (K-232); rotasız protokolde 0.
        self.rota_adres_bayt = rota_adres_bayti(self.dugumler)
        # Havadaki iletim defterini budama gecikmesi. Sürmekte olan bir alımın
        # girişim penceresi en çok bir veri çerçevesi geriye bakar.
        self._temizleme_s = 2.0 * self.veri_cercevesi.sure_s
        # Yük boyutuna göre beacon çerçevesi önbelleği.
        self._cerceve_onbellegi: dict = {}
        # Paket kimliği → verilen son kopya numarası; eşler ağ genelinde tekil
        # numaralanır (D-23, K-231).
        self.kopya_no: dict[int, int] = {}

    def kostur(self) -> None:
        k = self.kur.konfig
        for dogum in self.kur.trafik.cizelge:
            self.olaylar.ekle(dogum.t_s, self._dogum, dogum)
        # Beacon protokol başına kapatılabilir. Fazlar yine kurulumda çekilir,
        # öteki kollar etkilenmez.
        for n, faz in enumerate(self.kur.beacon_fazlari):
            if self.dugumler[n].kontrol.kosum_beaconi:
                self.olaylar.ekle(faz, self._beacon, n)
        kontrol.zamanlayicilari_kur(self)
        for n, an in enumerate(self.kur.olum_anlari):       # K-180
            if an is not None:
                self.olaylar.ekle(an, kayip.dugum_oldur, self, n)
        self.olaylar.ekle(k.olcum_penceresi[0], self.kur.sayaclar.pencere_baslat)
        self.olaylar.ekle(k.olcum_penceresi[1], self.kur.sayaclar.pencere_bitir)
        self.olaylar.kostur(k.kosu_bitis_s)
        self.kur.sayaclar.artir("islenen_olay", self.olaylar.islenen_olay)
        self._fiziksel_kopmalari_say()

    def _fiziksel_kopmalari_say(self) -> None:
        """Fiziksel kopmaları koşu sonunda, ölçüm penceresi için sayar.

        Tanımı ve ızgarası `olcum/kopma.py` başlığındadır.
        `algilama_duyarliligi`nin paydasıdır. Sayaçlar pencere kapanınca
        donduğu için `pencere_icinde_olculdu` ile yazılır; ham değer ile
        pencere ikizi eşittir.
        """
        k = self.kur.konfig
        bas_s, bitis_s = k.olcum_penceresi
        sonuc = fiziksel_kopma_say(
            yayilim=self.kur.kanal.yayilim, topoloji=self.kur.topoloji,
            dugum_sayisi=self.kur.dugum_sayisi,
            sinr_esigi_db=k.sinr_esigi_db, bas_s=bas_s, bitis_s=bitis_s)
        self.kur.sayaclar.pencere_icinde_olculdu("kopma_fiziksel",
                                                 sonuc["kopma"])
        self.kur.rota_defteri.fiziksel_kopma(sonuc["kopma"])

    # --- olaylar ---
    def _dogum(self, dogum) -> None:
        if self.dugumler[self.kur.trafik.akis(dogum.akis_kimligi).kaynak].olu:
            return self.kur.paket_defteri.uretilmedi(dogum.t_s)  # ölü düğüm
        paket = self.kur.trafik.paket_kur(dogum, self.kur.paket_sayaci)
        d = self.dugumler[paket.kaynak]
        if d.kuyruga_al(paket, uretim=True):
            self.cekismeye_basla(d)

    def _beacon(self, n: int) -> None:
        t, d = self.olaylar.simdi, self.dugumler[n]
        if d.olu:
            return                              # telsiz kapalı
        d.komsu_temizle(t)
        if not (d.alici.gonderiyor or d.kanal_mesgul_mu(t)):
            beacon_gonder(self, d, t)          # çerçeve ve bedel: gonderim.py
        sonraki = t + self.kur.konfig.beacon_araligi_s
        if sonraki <= self.kur.konfig.kosu_bitis_s:
            self.olaylar.ekle(sonraki, self._beacon, n)

    def _geri_cekilme_bitti(self, n: int, surum: int) -> None:
        d = self.dugumler[n]
        if surum != d.surum or d.dcf.durum != "geri_cekilme":
            return
        t = self.olaylar.simdi
        d.bekleyen_slotlari_dus(t)
        # Aynı slotta başlayan iletim gönderimi ertelemez; DCF'nin çarpışması
        # böyle oluşur (bkz. `Dugum.kanal_mesgul_mu`).
        if d.kanal_mesgul_mu(t, ayni_an_haric=True) or d.dcf.geri_sayim > 0:
            self.geri_cekilmeyi_zamanla(d)
            return
        (kontrol.iletime_basla if kontrol.sirada_mi(d) else iletime_basla)(self, d)
        kontrol.gelenleri_uygula(self, d)

    def _difs_bitti(self, n: int, surum: int) -> None:
        d = self.dugumler[n]
        if surum == d.surum and d.dcf.durum == "geri_cekilme":
            self.geri_cekilmeyi_zamanla(d)

    def _iletim_bitti(self, n: int, iletim: Iletim, yuk) -> None:
        t, d = self.olaylar.simdi, self.dugumler[n]
        d.mesgul_guncelle(t)                     # durum değişmeden önce
        d.alici.gonderim_bitti(t)
        if yuk[0] == "veri":
            z = self.kur.zamanlar
            # En uzak bağın gidiş-dönüşü eklenir (K-175).
            self.olaylar.ekle(t + z.sifs_s + z.onay_s + z.slot_s
                              + 2.0 * self.kur.maks_gecikme_s,
                              self._onay_penceresi, n, d.surum)
        elif yuk[0] == "kontrol":
            kontrol.iletim_bitti(self, d, yuk)
        self.kur.kanal.ortam.bitenleri_at(t - self._temizleme_s)

    # Alım olayları `kosum/alim.py`dedir.
    def _cerceve_geldi(self, n: int, iletim: Iletim, yuk) -> None:
        alim.cerceve_geldi(self, n, iletim, yuk)

    def _cerceve_bitti(self, n: int, iletim: Iletim, yuk) -> None:
        alim.cerceve_bitti(self, n, iletim, yuk)

    def _onay_penceresi(self, n: int, surum: int) -> None:
        d = self.dugumler[n]
        if surum == d.surum and d.kontrol.onay_bekleniyor:
            return kontrol.onay_zaman_asimi(self, d)
        if surum != d.surum or not d.onay_bekleniyor:
            return
        d.onay_bekle(False)
        d.iletim_sonucu("zaman_asimi")
        # `devredildi` doğruysa alıcı çerçeveyi çözmüştür ve kaybolan onaydır;
        # yanlışsa veri ulaşmamıştır. Gönderen ikisini ayırt edemez, ölçüm
        # eder.
        self.kur.sayaclar.artir("mac_onaysiz_onay" if d.devredildi
                                else "mac_onaysiz_veri")
        deneme = d.dcf.deneme           # sayaç sıfırlanmadan önce okunur
        if d.dcf.onay_gelmedi():
            # Hedef uçuştan indirilmeden önce okunur.
            hedef = d.ucus_hedefi
            vazgec(self, d)
            kontrol.iletim_sonucu(self, d, hedef, False, deneme, "veri")
            kontrol.iletim_basarisiz(self, d, hedef, "veri")
        else:
            self.geri_cekilmeyi_zamanla(d)

    # --- çekişme ---
    def cekismeye_basla(self, d: Dugum) -> None:
        """Kuyrukta iş var ve düğüm boşta: çekişmeye girer. Uçuşta paket varken
        çağrılırsa bir şey yapmaz."""
        if (d.olu or d.dcf.durum != "bos" or d.ucustaki is not None
                or (d.kuyruk.bos_mu and d.kontrol.bos_mu)):
            return
        d.dcf.cerceve_hazir()
        self.geri_cekilmeyi_zamanla(d)

    def geri_cekilmeyi_zamanla(self, d: Dugum) -> None:
        """Sayacı işletir ya da dondurur. Her çağrı sürümü artırır."""
        t = self.olaylar.simdi
        surum = d.yeni_surum()
        if d.kanal_mesgul_mu(t):
            self.olaylar.ekle(d.mesgul_bitisi_s(t) + self.kur.zamanlar.difs_s,
                              self._difs_bitti, d.kimlik, surum)
            return
        bitis = d.bitis_ani_s(t)
        d.bekleme_baslat(t, bitis)
        self.olaylar.ekle(bitis, self._geri_cekilme_bitti, d.kimlik, surum)

    def dondur(self, d: Dugum, t_s: float) -> None:
        """Duyulan bir iletim başladı, sayaç donar (802.11).

        Geri çekilmesi bu ana kadar bitmiş düğüm dondurulmaz
        (`Dugum.taahhutlu_mu`).
        """
        if d.dcf.durum == "geri_cekilme" and not d.taahhutlu_mu(t_s):
            d.bekleyen_slotlari_dus(t_s)
            self.geri_cekilmeyi_zamanla(d)
