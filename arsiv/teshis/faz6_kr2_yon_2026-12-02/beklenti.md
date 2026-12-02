# Faz 6 · KR-2'nin gerçeklemesi: birincil metrik yalnız telemetri — beklenti

> 2 Aralık 2026 · karar K-257 · **kodlamadan önce yazıldı**; commit'le girer, kod, testler ve regresyon ondan sonra. Sonuç ayrı `sonuc.md`'ye yazılır, bu dosyaya dokunulmaz. Kuraldan sonra görülenler orada ayrı bölümdedir ve karar girdisi değildir.

## 1 · Amaç

K-257'yle birincil metrik `PDR_açık` yalnız telemetridir (İHA'lardan geçide giden akışlar). Bugün satır da analiz de açık dönemde doğan paketleri yönüne bakmadan sayıyor:
- `sim2/olcum/evre.py::evre_sozlugu` paket defterinin bütün doğumlarını ve teslimlerini kullanır;
- `analiz/satir.py::donem_sayim` ham listeden (`ham["dogum_s"]`, `ham["teslim_dogum_s"]`) sayar.

Bu iş ölçüm aracına yön ayrımını ekler. Simülasyonun davranışı değişmez; yalnız satıra yeni alanlar girer ve analiz birincili telemetriden hesaplar.

## 2 · Değişiklik (kodlamadan önceki tanımı)

1. **`sim2/olcum/paket_defteri.py`**
   - `ham_sozluk(akis_siniflari=None)`: `ham`'a iki alan eklenir.
     - `dogum_akis_kimlikleri`: her doğumun akış kimliği, `dogum_s` ile aynı sırada. `dogum_s`'in kendisi birebir aynı kalır.
     - `akis_siniflari`: sınıf → sıralı akış kimlikleri (`telemetri`, `komut`); eşler arası desende `None`.
   - Sınıfa süzülmüş salt okunur bir görünüm (`dogumlar()` ve `kayitlar()` aynı imzayla). Evre hesabı yalnız bu ikisini okuduğu için (`Evreler.__init__`) görünüm onun girdisi olur.
2. **`sim2/olcum/evre.py::evre_sozlugu(…, akis_siniflari=None)`:** çizelgeli satırda, sınıf haritası varsa her sınıf için açık ve sessiz dönem oranları eklenir: `pdr_acik_<sınıf>`, `pdr_acik_<sınıf>_n`, `pdr_sessiz_<sınıf>`, `pdr_sessiz_<sınıf>_n` (`<sınıf>` = `telemetri`, `komut`). Bütün trafiğin `pdr_acik`'ı ve öteki evre metrikleri değişmez.
3. **`sim2/olcum/metrikler.py`, `sim2/kosum/sonuc.py`:** sınıf haritası (bugün yalnız `metrik_sozlugu`na gidiyor) evre hesabına ve `ham_sozluk`'a da geçirilir. Ölçüm defterleri geçidi bilmez; haritayı dışarıdan alır.
4. **`analiz/satir.py`:**
   - `donem_sayim` ve `donem_pdr`'a `sinif` parametresi eklenir. `None` bütün trafik demektir ve bugünkü davranıştır.
   - Sabit `BIRINCIL_SINIF = "telemetri"` (K-257).
   - `ham_denetimi` yeni alanları ham listeden tam eşitlikle yeniden üretir.
5. **`analiz/hucre.py`:** birincil sütun (`pdr_acik`) `sinif=BIRINCIL_SINIF` ile hesaplanır. Bütün trafik ikincil sütundur. Fark-içinde-fark birincilden.
6. **`kalibrasyon/kayip_anatomisi.py`:** gecikme tavanlı ikincil metrik telemetriden hesaplanır; bütün trafiğinki yanında verilir.
7. **Testler (`tests2/`):**
   - `dogum_s` birebir aynı ve `dogum_akis_kimlikleri` hizalı;
   - sınıf başına doğan ve teslim sayılarının toplamı bütün trafiğinkine eşit;
   - satırdaki sınıf oranları ham listeden tam eşitlikle yeniden üretilir;
   - eşler arası desende yeni alanlar `None`, satırın geri kalanı birebir;
   - `donem_pdr(sinif=None)` bugünküyle aynı.

**Değişmeyenler:** U1'in ve evre kapılarının ölçütleri (bütün trafik), donmuş protokol dosyaları (`tests2/test_donma.py`), regresyonun vaka listesi.

## 3 · Sorular ve karar kuralı

- **S1 · Davranış değişmedi mi?** Yeni taban `k257` dondurulmuş kopyadan üretilir (89 vaka) ve `k255`le karşılaştırılır.
  - İzin verilen farklar yalnız şunlardır: `ham.dogum_akis_kimlikleri`, `ham.akis_siniflari`, `metrikler`deki sınıf başına dönem alanları (`pdr_acik_*`, `pdr_sessiz_*`) ve kodun özeti.
  - Kural: eski bir alan farklıysa kusurdur; düzeltilir ve regresyon yeniden koşulur. Temizse geçerli taban `k257` olur.
- **S2 · İki gerçekleme tutuyor mu?** Çizelgeli ve yere toplamalı her regresyon vakasında iki eşitlik aranır (örneğin `u-birincil-evre-en_guvenilir_kahin`, `u-birincil-desparete6`):
  - satırdaki `pdr_acik_telemetri` ile `analiz/satir.py::donem_pdr(…, sinif="telemetri")` tam eşittir;
  - telemetrinin ve komutun doğan ve teslim sayılarının toplamı, bütün trafiğinkine eşittir.

  Kural: tek bir eşitsizlik kusurdur.
- **S3 · Testler.** Yeni testler ve ilgili test dosyaları geçer. İşin kapanışında tam takım ve mimari denetimi koşulur; ihlal olmamalı.

## 4 · Öngörüler (kodlamadan önce)

- **S1:** 89/89 vakada eski alanlar birebir; farklar yalnız ilan edilen alanlarda.
- **S2:** bütün çizelgeli yere toplama vakalarında tam eşitlik.
- **Büyüklük:** bu vakalarda |`pdr_acik_telemetri` − `pdr_acik`| ≤ 0,02, çünkü telemetri paketlerin %97,5'i. Komutun kendi oranı az paketle hesaplandığı için dalgalı olur.
- **Süre:**
  - regresyon üretimi ~1 sa 15 dk (30 Kasım'daki 89 vakalık üretim 1 sa 13 dk);
  - karşılaştırma birkaç saniye;
  - tam takım ~16 dk.

## 5 · Koşu

1. Kopya dondurulur ve özeti alınır:
   - `py -3.11 arsiv/teshis/faz4_2026-09-26/dondur.py arsiv/teshis/faz6_kr2_yon_2026-12-02/kopya`
   - `kopya_ozet.py … > kopya_ozet.txt`
2. `kosu.sh` adımları sırayla koşar; her adımın saati `zaman.txt`'e yazılır:
   - `uret k257`
   - mimari denetimi
   - `karsilastir k255 k257 --izin …`
   - S2'nin denetimi (`s2_denetim.py`)
   - tam takım
3. Tek ağır iş koşar ve makine uyanık tutulur.

## 6 · Kapsam dışı

Evre metriklerinin öteki ölçüleri (şok derinliği, toparlanma, tespit gecikmesi) bütün trafik üzerinden kalır. U1'in ve evre kapılarının ölçütleri değişmez. Temas kaybının tanımı mühürde yapılır.
