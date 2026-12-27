"""Mimari denetimi: `sim2/` modeli ve `kalibrasyon/` aletlerinin yapısal
kuralları.

Üretici:  PYTHONIOENCODING=utf-8 python kalibrasyon/mimari_denetimi.py

Testler davranışı ölçer, bu betik mimariyi: katman yönü, ölü kod, parametre
kökenleri, içe aktarılabilirlik, tekrarlı tanım. Denetimler AST üzerinden
yapılır, metin aramasıyla değil.
"""
from __future__ import annotations

import ast
import dataclasses
import pathlib
import sys

KOK = pathlib.Path(__file__).resolve().parent.parent
if str(KOK) not in sys.path:
    sys.path.insert(0, str(KOK))
# Konfig alan taraması testten içe aktarılır (d5).
if str(KOK / "tests2") not in sys.path:
    sys.path.insert(0, str(KOK / "tests2"))

SIM2 = KOK / "sim2"

# Katman sırası tek yönlüdür: bir katman yalnız kendinden öncekileri içe
# aktarabilir.
KATMANLAR = ("cekirdek", "yapilandirma", "dunya", "kanal", "mac", "ag",
             "gozlem", "olcum", "kosum")

bulgular: list[str] = []
notlar: list[str] = []


def dosyalar():
    for yol in sorted(SIM2.rglob("*.py")):
        if "__pycache__" not in yol.parts:
            yield yol


def katman(yol: pathlib.Path) -> str | None:
    p = yol.relative_to(SIM2).parts
    return p[0] if len(p) > 1 else None


def basliklar(baslik: str) -> None:
    print()
    print("=" * 74)
    print(baslik)
    print("=" * 74)


def d1_katman_yonu() -> None:
    basliklar("1 - KATMAN YONU  (cekirdek -> yapilandirma -> dunya -> ...)")
    sira = {ad: i for i, ad in enumerate(KATMANLAR)}
    ihlal = 0
    for yol in dosyalar():
        k = katman(yol)
        if k is None or k not in sira:
            continue
        agac = ast.parse(yol.read_text(encoding="utf-8"))
        for n in ast.walk(agac):
            if isinstance(n, ast.ImportFrom) and n.module \
                    and n.module.startswith("sim2."):
                hedef = n.module.split(".")[1]
                if hedef in sira and sira[hedef] > sira[k]:
                    bulgular.append(
                        f"katman yonu: {yol.relative_to(KOK).as_posix()}:"
                        f"{n.lineno} {k} -> {hedef}")
                    ihlal += 1
    print(f"  denetlenen dosya : {sum(1 for _ in dosyalar())}")
    print(f"  ihlal            : {ihlal}")


def d2_ciplak_assert() -> None:
    basliklar("2 - CIPLAK `assert`  (-O altinda sessizce kalkar)")
    say = 0
    for yol in dosyalar():
        agac = ast.parse(yol.read_text(encoding="utf-8"))
        for n in ast.walk(agac):
            if isinstance(n, ast.Assert):
                bulgular.append(
                    f"ciplak assert: {yol.relative_to(KOK).as_posix()}:{n.lineno}")
                say += 1
    print(f"  bulunan : {say}")


def d3_hash_kullanimi() -> None:
    basliklar("3 - BELIRLENIMSIZ KAYNAKLAR  (hash() · time · random · id)")
    yasak = {"hash", "id"}
    yasak_modul = {"time", "datetime", "uuid", "os"}
    say = 0
    for yol in dosyalar():
        agac = ast.parse(yol.read_text(encoding="utf-8"))
        for n in ast.walk(agac):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) \
                    and n.func.id in yasak:
                bulgular.append(
                    f"belirlenimsiz: {yol.relative_to(KOK).as_posix()}:"
                    f"{n.lineno} {n.func.id}()")
                say += 1
            if isinstance(n, (ast.Import, ast.ImportFrom)):
                adlar = ([a.name.split(".")[0] for a in n.names]
                         if isinstance(n, ast.Import)
                         else [(n.module or "").split(".")[0]])
                for a in adlar:
                    if a in yasak_modul:
                        notlar.append(
                            f"{yol.relative_to(KOK).as_posix()}:{n.lineno} "
                            f"import {a}  (kimlik/zaman damgasi disinda "
                            f"kullanilmamali)")
    print(f"  hash()/id() cagrisi : {say}")
    print(f"  zaman/ortam iceri aktarimi : {len(notlar)}")
    for s in notlar:
        print(f"    . {s}")


