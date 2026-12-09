"""
SONUÇ SATIRLARI — okuma, süzme, eşleştirme ve ham denetimi (`v2/06` §7–§8).

🔒 EŞLEŞTİRME BİR İDDİADIR, DENETLENİR
======================================
Eşleştirilmiş Wilcoxon, iki kolun AYNI tohumda AYNI dünyayı gördüğünü
varsayar (`v2/06` §7: aynı tohum aynı senaryo, kanal hash'ten). Varsayım
satırın kendi kimliğinden sınanır — yoksa yanlış eşlenen iki satır sessizce
teste girer:
  · `arac_hash` bütün satırlarda aynı — aynı simülatör kodu;
  · `kurulum_hash` bütün satırlarda aynı — aynı dünya (tedavi dışı her alan);
  · her tohumda senaryo, tehdit ve desen aynı; `evren_hash` aynı — iki kol
    aynı paket evrenini (kimlik, doğum, kaynak, hedef) taşıyor.
Biri tutmazsa `AnalizHatasi`: karşılaştırma YAPILMAZ.

🔒 GEÇERSİZ SATIR TESTE GİRMEZ ve bu SAYILIR: `korunum.gecerli = False`
olan satır dışlanır, dışlanma sebebiyle döner. Bir kolda dışlanan tohum
eşinden de düşer (eşleştirme bozulmasın) ve rapora yazılır.

🔒 METRİK `None` İSE SESSİZ ATLAMA YOK: `None` "tanımsız" demektir (ör. hiç
paket doğmadı). Ortalamaya da teste de giremez; `AnalizHatasi`.

🔴 HAM DENETİMİ — İKİNCİ GERÇEKLEME (`olcum/metrikler.py` başlığı)
=================================================================
`pdr_pencere`, pencere gecikme yüzdelikleri ve görev teslim oranı satırın
`ham` bölümünden BURADA yeniden üretilir ve satırdaki değerle karşılaştırılır.
Yüzdelik gövdesi `metrikler.yuzdelik` ile aynı tanımdır (doğrusal ara
değerleme) ama bilerek ayrı yazıldı: iki gerçekleme ayrışırsa bu denetim
kırmızı yanar. Simülatör içe aktarılmaz.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Iterable, Sequence

from analiz.istatistik import AnalizHatasi, dogrula

__all__ = ["oku", "alan", "gecerli_suz", "eslestir", "yuzdelik",
           "ham_denetimi", "kontrol_paylari", "temas_kaybi",
           "GECIKME_TAVANI_S", "GECIKME_TAVANI_DUYARLILIK_S", "TEMAS_ESIGI_S",
           "TEMAS_ESIGI_DUYARLILIK_S", "BIRINCIL_SINIF"]

# 🔒 KR-2 · K-257 (2 Aralık 2026): birincil metrik `PDR_açık` YALNIZ
# TELEMETRİ — İHA'lardan geçide giden akışlar. Bütün trafik (telemetri +
# komut) üzerinden aynı oran ön-kayıtlı ikincil metriktir (`sinif=None`);
# komutların teslimi betimleyicidir. Gecikme tavanlı ikincil de telemetriden.
# Sınıf haritası satırın `ham.akis_siniflari`ındadır (yere toplama).
BIRINCIL_SINIF: str = "telemetri"

# 🔒 K-246 · GECİKME TAVANLI `PDR_açık`ın EŞİKLERİ (ön-kayıtlı ikincil,
# K-242 · denetim DD-03). Bağ kopması zaman aşımları, kaynakları
# `protokol_kaynaklari/uygulama_kaynaklari/otopilot/`:
#   · 5 s — ArduPilot: Copter `FS_GCS_TIMEOUT`, Plane `FS_LONG_TIMEOUT` (GCS
#     heartbeat'i gelmezse failsafe) · MAVLink: 1 Hz heartbeat, 4–5 mesaj
#     kaçarsa bağlantı kopmuş sayılır. Ana tavan.
#   · 3,5 s — QGroundControl `_heartbeatMaxElpasedMSecs` (yer istasyonu
#     kopmayı ilan eder). Duyarlılık.
#   · 10 s — PX4 `COM_DL_LOSS_T`. Duyarlılık.
# Zaman aşımları heartbeat'ler arası boşluğu ölçer; burada kabul edilebilir
# en büyük veri yaşı olarak kullanılması bir modelleme seçimidir.
GECIKME_TAVANI_S: float = 5.0
GECIKME_TAVANI_DUYARLILIK_S: tuple[float, ...] = (3.5, 10.0)

# 🔒 K-272 (10 Aralık 2026) · TEMAS KAYBININ EŞİKLERİ — gecikme tavanınınkilerle
# aynı kaynaklardan (K-246). Burada zaman aşımları asıl anlamlarıyla, varışlar
# arası boşluk olarak kullanılır: ana 5 s (ArduPilot `FS_GCS_TIMEOUT`; MAVLink
# 1 Hz heartbeat, 4–5 kaçan mesajda kopma) · duyarlılık 3,5 s (QGroundControl,
# yer istasyonu tarafında kopma ilanı) ve 10 s (PX4 `COM_DL_LOSS_T`).
TEMAS_ESIGI_S: float = GECIKME_TAVANI_S
TEMAS_ESIGI_DUYARLILIK_S: tuple[float, ...] = GECIKME_TAVANI_DUYARLILIK_S

_TEDAVI_ESLESEN = ("senaryo", "tehdit_senaryosu", "trafik_deseni")


def oku(yol: str | Path) -> list[dict]:
    satirlar = []
    with open(yol, encoding="utf-8") as dosya:
        for no, metin in enumerate(dosya, start=1):
            metin = metin.strip()
            if not metin:
                continue
            try:
                satirlar.append(json.loads(metin))
            except json.JSONDecodeError as hata:
                raise AnalizHatasi(f"{yol}:{no} bozuk JSON: {hata}") from hata
    return satirlar


def alan(satir: dict, yol: str):
    """Noktalı yol — `metrikler.pdr_pencere`. Yoksa `AnalizHatasi`."""
    deger = satir
    for parca in yol.split("."):
        dogrula(isinstance(deger, dict) and parca in deger,
                f"satırda alan yok: {yol}")
        deger = deger[parca]
    return deger


def gecerli_suz(satirlar: Iterable[dict]) -> tuple[list[dict], list[dict]]:
    """`(geçerli, dışlanan)` — dışlanan her satır `sebep` taşır."""
    gecerli, dislanan = [], []
    for s in satirlar:
        if alan(s, "korunum.gecerli"):
            gecerli.append(s)
        else:
            k = s["korunum"]
            sebep = [ad for ad in ("korunum_tamam", "mutabakat_tamam",
                                   "iletim_sonucu_tamam", "enerji_sure_tamam")
                     if k.get(ad) is False]
            dislanan.append({"tohum": alan(s, "kimlik.tohum"),
                             "protokol": alan(s, "kimlik.protokol"),
                             "sebep": sebep or ["gecerli=False"]})
    return gecerli, dislanan


def _tohum_indeksi(satirlar: Sequence[dict]) -> dict[int, dict]:
    cikti: dict[int, dict] = {}
    for s in satirlar:
        t = alan(s, "kimlik.tohum")
        dogrula(t not in cikti, f"aynı kolda tohum iki kez: {t}")
        cikti[t] = s
    return cikti


def eslestir(a: Sequence[dict], b: Sequence[dict], metrik: str
             ) -> tuple[list[int], list[float], list[float], list[int]]:
    """İki kolun geçerli satırlarını tohumla eşler.

    Döner: `(tohumlar, x, y, eşi_düşen_tohumlar)`. Kimlik denetimi başlıkta."""
    ia, ib = _tohum_indeksi(a), _tohum_indeksi(b)
    ortak = sorted(set(ia) & set(ib))
    dusen = sorted(set(ia) ^ set(ib))
    dogrula(len(ortak) > 0, "iki kolun ortak tohumu yok")
    tum = [ia[t] for t in ortak] + [ib[t] for t in ortak]
    for ozet in ("arac_hash", "kurulum_hash"):
        degerler = {alan(s, f"kimlik.{ozet}") for s in tum}
        dogrula(len(degerler) == 1,
                f"{ozet} satırlar arasında farklı ({len(degerler)} değer) — "
                f"aynı kod/dünya değil, eşleştirme geçersiz")
    x, y = [], []
    for t in ortak:
        sa, sb = ia[t], ib[t]
        for ad in _TEDAVI_ESLESEN:
            dogrula(sa["konfig"].get(ad) == sb["konfig"].get(ad),
                    f"tohum {t}: {ad} kollar arasında farklı")
        dogrula(alan(sa, "kimlik.evren_hash") == alan(sb, "kimlik.evren_hash"),
                f"tohum {t}: paket evreni farklı — eşleştirme geçersiz")
        va, vb = alan(sa, metrik), alan(sb, metrik)
        dogrula(va is not None and vb is not None,
                f"tohum {t}: {metrik} tanımsız (None) — sessiz atlama yok")
        dogrula(math.isfinite(va) and math.isfinite(vb),
                f"tohum {t}: {metrik} sonlu değil")
        x.append(float(va))
        y.append(float(vb))
    return ortak, x, y, dusen


def yuzdelik(ornekler: Sequence[float], p: int) -> float | None:
    """`olcum/metrikler.yuzdelik`in İKİNCİ gerçeklemesi — aynı tanım
    (doğrusal ara değerleme), ayrı gövde. Boşta `None`."""
    if not ornekler:
        return None
    s = sorted(ornekler)
    if len(s) == 1:
        return s[0]
    k = (len(s) - 1) * (p / 100.0)      # ifade sırası metriklerle AYNI
    alt, ust = math.floor(k), math.ceil(k)
    return s[alt] if alt == ust else s[alt] + (k - alt) * (s[ust] - s[alt])


def donem_araliklari(acilma_s: float, bas_s: float, bitis_s: float,
                     acik_s: float, sessiz_s: float, acik: bool = True
                     ) -> tuple[tuple[float, float], ...]:
    """Çizelgenin açık (ya da sessiz) dönemleri, ölçüm penceresine
    kırpılmış — `olcum/evre.py::Evreler.donemler`in İKİNCİ gerçeklemesi
    (ayrı gövde; ham denetimi ikisini karşılaştırır)."""
    periyot = acik_s + sessiz_s
    dogrula(periyot > 0.0, "çizelge periyodu pozitif olmalı")
    cikti: list[tuple[float, float]] = []
    k = 0
    while acilma_s + k * periyot < bitis_s:
        t0 = acilma_s + k * periyot
        a, b = (t0, t0 + acik_s) if acik else (t0 + acik_s, t0 + periyot)
        a, b = max(a, bas_s), min(b, bitis_s)
        if b > a:
            cikti.append((a, b))
        k += 1
    return tuple(cikti)


def donem_pdr(satir: dict, acik: bool = True,
              cizelge: Sequence[float] | None = None,
              tavan_s: float | None = None,
              sinif: str | None = None) -> float | None:
    """Karıştırıcının açık (ya da sessiz) dönemlerinde DOĞAN paketlerin
    teslim oranı, satırın `ham`ından (K-222, denetim D-01).

    `cizelge` verilmezse satırın kendi çizelgesi (`metrikler.evre_cizelge_s`)
    kullanılır; karıştırıcısız ikiz hücrede aynı çizelge HAYALET olarak
    verilir — aynı zaman dilimleri, karıştırıcı yok. Paydası boşsa `None`.

    `tavan_s` verilirse yalnız gecikmesi tavanı aşmayan teslimler sayılır:
    gecikme tavanlı `PDR_açık`, ön-kayıtlı ikincil metrik (K-242, denetim
    DD-03). Birincil metrik teslimde süre sınırı tanımıyor; bekletme
    protokole göre değişiyor (AODV ve DESPARETE bekletir, OLSRv2 bekletmez).

    `sinif` verilirse (KR-2, K-257) yalnız o akış sınıfının paketleri
    sayılır: birincil metrik `sinif=BIRINCIL_SINIF` ("telemetri"). `None`
    bütün trafiktir — K-257'ye kadarki tanım, artık ön-kayıtlı ikincil."""
    teslim, dogan = donem_sayim(satir, acik, cizelge, tavan_s, sinif)
    return teslim / dogan if dogan else None


