"""Faz 5-3 · Aşama 4 · büyük geliştirme ölçümü — beklentinin karar kuralını
kayıtlara uygular (simülasyon yok).

    PYTHONIOENCODING=utf-8 py -3.11 arsiv/teshis/faz5_3_buyuk_olcum_2026-11-28/sonuc_hesap.py [kayıt dizini]

Argümansız: bu dizinin `kayit_*.json` dosyaları (adım başına bir dosya). Bir
dizin verilirse (duman koşusu: `duman/`) kayıtlar oradan okunur. Dosya adı
önemsizdir: her satırın hücresi kaydın `sinif` ve `aile` alanından ve
etiketinden ayrılır. Kısa pencerede (duman) K0'ın birebirlik denetimi, teşhis
(c)'nin duman koşusunun kısa pencere PDR'leriyle yapılır; sayılar ölçüm
değildir ve hüküm karar değildir.

Tanımlar `beklenti.md`'den. Gecikmenin p99'u, sessiz dönem, en kötü tohum ve
kontrol payı teşhis (c)'nin ve `v2/18` §1.1'in sayılarını üreten betiğin
tanımlarıyla (`arsiv/teshis/faz5_3_tasarim_zemini_2026-11-24/
hedef_sayilari.py`):
- ikizde teslim: pencere PDR'si; fark-içinde-farkın ikiz tarafı: birincilin
  çizelgesinin (15/15) hayaletinde açık dönemler;
- birincilde ve dayanıklılıkta `PDR_açık`: kendi çizelgesinin (15/15 ·
  10/20) açık dönemleri; sessiz dönem aynı çizelgenin sessiz dönemleri;
- cephede `PDR_açık`: karıştırıcılar açıldıktan sonra doğanlar (150–320 s;
  aletin evre sayımı);
- en kötü tohum: tohumların en küçük `PDR_açık`'ı; p99: tohum ortalaması;
- kontrol payı: tohumların toplam kontrol kanal süresi / toplam gönderim
  süresi (veri onayları dâhil). İletiler ve MAC onayları B6 teşhisinin
  ayrımıyla (`arsiv/teshis/faz5_3_b6_kontrol_bedeli_2026-11-27/`):
  onay = kontrol çerçevesi − kontrol iletimi, süresi referans dünyanın onay
  çerçevesinden.
"""
from __future__ import annotations

import json
import math
import re
import statistics as ist
import sys
from pathlib import Path

D = Path(__file__).resolve().parent
KOK = D.parents[2]
if str(KOK) not in sys.path:
    sys.path.insert(0, str(KOK))
C = D.parent / "faz5_2_rakip_cizgisi_2026-11-15"        # teşhis (c)

EK = "@tehdit_acik_s=10+tehdit_sessiz_s=20"
KOL = {"desparete6": "tam", "desparete6_katmansiz": "katmansiz",
       "desparete6_bitsiz": "bitsiz", "desparete6_gondericisiz": "gondericisiz",
       "desparete6_haricsiz": "haricsiz", "babel": "babel",
       "en_guvenilir_kahin": "kahin"}
AD = {"tam": "tam", "katmansiz": "katman kapalı", "bitsiz": "bit kapalı",
      "gondericisiz": "gönderici kapalı", "haricsiz": "hariç kapalı",
      "babel": "Babel", "kahin": "kâhin"}
YEDI = ("tam", "katmansiz", "bitsiz", "gondericisiz", "haricsiz", "babel",
        "kahin")
HUCRE_KOLLARI = {"ikiz": YEDI, "birincil": YEDI,
                 "dayaniklilik": ("tam", "babel", "kahin"),
                 "cephe": ("tam", "babel", "kahin")}
HUCRE = tuple(HUCRE_KOLLARI)
HAD = {"ikiz": "İ · ikiz, karıştırıcısız",
       "birincil": "B · birincil, 15/15",
       "dayaniklilik": "D · dayanıklılık, 10/20",
       "cephe": "C · cephe hattı, 3 yer karıştırıcısı"}
