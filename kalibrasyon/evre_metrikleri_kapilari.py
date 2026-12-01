"""
EVRE METRİKLERİNİN DOĞRULAMA KAPILARI — adım ⑤, `08-EVRE-METRIKLERI.md` §05.

Üretici:
    PYTHONIOENCODING=utf-8 python -u kalibrasyon/evre_metrikleri_kapilari.py

🔴 NEDEN VAR
============
Bu projede bir ölçüm aleti, ölçtüğü şey kadar sınanır. Evre metrikleri
protokolleri ayırt etmek için kullanılacak; kullanılmadan ÖNCE kendilerinin
doğru şeyi ölçtüğü gösterilmelidir.

    G1 · BOŞ KOL      karıştırıcısız kolda metrikler SUSUYOR mu
    G1-P              aynısı GERÇEK protokollerle (`1p`, K-196)
    G2 · TEKDÜZELİK   şok derinliği ŞİDDETLE artıyor mu
    G3 · IZGARA FAZI  sonuç örnekleme fazına bağlı mı
    G4 · BULANIKLIK   doğum-anına-göre kovalama geçerli mi

⚠️ G1'in tespit maddesi kâhinle KOŞAMAZ: kâhin hiç kopma beyan etmiyor.
M4'ün boş kol kapısı G1-P'dedir — gerçek protokol kayıpları ve beyanları
zamanda kümelendiği için K-193'te orada ilk kez KALDI ve hata payı
kümelenmeye dayanıklı yapıldı (K-196). G1-P ~20 dk (8 koşu, 8 işçi).

🔒 KÂHİN KULLANILIYOR, koşum aleti değil. Sebep: kâhin karıştırıcısız statik
kolda PDR 1,000 veriyor, yani "şok derinliği sıfır olmalı" iddiası ORADA
keskin. Aptal bir koşum aletiyle PDR zaten 0,1–0,4 olurdu ve sıfırdan sapma
metriğin mi yoksa protokolün mü olduğu ayırt edilemezdi.
"""

from __future__ import annotations

import statistics as ist
import sys
import time
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
if str(KOK) not in sys.path:
    sys.path.insert(0, str(KOK))

from sim2.kosum.kosu import Kosu  # noqa: E402
from sim2.kosum.kurulum import kurulum_yap  # noqa: E402
from sim2.olcum.evre import IZGARA_ADIMI_S, Evreler, evre_sozlugu  # noqa: E402
from sim2.olcum.metrikler import yuzdelik  # noqa: E402
from sim2.yapilandirma.konfig import Konfig  # noqa: E402
from kalibrasyon import dunya_secimi as DS  # noqa: E402  (K-183)
from kalibrasyon.kahin import EnGuvenilirKahin, KanalGrafigi  # noqa: E402

TOHUMLAR = (1000, 1001, 1002)


def _kos(senaryo: str, tohum: int, **ek):
    kfg = DS.konfig(kol="evre_kapi", senaryo=senaryo, tohum=tohum, **ek)
    kur = kurulum_yap(kfg)
    grafik = KanalGrafigi(kur)
    t0 = time.perf_counter()
    Kosu(kur, lambda i: EnGuvenilirKahin(i, grafik)).kostur()
    return kur, kfg, time.perf_counter() - t0


def _evre(kur, kfg, izgara_kaymasi_s: float = 0.0):
    bas, bitis = kfg.olcum_penceresi
    p99 = yuzdelik(kur.paket_defteri.gecikmeler(True), 99)
    return evre_sozlugu(kur.paket_defteri, kur.rota_defteri,
                        bas_s=bas,
                        acilma_s=kfg.karistirici_baslangic_s
                        + izgara_kaymasi_s,
                        bitis_s=bitis, gecikme_p99_s=p99)


def _baslik(metin: str) -> None:
    print("\n" + "=" * 78)
    print(metin)
    print("=" * 78)


# ==========================================================================
def g1_bos_kol() -> bool:
    """Karıştırıcısız kolda metrikler susuyor mu?

    🔴 Bir metrik, karıştırıcı YOKKEN bir şok gösteriyorsa karıştırmayı
    değil BAŞKA bir şeyi ölçüyordur. Bu kapı, geri kalan her sayının
    okunabilir olup olmadığını belirler.
    """
    _baslik("G1 - BOS KOL  (statik-yok, en guvenilir kahin)")
    print("  OLCUT (KOL DUZEYINDE): ortalama sok_derinligi 0'dan 2 SE icinde")
    print("         her tohumda toparlanma_suresi = 0 · tespit SANSURLU")
    print()
    print("  🔴 VERDIKT TOHUM BASINA DEGIL, KOL ORTALAMASINDA VERILIR.")
    print("     Tohum basina 2 SE testi TANIM GEREGI tohumlarin ~%5'inde")
    print("     kalir; uc tohumda en az birinin kalma olasiligi ~%14. Yani")
    print("     tohum basina bir kapi, DOGRU bir metrigi rastgele reddeder.")
    print("     Sok derinligi zaten kol duzeyinde okunuyor (08 §06/2).")
    print()
    print(f"  {'tohum':>6} {'pdr_temiz':>10} {'sok_der':>9} {'2SE':>8} "
          f"{'tamlik':>8} {'top_sure':>9} {'tespit':>8}")
    derinlikler, seler = [], []
    zaman_ok = True
    for tohum in TOHUMLAR:
        kur, kfg, _ = _kos("statik-yok", tohum)
        s = _evre(kur, kfg)
        d, se = s["sok_derinligi"], s["sok_derinligi_se"]
        derinlikler.append(d)
        seler.append(se or 0.0)
        zaman_ok &= (s["toparlanma_suresi_s"] == 0.0
                     and s["tespit_gecikmesi_s"] is None)
        print(f"  {tohum:>6} {s['pdr_temiz']:>10.4f} {d:>+9.5f} "
              f"{2.0 * (se or 0.0):>8.5f} {s['toparlanma_tamligi']:>8.4f} "
              f"{s['toparlanma_suresi_s']!s:>9} "
              f"{s['tespit_gecikmesi_s']!s:>8}")
    ort = ist.mean(derinlikler)
    ort_se = ist.mean(seler) / len(derinlikler) ** 0.5
    icinde = abs(ort) <= 2.0 * ort_se
    hepsi = icinde and zaman_ok
    print(f"\n  KOL ORTALAMASI  sok_derinligi {ort:+.6f}  "
          f"2 SE {2.0 * ort_se:.6f}  "
          f"{'ICINDE' if icinde else '🔴 DISINDA'}")
    print(f"  zaman metrikleri (her tohumda) : "
          f"{'TAMAM' if zaman_ok else '🔴 KIRIK'}")
    print(f"\n  G1 : {'GECTI' if hepsi else 'KALDI'}")
    print("  ⚠️ TESPIT SUTUNU BOS YERE GECIYOR: kahin hic kopma BEYAN")
    print("     ETMIYOR, metrik tanim geregi None doner. M4'un bos kol kapisi")
    print("     gercek protokollerle G1-P'de (`1p`).")
    return hepsi


