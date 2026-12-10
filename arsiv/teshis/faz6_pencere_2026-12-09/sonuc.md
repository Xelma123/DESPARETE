# Faz 6 · pencere üçlüsü (K-263) — sonuç

> 10 Aralık 2026 · ölçüt `beklenti.md` (koşudan önce, `09a65aa`) · koşu 9 Aralık 22:02:51 – 10 Aralık 16:18:44, K-259'un dondurulmuş kopyasından (`2d19a47`) · çıktılar `anatomi_P_*.txt`, `kayit_P_*.json(l)`, `zaman.txt` · okuma `okuma.txt`. Beklentiye dokunulmadı. Okumadan sonra görülenler §4'tedir: uzun koşularda ağ 512. saniyeden sonra bir simülatör kusuru yüzünden duruyor; bu yüzden §3'ün hükmü kullanılmaz (§5).

## 1 · Koşular ✓

`kosu.sh hepsi`; betiğin iki adımı da çıkış 0.

| adım | süre | geçerli | tohum | üretilen paket |
|---|---|---|---|---|
| P_babel | 9 sa 18 dk | ✓ | 8/8 (1200–1207) | 198 392 |
| P_tam | 8 sa 57 dk | ✓ | 8/8 | 198 392 |

- Çıktılarda hata yok. Aracın kendi denetimi (açık dönem oranı, satır ↔ ham liste) her koşuda "birebir".
- Toplam 18 sa 16 dk; beklentinin tahmini ~6 sa idi. Koşu başına duvar saati 8,1–8,7 sa; standart pencerede 1,1–1,3 sa. Sebebi §4'tedir.

## 2 · Geçerlik (beklenti §5) ✓

`oku.py`'nin denetimi geçti: iki uzun pencere kolunda 1200–1207'nin 8'i, hepsi geçerli ve yön ayrımlı; pencereler [100, 620) ve [50, 320); iki kolun ürettiği paket sayısı tohum başına aynı; kod kimliği (`arac_hash`) K-259'unkiyle aynı.

## 3 · Okuma (beklenti §4)

`oku.py`, çıkış 0 (`okuma.txt`). Ölçü `PDR_açık` (telemetri), ham listenin sayımından.

| pencere | Babel | DESPARETE | fark |
|---|---|---|---|
| standart (K-259) | 0,670 | 0,677 | +0,0070 |
| uzun | 0,476 | 0,510 | +0,0338 |

- Tohum tohum D = (DESPARETE − Babel)uzun − (DESPARETE − Babel)standart: 1200 −0,015 · 1201 +0,112 · 1202 −0,027 · 1203 +0,036 · 1204 +0,008 · 1205 +0,011 · 1206 +0,040 · 1207 +0,051.
- Ortalama D +0,0268 · SD 0,0436 · band (2 · SD / √8) 0,0308 · %95 GA [−0,0096; +0,0632] · işaret testi 6/8 artı, iki yönlü p = 0,289 · δ 0,0326.
- Betiğin hükmü: **BAĞIMSIZ** (|ort D| < δ ve ≤ band).
- Betimleyici, protokol başına değişim (uzun − standart): Babel −0,194, DESPARETE −0,167.

Bu hüküm §4'te görülen kusur yüzünden kullanılmaz (§5).

## 4 · Okumadan sonra görülenler

### 4.1 · Belirti: uzun koşuların hepsinde ağ sonunda durmuş

Okumadan sonra iki protokolün düzeyinin uzun pencerede ~0,17–0,19 düşmesine bakıldı. Beklenti "biraz düşebilir" diyordu. Kayıtlardan (`durma_teshisi.py kayitlar`, `durma_teshisi.txt`):

| | koşu sonunda kuyruktaki paket | pencerede kuyruk taşması | duvar saati |
|---|---|---|---|
| standart · Babel | 0 (8/8) | 0 … 588 | 1,32 sa |
| standart · DESPARETE | 0 (8/8) | 0 … 128 | 1,12 sa |
| uzun · Babel | **2 000 (8/8)** | 2 313 … 3 520 | 8,70 sa |
| uzun · DESPARETE | **2 000 (8/8)** | 2 307 … 2 714 | 8,07 sa |

- 2 000 = 40 düğüm × 50 paketlik kuyruk: uzun koşuların on altısında da koşu bittiğinde bütün kuyruklar dolu. K-259'un on kolunun ve K-260'ın dört kolunun 112 koşusunda (350 s) bu sayı 0.
- Taşma, on altı koşunun on birinde 2 307–2 332 arasında; protokolden ve tohumdan neredeyse bağımsız. Bir yönlendirme etkisi tohuma göre değişirdi.
- **Hesap (ölçülmedi):** trafik saniyede 40 pakettir. Kuyruklar ~562. saniyede dolmuşsa, ondan sonra doğan her paket taşar. [562, 620) aralığında açık dönemde 1 200, sessiz dönemde 1 112 paket doğar. Kayıttaki taşmalar tohum başına açıkta ~1 200, sessizde ~1 110. 2 000 paketin kuyruklarda birikmesi 50 s sürdüğüne göre ağ **~512. saniyede** durmuş.
- Duvar saatindeki fazlalık da buradan gelir (§4.3): durduktan sonra her düğüm her slotta bir olay işler.

