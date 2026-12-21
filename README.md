# DESPARETE

**Karıştırma (jamming) altındaki taktik İHA mesh ağları için bir yönlendirme protokolü ve onu ölçmek için yazılmış bir simülatör.**

DESPARETE bir kısaltmadır: *Distance-vector Evidence-based Swarm Protocol for Anti-jamming Routing in Electronic-warfare Tactical Environments* (elektronik harp altındaki taktik ortamlarda karıştırmaya karşı yönlendirme için kanıta dayalı uzaklık-vektörü sürü protokolü).

TÜBİTAK 2204-A Lise Öğrencileri Araştırma Projeleri · Yazılım / Havacılık ve Uzay

> *In English:* DESPARETE (Distance-vector Evidence-based Swarm Protocol for Anti-jamming Routing in Electronic-warfare Tactical Environments) is a high-school research project (TÜBİTAK 2204-A) that designs a routing protocol for tactical UAV mesh networks under RF jamming. The repository contains a purpose-built discrete-event simulator with a 1:1 reference world (802.11b radio, realistic jammers), source-faithful implementations of the baseline protocols (AODV, OLSRv2, Babel), and the measurement tooling used to compare them. Documentation is in Turkish.

---

## Proje ne yapıyor?

Bir İHA sürüsünde düğümler birbirinin paketini taşır: telemetri yer istasyonuna, komutlar ters yönde gider. Karıştırıcı devreye girdiğinde bağlar rastgele değil **yapılı** biçimde bozulur: karıştırıcı bir yerde durur ya da hareket eder, sürekli ya da aralıklı yayın yapar, alıcıyı sağırlaştırır ya da yakınındaki vericiyi susturur. Proje iki soruya cevap arar:

1. Yaygın yönlendirme protokolleri bu koşullarda nasıl ve ne kadar bozuluyor? Kıyas tabanı reaktif AODV, bağ durumu standardı OLSRv2 ve bağ kalitesine bakan proaktif uzaklık-vektörü protokolü Babel'dir (`v2/04` §1).
2. Bu çalışmada önerilen **DESPARETE** protokolü, karıştırmayı gerçek bir telsizin ölçebildikleriyle fark edip ondan kaçınarak daha yüksek teslim sağlayabilir mi?

İkinci soru iki ayrı iddia olarak sınanır:
- **karıştırma altında daha yüksek teslim** (birincil test: karıştırıcının açık dönemlerinde doğan telemetrinin yer istasyonuna teslim oranı);
- bu kazancın **karıştırmaya özgü** olması (karıştırıcısız ikiz hücreyle fark-içinde-fark ve mekanizmaların ablasyonu, [`v2/06`](v2/06-ON-KAYIT.md) §0.4.5).

Çalışma bir tasarım projesidir: çözüm kurulur ve kontrollü bir ortamda ölçülür. Önceden ilan edilmiş bir yanlışlanma koşulu tetiklenirse sonuç negatif sonuç olarak raporlanır.

## Durum — 14 Aralık 2026

