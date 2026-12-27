"""Çalışma noktası: dört yarıçapın ölçümü ve alan büyüklüğünün seçimi.

Üretici:
    PYTHONIOENCODING=utf-8 python kalibrasyon/calisma_noktasi.py

`nominal_bag_m` veri yolunda kimseyi elemez: kimin duyacağını girişim menzili,
alınıp alınmadığını SINR belirler. O yalnız verici gücünün türetildiği çapadır
(K-096). Bu dosya dört yarıçapı ayrı ayrı ölçer ve alanı ilan edilmiş bir
ölçütle seçer.

Ölçüt:

    Kısıt : statik kolda 30 tohumun hiçbirinde ulaşılamaz çift yok.
    Amaç  : bu kısıt altında atlama derinliğini en büyük yapmak.

Serbest parametre yoktur; seçilen alan, kopukluğun sıfır kaldığı en büyük
alandır. Derinlik amaçtır, çünkü çiftlerin çoğu bir ya da iki atlamadaysa
protokoller arasında fark görünemez. Bağlantılılık kısıttır, çünkü kopuk bir
çift PDR'ye yönlendirmeden bağımsız bir tavan koyar. Hareketli kolda aralıklı
bölünme beklenir, kısıt yalnız statik kola uygulanır.

İlk ölçüt (çiftlerin ≥ %45'i 3+ atlama, kopukluk %0, derece ≥ 7) sağlanamaz:
derece ≈ n·π/(L/r)² ve derinlik ≈ L/r olduğundan n sabitken ikisi birbirini
sınırlar (derece 7'de derin çift payı en çok ~%44,5).

Kullanılabilir bağ: yeniden denemeler dâhil atlama başarısı ≥ 0,90. Gölgeleme
ve sönümleme dâhildir ve sönümleme üzerinden ortalanır; girişim dâhil değildir.

`--dunya referans_2026` (K-183): ölçüt aynıdır; dünya, alan ızgarası, uzak
kesme (referansta yok) ve bağ çerçevesi değişir. Hız uyarlaması açıksa bağ
ARF'nin tabanında (1 Mb/s) ölçülür (K-181).
"""

from __future__ import annotations

import math
import statistics as ist
import sys
from collections import Counter, deque
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
if str(KOK) not in sys.path:
    sys.path.insert(0, str(KOK))

from sim2.cekirdek.rng import Akislar  # noqa: E402
from sim2.dunya.geometri import mesafe  # noqa: E402
from sim2.dunya.topoloji import topoloji_kur  # noqa: E402
from sim2.kanal.cerceve import cerceve_kur  # noqa: E402
from sim2.kanal.kanal import Kanal  # noqa: E402
from sim2.yapilandirma.konfig import HIZLAR_BPS, Konfig  # noqa: E402
from kalibrasyon import dunya_secimi as DS  # noqa: E402

BASARI_ESIGI = 0.90      # bağın "kullanılabilir" sayılma eşiği
SONUMLEME_ORNEGI = 6     # sönümleme ortalaması için zaman örneği
UZAK_KESME_M = 1200.0    # bunun ötesinde PER zaten 1
# Ölçüt 30 tohum ister: kopukluk nadirdir, 6 tohumda görünmez ve 2000 m
# seçilirdi. 30 tohumda 1800 m'de kopukluk %0,0, derece 8,67, derin çift payı
# %31,0; 2000 m'de kopukluk %0,3. Tam ızgara 10-15 dk sürer.
TOHUMLAR = range(1000, 1030)   # --tohum N ile değiştirilebilir
ALANLAR = (1000.0, 1200.0, 1400.0, 1600.0, 1800.0, 2000.0)
# Referans dünyanın ızgarası (K-183). Bağ 1 Mb/s'te ~7 km'ye uzandığı için
# (K-181) ızgara 30 km'ye kadardır; seçilen nokta ızgaranın içinde kalmalıdır.
ALANLAR_REFERANS = (5000.0, 7000.0, 10000.0, 13000.0, 16000.0, 20000.0,
                    25000.0, 30000.0)