CIZELGE = {"birincil": "15/15", "dayaniklilik": "10/20"}
D6 = ("tam", "katmansiz", "bitsiz", "gondericisiz", "haricsiz")
ALT = ("bitsiz", "gondericisiz", "haricsiz")
TOHUMLAR = tuple(range(1003, 1011))
PENCERE, KISA_PENCERE = [50.0, 320.0], [10.0, 40.0]
ESIK = 0.02                     # "kötü değil" ve kapının eşiği
HEDEF = 0.05                    # ana hedef (`v2/18` §1.1)

# S6 · ölçümde sayılacak tanılar (kâğıtların §13'ü), yeni sürümün sayaçları
TANI = (
    ("açlık", ("yol.aclik_bolum", "yol.aclik_ilk", "yol.aclik_sure")),
    ("açlığın kökü", ("yol.aclik_kok_sonsuz", "yol.aclik_kok_omur",
                      "yol.aclik_kok_uygulanamaz", "yol.aclik_kok_kullanilmaz",
                      "yol.aclik_kok_silindi")),
    ("tur artışı", ("yol.tur_artisi",)),
    ("tur istekleri", ("yol.istek_aclik", "yol.istek_yok_sayma",
                       "yol.istek_tercih", "yol.istek_sure",
                       "yol.istek_iletme", "yol.istek_bastirilan",
                       "yol.istek_alicisiz", "kontrol.istek_coklu",
                       "kontrol.istek_tek")),
    ("S sınıfından ardıl", ("yol.ardil_s_dusme", "yol.s_secim",
                            "yol.s_ardil_sure", "iletim.tel_ardil_O",
                            "iletim.tel_ardil_S")),
    ("ilanın ömrü", ("yol.omurle_dusen_aday", "yol.omurle_dusen_ardil")),
    ("aynı düğüme dönüş", ("yol.ayni_dugume_donus",)),
    ("bekletme", ("bekletme.tel_bekletilen", "bekletme.tel_bekleyip_giden",
                  "bekletme.tel_suresi_dolan", "bekletme.komut_bekletilen",
                  "bekletme.komut_bekleyip_giden",
                  "bekletme.komut_suresi_dolan", "bekletme.dusen_hedef_yok",
                  "bekletme.dusen_rota_gecersiz", "bekletme.bekleme_toplam_s")),
    ("kopma beyanları", ("yol.kopma", "yol.rota_kuruldu")),
    ("bağın durumu", ("bag.olagan_son_care", "bag.son_care_olagan",
                      "bag.kullanilmaz_giris", "bag.bildirim_dogdu",
                      "bag.gonderici_dogdu", "bag.veri_yok_dogdu",
                      "bag.gecit_istisnasi")),
    ("karıştırma kanıtı", ("kanit.kilit_giris", "kanit.girisim_giris",
                           "kanit.bit_degisim", "kanit.bildirim_araligi",
                           "kanit.gonderici_olayi")),
    ("selam", ("kontrol.selam", "kontrol.olay_selami")),
)


# ------------------------------------------------------------------ okuma
def oku(dizin: Path):
    kayit = {h: {k: {} for k in HUCRE_KOLLARI[h]} for h in HUCRE}
    kisa: set[bool] = set()
    for yol in sorted(dizin.glob("kayit_*.json")):
        k = json.loads(yol.read_text(encoding="utf-8"))
        kisa.add(bool(k.get("kisa")))
        for r in k["sonuc"]:
            etiket = r["protokol"]
            if k["sinif"] == "yok":
                h, p = "ikiz", etiket
            elif k["aile"] == "cephe_hatti":
                h, p = "cephe", etiket
            elif etiket.endswith(EK):
                h, p = "dayaniklilik", etiket[:-len(EK)]
            else:
                h, p = "birincil", etiket
            assert p in KOL, (yol.name, etiket)
            kol = KOL[p]
            assert kol in HUCRE_KOLLARI[h], (yol.name, h, etiket)
            assert r["tohum"] not in kayit[h][kol], (yol.name, h, kol,
                                                     r["tohum"])
            kayit[h][kol][r["tohum"]] = r
    assert len(kisa) <= 1, "kısa ve tam pencerenin kayıtları karışık"
    return kayit, kisa == {True}


# ----------------------------------------------------------------- ölçüler
def oran(o: dict):
    return o["teslim"] / o["dogan"] if o["dogan"] else None


