# DESPARETE

Karıştırma (jamming) altındaki taktik İHA mesh ağları için bir yönlendirme protokolü ve onu ölçmek için yazılmış bir simülatör.

DESPARETE: *Distance-vector Evidence-based Swarm Protocol for Anti-jamming Routing in Electronic-warfare Tactical Environments*. TÜBİTAK 2204-A Lise Öğrencileri Araştırma Projeleri (Yazılım / Havacılık ve Uzay) için hazırlandı.

**Durum: Proje tamamlandı (Aralık 2026).**

*In English:* A routing protocol for tactical UAV mesh networks under RF jamming, and the discrete-event simulator used to compare it with AODV, OLSRv2 and Babel. Documentation is in Turkish.

## Protokol ve simülatör

DESPARETE her düğümün telemetrisini yer istasyonuna taşır, komutları telemetrinin geldiği yolun tersinden götürür. Bağın maliyeti ölçülen teslim oranından hesaplanır (ETX); döngüsüzlük, Babel'deki gibi bir uygulanabilirlik koşuluyla sağlanır. Düğüm karıştırıldığını kendi kanal ölçümünden anlar ve komşularına bildirir; karıştırılan bağ yalnız başka yol yoksa kullanılır. Tasarım [`v2/18`](v2/18-YENI-TASARIM.md) ve [`v2/bilesen/`](v2/bilesen) belgelerindedir.

Simülatör 33 km'lik bir alanda 40 İHA'yı 802.11b telsizi, MAC katmanı ve beş karıştırıcı sınıfıyla modeller. Protokoller yalnız gerçek bir telsizin ve otopilotun verebileceği bilgileri görür; aynı tohumda hepsi aynı dünyada, aynı kanalda çalışır. Ayrıntılar [`v2/07`](v2/07-SIMULATOR-TASARIMI.md) ve [`v2/14`](v2/14-REFERANS-DUNYA.md) belgelerindedir.

## Sonuç

Ana deney 560 koşudan oluştu (40 tohum) ve koşuların hepsi geçerli çıktı. Hipotezler, karar eşiği (0,0326) ve analiz planı deneyden önce yazıldı ([`v2/06`](v2/06-ON-KAYIT.md)). Ölçü, karıştırıcı açıkken üretilen telemetrinin yer istasyonuna teslim oranıdır.

| protokol | teslim oranı | DESPARETE'nin farkı [%95 GA] | hüküm |
|---|---|---|---|
| DESPARETE | 0,768 | | |
| Babel | 0,738 | +0,030 [0,015; 0,046] | ayırt edilemedi |
| OLSRv2 | 0,563 | +0,205 [0,188; 0,224] | fark eşiği geçti |
| AODV | 0,456 | +0,311 [0,294; 0,328] | fark eşiği geçti |

DESPARETE'nin karıştırmaya karşı mekanizmaları kapatıldığında teslim oranı düşmedi (0,770). Bu yüzden AODV ve OLSRv2'ye karşı görülen fark bu mekanizmalara bağlanamaz. Bütün hükümler [`v2/12`](v2/12-YOL-HARITASI.md) §1.1'de, ayrıntılı sayılar [analiz raporundadır](arsiv/teshis/faz7_ana_deney_2026-12-14/analiz.md).

Çalışma bir kavram kanıtıdır. Sonuçlar yalnız modellenen koşullarda göreli karşılaştırma olarak geçerlidir, saha performansı öngörüsü değildir. Gerçek RF, SDR ve uçuş testi yapılmadı.

## Depo yapısı