def donem_sayim(satir: dict, acik: bool = True,
                cizelge: Sequence[float] | None = None,
                tavan_s: float | None = None,
                sinif: str | None = None) -> tuple[int, int]:
    """`donem_pdr`in sayıları: `(teslim, doğan)`. Tam sayı; fark-içinde-fark
    bunlardan kesirle hesaplanır (denetim DD-08).

    🔒 `sinif` (KR-2, K-257): satırın `ham.akis_siniflari` haritası ve
    `ham.dogum_akis_kimlikleri` yoksa HATA — sessizce bütün trafiğe düşmek,
    birincil metriği fark edilmeden eski tanıma geri çevirirdi."""
    bas, bitis = alan(satir, "kapsam.olcum_penceresi_s")
    if cizelge is None:
        cizelge = satir["metrikler"].get("evre_cizelge_s")
        dogrula(cizelge is not None,
                "satırda çizelge yok — karıştırıcısız kolda `cizelge` ver")
    acilma = alan(satir, "konfig.karistirici_baslangic_s")
    araliklar = donem_araliklari(acilma, bas, bitis, *cizelge, acik=acik)
    ham = satir["ham"]

    def icinde(t: float) -> bool:
        return any(a <= t < b for a, b in araliklar)

    dogum_s = ham["dogum_s"]
    teslim_dogum_s = ham["teslim_dogum_s"]
    gecikme = ham["teslim_gecikmeleri_s"]
    if sinif is not None:
        siniflar = ham.get("akis_siniflari")
        dogum_akis = ham.get("dogum_akis_kimlikleri")
        dogrula(siniflar is not None and dogum_akis is not None,
                "satırda akış sınıfı yok — birincil metrik (K-257) yalnız "
                "yön ayrımlı satırdan hesaplanır")
        dogrula(sinif in siniflar, f"bilinmeyen akış sınıfı: {sinif}")
        dogrula(len(dogum_akis) == len(dogum_s),
                "doğumların akışları doğum anlarıyla hizalı değil")
        dogrula(len(ham["teslim_akis_kimlikleri"]) == len(teslim_dogum_s),
                "teslimlerin akışları doğum anlarıyla hizalı değil")
        akislar = set(siniflar[sinif])
        dogum_s = [d for d, a in zip(dogum_s, dogum_akis) if a in akislar]
        secili = [a in akislar for a in ham["teslim_akis_kimlikleri"]]
        teslim_dogum_s = [d for d, s in zip(teslim_dogum_s, secili) if s]
        gecikme = [g for g, s in zip(gecikme, secili) if s]

    dogan = sum(1 for d in dogum_s if icinde(d))
    if tavan_s is None:
        return sum(1 for d in teslim_dogum_s if icinde(d)), dogan
    dogrula(tavan_s > 0.0, "gecikme tavanı pozitif olmalı")
    dogrula(len(gecikme) == len(teslim_dogum_s),
            "teslim gecikmeleri doğum anlarıyla hizalı değil")
    return sum(1 for d, g in zip(teslim_dogum_s, gecikme)
               if icinde(d) and g <= tavan_s), dogan