def acik(h: str, r: dict, evre: str = "acik"):
    """Hücrenin `PDR_açık`'ı; `evre="sessiz"` sessiz dönem. İkizde
    birincilin çizelgesinin hayaleti (fark-içinde-farkın ikiz tarafı)."""
    if h == "ikiz":
        return oran(r["ikincil"]["cizelge"]["15/15"][evre])
    if h == "cephe":
        return oran(r["karistirici_evresi"]["acik"]) if evre == "acik" else None
    return oran(r["ikincil"]["cizelge"][CIZELGE[h]][evre])


def teslim(h: str, r: dict):
    """Hücrenin teslim ölçüsü: ikizde pencere PDR'si, ötekilerde
    `PDR_açık` (`v2/18` §1.1'in tablosu)."""
    return oran(r["ikincil"]["pencere"]) if h == "ikiz" else acik(h, r)


def ttl(r: dict) -> int:
    return sum(v for k, v in r["tablo"].items() if k.split("|")[0] == "ttl")


def dizi(kayit, h: str, kol: str, f) -> dict:
    """tohum → değer (tanımsızlar atılır)."""
    d = {t: f(r) for t, r in sorted(kayit[h].get(kol, {}).items())}
    return {t: v for t, v in d.items() if v is not None}


def ort(d: dict):
    return ist.mean(d.values()) if d else None


def ss(d: dict):
    return ist.stdev(d.values()) if len(d) > 1 else None


def f3(x, isaret: bool = False) -> str:
    if x is None:
        return "  —  "
    return f"{x:+.3f}" if isaret else f"{x:.3f}"


def esli(a: dict, b: dict) -> dict | None:
    """a − b, ortak tohumlarda."""
    f = {t: a[t] - b[t] for t in sorted(set(a) & set(b))}
    if not f:
        return None
    return {"ort": ist.mean(f.values()), "ss": ss(f), "n": len(f),
            "arti": sum(v > 0 for v in f.values()),
            "eksi": sum(v < 0 for v in f.values()), "fark": f}


def gerek(n: int) -> int:
    """"8 tohumun en az 6'sı" (n tohumda ⌈0,75 · n⌉)."""
    return math.ceil(0.75 * n)


def ileride(e: dict | None, esik: float, kati: bool = False) -> bool | None:
    """Ortalama ≥ eşik (`kati`: > eşik) ve tohumların en az 6/8'inde > 0."""
    if e is None:
        return None
    o = e["ort"] > esik if kati else e["ort"] >= esik
    return o and e["arti"] >= gerek(e["n"])


def kotu_degil(e: dict | None) -> bool | None:
    """"Kötü değil": eşli fark eksi yönde ayrışmıyor. Ayrışma: ortalama
    ≤ −0,02 ve tohumların en az 6/8'inde fark eksi."""
    if e is None:
        return None
    return not (e["ort"] <= -ESIK and e["eksi"] >= gerek(e["n"]))


def esli_metni(e: dict | None) -> str:
    if e is None:
        return "veri yok"
    return (f"{e['ort']:+.3f} ± {f3(e['ss'])} (artı {e['arti']}/{e['n']} · "
            f"eksi {e['eksi']}/{e['n']}; "
            + " · ".join(f"{t} {v:+.3f}" for t, v in e["fark"].items()) + ")")


def evet(x: bool | None) -> str:
    return "veri yok" if x is None else ("TUTUYOR" if x else "TUTMUYOR")


def onay_suresi_s() -> float:
    from sim2.kanal.cerceve import cerceve_kur
    from sim2.kanal.dunya import referans_2026
    return cerceve_kur(referans_2026(kol="formasyon"), "onay").sure_s


def kontrol(rs: list[dict], onay_s: float) -> dict | None:
    """Tohumların toplamıyla kontrol payı; iletiler ve onaylar ayrı."""
    if not rs:
        return None
    top = sum(r["enerji_s"]["enerji_gonderim_s"] for r in rs)
    kon = sum(r["sayaclar"]["kontrol_airtime_s"] for r in rs)
    onay_n = sum(r["sayaclar"]["kontrol_cerceve"]
                 - r["sayaclar"]["kontrol_iletim"] for r in rs)
    return {"pay": kon / top, "onay": onay_n * onay_s / top,
            "ileti": (kon - onay_n * onay_s) / top}