# ==========================================================================
# G1-P · BOŞ KOL, GERÇEK PROTOKOLLER (K-196)
# ==========================================================================
# Rakip kümesi AODV · OLSRv2 · Babel (K-242 · K-244). K-196'nın ölçtüğü küme
# Faz 4'ün rakipleriydi (AODV · OLSR · AOMDV · DESPARETE; kaydedilen sonuç
# `v2/08` §05). Küme değişirse kapı yeniden koşulur. Faz 5.7 (30 Kasım 2026):
# DESPARETE, ölçülecek sürüm olan DESPARETE 6'nın tam sürümüyle koşar
# (önceki `desparete` v0.4.1'di, K-249'un kuyruğu).
G1P_PROTOKOLLER: tuple[str, ...] = ("aodv", "olsrv2", "babel", "desparete6")
G1P_TOHUMLAR: tuple[int, ...] = (1000, 1001)


class _EskiEvreler(Evreler):
    """🔒 YALNIZ KARŞILAŞTIRMA: K-196 öncesi kural — SE yalnız
    Agresti–Caffo, M4 boş hipotezi Poisson. Tam kovalı temiz evrede eski
    modülle birebir (ortalama aynı, varyans = ortalama → Poisson)."""

    def _kume_se(self):
        return None

    def _kova_momentleri(self, sirali):
        ort, _ = super()._kova_momentleri(sirali)
        return ort, ort


def _g1p_is(is_) -> dict:
    """Havuz işçisi — bir (protokol, tohum) koşusu; aynı defterlerden hem
    bugünkü hem eski kural."""
    from kalibrasyon.aodv_uygunluk import _fabrika

    protokol, tohum = is_
    kfg = DS.konfig(kol="evre_kapi_p", senaryo="statik-yok", tohum=tohum,
                    trafik_deseni="yere_toplama")
    kur = kurulum_yap(kfg)
    t0 = time.perf_counter()
    Kosu(kur, _fabrika(protokol, kfg)).kostur()
    sure = time.perf_counter() - t0
    bas, bitis = kfg.olcum_penceresi
    acilma = kfg.karistirici_baslangic_s
    s = _evre(kur, kfg)
    e = Evreler(kur.paket_defteri, bas, acilma, bitis)
    eski = _EskiEvreler(kur.paket_defteri, bas, acilma, bitis)
    rd = kur.rota_defteri
    ort, var = e._kova_momentleri(sorted(rd.beyan_anlari("kopma")))
    return {"protokol": protokol, "tohum": tohum, "sure_s": round(sure, 1),
            "pdr_temiz": s["pdr_temiz"], "sok": s["sok_derinligi"],
            "sok_se": s["sok_derinligi_se"],
            "sok_se_eski": eski.sok_derinligi()[1],
            "kume_se": e._kume_se(),
            "top_sure": s["toparlanma_suresi_s"],
            "top_sure_eski": eski.toparlanma_suresi(),
            "tespit": s["tespit_gecikmesi_s"],
            "tespit_eski": eski.tespit_gecikmesi(rd),
            "beyan_etmiyor": rd.beyan_etmiyor,
            "kova_ort": ort, "kova_var": var}


def g1p_bos_kol_protokoller(isci: int = 8) -> bool:
    """Karıştırıcısız kolda metrikler GERÇEK protokollerle de susuyor mu?

    🔴 K-193'ün yan bulgusu: G1 kâhinle geçmişti (kayıplar bağımsız), ama
    OLSR'da M4 3/3 tohumda "tespit" etti. Ölçüt koşudan ÖNCE yazıldı
    (`arsiv/teshis/evre_g1p_2026-09-28/beklenti.md`):
        M4  yanlış tespit (sansürsüz)            ≤ 1 / 8 koşu
        M3  toparlanma_suresi ≠ 0                ≤ 1 / 8 koşu
        M1  kol ortalaması 2 SE dışında          ≤ 1 / 4 protokol
    Aynı defterlerden K-196 öncesi kural da basılır (yalnız karşılaştırma).
    """
    from multiprocessing import Pool

    _baslik("G1-P - BOS KOL, GERCEK PROTOKOLLER  (statik-yok, yere toplama)")
    isler = [(p, t) for p in G1P_PROTOKOLLER for t in G1P_TOHUMLAR]
    with Pool(min(isci, len(isler))) as havuz:
        sonuc = havuz.map(_g1p_is, isler, chunksize=1)
    print(f"  {'protokol':>10} {'tohum':>6} {'pdr_t':>6} {'sok':>8} "
          f"{'2SE':>7} {'2SE_es':>7} {'top':>5} {'top_es':>6} "
          f"{'tespit':>6} {'tsp_es':>6} {'kova m/v':>11} {'sure':>6}")
    for r in sonuc:
        print(f"  {r['protokol']:>10} {r['tohum']:>6} {r['pdr_temiz']:>6.3f} "
              f"{r['sok']:>+8.4f} {2 * r['sok_se']:>7.4f} "
              f"{2 * r['sok_se_eski']:>7.4f} {r['top_sure']!s:>5} "
              f"{r['top_sure_eski']!s:>6} {r['tespit']!s:>6} "
              f"{r['tespit_eski']!s:>6} "
              f"{r['kova_ort']:>5.2f}/{r['kova_var']:<5.1f} "
              f"{r['sure_s']:>6.0f}")
    hepsi = _g1p_hukum(sonuc)
    import json
    print("  KAYIT " + json.dumps(sonuc, ensure_ascii=False))
    return hepsi