# Görev kolu yarıçap ızgarası.
YARICAPLAR = (250.0, 350.0, 450.0, 550.0, 650.0, 750.0)
# Referans dünyada alan 35 km'dir (K-185), alan oranıyla ~12,6 km (K-187);
# ızgara onu kuşatır.
YARICAPLAR_REFERANS = (6000.0, 8000.0, 10000.0, 12000.0, 14000.0, 16000.0)
# Alan listesi komut satırından da verilebilir:
#     python kalibrasyon/calisma_noktasi.py 1850 1900 1950
OLCUT = ("sert kisit: statik kolda kopukluk %0 (30 tohum) · "
         "amac: atlama derinligini en buyuk yapmak")


# `Konfig` `2 × gorev_grup_yaricapi_m < min(alan_en, alan_boy)` ister;
# taramanın küçük alanlarında varsayılan yarıçap (650 m) bunu çiğner. Yarıçapı
# kısmak ölçümü değiştirmez: taranan kollar `statik` ve `bagimsiz`dir, müfreze
# yarıçapını yalnız `gorev` kolu okur. Bölüm 4 bu yardımcıyı kullanmaz, orada
# yarıçap taranan büyüklüktür.
def _tarama_yaricapi_m(alan_m: float) -> float:
    """Taranan alanda `Konfig` değişmezini sağlayan müfreze yarıçapı:
    varsayılan, yalnız küçük alanlarda 0,45 × alan ile sınırlı."""
    varsayilan = (DS.konfig(kol="kalib").gorev_grup_yaricapi_m
                  if DS.referans_mi() else
                  Konfig.__dataclass_fields__["gorev_grup_yaricapi_m"].default)
    return min(varsayilan, 0.45 * alan_m)


def _uzak_kesme_m(kfg) -> float:
    """Eski dünyada 1200 m (PER zaten 1); referansta kesme yoktur (K-183), 1
    Mb/s bağı girişim menzilinin (5,97 km) ötesine, ~7,4 km'ye uzanır."""
    return math.inf if DS.referans_mi() else UZAK_KESME_M


def _veri_cercevesi(kfg):
    """Bağın ölçüldüğü veri çerçevesi; hız uyarlaması açıksa ARF'nin tabanında
    (K-183)."""
    return cerceve_kur(kfg, "veri", hiz_bps=(
        min(HIZLAR_BPS) if kfg.hiz_uyarlamasi else None))


def _atlama_basarisi(kanal, kfg, veri, onay, i, j, t0) -> float:
    toplam = 0.0
    for n in range(SONUMLEME_ORNEGI):
        t = t0 + n * 0.005
        toplam += ((1.0 - kanal.alim_per(i, j, veri, t))
                   * (1.0 - kanal.alim_per(j, i, onay, t + veri.sure_s)))
    tek = toplam / SONUMLEME_ORNEGI
    return 1.0 - (1.0 - tek) ** (kfg.yeniden_deneme_siniri + 1)


def _yaricap(kanal, kfg, cerceve, hedef: float) -> float:
    """Alım hatasının `hedef`e eşit olduğu mesafe (ikili arama)."""
    def hata(d: float) -> float:
        # alıcı anten kazancı (K-183) ve alımdaki ek kayıp (K-259)
        kayip = (kanal.yayilim.yol_kaybi_db(d) - kfg.alici_anten_kazanci_dbi
                 + kfg.ek_alim_kaybi_db)
        pr = kanal.yayilim.verici_gucu_w / (10.0 ** (kayip / 10.0))
        s = pr / kanal.yayilim.gurultu_w
        onb = kanal.onbelge_per(cerceve, ((float(cerceve.onbelge_bit), s),))
        return 1.0 - (1.0 - onb) * (1.0 - kanal.kahin_per(cerceve, s))
    alt, ust = 1.0, 20000.0
    for _ in range(90):
        orta = 0.5 * (alt + ust)
        if hata(orta) < hedef:
            alt = orta
        else:
            ust = orta
    return 0.5 * (alt + ust)