| dizin | içerik |
|---|---|
| [`sim2/`](sim2) | kesikli olay simülatörü |
| [`protokoller/`](protokoller) | DESPARETE (`desparete6*.py`) ve önceki sürümleri; karşılaştırma protokolleri AODV, OLSRv2 ve Babel; ana deneyde kullanılmayan AOMDV, OLSR ve JarmRout |
| [`kalibrasyon/`](kalibrasyon) | ölçüm, kalibrasyon ve denetim araçları, ana deneyin koşum betiği |
| [`analiz/`](analiz) | ana deneyin istatistik analizi |
| [`tests2/`](tests2) | testler (pytest) |
| [`v2/`](v2) | proje belgeleri ([dizin](v2/README.md)) |
| [`protokol_kaynaklari/`](protokol_kaynaklari) | RFC'ler, makaleler ve uygulama kaynakları |
| [`arsiv/`](arsiv) | ölçüm kayıtları ve eski sürümler |

## Kurulum ve çalıştırma

Python 3.11 gerekir. Komutlar depo kökünden çalıştırılır; Windows konsolunda `PYTHONIOENCODING=utf-8` ayarlanmalıdır.

```bash
pip install -r requirements.txt
python -m pytest tests2 -q     # yaklaşık 20 dakika
```

Tek bir koşu (40 İHA, karıştırıcısız statik ağ, 50 s; yaklaşık 1 dakika sürer):

```python
from sim2.kanal.dunya import referans_2026
from sim2.kosum.kosu import Kosu
from sim2.kosum.kurulum import kurulum_yap
from sim2.kosum.sonuc import sonuc_satiri
from protokoller.desparete6 import Desparete6

kfg = referans_2026(kol="ornek", senaryo="statik-yok", tohum=1000,
                    trafik_deseni="yere_toplama",
                    karistirici_baslangic_s=5.0, isinma_s=10.0,
                    olcum_bitis_s=40.0, kosu_bitis_s=50.0)
kur = kurulum_yap(kfg)
kosu = Kosu(kur, lambda i: Desparete6(i, kfg.gecit))
kosu.kostur()
satir = sonuc_satiri(kur, kosu.dugumler, "desparete6")
print(satir["korunum"]["gecerli"], satir["metrikler"]["pdr_pencere"])
```

Senaryo adı `<hareketlilik>-<karıştırıcı>` biçimindedir, örneğin `formasyon-surekli`.

## Ana deneyin yeniden üretimi

Ana deney `cd173c1` commit'indeki kodla koşuldu; güncel kod ondan yalnız yorumlarda ve mesaj metinlerinde ayrılır. Aynı kod ve aynı tohum, kimlik ve zaman damgası dışında aynı sonuç satırını verir.

```bash
git checkout cd173c1
python arsiv/teshis/faz4_2026-09-26/dondur.py ../kopya     # kodun dondurulmuş kopyası
cd ../kopya
python -u kalibrasyon/ana_deney_kosum.py kos --tohumlar 2000-2039 --ana-deney
python -u kalibrasyon/ana_deney_kosum.py denetim --tohumlar 2000-2039
python -I analiz/ana_deney.py analiz --tohumlar 2000-2039 --cikti ../analiz.md
```

Koşum 8 işçiyle 94,6 saat sürdü; kesilirse aynı komut kaldığı yerden sürer. Özgün sonuç dosyaları depoda değildir, SHA-256 listeleri [`sonuclar_sha256.txt`](arsiv/teshis/faz7_ana_deney_2026-12-14/sonuclar_sha256.txt) dosyasındadır.

## Yapay zekâ kullanımı

Proje fikri, kapsam ve gerçekçilik kararları ve DESPARETE'nin tasarımı bana aittir. Yazılımın büyük bölümünü yapay zekâ araçları yazdı; hata ayıklamada ve sonuçların derlenmesinde de yapay zekâ kullandım. Kararlar tarihli olarak kayıtlıdır ([`v2/kayit/KARAR-GUNLUGU.md`](v2/kayit/KARAR-GUNLUGU.md)).

## Lisans

Özgün kaynak kodu ve belgeler [Apache License 2.0](LICENSE) ile lisanslanmıştır. Copyright 2026 Xelma123. [`protokol_kaynaklari/`](protokol_kaynaklari) içindeki üçüncü taraf malzeme bu lisansın kapsamında değildir ([`NOTICE`](NOTICE)).