def d4_olu_kod() -> None:
    """`__all__`da olup hiç okunmayan adları listeler.

    Yalnız Load bağlamındaki okumalar sayılır; tanım ve `__all__` girişi
    kullanım değildir. Kapsam `kalibrasyon/` ve `protokoller/`u da içerir,
    çünkü yalnız bir ölçüm aletinin kullandığı ad ölü değildir.
    """
    basliklar("4 - OLU KOD  (`__all__`da olup HIC OKUNMAYAN ad)")
    kullanim: dict[str, int] = {}
    kokler = [SIM2, KOK / "tests2", KOK / "kalibrasyon", KOK / "protokoller"]
    for kok in kokler:
        for yol in sorted(kok.rglob("*.py")):
            if "__pycache__" in yol.parts:
                continue
            agac = ast.parse(yol.read_text(encoding="utf-8"))
            for n in ast.walk(agac):
                # Yalnız okuma sayılır; tanım (Store) kullanım değildir.
                if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load):
                    kullanim[n.id] = kullanim.get(n.id, 0) + 1
                elif (isinstance(n, ast.Attribute)
                      and isinstance(n.ctx, ast.Load)):
                    kullanim[n.attr] = kullanim.get(n.attr, 0) + 1
                elif isinstance(n, ast.alias):
                    kullanim[n.name] = kullanim.get(n.name, 0) + 1

    olu: list[str] = []
    for yol in dosyalar():
        agac = ast.parse(yol.read_text(encoding="utf-8"))
        for n in agac.body:
            if not (isinstance(n, ast.Assign)
                    and any(isinstance(t, ast.Name) and t.id == "__all__"
                            for t in n.targets)):
                continue
            if not isinstance(n.value, (ast.List, ast.Tuple)):
                continue
            for e in n.value.elts:
                if isinstance(e, ast.Constant) and isinstance(e.value, str):
                    # Bir kez bile okunmuşsa ölü değildir.
                    if kullanim.get(e.value, 0) == 0:
                        olu.append(f"{yol.relative_to(KOK).as_posix()} "
                                   f"-> {e.value}")
    print(f"  taranan agac             : sim2 · tests2 · kalibrasyon · protokoller")
    print(f"  hic OKUNMAYAN dis ad     : {len(olu)}")
    for s in olu:
        print(f"    . {s}")
    if olu:
        notlar.extend(olu)


def d5_konfig_alanlari() -> None:
    basliklar("5 - KONFIG ALANLARI  (bildirim != kullanim)")
    # Tarama testten içe aktarılır; iki ayrı gerçekleme ayrışabilirdi.
    from sim2.yapilandirma.konfig import HENUZ_OKUNMAYAN, Konfig
    from test_yapilandirma import _okunan_alanlar
    alanlar = {f.name for f in dataclasses.fields(Konfig)}
    okunan = _okunan_alanlar()
    fiilen = sorted(alanlar & okunan)
    sahipsiz = sorted(alanlar - okunan - HENUZ_OKUNMAYAN)
    print(f"  toplam alan          : {len(alanlar)}")
    print(f"  fiilen okunan        : {len(fiilen)}")
    print(f"  HENUZ_OKUNMAYAN'da   : {len(HENUZ_OKUNMAYAN)}")
    print(f"  sahipsiz (HATA)      : {len(sahipsiz)}  {sahipsiz}")
    print(f"  okunanlar: {', '.join(fiilen)}")
    if sahipsiz:
        bulgular.append(f"sahipsiz Konfig alani: {sahipsiz}")


def d6_rng_akislari() -> None:
    basliklar("6 - RNG AKISLARI  (bildirilen vs cekim alan)")
    from sim2.cekirdek.rng import (AKIS_ADLARI, HASH_ALANLARI,
                                   HENUZ_KULLANILMAYAN)
    kullanilan: set[str] = set()
    for yol in dosyalar():
        if yol.name == "rng.py":
            continue
        agac = ast.parse(yol.read_text(encoding="utf-8"))
        for n in ast.walk(agac):
            if isinstance(n, ast.Constant) and isinstance(n.value, str):
                if n.value in AKIS_ADLARI or n.value in HASH_ALANLARI:
                    kullanilan.add(n.value)
    bos = sorted(set(AKIS_ADLARI) - kullanilan - set(HENUZ_KULLANILMAYAN))
    print(f"  sirali akis        : {len(AKIS_ADLARI)}")
    print(f"  hash alani         : {len(HASH_ALANLARI)}")
    print(f"  cekim alan akis    : {sorted(kullanilan & set(AKIS_ADLARI))}")
    print(f"  HENUZ_KULLANILMAYAN: {list(HENUZ_KULLANILMAYAN)}")
    print(f"  bildirilmemis bos akis : {len(bos)}  {bos}")
    if bos:
        notlar.append(
            f"su akislar hicbir modulde cekim almiyor ve HENUZ_KULLANILMAYAN'da "
            f"da yazmiyorlar: {bos}  (Adim 4-11'de dolacaklar; simdilik BEKLENEN)")


def d7_kahin_sizintisi() -> None:
    basliklar("7 - KAHIN YUZEYLERI  (kimin neyi gorebildigi)")
    kahin_moduller = ("dunya.topoloji", "dunya.yerlesim", "olcum", "gozlem")
    print("  Kontrol edilen: kahin yuzeylerinin ne oldugu BEYAN EDILMIS mi.")
    for m in kahin_moduller:
        yol = SIM2 / (m.replace(".", "/") + ".py")
        dizin = SIM2 / m.replace(".", "/")
        if dizin.is_dir():
            parcalar = [y.read_text(encoding="utf-8")
                        for y in sorted(dizin.rglob("*.py"))
                        if "__pycache__" not in y.parts]
            metin = "\n".join(parcalar)
        elif yol.exists():
            metin = yol.read_text(encoding="utf-8")
        else:
            print(f"    . {m:22s} HENUZ YOK")
            continue
        beyan = "KÂHİN" in metin or "kâhin" in metin or "KAHIN" in metin
        print(f"    . {m:22s} beyan {'VAR' if beyan else 'YOK'}")
        if not beyan:
            bulgular.append(f"kahin beyani yok: {m}")


