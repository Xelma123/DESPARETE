"""Korunum defteri.

    üretilen = teslim + düşen + kuyrukta + uçuşta

Her koşuda denetlenir. Tutmayan koşunun satırı geçersiz işaretlenir ve analize
girmez.

Paket durumu yalnız bu sınıfın metotlarıyla değişir. Sayaç negatife düşerse
koşu sonu beklenmeden hata verilir.

Defter bütün koşuyu ([0, koşu_bitişi]), metrikler yalnız ölçüm penceresini
kapsar. Isınmada üretilip pencerede teslim edilen paketler yüzünden denklem
pencereye uygulanamaz.

Denklemin tutması paket kaybolmadığını tek başına göstermez, iki ek denetim
gerekir:

  1. Bir geçiş unutulursa paket "uçuşta" kalır ve eşitlik yine tutar. Koşu
     sonundaki boşalma denetimi bunu yakalar: `ucusta` ve `kuyrukta` sıfıra
     yakın olmalıdır.
  2. Dolu kuyruk paketi reddeder, çağıran `dus(...)` çağırmazsa defter paketi
     hâlâ kuyrukta sayar. `mutabakat()` defterin sayaçlarını kuyruklardaki ve
     havadaki gerçek paket sayısıyla karşılaştırır.
"""

from __future__ import annotations

from dataclasses import dataclass, field

__all__ = ["DUSME_SEBEPLERI", "KorunumHatasi", "KorunumDefteri"]


# Kapalı küme: "diğer" diye bir sebep yoktur. Liste sonuç şemasının parçasıdır;
# sonradan sebep eklemek eski satırları karşılaştırılamaz yapar.
DUSME_SEBEPLERI: tuple[str, ...] = (
    "kuyruk_tasmasi",     # varış kuyruğu dolu
    "ttl",                # TTL tükendi (muhtemelen döngü)
    "iletim_basarisiz",   # yeniden deneme hakkı bitti
    "hedef_yok",          # sonraki atlama seçilemedi
    "rota_gecersiz",      # protokol rotayı geçersiz bildirdi
    # Rota bekleme tamponunun sınırı aşıldı (K-131). `Karar.beklet` paketi
    # düğümün tamponuna koyar; tamponun paket sayısı ve süre sınırı vardır.
    "tampon_asimi",
    # Protokol politikası gereği düştü (K-171): rota var ama protokol bu paketi
    # taşımıyor (ör. DESPARETE v0.1'in tek hedefli profili, K-160 §10 C).
    # `hedef_yok` ile karışmasın diye ayrıdır; protokol bunu
    # `Beyan("politika")` ile bildirir.
    "politika",
    # Düğüm kaybı (K-180): telsiz kapandı; kuyruktaki, tampondaki ve henüz el
    # değiştirmemiş uçuştaki paketler düştü.
    "dugum_kaybi",
)

_NEREDEN = ("kuyruk", "ucus")


class KorunumHatasi(RuntimeError):
    """Bir sayaç negatife düştü ya da bilinmeyen bir geçiş istendi."""