- **Simülatör:** gerçek ölçekli referans dünyada kalibre edildi ve doğrulandı (Faz 4).
- **Taban protokoller:** AODV, OLSRv2 ve Babel kaynaklarına kural kural sadık yazıldı; kabul testinden ve bağımsız denetimden geçti ve donduruldu (`AODV-k` · `OLSRv2-b` · `Babel-a`). Rakiplerin en güçlüsü Babel.
- **DESPARETE (Faz 5):** hâkimiyet (5-1) ve araştırma (5-2) tamamlandı; 5-3'te ilk tasarım kodlandı ve ölçüldü. 24 Kasım'da protokol baştan, bileşen bileşen yeniden tasarlandı ([`v2/18`](v2/18-YENI-TASARIM.md)): yedi bileşen onaylandı, tasarım bağımsız denetimden geçti ve 28 Kasım'da dondu. Kodu yazıldı ve sınandı (29 Kasım). Büyük geliştirme ölçümü 29–30 Kasım'da tamamlandı; ardından protokolün geliştirilmesi durdu ve ölçülecek sürüm (DESPARETE 6) kabul denetimlerinden geçip 1 Aralık'ta donduruldu. Faz 5 kapandı.
- **Faz 6 (2–14 Aralık):** ön-kaydın kesinleşmesi ve mühür. Ön-kaydın açık kararları verildi: birincil ölçü yalnız İHA'lardan yer istasyonuna giden telemetridir; karşılaştırma protokollerine ilişkin hipotez daraldı; karar eşiği referans dünyada ölçüldü (0,0326) ve 40 tohumun yeterli olduğu görüldü; "üstün" hükmü bu eşikle verilir, 0,05'lik tasarım hedefi yanında betimleyici yazılır; güven aralığı, kontrol yükü, temas kaybı ve durdurma kuralı tanımlandı. Sürü büyüklüğünün (20 · 60 İHA), bağ uzunluğunun (alımda ek kayıp) ve sönümlemenin (Rician K) sonuca etkisi ölçüldü: DESPARETE'nin Babel'e farkı bu altı ayarda sürdü, referans ayarda ise yeni tohumlarla kayboldu (betimleyici; hüküm ana deneyde). Simülatörde, uzun koşularda ağı durduran bir zamanlama kusuru bulunup düzeltildi; düzeltmenin eski ölçümlere etkisi karar eşiğinin altında kaldı ve sonucun koşu uzunluğundan bağımsız olduğu ölçüldü. Parametre kökenlerinin hepsi gerekçelendi; ana deneyin koşum ve analiz hattı yazıldı, son denetimden ve referans dünyadaki dumandan geçti; simülatörün davranışının değişmediği son regresyonla gösterildi ve yeniden üretim tarifi yazıldı. Ön-kayıt 14 Aralık'ta mühürlendi.
- **Şimdi (Faz 7):** ana deney 19 Aralık'ta bitti: mühür commit'inin dondurulmuş kopyasından 560 koşu, 94,6 saat, hepsi geçerli. Sonuçları ve ön-kaydın hükümleri [`v2/12`](v2/12-YOL-HARITASI.md) §1'de. Rapor yazılıyor.
- **Teslim:** proje hedefi 19 Aralık 2026 (resmî son başvuru 4 Ocak 2027).

Güncel durum ve plan: [`v2/12-YOL-HARITASI.md`](v2/12-YOL-HARITASI.md).

---

## Depoda ne var?

| dizin | içerik |
|---|---|
| [`sim2/`](sim2) | kesikli-olay simülatörü |
| [`protokoller/`](protokoller) | taban protokoller: AODV (RFC 3561) · OLSRv2 (RFC 7181) · Babel (RFC 8966) · DESPARETE (yeni tasarım `desparete6*.py`; önceki sürümler `desparete.py`, `desparete5*.py`) |
| [`kalibrasyon/`](kalibrasyon) | ölçüm, kalibrasyon ve kabul kapısı araçları — belgelerdeki sayıların üreticileri |
| [`analiz/`](analiz) | ön-kaydın istatistik planı (Wilcoxon, Holm, eşik, güç) |
| [`tests2/`](tests2) | test takımı (pytest) |
| [`v2/`](v2) | proje belgeleri |
| [`protokol_kaynaklari/`](protokol_kaynaklari) | birincil kaynaklar, uygulama kaynakları, literatür taraması |
| [`arsiv/`](arsiv) | ölçüm teşhisleri, eski belge sürümleri, DESPARETE'nin v0.1 tasarım taslağı |

Betiklerin ürettiği sonuç dosyaları depoya dahil değildir; her makinede yerel olarak üretilir.

---

## Simülatör

Hazır bir ağ simülatörü yerine projenin kendi simülatörü yazıldı; amaç karşılaştırmanın her varsayımının görünür ve sınanabilir olmasıdır.