def d8_sayisal_saglik() -> None:
    basliklar("8 - SAYISAL SAGLIK  (turetilenler tutarli mi)")
    # İki dünyada da denetlenir (D-14).
    from sim2.kanal.dunya import referans_2026
    from sim2.yapilandirma.konfig import Konfig
    from sim2.yapilandirma.kokenler import KOKENLER
    for dunya, k in (("eski", Konfig(kol="denetim")),
                     ("referans", referans_2026(kol="denetim"))):
        print(f"  [{dunya} dunya]")
        _d8_kontrol(k, dunya, KOKENLER)


def _d8_kontrol(k, dunya: str, kokenler: dict) -> None:
    en_cok_cw = 2 ** k.yeniden_deneme_siniri * (k.cw_min + 1) - 1
    kontroller = [
        ("girisim orani > 1 (gizli terminal mumkun)",
         k.girisim_orani > 1.0),
        ("girisim menzili > iletim menzili",
         k.girisim_menzili_m > k.nominal_bag_m),
        ("DIFS > SIFS", k.difs_s > k.sifs_s),
        ("olcum penceresi kosu icinde",
         k.olcum_penceresi[1] <= k.kosu_bitis_s),
        ("tepe telafisi: d=1 -> 0 dB",
         abs(dataclasses.replace(k, darbe_gorev_cevrimi=1.0).tepe_telafisi_db)
         < 1e-12),
        ("tepe telafisi: d=0,5 -> 3,0103 dB",
         abs(k.tepe_telafisi_db - 3.0103) < 1e-3),
        # Eski dünyada güç ölçülmemiştir (None); referansta taban güçten türer.
        ("karistirici gucu " + ("None (eski dunya, olculmedi)" if dunya == "eski"
                                else f"{k.karistirici_guc_dbm} dBm (taban)"),
         (k.karistirici_guc_dbm is None) == (dunya == "eski")),
        ("irtifa bandi pozitif genislik",
         k.irtifa_maks_m > k.irtifa_min_m),
        ("sunulan yuk = akis x hiz",
         abs(k.sunulan_paket_hizi_hz - 40.0) < 1e-12),
        # `cw_max` köken defterinde `TURETILMIS`tir, çünkü yeniden deneme
        # sınırı 4'te erişilemez: 2^4·32 − 1 = 511 < 1023 (K-110). Sınır
        # yükselirse erişilir hâle gelir ve o kayıt yanlış olur; referans
        # dünyada (sınır 7) kökeni türetilmiş olamaz.
        ((f"cw_max erisilemez (en cok CW = {en_cok_cw} < {k.cw_max})"
          if en_cok_cw < k.cw_max else
          f"cw_max CANLI (en cok CW = {en_cok_cw} >= {k.cw_max}) -> koken "
          f"{kokenler['cw_max'][0]}"),
         en_cok_cw < k.cw_max or kokenler["cw_max"][0] != "TURETILMIS"),
    ]
    for ad, sonuc in kontroller:
        print(f"    {'OK ' if sonuc else '!! '} {ad}")
        if not sonuc:
            bulgular.append(f"sayisal saglik ({dunya}): {ad}")


def d9_belirlenimcilik() -> None:
    basliklar("9 - BELIRLENIMCILIK  (ayni tohum -> ayni dunya)")
    from sim2.cekirdek.rng import Akislar
    from sim2.dunya.topoloji import topoloji_kur
    from sim2.yapilandirma.konfig import Konfig
    from sim2.kanal.dunya import referans_2026
    # İki dünyada da (D-14).
    for dunya, kur in (("eski", Konfig), ("referans", referans_2026)):
        for senaryo in ("statik-yok", "bagimsiz-yok", "gorev-yok",
                        "formasyon-yok"):
            a = topoloji_kur(kur(kol="d", senaryo=senaryo, tohum=7),
                             Akislar(7))
            b = topoloji_kur(kur(kol="d", senaryo=senaryo, tohum=7),
                             Akislar(7))
            ayni = all(a.anlik(t).konumlar == b.anlik(t).konumlar
                       for t in (0.0, 111.1, 350.0))
            print(f"    {'OK ' if ayni else '!! '} {dunya} {senaryo}")
            if not ayni:
                bulgular.append(f"belirlenimcilik: {dunya} {senaryo}")
    # Farklı tohum farklı dünya vermelidir.
    a = topoloji_kur(Konfig(kol="d", senaryo="bagimsiz-yok", tohum=7), Akislar(7))
    b = topoloji_kur(Konfig(kol="d", senaryo="bagimsiz-yok", tohum=8), Akislar(8))
    print(f"    {'OK ' if a.anlik(0.0).konumlar != b.anlik(0.0).konumlar else '!! '}"
          f" farkli tohum -> farkli dunya")