def _g1p_hukum(sonuc: list[dict]) -> bool:
    """G1-P'nin hükmü bir koşu kaydından (canlı koşuda ve `hukum` kipinde
    aynı kod). K-256 (1 Aralık 2026): M4 maddesinde `EVRE_YORUMLANAMAZ`ın
    `"G1P_M4"` kaydı uygulanır; kayıtlı protokolün tespitleri sayılmaz,
    satırı basılır. Ölü kayıt (kayıtlı protokolde artık tespit yok) kapıyı
    kırmızı yakar."""
    protokoller = list(dict.fromkeys(r["protokol"] for r in sonuc))
    muaf = _muaf("G1P_M4")
    tespitli = [r for r in sonuc if r["tespit"] is not None]
    tespit = sum(r["protokol"] not in muaf for r in tespitli)
    tespit_eski = sum(r["tespit_eski"] is not None for r in sonuc)
    top = sum(r["top_sure"] != 0.0 for r in sonuc)
    top_eski = sum(r["top_sure_eski"] != 0.0 for r in sonuc)
    susan = [f"{r['protokol']}/{r['tohum']}" for r in sonuc
             if r["beyan_etmiyor"]]
    disinda = disinda_eski = 0
    for p in protokoller:
        rr = [r for r in sonuc if r["protokol"] == p]
        ort = ist.mean(r["sok"] for r in rr)
        n = len(rr) ** 0.5
        se = ist.mean(r["sok_se"] for r in rr) / n
        se_eski = ist.mean(r["sok_se_eski"] for r in rr) / n
        disinda += abs(ort) > 2.0 * se
        disinda_eski += abs(ort) > 2.0 * se_eski
        print(f"  KOL {p:>10}: sok ort {ort:+.4f} · 2 SE {2 * se:.4f} "
              f"(eski {2 * se_eski:.4f})")
    n = len(sonuc)
    print(f"\n  M4 yanlis tespit : {tespit}/{n}   (eski kural {tespit_eski}/{n})"
          f"{'  · beyan etmeyen: ' + ', '.join(susan) if susan else ''}")
    olu = False
    for p in sorted(muaf & set(protokoller)):
        bunlar = [f"{r['tohum']} ({r['tespit']:.0f} s)" for r in tespitli
                  if r["protokol"] == p]
        if bunlar:
            print(f"  🟡 M4 tespiti KAYITLI (EVRE_YORUMLANAMAZ): {p} "
                  f"{', '.join(bunlar)} — {EVRE_YORUMLANAMAZ[p]['G1P_M4']}")
        else:
            olu = True
            print(f"  🔴 {p}: G1P_M4 kaydi OLU — protokolde artik tespit yok;"
                  f" kayit kaldirilmali (muafiyet bayatligini gizleyemez)")
    print(f"  M3 toparlanma≠0  : {top}/{n}   (eski kural {top_eski}/{n})")
    print(f"  M1 2 SE disinda  : {disinda}/{len(protokoller)}   "
          f"(eski kural {disinda_eski}/{len(protokoller)})")
    hepsi = tespit <= 1 and top <= 1 and disinda <= 1 and not olu
    print(f"\n  G1-P : {'GECTI' if hepsi else 'KALDI'}")
    return hepsi


# ==========================================================================
def g2_tekduzelik() -> bool:
    """Şok derinliği karıştırıcı şiddetiyle tekdüze artıyor mu?

    ⚠️ KISA PENCERE KULLANILIR ve bu beyan edilir: sorulan şey çalışma
    noktasındaki bir DEĞER değil, bir SIRALAMA. Tam uzunluk koşular dört
    güç × üç tohumda saatler sürerdi ve sıralamayı değiştirmezdi.
        ısınma 20 · açılma 80 · ölçüm sonu 110 · koşu sonu 130
    TEMİZ 60 s · ŞOK 15 s (tam pencere) · TOPARLANMA 15 s
    """
    _baslik("G2 - TEKDUZELIK  (sok derinligi siddetle artiyor mu)")
    print("  OLCUT: hicbir DUSUS, iki noktanin BIRLESIK 2 SE'sini asmayacak")
    print()
    print("  🔴 ILK YAZDIGIM OLCUT 'KESIN MONOTON ARTIS' IDI — ve o olcut")
    print("     SINANAMAZ. Iki noktanin gercek degeri de sifirsa (zayif")
    print("     karistiricida oyle), gurultu yuzunden ~%50 olasilikla dusus")
    print("     gorunur; yani DOGRU bir metrik yarisi yarisina kalirdi.")
    print("     Duzeltilen sey esik degil TANIM: 'artis' bir olcumdur ve")
    print("     olculen her sey hata payiyla birlikte okunur.")
    print()
    kisa = dict(isinma_s=20.0, karistirici_baslangic_s=80.0,
                olcum_bitis_s=110.0, kosu_bitis_s=130.0)
    print(f"  {'guc_dBm':>9} {'sok_derinligi (3 tohum ort)':>30} {'SE':>9} "
          f"{'onceki ile fark':>16} {'karar':>18}")
    onceki, onceki_se, hepsi = None, None, True
    for guc in (-30.0, -21.0, -15.0, -9.0):
        derinlikler, seler = [], []
        for tohum in TOHUMLAR:
            kur, kfg, _ = _kos("statik-surekli", tohum,
                               karistirici_guc_override_dbm=guc, **kisa)
            s = _evre(kur, kfg)
            if s["sok_derinligi"] is not None:
                derinlikler.append(s["sok_derinligi"])
                seler.append(s["sok_derinligi_se"])
        ort = ist.mean(derinlikler)
        se = ist.mean(seler) / len(derinlikler) ** 0.5
        if onceki is None:
            karar = "—"
        else:
            fark = ort - onceki
            bant = 2.0 * (se ** 2 + onceki_se ** 2) ** 0.5
            if fark >= 0.0:
                karar = "artis"
            elif -fark <= bant:
                karar = "fark YOK (gurultu)"
            else:
                karar = "🔴 GERCEK DUSUS"
                hepsi = False
            print(f"  {guc:>9.1f} {ort:>30.5f} {se:>9.5f} "
                  f"{fark:>+16.5f} {karar:>18}")
            onceki, onceki_se = ort, se
            continue
        print(f"  {guc:>9.1f} {ort:>30.5f} {se:>9.5f} "
              f"{'—':>16} {karar:>18}")
        onceki, onceki_se = ort, se
    print(f"\n  G2 : {'GECTI' if hepsi else 'KALDI'}")
    if not hepsi:
        print("  🔴 Olcum hatasini ASAN bir dusus var — metrik 'sok")
        print("     derinligi' adini hak etmiyor.")
    return hepsi


