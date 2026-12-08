# Faz 6 · iki kapsam seçiminin duyarlılığı (K-259) — sonuç

> 2 Aralık 2026'dan · ölçüt `beklenti.md` (commit `49ebc3c`, kodlamadan önce; §10'un notu commit `2d19a47`'de, koşudan önce) · kod `2d19a47` · saatler `zaman.txt`. Bu dosya aşama aşama yazılır: §1 kod ve regresyon, §2 kalibrasyon, §3 koşular ve okuma. Sonuçtan sonra görülenler ayrı bölümdedir ve karar girdisi değildir. Koşular 8 Aralık 05:25'te bitti; okuma §3.4'te, çıkanlar §5'te.

## 1 · Kod ve regresyon ✓

Kopya 22:01:42'de donduruldu: HEAD `2d19a47`, 186 dosya birebir (`kopya_ozet.txt`), `arac_hash` `82aa9afbc02ce52f45c542fca5376af1`. Adımlar `kosu_regresyon.sh`'tadır.

- **Üretim `k259`** (`uret_k259.txt`; 22:01:47–23:19:12): 89 vakanın 89'u geçerli, hata 0, süre 77,4 dk.
- **Mimari denetimi** (`mimari_k259.txt`): yapısal ihlal yok.
- **Karşılaştırma `k257` ↔ `k259`** (`karsilastir_k259.txt`, çıkış 0): **89/89 bulgusuz**, "BİREBİR (izinli farklar dışında)".
  - Kod kimliği (beklenen sınıf): `arac_hash`, `kosu_kimligi`, `calisma_kimligi` ve `zaman_damgasi_utc` 89 vakada; `protokol_hash` 12 kâhin vakasında (kâhinlerin özeti bütün `kalibrasyon/` paketidir).
  - İzinli farklar, §10.3'te koşudan önce yazılan üçü: `konfig.ek_alim_kaybi_db`, `kimlik.tedavi_hash`, `teshis.koken_kovalari.TEDAVI`. Üçü de 89 vakada.
  - `--sifir`: `konfig.ek_alim_kaybi_db` 89/89 vakada 0.
  - Öteki bütün alanlar birebir: metrikler, sayaçlar, ham listeler ve `kurulum_hash`.
- **Tam takım, asıl çalışma ağacında** (`tam_takim_k259.txt`; 23:19:23–23:36:40, çıkış 0): **1342 passed**. Bu sayı 1336 test ile 6 yeni testtir.

**§3.5'in öngörüsü tuttu:** varsayılan 0 dB'de simülatör birebir eskisi. **Yeni regresyon tabanı `k259` (89 vaka).**

## 2 · Kalibrasyon

### 2.1 · Alan ✓

`kosu_kalibrasyon_alan.sh`, dondurulmuş kopyadan (2 Aralık 23:37 – 3 Aralık 00:03). Ölçü K-188'inki: statik kol, 30 tohum (1000–1029), kâhinin kullanılabilir bağ grafiği. Bir alan, 30 tohumun hiçbirinde kopuk çift yoksa geçer. Kural (§2): kendisi ve daha küçük bütün adaylar geçen en büyük alan. Aracın "SECILEN" satırı son geçen alanı basar; seçim tablodan bu kuralla okundu.

| ayar | ızgara | geçen | kalan | **seçilen** | derece | ≥ 3 atlama | öngörü (§7) |
|---|---|---|---|---|---|---|---|
| N20 | 20–32 km (1 km) | 20–25 | 26–32 | **25 km** | 7,03 | %14,1 | 24–28 ✓ |
| N60 | 32–46 km (1 km) | 32–42, 44 | 43, 45, 46 | **42 km** | 9,90 | %43,7 | 36–42 ✓ |
| K6 | 10–23 km (1 km) | 10–17 | 18–23 | **17 km** | 9,20 | %29,5 | 14–19 ✓ |
| K12 | 2–14 km (0,5 km) | 2–8,5 | 9–14 | **8,5 km** | 9,19 | %29,6 | 6–10 ✓ |

- N60'ta 44 km geçti ama 43 km kaldı (kopukluk %0,1). Kural, daha küçük bütün adayların geçmesini istediği için seçim 42 km (aracın satırı 44 km diyor).
- Bu alanlar koşularda `alan_en_m` ve `alan_boy_m`'dir. Görev grubunun yarıçapı da kuralı sağlayacak biçimde verilir (`2r < alan`; alan aracının kuralı: en çok 16 km, en çok alanın 0,45 katı). Düzen uçuşu bu değeri okumaz (`sim2/dunya/mobilite.py::mobilite_kur`, yalnız görev kolu); sonucu etkilemez.