def d10_sabit_konum_bagimsizligi() -> None:
    basliklar("10 - MOBILITE KOLU YERLESIMI DEGISTIRMIYOR")
    from sim2.cekirdek.rng import Akislar
    from sim2.dunya.topoloji import topoloji_kur
    from sim2.yapilandirma.konfig import Konfig
    # İki mobilite kolunun t = 0 yerleşimi aynı olmalıdır; yoksa ölçülen fark
    # hareketin değil yerleşimin farkı olur.
    ayni = True
    for tohum in range(1, 11):
        s = topoloji_kur(Konfig(kol="d", senaryo="statik-yok", tohum=tohum),
                         Akislar(tohum)).anlik(0.0).konumlar
        m = topoloji_kur(Konfig(kol="d", senaryo="bagimsiz-yok", tohum=tohum),
                         Akislar(tohum)).anlik(0.0).konumlar
        f = topoloji_kur(Konfig(kol="d", senaryo="formasyon-yok", tohum=tohum),
                         Akislar(tohum)).anlik(0.0).konumlar
        ayni = ayni and s == m == f
    print(f"    {'OK ' if ayni else '!! '} statik, bagimsiz ve formasyon kolu "
          f"AYNI t=0 yerlesiminden basliyor (10 tohum)")
    print("    NOT: gorev kolu paylasamaz — 'mufrezede' ile 'duzgun")
    print("         rastgele' farkli dagilimlardir. Kollari")
    print("         karsilastirilabilir yapan sey yerlesimin ayniligi degil,")
    print("         YOGUNLUGUN esitligidir (derece olcutle esitlendi).")
    if not ayni:
        bulgular.append("mobilite kolu t=0 yerlesimini degistiriyor — "
                        "eksenin iki ucu karsilastirilamaz")


def _skaler_sayi_mi(dugum: ast.expr) -> bool:
    """Tek bir sayı mı, işaretlisi dâhil. `-15.0` AST'de bir `Constant` değil,
    `UnaryOp(USub, Constant(15.0))`tır."""
    if isinstance(dugum, ast.UnaryOp) and isinstance(dugum.op,
                                                     (ast.USub, ast.UAdd)):
        dugum = dugum.operand
    return (isinstance(dugum, ast.Constant)
            and isinstance(dugum.value, (int, float))
            and not isinstance(dugum.value, bool))


def _sayi_tablosu_mu(dugum: ast.expr) -> bool:
    """Sabit bir sayı tablosu mu (içinde en az bir sayı olan dict, list, tuple
    ya da set)."""
    if not isinstance(dugum, (ast.Dict, ast.List, ast.Tuple, ast.Set)):
        return False
    return any(isinstance(a, ast.Constant) and isinstance(a.value, (int, float))
               and not isinstance(a.value, bool)
               for a in ast.walk(dugum))


def d12_parametre_kokenleri() -> None:
    """Davranış belirleyen her sayının kökeni yazılı mı.

    `Konfig` alanlarının kapsaması `konfig.py`de içe aktarma anında denetlenir.
    Bu denetim modül düzeyi sabitlere bakar ve kova dağılımını raporlar.
    `SINANMAMIS` beyan edilmiş bir borçtur, bulgu değildir; bulgu, kovası hiç
    yazılmamış sabittir. Ön-kayıt mühürlenmeden önce `SINANMAMIS` sayısı sıfır
    olmalıdır.
    """
    basliklar("D12 - PARAMETRE KOKENLERI  (her sayi bir kovada mi)")
    import re
    from sim2.yapilandirma.kokenler import (KAPSAM_ILANI, KOKENLER, KOVALAR,
                                            MODUL_KOKENLERI,
                                            duyarlilik_borcu, kova_sayimi)

    sayisal = re.compile(r"^[-\d.eE_ ()*/+<]+$")
    bulunan: list[str] = []
    for yol in dosyalar():
        agac = ast.parse(yol.read_text(encoding="utf-8"))
        for n in agac.body:
            hedef = None
            if isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name):
                hedef = n.target.id
            elif (isinstance(n, ast.Assign) and len(n.targets) == 1
                  and isinstance(n.targets[0], ast.Name)):
                hedef = n.targets[0].id
            if not hedef or not hedef.isupper() or hedef.startswith("_"):
                continue
            try:
                deger = ast.unparse(n.value)
            except Exception:            # noqa: BLE001
                continue
            # Skaler sabitlerin yanında sayı tabloları da taranır.
            if not (sayisal.match(deger) or _sayi_tablosu_mu(n.value)):
                continue
            bulunan.append(f"{yol.relative_to(KOK).as_posix()}::{hedef}")

    # Defter `kalibrasyon/` sabitlerini de kapsar, bu yüzden canlılık taraması
    # onlara da bakar. `TARIHSEL_FIZIK` beyanlı modüller D14'ün kapsamındadır.
    _tarihsel = _tarihsel_moduller()
    for yol, ad, _ in _kalibrasyon_sabitleri():
        if yol.name in _tarihsel:
            continue
        bulunan.append(f"kalibrasyon/{yol.name}::{ad}")

    kayitli = set(MODUL_KOKENLERI)
    eksik = sorted(set(bulunan) - kayitli)
    olu = sorted(kayitli - set(bulunan))
    for ad in eksik:
        if ad.startswith("kalibrasyon/"):
            continue          # D13 raporlar
        bulgular.append(f"{ad} KOKENI YAZILMAMIS — "
                        f"sim2/yapilandirma/kokenler.py'ye eklenmeli")
    for ad in olu:
        bulgular.append(f"{ad} icin koken kaydi var ama SABIT YOK — "
                        f"olu kayit, defterin guvenilirligini bitirir")

    print(f"  taranan modul sabiti : {len(bulunan)}")
    print(f"  kokeni yazilmamis    : {len(eksik)}")
    print(f"  olu koken kaydi      : {len(olu)}")
    sayim = kova_sayimi()
    toplam = sum(sayim.values())
    print(f"\n  KOVA DAGILIMI ({toplam} parametre — Konfig + modul sabitleri)")
    for kova in KOVALAR:
        n = sayim[kova]
        isaret = "! " if kova == "SINANMAMIS" and n else "  "
        print(f"    {isaret} {kova:<12} {n:>3}  ({100 * n / toplam:.0f}%)")
    if sayim["SINANMAMIS"]:
        notlar.append(f"{sayim['SINANMAMIS']} parametre SINANMAMIS kovasinda "
                      f"— on-kayit muhurlenmeden once sifirlanmali")

    # `KOL_TANIMI` kovası boşalmaz ama duyarlılık borcu boşalmalıdır.
    borc = duyarlilik_borcu()
    print()
    print(f"  DUYARLILIK BORCU ({len(borc)} kol tanimi sabiti "
          f"acik)")
    for ad in borc:
        print(f"    {ad}")
    if borc:
        notlar.append(f"{len(borc)} kol tanimi sabitinin duyarlilik "
                      f"borcu ACIK — on-kayit muhurlenmeden once bosalmali")
    # Ölçülmeden kapanan borç ayrıca basılır: kapsam ilanı (K-204).
    print(f"  KAPSAM ILANI ({len(KAPSAM_ILANI)} kol tanimi sabiti, K-204 — "
          f"sonuc bu degerlere kosullu)")
    for ad in sorted(KAPSAM_ILANI):
        print(f"    · {ad}")

    # `DUYARSIZ` kayıtları ölçülen sayıyı taşımalıdır; yoksa kayıt yeniden
    # denetlenemez. Defterde iki yazım vardır, ikisi de kabul edilir: `|Δ| =
    # 0,0nn` ve `|D| = 0,0nn`.
    delta = re.compile(r"\|\s*[ΔD]\s*\|\s*=\s*\d+[,.]\d+")
    kayitlar = [(ad, ger) for ad, (kova, ger) in KOKENLER.items()
                if kova == "DUYARSIZ"]
    modul_duyarsiz = [ad for ad, (kova, _g) in MODUL_KOKENLERI.items()
                      if kova == "DUYARSIZ"]
    sayisiz = [ad for ad, ger in kayitlar if not delta.search(ger)]
    print()
    print(f"  `DUYARSIZ` AKLAMALARI — olculen |Δ| yazili mi")
    print(f"    Konfig kaydi        : {len(kayitlar)}")
    print(f"    olculen |Δ| tasiyan : {len(kayitlar) - len(sayisiz)}/"
          f"{len(kayitlar)}")
    print(f"    modul sabiti (ayri) : {len(modul_duyarsiz)} — "
          f"{', '.join(modul_duyarsiz) if modul_duyarsiz else 'yok'}")
    for ad in sayisiz:
        print(f"    {ad} — aklamayi veren sayi YAZILI DEGIL")
    if sayisiz:
        notlar.append(f"{len(sayisiz)} `DUYARSIZ` kaydi olculen |Δ| "
                      f"tasimiyor — defterden denetlenemez")


