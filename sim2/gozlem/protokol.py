"""Protokol arayüzü: simülatörün protokolden gördüğü yüzey.

`protokoller/` paketi `sim2/` dışındadır ve yalnız `gozlem/`i içe aktarabilir.
`kanal/`, `dunya/`, `olcum/` ve `Konfig`e erişim içe aktarma testiyle
engellenir.

Dört temel kanca vardır:

    sonraki_atlama(gozlem) -> Karar      kararın kendisi
    beacon_yuku(gozlem)    -> dict       beacon'da bayt bedeliyle taşınan bilgi
    beacon_alindi(...)                   komşudan gelen yükün işlenmesi
    teshis(dugum)          -> dict       yalnız sonuç satırına yazılır

Her kanca gözlem alır (K-131); protokol ölçtüğü gürültüyü beacon'a koyabilir,
zamanlayıcıyla örnekleyebilir. `sonraki_atlama` dışındaki çağrılarda
`Gozlem.paket` `None`dur.

`beacon_yuku` ve `teshis` çıktıları tip, boyut ve NaN için denetlenir
(`yuk.py`, `teshis.py`). Kancaların varsayılan gövdesi yoktur: eksik kanca
çağrı anında `AttributeError` verir.
"""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from sim2.gozlem.karar import Karar
from sim2.gozlem.pencere import Gozlem, PaketGorunumu

__all__ = ["Protokol", "KontrolluProtokol", "SonucBildirimliProtokol",
           "DuyanProtokol", "DUYULAN_TURLER", "KANCALAR"]

KANCALAR: tuple[str, ...] = (
    "sonraki_atlama", "beacon_yuku", "beacon_alindi", "teshis",
)


@runtime_checkable
class Protokol(Protocol):
    """Bir yönlendirme protokolünün simülatöre gösterdiği yüzey."""

    ad: str

    def sonraki_atlama(self, gozlem: Gozlem) -> Karar:
        """Bu paket şimdi kime gönderilsin?"""
        ...

    def beacon_yuku(self, gozlem: Gozlem) -> dict:
        """Beacon'a konacak alanlar; her biri bayt bedeli öder.

        Protokol kendi ölçtüğü gürültüyü ya da kuyruk doluluğunu buraya
        koyabilir. `gozlem.paket` `None`dur.
        """
        ...

    def beacon_alindi(self, gozlem: Gozlem, komsu: int,
                      yuk: tuple[tuple[str, object], ...]) -> None:
        """Komşudan beacon geldi. `yuk` dondurulmuş bir demettir.

        `gozlem.saat_s` alıcının kendi saatidir. Gönderenin saati ancak
        gönderen onu `beacon_yuku`na koyduysa gelir. Kanca niyet döndürmez,
        protokol yalnız kendi geçmişine kaydeder.
        """
        ...

    def teshis(self, dugum: int) -> dict:
        """Sonuç satırına yazılacak teşhis sayaçları; karara girmez. Sözleşmesi
        `teshis.py`de denetlenir."""
        ...


@runtime_checkable
class KontrolluProtokol(Protokol, Protocol):
    """Kontrol düzlemini kullanan protokol (K-112, `v2/13-KONTROL-DUZLEMI.md`).

    Beş kancanın hepsi ya da hiçbiri yazılır
    (`gozlem/kontrol.py::KONTROL_KANCALARI`). Her kanca bir niyet demeti
    döndürür (boşsa `()`).
    """

    def zamanlayicilar(self) -> dict:
        """Periyodik zamanlayıcıların ilanı: `{etiket: periyot_s}`, bir kez
        okunur."""
        ...

    def zamanlayici_doldu(self, gozlem: Gozlem, etiket: str) -> tuple:
        """İlan edilmiş periyodik zamanlayıcı doldu."""
        ...

    def uyandi(self, gozlem: Gozlem, etiket: str) -> tuple:
        """Bir `Uyandirma` niyeti doldu (dinamik zamanlayıcı)."""
        ...

    def kontrol_alindi(self, gozlem: Gozlem, gonderen: int, bicim: str,
                       yuk: tuple[tuple[str, object], ...],
                       yayin: bool) -> tuple:
        """Kontrol mesajı başarıyla alındı.

        Yayında her başarılı alıcı için ayrı, unicast'ta yalnız hedefte
        çağrılır. Çözülemeyen ya da başkasına adreslenmiş çerçeve buraya
        gelmez.
        """
        ...

    def iletim_basarisiz(self, gozlem: Gozlem, hedef: int | None,
                         tur: str) -> tuple:
        """MAC bir unicast çerçeveden vazgeçti (bağ kopması geri bildirimi).

        `tur` "veri" ya da "kontrol", `hedef` denenen komşudur. Başarıyı ve
        tekrar sayısını isteyen protokol `SonucBildirimliProtokol`ü de taşır
        (K-151).
        """
        ...


