"""Düğüm: bir İHA'nın koşu sırasındaki davranışı.

Her paket hareketi korunum defterine yazılır. Denklem defterin kendi
tutarlılığını, mutabakat defterin gerçek paket sayılarıyla uyumunu denetler.

Geri çekilme olay güdümlüdür. Slot slot olay üretmek 350 s / 20 µs = 17,5
milyon olay/düğüm ederdi. Sayaç yalnız kanalın boş kaldığı aralıklarda topluca
azalır:

    kanal meşgul oldu  : geçen boş slotları düş, bekleyen bitişi geçersizle
    kanal boşaldı      : DIFS sonra yeniden başlat, yeni bitiş zamanla

Sonuç slot slot işlemekle aynıdır (`Dcf.slot_gecti(adet)` testi).

`OlayKuyrugu` iptal desteklemez. Zamanlanan her geri çekilme bitişi bir sürüm
numarası taşır; ateşlendiğinde düğümün güncel sürümünden eskiyse yok sayılır.
"""

from __future__ import annotations

import math

from collections import deque
from dataclasses import replace

from sim2.ag.paket import Paket
from sim2.cekirdek.degismezler import dogrula
from sim2.cekirdek.saat import YerelZaman
from sim2.gozlem.karar import Karar
from sim2.gozlem.pencere import Gozlem, KomsuKaydi, PaketGorunumu
from sim2.gozlem.teshis import teshis_dogrula
from sim2.gozlem.yuk import yuk_bayt, yuku_dondur
from sim2.cekirdek.rng import normal_cekimi
from sim2.kanal.girisim import Iletim
from sim2.kanal.yayilim import ISIK_HIZI, dbm_to_w
from sim2.kosum.kontrol_durum import KontrolDurumu
from sim2.kosum.kurulum import Kurulum
from sim2.mac.alici import AliciZinciri
from sim2.mac.dcf import Dcf
from sim2.mac.hiz import Arf
from sim2.yapilandirma.konfig import HIZLAR_BPS

__all__ = ["Dugum", "gecen_slot_sayisi"]


def gecen_slot_sayisi(bos_s: float, slot_s: float, t_s: float) -> int:
    """Boş geçen süreye sığan tam slot sayısı, kayan nokta payıyla (K-274).

    Bekleyişin bitiş anı `t0 + n · slot` saatin çözünürlüğüne (ULP) yuvarlanır;
    hata en çok ULP/2'dir. Pay `max(1e-9, 0,6 · ULP(t) / slot)` bu hatayı %20
    payla kapsar. Sabit `1e-9` pay 256 s'den sonra yetmiyor, 512 s'den sonra
    ağı durduruyordu (`arsiv/teshis/faz6_pencere_2026-12-09/sonuc.md` §4). 20
    µs'lik slotta 256 s'nin altında sonuç sabit payla aynıdır
    (`tests2/test_slot_sayimi.py`).
    """
    pay = max(1e-9, 0.6 * math.ulp(t_s) / slot_s)
    return int(math.floor(bos_s / slot_s + pay))