def d11_ice_aktarilabilirlik() -> None:
    """Her modül içe aktarılabiliyor mu.

    `kalibrasyon/` ve `protokoller/` altındaki dosyaların çoğu testlerden
    çağrılmaz; oradaki bir sözdizimi ya da ad hatası yalnız burada görünür.
    Modül düzeyinde kod çalıştıran bir dosya burada da çalışır, bu yüzden her
    betik `if __name__ == "__main__":` ile korunmalıdır.
    """
    basliklar("D11 - ICE AKTARILABILIRLIK  (her modul import edilebiliyor mu)")
    import importlib
    paketler = ("sim2", "tests2", "kalibrasyon", "protokoller")
    sayi = kirik = 0
    for paket in paketler:
        kok = KOK / paket
        if not kok.exists():
            continue
        for yol in sorted(kok.rglob("*.py")):
            if "__pycache__" in yol.parts:
                continue
            ad = ".".join(yol.relative_to(KOK).with_suffix("").parts)
            sayi += 1
            try:
                importlib.import_module(ad)
            except Exception as hata:  # noqa: BLE001 - hepsi bulgudur
                kirik += 1
                bulgular.append(f"{ad} ICE AKTARILAMIYOR -> "
                                f"{type(hata).__name__}: {str(hata)[:70]}")
    print(f"  taranan modul    : {sayi}")
    print(f"  ice aktarilamayan: {kirik}")


KALIBRASYON = KOK / "kalibrasyon"


def _tarihsel_moduller() -> set[str]:
    """`TARIHSEL_FIZIK` beyan eden kalibrasyon modülleri."""
    cikti = set()
    for yol in sorted(KALIBRASYON.glob("*.py")):
        agac = ast.parse(yol.read_text(encoding="utf-8"))
        if any(isinstance(d, (ast.Assign, ast.AnnAssign))
               and any(isinstance(t, ast.Name) and t.id == "TARIHSEL_FIZIK"
                       for t in ([d.target] if isinstance(d, ast.AnnAssign)
                                 else d.targets))
               for d in agac.body):
            cikti.add(yol.name)
    return cikti


