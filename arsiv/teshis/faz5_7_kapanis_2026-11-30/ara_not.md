# Faz 5.7 · ara not — regresyonun karşılaştırması durdu (30 Kasım, sonuçtan sonra)

> Beklentiye dokunulmadı. Bu not karşılaştırmanın sonucunu gördükten sonra yazıldı; kuyruğun kalanı bu notla `kalan.sh`'ten koşar. Sonuç `sonuc.md`de ayrıca yazılır.

**Ne oldu.** `kosu.sh`'in üçüncü adımı (`karsilastir k249 k255`, 20:53) çıkış 1 verdi ve kuyruk kuralı gereği durdu (`karsilastir.txt`). Metriklerde ve ham veride fark yok; yeni iki vaka geçerli. Fark iki kayıt alanında:

| alan | k249 | k255 | sebep |
|---|---|---|---|
| `ortam.platform` (87 vaka, BULGU) | `Windows-10-10.0.26200-SP0` | `Windows-10-10.0.26300-SP0` | işletim sistemi güncellendi. Python, numpy ve scipy aynı; alan simülasyona girmez |
| `teshis.koken_kovalari.OLCULMUS` (87 vaka, izinli önek) | 19 | 20 | `kalibrasyon/aodv_uygunluk.py::_AODV_K_IZ` kaydı köken defterine a502b23'te (19 Ekim) eklendi; `k249` tabanı ondan önce, 5161bb9'un kopyasından (17 Ekim) üretilmişti. K-249'un kaydında "beklentiden sapma" olarak yazılı |
| `teshis.koken_kovalari.TURETILMIS` (87 vaka, izinli önek) | 67 | 83 | beklentide ilan edilen +16 (f956c48) |

Beklenti "fark yalnız TÜRETİLMİŞ kovasında ve +16" diyordu. ÖLÇÜLMÜŞ'teki +1 ilan edilmemişti; sebebi yukarıda bulundu ve simülasyona girmeyen bir kayıttır. Öteki kovalar değişmedi.

**Karar (sonuçtan sonra, K-249'daki emsalle aynı yol: sebebi bulunan kayıt farkı `--izin`le geçilir).** Karşılaştırma `--izin teshis.koken_kovalari,ortam.platform` ile yinelenir. Ölçütün kendisi (metriklerde ve hamda birebir, yeni vakalar geçerli) değişmez. Kuyruğun kalanı (U3, G1-P, U1, G1ç, G2ç + G4ç) aynı dondurulmuş kopyadan `kalan.sh` ile koşar; `kosu.sh` commit'teki hâliyle kalır. Bu değişiklik kapanışın K kaydına "sonuçtan sonra" diye yazılır.

**Yineleme** (`karsilastir_2.txt`, 23:42): 🟢 BİREBİR (izinli farklar dışında). Yeni iki vaka geçerli. Kuyruğun kalanı 23:42'de U3'le başladı.

**Kayıt numarası.** K-255 aynı akşam adın açılımına verildi. Kapanışın kaydı K-256 olur; regresyon tabanının etiketi (`k255`) kuyruk başlarken verilmişti ve değişmez.