def ham_denetimi(satir: dict) -> dict[str, tuple]:
    """Satırdaki metrikleri `ham`dan yeniden üretir: `{ad: (satır, ham,
    tutuyor_mu)}`. Karşılaştırma TAM eşitliktir — aynı işlem aynı sırayla."""
    bas, bitis = alan(satir, "kapsam.olcum_penceresi_s")
    ham = satir["ham"]

    def icinde(t: float) -> bool:
        return bas <= t < bitis

    dogan = sum(1 for d in ham["dogum_s"] if icinde(d))
    teslim_idx = [i for i, d in enumerate(ham["teslim_dogum_s"]) if icinde(d)]
    teslim = len(teslim_idx)
    cikti: dict[str, tuple] = {}
    m = satir["metrikler"]
    pdr = teslim / dogan if dogan else None
    cikti["pdr_pencere"] = (m.get("pdr_pencere"), pdr,
                            m.get("pdr_pencere") == pdr)
    gecikme = [ham["teslim_gecikmeleri_s"][i] for i in teslim_idx]
    for p in (50, 95, 99):
        ad = f"gecikme_p{p}_s_pencere"
        h = yuzdelik(gecikme, p)
        cikti[ad] = (m.get(ad), h, m.get(ad) == h)
    # K-222: çizelgeli satırda açık/sessiz PDR'si de ikinci gerçeklemeyle.
    for ad, acik in (("pdr_acik", True), ("pdr_sessiz", False)):
        if m.get(ad) is not None and m.get("evre_cizelge_s") is not None:
            h = donem_pdr(satir, acik=acik)
            cikti[ad] = (m[ad], h, m[ad] == h)
    # KR-2 (K-257): sınıf başına açık/sessiz oran da ikinci gerçeklemeyle —
    # birincil metrik `pdr_acik_telemetri`dir.
    if m.get("evre_cizelge_s") is not None:
        for sinif in sorted(ham.get("akis_siniflari") or {}):
            for ad, acik in (("pdr_acik", True), ("pdr_sessiz", False)):
                anahtar = f"{ad}_{sinif}"
                if anahtar in m:
                    h = donem_pdr(satir, acik=acik, sinif=sinif)
                    cikti[anahtar] = (m[anahtar], h, m[anahtar] == h)
    if "gorev_teslim_orani_pencere" in m:
        plan = (dogan + sum(1 for d in ham.get("olu_hedefe_dogum_s", ())
                            if icinde(d))
                + sum(1 for d in ham.get("uretilmeyen_dogum_s", ())
                      if icinde(d)))
        g = teslim / plan if plan else None
        cikti["gorev_teslim_orani_pencere"] = (
            m["gorev_teslim_orani_pencere"], g,
            m["gorev_teslim_orani_pencere"] == g)
    return cikti