# -------------------------------------------------------------- K0 · geçerlilik
def _teshis_c_duman() -> dict:
    """Teşhis (c)'nin duman koşusu (`duman_kisa.txt`, 15 Kasım): (hücre, kol,
    tohum) → kısa pencere PDR'si (4 basamak)."""
    sonuc, h = {}, None
    for satir in (C / "duman_kisa.txt").read_text(encoding="utf-8").splitlines():
        if satir.startswith("KAYIP ANATOMISI"):
            h = ("ikiz" if "formasyon-yok" in satir else
                 "birincil" if "derin_sizma" in satir else None)
            continue
        m = re.match(r"\s+\d+/\d+ (\S+)\s+(\d+) · PDR\(pencere\) ([0-9.]+)",
                     satir)
        if m and h:
            etiket, tohum = m.group(1), int(m.group(2))
            hh, p = ((("dayaniklilik", etiket[:-len(EK)])
                      if etiket.endswith(EK) else (h, etiket)))
            if p in KOL:
                sonuc[(hh, KOL[p], tohum)] = float(m.group(3))
    return sonuc


def gecerlilik(kayit, kisa: bool, tohumlar) -> bool:
    print("== 0 · K0 · GEÇERLİLİK ==")
    tamam = True
    eksik, kusurlu, tutarsiz, pencere, n = [], [], [], [], 0
    beklenen_pencere = KISA_PENCERE if kisa else PENCERE
    for h in HUCRE:
        for kol in HUCRE_KOLLARI[h]:
            for t in tohumlar:
                r = kayit[h][kol].get(t)
                ad = f"{h}/{AD[kol]}/{t}"
                if r is None:
                    eksik.append(ad)
                    continue
                n += 1
                if (not r["gecerli"] or r["dogum_celiski"]
                        or r["dogum_atfsiz"]):
                    kusurlu.append(ad)
                p = oran(r["ikincil"]["pencere"])
                if p is None or abs(p - r["pdr_pencere"]) > 1e-12:
                    tutarsiz.append(ad)
                if r.get("olcum_penceresi_s") != beklenen_pencere:
                    pencere.append(f"{ad} {r.get('olcum_penceresi_s')}")
    beklenen = sum(len(k) for k in HUCRE_KOLLARI.values()) * len(tohumlar)
    print(f"  koşu {n}/{beklenen} · eksik {len(eksik)} · korunum, çelişki ya "
          f"da atfsız düşüş kusuru {len(kusurlu)} · ikincil sayımın pencere "
          f"PDR'siyle tutarsızlığı {len(tutarsiz)} · ölçüm penceresi "
          f"{beklenen_pencere} dışında {len(pencere)}")
    for ad, liste in (("eksik", eksik), ("kusurlu", kusurlu),
                      ("tutarsız", tutarsiz), ("pencere", pencere)):
        if liste:
            tamam = False
            print(f"      {ad}: " + " · ".join(liste))
    # Kod özetleri (aletin 29 Kasım eki): aynı simülatör kodu, hücrede aynı
    # kurulum, tohumda aynı paket evreni.
    satirlar = [(h, k, t, r) for h in HUCRE for k in HUCRE_KOLLARI[h]
                for t, r in kayit[h][k].items()]
    ozetsiz = [f"{h}/{AD[k]}/{t}" for h, k, t, r in satirlar
               if "kimlik" not in r]
    if ozetsiz:
        tamam = False
        print("      kod özeti olmayan satır: " + " · ".join(ozetsiz))
    else:
        arac = {r["kimlik"]["arac_hash"] for *_, r in satirlar}
        kurulum = {h: {r["kimlik"]["kurulum_hash"] for hh, _, _, r in satirlar
                       if hh == h} for h in HUCRE}
        evren = {(h, t): {r["kimlik"]["evren_hash"]
                          for hh, _, tt, r in satirlar if hh == h and tt == t}
                 for h in HUCRE for t in tohumlar}
        evren_t = {t: {r["kimlik"]["evren_hash"] for _, _, tt, r in satirlar
                       if tt == t} for t in tohumlar}
        k_tamam = all(len(v) <= 1 for v in kurulum.values())
        e_tamam = all(len(v) <= 1 for v in evren.values())
        tamam = tamam and len(arac) == 1 and k_tamam and e_tamam
        print(f"  arac_hash: {len(arac)} ayrı değer"
              f"{' (' + next(iter(arac))[:12] + '…)' if len(arac) == 1 else ''}"
              f" · kurulum_hash hücre içinde tek: {k_tamam} ("
              + " · ".join(f"{h} {len(v)}" for h, v in kurulum.items())
              + f"; hücreler arasında {len(set().union(*kurulum.values()))} "
              f"ayrı) · evren_hash hücre ve tohum içinde tek: {e_tamam} "
              f"(tohum başına bütün hücrelerde: "
              + " · ".join(f"{t} {len(v)}" for t, v in evren_t.items()) + ")")
    # Birebirlik: simülatöre Aşama 4'te dokunulmadı (`sim2/` değişmedi).
    if kisa:
        onceki = _teshis_c_duman()
        ciftler = [(h, k, t) for (h, k, t) in sorted(onceki)
                   if t in tohumlar and k in HUCRE_KOLLARI[h]]
        tutan = 0
        for h, k, t in ciftler:
            r = kayit[h][k].get(t)
            a = None if r is None else round(r["pdr_pencere"], 4)
            if a == onceki[(h, k, t)]:
                tutan += 1
            else:
                tamam = False
                print(f"      FARKLI {h}/{AD[k]}/{t}: {a} ↔ {onceki[(h, k, t)]}")
        print(f"  kısa pencere PDR'si ↔ teşhis (c)'nin duman koşusu (Babel, "
              f"kâhin): {tutan}/{len(ciftler)} birebir")
    else:
        tc = {(r["protokol"], r["tohum"]): r for r in json.loads(
            (C / "kayit_birincil.json").read_text(encoding="utf-8"))["sonuc"]}
        r, o = kayit["birincil"]["babel"].get(1003), tc.get(("babel", 1003))
        if r is None or o is None:
            tamam = False
            print("  Babel · birincil · 1003: satır yok")
        else:
            ciftler = [("pencere PDR'si", r["pdr_pencere"], o["pdr_pencere"]),
                       ("PDR_açık", acik("birincil", r), acik("birincil", o))]
            esit = [a == b for _, a, b in ciftler]
            sayac = r["sayaclar"] == o["sayaclar"]
            tamam = tamam and all(esit) and sayac
            print("  Babel · birincil · 1003 ↔ teşhis (c): " + " · ".join(
                f"{ad} {a} ↔ {b} {'birebir' if e else 'FARKLI'}"
                for (ad, a, b), e in zip(ciftler, esit))
                + f" · sayaçlar {'birebir' if sayac else 'FARKLI'} "
                f"({len(r['sayaclar'])} sayaç)")
    print(f"  K0: {evet(tamam)}")
    return tamam