# ==========================================================================
def g3_izgara_fazi() -> bool:
    """Izgarayı yarım adım kaydır — kararlar değişiyor mu?

    🔒 Bu kapı doğrudan 8 Eylül dersinden geliyor: ρ'nun üç sabit örnekleme
    anı darbe periyoduyla ÖRTÜŞÜYORDU ve bu sonradan fark edilmişti. Aynı
    hatayı bu sefer yapıdan önce sınıyoruz.
    """
    _baslik("G3 - IZGARA FAZI  (yarim adim kaydir, karar degismesin)")
    print("  OLCUT: hicbir karar kendi hata payindan fazla degismeyecek\n")
    print(f"  {'tohum':>6} {'sok_der':>10} {'kaydirilmis':>12} "
          f"{'fark':>9} {'2SE':>9} {'gecti':>7}")
    hepsi = True
    for tohum in TOHUMLAR:
        kur, kfg, _ = _kos("statik-surekli", tohum)
        a = _evre(kur, kfg)
        b = _evre(kur, kfg, izgara_kaymasi_s=0.5 * IZGARA_ADIMI_S)
        fark = abs(a["sok_derinligi"] - b["sok_derinligi"])
        bant = 2.0 * (a["sok_derinligi_se"] or 0.0)
        gecti = fark <= bant
        hepsi &= gecti
        print(f"  {tohum:>6} {a['sok_derinligi']:>10.5f} "
              f"{b['sok_derinligi']:>12.5f} {fark:>9.5f} {bant:>9.5f} "
              f"{'EVET' if gecti else 'HAYIR':>7}")
    print(f"\n  G3 : {'GECTI' if hepsi else 'KALDI'}")
    return hepsi


# ==========================================================================
def g4_bulaniklik() -> bool:
    """Doğum anına göre kovalamanın bulanıklığı bir ızgara adımını aşıyor mu?

    🔴 Bugün geçmesi bir GARANTİ DEĞİLDİR: koşum aletleri rota beklemez.
    Gerçek bir AODV rota keşfi sırasında paketi kuyrukta tutar ve p99'u
    saniyelere çıkabilir. Bu kapı HER KOLDA, HER PROTOKOLLE yeniden koşar.
    """
    _baslik("G4 - BULANIKLIK  (gecikme p99 / izgara adimi)")
    print("  OLCUT: oran < 1 — yoksa evre atfetme kurali yeniden yazilmali\n")
    print(f"  {'senaryo':>18} {'p99_s':>10} {'oran':>8} {'gecti':>7}")
    hepsi = True
    for senaryo in ("statik-yok", "statik-surekli"):
        kur, kfg, _ = _kos(senaryo, 1000)
        s = _evre(kur, kfg)
        oran = s["bulaniklik_orani"]
        gecti = oran is not None and oran < 1.0
        hepsi &= gecti
        print(f"  {senaryo:>18} {oran * IZGARA_ADIMI_S:>10.6f} "
              f"{oran:>8.4f} {'EVET' if gecti else 'HAYIR':>7}")
    print(f"\n  G4 : {'GECTI' if hepsi else 'KALDI'}")
    return hepsi


# ==========================================================================
# G1ç · G2ç · G4ç — ÇİZELGELİ KARIŞTIRICI (K-209, `v2/08` §08)
# ==========================================================================
# Rakip kümesi AODV · OLSRv2 · Babel (K-242; Faz 4b'de üçüncüsü JarmRout'tu,
# K-229 · K-236); metrikler bu protokollere uygulanacağı için çizelgeli
# kapılar onlarla koşar. Faz 5.7 (30 Kasım 2026): DESPARETE 6'nın tam sürümü
# (önceki `desparete` v0.4.1'di).
CIZ_PROTOKOLLER: tuple[str, ...] = ("aodv", "olsrv2", "babel", "desparete6")
CIZ_TOHUMLAR: tuple[int, ...] = (1003, 1004)

