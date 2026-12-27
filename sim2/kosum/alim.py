"""Alım: çerçevenin bir düğüme ulaşması ve bitmesi."""

from __future__ import annotations

from sim2.kanal.girisim import Iletim
from sim2.kosum import kontrol
from sim2.kosum.gonderim import alim_say
from sim2.kosum.teslim import onay_alindi, veri_alindi

__all__ = ["cerceve_geldi", "cerceve_bitti"]


def cerceve_geldi(kosu, n: int, iletim: Iletim, yuk) -> None:
    d = kosu.dugumler[n]
    if d.olu:
        return                                  # telsiz kapalı
    t = kosu.olaylar.simdi
    d.mesgul_guncelle(t)                    # durum değişmeden önce
    yeni, ezilen = d.alici.cerceve_geldi(iletim, t)
    alim_say(kosu, yeni)
    alim_say(kosu, ezilen)
    # Güç kipi (K-174): önbelge kilitlendiyse ya da toplam enerji ED eşiğini
    # aştıysa geri çekilme donar. Geometrik kipte bunu `gonder` yapar.
    if d.guc_kipi and d.kanal_mesgul_mu(t):
        kosu.dondur(d, t)


def cerceve_bitti(kosu, n: int, iletim: Iletim, yuk) -> None:
    d = kosu.dugumler[n]
    if d.olu:
        return                                  # telsiz kapalı
    t = kosu.olaylar.simdi
    d.mesgul_guncelle(t)                    # durum değişmeden önce
    sonuc = d.alici.cerceve_bitti(iletim, t)
    alim_say(kosu, sonuc)
    if sonuc is not None and sonuc.sebep == "alim_red_per":
        d.phy_hata_say()                    # kilitlendi ama gövde çözülemedi
    if sonuc is None or not sonuc.basarili:
        return
    d.alim_kaydet(iletim.cerceve.bayt)
    tip, bilgi = yuk
    # Önce sürücü çerçeveyi raporlar, sonra üst katman işler (`v2/15` B1).
    kontrol.cerceve_duyuldu(kosu, d, iletim.gonderen, tip, bilgi, sonuc.guc_w)
    if tip == "beacon":
        d.beacon_isle(iletim.gonderen, bilgi, t)
    elif tip == "onay":
        onay_alindi(kosu, n, bilgi)
    elif tip == "veri":
        veri_alindi(kosu, d, iletim.gonderen, bilgi)
    else:
        kontrol.cerceve_alindi(kosu, d, iletim.gonderen, tip, bilgi)