def kontrol_paylari(sayaclar: dict, onay_sure_s: float,
                    pencere: bool = True) -> dict[str, float]:
    """Kontrol yükünün kanal süresi payları (`v2/06` §3, K-269).

    Ana ölçü `protokol`: protokolün kendi kontrol iletilerinin ve veri
    paketlerindeki protokol başlığının (K-151) kanal süresi / bütün
    gönderimlerin kanal süresi. MAC onayları (802.11'in her tek-yayın
    çerçeveye verdiği "aldım" çerçevesi) protokolün kararı değildir: payları
    `onay` olarak ayrı, onaylar dâhil toplam `toplam` olarak verilir
    (betimleyici).

    Sayaçlarda her onay `kontrol_*`'a yazılır (`sim2/kosum/teslim.py::
    _onay_zamanla`); onay sayısı `kontrol_cerceve − kontrol_iletim`dir.
    Onay çerçevesinin süresi dünyada sabittir ve DIŞARIDAN verilir: `analiz/`
    simülatörü içe aktarmaz, kanal süresi aritmetiği de yalnız
    `sim2/kanal/cerceve.py`dedir. Payda veri ve kontrol kanal sürelerinin
    toplamıdır; koşum beacon'ı kapalıyken bu toplam gönderim süresine eşittir
    (K-259'un referans koşularında birebir), beacon gönderen sayaç reddedilir.

    `sayaclar`: satırın ham sayaçları (ölçüm aracının kaydında `sayaclar`).
    `pencere=True`: ölçüm penceresinin ikiz sayaçları (K-130).
    """
    dogrula(onay_sure_s > 0.0, "onay çerçevesinin süresi pozitif olmalı")
    dogrula(not sayaclar.get("beacon_gonderilen"),
            "koşum beacon'ı gönderen satırda payda tanımsız (K-269)")
    ek = "_pencere" if pencere else ""
    kontrol_t = float(sayaclar["kontrol_airtime_s" + ek])
    onay_n = (float(sayaclar["kontrol_cerceve" + ek])
              - float(sayaclar["kontrol_iletim" + ek]))
    dogrula(onay_n >= 0.0, "kontrol çerçevesi kontrol iletiminden az: "
                           "sayaçlar tutarsız")
    onay_t = onay_n * onay_sure_s
    dogrula(onay_t <= kontrol_t * (1.0 + 1e-9) + 1e-12,
            "onayların süresi kontrol süresini aşıyor: onay süresi yanlış")
    baslik_t = float(sayaclar["veri_baslik_airtime_s" + ek])
    toplam_t = float(sayaclar["veri_airtime_s" + ek]) + kontrol_t
    dogrula(toplam_t > 0.0, "gönderim yok: pay tanımsız")
    return {"protokol": (kontrol_t - onay_t + baslik_t) / toplam_t,
            "onay": onay_t / toplam_t,
            "toplam": (kontrol_t + baslik_t) / toplam_t}


