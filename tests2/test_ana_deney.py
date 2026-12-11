"""
Ana deneyin koşum ve analiz hattı — `kalibrasyon/ana_deney_kosum.py` ve
`analiz/ana_deney.py` (K-272'nin "görülen teknik eksik"i).

Sınanan: plan `v2/12` §3 ile aynı; konfig ölçüm aracının yolu (referans
dünyada); saklanan satır doğrudan koşuyla birebir ve ölçüm aracıyla aynı
deney; biten koşu atlanır, hata kaydı kendiliğinden yeniden koşulmaz,
kesilen koşu sürer; havuzla ve dondurulmuş kopyadan koşar; ana deney
tohumları bayraksız reddedilir; denetim bütünlük sorununu yakalar ve sonuç
basmaz; analiz ana deneyde ara analiz yapmaz, test dünyasında uçtan uca
çalışır ve geçersiz koşuyu eşleriyle dışlar.

Küçük test dünyası (`--mod test`): eski dünya, `test_kosum.KUCUK`, durağan,
8 s — koşu başına birkaç saniye. Ana deney tohumları hiçbir testte koşulmaz.
"""

from __future__ import annotations

import gzip
import json
import math
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

KOK = Path(__file__).resolve().parent.parent
if str(KOK) not in sys.path:
    sys.path.insert(0, str(KOK))

from analiz import ana_deney as A  # noqa: E402
from analiz.istatistik import AnalizHatasi  # noqa: E402
from sim2.cekirdek.degismezler import DegismezHatasi  # noqa: E402

HATA = (AnalizHatasi, DegismezHatasi)
_DUNYA_ORTAMLARI = ("DESPARETE_ALAN_M", "DESPARETE_DUGUM",
                    "DESPARETE_EK_KAYIP_DB")


def _sessiz(*_):
    return None


@pytest.fixture
def dunya(monkeypatch):
    """Koşum `DESPARETE_DUNYA`yı yazar; test bitince eski hâline döner."""
    monkeypatch.setenv("DESPARETE_DUNYA", "olcek_1_50")
    for ad in _DUNYA_ORTAMLARI:
        monkeypatch.delenv(ad, raising=False)


@pytest.fixture(scope="module")
def test_dizini(tmp_path_factory):
    """Planın 14 (hücre, kol) çifti × iki geliştirme tohumu, test
    dünyasında, aynı süreçte."""
    from kalibrasyon.ana_deney_kosum import kos
    dizin = tmp_path_factory.mktemp("ana_deney_test")
    with pytest.MonkeyPatch.context() as mp:
        mp.setenv("DESPARETE_DUNYA", "olcek_1_50")
        for ad in _DUNYA_ORTAMLARI:
            mp.delenv(ad, raising=False)
        cikis = kos([1003, 1004], isci=0, dizin=dizin, mod="test",
                    yaz=_sessiz)
    assert cikis == 0
    return dizin


def _kopyala(kaynak: Path, hedef: Path) -> Path:
    shutil.copytree(kaynak, hedef)
    return hedef


def _yeniden_yaz(yol: Path, degistir) -> None:
    with gzip.open(yol, "rt", encoding="utf-8") as f:
        kayit = json.load(f)
    degistir(kayit)
    A.gz_yaz(yol, json.dumps(kayit, ensure_ascii=False))


# ------------------------------------------------------------------ plan
def test_PLAN_v2_12_ile_AYNI():
    """`v2/06` §1 ve `v2/12` §3: birincil 5 kol (dört protokol ve kâhin) ·
    ikiz 4 · dayanıklılık 4 · Aile 3'te yalnız kapı kolu, birincilde (K-267)
    → 14 × 40 = 560 koşu; kâhin yalnız birincilde (K-275). Hücreler `v2/06`
    §0.4.4–§0.4.5; eşikler K-261."""
    assert list(A.ANA_DENEY_TOHUMLARI) == list(range(2000, 2040))
    cift = A.secim()
    assert len(cift) == 14 and len(cift) * len(A.ANA_DENEY_TOHUMLARI) == 560
    assert [h for h, k in cift if k == A.KAPI_KOLU] == ["birincil"]
    assert [h for h, k in cift if k == A.KAHIN] == ["birincil"]
    assert set(A.PLAN["birincil"]) == {*A.RAKIPLER, A.OZGUN, A.KAPI_KOLU,
                                       A.KAHIN}
    for h in ("ikiz", "dayaniklilik"):
        assert set(A.PLAN[h]) == {*A.RAKIPLER, A.OZGUN}
    for h, k in (("ikiz", A.KAPI_KOLU), ("ikiz", A.KAHIN),
                 ("dayaniklilik", A.KAHIN)):
        assert A.secim([h], [k]) == []
    b, i, d = (A.HUCRELER[x] for x in ("birincil", "ikiz", "dayaniklilik"))
    assert (b.senaryo, dict(b.konfig_farki), b.cizelge_s) == (
        "formasyon-surekli", {"tehdit_senaryosu": "derin_sizma"},
        (15.0, 15.0))
    assert (i.senaryo, i.konfig_farki, i.cizelge_s) == ("formasyon-yok", (),
                                                        None)
    assert dict(d.konfig_farki) == {"tehdit_senaryosu": "derin_sizma",
                                    "tehdit_acik_s": 10.0,
                                    "tehdit_sessiz_s": 20.0}
    assert d.cizelge_s == (10.0, 20.0)
    assert (A.DELTA, A.DELTA_DID, A.DELTA_HEDEF) == (0.0326, 0.0461, 0.05)
    assert round(math.sqrt(2.0) * A.DELTA, 4) == A.DELTA_DID
    with pytest.raises(AnalizHatasi):
        A.secim(["birincil"], ["olsr"])


def test_TOHUMLARI_oku():
    assert A.tohumlari_oku("1003,1005-1007,1003") == [1003, 1005, 1006, 1007]
    assert A.tohumlari_oku("2000-2039") == list(range(2000, 2040))
    for bozuk in ("1010-1003", ""):
        with pytest.raises(AnalizHatasi):
            A.tohumlari_oku(bozuk)


