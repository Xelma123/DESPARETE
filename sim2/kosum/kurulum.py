"""Kurulum: bir koşunun bütün parçalarını `Konfig` ve tohumdan kurar.

Yerleşim, mobilite, saat, trafik ve beacon fazı kurulumda çekilir. Koşu
sırasında yalnız durumsuz hash alanları (kanal kararı, gölgeleme, sönümleme,
karıştırıcı) ve düğüm alt akışları (`mac_geri_cekilme`, `protokol_kesif`)
kullanılır. Aynı tohumda her protokol aynı dünyayı, trafiği ve saatleri görür.

Her akış kendi adından tohumlandığı için bileşenlerin kurulum sırası çekimleri
etkilemez (`test_yapilandirma.py`).
"""

from __future__ import annotations

from dataclasses import dataclass

from sim2.ag.kuyruk import Kuyruk
from sim2.ag.paket import PaketSayaci
from sim2.ag.trafik import TrafikUreteci
from sim2.cekirdek.degismezler import dogrula
from sim2.cekirdek.korunum import KorunumDefteri
from sim2.cekirdek.olaylar import OlayKuyrugu
from sim2.cekirdek.rng import Akislar
from sim2.cekirdek.saat import Saatler
from sim2.cekirdek.sayaclar import Sayaclar
from sim2.dunya.topoloji import Topoloji, topoloji_kur
from sim2.kanal.cerceve import Cerceve, cerceve_kur
from sim2.kanal.kanal import Kanal
from sim2.kanal.yayilim import ISIK_HIZI
from sim2.kosum.kayip import olum_anlari
from sim2.mac.dcf import DcfZamanlari
from sim2.olcum.kayip_yeri import KayipYeri
from sim2.olcum.paket_defteri import PaketDefteri
from sim2.olcum.rota_olaylari import RotaDefteri
from sim2.yapilandirma.konfig import Konfig

__all__ = ["Kurulum", "kurulum_yap", "duyma_turetimi"]


def duyma_turetimi(konfig: Konfig, beacon: Cerceve,
                   menzil_m: float | None = None) -> tuple[float, float]:
    """`(duyanlar_menzili_m, maks_gecikme_s)` (K-183).

    `Kurulum`u elle kuran kalibrasyon araçları da (Li zinciri, iki çift) bunu
    çağırır. Duyma menzili girişim menzilinden türer; işlem kazancı açıkken
    önbelge Eb/N0 çarpanıyla `çarpan^(1/α)` genişler. `menzil_m` verilirse o
    kullanılır. En uzak tek yön gecikmesi yalnız yayılım gecikmesi açıkken
    sıfırdan büyüktür.
    """
    if menzil_m is None:
        menzil_m = konfig.girisim_menzili_m * (
            beacon.onbelge_ebn0_carpani ** (1.0 / konfig.yol_kaybi_usteli))
    return menzil_m, (menzil_m / ISIK_HIZI if konfig.yayilim_gecikmesi
                      else 0.0)


@dataclass(frozen=True, slots=True)
class Kurulum:
    """Bir koşunun bütün parçaları."""

    konfig: Konfig
    akislar: Akislar
    topoloji: Topoloji
    saatler: Saatler
    kanal: Kanal
    trafik: TrafikUreteci
    olaylar: OlayKuyrugu
    sayaclar: Sayaclar
    korunum: KorunumDefteri
    paket_defteri: PaketDefteri
    rota_defteri: RotaDefteri
    paket_sayaci: PaketSayaci
    kuyruklar: tuple[Kuyruk, ...]
    beacon_fazlari: tuple[float, ...]
    veri_cercevesi: Cerceve
    onay_cercevesi: Cerceve
    beacon_cercevesi: Cerceve
    zamanlar: DcfZamanlari
    # Kimin kimi duyduğu: geometrik girişim menzili.
    duyanlar_menzili_m: float
    # Yayılım gecikmesi açık mı ve en uzak duyma mesafesinin tek yön gecikmesi
    # (K-175).
    yayilim_gecikmeli: bool
    maks_gecikme_s: float
    # Düğüm başına ölüm anı (`None` = ölmez) (K-180).
    olum_anlari: tuple
    # Yere toplamada düşüşlerin geçide mesafesi (`v2/07` §18 Y4); eşler arası
    # desende `None`.
    kayip_yeri: KayipYeri | None

    @property
    def dugum_sayisi(self) -> int:
        return self.konfig.dugum_sayisi