def _kalibrasyon_sabitleri():
    """`kalibrasyon/` altındaki modül düzeyi sayısal sabitler. D12 `sim2/`yi,
    bu tarama ölçüm aletlerini denetler."""
    for yol in sorted(KALIBRASYON.glob("*.py")):
        if "__pycache__" in yol.parts:
            continue
        agac = ast.parse(yol.read_text(encoding="utf-8"))
        for dugum in agac.body:
            if isinstance(dugum, ast.AnnAssign):
                hedefler, deger = [dugum.target], dugum.value
            elif isinstance(dugum, ast.Assign):
                hedefler, deger = dugum.targets, dugum.value
            else:
                continue
            if deger is None:
                continue
            # Tablo ve skaler kuralı D12 ile ortaktır.
            tablo = _sayi_tablosu_mu(deger)
            skaler = _skaler_sayi_mi(deger)
            if not (skaler or tablo):
                continue
            for hedef in hedefler:
                if isinstance(hedef, ast.Name) and hedef.id.isupper():
                    yield yol, hedef.id, deger


def d13_kalibrasyon_kokenleri() -> None:
    """Ölçüm aletlerinin sayılarının da kökeni yazılı mı. Bir aletin sabiti
    ölçtüğü şeyi belirler (ör. `kahin.py::ATLAMA_ESIGI`), modelin sabitiyle
    aynı kurala tabidir."""
    from sim2.yapilandirma.kokenler import MODUL_KOKENLERI
    basliklar("D13 - KALIBRASYON KOKENLERI  (olcum aletlerinin sayilari)")

    # `TARIHSEL_FIZIK` beyanlı modül muaftır: oradaki sayılar terk edilmiş bir
    # çalışma noktasının donmuş görüntüsüdür. Onları D14 yönetir; böyle bir
    # modül canlı bir üretici olarak gösterilemez (D15).
    tarihsel = _tarihsel_moduller()

    eksik = []
    toplam = muaf = 0
    for yol, ad, _ in _kalibrasyon_sabitleri():
        if yol.name in tarihsel:
            muaf += 1
            continue
        toplam += 1
        anahtar = f"kalibrasyon/{yol.name}::{ad}"
        if anahtar not in MODUL_KOKENLERI:
            eksik.append(anahtar)
    print(f"  taranan sabit      : {toplam}")
    print(f"  tarihsel (muaf)    : {muaf}  ({', '.join(sorted(tarihsel))})")
    print(f"  kokeni yazilmamis  : {len(eksik)}")
    for a in eksik:
        print(f"    {a}")
    # Eksik köken bir bulgudur, not değil (DD-19, K-242).
    if eksik:
        bulgular.append(f"{len(eksik)} kalibrasyon sabiti koken defterinde "
                        f"YOK — olcum aletinin sayisi da gerekce ister")


def d14_golge_fizik() -> None:
    """Kalibrasyon kendi fizik sabitlerini taşıyor mu.

    Fiziğin kopyasını tutan bir modül bunu beyan etmek ve her koşumda
    bayatlığını raporlamak zorundadır:

        TARIHSEL_FIZIK = True          modül düzeyinde beyan
        def bayatlik_raporu(): ...     ve `__main__`den çağrılıyor

    Beyanı olan kopya nottur, beyanı olmayan bulgudur. Kopya, tarihsel bir
    ölçümü yeniden üretmek için gerekebilir.
    """
    from sim2.yapilandirma.konfig import Konfig
    basliklar("D14 - GOLGE FIZIK  (kalibrasyon kendi sabitini tasiyor mu)")
    kfg = Konfig(kol="denetim")
    alanlar = {f.name for f in dataclasses.fields(Konfig)}

    def _beyanli(yol) -> bool:
        """Modül kopyayı beyan edip bayatlığını raporluyor mu (AST ile)."""
        agac = ast.parse(yol.read_text(encoding="utf-8"))
        beyan = any(
            isinstance(d, (ast.Assign, ast.AnnAssign))
            and any(isinstance(t, ast.Name) and t.id == "TARIHSEL_FIZIK"
                    for t in ([d.target] if isinstance(d, ast.AnnAssign)
                              else d.targets))
            for d in agac.body)
        raporlu = any(isinstance(d, ast.FunctionDef)
                      and d.name == "bayatlik_raporu" for d in agac.body)
        # Rapor `__main__`den çağrılıyor mu.
        cagrili = any(
            isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
            and n.func.id == "bayatlik_raporu"
            for n in ast.walk(agac))
        return beyan and raporlu and cagrili

    beyanli, sessiz = 0, 0
    for yol, ad, deger in _kalibrasyon_sabitleri():
        alan = ad.lower()
        if alan not in alanlar or not isinstance(deger, ast.Constant):
            continue
        gercek = getattr(kfg, alan)
        anahtar = f"kalibrasyon/{yol.name}::{ad}"
        durum = "AYRISMIS" if deger.value != gercek else "ayni"
        if _beyanli(yol):
            beyanli += 1
            isaret = "! " if durum == "AYRISMIS" else "  "
            if durum == "AYRISMIS":
                notlar.append(f"{anahtar} = {deger.value} ↔ Konfig.{alan} = "
                              f"{gercek} — BEYANLI tarihsel kopya, ayrismis")
            print(f"    {isaret} {anahtar:42s} {deger.value!s:>12} "
                  f"{durum:<9} (beyanli)")
        else:
            sessiz += 1
            bulgular.append(f"{anahtar} = {deger.value} SESSIZ golge fizik "
                            f"(Konfig.{alan} = {gercek}) -> `TARIHSEL_FIZIK` "
                            f"beyani ve `bayatlik_raporu()` sart")
            print(f"    {anahtar:42s} {deger.value!s:>12} "
                  f"{durum:<9} SESSIZ")
    print(f"  beyanli tarihsel kopya : {beyanli}")
    print(f"  SESSIZ golge fizik  : {sessiz}")
    if sessiz == 0:
        print("  Fiziginin kopyasini tutan her modul bunu BEYAN ediyor ve")
        print("     bayatligini her kosumda raporluyor.")