### 4.2 · Sebep: geri çekilmenin slot sayımında kayan nokta toleransı

`sim2/kosum/dugum.py::bekleyen_slotlari_dus`, geri çekilmede geçen slot sayısını `floor(boş süre / slot + 1e-9)` ile hesaplar. Kesintisiz bir bekleyiş `t0 + n · slot` anında biter. Bu toplam, kayan noktada t0'ın çözünürlüğüne yuvarlanır. Saat büyüdükçe çözünürlük kabalaşır, `1e-9` slotluk (20 fs) pay da yetmez olur:

- **t < 256 s:** yuvarlama hatası payın altında kalır; sayım hep doğrudur.
- **256 ≤ t < 512 s:** bazı bekleyişlerde bir slot eksik sayılır. Düğüm fazladan bir slot (20 µs) bekler, sonra gönderir.
- **t ≥ 512 s:** tek slotluk bekleyişte geçen süre her seferinde 0 slot sayılır ve yeniden bir slot zamanlanır. Düğüm hiç gönderemez; kuyruğu dolar.

Bu bir yazılım kusurudur, modelleme seçimi değildir. Kod `2d19a47`'den beri değişmedi; K-259'dan önceki kodda da aynıdır.

### 4.3 · Yineleme (`durma_teshisi.py`, çıktısı `durma_teshisi.txt`)

- **Hesap:** rastgele başlangıç anlarında ve n = 1…63 slotta, eksik sayılan bekleyiş payı [64, 256) s'de %0, [256, 512) s'de %11,1, [512, 1024) s'de %33,3. Tek slotluk bekleyiş [512, 1024) s'de hiç ilerlemiyor.
- **Küçük test dünyası** (14 düğüm, karıştırıcısız, sınav protokolü, 620 s):
  - Bugünkü kodla ağ 510–520. saniyeler arasında duruyor. Olay sayısı 10 s'de ~20 binden ~2 milyona çıkıyor. Koşu sonunda kuyruktaki 200 paket dört kaynağın dolu kuyruğudur; taşma 1 039. Slot sayımlarının eksik sayılan payı [256, 350) s'de %9,85, [350, 512) s'de %9,78, 512 s'den sonra %99,97.
  - Tolerans yalnız betiğin içinde 1e-6 slota çıkarılınca: durma yok, taşma 0, koşu sonunda kuyruk boş, olay sayısı 22,5 milyondan 1,2 milyona iniyor. 256 s'ye kadarki slot sayımları iki koşuda birebir aynı (6 768 ve 6 029).
- Kusur protokolden, karıştırıcıdan ve dünyadan bağımsızdır; zamana bağlıdır.

### 4.4 · Kapsamı

- **Uzun pencere:** [512, 620) ölçüm penceresinin ~%21'i; açık dönemde doğan paketlerin ~%24'ü bu aralıkta doğdu (hesap). Uzun pencerenin düzeyleri ve D bu durmayı taşır. Kayıt yalnız pencerenin toplamını tuttuğu için durmadan önceki kısım ayrılamaz.
- **Standart pencere (350 s):** durmaya ulaşmaz. Ana deneyin planı, δ (K-261), iki kapsam duyarlılığı (K-259), sönümlemenin duyarlılığı (K-260) ve Faz 5'in büyük ölçümü bu uzunlukta koşuldu. Bu koşularda 256–350 s arasında bekleyişlerin yaklaşık onda biri bir slot (20 µs) uzun sürdü. Bu aralık ölçüm penceresinin son 64 saniyesini (~%24) ve boşalmayı kapsar. Sapma MAC'tedir; bütün protokollerde aynı kuralla işler. Teslim oranına etkisi ölçülmedi.
- **Kısa pencereli ölçümler** (koşullu üç kayıt, 50 s'lik koşular; K-263'ün ilk eki) ve regresyonun kısa vakaları 256 s'ye ulaşmaz; etkilenmez.
- Beklentinin geçerlik şartları (§2) ve korunum denetimi bu kusuru göremezdi: kuyrukta bekleyen paket deftere doğru yazılır. Koşu sonundaki kuyruk doluluğuna bakan bir denetim yoktu.

## 5 · Bundan çıkan

- **Ölçüm sorusunu yanıtlayamaz.** Okuma betiği önceden yazılmış kuralla BAĞIMSIZ bastı. Ama uzun koşular ~512. saniyeden sonra simülatör kusuruyla durdu; uzun pencere, sorunun istediği "daha uzun bir koşu"yu ölçmedi. Hüküm kullanılmaz. Pencere üçlüsü köken defterinde SINANMAMIŞ kalır; `v2/06` §8 koşul 1 açıktır.
- Bu karar sonucun yönüne bakılarak verilmedi: hüküm projenin beklediği yöndeydi (BAĞIMSIZ). Kusur iki protokolde ve 16 koşunun hepsinde aynıdır.
- **Karar bekliyor:** kusurun ele alınışı (düzeltme ve etkisinin ölçümü ya da beyan) ve pencere sorusunun yeniden ölçümü.
- **Karar (10 Aralık, K-274):** kusur düzeltilir ve standart penceredeki etkisi ölçülür; pencere sorusu düzeltilmiş kodla, bu ölçümün okuma kuralıyla yeniden ölçülür (`../faz6_slot_duzeltme_2026-12-10/`).