@runtime_checkable
class SonucBildirimliProtokol(Protokol, Protocol):
    """Her unicast sonucunu isteyen protokol (K-151).

    `son_iletim_sonucu` yalnız en son sonucu taşır, iki gözlem arasında kaç
    iletim olduğunu göstermez. Bağ kalitesini tekrar sayısından hesaplayan
    protokol bu kancayı kullanır. Bilgi gönderenin kendi MAC'inden gelir (`05`
    §3.1). İsteğe bağlıdır; taşımayan protokol çağrılmaz.
    """

    def iletim_sonucu(self, gozlem: Gozlem, hedef: int, basarili: bool,
                      tekrar: int, tur: str) -> None:
        """Bir unicast çerçevenin sonucu kesinleşti.

        `tekrar` ilk denemeden sonraki yeniden iletim sayısıdır (ilk denemede
        başarı 0, vazgeçmede yeniden deneme sınırı); `tur` "veri" ya da
        "kontrol". Niyet döndürmez. Başarısızlıkta `iletim_basarisiz`den önce
        çağrılır.
        """
        ...


# `cerceve_duyuldu`nun `tur` değerleri. `onay` veri çerçevesinin, `konay`
# kontrol çerçevesinin onayıdır.
DUYULAN_TURLER: tuple[str, ...] = ("veri", "onay", "beacon", "kontrol",
                                   "konay")


@runtime_checkable
class DuyanProtokol(Protokol, Protocol):
    """Çözülen her çerçeveyi isteyen protokol (`v2/15` B1, K-170).

    Gerçek bir telsiz çözdüğü her çerçevenin başlığını ve alınan gücünü (RSSI)
    sürücüye raporlar. Kulak misafiri dinleme ve paketin hangi komşudan geldiği
    bilgisi buradan gelir; komutun geri yolu bununla öğrenilir. İsteğe
    bağlıdır; taşımayan protokol çağrılmaz.
    """

    def cerceve_duyuldu(self, gozlem: Gozlem, gonderen: int, tur: str,
                        hedef: int | None, rssi_dbm: int,
                        paket: PaketGorunumu | None) -> None:
        """Bu düğüm bir çerçeveyi başarıyla çözdü.

          - `gonderen`: çerçeveyi gönderen komşu
          - `tur`: `DUYULAN_TURLER`den biri
          - `hedef`: çerçevenin adreslendiği düğüm (yayında `None`, onayda
            onaylanan gönderici)
          - `rssi_dbm`: ölçüm hatası eklenmiş alınan güç, tamsayı dBm
          - `paket`: yalnız veri çerçevesinde başlık görünümü

        Niyet döndürmez ve çerçeve işlenmeden önce çağrılır. `gozlem.paket`
        `None`dur. Karıştırıcı çerçeveleri bu kancaya gelmez.
        """
        ...


# Kanal doluluğu (K-179): protokol sınıfı isteğe bağlı `kanal_dolulugu_ister:
# bool` özniteliğiyle `Gozlem.mesgul_sure_s`i ister.

# Veri başlığı (K-151): protokol sınıfı isteğe bağlı `veri_baslik_bayt: int`
# özniteliğiyle her veri paketine eklediği yönlendirme başlığının boyunu
# bildirir (yoksa 0). Simülatör veri çerçevesini o kadar uzatır ve baytı
# yönlendirme ek yüküne sayar. AODV, AOMDV, OLSR ve OLSRv2 ayrı bir başlık
# eklemez; JarmRout DSR kaynak rotası başlığını bildirir (K-232).