def kurulum_yap(konfig: Konfig, tohum: int | None = None) -> Kurulum:
    """`Konfig` ve tohumdan koşulmaya hazır bir dünya kurar.

    `tohum` verilirse `konfig.tohum` ile aynı olmalıdır; sonuç satırına
    `Konfig`teki yazılır.
    """
    dogrula(tohum is None or tohum == konfig.tohum,
            "tohum `Konfig`ten gelir; ayrı bir tohum vermek sonuç satırındaki "
            "tohumu yalancı yapardı")
    akislar = Akislar(konfig.tohum)

    topoloji = topoloji_kur(konfig, akislar)
    saatler = Saatler(dugum_sayisi=konfig.dugum_sayisi,
                      ofset_araligi_s=konfig.saat_ofset_araligi_s,
                      sapma_ppm=konfig.saat_sapma_ppm,
                      senkron=konfig.saat_senkron, akislar=akislar)
    kanal = Kanal(konfig, topoloji)
    trafik = TrafikUreteci(konfig, akislar)

    # Beacon fazı düğüm başınadır, hepsi aynı anda yayın yapmasın.
    r_faz = akislar["beacon_faz"]
    beacon_fazlari = tuple(r_faz.uniform(0.0, konfig.beacon_araligi_s)
                           for _ in range(konfig.dugum_sayisi))

    veri = cerceve_kur(konfig, "veri")
    onay = cerceve_kur(konfig, "onay")
    beacon = cerceve_kur(konfig, "beacon")
    duyanlar_menzili_m, maks_gecikme_s = duyma_turetimi(konfig, beacon)

    return Kurulum(
        konfig=konfig, akislar=akislar, topoloji=topoloji, saatler=saatler,
        kanal=kanal, trafik=trafik, olaylar=OlayKuyrugu(),
        sayaclar=Sayaclar(), korunum=KorunumDefteri(),
        paket_defteri=PaketDefteri(pencere_bas_s=konfig.olcum_penceresi[0],
                                   pencere_bitis_s=konfig.olcum_penceresi[1]),
        rota_defteri=RotaDefteri(), paket_sayaci=PaketSayaci(),
        kuyruklar=tuple(Kuyruk(konfig.kuyruk_kapasitesi)
                        for _ in range(konfig.dugum_sayisi)),
        beacon_fazlari=beacon_fazlari,
        veri_cercevesi=veri, onay_cercevesi=onay, beacon_cercevesi=beacon,
        zamanlar=DcfZamanlari.kur(konfig, veri, onay),
        # Menzil tanımı gereği bu mesafede alınan güç gürültü tabanına eşittir;
        # ötesinde SINR ≤ 0 dB ve önbelge PER'i ≈ 1'dir, dışarıda kalanlar
        # çerçeveyi zaten çözemezdi. Taşıyıcı dinleme ve alım denemesi kümesi
        # geometriktir; gölgeleme sınırı ±3 dB bulanıklaştırır (mesafede ±%26,
        # kapsam belgesinde). İşlem kazancında (K-173) önbelge Eb/N0 = SNR ·
        # çarpan (×22) olduğu için menzil çarpan^(1/α) kadar genişler (α = 2'de
        # ×4,69).
        duyanlar_menzili_m=duyanlar_menzili_m,
        yayilim_gecikmeli=konfig.yayilim_gecikmesi,
        olum_anlari=olum_anlari(konfig),
        maks_gecikme_s=maks_gecikme_s,
        kayip_yeri=(KayipYeri(konfig.nominal_bag_m)
                    if konfig.yere_toplama else None),
    )
