# Faz 6 · karar eşiğinin gürültüsü (δ) — beklenti

> 8 Aralık 2026 · karar K-261 · **koşudan önce yazıldı**; commit'le girer, koşular ondan sonra yapılır. Okuma betiği (`oku.py`) de koşudan önce yazıldı ve sahte kayıtlarla sınandı. Sonuç ayrı `sonuc.md`'ye yazılır, bu dosyaya dokunulmaz. Kuraldan sonra görülenler orada ayrı bölümdedir ve karar girdisi değildir.

## 1 · Soru

Ön-kaydın karar eşiği (`v2/06` §0.4.2) ve güç yöntemi (§0.4.3) referans dünyada, ana deneyin ölçüsüyle ve penceresiyle ölçülür:

- **δ** = 2 · SD_ref / √40. SD_ref, AODV, OLSRv2 ve Babel çiftlerinin birincil hücredeki eşli farklarından en gürültülüsünün tohumlar arası sapmasıdır; tohumlar 1100–1119.
- **Fark-içinde-farkın eşiği** δ_DiD = √2 · δ (K-261).
- **Güç:** MDE₈₀ (yüzde 80 olasılıkla yakalanan en küçük fark), δ'daki ve 0,05'teki güç; tohum kuralı.

DESPARETE'nin hiçbir koşusu δ'ya girmez; güçte yalnız farklarının yayılımı kullanılır (§0.4.3 (1)).

Bu ölçüm mühürden önceki üç kararın girdisidir: tasarım hedefinin yeniden değerlendirilmesi, tohum sayısı ve "üstün"ün sayısal koşulu (`v2/06` §0.4.4, §9).

## 2 · Koşular

- AODV, OLSRv2 ve Babel (donmuş sürümler: AODV-k, OLSRv2-b, Babel-a); birincil hücre; tam uzunluk (350 s; ölçüm penceresi 50–320 s); tohum **1100–1119**.
- Araç `kalibrasyon/kayip_anatomisi.py`, K-259'un dondurulmuş kopyasından (`../faz6_duyarlilik_2026-12-02/kopya`, `2d19a47`). Koşudan önce kopyanın özeti yeniden alınır; kod dosyaları HEAD'le birebir olmalıdır.
- Üç parti: **p1** 1100–1106 · **p2** 1107–1113 · **p3** 1114–1119. Her parti tek çağrıdır; üç protokolün işleri tek havuzda karışır (8 işçi), en uzun süren AODV önce sıraya girer.
- Betik `kosu.sh`; saatler `zaman.txt`'e yazılır.

## 3 · Ölçü

`PDR_açık` (telemetri, K-257): karıştırıcının açık dönemlerinde doğan telemetrinin teslim oranı, ham listenin sayımından (`ikincil.cizelge["15/15"]["acik_telemetri"]`). Analiz birimi tohumdur.

## 4 · Okuma kuralı (ölçmeden önce)

Okuma `oku.py` ile yapılır. Ön-kaydın formülleri `analiz/istatistik.py`'nin test edilmiş işlevleriyle uygulanır (`delta_esigi`, `guc_egrisi`, `mde80`).

1. δ = 2 · max SD(d_XY) / √40.
2. δ_DiD = √2 · δ.
3. Güç (§0.4.3): her Δ için B = 2 000 örneklem, n = 40, çift yönlü Wilcoxon, ret p < 0,05/3; örneklem tohumu 20261208; ızgara Δ = 0,000 … 0,080 (0,005 adımla) ile δ ve 0,05.
   - **Havuz A (ön-kaydın kuralı):** üç taban çiftinin kendi ortalamalarından arındırılmış farkları (60) ve DESPARETE − Babel'in 2000–2039 dışındaki tohumlardaki farklarının yayılımı: büyük geliştirme ölçümü (1003–1010; o günün ölçüsü bütün trafik) ve K-259'un referansı (1200–1207; telemetri). Her küme kendi ortalamasından arındırılır; ortalama farklar hiçbir yerde kullanılmaz.
   - **Havuz B (duyarlılık):** yalnız üç taban çifti.
   - **Tohum kuralı** (§0.4.3 (4)): havuz A'da MDE₈₀ > 0,05 ise n' = ⌈40 · (MDE₈₀ / 0,05)²⌉ yazılır ve güç n' ile yeniden hesaplanır. Tohum sayısının kararı mühürdedir.
4. Raporlanan: protokollerin düzeyleri; her çiftin ortalama farkı ve sapması; SD_ref ve çifti; δ; δ_DiD; iki havuzun güç eğrisi, MDE₈₀'i, δ'daki ve 0,05'teki gücü.

Okuma hüküm vermez; δ ve güç, mühürdeki kararların girdisidir.

## 5 · Geçerlilik (K0)

- Her protokolde 1100–1119'un 20'si vardır; hepsi geçerli, tam uzunlukta ve yön ayrımlıdır.
- Her tohumda üç protokolün ürettiği paket sayısı aynıdır (ortak rastgele sayılar).
- Kod kimliği (`arac_hash`) ve kurulum özeti K-259'un referans koşularınınkiyle aynıdır.

Bir koşu bu şartları sağlamazsa okuma yapılmaz (`oku.py` çıkış 1); sebep aranır ve yazılır.

## 6 · Öngörüler (koşudan önce; karar girdisi değil)

Dayanak: geliştirme tohumlarındaki taban protokol kayıtları (1003–1010, bütün trafik; `v2/06` §2): çiftlerin sapması 0,052–0,078, δ ≈ 0,025. Ön tahminde MDE₈₀ 0,035 (`rapor/hesaplar/guc_on_tahmin.txt`).

- Düzeyler: AODV 0,35–0,45 · OLSRv2 0,45–0,55 · Babel 0,62–0,70.
- SD_ref 0,06–0,10, büyük olasılıkla AODV–Babel çiftinde; δ 0,019–0,032.
- δ_DiD 0,027–0,045.
- MDE₈₀ (havuz A) 0,03–0,045; tohum kuralı büyük olasılıkla tetiklenmez. Havuz B'nin MDE₈₀'i A'nınkinden büyük olur, çünkü taban çiftleri DESPARETE − Babel farkından daha gürültülü.

## 7 · Süre ve düzen

- p1 ve p2 ~6–7 sa, p3 ~5,5–6,5 sa; toplam ~18–20 sa. Her parti 8 saatin altında.
- Rician ölçümü bitince başlar; aynı anda iki ağır iş koşulmaz. Partiler sırayla koşar; yürütücü başındayken parti aralarında onayı alınır.
- Makine uyanık tutulur.

## 8 · Kapsam dışı

- Karıştırıcısız ikiz koşulmaz (K-261: δ_DiD = √2 · δ).
- Kâhin ve DESPARETE koşulmaz.
- Çözünürlüğün ve DUYARSIZ hükümlerinin ana deneyin penceresinde yeniden okunması ayrı bir kararladır; bu ölçümün çıktısı onun girdisi olabilir.
- Pencere üçlüsü, uzun bağlarda zaman dilimi, kâhinin yakınsaması ve ortam duyarlılığı ayrı ölçümlerdir.
- Ana deneyin tohumlarına (2000–2039) dokunulmaz.
