"""Tehdit senaryosu aileleri: karıştırıcı kümesinin tanımı.

Şartname `v2/07-SIMULATOR-TASARIMI.md` §05.3.1 ve §18 Y5; kararlar `v2/04`
K-119. Karıştırıcı sınıfları `kanal/karistirici.py`dedir.

`Konfig.tehdit_senaryosu` senaryo adına girmez: sinyal sınıfı senaryo adından,
kümenin biçimi bu eksenden gelir. `tekli_merkez` tanım üretmez, tek merkez
karıştırıcı kurulur.

Yerler eşit aralık ve simetriden türer:

    aile           K  platform   yer (alan oranı)                 yayın
    tekli_merkez   1  sabit      alan merkezi, sürünün orta       sürekli
                                 irtifası (yer-hava kanalı yok)
    cephe_hatti    3  sabit yer  x = 1, y = (2i+1)/6              sürekli
    derin_sizma    1  araç       merkezden batıya, yalnız         yay-sus-taşın
                                 susarken
    hedef_koruma   2  sabit yer  x = 0,75, y = (2i+1)/4           sürekli
    hava_eslik     1  hava       kuzeye; karıştırılmış evrenin    sürekli
                                 ortasında alan merkezinden geçer

Geçit batı kenarındadır; geçit merkezdeyse ve eşler arası desende de aynı
yerler kullanılır.

Toplam ortalama yayılan güç her ailede eşittir: üye güç payı = 1 / (K × açık
oranı). Sınıf içindeki darbe telafisi bunun altında ayrıca uygulanır. ρ her
ailede bir sonuçtur.

Araç hızı 60 km/h, hava platformu 200 km/h'dir (köken defteri). 350 s'lik
koşuda derin sızma aracı yaklaşık 1,6 km (yalnız sessiz dönemlerde), hava eşlik
yaklaşık 19 km yol alır.
"""

from __future__ import annotations

import math

from sim2.kanal.karistirici import KaristiriciTanimi, Yayin, Yorunge
from sim2.yapilandirma.konfig import Konfig

__all__ = ["tehdit_tanimlari", "en_buyuk_hiz_ms"]


def _olcekli_hiz_ms(konfig: Konfig, gercek_kmh: float) -> float:
    """Gerçek hızı (km/h) ölçekli çerçevede m/s'ye çevirir. Zaman ölçeklenmez.
    """
    return gercek_kmh / 3.6 / konfig.olcek


def _guc_payi(uye_sayisi: int, yayin: Yayin) -> float:
    """1 / (K × açık oranı): ailenin toplam ortalama gücü tek merkezinkine eşit
    olur."""
    oran = (1.0 if yayin.duzen == "surekli"
            else yayin.acik_s / (yayin.acik_s + yayin.sessiz_s))
    return 1.0 / (uye_sayisi * oran)


def tehdit_tanimlari(konfig: Konfig) -> tuple[KaristiriciTanimi, ...] | None:
    """Ailenin üye tanımları; `tekli_merkez` için `None`."""
    aile = konfig.tehdit_senaryosu
    if aile == "tekli_merkez":
        return None
    if aile == "cephe_hatti":
        yayin = Yayin()
        return tuple(KaristiriciTanimi(
            platform="sabit_yer",
            yorunge=Yorunge(baslangic=(1.0, (2 * i + 1) / 6)),
            yayin=yayin, guc_payi=_guc_payi(3, yayin)) for i in range(3))
    if aile == "hedef_koruma":
        # Yayın süreklidir (K-127). Görev çevrimli yayında eşit ortalama güç
        # payı açıkken tepe gücü iki katına çıkarıyor ve 30 tohumun 2'sinde ağı
        # bölüyordu; sürekli yayında bölünme 0/30, ρ 0,240.
        yayin = Yayin()
        return tuple(KaristiriciTanimi(
            platform="sabit_yer",
            yorunge=Yorunge(baslangic=(0.75, (2 * i + 1) / 4)),
            yayin=yayin, guc_payi=_guc_payi(2, yayin)) for i in range(2))
    if aile == "derin_sizma":
        yayin = Yayin(duzen="yay_sus_tasin", acik_s=konfig.tehdit_acik_s,
                      sessiz_s=konfig.tehdit_sessiz_s)
        return (KaristiriciTanimi(
            platform="arac",
            yorunge=Yorunge(baslangic=(0.5, 0.5), tur="sessizde",
                            hiz_ms=_olcekli_hiz_ms(
                                konfig, konfig.tehdit_arac_hiz_kmh),
                            yon_rad=math.pi),              # geçide, batıya
            yayin=yayin, guc_payi=_guc_payi(1, yayin)),)
    if aile == "hava_eslik":
        hiz = _olcekli_hiz_ms(konfig, konfig.tehdit_hava_hiz_kmh)
        # Karıştırılmış evrenin ortasında alan merkezinin üstünde olur.
        t_orta = 0.5 * (konfig.karistirici_baslangic_s + konfig.olcum_bitis_s)
        yayin = Yayin()
        return (KaristiriciTanimi(
            platform="hava",
            yorunge=Yorunge(
                baslangic=(0.5, 0.5 - hiz * t_orta / konfig.alan_boy_m),
                tur="dogrusal", hiz_ms=hiz, yon_rad=math.pi / 2),  # kuzeye
            yayin=yayin, guc_payi=_guc_payi(1, yayin)),)
    raise ValueError(f"tanımı olmayan tehdit senaryosu: {aile!r}")


def en_buyuk_hiz_ms(konfig: Konfig) -> float:
    """En hızlı üyenin ölçekli hızı (kâhin tazelemesi için); sabit ailede 0."""
    if konfig.karistirici_sinifi == "yok":
        return 0.0
    tanimlar = tehdit_tanimlari(konfig)
    if tanimlar is None:
        return 0.0
    return max(t.yorunge.hiz_ms for t in tanimlar)