# 🔒 K-239 · EVRE METRİKLERİ YORUMLANAMAYAN PROTOKOL (`v2/08` §08). G1ç'nin
# kuralı D'si iki tohumda 2 SE dışında kalan protokolün M2'sini "yorumlanamaz
# (ÖNCE referansı durağan değil)" diye yazar; G4ç'de `p99 ≥ açık süre` olan
# protokolün evre atfı bulanıktır. Kayıtlı protokol o maddenin hükmünün
# DIŞINDA kalır, satırı basılır ve etiketlenir; öteki maddeler onu saymaya
# devam eder. Girme şartı U1'in açıklanmış hücreleriyle aynı: sebep ÖLÇÜLMÜŞ,
# kusur izleri dışlanmış. Ölü kayıt: kayıtlı protokol o maddeyi artık
# sağlıyorsa kapı KIRMIZI yanar (muafiyet kendi bayatlığını gizleyemez).
# Koşumda ölçülmeyen protokolün kaydı ölü sayılmaz.
EVRE_YORUMLANAMAZ: dict[str, dict[str, str]] = {
    "jarmrout": {
        "G1c": ("JarmRout-b · K-239: D iki tohumda 2 SE disinda, isaretler "
                "zit (1003 -0,029 · 1004 +0,035); karistiricisiz kolda PDR "
                "duragan degil: 1003'te kosu boyunca dusus (-0,032/100 s, "
                "RREQ yeniden yayini %20 artiyor), iki tohumda pencere sonu "
                "bosalmasi (trafik 320 s'de durunca sel soner, son 5 s'de "
                "doganlarin PDR'si 0,53 · 0,59; son sessiz donem bu bolgede). "
                "arsiv/teshis/faz4b_kapi_teshis_2026-10-13/"),
        "G4c": ("JarmRout-b · K-239: p99 28,0 · 29,7 s > acik sure 15 s, "
                "sizinti 0,18 · 0,22; gecikme kuyrugu rota bekleyisi: 15 s "
                "ustu teslimlerin %98,7-100'u rota tamponundan, bekleyis payi "
                "medyani 0,96, yolun p99'u 4,1-5,0 s; kesif selin altinda "
                "uzar (p99 26-27 s), ortak tamponun omru 30 s (K-238). "
                "arsiv/teshis/faz4b_kapi_teshis_2026-10-13/"),
    },
    # K-256 (1 Aralık 2026): G1-P'nin M4 maddesi. Kayıtlı protokolün tespit
    # gecikmesi "yorumlanamaz" diye raporlanır; öteki evre metrikleri ve
    # `PDR_açık` bu kayıttan etkilenmez.
    "desparete6": {
        "G1P_M4": ("DESPARETE 6 · K-256: statik-yok 1000'de 292-293 s "
                   "kovasinda 8 kopma beyani (esik 5); sekizi de ardili "
                   "gecit olan sekiz dugumden, sebep ilanin omru (B4 kural "
                   "4, 18): gecidin selami bildirdigi araligin 3,5 katindan "
                   "(1,93 s) en cok 0,03 s gec ulasti; yollar 0,00-0,50 s "
                   "icinde geri kuruldu; fiziksel kopma 0, kural disi beyan "
                   "0/28. Tek olay, gecide bagli butun dugumlerde ayni "
                   "saniyede beyan doguruyor. "
                   "arsiv/teshis/faz5_7_g1p_teshis_2026-12-01/"),
    },
}
# 🔒 DD-12 (JARM-3) · KAYIT ÖLÇÜLDÜĞÜ KODA BAĞLI: protokol → (dosya, özet).
# Özet `tests2/test_donma.py`deki donmuş özet; kod değişirse kayıt geçersiz
# olur ve kapı protokolü yeniden yargılar. JarmRout K-242'den beri rakip
# değil: kaydı Faz 4b'nin kaydıdır, yeniden koşulursa yeniden ölçülür.
EVRE_YORUMLANAMAZ_KOD: dict[str, tuple] = {
    "jarmrout": ("jarmrout.py", "569dcc17f51a0607cef3d01a7f1753f1"),
    # K-256: DESPARETE 6'nın dokuz dosyası (`tests2/test_donma.py`'deki
    # donmuş özetler; 5.7'nin kopyasıyla birebir).
    "desparete6": (
        ("desparete6.py", "342f0f4fe0096f818207a213a1aa0a99"),
        ("desparete6_bag.py", "cf55831a8a0bb0f85ad8a4a442b3acf3"),
        ("desparete6_bekletme.py", "90cf3ba89aaec5e1c2b86e01746eefba"),
        ("desparete6_bicim.py", "926f2e4486e7372b7c99d8346fed6492"),
        ("desparete6_iletim.py", "5ac528c6dfab79296be0d4379638941f"),
        ("desparete6_kanit.py", "cf513dfd9b83d0ab73df211d69d32b30"),
        ("desparete6_komsu.py", "f268c4fa5e7d8b5252610accb6216bc2"),
        ("desparete6_kontrol.py", "1e3a965ff83115abcaa65ac2f85d35fb"),
        ("desparete6_yol.py", "50b8b590b11b085a2e887badc32b9d1d"),
    ),
}


def _muaf(madde: str) -> set[str]:
    """`madde`de kayıtlı ve kaydı bugünkü koduna uyan protokoller. Kod kaydı
    tek bir (dosya, özet) ya da birkaç (dosya, özet) çiftidir."""
    from sim2.cekirdek.kimlik import dosya_hash
    cikti = set()
    for p, m in EVRE_YORUMLANAMAZ.items():
        if madde not in m:
            continue
        kod = EVRE_YORUMLANAMAZ_KOD.get(p)
        ciftler = () if kod is None else (
            (kod,) if isinstance(kod[0], str) else kod)
        degisen = [d for d, h in ciftler
                   if dosya_hash(KOK / "protokoller" / d) != h]
        if degisen:
            print(f"  🔴 {p}: EVRE_YORUMLANAMAZ kaydi baska bir kodun "
                  f"({', '.join(degisen)} ozeti degisti) — kayit uygulanmaz")
            continue
        cikti.add(p)
    return cikti


def _d_se(e: Evreler, temiz: float, n_t: int, sessiz: float,
          n_s: int) -> float:
    """`D = PDR(sessiz) − PDR(TEMİZ)`in hata payı — K-196'nın kuralı, GERÇEK
    pencere uzunluğuyla: `max(Agresti–Caffo, s_L · √(L/T_s + L/T))`.
    M1'in `√(1 + L/T)`i tek bir `L` penceresi içindir (`L/L = 1`); sessiz
    dönemlerin birleşimi `T_s` saniyedir."""
    kume = e._kume_se()
    se = e._se(temiz, n_t, sessiz, n_s)
    if kume is None:
        return se
    s_l = kume / (1.0 + e.pencere_s / (e.acilma_s - e.bas_s)) ** 0.5
    t_s = sum(b - a for a, b in e.donemler(acik=False))
    return max(se, s_l * (e.pencere_s / t_s
                          + e.pencere_s / (e.acilma_s - e.bas_s)) ** 0.5)


