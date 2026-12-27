"""Alıcı zinciri: düğüm başına tek radyo, önbelge kilidi ve yakalama etkisi.

Durumlar: bos, onbelge_kilidi, govde_aliyor. Aynı anda en fazla bir çerçeveye
kilitlenilir; zamanda çakışan iki çerçeve birlikte alınamaz.

Kilitli olunan çerçeveden yeterince güçlü yeni bir çerçeve gelirse alıcı ona
geçer (capture effect, `Konfig.yakalama_etkisi_acik`).

Burada yalnız durum makinesi vardır; SINR, PER ve güç `kanal/` katmanından
sorulur (AST testi).

Her alım denemesi tam olarak bir sonuç üretir ve toplam deneme sayısına
eşittir:

    alim_basarili, alim_red_yari_cift, alim_red_mesgul,
    alim_red_onbelge, alim_red_per

`alim_yakalama` ek bir işarettir: yakalamada yeni çerçeve kilitlenir, ezilen
eski çerçeve `alim_red_mesgul` olur.
"""

from __future__ import annotations

from dataclasses import dataclass

from sim2.cekirdek.degismezler import asla, dogrula
from sim2.cekirdek.rng import hash_cekimi
from sim2.cekirdek.sayaclar import kume_uyeleri
from sim2.kanal.cerceve import cerceve_kur
from sim2.kanal.girisim import Iletim
from sim2.kanal.kanal import Kanal
from sim2.yapilandirma.konfig import Konfig

__all__ = ["ALIM_SONUCLARI", "DURUMLAR", "AlimSonucu", "AliciZinciri"]

# Kapalı küme; sayaç kayıt defterinden türer (`kume="alim_sonucu"`).
ALIM_SONUCLARI: tuple[str, ...] = kume_uyeleri("alim_sonucu")

DURUMLAR: tuple[str, ...] = ("bos", "onbelge_kilidi", "govde_aliyor")


@dataclass(frozen=True, slots=True)
class AlimSonucu:
    """Tek bir alım denemesinin sonucu."""

    sebep: str
    iletim: Iletim
    t_s: float
    yakalama: bool = False
    # Başarılı alımda alıcının kilitlendiği güç (W); RSSI bundan türer.
    # Başarısız sonuçta 0.
    guc_w: float = 0.0

    @property
    def basarili(self) -> bool:
        return self.sebep == "alim_basarili"