def test_KONFIG_olcum_aracinin_yolu_REFERANS_dunyada(dunya, monkeypatch):
    """Hücrelerin konfigürasyonu ölçüm aracınınkiyle (`kayip_anatomisi._is`:
    `DS.konfig(kol="anatomi", senaryo=…, trafik_deseni="yere_toplama", …)`)
    aynı; yalnız `kol` etiketi farklı, o da tedavi alanı (kurulum özetine
    girmez). Pencere ana deneyinki (50 · 320 · 350 s), açılma 150 s."""
    from kalibrasyon import dunya_secimi as DS
    from kalibrasyon.ana_deney_kosum import konfig_kur
    from sim2.cekirdek import kimlik as K
    from sim2.kosum.sonuc import TEDAVI_ALANLARI
    for hucre, sinif, ek in (
            ("birincil", "surekli", {"tehdit_senaryosu": "derin_sizma"}),
            ("ikiz", "yok", {}),
            ("dayaniklilik", "surekli", {"tehdit_senaryosu": "derin_sizma",
                                         "tehdit_acik_s": 10.0,
                                         "tehdit_sessiz_s": 20.0})):
        k = konfig_kur(hucre, 1003, "standart")
        assert (k.dunya, k.trafik_deseni, k.tohum) == ("referans_2026",
                                                        "yere_toplama", 1003)
        assert (k.isinma_s, k.olcum_bitis_s, k.kosu_bitis_s,
                k.karistirici_baslangic_s) == (50.0, 320.0, 350.0, 150.0)
        monkeypatch.setenv("DESPARETE_DUNYA", "referans_2026")
        arac = DS.konfig(kol="anatomi", senaryo=f"formasyon-{sinif}",
                         tohum=1003, trafik_deseni="yere_toplama", **ek)
        a, b = k.sozluk(), arac.sozluk()
        assert {x for x in a if a[x] != b[x]} == {"kol"}, hucre
        assert (K.kurulum_hash(a, TEDAVI_ALANLARI)
                == K.kurulum_hash(b, TEDAVI_ALANLARI))


def test_ANA_DENEY_TOHUMLARI_bayraksiz_REDDEDILIR(dunya, tmp_path,
                                                 monkeypatch):
    """`v2/06` §0.2: 2000–2039 mühürden önce koşulmaz — bayraksız
    reddedilir; kısa ve test modunda hiç koşulmaz. Simülasyon başlamaz,
    dizin kurulmaz. Yalnız ana deney tohumlarıyla da sınanır: bayrak ve mod
    koruması, karışık seçimin korumasına yaslanmadan tek başına tutmalı.
    `kos_is` bekçide: korumalar bozulsa bile bu test hiçbir koşuyu
    başlatamaz."""
    from kalibrasyon import ana_deney_kosum as KS

    def baslamamali(is_):
        raise AssertionError(f"simülasyon başladı: {is_}")

    monkeypatch.setattr(KS, "kos_is", baslamamali)
    for tohumlar in ([2000], [1003, 2000]):
        for mod, bayrak in (("standart", False), ("kisa", True),
                            ("test", True)):
            hedef = tmp_path / f"{mod}_{len(tohumlar)}"
            with pytest.raises(HATA):
                KS.kos(tohumlar, isci=0, dizin=hedef, mod=mod,
                       ana_deney=bayrak, yaz=_sessiz)
            assert not hedef.exists()


def test_DUNYAYI_degistiren_ortam_REDDEDILIR(dunya, monkeypatch, tmp_path):
    """K-259'un duyarlılık değişkenleri (düğüm sayısı, ek kayıp, alan)
    tanımlıysa koşum başlamaz — dünyayı sessizce değiştirirlerdi."""
    from kalibrasyon.ana_deney_kosum import kos
    monkeypatch.setenv("DESPARETE_DUGUM", "20")
    with pytest.raises(HATA):
        kos([1003], isci=0, dizin=tmp_path, mod="test", yaz=_sessiz)


# ------------------------------------------------------- koşum ve satır
def test_SATIR_dogrudan_kosuyla_BIREBIR(test_dizini, dunya):
    """Saklanan satır, aynı konfigürasyonla doğrudan koşulan satırla — süreç
    kimliği ve zaman damgası dışında — BİREBİR. Koşumun kaydı onay
    çerçevesinin süresini, satırın boyutunu ve yerini taşır; ham denetimi
    tutar."""
    from kalibrasyon.ana_deney_kosum import fabrika_kur, konfig_kur
    from sim2.kanal.cerceve import cerceve_kur
    from sim2.kosum.kosu import Kosu
    from sim2.kosum.kurulum import kurulum_yap
    from sim2.kosum.sonuc import BOLUMLER, _donustur, sonuc_satiri
    for hucre, kol in (("birincil", "en_guvenilir_kahin"),
                       ("ikiz", "desparete6")):
        s = A.kayit_oku(A.kosu_yolu(test_dizini, hucre, kol, 1003),
                        ince=False)
        ks = s.pop("kosum")
        assert set(s) == set(BOLUMLER)
        assert ks["satir_bayt"] == len(json.dumps(
            s, ensure_ascii=False).encode("utf-8"))
        k = konfig_kur(hucre, 1003, "test")
        kur = kurulum_yap(k)
        kosu = Kosu(kur, fabrika_kur(kol, kur, k))
        kosu.kostur()
        d = json.loads(json.dumps(sonuc_satiri(kur, kosu.dugumler, kol),
                                  ensure_ascii=False, default=_donustur))
        for x in (s, d):
            x["kimlik"].pop("calisma_kimligi")
            x["kimlik"].pop("zaman_damgasi_utc")
        assert json.dumps(s, sort_keys=True) == json.dumps(d, sort_keys=True)
        assert ks["onay_sure_s"] == cerceve_kur(k, "onay").sure_s > 0.0
        assert (ks["hucre"], ks["kol"], ks["tohum"], ks["mod"],
                ks["dunya"]) == (hucre, kol, 1003, "test", "olcek_1_50")
        ince = A.kayit_oku(A.kosu_yolu(test_dizini, hucre, kol, 1003))
        from analiz.satir import ham_denetimi
        assert all(t for _, _, t in ham_denetimi(ince).values())