- **Referans dünya (1:1):** 40 İHA, 33 km'lik alan, 50–300 m irtifa, 40–120 km/h (bağımsız ve görev kollarında; formasyonda sürü istasyon tutar, ortak transit modellenmez); dört hareketlilik kolu (statik · bağımsız · görev · formasyon). Her sayı kaynaklı ya da ölçülmüştür ([`v2/14`](v2/14-REFERANS-DUNYA.md)).
- **Telsiz ve kanal:**
  - 802.11b DSSS: işlem kazancı, 1–11 Mb/s hız uyarlaması, enerji sezmeli taşıyıcı dinleme; 20 dBm EIRP.
  - Kanal: serbest uzay yol kaybı, gölgeleme, Rician hızlı sönümleme, yer–hava kanalı.
  - Alıcı: parça başına SINR → paket hata olasılığı.
- **MAC:** IEEE 802.11 DCF, onay ve yeniden deneme, yakalama etkisi.
- **Tehdit:** beş karıştırıcı sınıfı (sürekli · darbeli · reaktif · aldatıcı · taramalı) ve beş tehdit ailesi (tek merkez · cephe hattı · derin sızma · hedef koruma · hava eşlik).
- **Trafik:** yere toplama (telemetri + komut) ve eşler arası.

Karşılaştırmanın geçerliliği için koda gömülü yapısal güvenceler:

- **Kâhin bilgisi karara giremez.** Protokoller yalnız gerçek bir telsizin ve otopilotun verebileceği gözlem penceresini görür; sızıntı testle denetlenir ([`v2/05`](v2/05-GOZLEM-PENCERESI.md)).
- **Hiçbir paket sessizce kaybolmaz.** Her koşuda `üretilen = teslim + düşen + kuyrukta + uçuşta` denetlenir.
- **Aynı tohum, aynı dünya.** Kanal rastgeleliği protokolden bağımsızdır; aynı tohumda her protokol birebir aynı dünyayı, trafiği ve kanalı görür, karşılaştırmalar eşleştirilmiştir.
- **Her parametrenin kökeni kayıtlıdır.** Kovalar: türetilmiş · ölçülmüş · kaynak · duyarsız · tedavi · kol tanımı · dünya tanımı · sınanmamış. Kapsamı daraltan kararlar ayrıca "kapsam ilanı" olarak kaydedilir; mimari denetimi sayar.

Doğrulama dört seviyededir: analitik karşılaştırma, korunum kontrolleri, iç tutarlılık ve yayımlanmış bir sonucun (Li vd., çok atlamalı zincir kapasitesi) yeniden üretilmesi. Ayrıntı: [`v2/07`](v2/07-SIMULATOR-TASARIMI.md).

## Taban protokoller

Protokoller birincil kaynaklarına kural kural sadık yazıldı; parametreler kaynak varsayılanıdır ve hiçbiri senaryoya göre ayarlanmaz. Modellenmeyen özellikler ve belirsiz noktalardaki seçimler her protokolün beyan tablosunda gerekçesiyle durur: [`aodv_bicim.py`](protokoller/aodv_bicim.py) · [`olsrv2_bicim.py`](protokoller/olsrv2_bicim.py) · [`babel_bicim.py`](protokoller/babel_bicim.py).

Kabul kapısı (U1): karıştırıcısız kollarda protokolün teslim oranı aynı dünyada koşan bir kâhine oranlanır ([`v2/04`](v2/04-KARARLAR.md) §5). Üçüncü rakip Babel, bağ kalitesine (ETX) bakan proaktif bir uzaklık-vektörü protokolüdür; rakiplerin en güçlüsüdür.

## DESPARETE