class AliciZinciri:
    """Bir düğümün alıcısı (durum makinesi).

    `_kilitli` aynı anda en fazla bir iletim tutar; ihlal `DegismezHatasi`
    fırlatır.
    """

    __slots__ = ("dugum", "konfig", "kanal", "_kilitli", "_kilit_ani_s",
                 "_kilit_gucu_w", "_gonderiyor", "_bos_bas_s", "_sahte",
                 "_kilitli_s")

    def __init__(self, dugum: int, konfig: Konfig, kanal: Kanal) -> None:
        dogrula(0 <= dugum, "düğüm numarası negatif olamaz")
        self.dugum = dugum
        self.konfig = konfig
        self.kanal = kanal
        self._kilitli: Iletim | None = None
        self._kilit_ani_s = 0.0
        self._kilit_gucu_w = 0.0
        self._gonderiyor = False
        # Alıcının boşa çıktığı son an ve aldatıcının sahte çerçevesinin biçimi
        # (yalnız gerçekçi kipte, K-176).
        self._bos_bas_s = 0.0
        # Kilitli geçen toplam süre (K-180).
        self._kilitli_s = 0.0
        self._sahte = (cerceve_kur(konfig, "veri")
                       if konfig.karistirici_gercekci else None)

    # --- durum ---
    @property
    def kilitli_iletim(self) -> Iletim | None:
        """Alıcının kilitlendiği çerçeve (önbelge sezmesi, K-174)."""
        return self._kilitli

    @property
    def durum(self) -> str:
        if self._kilitli is None:
            return "bos"
        bitis_onbelge = self._kilitli.cerceve.onbelge_araligi(
            self._kilitli.baslangic_s)[1]
        return "onbelge_kilidi" if self._kilit_ani_s < bitis_onbelge \
            else "govde_aliyor"

    @property
    def gonderiyor(self) -> bool:
        return self._gonderiyor

    def gonderime_basla(self, t_s: float = 0.0) -> "AlimSonucu | None":
        """Gönderirken alınamaz; kilitli bir çerçeve varsa düşer.

        Düşen kilit bir sonuç döndürür ve çağıran onu sayar; yoksa o alım
        denemesi hiçbir sebebe yazılmadan kaybolurdu.
        """
        dusen = None if self._kilitli is None else AlimSonucu(
            "alim_red_yari_cift", self._kilitli, t_s)
        if self._kilitli is not None:
            self._kilitli_s += t_s - self._kilit_ani_s
        self._gonderiyor = True
        self._kilitli = None
        return dusen

    def gonderim_bitti(self, t_s: float | None = None) -> None:
        self._gonderiyor = False
        # Yayın sırasında başlayan sahte çerçevenin başı kaçırılmıştır.
        if t_s is not None:
            self._bos_bas_s = t_s

    # --- rastgelelik (durumsuz) ---
    def _cekim(self, etiket: str, gonderen: int, t_s: float) -> float:
        """Alım kararı için durumsuz hash çekimi.

        Alım denemesi sayısı protokole göre değiştiği için sıralı akış
        kullanılmaz. Dilim genişliği `Konfig.kanal_dilimi_s`tir (100 µs);
        ardışık denemeler arası en küçük fark 124 µs ölçüldü. Önbelge ve gövde
        kararları aynı alandan farklı anahtarla (`etiket`) çekilir.
        """
        dilim = int(t_s / self.konfig.kanal_dilimi_s)
        return hash_cekimi("kanal_karar", self.konfig.tohum, gonderen,
                           self.dugum, dilim, etiket)

    # --- olaylar ---
    def cerceve_geldi(self, iletim: Iletim, t_s: float
                      ) -> tuple[AlimSonucu | None, AlimSonucu | None]:
        """Bir çerçevenin önbelgesi geldi. `(yeni çerçevenin sonucu, ezilen
        çerçevenin sonucu)` döndürür.

        `None`, sonucun gövde bitince belli olacağını gösterir. Yakalamada
        ezilen çerçeve o anda `alim_red_mesgul` olarak kapanır.
        """
        dogrula(iletim.gonderen != self.dugum,
                "düğüm kendi çerçevesini almaya çalışamaz")

        if self._gonderiyor:
            return AlimSonucu("alim_red_yari_cift", iletim, t_s), None

        onbelge_hata = self.kanal.onbelge_alim_per(
            iletim.gonderen, self.dugum, iletim.cerceve, iletim.baslangic_s,
            verici_w=iletim.guc_w)
        kilitlenebilir = self._cekim("onbelge", iletim.gonderen,
                                     iletim.baslangic_s) >= onbelge_hata
        yeni_guc = self.kanal.girisim.sinyal_w(
            iletim.gonderen, self.dugum, t_s, verici_w=iletim.guc_w)

        # boşta
        if self._kilitli is None:
            # Aldatıcının sahte çerçevesine kilitliyse alınamaz (K-176).
            if self.sahte_kilitli_mi(t_s, yeni_guc):
                return AlimSonucu("alim_red_mesgul", iletim, t_s), None
            if not kilitlenebilir:
                return AlimSonucu("alim_red_onbelge", iletim, t_s), None
            self._kilitle(iletim, t_s, yeni_guc)
            return None, None

        # kilitli
        if self._yakalanir_mi(yeni_guc, t_s) and kilitlenebilir:
            ezilen = AlimSonucu("alim_red_mesgul", self._kilitli, t_s,
                                yakalama=True)
            self._kilitle(iletim, t_s, yeni_guc)
            return None, ezilen
        return AlimSonucu("alim_red_mesgul", iletim, t_s), None

    def cerceve_bitti(self, iletim: Iletim, t_s: float) -> AlimSonucu | None:
        """Çerçevenin gövdesi bitti; kilitliyse gövde kararı verilir.

        Kilitli değilse `None` döner: o çerçevenin sonucu `cerceve_geldi`de
        verilmiştir.
        """
        if self._kilitli is None or self._kilitli is not iletim:
            return None
        self._kilitli_s += t_s - self._kilit_ani_s
        self._kilitli = None
        self._bos_bas_s = t_s
        govde_hata = self.kanal.alim_per(
            iletim.gonderen, self.dugum, iletim.cerceve, iletim.baslangic_s,
            verici_w=iletim.guc_w)
        if self._cekim("govde", iletim.gonderen,
                       iletim.baslangic_s) < govde_hata:
            return AlimSonucu("alim_red_per", iletim, t_s)
        return AlimSonucu("alim_basarili", iletim, t_s,
                          guc_w=self._kilit_gucu_w)

    # --- düğüm kaybı ve enerji (K-180) ---
    def kapat(self, t_s: float) -> None:
        """Düğüm öldü: telsiz kapanır, açık kilit o anda biter."""
        if self._kilitli is not None:
            self._kilitli_s += t_s - self._kilit_ani_s
        self._kilitli = None

    def kilitli_sure_s(self, t_s: float) -> float:
        """`t_s`e kadar kilitli geçen toplam süre (açık kilit dâhil)."""
        acik = 0.0 if self._kilitli is None else t_s - self._kilit_ani_s
        return self._kilitli_s + acik

    # --- aldatıcı kilidi (K-176) ---
    def sahte_kilitli_mi(self, t_s: float,
                         yeni_guc_w: float | None = None) -> bool:
        """Alıcı şu an aldatıcının sahte çerçevesine kilitli mi.

        Her sahte çerçeve için olay üretmek yerine sorulduğu anda hesaplanır:
        çerçevenin başında alıcı boşta olmalı (`_bos_bas_s` ≤ başlangıç,
        yayında değil) ve sahte önbelge o anki SNR ile önbelge PER'ini
        geçmelidir (`kanal_karar` alanı, `sahte` anahtarı). Yakalama koşulunu
        sağlayan gerçek çerçeve sahteyi ezer. Sahte önbelgenin PER'inde öteki
        girişim ihmal edilir; sahte çerçevenin gerçek çerçeveyi ortasından
        yakalaması modellenmez.
        """
        k = self.kanal.karistirici
        if (self._sahte is None or k is None or not k.csma_gorunur
                or self._kilitli is not None or self._gonderiyor):
            return False
        konum = self.kanal.topoloji.konum(self.dugum, t_s)
        for bas, guc_w, kimlik in k.sahte_cerceveler(self.dugum, konum, t_s):
            if bas < self._bos_bas_s or guc_w <= 0.0:
                continue
            if (yeni_guc_w is not None and self.konfig.yakalama_etkisi_acik
                    and yeni_guc_w >= 10.0 ** (self.konfig.yakalama_esigi_db
                                               / 10.0) * guc_w
                    and t_s - bas <= self.konfig.yakalama_penceresi_s):
                continue
            per = self.kanal.sahte_onbelge_per(self._sahte, guc_w)
            if hash_cekimi("kanal_karar", self.konfig.tohum, kimlik,
                           self.dugum, int(bas / self.konfig.kanal_dilimi_s),
                           "sahte") >= per:
                return True
        return False

    # --- içsel ---
    def _kilitle(self, iletim: Iletim, t_s: float, guc_w: float) -> None:
        if self._kilitli is not None:                           # yakalama
            self._kilitli_s += t_s - self._kilit_ani_s
        self._kilitli = iletim
        self._kilit_ani_s = t_s
        self._kilit_gucu_w = guc_w
        dogrula(self._kilitli is not None, "kilit kurulamadı")

    def _yakalanir_mi(self, yeni_guc_w: float, t_s: float) -> bool:
        """Yakalama etkisi: yeni çerçeve eskisini ezer mi.

        Güç farkı eşiği aşmalı ve yeni çerçeve yakalama penceresi içinde gelmiş
        olmalıdır; alıcı gövde çözümüne başladıktan sonra kilidi bırakmaz.
        """
        if not self.konfig.yakalama_etkisi_acik:
            return False
        if self._kilit_gucu_w <= 0.0:
            return True
        esik = 10.0 ** (self.konfig.yakalama_esigi_db / 10.0)
        if yeni_guc_w < esik * self._kilit_gucu_w:
            return False
        return (t_s - self._kilit_ani_s) <= self.konfig.yakalama_penceresi_s


def sonuc_dogrula(sayimlar: dict[str, int], deneme: int) -> None:
    """Alım sonuçlarının toplamının deneme sayısına eşit olduğunu denetler."""
    bilinmeyen = set(sayimlar) - set(ALIM_SONUCLARI)
    if bilinmeyen:
        asla(f"bilinmeyen alım sonucu: {sorted(bilinmeyen)}")
    toplam = sum(sayimlar.get(s, 0) for s in ALIM_SONUCLARI)
    dogrula(toplam == deneme,
            "alım sonuçlarının toplamı deneme sayısına eşit değil — bir "
            "deneme ya hiç sayılmadı ya iki kez sayıldı")