# ---------------------------------------------------------------- tablolar
def hucre_tablolari(kayit, tohumlar, onay_s: float) -> None:
    print("\n== 1 · HÜCRE TABLOLARI (tohum ortalaması ± tohumlar arası "
          "sapma [en kötü … en iyi]) ==")
    for h in HUCRE:
        print(f"  {HAD[h]} — ölçü: "
              + ("pencere PDR'si; hayalet: 15/15'in açık dönemleri" if h == "ikiz"
                 else "PDR_açık"))
        kahin = ort(dizi(kayit, h, "kahin", lambda r: teslim(h, r)))
        for kol in HUCRE_KOLLARI[h]:
            d = dizi(kayit, h, kol, lambda r: teslim(h, r))
            if not d:
                continue
            p99 = ort(dizi(kayit, h, kol, lambda r: r["gecikme_s"]["p99"]))
            kon = kontrol(list(kayit[h][kol].values()), onay_s)
            ek = (f" · hayalet {f3(ort(dizi(kayit, h, kol, lambda r: acik(h, r))))}"
                  if h == "ikiz" else
                  f" · sessiz {f3(ort(dizi(kayit, h, kol, lambda r: acik(h, r, 'sessiz'))))}"
                  if h in CIZELGE else "")
            print(f"    {AD[kol]:<16} {f3(ort(d))} ± {f3(ss(d))} "
                  f"[{min(d.values()):.3f} … {max(d.values()):.3f}]{ek} · "
                  f"p99 {f3(p99)} s · kontrol payı {kon['pay']:.1%} · kâhine "
                  f"oran {f3(ort(d) / kahin if kahin else None)}")
            print("                     " + " · ".join(
                f"{t} {f3(d.get(t))}" for t in tohumlar))