def yaricaplar() -> None:
    print("=" * 78)
    print("1 - DORT YARICAP  (saf yol kaybi, golgelemesiz)")
    print("=" * 78)
    kfg = DS.konfig(kol="kalib")
    kanal = Kanal(kfg, topoloji_kur(kfg, Akislar(kfg.tohum)))
    veri = _veri_cercevesi(kfg)
    beacon = cerceve_kur(kfg, "beacon")
    print(f"  capa (SINR = esik = {kfg.sinr_esigi_db:.0f} dB)   : "
          f"{kfg.nominal_bag_m:7.1f} m")
    for hedef in (0.10, 0.50):
        print(f"  veri   alim hatasi {hedef:.2f}          : "
              f"{_yaricap(kanal, kfg, veri, hedef):7.1f} m")
    for hedef in (0.10, 0.50):
        print(f"  beacon alim hatasi {hedef:.2f}          : "
              f"{_yaricap(kanal, kfg, beacon, hedef):7.1f} m")
    print(f"  girisim / duyma menzili        : {kfg.girisim_menzili_m:7.1f} m")
    print(f"\n  yol kaybi usteli = {kfg.yol_kaybi_usteli}")
    print("  Komsu tablosu beacon yaricapina kadar uzanir; veri o kadar")
    print("     gitmez. Aradaki halka 'hayalet bag'dir (K-094, K-096).")