### 2.2 · Güç ✓

`kosu_kalibrasyon_guc.sh`, dondurulmuş kopyadan (3 Aralık 00:04:53–00:15:37). Ölçü `karistirici_gucu.py aile_tarama`: derin sızma, statik kol, sürekli sınıf, 30 tohum × 9 an.

- **Hedef (§10.5):** referans (40 İHA, 33 km, 0 dB) 40 dBm'de bugünkü kodla **ρ = 0,173**, Faz 4'teki ölçümle aynı (`guc_ref.txt`). Hedef 0,173, geçerlilik bandı 0,143–0,203 (§6).
- **Seçilen güçler** (hedefe en yakın ρ):

| ayar | alan | ızgara | **güç** | ρ | \|ρ − 0,173\| | büyük bölünme | öngörü (§7) |
|---|---|---|---|---|---|---|---|
| referans | 33 km | 40 | **40 dBm** | 0,173 | 0 | 1/30 | — |
| N20 | 25 km | 34–44 | **38 dBm** | 0,172 | 0,001 | 7/30 | 37–43 ✓ |
| N60 | 42 km | 36–48 | **42 dBm** | 0,170 | 0,003 | 0/30 | 37–43 ✓ |
| K6 | 17 km | 28–42 | **39 dBm** | 0,167 | 0,006 | 3/30 | 30–42 ✓ |
| K12 | 8,5 km | 24–42 | **37 dBm** | 0,176 | 0,003 | 2/30 | 30–42 ✓ |

- **K0 (§6):**
  - seçilen alanların hepsinde 30 tohumun hiçbirinde kopuk çift yok (§2.1);
  - seçilen güçlerin hepsinde ρ hedefin ±0,03'ü içinde.

  Dört ayar da geçerli.
- §7'nin gerekçesi tuttu: küçük alanlarda aynı ρ için güç düşüyor (K6 −1 dB, K12 −3 dB). Bunun en olası sebebi yer–hava açılarının dikleşmesidir; ölçülmedi.

Koşu etiketleri `kosu_kosular.sh`'te. Güç taban güçtür (§10.4). Görev grubunun yarıçapı alanın 0,45 katı; düzen uçuşu bu değeri okumaz.

## 3 · Koşular

### 3.0 · Duman ✓

`kosu_kosular.sh duman`, dondurulmuş kopyadan (3 Aralık 00:19:19–00:44:41, çıkış 0; `duman.txt`, `kayit_duman.json`). On kolun hepsi kısa pencerede, tek tohumla (1200). Amacı yalnız ayarların kurulduğunu ve satırların geçerli olduğunu görmektir; karar girdisi değildir, teslim oranları okunmadı.

- On kolun onu da geçerli; çıktıda hata yok.
- Üretilen paket sayısı düğüm sayısıyla orantılı: 20 İHA'da 800, 40 İHA'da 1600, 60 İHA'da 2399. Her ayarda iki kolun sayısı aynı (ortak rastgele sayılar).
- Kısa pencerede karıştırıcının açılma anı (5 s) ölçüm penceresinin ([10; 40) s) dışında kaldığı için açılış evresi çizelgesi tanımsız. Kısa pencerenin bilinen özelliğidir.
- Kol başına süre, referansa oranla: N20 ~0,15, N60 ~1,7, K6 ve K12 ~0,8. §8'in tahmini (N20 yarı, N60 iki kat, K6 ve K12 referans kadar) bunlardan biraz uzun; koşuların toplamı ~14–17 sa.

### 3.1 · Parti 1 ✓ (referans ve N20)

`kosu_kosular.sh parti1`, dondurulmuş kopyadan (3 Aralık 07:38:39–11:19:31; çıkış 0; `anatomi_*.txt`, `kayit_*.json`). Okuma, bütün partiler bitince §3'te yapılır; burada yalnız geçerlik denetlendi.

| adım | süre | geçerli | tohum | üretilen paket |
|---|---|---|---|---|
| ref_babel | 1 sa 41 dk | ✓ | 8/8 (1200–1207) | 102 395 |
| ref_tam | 1 sa 35 dk | ✓ | 8/8 | 102 395 |
| N20_babel | 12 dk | ✓ | 8/8 | 51 195 |
| N20_tam | 12 dk | ✓ | 8/8 | 51 195 |