# --------------------------------------------------------------- K1 · K2 · K3
def b(kayit, kol):
    return dizi(kayit, "birincil", kol, lambda r: acik("birincil", r))


def k1(kayit) -> bool | None:
    print("\n== 2 · K1 · ANA HEDEF (S1): birincilde tam − Babel ≥ +0,05, "
          "6/8 tohumda > 0 ==")
    e = esli(b(kayit, "tam"), b(kayit, "babel"))
    s = ileride(e, HEDEF)
    print(f"  tam − Babel: {esli_metni(e)} → K1 {evet(s)}")
    return s


def k2(kayit) -> bool | None:
    print("\n== 3 · K2 · FARK-İÇİNDE-FARK (S2): [tam − Babel]birincil − "
          "[tam − Babel]ikiz (hayalet 15/15) > 0, 6/8 tohumda > 0 ==")
    fb = esli(b(kayit, "tam"), b(kayit, "babel"))
    hi = {k: dizi(kayit, "ikiz", k, lambda r: acik("ikiz", r))
          for k in ("tam", "babel")}
    fi = esli(hi["tam"], hi["babel"])
    if fb is None or fi is None:
        print("  veri yok")
        return None
    e = esli(fb["fark"], fi["fark"])
    s = ileride(e, 0.0, kati=True)
    print(f"  birincilde fark {fb['ort']:+.3f} · ikizde (hayalet) fark "
          f"{fi['ort']:+.3f}")
    print(f"  DiD: {esli_metni(e)} → K2 {evet(s)}")
    return s


def k3(kayit) -> bool | None:
    print("\n== 4 · K3 · MEKANİZMA KAPISI (S3): birincilde tam − katman "
          "kapalı ≥ +0,02, 6/8 tohumda > 0 ==")
    e = esli(b(kayit, "tam"), b(kayit, "katmansiz"))
    s = ileride(e, ESIK)
    print(f"  tam − katman kapalı: {esli_metni(e)} → K3 {evet(s)}")
    return s


# ---------------------------------------------------------------- K4
def k4(kayit, onay_s: float) -> bool | None:
    print("\n== 5 · K4 · KORUMA ÖLÇÜTLERİ (S4): yedisi de tutmalı ==")
    sonuc = []

    def yaz(ad: str, s: bool | None, metin: str) -> None:
        sonuc.append(s)
        print(f"  {ad:<34} {evet(s):<9} {metin}")

    i = {k: dizi(kayit, "ikiz", k, lambda r: teslim("ikiz", r))
         for k in ("tam", "babel", "katmansiz")}
    e1, e2 = esli(i["tam"], i["babel"]), esli(i["tam"], i["katmansiz"])
    s = (None if e1 is None or e2 is None
         else kotu_degil(e1) and kotu_degil(e2))
    yaz("1 ikizde teslim", s, f"tam − Babel {esli_metni(e1)} · tam − katman "
        f"kapalı {esli_metni(e2)}")
    dd = {k: dizi(kayit, "dayaniklilik", k, lambda r: acik("dayaniklilik", r))
          for k in ("tam", "babel")}
    e = esli(dd["tam"], dd["babel"])
    yaz("2 dayanıklılık", kotu_degil(e), f"tam − Babel {esli_metni(e)} · "
        f"+0,05 hedefi (K4'ün parçası değil): {evet(ileride(e, HEDEF))}")
    tb, bb = b(kayit, "tam"), b(kayit, "babel")
    s = (None if not tb or not bb
         else min(tb.values()) >= min(bb.values()) - ESIK)
    yaz("3 en kötü tohum (birincil)", s,
        f"tam {f3(min(tb.values()) if tb else None)} ≥ Babel "
        f"{f3(min(bb.values()) if bb else None)} − 0,02")
    ses = {k: dizi(kayit, "birincil", k, lambda r: acik("birincil", r, "sessiz"))
           for k in ("tam", "babel")}
    e = esli(ses["tam"], ses["babel"])
    yaz("4 sessiz dönem (birincil)", kotu_degil(e), f"tam − Babel {esli_metni(e)}")
    p = {k: ort(dizi(kayit, "birincil", k, lambda r: r["gecikme_s"]["p99"]))
         for k in ("tam", "babel")}
    s = None if None in p.values() else p["tam"] <= p["babel"]
    yaz("5 gecikmenin p99'u (birincil)", s,
        f"tam {f3(p['tam'])} s ≤ Babel {f3(p['babel'])} s")
    kon = {k: kontrol(list(kayit["birincil"][k].values()), onay_s)
           for k in ("tam", "babel")}
    s = None if None in kon.values() else kon["tam"]["pay"] < kon["babel"]["pay"]
    gerekce = (" · %10'u AŞIYOR: gerekçe yazılır"
               if kon["tam"] and kon["tam"]["pay"] > 0.10 else "")
    yaz("6 kontrol payı (birincil)", s,
        (f"tam {kon['tam']['pay']:.1%} < Babel {kon['babel']['pay']:.1%}"
         if None not in kon.values() else "veri yok") + gerekce)
    cc = {k: dizi(kayit, "cephe", k, lambda r: acik("cephe", r))
          for k in ("tam", "babel")}
    e = esli(cc["tam"], cc["babel"])
    yaz("7 yer karıştırıcılı aile (cephe)", kotu_degil(e),
        f"tam − Babel {esli_metni(e)}")
    s = None if None in sonuc else all(sonuc)
    print(f"  K4: {evet(s)}")
    return s