def _ciz_is(is_) -> dict:
    """Havuz işçisi: (senaryo, protokol, tohum, ek) → çizelgeli evre özeti.
    Karıştırıcısız kolda çizelge HAYALETTİR (`tehdit_acik_s`, `_sessiz_s`)."""
    from kalibrasyon.aodv_uygunluk import _fabrika
    from sim2.kosum.sonuc import karistirici_cizelgesi

    senaryo, protokol, tohum, ek = is_
    kfg = DS.konfig(kol="evre_kapi_c", senaryo=senaryo, tohum=tohum,
                    trafik_deseni="yere_toplama", **dict(ek))
    kur = kurulum_yap(kfg)
    if protokol == "en_guvenilir_kahin":
        grafik = KanalGrafigi(kur)
        fabrika = lambda i: EnGuvenilirKahin(i, grafik)
    else:
        fabrika = _fabrika(protokol, kfg)
    t0 = time.perf_counter()
    Kosu(kur, fabrika).kostur()
    sure = time.perf_counter() - t0
    cizelge = (karistirici_cizelgesi(kur)
               or (kfg.tehdit_acik_s, kfg.tehdit_sessiz_s))
    bas, bitis = kfg.olcum_penceresi
    acilma = kfg.karistirici_baslangic_s
    p99 = yuzdelik(kur.paket_defteri.gecikmeler(True), 99)
    s = evre_sozlugu(kur.paket_defteri, kur.rota_defteri, bas_s=bas,
                     acilma_s=acilma, bitis_s=bitis, gecikme_p99_s=p99,
                     cizelge=cizelge)
    e = Evreler(kur.paket_defteri, bas, acilma, bitis, cizelge=cizelge)
    d_se = (None if s["pdr_temiz"] is None or s["pdr_sessiz"] is None else
            _d_se(e, s["pdr_temiz"], s["pdr_temiz_n"], s["pdr_sessiz"],
                  s["pdr_sessiz_n"]))
    return {"senaryo": senaryo, "protokol": protokol, "tohum": tohum,
            "sure_s": round(sure, 1), "cizelge": list(cizelge),
            "hayalet": karistirici_cizelgesi(kur) is None,
            "pdr_temiz": s["pdr_temiz"], "pdr_acik": s["pdr_acik"],
            "pdr_sessiz": s["pdr_sessiz"], "sok": s["sok_derinligi"],
            "sok_se": s["sok_derinligi_se"],
            "d": (None if d_se is None
                  else s["pdr_sessiz"] - s["pdr_temiz"]), "d_se": d_se,
            "m2": s["toparlanma_tamligi"], "tespit": s["tespit_gecikmesi_s"],
            "beyan_etmiyor": kur.rota_defteri.beyan_etmiyor,
            "p99_s": p99, "bulaniklik_evre": s["bulaniklik_orani_evre"],
            "sizinti": s["evre_sizinti"]}


def _ciz_tablo(sonuc: list[dict]) -> None:
    print(f"  {'protokol':>18} {'tohum':>5} {'temiz':>6} {'acik':>6} "
          f"{'sessiz':>6} {'M1':>7} {'2SE':>6} {'D':>7} {'2SE_D':>6} "
          f"{'M4':>5} {'p99':>6} {'siz':>6} {'sure':>6}")
    for r in sonuc:
        def f(x, bi="{:>6.3f}"):
            return f"{'—':>6}" if x is None else bi.format(x)
        print(f"  {r['protokol']:>18} {r['tohum']:>5} {f(r['pdr_temiz'])} "
              f"{f(r['pdr_acik'])} {f(r['pdr_sessiz'])} "
              f"{f(r['sok'], '{:>+7.3f}')} {f(r['sok_se'] and 2 * r['sok_se'])} "
              f"{f(r['d'], '{:>+7.3f}')} {f(r['d_se'] and 2 * r['d_se'])} "
              f"{r['tespit']!s:>5} {f(r['p99_s'])} {f(r['sizinti'])} "
              f"{r['sure_s']:>6.0f}")


def g1c_bos_kol_cizelge(isci: int = 8) -> bool:
    """G1ç — birincil hücrenin hareketliliğinde (formasyon · yere toplama)
    karıştırıcısız kol, HAYALET çizelgeyle. Ölçüt koşudan ÖNCE yazıldı
    (`v2/08` §08, `arsiv/teshis/evre_cizelge_2026-10-01/beklenti.md`):
        M4  yanlış tespit (ilk açık dönemde)          ≤ 1 / 8 koşu
        M1  kol ortalaması 2 SE dışında              ≤ 1 / 4 protokol
        D   iki tohumda da 2 SE dışında kalan protokol YOK
    D'de kalan protokolün M2'si "yorumlanamaz (ÖNCE referansı durağan
    değil)" — düzeltilmiş sayı üretilmez."""
    from multiprocessing import Pool

    _baslik("G1c - BOS KOL, HAYALET CIZELGE  (formasyon-yok, yere toplama)")
    isler = [("formasyon-yok", p, t, ()) for p in CIZ_PROTOKOLLER
             for t in CIZ_TOHUMLAR]
    with Pool(min(isci, len(isler))) as havuz:
        sonuc = havuz.map(_ciz_is, isler, chunksize=1)
    hepsi = _g1c_hukum(sonuc)
    import json
    print("  KAYIT " + json.dumps(sonuc, ensure_ascii=False))
    return hepsi


def _g1c_hukum(sonuc: list[dict]) -> bool:
    """G1ç'nin hükmü — koşum da `hukum` kipi de buradan geçer."""
    _ciz_tablo(sonuc)
    protokoller = list(dict.fromkeys(r["protokol"] for r in sonuc))
    muaf = _muaf("G1c")
    tespit = sum(r["tespit"] is not None for r in sonuc)
    disinda = 0
    yorumlanamaz, kayitli, olu = [], [], []
    for p in protokoller:
        rr = [r for r in sonuc if r["protokol"] == p]
        ort = ist.mean(r["sok"] for r in rr)
        se = ist.mean(r["sok_se"] for r in rr) / len(rr) ** 0.5
        disinda += abs(ort) > 2.0 * se
        if all(r["d"] is not None and abs(r["d"]) > 2.0 * r["d_se"]
               for r in rr):
            (kayitli if p in muaf else yorumlanamaz).append(p)
        elif p in muaf:
            olu.append(p)
        print(f"  KOL {p:>10}: M1 ort {ort:+.4f} · 2 SE {2 * se:.4f} · "
              f"D {[round(r['d'], 4) for r in rr]}")
    n = len(sonuc)
    print(f"\n  M4 yanlis tespit : {tespit}/{n}")
    print(f"  M1 2 SE disinda  : {disinda}/{len(protokoller)}")
    print(f"  D iki tohumda disarida (M2 yorumlanamaz): {yorumlanamaz or 'yok'}")
    for p in kayitli:
        print(f"  🟡 D disarida, KAYITLI (EVRE_YORUMLANAMAZ): {p} — "
              f"{EVRE_YORUMLANAMAZ[p]['G1c']}")
    if olu:
        print(f"  🔴 OLU KAYIT — D artik iki tohumda disarida degil, kayit "
              f"silinmeli: {olu}")
    hepsi = tespit <= 1 and disinda <= 1 and not yorumlanamaz and not olu
    print(f"\n  G1c : {'GECTI' if hepsi else 'KALDI'}")
    return hepsi