def test_KOSUM_olcum_araciyla_AYNI_DENEY(test_dizini, dunya):
    """Ölçüm aracı (`kayip_anatomisi._is`) aynı konfigürasyonla aynı deneyi
    koşar: kod, kurulum, protokol ve paket evreni özetleri, teslim ve bütün
    sayaçlar birebir (kancaları davranışı değiştirmez). Bir ana deney
    koşusunun kayıp anatomisi bu yüzden aynı tohumla ölçüm aracından yeniden
    üretilebilir."""
    from kalibrasyon.ana_deney_kosum import _mod_farki
    from kalibrasyon.kayip_anatomisi import _is
    farklar = "+".join(f"{ad}={deger!r}"
                       for ad, deger in _mod_farki("test").items())
    r = _is((f"babel@{farklar}", 1003, "statik", "derin_sizma", False,
             "surekli"))
    assert "hata" not in r, r
    s = A.kayit_oku(A.kosu_yolu(test_dizini, "birincil", "babel", 1003))
    for ad in ("arac_hash", "kurulum_hash", "protokol_hash", "evren_hash",
               "sayac_semasi_hash", "akis_listesi_hash"):
        assert r["kimlik"][ad] == s["kimlik"][ad], ad
    m, kr = s["metrikler"], s["korunum"]
    assert (r["pdr"], r["pdr_pencere"]) == (m["pdr"], m["pdr_pencere"])
    assert (r["uretilen"], r["teslim"], r["kuyrukta"]) == (
        kr["uretilen"], kr["teslim"], kr["kuyrukta"])
    farkli = {a: (v, m.get(a)) for a, v in r["sayaclar"].items()
              if m.get(a) != v}
    assert not farkli, farkli


def test_KOSUM_biteni_ATLAR_hatayi_kendiliginden_KOSMAZ(test_dizini, dunya,
                                                        tmp_path,
                                                        monkeypatch):
    """Biten koşu atlanır (dosyası değişmez); yarım yazım (`.yazim`) bitmiş
    sayılmaz; hata kaydı olan koşu kendiliğinden yeniden koşulmaz (§7),
    `hatalari_yeniden` kaydı silmeden kenara alıp koşar."""
    from kalibrasyon import ana_deney_kosum as KS
    dizin = _kopyala(test_dizini, tmp_path / "d")
    yol = A.kosu_yolu(dizin, "birincil", "babel", 1003)
    once = yol.stat().st_mtime_ns
    cagri: list = []

    def sahte(is_):
        cagri.append(is_)
        return {"hucre": is_["hucre"], "kol": is_["kol"],
                "tohum": is_["tohum"], "hata": "sahte", "sure_s": 0.0}

    monkeypatch.setattr(KS, "kos_is", sahte)
    assert KS.kos([1003, 1004], isci=0, dizin=dizin, mod="test",
                  yaz=_sessiz) == 0
    assert cagri == [] and yol.stat().st_mtime_ns == once
    yarim = A.kosu_yolu(dizin, "birincil", "babel", 1005)
    yarim.with_name(yarim.name + ".yazim").write_bytes(b"yarim")
    assert A.durum(dizin, "birincil", "babel", 1005) == "bekliyor"
    A.json_yaz(A.hata_yolu(dizin, "birincil", "babel", 1005),
               {"kosum": {}, "hata": "RuntimeError: deneme"})
    assert A.durum(dizin, "birincil", "babel", 1005) == "hata"
    assert KS.kos([1005], ["birincil"], ["babel"], isci=0, dizin=dizin,
                  mod="test", yaz=_sessiz) == 1
    assert cagri == []
    KS.kos([1005], ["birincil"], ["babel"], isci=0, dizin=dizin, mod="test",
           hatalari_yeniden=True, yaz=_sessiz)
    assert [(c["hucre"], c["kol"], c["tohum"]) for c in cagri] == [
        ("birincil", "babel", 1005)]
    kenarda = list((dizin / "birincil" / "babel").glob("1005.hata.*.json"))
    assert len(kenarda) == 1


def test_KOSU_HATASI_kayit_birakir(dunya, tmp_path, monkeypatch):
    """Koşunun istisnası yalnız onu düşürür ve hata kaydı bırakır; parti
    hatayla döner."""
    from kalibrasyon import ana_deney_kosum as KS

    def bozuk(kol, kur, kfg):
        raise RuntimeError("deneme")

    monkeypatch.setattr(KS, "fabrika_kur", bozuk)
    assert KS.kos([1003], ["birincil"], ["babel"], isci=0, dizin=tmp_path,
                  mod="test", yaz=_sessiz) == 1
    assert A.durum(tmp_path, "birincil", "babel", 1003) == "hata"
    kayit = json.loads(A.hata_yolu(tmp_path, "birincil", "babel", 1003)
                       .read_text(encoding="utf-8"))
    assert kayit["hata"] == "RuntimeError: deneme" and kayit["iz"]
    assert A.denetim(tmp_path, [1003], ["birincil"], ["babel"])[1][0][0] == \
        "hata"


def test_DIZIN_baska_modla_YAZILMAZ(dunya, tmp_path):
    from kalibrasyon.ana_deney_kosum import kos
    A.dizin_kimligi(tmp_path, "test", "olcek_1_50", "gelistirme")
    with pytest.raises(HATA):
        kos([1003], isci=0, dizin=tmp_path, mod="kisa", yaz=_sessiz)


