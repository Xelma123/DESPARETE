"""
KR-2 · K-257 (2 Aralık 2026) — birincil metrik yalnız telemetri.

🔴 ORTAK SORU: yön ayrımı ölçüm aracına eklenirken eski hiçbir alan değişti
mi, ve sınıf başına açık dönem oranı iki gerçeklemede (satırın evre
sözlüğü ↔ `analiz/satir.py`'nin ham listesi) TAM aynı mı? Sentetik
defterlerle çalışır; simülatör koşturmaz. Gerçek satırlardaki denetim
regresyonla yapılır (`arsiv/teshis/faz6_kr2_yon_2026-12-02/`).
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

KOK = Path(__file__).resolve().parent.parent
if str(KOK) not in sys.path:
    sys.path.insert(0, str(KOK))

from analiz.istatistik import AnalizHatasi  # noqa: E402
from analiz.satir import (BIRINCIL_SINIF, donem_pdr, donem_sayim,  # noqa: E402
                          ham_denetimi)
from sim2.olcum.evre import evre_sozlugu  # noqa: E402
from sim2.olcum.paket_defteri import PaketDefteri, SinifGorunumu  # noqa: E402
from sim2.olcum.rota_olaylari import RotaDefteri  # noqa: E402

BAS, ACILMA, BITIS = 50.0, 150.0, 320.0
CIZELGE = (15.0, 15.0)
# İki telemetri akışı (geçide), bir komut akışı (geçitten) — yere toplama.
AKIS = {1: "telemetri", 2: "telemetri", 9: "komut"}


def _acikta(t: float) -> bool:
    if t < ACILMA:
        return False
    return ((t - ACILMA) % sum(CIZELGE)) < CIZELGE[0]


def _defter() -> PaketDefteri:
    """Telemetri açık dönemde yarı yarıya, komut açık dönemde hiç ulaşmaz;
    sessiz dönemde ve karıştırıcıdan önce hepsi ulaşır. Bir koşu başlangıcı
    paketi (40 s) pencerenin dışındadır."""
    d = PaketDefteri(pencere_bas_s=BAS, pencere_bitis_s=BITIS)
    kimlik = 0
    t = 40.0
    while t < BITIS:
        for akis in (1, 2, 9):
            if akis == 9 and int(t * 4) % 8:
                continue                     # komut seyrek: 0,5 pkt/s
            kimlik += 1
            d.dogdu(kimlik, akis, t)
            if not _acikta(t):
                d.teslim_edildi(kimlik, t + 0.01)
            elif akis != 9 and kimlik % 2:
                d.teslim_edildi(kimlik, t + 0.4)
        t += 0.25
    return d


def _satir(d: PaketDefteri, akis=AKIS) -> dict:
    metrik = evre_sozlugu(d, RotaDefteri(), BAS, ACILMA, BITIS,
                          cizelge=CIZELGE, akis_siniflari=akis)
    return {"kapsam": {"olcum_penceresi_s": [BAS, BITIS]},
            "konfig": {"karistirici_baslangic_s": ACILMA},
            "metrikler": metrik, "ham": d.ham_sozluk(akis)}


def test_K257_ham_sozluk_ESKI_ALANLAR_BIREBIR_yeni_alanlar_HIZALI():
    d = _defter()
    eski, yeni = d.ham_sozluk(), d.ham_sozluk(AKIS)
    for ad in eski:
        if ad not in ("dogum_akis_kimlikleri", "akis_siniflari"):
            assert eski[ad] == yeni[ad], ad
    # Eşler arası desen: harita yok → yeni alanlar `None`.
    assert eski["dogum_akis_kimlikleri"] is None
    assert eski["akis_siniflari"] is None
    assert yeni["akis_siniflari"] == {"komut": (9,), "telemetri": (1, 2)}
    assert len(yeni["dogum_akis_kimlikleri"]) == len(yeni["dogum_s"])
    assert sorted(zip(yeni["dogum_s"], yeni["dogum_akis_kimlikleri"])) == \
        sorted((t, a) for _, a, t in d.dogumlar())


def test_K257_SinifGorunumu_suzer_ve_SIRAYI_korur():
    d = _defter()
    g = SinifGorunumu(d, frozenset({9}))
    assert g.dogumlar() == tuple(u for u in d.dogumlar() if u[1] == 9)
    assert g.kayitlar(True) == tuple(t for t in d.kayitlar(True)
                                     if t.akis_kimligi == 9)
    assert all(t.akis_kimligi == 9 for t in g.kayitlar())


def test_K257_evre_SINIF_ORANLARI_toplamla_tutarli_oteki_metrikler_DEGISMEZ():
    d = _defter()
    s = evre_sozlugu(d, RotaDefteri(), BAS, ACILMA, BITIS, cizelge=CIZELGE,
                     akis_siniflari=AKIS)
    eski = evre_sozlugu(d, RotaDefteri(), BAS, ACILMA, BITIS,
                        cizelge=CIZELGE)
    # Sınıfsız çağrı birebir eskisi; sınıflı çağrı yalnız alan ekler.
    for ad, v in eski.items():
        assert s[ad] == v, ad
    yeni = set(s) - set(eski)
    assert yeni == {f"pdr_{d_}_{c}{n}" for d_ in ("acik", "sessiz")
                    for c in ("telemetri", "komut") for n in ("", "_n")}
    for donem in ("acik", "sessiz"):
        n = s[f"pdr_{donem}_n"]
        nt, nk = s[f"pdr_{donem}_telemetri_n"], s[f"pdr_{donem}_komut_n"]
        assert nt + nk == n
        pay = round(s[f"pdr_{donem}"] * n)
        assert round(s[f"pdr_{donem}_telemetri"] * nt) + \
            round(s[f"pdr_{donem}_komut"] * nk) == pay
    # Kurgunun cevabı önceden bilinir: açık dönemde komut hiç ulaşmaz,
    # telemetrinin yarısı ulaşır; sessiz dönemde hepsi ulaşır.
    assert s["pdr_acik_komut"] == 0.0
    assert s["pdr_acik_telemetri"] == pytest.approx(0.5, abs=0.02)
    assert s["pdr_sessiz_telemetri"] == 1.0 and s["pdr_sessiz_komut"] == 1.0


def test_K257_IKI_GERCEKLEME_tam_esit_ve_ham_denetimi_tutar():
    satir = _satir(_defter())
    m = satir["metrikler"]
    for sinif in ("telemetri", "komut"):
        assert donem_pdr(satir, True, sinif=sinif) == m[f"pdr_acik_{sinif}"]
        assert donem_pdr(satir, False, sinif=sinif) == \
            m[f"pdr_sessiz_{sinif}"]
    d = ham_denetimi(satir)
    for ad in ("pdr_acik", "pdr_sessiz", "pdr_acik_telemetri",
               "pdr_acik_komut", "pdr_sessiz_telemetri", "pdr_sessiz_komut"):
        assert d[ad][2] is True, ad
    assert BIRINCIL_SINIF == "telemetri"


def test_K257_gecikme_tavani_SINIFLA_birlikte_calisir():
    satir = _satir(_defter())
    teslim, dogan = donem_sayim(satir, True, sinif="telemetri")
    tavanli, dogan2 = donem_sayim(satir, True, None, 0.2, sinif="telemetri")
    assert dogan2 == dogan and tavanli == 0 < teslim   # açıkta gecikme 0,4 s
    assert donem_sayim(satir, True, None, 5.0, sinif="telemetri") == \
        (teslim, dogan)


def test_K257_sinifsiz_cagri_BUGUNKU_tanim_ve_haritasiz_satirda_HATA():
    d = _defter()
    yonlu, yonsuz = _satir(d), _satir(d, akis=None)
    # Bütün trafik (ön-kayıtlı ikincil) iki satırda da aynı ve satırınkine eşit.
    assert donem_pdr(yonlu, True) == donem_pdr(yonsuz, True) == \
        yonsuz["metrikler"]["pdr_acik"]
    assert "pdr_acik_telemetri" not in yonsuz["metrikler"]
    # Yön ayrımı olmayan satırdan birincil metrik HESAPLANMAZ — sessizce
    # bütün trafiğe düşmek, metriği fark edilmeden eski tanıma çevirirdi.
    with pytest.raises(AnalizHatasi):
        donem_sayim(yonsuz, True, sinif="telemetri")
    with pytest.raises(AnalizHatasi):
        donem_sayim(yonlu, True, sinif="yok_boyle_sinif")