def _g3c_is(tohum: int) -> dict:
    """Havuz işçisi: birincil hücrede kâhin; ızgara fazı 0 ve yarım adım."""
    from sim2.kosum.sonuc import karistirici_cizelgesi
    kur, kfg, _ = _kos("formasyon-surekli", tohum,
                       trafik_deseni="yere_toplama",
                       tehdit_senaryosu="derin_sizma")
    cizelge = karistirici_cizelgesi(kur)
    bas, bitis = kfg.olcum_penceresi
    p99 = yuzdelik(kur.paket_defteri.gecikmeler(True), 99)
    s = [evre_sozlugu(kur.paket_defteri, kur.rota_defteri, bas_s=bas,
                      acilma_s=kfg.karistirici_baslangic_s + k,
                      bitis_s=bitis, gecikme_p99_s=p99, cizelge=cizelge)
         for k in (0.0, 0.5 * IZGARA_ADIMI_S)]
    return {"tohum": tohum, "sok": [x["sok_derinligi"] for x in s],
            "sok_se": s[0]["sok_derinligi_se"],
            "tespit": [x["tespit_gecikmesi_s"] for x in s]}


def g3c_izgara_fazi_cizelge(isci: int = 8) -> bool:
    """G3ç — G3'ün referans dünya karşılığı (Faz 4.5, 8 Ekim 2026).

    🔒 G3 eski çekirdek hücrede (`statik-surekli`) koşar; referans dünyada
    o hücre tabandadır (kâhin PDR ~0,03, K-206): M1 ≈ 1 olur, Agresti–Caffo
    SE'si çöker ve 0,005'lik fark "karar değişti" sayılır. Aynı soru
    birincil hücrede (çizelgeli karıştırıcı, kâhin, `CIZ_TOHUMLAR`): ızgara
    yarım adım kayınca M1 kendi 2 SE'sinden fazla değişmemeli."""
    from multiprocessing import Pool

    _baslik("G3c - IZGARA FAZI, BIRINCIL HUCRE  (kahin, yarim adim)")
    with Pool(min(isci, len(CIZ_TOHUMLAR))) as havuz:
        sonuc = havuz.map(_g3c_is, CIZ_TOHUMLAR, chunksize=1)
    hepsi = True
    print(f"  {'tohum':>6} {'sok_der':>10} {'kaydirilmis':>12} "
          f"{'fark':>9} {'2SE':>9} {'gecti':>7}  M4 (0 · kaymis)")
    for r in sonuc:
        fark = abs(r["sok"][0] - r["sok"][1])
        bant = 2.0 * (r["sok_se"] or 0.0)
        gecti = fark <= bant
        hepsi &= gecti
        print(f"  {r['tohum']:>6} {r['sok'][0]:>10.5f} {r['sok'][1]:>12.5f} "
              f"{fark:>9.5f} {bant:>9.5f} {'EVET' if gecti else 'HAYIR':>7}"
              f"  {r['tespit']}")
    print(f"\n  G3c : {'GECTI' if hepsi else 'KALDI'}")
    return hepsi


def g2c_kahin_ve_bulaniklik(isci: int = 8) -> bool:
    """G2ç + G4ç — birincil hücre (formasyon · yere toplama · derin sızma).
    G2ç (kâhin): M1 kol ortalamasında 2 SE dışında (karıştırıcı etkili) ve
    D, kâhinin AYNI tohumdaki karıştırıcısız (hayalet çizelgeli) koşusunun
    D'sine göre 2 SE içinde (grafiği geçişte yenilenen kâhin sessizde anında
    temiz; formasyonun kendi zaman kayması iki kolda ortak — K-212, öğrenci
    K-215). SE iki koşununkinin karelerinin toplamının kökü.
    G4ç (her kol): `p99 < açık süre`; 1 s profili `p99 ≥ 1 s` ise "bulanık"."""
    from multiprocessing import Pool

    _baslik("G2c + G4c - BIRINCIL HUCRE  (formasyon-surekli, derin sizma)")
    ek = (("tehdit_senaryosu", "derin_sizma"),)
    isler = [("formasyon-surekli", p, t, ek)
             for p in ("en_guvenilir_kahin",) + CIZ_PROTOKOLLER
             for t in CIZ_TOHUMLAR]
    isler += [("formasyon-yok", "en_guvenilir_kahin", t, ())
              for t in CIZ_TOHUMLAR]
    with Pool(min(isci, len(isler))) as havuz:
        hepsi_ = havuz.map(_ciz_is, isler, chunksize=1)
    hepsi = _g2c_hukum(hepsi_)
    import json
    print("  KAYIT " + json.dumps(hepsi_, ensure_ascii=False))
    return hepsi