> Bu bölüm donmuş tasarımı (28 Kasım) özetler. Bağlayıcı olan tasarım belgeleridir ([`v2/18`](v2/18-YENI-TASARIM.md), [`v2/bilesen/`](v2/bilesen)); kod bu belgelerden yazıldı: [`protokoller/desparete6.py`](protokoller/desparete6.py) (kabuk) ve bileşen modülleri (`desparete6_*.py`).

Tek hedefe (geçide) yönelik bir yönlendirme protokolü: telemetriyi her düğümden geçide taşır, komutu telemetrinin geldiği yolun tersinden götürür. Yedi bileşenden kurulur. Karıştırmaya karşı mekanizmalar ayrı bir katmandır ve tek bayrak grubuyla kapatılabilir; böylece kazancın karıştırmaya özgü olup olmadığı ölçülebilir.

- **Komşu ve bağın ölçüsü (B1):** selamın iki yönlü teslim oranı ve veri çerçevelerinin kendi deneme sayısı, ikisi ham ve aynı birimde (beklenen deneme sayısı, ETX).
- **Karıştırma kanıtı (B2):** düğüm kendi kanal ölçümünden ve çözdüğü çerçevelerden karıştırıldığını anlar ve selamındaki bir bitle bildirir; gönderici de veri çerçevelerinin sonucundan bağ başına kanıt toplar. Kurallar ve eşikler önceden yazılı bir teşhis ölçümüyle seçildi. "Karıştırıcı tespiti" iddiası yoktur; protokol yalnız yerel olarak ölçebildiğine göre davranır.
- **Bağın durumu (B3):** bağın maliyeti selamdan, eşikle düşürme yok; karıştırılan bağ son çare olur, kanıt kalkınca karıştırmadan önceki kalitesiyle hemen döner.
- **Yol (B4):** Babel ailesinin uygulanabilirlik koşuluyla döngüsüz yol; olağan bağlar son çaredekilerden önce.
- **İletim kararı (B5):** telemetri her an ardıla gider; tek yol, kopya ve sapma yok.
- **Kontrol iletileri (B6):** selam aralığı uyarlanır (bir değişim olunca 0,5 s, sakin ağda 2 s'ye kadar); selam ilanı, karıştırma bitini ve komşulardan ölçülen teslim oranlarını taşır.
- **Bekletme ve komut (B7):** yolu olmayan paket atlama başına en çok 1 s bekler; komut, telemetrinin geldiği yolun tersinden (geri iz) gider.

Kodda ayrıca iki önceki sürüm karşılaştırma ve kayıt için durur: ilk taslak v0.4.1 (`protokoller/desparete.py`) ve 5-3'ün ilk tasarımı (`protokoller/desparete5*.py`; kararları [`v2/arsiv/17`](v2/arsiv/17-TASARIM-KARARLARI.md), 28 Kasım'da arşive taşındı). İlk tasarım taslağı (v0.1, 22 Eylül) arşivdedir: [`arsiv/DESPARETE_TASARIM_PAKETI_v0.1_2026-09-22/`](arsiv/DESPARETE_TASARIM_PAKETI_v0.1_2026-09-22).

## Yöntem

- **Ön-kayıt.** Hipotezler, eşiklerin türetme formülleri ve analiz planı sonuç görülmeden yazılır. Ana deney tohumlarıyla (2000–2039) mühürden önce hiçbir protokol koşulmaz ([`v2/06`](v2/06-ON-KAYIT.md)).
- **İstatistik.** Ana deney 40 tohumdur; eşleştirilmiş, çift yönlü Wilcoxon testi ve aile içinde Holm düzeltmesi kullanılır. Sonuçlar etki büyüklüğü ve güven aralığıyla verilir.
- **Metrikler** üçlü sunulur: teslim · gecikme · kontrol yükü. Ayrıca karıştırmaya tepki ölçülür: şok derinliği, toparlanma süresi, tespit gecikmesi.
- **Ablasyon.** Önerilen protokolün mekanizmaları ayrı yapılandırma bayraklarıyla açılıp kapanır; bir kazancın hangi mekanizmadan geldiği ölçülür.
- **Ölçüm disiplini.** Her sayı üretici komutuyla yazılır; sonucu ya da bir kararı etkileyen her ölçümün ölçütü ölçümden önce kayda girer.
- **Kararlar** konu konu [`v2/04-KARARLAR.md`](v2/04-KARARLAR.md), tarihçesi [`v2/kayit/KARAR-GUNLUGU.md`](v2/kayit/KARAR-GUNLUGU.md).