- Çıktılarda hata yok. Her ayarda iki kolun ürettiği paket sayısı aynı (ortak rastgele sayılar).
- Parti 3 sa 41 dk sürdü (tahmin ~4,7 sa). Parti 2 (N60) 11:19'da hemen başladı; yürütücünün 3 Aralık seçimi: "temizse sıradakini başlat".

### 3.2 · Parti 2 ✓ (N60)

`kosu_kosular.sh parti2` (3 Aralık 11:19:53–21:11:35; çıkış 0).

| adım | süre | geçerli | tohum | üretilen paket |
|---|---|---|---|---|
| N60_babel | 5 sa 17 dk | ✓ | 8/8 (1200–1207) | 153 592 |
| N60_tam | 4 sa 35 dk | ✓ | 8/8 | 153 592 |

- Çıktılarda hata yok; iki kolun ürettiği paket sayısı aynı.
- Parti 9 sa 52 dk sürdü. Bu, tahminin (~6,2 sa) ve dumandan çıkan oranın (~5,6 sa) üstündedir: 60 İHA'lık ağ tam uzunlukta dumandakinden daha yavaş koştu.
- **Ara:** oturum 3 Aralık akşamı kesildiği için parti 3 dört gün sonra başladı (7 Aralık 22:32). Arada kopyaya dokunulmadı. 7 Aralık'ta kopya yeniden özetlendi: kod dosyalarının 186'sı da `2d19a47`'yle birebir. Tek fazla dosya, kopyanın içinde §1'in regresyonunun ürettiği çıktıdır (`ciktilar2/regresyon/k259.jsonl`).

### 3.3 · Parti 3 ✓ (K6, K12)

**Durdurma (7 Aralık).**

- 7 Aralık 22:32:14'te başladı ve 22:42'de yürütücünün kararıyla durduruldu. Parti, devir oturumunda baştan koşulacaktı.
- Kesildiğinde K6_babel'in sekiz tohumu da sürüyordu. Hiçbiri bitmemişti; ara kayıt yok.
- Kalan süreçler kapatıldı; makinede koşan iş kalmadı.
- Kesilen koşunun çıktısında yalnız başlık satırı vardı. Bu çıktı `anatomi_K6_babel_kesilen_0712.txt` adıyla saklandı.
- `zaman.txt`'teki "K6_babel bitti … cikis 127" satırı bu kesintiyi gösterir. Betik yalnız "cikis 0" satırını tamam sayar; adım bu yüzden yeniden koşuldu.

**Yeniden koşu** (`kosu_kosular.sh parti3`, 7 Aralık 23:15:52 – 8 Aralık 05:25:31; çıkış 0). Başlamadan önce kopya yeniden özetlendi: kod dosyalarının 186'sı da `2d19a47`'yle birebir; tek fazla dosya §1'in regresyon çıktısı. Makinede başka iş yoktu.

| adım | süre | geçerli | tohum | üretilen paket |
|---|---|---|---|---|
| K6_babel | 1 sa 49 dk | ✓ | 8/8 (1200–1207) | 102 395 |
| K6_tam | 1 sa 29 dk | ✓ | 8/8 | 102 395 |
| K12_babel | 1 sa 32 dk | ✓ | 8/8 | 102 395 |
| K12_tam | 1 sa 19 dk | ✓ | 8/8 | 102 395 |

- Çıktılarda hata yok. Her ayarda iki kolun ürettiği paket sayısı aynı (ortak rastgele sayılar).
- Parti 6 sa 10 dk sürdü (tahmin ~5–7 sa). On adımın toplamı 19 sa 42 dk; beklenti §8'in tahmini ~17 sa idi.
- Ayarların uygulandığı kayıtlardan görülüyor. Kod kimliği (`arac_hash`) on adımın hepsinde kopyanınki. Tedavi özeti K6'da ve K12'de referanstan ve birbirinden farklı. Kurulum özeti her kayıtta tek.
- **Kuraldan sonra görülen (okumadan önce):** §6'nın "satırdaki `pdr_acik_telemetri` ham listeden tam eşitlikle yeniden üretilir" şartı koşu koşu denetlenemiyor, çünkü kayıp anatomisi aracı satırın telemetri değerini kaydetmiyor. Denetlenebilen eşitlik ise bütün trafiğin açık dönem oranıdır: aracın kendi denetimi satırla ham listeyi bu oran için her koşuda karşılaştırır. Bitmiş altı adımın her birinde 8/8 "birebir" çıktı, "uyuşmuyor" hiç yok. Telemetri için iki gerçeklemenin eşitliği KR-2'nin regresyonunda 89/89 gösterilmişti. Okuma, ham listenin telemetri sayımıyla yapılır (`ikincil.cizelge["15/15"]["acik_telemetri"]`). Parti 3'ün dört adımında da 8/8 "birebir" çıktı.