def _g2c_hukum(hepsi_: list[dict]) -> bool:
    """G2ç + G4ç'nin hükmü — koşum da `hukum` kipi de buradan geçer."""
    sonuc = [r for r in hepsi_ if r["senaryo"] == "formasyon-surekli"]
    bos = {r["tohum"]: r for r in hepsi_ if r["senaryo"] == "formasyon-yok"}
    _ciz_tablo(sonuc)
    print("  bos kol (kahin, hayalet cizelge):")
    _ciz_tablo(list(bos.values()))
    kahin = [r for r in sonuc if r["protokol"] == "en_guvenilir_kahin"]
    ort = ist.mean(r["sok"] for r in kahin)
    se = ist.mean(r["sok_se"] for r in kahin) / len(kahin) ** 0.5
    etkili = ort > 2.0 * se
    temiz_doner = True
    for r in kahin:
        b = bos[r["tohum"]]
        fark = r["d"] - b["d"]
        se_f = (r["d_se"] ** 2 + b["d_se"] ** 2) ** 0.5
        temiz_doner &= abs(fark) <= 2.0 * se_f
        print(f"  G2c kahin {r['tohum']}: D {r['d']:+.4f} · bos D {b['d']:+.4f}"
              f" · fark {fark:+.4f} · 2 SE {2 * se_f:.4f}")
    def net(r: dict) -> bool:
        return (r["bulaniklik_evre"] is not None
                and r["bulaniklik_evre"] < 1.0)

    muaf = _muaf("G4c")
    disarida = sorted({r["protokol"] for r in sonuc if not net(r)})
    kayitli = [p for p in disarida if p in muaf]
    g4 = not [p for p in disarida if p not in muaf]
    olculen = {r["protokol"] for r in sonuc}
    olu = sorted(p for p in muaf & olculen
                 if all(net(r) for r in sonuc if r["protokol"] == p))
    bulanik = sorted({r["protokol"] for r in sonuc
                      if r["p99_s"] is not None and r["p99_s"] >= 1.0})
    print(f"\n  G2c kahin M1 ort {ort:+.4f} · 2 SE {2 * se:.4f} · etkili "
          f"{'EVET' if etkili else 'HAYIR'} · D 2 SE icinde "
          f"{'EVET' if temiz_doner else 'HAYIR'}")
    print(f"  G4c p99 < acik sure (kayitlilar haric): "
          f"{'EVET' if g4 else 'HAYIR'} · disarida: {disarida or 'yok'} · "
          f"1 s profili bulanik: {bulanik or 'yok'}")
    for p in kayitli:
        print(f"  🟡 p99 >= acik sure, KAYITLI (EVRE_YORUMLANAMAZ): {p} — "
              f"{EVRE_YORUMLANAMAZ[p]['G4c']}")
    if olu:
        print(f"  🔴 OLU KAYIT — p99 artik acik sureden kisa, kayit "
              f"silinmeli: {olu}")
    hepsi = etkili and temiz_doner and g4 and not olu
    print(f"\n  G2c + G4c : {'GECTI' if hepsi else 'KALDI'}")
    return hepsi


def hukum(yollar: list[str]) -> bool:
    """Kayıtlı çizelgeli kapı çıktılarına (`KAYIT` satırı) BUGÜNKÜ hükmü
    uygular — ölçmez. Simülasyon deterministik: kayıt listesi ya da kural
    değişince saatlik koşu tekrarlanmaz (`aodv_uygunluk.py hukum` emsali).
    Kapı kayıttan anlaşılır: birincil hücre satırı varsa G2ç + G4ç."""
    import json
    hepsi = True
    for yol in yollar:
        satir = next(s for s in Path(yol).read_text(encoding="utf-8")
                     .splitlines() if s.startswith("  KAYIT "))
        kayit = json.loads(satir[len("  KAYIT "):])
        if all("tespit_eski" in r for r in kayit):        # G1-P (K-256)
            _baslik(f"HUKUM KIPI (olcmez) — G1-P · {yol}")
            hepsi &= _g1p_hukum(kayit)
            continue
        g2 = any(r["senaryo"] == "formasyon-surekli" for r in kayit)
        _baslik(f"HUKUM KIPI (olcmez) — {'G2c + G4c' if g2 else 'G1c'} · "
                f"{yol}")
        hepsi &= _g2c_hukum(kayit) if g2 else _g1c_hukum(kayit)
    return hepsi


if __name__ == "__main__":
    KAPILAR = {"1": g1_bos_kol, "1p": g1p_bos_kol_protokoller,
               "2": g2_tekduzelik, "3": g3_izgara_fazi, "4": g4_bulaniklik,
               "1c": g1c_bos_kol_cizelge, "2c": g2c_kahin_ve_bulaniklik,
               "3c": g3c_izgara_fazi_cizelge}
    # Çizelgeli kapılar (1c, 2c; ~3 sa) yalnız adıyla çağrılır.
    # `hukum <cikti.txt> ...` kayıtlı çizelgeli kapı çıktısını yeniden hükmeder.
    if sys.argv[1:2] == ["hukum"]:
        if not hukum(sys.argv[2:]):
            raise SystemExit("🔴 EVRE METRIKLERI KAPISI KALDI — yukarisi "
                             "okunmali")
        raise SystemExit(0)
    secim = sys.argv[1:] or ["1", "1p", "2", "3", "4"]
    bilinmeyen = [s for s in secim if s not in KAPILAR]
    if bilinmeyen:
        raise SystemExit(f"bilinmeyen kapi: {bilinmeyen}")
    sonuc = {s: KAPILAR[s]() for s in secim}
    _baslik("SONUC")
    for s, gecti in sonuc.items():
        print(f"  G{s} : {'GECTI' if gecti else '🔴 KALDI'}")
    print("\n  🔒 Dordu de gecmeden evre metrikleri bir SONUC icin")
    print("     kullanilmaz. Kosulmayan kapi 'gecti' sayilmaz.")
    # 🔒 VERDİKT ÇIKIŞ KODUNDA — 16 Eylül 2026.
    # Bu alet 50–70 dakika koşuyor ve verdikti yalnız SON SATIRDA basıyordu;
    # süreç kalan bir kapıda bile 0 ile çıkıyordu. O uzunlukta bir çıktının
    # içindeki tek satırlık `KALDI`, Aşama 2–4 boyunca onlarca kez koşulacak
    # bir listede eninde sonunda kaçırılır. Projenin dersinin ikizi:
    # OKUNMAYAN KAPI DA KAPI DEĞİLDİR.
    if not all(sonuc.values()):
        raise SystemExit("🔴 EVRE METRIKLERI KAPISI KALDI — yukarisi okunmali")