class Dugum:
    """Kuyruk, DCF, alıcı zinciri, komşu tablosu ve protokol kancaları."""

    __slots__ = ("kimlik", "kur", "protokol", "kuyruk", "dcf", "alici",
                 "_komsular", "_gonderilen_bayt", "_alinan_bayt",
                 "_son_sonuc", "_son_hedef", "_surum", "_bekleme_bas_s",
                 "_bitis_ani_s",
                 "_ucustaki", "_ucus_hedefi", "_ucus_no", "_onay_bekleniyor",
                 "_devredildi", "_son_ucus", "kontrol",
                 "bekleyenler", "_tampon_son_tarih", "sonuc_kancasi",
                 "duyma_kancasi", "guc_kipi", "_ed_esigi_w",
                 "hiz_denetcisi", "_alinan_cerceve", "_phy_hata",
                 "_doluluk", "_mesgul_toplam_s", "_mesgul_son_s",
                 "_gps_dilim", "_gps_hata", "olu", "olum_s",
                 "_gonderim_s", "son_gonderim_bitis_s", "_kopya_sonraki")

    def __init__(self, kimlik: int, kur: Kurulum, protokol) -> None:
        self.kimlik = kimlik
        self.kur = kur
        self.protokol = protokol
        self.kuyruk = kur.kuyruklar[kimlik]
        self.dcf = Dcf(kimlik, kur.konfig, kur.akislar)
        self.alici = AliciZinciri(kimlik, kur.konfig, kur.kanal)
        self._komsular: dict[int, KomsuKaydi] = {}
        self._gonderilen_bayt = 0
        self._alinan_bayt = 0
        self._son_sonuc: str | None = None
        self._son_hedef: int | None = None
        self._surum = 0
        self._bekleme_bas_s: float | None = None
        # Planlanan geri çekilme bitişi (`taahhutlu_mu`).
        self._bitis_ani_s: float | None = None
        # Kuyruktan alınmış ama henüz teslim edilmemiş ya da düşmemiş paket;
        # korunum defterindeki `ucusta` terimi.
        self._ucustaki: Paket | None = None
        self._ucus_hedefi: int | None = None
        # Uçuş numarası: düğüm başına monoton artar, her atlamada yenilenir.
        # Yeniden denemeler aynı numarayı taşır; döngüde aynı komşuya ikinci
        # kez gelen paket yeni numara alır. Alıcı tekrar bastırmak için komşu
        # başına tek sayı hatırlar.
        self._ucus_no = 0
        self._onay_bekleniyor = False
        # Veri alındı ama onay kayboldu: alıcı paketi almıştır, gönderen bilmez
        # ve yeniden gönderir. `_devredildi` paketin defterde artık uçuşta
        # olmadığını gösterir; gönderen vazgeçse bile paket düşmüş sayılmaz.
        self._devredildi = False
        # Komşu başına en son görülen uçuş numarası. Aynı numara yeniden
        # denemedir ve bastırılır, daha büyük numara yeni bir atlamadır.
        self._son_ucus: dict[int, int] = {}
        # Kontrol düzlemi (K-112). Protokol kontrol kancalarını taşımıyorsa
        # `etkin=False`tur ve bu nesne bir şey yapmaz.
        self.kontrol = KontrolDurumu(protokol, kur.konfig.kuyruk_kapasitesi,
                                     kur.sayaclar)
        # Her unicast sonucunu isteyen protokol (K-151); kurulumda bir kez
        # okunur.
        self.sonuc_kancasi = callable(getattr(protokol, "iletim_sonucu", None))
        # Çözülen her çerçeveyi isteyen protokol (`v2/15` B1).
        self.duyma_kancasi = callable(
            getattr(protokol, "cerceve_duyuldu", None))
        # Taşıyıcı dinleme kipi (K-174).
        self.guc_kipi = kur.konfig.tasiyici_dinleme == "guc"
        self._ed_esigi_w = dbm_to_w(kur.konfig.ed_esigi_dbm)
        # Komşu başına ARF (K-177); hız uyarlaması kapalıysa yok.
        k = kur.konfig
        self.hiz_denetcisi = (Arf(HIZLAR_BPS, k.arf_basari_esigi,
                                  k.arf_zamanlayici_esigi)
                              if k.hiz_uyarlamasi else None)
        # Telsiz sayaçları, kanal doluluğu (yalnız `kanal_dolulugu_ister` diyen
        # protokole) ve GPS/INS hatasının dilim önbelleği (K-179).
        self._alinan_cerceve = 0
        self._phy_hata = 0
        self._doluluk = bool(getattr(protokol, "kanal_dolulugu_ister", False))
        self._mesgul_toplam_s = 0.0
        self._mesgul_son_s = 0.0
        self._gps_dilim = -1
        self._gps_hata = (0.0,) * 6
        # Düğüm kaybı ve enerji muhasebesi (K-180).
        self.olu = False
        self.olum_s: float | None = None
        self._gonderim_s = 0.0
        self.son_gonderim_bitis_s = -math.inf
        # Rota bekleme tamponu, `Karar.beklet` (K-131). Buradaki paketler
        # defterde hâlâ "kuyrukta" sayılır: arayüz kuyruğu ile tampon arasında
        # yer değiştirmek bir durum geçişi değildir.
        self.bekleyenler: deque[Paket] = deque()
        # Paket kimliği → tampon son tarihi. İlk girişte kurulur, yeniden
        # girişte tazelenmez; yoksa sık sorulan paket süre sınırına hiç
        # ulaşmazdı.
        self._tampon_son_tarih: dict[int, float] = {}
        # Kuyruktaki eşin (kimlik, kopya) → önceden verilmiş sonraki atlaması
        # (D-23, K-231).
        self._kopya_sonraki: dict[tuple[int, int], int] = {}

    # --- gözlem: protokolün gördüğü yüzey ---
    def gozlem(self, t_s: float, paket: Paket | None) -> Gozlem:
        saat = self.kur.saatler.yerel(self.kimlik, t_s)
        gorunum = None if paket is None else self.paket_gorunumu(paket)
        return Gozlem(
            dugum=self.kimlik, saat_s=saat,
            olculen_gurultu_w=self.kur.kanal.girisim.girisim_w(
                self.kimlik, t_s, haric=-1) + self.kur.kanal.yayilim.gurultu_w,
            kanal_mesgul_mu=self.kanal_mesgul_mu(t_s),
            kuyruk_uzunlugu=len(self.kuyruk),
            kuyruk_kapasitesi=self.kuyruk.kapasite,
            son_iletim_sonucu=self._son_sonuc,
            son_iletim_hedefi=self._son_hedef,
            gonderilen_bayt=self._gonderilen_bayt,
            alinan_bayt=self._alinan_bayt,
            komsular=tuple(self._komsular.values()),
            paket=gorunum,
            **self._b3_alanlari(t_s))

    # --- kendi konumu, hızı ve telsiz sayaçları (K-179) ---
    def _b3_alanlari(self, t_s: float) -> dict:
        konum, hiz = self._gps(t_s)
        mesgul = None
        if self._doluluk:
            self.mesgul_guncelle(t_s)
            mesgul = self._mesgul_toplam_s
        return dict(kendi_konum=konum, kendi_hiz=hiz, mesgul_sure_s=mesgul,
                    phy_hata=self._phy_hata,
                    alinan_cerceve=self._alinan_cerceve)

    def _gps(self, t_s: float) -> tuple[tuple, tuple]:
        """Kendi GPS/INS'i: gerçek konum ve hız artı hata.

        Hata `gps_tazeleme_s` dilimi boyunca sabittir ve hash'ten çekilir
        (`kanal_karar`, `gps` anahtarı). Yatay σ = CEP / √(2·ln 2) (dairesel
        Gauss).
        """
        k = self.kur.konfig
        dilim = int(t_s / k.gps_tazeleme_s)
        if dilim != self._gps_dilim:
            sy = k.gps_yatay_cep_m / math.sqrt(2.0 * math.log(2.0))
            olcek = (sy, sy, k.gps_dikey_sigma_m, k.gps_hiz_sigma_ms,
                     k.gps_hiz_sigma_ms, k.gps_hiz_sigma_ms)
            self._gps_hata = tuple(
                s * normal_cekimi("kanal_karar", k.tohum, "gps", self.kimlik,
                                  dilim, i) for i, s in enumerate(olcek))
            self._gps_dilim = dilim
        p0 = self.kur.topoloji.konum(self.kimlik, t_s)
        p1 = self.kur.topoloji.konum(self.kimlik, t_s + 1e-3)
        e = self._gps_hata
        return ((p0.x + e[0], p0.y + e[1], p0.z + e[2]),
                ((p1.x - p0.x) / 1e-3 + e[3], (p1.y - p0.y) / 1e-3 + e[4],
                 (p1.z - p0.z) / 1e-3 + e[5]))

    def mesgul_guncelle(self, t_s: float) -> None:
        """CCA meşgul süresini olay güdümlü olarak toplar (yalnız isteyen
        protokolde).

        Düğümün her çerçeve olayının ve kendi yayınının başında ve sonunda,
        durum değişmeden önce çağrılır. Aralık karıştırıcı geçişleriyle
        (hareketli karıştırıcıda denetim adımıyla) bölünür, her parçanın durumu
        ortasında `kanal_mesgul_mu` ile okunur. Budama menzili dışındaki
        iletimlerin enerjisi aralık ortasında okunur.
        """
        if not self._doluluk:
            return
        bas = self._mesgul_son_s
        if t_s <= bas:
            return
        self._mesgul_son_s = t_s
        sinirlar = {bas, t_s}
        k = self.kur.kanal.karistirici
        if k is not None:
            sinirlar.update(k.gecis_anlari(bas, t_s))
            if k.hareketli:
                adim = self.kur.konfig.karistirici_denetim_araligi_s
                sinirlar.update(bas + i * adim
                                for i in range(1, int((t_s - bas) / adim) + 1))
        s = sorted(a for a in sinirlar if bas <= a <= t_s)
        for a, b in zip(s, s[1:]):
            if b > a and self.kanal_mesgul_mu(0.5 * (a + b)):
                self._mesgul_toplam_s += b - a

    def gonderim_ekle(self, t_s: float, sure_s: float) -> None:
        """Kendi iletiminin havada kaldığı süre (K-180). Bitiş anı ölüm
        ertelemesi için tutulur (`kosum/kayip.py`)."""
        self._gonderim_s += sure_s
        self.son_gonderim_bitis_s = t_s + sure_s

    def enerji(self, bitis_s: float) -> tuple[float, float, float, float]:
        """`(enerji_J, gönderim_s, alım_s, dinleme_s)`; ölü düğümde süre ölüm
        anında biter (K-180)."""
        k = self.kur.konfig
        sure = bitis_s if self.olum_s is None else self.olum_s
        alim = self.alici.kilitli_sure_s(sure)
        dinleme = sure - self._gonderim_s - alim
        return (k.enerji_gonderim_w * self._gonderim_s
                + k.enerji_alim_w * (alim + dinleme),
                self._gonderim_s, alim, dinleme)

    def phy_hata_say(self) -> None:
        """Kilitlenen ama gövdesi çözülemeyen çerçeve (CRC hatası)."""
        self._phy_hata += 1

    def paket_gorunumu(self, paket: Paket) -> PaketGorunumu:
        """Paketin başlığında yazan alanlar; gözlem ve `cerceve_duyuldu` ortak
        kullanır."""
        return PaketGorunumu(
            hedef=paket.hedef, kaynak=paket.kaynak, ttl=paket.ttl_kalan,
            atlama_sayisi=self.kur.konfig.ttl_baslangic - paket.ttl_kalan,
            bayt=paket.boyut_bayt, kaynak_sira=paket.kaynak_sira,
            rota=paket.rota)

    def kanal_mesgul_mu(self, t_s: float,
                        ayni_an_haric: bool = False) -> bool:
        """Taşıyıcı dinleme, geometrik duyma kümesiyle.

        Girişim menzilinin ötesinde alınan güç gürültü tabanının altındadır
        (`kurulum.py`).

        `ayni_an_haric`: aynı slotta başlayan iletimler sayılmaz. DCF'de geri
        çekilmesi aynı slotta biten iki düğüm de gönderir ve çarpışır. Olaylar
        sırayla işlendiği için, bu bayrak olmadan ikinci düğüm birincinin
        çerçevesini duyup ertelerdi. Bianchi doğrulaması
        (`tests2/test_mac_dcf.py`) da aynı anlamı kullanır.
        """
        if self.guc_kipi:
            return self._guc_mesgul_mu(t_s, ayni_an_haric)
        if self.kur.yayilim_gecikmeli:
            return self._gecikmeli_mesgul_mu(t_s, ayni_an_haric)
        for iletim in self.kur.kanal.ortam.aktif(t_s):
            if iletim.gonderen == self.kimlik:
                continue
            if ayni_an_haric and iletim.baslangic_s >= t_s:
                continue
            if self.duyar_mi(iletim.gonderen, t_s):
                return True
        return self.karistirici_mesgul_mu(t_s)

    # --- yayılım gecikmesi (K-175) ---
    def gecikme_s(self, gonderen: int, t_s: float) -> float:
        """Çerçevenin bu düğüme varış gecikmesi d/c; anahtar kapalıyken 0."""
        if not self.kur.yayilim_gecikmeli:
            return 0.0
        return self.kur.topoloji.mesafe(gonderen, self.kimlik, t_s) / ISIK_HIZI

    def varis_penceresi(self, iletim: Iletim) -> tuple[float, float]:
        """İletimin bu düğümdeki `(varış, son)` anları."""
        g = self.gecikme_s(iletim.gonderen, iletim.baslangic_s)
        return iletim.baslangic_s + g, iletim.bitis_s + g

    def _ulasanlar(self, t_s: float):
        """`t`de bu düğüme ulaşmakta olan iletimler ve varış pencereleri."""
        for iletim in self.kur.kanal.ortam.varista(t_s,
                                                   self.kur.maks_gecikme_s):
            if iletim.gonderen == self.kimlik:
                continue
            varis, son = self.varis_penceresi(iletim)
            if varis <= t_s < son:
                yield iletim, varis, son

    def _gecikmeli_mesgul_mu(self, t_s: float, ayni_an_haric: bool) -> bool:
        """Geometrik taşıyıcı dinleme, iletimler varış penceresinde sayılır."""
        for iletim, varis, _ in self._ulasanlar(t_s):
            if ayni_an_haric and varis >= t_s:
                continue
            if self.duyar_mi(iletim.gonderen, t_s):
                return True
        return self.karistirici_mesgul_mu(t_s)

    def karistirici_mesgul_mu(self, t_s: float) -> bool:
        """Karıştırıcı bu düğümde taşıyıcı dinlemeyi tetikliyor mu.

        İki koşul birlikte aranır: sınıf geçerli görünümlü önbelge basmalı
        (`csma_ya_gorunur`) ve çerçeve bu düğümde gürültü tabanının üstünde
        alınmalıdır. Yalnız ilki aransaydı uzaktaki bir aldatıcı bütün ağı
        kilitlerdi. Eşik `girisim.kanal_mesgul_mu`nun varsayılanıyla aynıdır.
        """
        k = self.kur.kanal.karistirici
        if k is None:
            return False
        if self.guc_kipi:
            return self._karistirici_guc_mesgul_mu(k, t_s)
        if not k.csma_ya_gorunur(t_s):
            return False
        konum = self.kur.topoloji.konum(self.kimlik, t_s)
        # Yalnız CSMA'ya görünen üyelerin gücü sayılır.
        return k.csma_guc_w(self.kimlik, konum,
                            t_s) > self.kur.kanal.yayilim.gurultu_w

    # --- güç kipi (K-174) ---
    def _guc_mesgul_mu(self, t_s: float, ayni_an_haric: bool) -> bool:
        """802.11b CCA: önbelge sezme ya da enerji sezme.

        Önbelge sezme: alıcı bir çerçeveye kilitlidir; eşik önbelge PER'inden
        türer. Enerji sezme: düğümdeki toplam alınan güç (bütün iletimler ve
        karıştırıcı) `ed_esigi_dbm`i aşar. `ayni_an_haric`: sezme `cca_s`
        sürdüğü için o kadar yakın zamanda başlamış iletim henüz görünmez.
        """
        sinir = t_s - self.kur.zamanlar.cca_s if ayni_an_haric else None
        kilit = self.alici.kilitli_iletim
        if kilit is not None and (sinir is None
                                  or self.varis_penceresi(kilit)[0] <= sinir):
            return True
        g = self.kur.kanal.girisim
        enerji = 0.0
        for iletim, varis, _ in self._ulasanlar(t_s):
            if sinir is not None and varis > sinir:
                continue
            enerji += g.sinyal_w(iletim.gonderen, self.kimlik, t_s,
                                 verici_w=iletim.guc_w)
        k = self.kur.kanal.karistirici
        if k is not None:
            konum = self.kur.topoloji.konum(self.kimlik, t_s)
            if self._aldatici_onbelgesi(k, konum, t_s):
                return True
            enerji += k.alinan_guc_w(self.kimlik, konum, t_s)
        return enerji >= self._ed_esigi_w

    def _aldatici_onbelgesi(self, k, konum, t_s: float) -> bool:
        """Aldatıcının sahte önbelgesi.

        Gerçekçi kipte (K-176) alıcının sahte çerçeveye kilitlenmiş olması
        gerekir; değilse alınan gücün gürültünün üstünde olması yeter.
        """
        if self.kur.konfig.karistirici_gercekci:
            return self.alici.sahte_kilitli_mi(t_s)
        return (k.csma_ya_gorunur(t_s) and k.csma_guc_w(
            self.kimlik, konum, t_s) > self.kur.kanal.yayilim.gurultu_w)

    def _karistirici_guc_mesgul_mu(self, k, t_s: float) -> bool:
        """Yalnız karıştırıcı: enerjisi ED eşiğini aşıyor ya da aldatıcı
        önbelgesi var."""
        konum = self.kur.topoloji.konum(self.kimlik, t_s)
        return (k.alinan_guc_w(self.kimlik, konum, t_s) >= self._ed_esigi_w
                or self._aldatici_onbelgesi(k, konum, t_s))

    def _guc_mesgul_bitisi_s(self, t_s: float) -> float:
        """Güç kipinde kanalın boşalabileceği en erken an.

        Kilit varsa kilitli çerçevenin sonu. Enerji için iletimler bitiş
        sırasıyla düşülür ve toplamın eşiğin altına indiği an alınır.
        Karıştırıcı tek başına meşgul tutuyorsa bir sonraki geçişi beklenir;
        gerçekçi ya da hareketli karıştırıcıda en geç
        `karistirici_denetim_araligi_s` sonra yeniden bakılır.
        """
        en_gec = t_s
        kilit = self.alici.kilitli_iletim
        if kilit is not None:
            en_gec = max(en_gec, self.varis_penceresi(kilit)[1])
        g = self.kur.kanal.girisim
        k = self.kur.kanal.karistirici
        konum = self.kur.topoloji.konum(self.kimlik, t_s)
        enerji = 0.0 if k is None else k.alinan_guc_w(self.kimlik, konum, t_s)
        parcalar = sorted(
            (son, g.sinyal_w(i.gonderen, self.kimlik, t_s, verici_w=i.guc_w))
            for i, _, son in self._ulasanlar(t_s))
        enerji += sum(p for _, p in parcalar)
        for bitis, p in parcalar:
            if enerji < self._ed_esigi_w:
                break
            enerji -= p
            en_gec = max(en_gec, bitis)
        if k is not None and self._karistirici_guc_mesgul_mu(k, t_s):
            # Gerçekçi karıştırıcıda sönümleme ve düğümün hareketi gücü sürekli
            # değiştirir, bu yüzden `karistirici_denetim_araligi_s` sonra
            # yeniden bakılır. Eski dünyada beacon aralığı kullanılır.
            kfg = self.kur.konfig
            ufuk = t_s + (kfg.karistirici_denetim_araligi_s
                          if kfg.karistirici_gercekci else kfg.beacon_araligi_s)
            gecisler = k.gecis_anlari(t_s, ufuk)
            sonraki = gecisler[0] if gecisler else ufuk
            if k.hareketli:
                sonraki = min(sonraki, t_s
                              + self.kur.konfig.karistirici_denetim_araligi_s)
            en_gec = max(en_gec, sonraki)
        return en_gec

    def duyar_mi(self, gonderen: int, t_s: float) -> bool:
        return (self.kur.topoloji.mesafe(gonderen, self.kimlik, t_s)
                <= self.kur.duyanlar_menzili_m)

    def mesgul_bitisi_s(self, t_s: float) -> float:
        """Kanalın boşalabileceği en erken an.

        Donmuş geri çekilmeyi uyandırmak için düzenli yoklama yapılmaz,
        meşguliyetin bittiği an doğrudan hesaplanır: duyulan iletimlerin en geç
        bitişi ve CSMA'ya görünen karıştırıcının bir sonraki geçişi.
        """
        if self.guc_kipi:
            return self._guc_mesgul_bitisi_s(t_s)
        en_gec = t_s
        if self.kur.yayilim_gecikmeli:
            for iletim, _, son in self._ulasanlar(t_s):
                if self.duyar_mi(iletim.gonderen, t_s):
                    en_gec = max(en_gec, son)
        for iletim in (() if self.kur.yayilim_gecikmeli
                       else self.kur.kanal.ortam.aktif(t_s)):
            if iletim.gonderen == self.kimlik:
                continue
            if self.duyar_mi(iletim.gonderen, t_s):
                en_gec = max(en_gec, iletim.bitis_s)
        k = self.kur.kanal.karistirici
        if self.karistirici_mesgul_mu(t_s):
            ufuk = t_s + self.kur.konfig.beacon_araligi_s
            gecisler = k.gecis_anlari(t_s, ufuk)
            en_gec = max(en_gec, gecisler[0] if gecisler else ufuk)
        return en_gec

    # --- komşu tablosu: yalnız beacon'dan ---
    def beacon_isle(self, komsu: int, yuk: tuple[tuple[str, object], ...],
                    t_s: float) -> None:
        saat = self.kur.saatler.yerel(self.kimlik, t_s)
        onceki = self._komsular.get(komsu)
        sozluk = dict(yuk)
        # Beacon'a konmayan alan `None`dur, sıfır ölçülmüş bir değerdir.
        gurultu = sozluk.get("gurultu_w")
        kuyruk = sozluk.get("kuyruk")
        self._komsular[komsu] = KomsuKaydi(
            dugum=komsu, son_duyulma_s=saat,
            duyulan_beacon=(onceki.duyulan_beacon + 1 if onceki else 1),
            bildirdigi_gurultu_w=(None if gurultu is None else float(gurultu)),
            bildirdigi_kuyruk=(None if kuyruk is None else int(kuyruk)),
            bildirdigi_yuk=yuk)
        # Gözlem komşu tablosu güncellendikten sonra üretilir, protokol az önce
        # duyduğu beacon'ı görür (K-131).
        self.protokol.beacon_alindi(self.gozlem(t_s, None), komsu, yuk)
        self.kur.sayaclar.artir("beacon_alinan")

    def komsu_temizle(self, t_s: float) -> None:
        """Ömrünü doldurmuş kayıtları düşürür.

        Bellek sınırlamasıdır; tazelik kararı protokole aittir
        (`KomsuKaydi.yas_s()`).
        """
        saat = float(self.kur.saatler.yerel(self.kimlik, t_s))
        omur = self.kur.konfig.komsu_omru_s
        self._komsular = {k: v for k, v in self._komsular.items()
                          if saat - float(v.son_duyulma_s) <= omur}

    # --- çekişme: olay güdümlü geri çekilme ---
    def yeni_surum(self) -> int:
        self._surum += 1
        return self._surum

    @property
    def surum(self) -> int:
        return self._surum

    def bekleme_baslat(self, t_s: float, bitis_s: float) -> None:
        self._bekleme_bas_s = t_s
        self._bitis_ani_s = bitis_s

    def taahhutlu_mu(self, t_s: float) -> bool:
        """Geri çekilmesi bu ana kadar bitmiş mi.

        Böyle bir düğüm aynı anda başlayan iletim yüzünden dondurulmaz; yoksa
        geri çekilmesi aynı slotta biten iki düğümden ikincisi göndermez ve
        DCF'nin çarpışması modelden düşerdi.
        """
        return self._bitis_ani_s is not None and self._bitis_ani_s <= t_s

    @property
    def geri_sayiyor_mu(self) -> bool:
        """Sayaç işliyor mu; donmuş düğümde `False`."""
        return self._bekleme_bas_s is not None

    def bekleyen_slotlari_dus(self, t_s: float) -> None:
        """Boş geçen aralığı sayaçtan düşer."""
        if self._bekleme_bas_s is None or self.dcf.durum != "geri_cekilme":
            return
        bos = self._bos_sure_s(self._bekleme_bas_s, t_s)
        if bos > 0.0:
            self.dcf.slot_gecti(gecen_slot_sayisi(
                bos, self.kur.zamanlar.slot_s, t_s))   # K-274
        self._bekleme_bas_s = None
        self._bitis_ani_s = None

    def _bos_sure_s(self, bas_s: float, bitis_s: float) -> float:
        """`[bas, bitiş]` aralığında kanalın boş kaldığı süre.

        Bu aralıkta duyulan iletim yoktur, iletim başlangıcı geri çekilmeyi
        dondurur. Meşgul eden tek kaynak karıştırıcı olabilir; sayılmasaydı
        sahte çerçevelerin altında geri çekilme akmaya devam ederdi.
        """
        toplam = bitis_s - bas_s
        k = self.kur.kanal.karistirici
        # Güç kipinde her sınıf karıştırıcı enerjisiyle kanalı meşgul edebilir;
        # hareketli karıştırıcıda aralık denetim adımıyla bölünür (K-174).
        if toplam <= 0.0 or k is None \
                or not (k.csma_gorunur or self.guc_kipi):
            return max(0.0, toplam)
        gecis = tuple(k.gecis_anlari(bas_s, bitis_s))
        if self.guc_kipi and k.hareketli:
            adim = self.kur.konfig.karistirici_denetim_araligi_s
            izgara = (bas_s + i * adim
                      for i in range(1, int(toplam / adim) + 1))
            gecis = tuple(sorted(set(gecis) | {a for a in izgara
                                               if a < bitis_s}))
        sinirlar = (bas_s,) + gecis + (bitis_s,)
        return sum(b - a for a, b in zip(sinirlar, sinirlar[1:])
                   if not self.karistirici_mesgul_mu(0.5 * (a + b)))

    def bitis_ani_s(self, t_s: float) -> float:
        """Kanal boş kalırsa geri çekilmenin biteceği an."""
        return t_s + self.dcf.geri_sayim * self.kur.zamanlar.slot_s

    # --- kuyruk ve korunum ---
    def kuyruga_al(self, paket: Paket, uretim: bool) -> bool:
        """Paketi kuyruğa alır ve deftere yazar.

        `uretim=True`: paket burada doğdu (kaynak düğüm). `uretim=False`: başka
        düğümden geldi (uçuştan kuyruğa).
        """
        if uretim:
            self.kur.korunum.uret()
            self.kur.sayaclar.artir("uretilen_paket")
            self.kur.paket_defteri.dogdu(paket.kimlik, paket.akis_kimligi,
                                         paket.dogum_s, paket.hedef)
        if self.kuyruk.ekle(paket):
            self.kur.sayaclar.tepe_guncelle("en_yuksek_doluluk",
                                            len(self.kuyruk))
            return True
        # Kuyruk dolu: düşüş deftere yazılır.
        self.kur.korunum.dus("kuyruk_tasmasi", nereden="kuyruk")
        self.kur.sayaclar.artir("kuyruk_tasmasi")
        self._kayip_yeri("kuyruk_tasmasi")
        return False

    def kopya_kuyruga_al(self, paket: Paket, sonraki: int, kopya_no: int,
                         rota: tuple[int, ...] | None = None) -> bool:
        """Protokolün istediği eşi kuyruğun sonuna koyar (D-23, K-231).

        Eş kuyruk başına gelince protokole sorulmadan `sonraki`ye gider. Kuyruk
        doluysa `kuyruk_tasmasi` ile düşer. `rota` verilirse eşin kaynak rotası
        odur (K-232), verilmezse asıl paketinki.
        """
        self.kur.korunum.kopya_uret()
        es = replace(paket, kopya=kopya_no,
                     rota=paket.rota if rota is None else rota)
        if not self.kuyruga_al(es, uretim=False):
            return False
        self._kopya_sonraki[(es.kimlik, es.kopya)] = sonraki
        return True

    def kopya_sonraki_al(self, paket: Paket) -> int | None:
        """Kuyruk başındaki eşin önceden verilmiş sonraki atlaması; asıl
        pakette `None` (D-23, K-231)."""
        if not self._kopya_sonraki:
            return None
        return self._kopya_sonraki.pop((paket.kimlik, paket.kopya), None)

    def dus(self, sebep: str, nereden: str) -> None:
        self.kur.korunum.dus(sebep, nereden=nereden)
        self._kayip_yeri(sebep)
        if sebep in ("ttl", "hedef_yok", "iletim_basarisiz", "tampon_asimi",
                     "politika", "dugum_kaybi"):
            self.kur.sayaclar.artir(
                {"ttl": "ttl_olumu", "hedef_yok": "hedef_yok",
                 "iletim_basarisiz": "mac_vazgecme",
                 "tampon_asimi": "tampon_dusen",
                 "politika": "politika_dusen",
                 "dugum_kaybi": "dugum_kaybi_dusen"}[sebep])

    # --- rota bekleme tamponu (K-131) ---
    def beklemeye_al(self, paket: Paket, t_s: float, olaylar) -> None:
        """Protokol "beklet" dedi: paket tampona geçer.

        İki sınır vardır, aşan paket `tampon_asimi` ile düşer:

          - süre: ilk girişten `rota_tamponu_omru_s` sonra
          - sayı: `rota_tamponu_kapasitesi`; taşmada en eski paket düşer

        Arayüz kuyruğunun tersine en eskinin düşmesi bilinçlidir: rota
        beklerken en çok bayatlayan odur, NS-2'nin `aodv_rqueue`si de onu atar.
        """
        kfg = self.kur.konfig
        son_tarih = self._tampon_son_tarih.get(paket.kimlik)
        if son_tarih is None:
            son_tarih = t_s + kfg.rota_tamponu_omru_s
            self._tampon_son_tarih[paket.kimlik] = son_tarih
            olaylar.ekle(son_tarih, self.tampon_suresi_doldu, paket.kimlik)
        elif t_s >= son_tarih:
            # Süre, paket yeniden sorulmak üzere kuyruktayken dolmuş olabilir;
            # o durumda paket tampona geri alınmaz.
            self.dus("tampon_asimi", nereden="kuyruk")
            self._tampon_son_tarih.pop(paket.kimlik, None)
            return
        while len(self.bekleyenler) >= kfg.rota_tamponu_kapasitesi:
            eski = self.bekleyenler.popleft()
            self.dus("tampon_asimi", nereden="kuyruk")
            self._tampon_son_tarih.pop(eski.kimlik, None)
        self.bekleyenler.append(paket)
        s = self.kur.sayaclar
        s.artir("tampon_giris")
        s.tepe_guncelle("en_yuksek_tampon", len(self.bekleyenler))

    def tampon_suresi_doldu(self, paket_kimligi: int) -> None:
        """Süre doldu; paket hâlâ tampondaysa düşer.

        Tamponda değilse kaydı silinmez: paket o an yeniden sorulmak üzere
        kuyruktadır, `beklemeye_al` onu geri almayı reddeder.
        """
        for i, p in enumerate(self.bekleyenler):
            if p.kimlik == paket_kimligi:
                del self.bekleyenler[i]
                self.dus("tampon_asimi", nereden="kuyruk")
                self._tampon_son_tarih.pop(paket_kimligi, None)
                return

    def tamponu_kuyruga_dok(self) -> bool:
        """Bekleyenleri yeniden sorulmak üzere arayüz kuyruğuna koyar.

        NS-2'nin AODV'si gibi kuyruğun sonuna konur. Kuyruk dolarsa durur,
        kalanlar tamponda bekler ve bir sonraki yeniden sormada denenir.
        Yeniden sorma yalnız dışarıdan olay gelince yapılır
        (`kosum/kontrol.py`).
        """
        tasindi = False
        while self.bekleyenler and not self.kuyruk.dolu_mu:
            p = self.bekleyenler.popleft()
            # Dolu olmayan kuyruk paketi reddedemez.
            dogrula(self.kuyruga_al(p, uretim=False),
                    "dolu olmayan kuyruk paketi reddetti — kuyruk ile "
                    "tampon arasındaki muhasebe ayrışmış")
            tasindi = True
        return tasindi

    def _kayip_yeri(self, sebep: str) -> None:
        """Yere toplamada düşüşün geçide mesafesi (teşhis, `olcum/kayip_yeri`).

        Toplamı düşen paket sayısına eşit olmalıdır.
        """
        k = self.kur.kayip_yeri
        if k is not None:
            k.kaydet(sebep, self.kur.topoloji.mesafe(
                self.kimlik, self.kur.konfig.gecit, self.kur.olaylar.simdi))

    # --- protokol kancaları ---
    def sonraki_atlama(self, paket: Paket, t_s: float) -> Karar:
        karar = self.protokol.sonraki_atlama(self.gozlem(t_s, paket))
        dogrula(isinstance(karar, Karar),
                "protokol `Karar` döndürmeli — `int | None` değil")
        for beyan in karar.beyan:
            self.beyan_isle(beyan, t_s)
        if karar.niyetler:
            self.kontrol.niyet_al(karar.niyetler)
        return karar

    def beyan_isle(self, beyan, t_s: float) -> None:
        """Protokolün beyanını deftere ve sayaçlara yazar (K-134).

        Hem `sonraki_atlama` hem kontrol kancaları buradan geçer. `Beyan` tipi
        içe aktarılmaz; buraya `gozlem/kontrol.py::niyetleri_dogrula`dan geçmiş
        beyan gelir.
        """
        # `politika` bir rota olayı değildir (K-171), rota defterine girmez;
        # ölçüsü `politika_dusen` sayacıdır.
        if beyan.tip == "politika":
            return
        sonuc = self.kur.rota_defteri.beyan_isle(self.kimlik, beyan, t_s)
        # COR sayaçları rota defterinin döngü muhasebesinden beslenir (K-141).
        if beyan.tip == "kopma":
            self.kur.sayaclar.artir("kopma_algilanan")
            if sonuc == "acildi":
                self.kur.sayaclar.artir("rota_etkilendi")
        elif beyan.tip == "rota_kuruldu":
            if sonuc == "kapandi":
                self.kur.sayaclar.artir("rota_kurtarildi")
        else:
            self.kur.sayaclar.artir("kopma_rota_gecersiz")

    def beacon_yuku(self, t_s: float
                    ) -> tuple[tuple[tuple[str, object], ...], int]:
        """Protokolün beacon'a koyduğu alanlar ve bayt bedeli.

        Bedel çerçevede ödenir (K-111): yük beacon'ı uzatır, sayaç ayrıca
        artırılmaz. `yuk_bayt` önce çağrılır ki sözleşme ihlallerinde hata
        sırası değişmesin.
        """
        # Protokol ölçtüğü gürültüyü beacon'a koyabilsin diye gözlem alır
        # (K-131).
        yuk = self.protokol.beacon_yuku(self.gozlem(t_s, None))
        ek_bayt = yuk_bayt(yuk)
        return yuku_dondur(yuk), ek_bayt

    def teshis(self) -> dict:
        return teshis_dogrula(self.kimlik, self.protokol.teshis(self.kimlik))

    # --- iletim defteri ---
    def iletim_kaydet(self, iletim: Iletim, hedef: int | None,
                      sonuc: str | None) -> None:
        self._son_sonuc = sonuc
        self._son_hedef = hedef
        self._gonderilen_bayt += iletim.cerceve.bayt

    def iletim_sonucu(self, sonuc: str) -> None:
        """Son iletimin sonucu.

        Veri denemesinin zaman aşımı ARF'ye buradan gider; başarısı
        `teslim.onay_alindi`dan (K-177).
        """
        self._son_sonuc = sonuc
        if sonuc == "zaman_asimi":
            self.arf_bildir(self._ucus_hedefi, False)

    def arf_bildir(self, komsu: int | None, basarili: bool) -> None:
        """Bir unicast denemesinin sonucunu hız denetçisine bildirir (K-177).
        """
        if self.hiz_denetcisi is None or komsu is None:
            return
        if basarili:
            self.hiz_denetcisi.basarili(komsu)
        else:
            self.hiz_denetcisi.basarisiz(komsu)

    def tekrar_mi(self, gonderen: int, ucus_no: int) -> bool:
        """Bu atlama bu komşudan daha önce alındı mı."""
        return ucus_no <= self._son_ucus.get(gonderen, -1)

    def gorduk(self, gonderen: int, ucus_no: int) -> None:
        self._son_ucus[gonderen] = ucus_no

    def alim_kaydet(self, bayt: int) -> None:
        self._alinan_bayt += bayt
        self._alinan_cerceve += 1               # K-179

    # --- uçuş durumu ---
    @property
    def ucustaki(self) -> Paket | None:
        return self._ucustaki

    @property
    def ucus_hedefi(self) -> int | None:
        return self._ucus_hedefi

    @property
    def devredildi(self) -> bool:
        return self._devredildi

    @property
    def ucus_no(self) -> int:
        return self._ucus_no

    def devret(self, ucus_no: int) -> None:
        """Paket alıcıya geçti; defterde artık uçuşta değil."""
        dogrula(self._ucustaki is not None and ucus_no == self._ucus_no,
                "el değiştirme, uçuşta olmayan ya da başka bir atlamaya ait "
                "bir paket için bildirildi")
        self._devredildi = True

    def ucusa_al(self, paket: Paket, hedef: int) -> None:
        dogrula(self._ucustaki is None, "aynı anda iki paket uçuşta olamaz")
        # Paket tampondan çıktı, son tarih kaydı da silinir.
        self._tampon_son_tarih.pop(paket.kimlik, None)
        self._ucustaki = paket
        self._ucus_hedefi = hedef
        self._ucus_no += 1
        self._devredildi = False

    def ucustan_indir(self) -> Paket:
        dogrula(self._ucustaki is not None, "uçuşta paket yok")
        paket = self._ucustaki
        self._ucustaki = None
        self._ucus_hedefi = None
        self._devredildi = False
        return paket

    @property
    def onay_bekleniyor(self) -> bool:
        return self._onay_bekleniyor

    def onay_bekle(self, deger: bool) -> None:
        self._onay_bekleniyor = deger