---

## Kurulum ve çalıştırma

Gereksinimler: **Python 3.11** ve sürümleri [`requirements.txt`](requirements.txt)'te sabitlenmiş `numpy`, `scipy`, `pytest` (geliştirme: Python 3.11.8 · numpy 2.4.6 · scipy 1.17.1 · pytest 8.2.2).

```bash
pip install -r requirements.txt
```

Komutlar depo kökünden çalıştırılır; Windows konsolunda `PYTHONIOENCODING=utf-8` gerekir. Windows'ta birden çok Python kuruluysa `python` yerine `py -3.11` kullanın.

```bash
PYTHONIOENCODING=utf-8 python -m pytest tests2 -q            # test takımı, ~20 dk
PYTHONIOENCODING=utf-8 python kalibrasyon/mimari_denetimi.py  # mimari ve parametre kökenleri
```

**Tek bir koşu** — referans dünyada, statik kolda, kısa pencerede AODV:

```python
from sim2.kanal.dunya import referans_2026
from sim2.kosum.kurulum import kurulum_yap
from sim2.kosum.kosu import Kosu
from sim2.kosum.sonuc import sonuc_satiri
from protokoller.aodv import AODV

kfg = referans_2026(kol="ornek", senaryo="statik-yok", tohum=1000,
                    trafik_deseni="yere_toplama",
                    karistirici_baslangic_s=5.0, isinma_s=10.0,
                    olcum_bitis_s=40.0, kosu_bitis_s=50.0)
kur = kurulum_yap(kfg)
kosu = Kosu(kur, lambda i: AODV(i))
kosu.kostur()
satir = sonuc_satiri(kur, kosu.dugumler, "aodv")
print(satir["korunum"]["gecerli"], satir["metrikler"]["pdr_pencere"])
```

Senaryo adı `<hareketlilik kolu>-<karıştırıcı sınıfı>` biçimindedir (ör. `formasyon-surekli`). `Konfig()` doğrudan kullanılırsa eski 1:50 ölçekli geliştirme dünyası kurulur; deneyler referans dünyada koşar. Tam uzunlukta (350 s) bir koşunun süresi protokole göre 1–8 saattir ([`v2/12`](v2/12-YOL-HARITASI.md) §3).

### Ana deneyin yeniden üretimi

Ana deney, ön-kaydın mühür commit'inden koşulur: `cd173c1` (14 Aralık 2026; iletisi "MÜHÜR" ile başlar; [`v2/06`](v2/06-ON-KAYIT.md)). Aşağıdaki adımlar onu temiz bir kopyadan yeniden üretir. Simülasyon belirlenimcidir: aynı kod ve aynı tohum, kimlik ve zaman damgası dışında birebir aynı sonuç satırını verir (`tests2/test_ana_deney.py`).

```bash
git clone https://github.com/Xelma123/DESPARETE.git && cd DESPARETE
git checkout cd173c1
pip install -r requirements.txt
export PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1
python -m pytest tests2 -q                  # isteğe bağlı doğrulama, ~20 dk
python kalibrasyon/mimari_denetimi.py       # "Yapisal ihlal YOK." basmalı
```

Uzun koşu, sürerken değişmeyen bir kod kopyasından yapılır; kopyanın commit'le birebir olduğu gösterilir:

```bash
python arsiv/teshis/faz4_2026-09-26/dondur.py <klasör>/kopya
python arsiv/teshis/faz4_2026-09-26/kopya_ozet.py <klasör>/kopya cd173c1 > <klasör>/kopya_ozet.txt
cd <klasör>/kopya
```

Plan, 14 (senaryo, protokol) çifti × 40 tohum = 560 koşudur (`analiz/ana_deney.py::PLAN`). Koşum parça parça yapılabilir: senaryo, protokol ve tohum alt kümeleri ayrı komutlarla koşulur; biten koşu atlanır, kesilen koşu kaldığı yerden sürer. Ana deney tohumları (2000–2039) `--ana-deney` bayrağı olmadan reddedilir. Parçalar arasında yalnız geçerlik denetimi yapılır; analiz, plan tamamlanınca bir kez yapılır.

```bash
python -u kalibrasyon/ana_deney_kosum.py plan --tohumlar 2000-2039
python -u kalibrasyon/ana_deney_kosum.py kos --tohumlar 2000-2039 --ana-deney [--hucreler …] [--kollar …]
python -u kalibrasyon/ana_deney_kosum.py denetim --tohumlar 2000-2039
python -I analiz/ana_deney.py analiz --tohumlar 2000-2039 --cikti ../analiz.md
```

Satırlar kopyanın `ciktilar2/ana_deney/<senaryo>/<protokol>/<tohum>.json.gz` dosyalarına yazılır; analiz, ön-kaydın bütün testlerini ve betimleyicilerini Markdown ve JSON olarak verir. Hata kaydı bırakan bir koşu varsa analiz, sebebi araştırıldıktan sonra `--hatalari-kabul` ile yapılır. 8 işçiyle tek bir kişisel bilgisayarda toplam süre kabaca 90 saattir (dumanın koşu sürelerinden hesap) ([`v2/12`](v2/12-YOL-HARITASI.md) §3).

Ana deneyin sonuç dosyalarının SHA-256 listesi `arsiv/teshis/faz7_ana_deney_2026-12-14/sonuclar_sha256.txt`'tedir; dosyalar git dışında ayrıca saklanır. Arşivlenen dosyaların değişmediği bu listeyle gösterilir. Yeniden koşulan satırların kimlik ve zaman alanları farklı olduğu için dosya özetleri de farklıdır; ölçüler aynıdır, analizin sayıları da aynıdır (güven aralığı ve güç sabit tohumla hesaplanır).

---

## Simülasyon ve gerçeklik

Bu çalışma bir kavram kanıtıdır. Kullanılan yayılım ve karıştırma modelleri gerçek RF ortamının basitleştirilmiş temsilleridir. Sonuçlar saha performansı öngörüsü olarak yorumlanmamalıdır; bulgular yalnız modellenen koşullar altında **göreli** karşılaştırma olarak geçerlidir. Gerçek RF, SDR ve uçuş testi kapsam dışıdır.

## Yapay zekâ kullanımı

Proje fikri, kapsam ve gerçekçilik kararları ve DESPARETE'nin tasarımı bana aittir. Yazılımın büyük bölümünü yapay zekâ araçları yazdı; hata ayıklamada ve sonuçların derlenmesinde de yapay zekâ kullandım. Kararlar tarihli olarak kayıtlıdır ([`v2/kayit/KARAR-GUNLUGU.md`](v2/kayit/KARAR-GUNLUGU.md)) ve bir mekanizmanın katkısı ablasyonla ölçülür.

## Lisans

Özgün kaynak kodu ve belgeler [Apache License 2.0](LICENSE) ile lisanslanmıştır — Copyright 2026 Xelma123. [`protokol_kaynaklari/`](protokol_kaynaklari) içindeki üçüncü taraf malzeme (ns-3, Linux ve olsrd2 kaynak dosyaları, RFC metinleri, makaleler) bu lisansın kapsamında değildir; her biri kendi lisansı ve telif hakkıyla dağıtılır ([`NOTICE`](NOTICE)).
