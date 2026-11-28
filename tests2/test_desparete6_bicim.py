"""DESPARETE 6 · ortak biçim (`protokoller/desparete6_bicim.py`): değerler
`v2/bilesen/00-DIZIN.md`'nin değer tablosuyla birebir (ad ve sayı), bayrakların
etkin hâlleri, ortak birimler (`00-DIZIN` "Ortak birimler")."""

from __future__ import annotations

import math
import re
from dataclasses import replace
from pathlib import Path

import pytest

from protokoller.desparete6_bicim import (
    BITSIZ, GONDERICISIZ, HARICSIZ, INF, KATMANSIZ, MALIYET_SONSUZ,
    MALIYET_TAVAN, PROFILLER, TAM, Bayraklar, Degerler, aralikta,
    kesisim_suresi, maliyet_tamsayi, maliyet_topla, sira_artir, sira_farki,
    sira_yeni_mi, ust_ile_kes)

KOK = Path(__file__).resolve().parent.parent


def _dizin_degerleri() -> dict[str, float]:
    """`00-DIZIN`'in "Değerler (tek yer)" tablosu: ad → sayı. Bir satırda
    birden çok ad varsa sayılar sırasıyla eşlenir."""
    metin = (KOK / "v2" / "bilesen" / "00-DIZIN.md").read_text(encoding="utf-8")
    bolum = metin.split("## Değerler (tek yer)")[1].split("## Bayraklar")[0]
    cikti: dict[str, float] = {}
    for satir in bolum.splitlines():
        if not satir.startswith("| `"):
            continue
        hucre = [h.strip() for h in satir.strip().strip("|").split("|")]
        adlar = re.findall(r"`([A-Z][A-Z0-9_]+)`", hucre[0])
        sayilar = [float(x.replace(",", "."))
                   for x in re.findall(r"\d+(?:,\d+)?", hucre[1])]
        if adlar == ["MALIYET_BIRIM"]:          # "1 ETX = 64 birim"
            sayilar = sayilar[-1:]
        if adlar == ["ILAN_ESIGI"]:             # "%15"
            sayilar = [sayilar[0] / 100.0]
        assert len(sayilar) >= len(adlar), satir
        for ad, deger in zip(adlar, sayilar):
            assert ad not in cikti, f"{ad} dizinde iki kez"
            cikti[ad] = deger
    return cikti


def test_degerler_dizinin_tablosuyla_birebir():
    """`18` §1.4 sözleşme 3: her değer tek yerde. Kod dizinin 54 değerini
    aynı adla ve aynı sayıyla taşır; fazlası ya da eksiği yok."""
    dizin = _dizin_degerleri()
    assert len(dizin) == 54
    d = Degerler()
    assert set(Degerler.adlar()) == set(dizin)
    for ad, beklenen in dizin.items():
        assert getattr(d, ad) == pytest.approx(beklenen), ad
    assert d.SELAM_ARASI_EN_AZ == d.I_MIN


def test_degerler_bozuk_girdiyi_reddeder():
    for bozuk in ({"N_SELAM": 0}, {"T_SILME": -1.0}, {"I_MIN": math.inf},
                  {"N_SELAM": 16.5}, {"I_MAX": 0.25},
                  {"SELAM_SAKLA": 8}, {"SURE_ISTEK_PAYI": 3.5}):
        with pytest.raises(ValueError):
            Degerler(**bozuk)
    assert replace(Degerler(), DUZ_S=3.0).DUZ_S == 3.0


def test_bayraklar_grup_kapaliyken_alt_bayraklar_etkisiz():
    """`00-DIZIN` bayrak tablosu, B2 §10: grup kapalıyken alt bayraklar
    etkisizdir; B4 §10: `ilan_omru` kapalıyken 4a da çalışmaz."""
    assert TAM.bit_etkin and TAM.gonderici_etkin and TAM.haric_etkin
    assert TAM.katman_etkin and TAM.sure_istegi_etkin
    assert not (KATMANSIZ.katman_etkin or KATMANSIZ.bit_etkin
                or KATMANSIZ.gonderici_etkin or KATMANSIZ.haric_etkin)
    # Kapı kolunda genel mekanizmalar açık (`06` §0.4.5).
    assert KATMANSIZ.veri_yok and KATMANSIZ.bekletme and KATMANSIZ.ilan_omru
    assert not BITSIZ.bit_etkin and BITSIZ.gonderici_etkin
    assert not GONDERICISIZ.gonderici_etkin and GONDERICISIZ.bit_etkin
    assert not HARICSIZ.haric_etkin and HARICSIZ.bit_etkin
    assert not Bayraklar(ilan_omru=False).sure_istegi_etkin
    assert set(PROFILLER) == {"tam", "katmansiz", "bitsiz", "gondericisiz",
                              "haricsiz"}
    assert len(Bayraklar.adlar()) == len(TAM.degerler()) == 11
    with pytest.raises(ValueError):
        Bayraklar(bekletme=1)


def test_sira_numarasi_moduler():
    assert sira_farki(0, 65535) == 1
    assert sira_farki(65535, 0) == -1
    assert sira_farki(5, 5) == 0
    assert sira_farki(32767, 0) == 32767
    assert sira_farki(32768, 0) == -32768
    assert sira_artir(65535) == 0
    assert sira_artir(65530, 10) == 4
    assert sira_yeni_mi(0, 65535) and not sira_yeni_mi(65535, 0)
    assert not sira_yeni_mi(7, 7)


def test_maliyetin_tamsayi_bicimi_ve_toplami():
    """B3 kural 2 · B4 kural 2."""
    assert maliyet_tamsayi(1.1, 64) == 71          # ⌈70,4⌉ (B3 §12)
    assert maliyet_tamsayi(1.6, 64) == 103
    assert maliyet_tamsayi(1.0, 64) == 64
    assert maliyet_tamsayi(1.0 + 1e-15, 64) == 64  # kayan nokta artığı
    assert maliyet_tamsayi(INF, 64) == MALIYET_SONSUZ == 0xFFFF
    assert maliyet_tamsayi(1e9, 64) == MALIYET_TAVAN == 0xFFFE
    assert maliyet_topla(71, 77) == 148
    assert maliyet_topla(0xFFF0, 0x20) == MALIYET_TAVAN
    assert maliyet_topla(MALIYET_SONSUZ, 0) == MALIYET_SONSUZ
    assert maliyet_topla(64, MALIYET_SONSUZ) == MALIYET_SONSUZ


def test_araliklar():
    """B1 kural 10 (kapalı aralık, bitişi ∞ olabilir), B1 kural 12 ve B4
    kural 4'ün hariç süresi (birleşim), B3 kural 9'un üst süresi."""
    a = ((10.0, 20.0), (30.0, INF))
    assert aralikta(10.0, a) and aralikta(20.0, a) and aralikta(1e6, a)
    assert not aralikta(25.0, a) and not aralikta(9.999, a)
    assert not aralikta(5.0, ())
    assert kesisim_suresi(0.0, 40.0, a) == pytest.approx(20.0)
    assert kesisim_suresi(15.0, 16.0, a) == pytest.approx(1.0)
    # Çakışan aralıklar bir kez sayılır.
    assert kesisim_suresi(0.0, 100.0, ((10.0, 30.0), (20.0, 40.0),
                                       (50.0, 55.0))) == pytest.approx(35.0)
    assert kesisim_suresi(5.0, 5.0, a) == 0.0
    assert kesisim_suresi(0.0, 5.0, ()) == 0.0
    assert ust_ile_kes(((0.0, INF), (100.0, 110.0)), 30.0) == (
        (0.0, 30.0), (100.0, 110.0))