def _graf(kanal, kfg, veri, onay, konumlar, t0):
    n = len(konumlar)
    kom: list[list[int]] = [[] for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            if mesafe(konumlar[i], konumlar[j]) > _uzak_kesme_m(kfg):
                continue
            if _atlama_basarisi(kanal, kfg, veri, onay, i, j, t0) >= BASARI_ESIGI:
                kom[i].append(j)
                kom[j].append(i)
    return kom


def alan_taramasi() -> None:
    print("\n" + "=" * 78)
    print("2 - ALAN TARAMASI  (kullanilabilir bag grafigi)")
    print("=" * 78)
    print(f"  olcut (ONCEDEN ILAN EDILDI): {OLCUT}")
    print(f"  kullanilabilir bag: atlama basarisi >= {BASARI_ESIGI:.2f}, "
          f"{SONUMLEME_ORNEGI} sonumleme ornegi uzerinden\n")
    print(f"  {'alan':>6} {'derece':>7} {'1 atl':>7} {'2 atl':>7} {'3 atl':>7} "
          f"{'4+ atl':>7} {'kopuk':>7} {'>=3atl':>7} {'duyan':>6} {'olcut':>7}")
    secilen = None
    for en in ALANLAR:
        dagilim: Counter = Counter()
        kopuk = toplam = 0
        dereceler, duyanlar = [], []
        for tohum in TOHUMLAR:
            kfg = DS.konfig(kol="kalib", tohum=tohum, alan_en_m=en,
                         alan_boy_m=en,
                         gorev_grup_yaricapi_m=_tarama_yaricapi_m(en))
            top = topoloji_kur(kfg, Akislar(tohum))
            kanal = Kanal(kfg, top)
            veri = _veri_cercevesi(kfg)
            onay = cerceve_kur(kfg, "onay")
            n = kfg.dugum_sayisi
            konumlar = [top.konum(i, 100.0) for i in range(n)]
            kom = _graf(kanal, kfg, veri, onay, konumlar, 100.0)
            dereceler.append(sum(len(k) for k in kom) / n)
            duyanlar.append(ist.mean(
                sum(1 for j in range(n)
                    if j != i and mesafe(konumlar[i], konumlar[j])
                    <= kfg.girisim_menzili_m) for i in range(n)))
            for kaynak in range(n):
                uzak = {kaynak: 0}
                kuyruk = deque([kaynak])
                while kuyruk:
                    u = kuyruk.popleft()
                    for v in kom[u]:
                        if v not in uzak:
                            uzak[v] = uzak[u] + 1
                            kuyruk.append(v)
                for hedef in range(n):
                    if hedef == kaynak:
                        continue
                    toplam += 1
                    if hedef in uzak:
                        dagilim[uzak[hedef]] += 1
                    else:
                        kopuk += 1
        pay = lambda k: 100.0 * dagilim[k] / toplam
        derin = 100.0 * sum(v for k, v in dagilim.items() if k >= 3) / toplam
        kopuk_pay = 100.0 * kopuk / toplam
        derece = ist.mean(dereceler)
        # Kısıt: kopukluk tam sıfır. Amaç derinlik olduğu için geçen alanların
        # en büyüğü seçilir.
        gecti = kopuk_pay == 0.0
        if gecti:
            secilen = (en, derin, derece)
        print(f"  {en:>6.0f} {derece:>7.2f} {pay(1):>6.1f}% {pay(2):>6.1f}% "
              f"{pay(3):>6.1f}% "
              f"{100.0 * sum(v for k, v in dagilim.items() if k >= 4) / toplam:>6.1f}% "
              f"{kopuk_pay:>6.1f}% {derin:>6.1f}% {ist.mean(duyanlar):>6.1f} "
              f"{'GECER' if gecti else 'kalir':>7}")
    print()
    if secilen is None:
        print("  HICBIR ALAN SERT KISITI SAGLAMADI (kopukluk %0).")
        print("     Kisit gevsetilmez; tarama araligi KUCUK alanlara genisletilir.")
    else:
        en, derin, derece = secilen
        print(f"  SECILEN ALAN: {en:.0f} m — kopuklugun sifir kaldigi EN BUYUK.")
        print(f"     derin cift payi {derin:.1f}%  ·  ortalama derece {derece:.2f}")
        print("     Bu sayi ELLE KONMADI: sert kisit ile amacin kesistigi")
        print("        noktadir. Tarama araligindaki en buyuk gecen alan.")


def zaman_ve_kol() -> None:
    """Bağlantılılığı zaman ve mobilite kolu boyunca ölçer.

    Alan taraması tek anda (t = 100 s) ve tek kolda yapılır; kısıtın koşu
    boyunca ve hareketli kolda ne durumda olduğu burada görülür. `kopuk_tohum`,
    koşunun herhangi bir anında kopan tohum sayısıdır; ortalamanın içinde
    görünmez.
    """
    print()
    print("=" * 78)
    print("3 - ZAMAN ve MOBILITE KOLU BOYUNCA KOPUKLUK")
    print("=" * 78)
    zamanlar = (50.0, 175.0, 320.0)
    kollar = ("statik-yok", "bagimsiz-yok")
    tohumlar = list(range(1000, 1010))
    print(f"  {len(tohumlar)} tohum · t = {zamanlar} · kol basina")
    print()
    print(f"  {'alan':>6} {'kol':<14} {'derece':>7} {'kopuk_ort':>10} "
          f"{'kopuk_maks':>11} {'>=3atl':>7} {'kopuk_tohum':>12}")
    for en in ALANLAR:
        for senaryo in kollar:
            dereceler, kopuklar = [], []
            derin_pay = derin_toplam = 0
            kotu_tohum = set()
            for tohum in tohumlar:
                kfg = DS.konfig(kol="kalib", senaryo=senaryo, tohum=tohum,
                             alan_en_m=en, alan_boy_m=en,
                             gorev_grup_yaricapi_m=_tarama_yaricapi_m(en))
                top = topoloji_kur(kfg, Akislar(tohum))
                kanal = Kanal(kfg, top)
                veri = _veri_cercevesi(kfg)
                onay = cerceve_kur(kfg, "onay")
                n = kfg.dugum_sayisi
                for t in zamanlar:
                    konumlar = [top.konum(i, t) for i in range(n)]
                    kom = _graf(kanal, kfg, veri, onay, konumlar, t)
                    dereceler.append(sum(len(k) for k in kom) / n)
                    kopuk = toplam = 0
                    for kaynak in range(n):
                        uzak = {kaynak: 0}
                        kuyruk = deque([kaynak])
                        while kuyruk:
                            u = kuyruk.popleft()
                            for v in kom[u]:
                                if v not in uzak:
                                    uzak[v] = uzak[u] + 1
                                    kuyruk.append(v)
                        for hedef in range(n):
                            if hedef == kaynak:
                                continue
                            toplam += 1
                            derin_toplam += 1
                            if hedef in uzak:
                                if uzak[hedef] >= 3:
                                    derin_pay += 1
                            else:
                                kopuk += 1
                    oran = 100.0 * kopuk / toplam
                    kopuklar.append(oran)
                    if oran > 0.0:
                        kotu_tohum.add(tohum)
            print(f"  {en:>6.0f} {senaryo:<14} {ist.mean(dereceler):>7.2f} "
                  f"{ist.mean(kopuklar):>9.2f}% {max(kopuklar):>10.2f}% "
                  f"{100.0 * derin_pay / derin_toplam:>6.1f}% "
                  f"{len(kotu_tohum):>7}/{len(tohumlar)}")
    print()
    print("  'kopuk_tohum' = en az bir anda kopmus tohum sayisi. Anlik")
    print("     ortalama kucuk gorunse de, kosunun herhangi bir aninda kopan")
    print("     bir tohum U1 kolundan dislanmak zorundadir.")


def gorev_kolu_kalibrasyonu() -> None:
    """Görev kolunun yoğunluğunu bağımsız kolla eşitler; eşit değilse ölçülen
    fark koordinasyonun değil seyrekliğin farkı olur.

    Eşitleme kullanılabilir bağ grafiğinde yapılır (K-096). Kümelenmiş
    yerleşimde iki yarıçap aynı oranda ölçeklenmez, bu yüzden 280 m'lik diskte
    eşitlemek yetmez. Ölçüt: |görev derecesi − bağımsız derecesi| en küçük olan
    yarıçap.
    """
    print()
    print("=" * 78)
    print("4 - GOREV KOLU KALIBRASYONU  (kullanilabilir bag grafiginde)")
    print("=" * 78)
    tohumlar = list(range(1000, 1008))
    zamanlar = (50.0, 175.0, 320.0)

    def derece(senaryo: str, **ek) -> float:
        toplam = []
        for tohum in tohumlar:
            kfg = DS.konfig(kol="kalib", senaryo=senaryo, tohum=tohum, **ek)
            top = topoloji_kur(kfg, Akislar(tohum))
            kanal = Kanal(kfg, top)
            veri = _veri_cercevesi(kfg)
            onay = cerceve_kur(kfg, "onay")
            n = kfg.dugum_sayisi
            for t in zamanlar:
                kon = [top.konum(i, t) for i in range(n)]
                kom = _graf(kanal, kfg, veri, onay, kon, t)
                toplam.append(sum(len(k) for k in kom) / n)
        return ist.mean(toplam)

    taban = derece("bagimsiz-yok")
    print(f"  bagimsiz-yok referans derecesi : {taban:.3f}")
    print(f"  {len(tohumlar)} tohum × {len(zamanlar)} zaman noktasi\n")
    print(f"  {'yaricap_m':>10} {'gorev_derece':>13} {'fark':>8} {'oran':>7}")
    en_iyi = None
    for r in (YARICAPLAR_REFERANS if DS.referans_mi() else YARICAPLAR):
        d = derece("gorev-yok", gorev_grup_yaricapi_m=r)
        fark = abs(d - taban)
        if en_iyi is None or fark < en_iyi[2]:
            en_iyi = (r, d, fark)
        print(f"  {r:>10.0f} {d:>13.3f} {fark:>8.3f} {d / taban:>7.3f}")
    r, d, fark = en_iyi
    print(f"\n  SECILEN YARICAP: {r:.0f} m  "
          f"(derece {d:.3f} ↔ {taban:.3f}, fark {fark:.3f})")
    print("     Bu sayi elle secilmedi: farki en kucuk yapan izgara noktasi.")
    print("     Izgara adimi 100 m; daha ince arama ancak fark tohum")
    print("     gurultusunun altina inerse anlamli olur.")


if __name__ == "__main__":
    DS.secimi_oku()                         # K-183
    # K-259: `--dugum N` ve `--ek-kayip X` da okunur ve başlığa yazılır.
    print(f"  {DS.kapsam_ozeti()}")
    if DS.referans_mi():
        ALANLAR = ALANLAR_REFERANS
    argv = sys.argv[1:]
    if "--tohum" in argv:
        i = argv.index("--tohum")
        TOHUMLAR = range(1000, 1000 + int(argv[i + 1]))
        argv = argv[:i] + argv[i + 2:]
    # Bölüm seçimi: dört bölüm birlikte uzun sürer. Alan çapası `yaricaplar` ve
    # `alan_taramasi`ndan okunur.
    BOLUMLER = {"yaricaplar": yaricaplar, "alan_taramasi": alan_taramasi,
                "zaman_ve_kol": zaman_ve_kol,
                "gorev_kolu": gorev_kolu_kalibrasyonu}
    secim = list(BOLUMLER)
    if "--bolum" in argv:
        i = argv.index("--bolum")
        secim = [a for a in argv[i + 1].split(",") if a]
        argv = argv[:i] + argv[i + 2:]
        bilinmeyen = [a for a in secim if a not in BOLUMLER]
        if bilinmeyen:
            raise SystemExit(f"bilinmeyen bolum: {bilinmeyen} — "
                             f"secenekler: {list(BOLUMLER)}")
    if argv:
        ALANLAR = tuple(float(a) for a in argv)
    for _ad in secim:
        BOLUMLER[_ad]()