# ---------------------------------------------------------------- K5 · K6
def k5(kayit) -> None:
    print("\n== 6 · K5 · KATMANIN PARÇALARI (S5, betimleyici): tam − kol; "
          "birincilde PDR_açık, ikizde pencere PDR'si ==")
    for h in ("birincil", "ikiz"):
        for kol in ("katmansiz", *ALT):
            e = esli(dizi(kayit, h, "tam", lambda r: teslim(h, r)),
                     dizi(kayit, h, kol, lambda r: teslim(h, r)))
            print(f"  {h:<9} tam − {AD[kol]:<16} {esli_metni(e)}")


def k6(kayit, onay_s: float) -> None:
    print("\n== 7 · K6 · TANILAR (S6, betimleyici): koşu başına ortalama "
          "(ağ toplamı); süreler saniye ==")
    for h in HUCRE:
        kollar = [k for k in D6 if kayit[h].get(k)]
        if not kollar:
            continue
        print(f"  {HAD[h]}" + "".join(f"{AD[k]:>17}" for k in kollar))
        for baslik, adlar in TANI:
            print(f"    {baslik}")
            for ad in adlar:
                deger = [ort({t: r["teshis_toplam"].get(ad, 0)
                              for t, r in kayit[h][k].items()}) for k in kollar]
                print(f"      {ad:<30}" + "".join(
                    f"{v:>17.1f}" if v is not None else f"{'—':>17}"
                    for v in deger))
    print("  TTL'den düşen paket ve kontrol payı (iletiler · MAC onayları), "
          "bütün kollar:")
    for h in HUCRE:
        for kol in HUCRE_KOLLARI[h]:
            rs = list(kayit[h][kol].values())
            if not rs:
                continue
            kon = kontrol(rs, onay_s)
            print(f"    {h:<12} {AD[kol]:<16} TTL {ist.mean(ttl(r) for r in rs):.1f}"
                  f" · kontrol payı {kon['pay']:.2%} = iletiler "
                  f"{kon['ileti']:.2%} + onaylar {kon['onay']:.2%}")