def test_HAVUZLA_ve_DONDURULMUS_KOPYADAN_kosar(tmp_path):
    """Dondurulmuş kopya (`dondur.py`) ve havuz (Windows spawn, her koşu
    ayrı süreçte): betik kopyanın kendi kodunu kullanır, sonucu kopyanın
    `ciktilar2/`sine yazar; satırın simülatör kodu asıl ağaçla aynıdır."""
    from sim2.cekirdek.kimlik import arac_hash
    ortam = {a: v for a, v in os.environ.items()
             if not a.startswith("DESPARETE_")}
    ortam.update(PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
    kopya = tmp_path / "kopya"
    subprocess.run([sys.executable,
                    str(KOK / "arsiv" / "teshis" / "faz4_2026-09-26" /
                        "dondur.py"), str(kopya)],
                   check=True, capture_output=True, env=ortam)
    r = subprocess.run([sys.executable, "-u",
                        str(kopya / "kalibrasyon" / "ana_deney_kosum.py"),
                        "kos", "--mod", "test", "--tohumlar", "1003",
                        "--hucreler", "birincil", "--kollar", "aodv,olsrv2",
                        "--isci", "2"],
                       capture_output=True, text=True, encoding="utf-8",
                       env=ortam, cwd=kopya)
    assert r.returncode == 0, r.stdout[-3000:] + r.stderr[-3000:]
    dizin = kopya / "ciktilar2" / "ana_deney_test"
    for kol in ("aodv", "olsrv2"):
        s = A.kayit_oku(A.kosu_yolu(dizin, "birincil", kol, 1003))
        assert Path(s["kosum"]["kod_koku"]) == kopya.resolve()
        assert s["kimlik"]["arac_hash"] == arac_hash()
        assert s["korunum"]["gecerli"]
    assert len({A.kayit_oku(A.kosu_yolu(dizin, "birincil", k, 1003))
                ["kosum"]["pid"] for k in ("aodv", "olsrv2")}) == 2


# ---------------------------------------------------- denetim ve analiz
def test_DENETIM_temiz_ve_SONUC_BASMAZ(test_dizini):
    """Parçalar arasındaki denetim (§7, K-270) yalnız geçerliği basar:
    teslim oranlarının hiçbiri metinde yoktur."""
    satirlar, sorunlar = A.denetim(test_dizini, [1003, 1004])
    assert sorunlar == []
    metin = "\n".join(satirlar)
    assert "PDR" not in metin and "pdr" not in metin
    s = A.kayit_oku(A.kosu_yolu(test_dizini, "birincil", "babel", 1003))
    assert f"{s['metrikler']['pdr_pencere']:.4f}" not in metin


@pytest.mark.parametrize("bozma", ["arac", "protokol", "evren", "cizelge",
                                   "yer", "ham", "konfig"])
def test_DENETIM_butunluk_sorununu_YAKALAR_analiz_YAPILMAZ(test_dizini,
                                                          tmp_path, bozma):
    dizin = _kopyala(test_dizini, tmp_path / "d")
    yol = A.kosu_yolu(dizin, "birincil", "babel", 1003)

    def degistir(kayit):
        s = kayit["satir"]
        if bozma == "arac":
            s["kimlik"]["arac_hash"] = "baska"
        elif bozma == "protokol":
            s["kimlik"]["protokol_hash"] = "baska"
        elif bozma == "evren":
            s["kimlik"]["evren_hash"] = "baska"
        elif bozma == "cizelge":
            s["metrikler"]["evre_cizelge_s"] = [10.0, 20.0]
        elif bozma == "yer":
            kayit["kosum"]["tohum"] = 1004
        elif bozma == "ham":
            s["metrikler"]["pdr_pencere"] += 1e-6
        else:
            s["konfig"]["tehdit_senaryosu"] = "tekli_merkez"

    _yeniden_yaz(yol, degistir)
    _, sorunlar = A.denetim(dizin, [1003, 1004])
    assert any(t == "butunluk" for t, _ in sorunlar), sorunlar
    with pytest.raises(AnalizHatasi):
        A.analiz_et(dizin, [1003, 1004], b_guc=0)


def test_ANALIZ_ana_deneyde_ARA_ANALIZ_YAPMAZ(tmp_path):
    """§7 (K-270): ana deneyin analizi 40 tohumun tamamıyla ve plan
    tamamlanınca yapılır; eksik planla, tohum altkümesiyle ya da geliştirme
    tohumlarıyla karışık reddedilir."""
    with pytest.raises(AnalizHatasi, match="henüz yok"):
        A.analiz_et(tmp_path, A.ANA_DENEY_TOHUMLARI)
    for tohumlar in ([2000, 2001], [1003, 2000]):
        with pytest.raises(AnalizHatasi):
            A.analiz_et(tmp_path, tohumlar)


def test_ANALIZ_test_dunyasinda_UCTAN_UCA(test_dizini, tmp_path):
    """Bütün bölümler hesaplanır, rapor ve JSON yazılır, rapor DUMAN der;
    tablolar H2.a–c sırasında; birincil ölçünün iki gerçeklemesi (satırın
    kendi `pdr_acik_telemetri`si ↔ ham listeden) birebir."""
    cikti = tmp_path / "analiz.md"
    assert A.main(["analiz", "--dizin", str(test_dizini), "--tohumlar",
                   "1003,1004", "--cikti", str(cikti), "--b-guc", "50"]) == 0
    metin = cikti.read_text(encoding="utf-8")
    assert "DUMAN" in metin
    assert "— yorumlanamaz" in metin and "K-256" in metin
    for baslik in ("Aile 3", "Aile 2", "fark-içinde-fark", "dayanıklılık",
                   "Aile 1", "gecikme tavanı 5 s", "ortak alt küme",
                   "Kontrol yükü", "Temas kaybı", "Kolların betimleyicileri"):
        assert baslik in metin, baslik
    assert A._VERI_YOK not in metin
    sonuc = json.loads(cikti.with_suffix(".json").read_text(encoding="utf-8"))
    assert sonuc["muafiyet"] == A.MUAFIYET
    for bolum in ("aile3", "aile2", "fark_icinde_fark", "dayaniklilik",
                  "aile1"):
        assert sonuc[bolum] is not None, bolum
    for bolum in ("aile2", "fark_icinde_fark", "dayaniklilik"):
        assert [s["rakip"] for s in sonuc[bolum]] == list(A.RAKIPLER)
    assert all(s["n"] == 2 for s in sonuc["aile2"])
    assert sonuc["kontrol"]["birincil"]["kol"][A.KAHIN]["protokol"]["n"] == 0
    # Betimleyiciler boş değil: her hücrede her kolun iki tohumu tanımlı.
    for h, olculer in sonuc["betimleyici"].items():
        for etiket in ("PDR_açık (telemetri)", "PDR pencere (bütün trafik)",
                       "PSR (pencere)", "NRL, kanal süresi (pencere)",
                       "kopma, fiziksel (pencere)",
                       "kopma, algılanan (pencere)"):
            for kol, d in olculer[etiket].items():
                assert d["n"] == 2 and d["ort"] is not None, (h, etiket, kol)
    for h in ("birincil", "dayaniklilik"):
        for k in A.PLAN[h]:
            for t in (1003, 1004):
                s = A.kayit_oku(A.kosu_yolu(test_dizini, h, k, t))
                A.turet(s, h)
                assert (s["turetilen"]["pdr_acik"]
                        == s["metrikler"]["pdr_acik_telemetri"]), (h, k, t)


def test_ANALIZ_gecersiz_kosuyu_ESLERIYLE_dislar(test_dizini, tmp_path):
    """§7: geçersiz koşu yeniden koşulmaz, tohum eşleriyle birlikte
    dışlanır ve yazılır — denetim onu "geçersiz" sayar, analiz yapılır."""
    dizin = _kopyala(test_dizini, tmp_path / "d")

    def gecersiz(kayit):
        kayit["satir"]["korunum"].update(gecerli=False, korunum_tamam=False)

    _yeniden_yaz(A.kosu_yolu(dizin, "birincil", "babel", 1003), gecersiz)
    _, sorunlar = A.denetim(dizin, [1003, 1004])
    assert [t for t, _ in sorunlar] == ["gecersiz"]
    sonuc = A.analiz_et(dizin, [1003, 1004], b_guc=0)
    h2 = {s["rakip"]: s for s in sonuc["aile2"]}
    assert h2["babel"]["n"] == 1 and h2["babel"]["esi_dusen"] == [1003]
    assert h2["aodv"]["n"] == 2 and h2["aodv"]["esi_dusen"] == []
    g = {(x["hucre"], x["kol"]): x for x in sonuc["gecerlik"]}
    assert g[("birincil", "babel")]["gecersiz"] == [[1003, ["korunum_tamam"]]]
    # Karşılaştırma başına: tohum yalnız Babel'in girdiği karşılaştırmalardan
    # düşer; AODV ↔ OLSRv2 ve ikizdeki Babel onu kullanmaya devam eder.
    a1 = {(x["a"], x["b"]): x for x in sonuc["aile1"]["karsilastirma"]}
    assert (a1[("aodv", "babel")]["n"], a1[("aodv", "babel")]["esi_dusen"])         == (1, [1003])
    assert (a1[("aodv", "olsrv2")]["n"], a1[("aodv", "olsrv2")]["esi_dusen"])         == (2, [])
    assert {d["rakip"]: d["n"] for d in sonuc["fark_icinde_fark"]} == {
        "aodv": 2, "olsrv2": 2, "babel": 1}
    assert {d["rakip"]: d["n"] for d in sonuc["dayaniklilik"]} == {
        "aodv": 2, "olsrv2": 2, "babel": 2}
    rapor = A.rapor_metni(sonuc)
    satir = next(x for x in rapor if x.startswith("| H2.c "))
    assert satir.rstrip().endswith("| 1003 |"), satir
    assert any("düşen tohumlar" in x for x in rapor)


# ------------------------------------- kod özeti kapısı · dizin · bekçi
def test_KOD_OZETI_kapisi_aletler_ve_analiz_yalniz_UYARI(test_dizini,
                                                        tmp_path):
    """`v2/06` §8 koşul 3–4: bütünlük kapısı simülatörün (`arac_hash`) ve
    protokollerin kodudur. Ölçüm aletlerinin ve analizin kod özeti bilgi
    olarak yazılır: tek değilse uyarı verir, denetimin çıkışını bozmaz,
    analizi durdurmaz."""
    dizin = _kopyala(test_dizini, tmp_path / "d")
    _yeniden_yaz(A.kosu_yolu(dizin, "birincil", "babel", 1003),
                 lambda k: k["kosum"].update(kalibrasyon_hash="baska",
                                             analiz_hash="baska"))
    _, sorunlar = A.denetim(dizin, [1003, 1004])
    assert len(sorunlar) == 2 and {t for t, _ in sorunlar} == {"uyari"}
    assert A.main(["denetim", "--dizin", str(dizin), "--tohumlar",
                   "1003,1004"]) == 0
    sonuc = A.analiz_et(dizin, [1003, 1004], b_guc=0)
    assert len(sonuc["kapsam"]["kalibrasyon_hash"]) == 2
    assert any("UYARI: tek değil" in x for x in A.rapor_metni(sonuc))


def test_VARSAYILAN_DIZIN_ve_TOHUM_TURU(dunya, tmp_path, monkeypatch):
    """Geliştirme tohumları standart modda da ana deneyin dizinine yazılmaz;
    ana deney ve geliştirme tohumları bir seçimde karışmaz; dizinin kimliği
    tohum türünü taşır. Hiçbir simülasyon başlamaz (`kos_is` bekçide)."""
    from kalibrasyon import ana_deney_kosum as KS

    def baslamamali(is_):
        raise AssertionError(f"simülasyon başladı: {is_}")

    monkeypatch.setattr(KS, "kos_is", baslamamali)
    c = KOK / "ciktilar2"
    assert A.varsayilan_dizin("standart", list(A.ANA_DENEY_TOHUMLARI)) == \
        c / "ana_deney"
    assert A.varsayilan_dizin("standart", [1003, 1004]) == \
        c / "ana_deney_gelistirme"
    assert A.varsayilan_dizin("kisa", [1003]) == c / "ana_deney_kisa"
    assert A.varsayilan_dizin("test", [1003]) == c / "ana_deney_test"
    assert A.tohum_turu([2000, 2039]) == "ana_deney"
    assert A.tohum_turu([1003]) == "gelistirme"
    with pytest.raises(AnalizHatasi):
        A.tohum_turu([1003, 2000])
    with pytest.raises(HATA):
        KS.kos([1003, 2000], isci=0, dizin=tmp_path / "karisik",
               mod="standart", ana_deney=True, yaz=_sessiz)
    assert not (tmp_path / "karisik").exists()
    A.dizin_kimligi(tmp_path / "ana", "test", "olcek_1_50", "ana_deney")
    with pytest.raises(HATA):
        KS.kos([1003], isci=0, dizin=tmp_path / "ana", mod="test",
               yaz=_sessiz)


def test_BEKCI_takilan_havuzu_BIRAKIR():
    """Bir işçi dışarıdan öldürülürse havuz onun sonucunu sonsuza dek
    bekleyebilir: bekçi, süresi boyunca hiçbir sonuç gelmezse toplamayı
    bırakır (koşum havuzu sonlandırıp 3 ile çıkar, aynı komut sürer)."""
    import multiprocessing
    import time as zaman

    from kalibrasyon.ana_deney_kosum import _sonuclari_topla

    class Takilan:
        def __init__(self, sonuclar):
            self.sonuclar = list(sonuclar)

        def next(self, timeout=None):
            if self.sonuclar:
                return self.sonuclar.pop(0)
            raise multiprocessing.TimeoutError

    gelen: list = []
    assert _sonuclari_topla(Takilan(["a", "b"]), 3, 0.1,
                            lambda n, r: gelen.append((n, r))) is False
    assert gelen == [(1, "a"), (2, "b")]
    assert _sonuclari_topla(Takilan(["a"]), 1, 0.1, lambda n, r: None)
    with multiprocessing.Pool(1) as havuz:     # gerçek havuzun zaman aşımı
        t0 = zaman.perf_counter()
        assert _sonuclari_topla(havuz.imap_unordered(zaman.sleep, [60.0]), 1,
                                0.5, lambda n, r: None) is False
        assert zaman.perf_counter() - t0 < 30.0
        havuz.terminate()


def test_ANALIZ_ana_deneyde_HATA_KAYDI_bayrak_ister(tmp_path):
    """Ana deney tohumlarıyla hata kaydı varken analiz `--hatalari-kabul`
    olmadan yapılmaz (sebebi aranmadan sonuç okunmaz). Burada planın bütün
    koşuları yalnız sahte hata kaydıdır: bayrakla kapıdan geçer ve "satır
    yok"ta durur. Hiçbir simülasyon yok."""
    for h, k in A.secim():
        for t in A.ANA_DENEY_TOHUMLARI:
            yol = A.hata_yolu(tmp_path, h, k, t)
            yol.parent.mkdir(parents=True, exist_ok=True)
            yol.write_text(json.dumps({"kosum": {}, "hata": "RuntimeError: x"}),
                           encoding="utf-8")
    with pytest.raises(AnalizHatasi, match="hatalari-kabul"):
        A.analiz_et(tmp_path, A.ANA_DENEY_TOHUMLARI)
    with pytest.raises(AnalizHatasi, match="hiç satır yok"):
        A.analiz_et(tmp_path, A.ANA_DENEY_TOHUMLARI, hatalari_kabul=True)
    assert A.main(["analiz", "--dizin", str(tmp_path), "--tohumlar",
                   "2000-2039"]) == 2


# --------------------------------- sentetik satırlar, elle hesaplanmış
# Pencere [0, 100) s, açılma 10 s. Doğumlar her tohumda aynı (paket evreni):
# iki çizelgede de açık olan [10, 20)'de 20 telemetri + 4 komut, iki
# çizelgede de sessiz olan [25, 40)'ta 10 telemetri + 2 komut, açılmadan önce
# 2 telemetri. Teslim: açık telemetrinin ilk `k`'sı ve öteki bütün paketler;
# yani PDR_açık (telemetri) = k / 20. Tohum sırası s = 0…7, d = s + 1.
_O = (-1, 1, -2, 2, -1, 1, -2, 2)
_TOHUMLAR = list(range(1100, 1108))


def _k(hucre: str, kol: str, s: int) -> int:
    d, o = s + 1, _O[s]
    return {("birincil", "desparete6"): 12,
            ("birincil", "desparete6_katmansiz"): 12 - d,
            ("birincil", "aodv"): 12 - d,
            ("birincil", "olsrv2"): 12 + o,
            ("birincil", "babel"): 12 + d,
            ("birincil", "en_guvenilir_kahin"): 19,
            ("ikiz", "desparete6"): 10, ("ikiz", "aodv"): 10,
            ("ikiz", "olsrv2"): 10 + o, ("ikiz", "babel"): 10 + d,
            ("dayaniklilik", "desparete6"): 15,
            ("dayaniklilik", "aodv"): 15 + o,
            ("dayaniklilik", "olsrv2"): 15 - d,
            ("dayaniklilik", "babel"): 15 - d}[(hucre, kol)]


def _sentetik_kayit(hucre: str, kol: str, tohum: int, k: int) -> dict:
    """Denetimden geçen, elle kurulmuş bir kayıt (`kosum` + `satir`)."""
    from analiz.satir import donem_pdr, yuzdelik
    hc = A.HUCRELER[hucre]
    dogum = sorted([(10.0 + 0.5 * j, j % 2) for j in range(20)]
                   + [(10.25 + 2.0 * j, 2) for j in range(4)]
                   + [(25.5 + 1.0 * j, j % 2) for j in range(10)]
                   + [(26.0 + 3.0 * j, 2) for j in range(2)]
                   + [(2.0 + 3.0 * j, j % 2) for j in range(2)])
    acik = [i for i, (an, a) in enumerate(dogum) if a != 2 and an < 20.0
            and an >= 10.0]
    teslim = [i for i in range(len(dogum)) if i not in acik[k:]]
    ham = {"dogum_s": [an for an, _ in dogum],
           "dogum_akis_kimlikleri": [a for _, a in dogum],
           "teslim_kimlikleri": teslim,
           "teslim_akis_kimlikleri": [dogum[i][1] for i in teslim],
           "teslim_dogum_s": [dogum[i][0] for i in teslim],
           "teslim_gecikmeleri_s": [0.05 + 0.001 * i for i in teslim],
           "akis_siniflari": {"komut": [2], "telemetri": [0, 1]},
           "olu_hedefe_dogum_s": [], "uretilmeyen_dogum_s": [],
           "pencere_kimlik_araligi": [0, len(dogum)],
           "pencerede_uretilen": len(dogum)}
    farki = dict(hc.konfig_farki)
    satir = {
        "kimlik": {"tohum": tohum, "protokol": kol, "arac_hash": "a" * 32,
                   "kurulum_hash": f"kurulum-{hucre}",
                   "protokol_hash": f"protokol-{kol}",
                   "evren_hash": f"evren-{tohum}"},
        "konfig": {"senaryo": hc.senaryo,
                   "tehdit_senaryosu": farki.get("tehdit_senaryosu",
                                                 "tekli_merkez"),
                   "trafik_deseni": "yere_toplama",
                   "karistirici_baslangic_s": 10.0, **farki},
        "kapsam": {"olcum_penceresi_s": [0.0, 100.0]},
        "metrikler": {"beacon_gonderilen": 1.0 if kol == A.KAHIN else 0.0,
                      "kontrol_airtime_s_pencere": 2.0,
                      "kontrol_cerceve_pencere": 30.0,
                      "kontrol_iletim_pencere": 10.0,
                      "veri_baslik_airtime_s_pencere": 0.5,
                      "veri_airtime_s_pencere": 8.0, "psr_pencere": 0.9,
                      "nrl_airtime_pencere": 0.2,
                      "kopma_fiziksel_pencere": 1.0,
                      "kopma_algilanan_pencere": 2.0, "cor_pencere": 0.5,
                      "rota_kurtarma_delta_p50_s": 0.3, "sok_derinligi": 0.1,
                      "tespit_gecikmesi_s": None},
        "korunum": {"gecerli": True, "korunum_tamam": True,
                    "mutabakat_tamam": True, "iletim_sonucu_tamam": True,
                    "enerji_sure_tamam": True, "kuyrukta": 0},
        "ham": ham}
    m = satir["metrikler"]
    if hc.cizelge_s is not None:
        m["evre_cizelge_s"] = list(hc.cizelge_s)
        m["pdr_acik_telemetri"] = donem_pdr(satir, True, sinif="telemetri")
    m["pdr_pencere"] = len(teslim) / len(dogum)
    for p in (50, 95, 99):
        m[f"gecikme_p{p}_s_pencere"] = yuzdelik(ham["teslim_gecikmeleri_s"], p)
    return {"kosum": {"hucre": hucre, "kol": kol, "tohum": tohum,
                      "mod": "standart", "dunya": "referans_2026",
                      "onay_sure_s": 0.0003, "kalibrasyon_hash": "c",
                      "analiz_hash": "n", "sure_s": 1.0, "satir_bayt": 1},
            "satir": satir}


def test_ANALIZ_SENTETIK_satirlarda_ELLE_HESAPLANMIS_beklentiler(
        tmp_path, monkeypatch):
    """`analiz_et`in bağlantıları elle hesaplanmış sayılarla:

    · Aile 3 birincilde tam ↔ katman kapalı: fark d/20, ort 0,225, kesin
      p = 2/2⁸ (8 tohum, hepsi aynı yönde, büyüklükleri farklı) → geçer.
    · H2.x birincilde DESPARETE ↔ her rakip, fark = D − R: AODV +d/20 →
      üstün; OLSRv2 −o/20 (bağlı, ort 0) → ayırt edilemedi; Babel −d/20 →
      aşağı. Holm m = 3: 3 · 2/2⁸.
    · Fark-içinde-fark = [D − R]_birincil − [D − R]_ikiz: AODV d/20 − 0
      (anlamlı pozitif) · OLSRv2 ve Babel tam sıfır.
    · Dayanıklılık satırları dayanıklılık hücresinden (birincilde OLSRv2
      farkı 0, burada +0,225), δ ve Holm m = 3, kapı sorulmaz.
    · H1.1 kayıp = ikiz − birincil: AODV (d − 2)/20 (ort +0,125), OLSRv2
      ve Babel −0,1; AODV − OLSRv2 ve AODV − Babel = d/20, Holm m = 2;
      OLSRv2 − Babel betimleyici, tam sıfır.
    · Ulaşılan güç: H2 ve dayanıklılıkta δ ve 0,05 (m = 3), fark-içinde-
      farkta δ_DiD (m = 3), H1.1'de δ_DiD (m = 2); farkların hepsi aynıysa
      hesaplanmaz.
    · Gecikmenin kesişim oranı ortak / birleşim = (24 − d)/24: ort 0,8125,
      en az 2/3."""
    for s, t in enumerate(_TOHUMLAR):
        for h, kol in A.secim():
            A.gz_yaz(A.kosu_yolu(tmp_path, h, kol, t),
                     json.dumps(_sentetik_kayit(h, kol, t, _k(h, kol, s))))
    A.dizin_kimligi(tmp_path, "standart", "referans_2026", "gelistirme")
    assert A.denetim(tmp_path, _TOHUMLAR)[1] == []
    cagri: list = []

    def casus(gurultu, n, etkiler, *, m=3, b=2000, tohum=0):
        cagri.append((n, tuple(etkiler), m))
        return {float(e): 0.5 for e in etkiler}

    monkeypatch.setattr(A, "guc_egrisi", casus)
    sonuc = A.analiz_et(tmp_path, _TOHUMLAR, b_guc=100)
    p8, yaklas = 2.0 / 2 ** 8, pytest.approx

    a3 = sonuc["aile3"]
    assert (a3["n"], a3["yontem"], a3["gecti"]) == (8, "kesin", True)
    assert a3["ort_fark"] == yaklas(0.225) and a3["p"] == yaklas(p8)

    h2 = {s["rakip"]: s for s in sonuc["aile2"]}
    assert [s["rakip"] for s in sonuc["aile2"]] == ["aodv", "olsrv2", "babel"]
    assert all(s["n"] == 8 and s["esi_dusen"] == [] for s in h2.values())
    assert h2["aodv"]["ort_fark"] == yaklas(0.225)
    assert h2["aodv"]["p"] == yaklas(p8)
    assert h2["aodv"]["p_holm"] == yaklas(3 * p8)
    assert h2["aodv"]["hukum"] == "ustun"
    assert h2["aodv"]["iddia_dili"] == "karıştırmaya özgü kazanç"
    assert h2["olsrv2"]["ort_fark"] == 0.0
    # Farklar kesirle: ±1/20 ve ±2/20 bağları korunur, W⁺ = W⁻ → p tam 1.
    assert (h2["olsrv2"]["p"], h2["olsrv2"]["yontem"]) == (1.0, "yaklasik")
    assert h2["olsrv2"]["p_holm"] == 1.0
    assert h2["olsrv2"]["hukum"] == "ayirt_edilemedi"
    assert h2["babel"]["ort_fark"] == yaklas(-0.225)
    assert h2["babel"]["p_holm"] == yaklas(3 * p8)
    assert h2["babel"]["hukum"] == "asagi"
    assert h2["babel"]["iddia_dili"] is None

    did = {f["rakip"]: f for f in sonuc["fark_icinde_fark"]}
    assert did["aodv"]["ort"] == yaklas(0.225) and did["aodv"]["n"] == 8
    assert did["aodv"]["p_holm"] == yaklas(3 * p8)
    assert did["aodv"]["anlamli_pozitif"] is True
    for r in ("olsrv2", "babel"):
        assert (did[r]["ort"], did[r]["yontem"], did[r]["p_holm"]) == (
            0.0, "tum_sifir", 1.0)
        assert did[r]["anlamli_pozitif"] is False

    day = {s["rakip"]: s for s in sonuc["dayaniklilik"]}
    assert day["aodv"]["ort_fark"] == 0.0 and day["aodv"]["p"] == 1.0
    assert day["aodv"]["yon"] == "ayirt_edilemedi"
    for r in ("olsrv2", "babel"):
        assert day[r]["ort_fark"] == yaklas(0.225)
        assert day[r]["p_holm"] == yaklas(3 * p8)
        assert day[r]["yon"] == "lehine"

    a1 = sonuc["aile1"]
    kar = {(x["a"], x["b"]): x for x in a1["karsilastirma"]}
    assert list(kar) == [("aodv", "olsrv2"), ("aodv", "babel"),
                         ("olsrv2", "babel")]
    for cift in (("aodv", "olsrv2"), ("aodv", "babel")):
        assert kar[cift]["ort"] == yaklas(0.225) and kar[cift]["n"] == 8
        assert kar[cift]["p_holm"] == yaklas(2 * p8)
        assert kar[cift]["hukum"] == "farkli_kayip"
    ob = kar[("olsrv2", "babel")]
    assert (ob["ort"], ob["p_holm"], ob["hukum"], ob["yontem"]) == (
        0.0, None, None, "tum_sifir")
    assert a1["kayip"]["aodv"]["ort"] == yaklas(0.125)
    assert a1["kayip"]["olsrv2"]["ort"] == yaklas(-0.1)
    assert a1["kayip"]["babel"]["ort"] == yaklas(-0.1)

    from collections import Counter
    assert Counter(cagri) == Counter({(8, (A.DELTA, A.DELTA_HEDEF), 3): 6,
                                      (8, (A.DELTA_DID,), 3): 1,
                                      (8, (A.DELTA_DID,), 2): 2})
    anahtar = {f"{A.DELTA:g}", f"{A.DELTA_HEDEF:g}"}
    assert all(set(s["ulasilan_guc"]) == anahtar for s in sonuc["aile2"])
    assert all(set(s["ulasilan_guc"]) == anahtar
               for s in sonuc["dayaniklilik"])
    assert set(did["aodv"]["ulasilan_guc"]) == {f"{A.DELTA_DID:g}"}
    assert did["olsrv2"]["ulasilan_guc"] is None
    assert set(kar[("aodv", "babel")]["ulasilan_guc"]) == {
        f"{A.DELTA_DID:g}"}
    assert ob["ulasilan_guc"] is None

    butun = sonuc["ikincil"][0]
    assert butun["ad"] == "pdr_acik_butun"
    assert butun["fark"]["aodv"]["ort"] == yaklas(4.5 / 24)  # d/24, komut tam
    gec = sonuc["gecikme"]["birincil"]["fark"]["aodv"]
    assert gec["kesisim_ort"] == yaklas(0.8125)
    assert gec["kesisim_en_az"] == yaklas(2.0 / 3.0)
    assert gec["p50"]["ort"] == 0.0              # ortak paketler, aynı gecikme
    k = sonuc["kontrol"]["birincil"]["kol"]
    assert k["aodv"]["protokol"]["ort"] == yaklas((2.0 - 20 * 0.0003 + 0.5)
                                                  / 10.0)
    assert k[A.KAHIN]["protokol"]["n"] == 0      # beacon: tanımsız
    assert sonuc["betimleyici"]["birincil"]["PSR (pencere)"]["aodv"][
        "ort"] == yaklas(0.9)
    assert set(sonuc["betimleyici"]["ikiz"]["PSR (pencere)"]) == {
        *A.RAKIPLER, A.OZGUN}


def test_GECIKME_ESLI_bilinen_ORNEK():
    """Ortak alt küme: A {1, 2, 3}, B {1, 2} → ortak {1, 2}, birleşim
    {1, 2, 3}: kesişim 2/3. Ortak kümede A [0,1; 0,2], B [0,5; 0,7]:
    p50 0,15 − 0,6, p95 0,195 − 0,69, p99 0,199 − 0,698 (doğrusal ara
    değerleme). Ortak paketi olmayan tohum sayılır, ortalamaya girmez."""
    import array

    def satir(tohum, kimlik, gecikme):
        return {"kimlik": {"tohum": tohum, "protokol": "p", "arac_hash": "a",
                           "kurulum_hash": "k", "evren_hash": f"e{tohum}"},
                "konfig": {"senaryo": "s", "tehdit_senaryosu": "t",
                           "trafik_deseni": "d"},
                "korunum": {"gecerli": True},
                "turetilen": {"pdr_acik": 0.5, "gecikme_tel": (
                    array.array("q", kimlik), array.array("d", gecikme))}}
    a = [satir(1, [1, 2, 3], [0.1, 0.2, 0.3]), satir(2, [5], [0.4])]
    b = [satir(1, [1, 2], [0.5, 0.7]), satir(2, [6], [0.9])]
    g = A._gecikme_esli(a, b)
    assert (g["n"], g["ortaksiz"], g["esi_dusen"]) == (1, [2], [])
    assert g["kesisim_ort"] == g["kesisim_en_az"] == pytest.approx(2.0 / 3.0)
    for p, fark in ((50, 0.15 - 0.6), (95, 0.195 - 0.69), (99, 0.199 - 0.698)):
        assert g[f"p{p}"]["ort"] == pytest.approx(fark)
        assert g[f"p{p}"]["ga"] == [pytest.approx(fark)] * 2


def test_MUAFIYET_olcum_aracinin_KAYDIYLA_AYNI():
    """`v2/08` §08 (K-239, K-256): raporun "yorumlanamaz" etiketi ölçüm
    aracının kaydıyla (`EVRE_YORUMLANAMAZ`) aynı kolda ve aynı ölçüde. Kayıt
    değişirse bu test kırılır ve etiket yeniden düşünülür."""
    from kalibrasyon.evre_metrikleri_kapilari import EVRE_YORUMLANAMAZ
    kayitli = {p: set(m) for p, m in EVRE_YORUMLANAMAZ.items()
               if p in A.KOLLAR}
    assert kayitli == {A.OZGUN: {"G1P_M4"}}
    assert set(A.MUAFIYET) == set(kayitli)
    assert set(A.MUAFIYET[A.OZGUN]) == {"tespit gecikmesi (s)"}
    assert set(A.MUAFIYET[A.OZGUN]) <= {e for e, _ in A._BETIMLEYICILER}