def temas_kaybi(satir: dict, esik_s: float = TEMAS_ESIGI_S) -> dict:
    """Temas kaybı (betimleyici; `v2/06` §3, K-230, K-272).

    Her İHA'nın telemetrisinin geçide varış anları (doğum + gecikme), ölçüm
    penceresi `[baş, bitiş)` içinde. Yere toplamada geçit dışındaki her
    düğümün tek telemetri akışı vardır (`sim2/ag/trafik.py`), yani akış başına
    = İHA başına. Pencerenin iki ucu da sınır sayılır: boşluklar baş → ilk
    varış, ardışık varışlar ve son varış → bitiş. Boşluk eşiği aşarsa temas
    kaybı başlar; süresi `boşluk − eşik`, yani yer istasyonunun "bağlantı yok"
    dediği süre. Geç varan paket de yaşam belirtisidir (heartbeat gibi).

    Döner: `akis` (akış → (kayıp_s, olay)), `toplam_s`, `iha_basina_s`,
    `kayip_yasayan` (en az bir olayı olan İHA), `olay`, `iha`.
    """
    dogrula(esik_s > 0.0, "temas kaybının eşiği pozitif olmalı")
    bas, bitis = alan(satir, "kapsam.olcum_penceresi_s")
    ham = satir["ham"]
    siniflar = ham.get("akis_siniflari")
    dogrula(siniflar is not None and BIRINCIL_SINIF in siniflar,
            "satırda telemetri akışı yok — temas kaybı yere toplamada "
            "tanımlı (K-272)")
    varis: dict[int, list[float]] = {a: [] for a in siniflar[BIRINCIL_SINIF]}
    dogrula(len(varis) > 0, "telemetri akışı yok")
    for a, d, g in zip(ham["teslim_akis_kimlikleri"], ham["teslim_dogum_s"],
                       ham["teslim_gecikmeleri_s"]):
        if a in varis and bas <= d + g < bitis:
            varis[a].append(d + g)
    akis: dict[int, tuple[float, int]] = {}
    for a in sorted(varis):
        anlar = [bas, *sorted(varis[a]), bitis]
        kayip, olay = 0.0, 0
        for once, sonra in zip(anlar, anlar[1:]):
            if sonra - once > esik_s:
                kayip += sonra - once - esik_s
                olay += 1
        akis[a] = (kayip, olay)
    toplam = sum(k for k, _ in akis.values())
    return {"akis": akis, "toplam_s": toplam,
            "iha_basina_s": toplam / len(akis),
            "kayip_yasayan": sum(1 for _, o in akis.values() if o > 0),
            "olay": sum(o for _, o in akis.values()), "iha": len(akis)}