@dataclass
class KorunumDefteri:
    uretilen: int = 0
    teslim: int = 0
    kuyrukta: int = 0
    ucusta: int = 0
    # Uçtan uca kopya (D-23, K-231): üretilen eş ve hedefte bastırılan eş.
    # Kopya yoksa ikisi de 0 kalır ve rapora girmez.
    kopya_uretilen: int = 0
    kopya_bastirilan: int = 0
    dusen: dict[str, int] = field(
        default_factory=lambda: {s: 0 for s in DUSME_SEBEPLERI})

    # --- geçişler ---
    def uret(self, adet: int = 1) -> None:
        """Kaynak düğüm paket üretti, paket kendi kuyruğuna girdi."""
        self.uretilen += adet
        self.kuyrukta += adet

    def kuyruktan_al(self, adet: int = 1) -> None:
        """Paket kuyruktan alındı, iletiliyor."""
        self.kuyrukta -= adet
        self.ucusta += adet
        self._dogrula_negatif()

    def ucustan_kuyruga(self, adet: int = 1) -> None:
        """İletim başarılı, paket sonraki düğümün kuyruğuna geçti."""
        self.ucusta -= adet
        self.kuyrukta += adet
        self._dogrula_negatif()

    def teslim_et(self, adet: int = 1) -> None:
        """Paket nihai hedefine ulaştı."""
        self.ucusta -= adet
        self.teslim += adet
        self._dogrula_negatif()

    def kopya_uret(self, adet: int = 1) -> None:
        """Protokol gönderilen paketin eşini istedi, eş düğümün kuyruğuna girdi
        (D-23, K-231).

        Eş bundan sonra asıl paketle aynı geçişlerden geçer: düşerse `dus`,
        hedefe ilk o varırsa `teslim_et`.
        """
        self.kopya_uretilen += adet
        self.kuyrukta += adet

    def kopya_bastir(self, adet: int = 1) -> None:
        """Eş hedefe vardı ama paket zaten teslim edilmişti: havadan çıkar,
        ikinci kez teslim sayılmaz (D-23, K-231)."""
        self.ucusta -= adet
        self.kopya_bastirilan += adet
        self._dogrula_negatif()

    def dus(self, sebep: str, nereden: str, adet: int = 1) -> None:
        """Paket düştü. `nereden` paketin çıktığı havuzdur; denklem buna bağlı
        olduğu için varsayılan değeri yoktur."""
        if sebep not in self.dusen:
            raise KorunumHatasi(
                f"bilinmeyen düşme sebebi: {sebep!r}. Sebepler kapalı bir "
                f"kümedir; yeni sebep DUSME_SEBEPLERI'ne eklenmelidir — ve bu "
                f"bir şema değişikliğidir.")
        if nereden == "kuyruk":
            self.kuyrukta -= adet
        elif nereden == "ucus":
            self.ucusta -= adet
        else:
            raise KorunumHatasi(
                f"nereden {_NEREDEN} içinden olmalı: {nereden!r}")
        self.dusen[sebep] += adet
        self._dogrula_negatif()

    # --- denetim ---
    @property
    def dusen_toplam(self) -> int:
        return sum(self.dusen.values())

    def denklem_tutuyor_mu(self) -> bool:
        # Kopya yoksa iki terim 0'dır (D-23, K-231).
        return (self.uretilen + self.kopya_uretilen
                == self.teslim + self.kopya_bastirilan + self.dusen_toplam
                + self.kuyrukta + self.ucusta)

    def kontrol(self) -> dict[str, object]:
        """Sonuç satırına yazılacak korunum raporu.

        İstisna fırlatmaz: denklem tutmuyorsa satır `korunum_tamam=False` ile
        işaretlenir ve analiz o satırı dışlar.
        """
        sag = (self.teslim + self.kopya_bastirilan + self.dusen_toplam
               + self.kuyrukta + self.ucusta)
        sol = self.uretilen + self.kopya_uretilen
        rapor = {
            "korunum_tamam": sol == sag,
            "uretilen": self.uretilen,
            "teslim": self.teslim,
            "dusen_toplam": self.dusen_toplam,
            "dusen": dict(self.dusen),
            "kuyrukta": self.kuyrukta,
            "ucusta": self.ucusta,
            "fark": sol - sag,
        }
        # Kopya kullanılmadıysa alan eklenmez, satırın biçimi değişmez (D-23,
        # K-231). Kopya varsa `dusen_toplam` eş düzeyindedir: eşi teslim
        # edilmiş paketin düşen eşi de sayılır. Paket düzeyindeki PDR paket
        # defterindedir.
        if self.kopya_uretilen:
            rapor["kopya_uretilen"] = self.kopya_uretilen
            rapor["kopya_bastirilan"] = self.kopya_bastirilan
        return rapor

    def mutabakat(self, kuyrukta_gercek: int, ucusta_gercek: int
                  ) -> dict[str, object]:
        """Defterin sayaçlarını gerçek paket sayılarıyla karşılaştırır.

        Korunum denklemi yalnız defterin kendi geçişlerinin tutarlılığını
        ölçer. Dolu kuyruğun reddettiği paket için `dus(...)` çağrılmazsa
        denklem yine tutar; o durum burada görünür. `kuyrukta` ve `ucusta`
        sayaçları kuyruklarda ve havada bulunan paket sayısına eşit olmalıdır.

        `kontrol()` gibi istisna fırlatmaz; koşu sonunda çağrılır ve sonuç
        satırına yazılır.
        """
        return {
            "mutabakat_tamam": (self.kuyrukta == kuyrukta_gercek
                                and self.ucusta == ucusta_gercek),
            "kuyrukta_defter": self.kuyrukta,
            "kuyrukta_gercek": kuyrukta_gercek,
            "ucusta_defter": self.ucusta,
            "ucusta_gercek": ucusta_gercek,
            "kuyruk_farki": self.kuyrukta - kuyrukta_gercek,
            "ucus_farki": self.ucusta - ucusta_gercek,
        }

    def _dogrula_negatif(self) -> None:
        if self.kuyrukta < 0 or self.ucusta < 0 or self.teslim < 0:
            raise KorunumHatasi(
                f"sayaç negatife düştü: kuyrukta={self.kuyrukta} "
                f"ucusta={self.ucusta} teslim={self.teslim}")