def d15_bayat_uretici() -> None:
    """Tarihsel bir betik canlı bir sayının üreticisi olarak gösterilemez.

    `TARIHSEL_FIZIK` beyanlı modüller terk edilmiş bir çalışma noktasında
    hesaplar; `OLCULMUS` bir kaydın gerekçesi onları üretici gösterirse sayıyı
    doğrulamak isteyen başka bir sonuç alır. Modül başlıklarındaki tarihsel
    atıflar not olarak listelenir.
    """
    from sim2.yapilandirma.kokenler import KOKENLER, MODUL_KOKENLERI
    basliklar("D15 - BAYAT URETICI  (tarihsel betik canli sayiya kaynak mi)")
    tarihsel = _tarihsel_moduller()
    print(f"  tarihsel modul: {', '.join(sorted(tarihsel)) or 'yok'}")
    if not tarihsel:
        print("  Tarihsel modul yok — kontrol edilecek bir sey de yok.")
        return

    kirik = 0
    for defter, etiket in ((KOKENLER, "Konfig"), (MODUL_KOKENLERI, "modul")):
        for ad, (kova, gerekce) in defter.items():
            if kova != "OLCULMUS":
                continue
            for modul in tarihsel:
                if modul not in gerekce:
                    continue
                # Bayat olduğu yazılmışsa atıf tarihseldir, bulgu değildir.
                if "BAYAT" in gerekce.upper():
                    notlar.append(
                        f"{etiket} `{ad}` gerekcesinde `{modul}` geciyor ama "
                        f"BAYAT diye isaretli — tarihsel atif, canli uretici "
                        f"degil")
                    continue
                kirik += 1
                bulgular.append(
                    f"{etiket} `{ad}` OLCULMUS ama uretici `{modul}` "
                    f"TARIHSEL (terk edilmis calisma noktasi) -> ya "
                    f"yeniden olculmeli ya kova dusurulmeli")
                print(f"    {ad}  (OLCULMUS ← {modul})")
    # Modül başlıklarındaki atıflar nottur, bulgu değildir.
    atif = 0
    for yol in dosyalar():
        metin = yol.read_text(encoding="utf-8")
        for modul in tarihsel:
            if modul in metin:
                atif += 1
                break
    print(f"  OLCULMUS kaydinda bayat uretici : {kirik}")
    print(f"  sim2/ icinde tarihsel atif      : {atif} dosya")
    if atif:
        notlar.append(f"{atif} `sim2/` dosyasi tarihsel bir kalibrasyon "
                      f"betigine atif yapiyor — gecmisi anlatiyorlar, ama "
                      f"okuyucu betigin terk edilmis bir calisma noktasinda "
                      f"kostugunu satirdan goremiyor")
    if kirik == 0:
        print("  Hicbir OLCULMUS kaydi tarihsel bir ureticiye dayanmiyor.")


def d16_tekrarli_tanim() -> None:
    """Aynı ad uzayında iki kez tanımlanan işlev ya da sınıf var mı.

    Python ikinci tanımı sessizce geçerli sayar (`v2/03` §B5). Sınıf gövdeleri
    ayrı ad uzaylarıdır; iki sınıfın aynı adlı metodu taşıması normaldir.
    """
    basliklar("16 - TEKRARLI TANIM  (ayni ad uzayinda iki def/class)")
    say = 0
    kokler = [k for k in (SIM2, KALIBRASYON, KOK / "tests2",
                          KOK / "protokoller") if k.exists()]
    for kok in kokler:
        for yol in sorted(kok.rglob("*.py")):
            if "__pycache__" in yol.parts:
                continue
            agac = ast.parse(yol.read_text(encoding="utf-8"))
            govdeler = [("", agac.body)]
            govdeler += [(f"{n.name}.", n.body) for n in ast.walk(agac)
                         if isinstance(n, ast.ClassDef)]
            for onek, govde in govdeler:
                gorulen: dict[str, int] = {}
                for n in govde:
                    if not isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef,
                                          ast.ClassDef)):
                        continue
                    if n.name in gorulen:
                        bulgular.append(
                            f"tekrarli tanim: "
                            f"{yol.relative_to(KOK).as_posix()}:{n.lineno} "
                            f"`{onek}{n.name}` — ilk tanim satir "
                            f"{gorulen[n.name]}, ikincisi onu golgeliyor")
                        say += 1
                    gorulen[n.name] = n.lineno
    print(f"  taranan kok : {len(kokler)}")
    print(f"  bulunan     : {say}")


# Protokolün okuduğu ölçüm → köken kaydı (D-16, D-04). Bir protokol bu
# alanlardan birini okuyorsa ilgili kayıt DUYARSIZ kalamaz ve gürültü gözlemi
# bir ölçüm modeline bağlanmadan okunamaz.
GOZLEM_KOKENLERI: dict[str, tuple[str, ...]] = {
    "rssi_dbm": ("rssi_olcum_sigma_db",),
    "kendi_konum": ("gps_dikey_sigma_m",),
    "kendi_hiz": ("gps_hiz_sigma_ms",),
    "olculen_gurultu_w": (),          # ölçüm modeli yok (D-04), okunamaz
}