### 3.4 · Okuma (beklenti §5) ✓

`oku.py`, 8 Aralık; çıktısı `okuma.txt`, çıkış 0. Ölçü `PDR_açık` (telemetri), ham listenin sayımından (§3.3'ün notu). Geçerlik (beklenti §6): bütün koşular geçerli, tam uzunlukta ve yön ayrımlı; iki kolda aynı tohumlar ve aynı üretilen paket sayısı; kalibrasyonlar tutarlı (§2).

| ayar | Babel | DESPARETE | eşli fark | %95 GA (8 tohum, t) | artı | okuma |
|---|---|---|---|---|---|---|
| referans | 0,670 | 0,677 | +0,007 | −0,015 … +0,029 | 3/8 | **kayboldu** |
| N20 | 0,734 | 0,775 | +0,041 | +0,008 … +0,075 | 7/8 | **sürdü** |
| N60 | 0,590 | 0,643 | +0,053 | +0,024 … +0,082 | 8/8 | **sürdü** |
| K6 | 0,607 | 0,687 | +0,080 | +0,017 … +0,143 | 7/8 | **sürdü** |
| K12 | 0,502 | 0,609 | +0,107 | +0,039 … +0,175 | 8/8 | **sürdü** |

Tohum tohum farklar `okuma.txt`'tedir.

**Okuma:** DESPARETE'nin Babel'e farkı 20 ve 60 İHA'da ve 6 ile 12 dB'lik ek kayıpta sürdü. Referans ayarda, aynı yeni tohumlarla, kayboldu. Okuma betimleyicidir; "üstün" hükmü yalnız ana deneyindir (beklenti §5).

### 3.5 · Öngörüler (beklenti §7; karar girdisi değil)

- Alan ve güç öngörülerinin hepsi tuttu (§2).
- Fark:

| ayar | öngörü | ölçülen | |
|---|---|---|---|
| referans | +0,03 … +0,10 | +0,007 | bandın altında |
| N20 | 0,00 … +0,08 | +0,041 | tuttu |
| N60 | +0,03 … +0,12 | +0,053 | tuttu |
| K6 | +0,02 … +0,10 | +0,080 | tuttu |
| K12 | −0,02 … +0,10 | +0,107 | bandın üstünde |

- "En olası okuma" tutmadı: fark referansta sürmedi; N20'de ve K12'de belirsiz kalmadı, sürdü.

## 4 · Kuraldan sonra görülenler (karar girdisi değil)

1. **Referansın doğrulama satırı** (`alan_ref.txt`): aynı ölçüt bugünkü kodla 30–36 km'nin hepsini geçiriyor. 33 km'de derece 9,53, ≥ 3 atlama %27,3 (K-188'de 9,67 ve %26,9).
   - K-188 (27 Eylül) 30, 33, 35, 37, 40 ve 45 km'lik bir ızgarayla, o günkü kodla ölçülmüştü. 35 ve 37 km kopmuş, 40 km geçmişti; "sağlam sınır" 33 km seçilmişti.
   - Bugün sınır en az 36 km'dir; ızgara orada bitti. Kodun 27 Eylül'den sonraki değişiklikleri bağların başarısını sınırda biraz değiştirmiş olabilir. Kopukluk zaten nadir bir olaydır; K-188 bunu kendisi yazmıştı ("örnekleme şansı").
   - Referans karar gereği 33 km'de kalır (K-188, `v2/14` §3). Ayarlar önceden yazılı kuralla seçildi, kural değiştirilmedi.
   - **Karşılaştırılabilirlik:** bağ uzunluğu ayarlarında seçilen alanlar, referansın bağ oranıyla küçültülmüş hâline çok yakın: 17 km ≈ 33/2, 8,5 km ≈ 33/4. Derece 9,2 (referansta 9,53) ve ≥ 3 atlama payı %29,5 (referansta %27,3). Düğüm sayısı ayarlarında yoğunluk 20/25² = 0,032 ve 60/42² = 0,034 İHA/km²; referansta 40/33² = 0,037.
   - Ayarlar, bugünkü kodla bağlılık sınırındadır. Referans ise sınırın biraz içindedir (en az 36 km'lik sınıra göre alanı ≤ %84). Bu fark raporda duyarlılık analizinin sınırı olarak yazılır.
2. **Karıştırma altında büyük bölünme** (güç tablosunun "BUYUK" sütunu: ikinci bileşen ≥ N/10): seçilen güçte N20'de 7/30 tohum, referansta 1/30, N60'ta 0/30, K6'da 3/30, K12'de 2/30.
   - Yirmi İHA'lık sürü aynı ρ'da daha sık parçalanıyor. Seyrek ağda karıştırılan bir bağın yerini tutacak yol azdır.
   - Bölünen bir ağda hiçbir yönlendirme kopuk parçaya teslim edemez. Bu, N20'de iki protokolün farkını küçültebilir; §7 bu ayarın farkını 0,00 … +0,08 diye geniş vermişti.
   - Okuma kuralı değişmez.
3. Referansın 40 dBm satırında en kötü anın en büyük bileşeni 0,525 (Faz 4'te 0,825); ρ ve büyük bölünme (1/30) aynı. Tek bir tohumun tek bir anına aittir.

Okumadan sonra (8 Aralık):

4. **Bütün trafikle de aynı.** Bütün trafiğin açık dönem oranıyla eşli fark: referans +0,0065 (3/8), N20 +0,043, N60 +0,052, K6 +0,079, K12 +0,106. Referanstaki küçük fark, ölçünün telemetriye daraltılmasından (K-257) gelmiyor. Bu oran 80 koşunun hepsinde satırla ham liste arasında tam eşit.
5. **Geliştirme tohumlarıyla karşılaştırma.** Büyük geliştirme ölçümünde (`../faz5_3_buyuk_olcum_2026-11-28/sonuc.md`; aynı hücre, tohum 1003–1010, bütün trafik) fark +0,067 idi (tohumlar arası sapma 0,050; 8/8 artı). Burada, yeni tohumlarla ve aynı ölçüyle +0,0065 (sapma 0,026; 3/8).
   - Bütün trafikle Babel'in düzeyi iki tohum kümesinde yakın (0,663 ↔ 0,667); DESPARETE'ninki düştü (0,731 ↔ 0,674).
   - İki ortalamanın farkı ~0,06. İki kümenin sapmalarından hesaplanan standart hatası ~0,02; fark bunun yaklaşık üç katı. Tohum dalgalanmasıyla açıklanması olası değil.
   - Kod davranışta aynı. Protokol dosyaları büyük ölçümün kopyasından (`a5094fc`) bu yana değişmedi. Simülatördeki değişiklikler ölçüm katmanında ya da varsayılanı sıfır olan ek kayıp ayarında; regresyonlar (`k255` ↔ `k257` ↔ `k259`) birebir.
   - DESPARETE geliştirme tohumlarında tasarlandı; bu ölçümün tohumları bu yüzden yeni seçilmişti (K-259, "ev sahibi avantajı"). Fark bununla tutarlı; sebebi ölçülmedi.
6. **Desen.** Dört ayarın hepsinde fark referanstakinden büyük. §4.1'e göre ayarlar bugünkü kodla bağlılık sınırında, referans ise sınırın biraz içinde. Farkın bu konumla ilişkili olup olmadığı ölçülmedi.

## 5 · Bundan çıkan

- **Okuma:** fark dört ayarda sürdü (20 ve 60 İHA; 6 ve 12 dB ek kayıp); referans ayarda yeni tohumlarla kayboldu. Hüküm yalnız ana deneyindir.
- **Ana deney için:** birincil hücre ön-kayıtta sabittir (`v2/06` §0.3); bu okuma onu değiştirmez. Referansta yeni tohumlardaki eşli farkın sapması (0,026) ve geliştirme tohumlarıyla aradaki fark (§4.5), Faz 6'nın güç analizinin ve tasarım hedefinin yeniden değerlendirilmesinin (`v2/06` §0.4.3–0.4.4) girdisidir.
- **Rapor:** sonuç Bulgular'ın duyarlılık tablosuna (Tablo 7) girer. Referansın bağlılık sınırına göre konumu (§4.1) Sonuç ve Tartışma'da sınır olarak anılır (`rapor/00-PLAN.md` §9).