def bolumler(kayit) -> None:
    """Beklentinin "aletin bütün bölümleri dolmalı" denetimi: koşu başına
    boş ya da tanımsız bölümler; yeni sürümde tanı gruplarının dolu sayaçları."""
    print("\n== 9 · KAYDIN BÖLÜMLERİ: boş ya da tanımsız olanlar ==")
    print("  (beklenen boşlar: v0.4.1'e ve OLSR'a özgü bölümler, atfsız düşüş; "
          "ikizde karıştırıcının alan bölümleri ve tespit gecikmesi)")
    for h in HUCRE:
        for kol in HUCRE_KOLLARI[h]:
            for t, r in sorted(kayit[h][kol].items()):
                bos = sorted(k for k, v in r.items()
                             if v is None or v == {} or v == [])
                evre = sorted(k for k, v in r["evre"].items() if v is None)
                grup: dict[str, list[int]] = {}
                for k, v in r["teshis_toplam"].items():
                    if "." in k:
                        g = grup.setdefault(k.split(".")[0], [0, 0])
                        g[0] += bool(v)
                        g[1] += 1
                tani = (" · tanı grupları " + " · ".join(
                    f"{g} {a}/{n}" for g, (a, n) in grup.items())
                    if grup else "")
                print(f"  {h:<12} {AD[kol]:<16} {t}: boş "
                      f"{', '.join(bos) or '—'} · evrede tanımsız "
                      f"{', '.join(evre) or '—'}{tani}")


# ---------------------------------------------------------------- hüküm
HUKUM = (
    ("K0 tutmuyor", "ölçüm geçersiz",
     "sebebi ölçülür, düzeltilir, ilgili adımlar yeniden koşulur"),
    ("K4'ten biri bozuk", "koruma bozuldu",
     "önce tanının ve ablasyonun gösterdiği mekanizma düzeltilir; gerekirse "
     "o mekanizmanın hedefli ablasyonu"),
    ("K1 tutmuyor", "hedef tutmadı",
     "ilk kaldıraç D, kurtarma (`v2/18` §2.5, 27 Kasım kararı); tanılar ve "
     "ablasyonlar kaybın nerede kaldığını gösterir"),
    ("K1 tutuyor, K3 tutmuyor",
     "fark var, karıştırmaya özgü mekanizmaya bağlanamadı (`06` §0.4.5)",
     "ana deneyde \"üstün\" kapıyı şart koştuğu için önce katmanın kendi payı "
     "güçlendirilir; seçenekler o zaman yazılır"),
    ("K1 ve K3 tutuyor, K2 tutmuyor", "kazanç karıştırmaya özgü değil",
     "\"karıştırmayı çözer\" iddiası kurulmaz; kazanç genel diye raporlanır; "
     "5.7'ye geçilir"),
    ("K1–K4 tutuyor", "hedef tuttu", "sürüm donar (5.7: U1, U3) → Faz 6"),
)


def hukum(g0, g1, g2, g3, g4, kisa: bool) -> None:
    print("\n== 8 · HÜKÜM VE SONRAKİ ADIM (beklentinin tablosu, yukarıdan "
          "aşağı) ==")
    if kisa:
        print("  KISA PENCERE (duman): sayılar ölçüm değildir, hüküm karar "
              "değildir; yalnız hesabın baştan sona çalıştığını gösterir.")
    durum = (0 if not g0 else 1 if not g4 else 2 if not g1 else
             3 if not g3 else 4 if not g2 else 5)
    if None in (g1, g2, g3, g4):
        print("  (bazı ölçütlerin verisi yok; hüküm eksik veriyle)")
    kosul, h, adim = HUKUM[durum]
    print(f"  durum: {kosul} → hüküm: {h}")
    print(f"  sonraki adım: {adim}")


def main() -> None:
    dizin = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else D
    kayit, kisa = oku(dizin)
    gorulen = sorted({t for h in HUCRE for k in HUCRE_KOLLARI[h]
                      for t in kayit[h][k]})
    if not gorulen:
        print("kayıt yok")
        return
    tohumlar = tuple(gorulen) if kisa else TOHUMLAR
    print(f"kayıtlar: {dizin} · tohumlar {list(tohumlar)}"
          + (" · KISA PENCERE (duman)" if kisa else ""))
    onay_s = onay_suresi_s()
    g0 = gecerlilik(kayit, kisa, tohumlar)
    hucre_tablolari(kayit, tohumlar, onay_s)
    g1, g2, g3 = k1(kayit), k2(kayit), k3(kayit)
    g4 = k4(kayit, onay_s)
    k5(kayit)
    k6(kayit, onay_s)
    hukum(g0, g1, g2, g3, g4, kisa)
    bolumler(kayit)


if __name__ == "__main__":
    main()