# Kural ana deneyin protokollerine ve `protokoller/` içinden (geçişli) içe
# aktardıklarına uygulanır (K-273). Eski protokollerin okumaları bilgi olarak
# basılır, bulgu sayılmaz.
ANA_DENEY_PROTOKOLLERI: tuple[str, ...] = ("aodv", "olsrv2", "babel",
                                           "desparete6")


def _ana_deney_dosyalari() -> set[str]:
    """Ana deneyin protokol modülleri ve `protokoller/` içinden içe
    aktardıkları, dosya adıyla. Ana modül bulunamazsa bulgudur."""
    kok = KOK / "protokoller"
    bekleyen = [(f"{ad}.py", True) for ad in ANA_DENEY_PROTOKOLLERI]
    gorulen: set[str] = set()
    while bekleyen:
        dosya, ana = bekleyen.pop()
        if dosya in gorulen:
            continue
        if not (kok / dosya).is_file():
            if ana:
                bulgular.append(f"okunan gozlem: ana deneyin protokolu "
                                f"bulunamadi (protokoller/{dosya})")
            continue
        gorulen.add(dosya)
        agac = ast.parse((kok / dosya).read_text(encoding="utf-8"))
        for n in ast.walk(agac):
            adlar: list[str] = []
            if isinstance(n, ast.ImportFrom):
                if n.level and n.module:              # from .x import y
                    adlar = [n.module]
                elif n.level or n.module == "protokoller":
                    adlar = [a.name for a in n.names]  # from . import x
                elif n.module and n.module.startswith("protokoller."):
                    adlar = [n.module.split(".", 1)[1]]
            elif isinstance(n, ast.Import):
                adlar = [a.name.split(".", 1)[1] for a in n.names
                         if a.name.startswith("protokoller.")]
            bekleyen += [(ad.replace(".", "/") + ".py", False)
                         for ad in adlar]
    return gorulen


def d17_okunan_gozlem_kokenleri() -> None:
    basliklar("17 - OKUNAN GOZLEM ALANI -> KOKEN  (D-16 · D-04 · K-273)")
    from sim2.yapilandirma.kokenler import KOKENLER
    ana = _ana_deney_dosyalari()
    print(f"    ana deneyin dosyalari: {len(ana)} "
          f"({', '.join(ANA_DENEY_PROTOKOLLERI)} ve ice aktardiklari)")
    okunan: dict[str, list[str]] = {}
    disarida: dict[str, list[str]] = {}
    for yol in sorted((KOK / "protokoller").glob("*.py")):
        agac = ast.parse(yol.read_text(encoding="utf-8"))
        hedef = okunan if yol.name in ana else disarida
        for n in ast.walk(agac):
            ad = (n.attr if isinstance(n, ast.Attribute)
                  else n.id if isinstance(n, ast.Name)
                  and isinstance(n.ctx, ast.Load) else None)
            if ad in GOZLEM_KOKENLERI:
                hedef.setdefault(ad, []).append(
                    f"{yol.name}:{n.lineno}")
    for alan, kayitlar in GOZLEM_KOKENLERI.items():
        yerler = okunan.get(alan, [])
        disari = disarida.get(alan, [])
        print(f"    {alan:<20} okunuyor: {len(yerler)}"
              + (f" ({', '.join(yerler[:3])})" if yerler else "")
              + (f" · ana deney disi, bilgi: {', '.join(disari[:3])}"
                 if disari else ""))
        if not yerler:
            continue
        if not kayitlar:
            bulgular.append(f"okunan gozlem: `{alan}` protokolde okunuyor "
                            f"({yerler[0]}) ama olcum modeli yok (D-04)")
        for k in kayitlar:
            if KOKENLER[k][0] == "DUYARSIZ":
                bulgular.append(f"okunan gozlem: `{alan}` okunuyor "
                                f"({yerler[0]}) — `{k}` DUYARSIZ kalamaz, "
                                f"yeniden olculur")


def main() -> int:
    """Çıkış kodu hükümdür: bulgu varsa 1 (DD-19, K-242)."""
    d1_katman_yonu()
    d2_ciplak_assert()
    d3_hash_kullanimi()
    d4_olu_kod()
    d5_konfig_alanlari()
    d6_rng_akislari()
    d7_kahin_sizintisi()
    d8_sayisal_saglik()
    d9_belirlenimcilik()
    d10_sabit_konum_bagimsizligi()
    d11_ice_aktarilabilirlik()
    d12_parametre_kokenleri()
    d13_kalibrasyon_kokenleri()
    d14_golge_fizik()
    d15_bayat_uretici()
    d16_tekrarli_tanim()
    d17_okunan_gozlem_kokenleri()

    basliklar("SONUC")
    if bulgular:
        print(f"  {len(bulgular)} BULGU:")
        for b in bulgular:
            print(f"    . {b}")
    else:
        print("  Yapisal ihlal YOK.")
    if notlar:
        print(f"\n  {len(notlar)} not (hata degil, bilgi):")
        for s in notlar:
            print(f"    . {s}")
    return 1 if bulgular else 0


if __name__ == "__main__":
    raise SystemExit(main())
