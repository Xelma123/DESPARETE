# Faz 5-3 · Aşama 4 · büyük geliştirme ölçümü — beklenti

> 28 Kasım 2026 · yeni tasarımın kodundan ve duman koşusundan önce yazıldı (`v2/18` Aşama 3 madde 3: tasarım donar, büyük ölçümün beklentisi tasarımla birlikte yazılır). Tasarım bu belgeyle aynı commit'te donar. Ölçülen sürüm: `v2/18-YENI-TASARIM.md` ve `v2/bilesen/`in donmuş hâli; kodu Aşama 4'te yazılır. Duman notu sonra, ayrı bir bölümde ve ayrı commit'le eklenir; sorular, karar kuralı ve öngörüler değişmez.

## Amaç

Yeni tasarımı bir kez ve bütün olarak ölçmek. Hüküm, `v2/18` §1.1'in 24 Kasım'da yazılmış ölçütlerine göre verilir:
- ölçüt tutarsa sürüm 5.7'ye gider (sürüm donar; U1, U3) ve oradan Faz 6'ya;
- tutmazsa ne yapılacağı aşağıda önceden yazılıdır.

Bu bir geliştirme ölçümüdür: tohumlar 1003–1010. Asıl hüküm ana deneyde verilir: 40 tohum (2000–2039), `06`'nın kuralları (Holm, δ).

## Sorular

- **S1 · Ana hedef:** birincil hücrede `PDR_açık`'ta tam sürüm Babel'den en az +0,05 önde mi?
- **S2 · Karıştırmaya özgü kazanç:** Babel'e fark birincilde ikizdekinden büyük mü (fark-içinde-fark)?
- **S3 · Mekanizma kapısı:** karıştırma katmanı kapatılınca birincilde `PDR_açık` en az 0,02 düşüyor mu?
- **S4 · Koruma ölçütleri:** yedisi de korunuyor mu (`v2/18` §1.1 madde 3)?
- **S5 · Katmanın parçaları** (betimleyici): alıcının biti, göndericinin kanıtı ve hariç aralık tek tek kapatılınca birincilde ve ikizde ne değişiyor? `06` §0.4.5'in "genel katkı beyanı" bunu ister: kapıdaki her mekanizmanın ablasyonu birincilde ve ikizde koşulur.
- **S6 · Tanılar** (betimleyici): her kâğıdın §13'ünde "ölçümde sayılacak tanı" diye yazılanlar. Örnekler:
  - açlık ve kökü;
  - tur artışı ve sebebi;
  - tur istekleri türüne göre;
  - S sınıfından ardıl;
  - ilanın ömrüyle düşen adaylar;
  - aynı düğüme dönüş ve TTL'den düşen paket;
  - bekletilen paketler;
  - kontrol payı, iletiler ve onaylar ayrı;
  - kopma beyanları.

## Düzen

**Hücreler** (referans dünya `referans_2026`, `formasyon` kolu, 40 İHA, yere toplama, ölçüm penceresi 50–320 s; komutlar teşhis (c)'nin ve B2 teşhisinin `kosu.sh`'larından):

| hücre | sınıf ve aile | komutun farkı |
|---|---|---|
| ikiz | `yok` (karıştırıcısız); açık dönem birincilin çizelgesinin hayaletidir | `--sinif yok --hayalet 10:20` |
| birincil | `surekli`, `derin_sizma`, 10 W, 15 s açık · 15 s sessiz | `--sinif surekli` |
| dayanıklılık | aynısı, 10 s açık · 20 s sessiz | kolda `@tehdit_acik_s=10+tehdit_sessiz_s=20` |
| cephe | `surekli`, `cephe_hatti`: doğu kenarında 3 sabit yer karıştırıcısı; 150 s'de açılır, sonuna kadar açık | `--sinif surekli --aile cephe_hatti` |

**Kollar:**

| kol | ne kapalı | hücreler | adım |
|---|---|---|---|
| tam | hiçbiri | ikiz · birincil · dayanıklılık · cephe | 4 |
| katman kapalı (kapı kolu) | `karistirma_katmani` (grup) | birincil · ikiz | 2 |
| bit kapalı | `alici_bildirimi` | birincil · ikiz | 2 |
| gönderici kapalı | `gonderici_kaniti` | birincil · ikiz | 2 |
| hariç aralık kapalı | `haric_aralik` | birincil · ikiz | 2 |
| Babel-a | — | dört hücre | 4 |
| kâhin | — | dört hücre | 4 |

Toplam 20 adım; her adım bir hücre ve bir kol, 8 tohum. Koşu sayısı 160.

**Kararlarım** (28 Kasım):
- **Yalnız en önemli parçalar ablasyonla ölçülür.** Bunlar ön-kaydın istediği ve hükmü veren kollar: katman ve üç alt bayrağı. Zaman kazanılır ve rapor her ölçümü taşıyamaz. Genel mekanizmalar bu ölçümde kapatılmaz: veri yok, düzgün geçiş, ilanın ömrü, süre dolmadan istek, tercih edilir istek, uyarlanır aralık, bekletme. Sonuç bir koruma ölçütünü bozarsa ya da hedef tutmazsa, şüpheli mekanizmanın ablasyonu sonuçtan sonra, hedefli olarak koşulur.
- **Yer karıştırıcılı ailede yalnız cephe hattı.** Koruma ölçütü "Babel'den kötü değil" der; bunun için bir hücre yeter. B2'nin girişim kuralının zayıf kaldığı yer de burasıdır (B2 §15).
- **Babel ve kâhin yeniden koşulur.** Analiz aracı yalnız aynı simülatör koduyla (`arac_hash`) koşulmuş satırları eşleştirir (`analiz/satir.py`, `analiz/hucre.py`). 18 Kasım'da simülatöre yalnız açıklama metni eklendi (`sim2/yapilandirma/kokenler.py`), ama özet değişti. Bu yüzden teşhis (c)'nin 15–16 Kasım koşuları bu ölçümün satırlarıyla eşleştirilemez. Babel ve kâhin, yeni sürümle aynı kuyrukta ve aynı kodla koşulur.
- **AODV-k ve OLSRv2-b koşulmaz.** `v2/18` §1.1'e göre Babel'i +0,05 geçen tasarım ikisini de geçer. Bugünkü yerleri teşhis (c)'dedir (yalnız betimleyici).

**Tohumlar:** 1003–1010, sekizi birlikte. Bu ölçümde seçim yapılmadığı için seçim ve doğrulama yarısı yok. Ana deney tohumları 2000–2039 kullanılmaz.

**Alet:** `kalibrasyon/kayip_anatomisi.py` (teşhis (c)'nin aleti). Ölçtükleri:
- `PDR_açık` ve sessiz dönem;
- gecikmenin p99'u;
- kontrol payı ve düşme sebepleri;
- yeni sürümün tanı sayaçları (`teshis_toplam`).

Kontrol payında iletilerle veri onayları ayrı tutulur (B6 teşhisinin `kontrol_bedeli.py` ayrımı). Ardıl grafiğinin döngüsüzlüğü uçtan uca sınamada denetlenir (B4 §13 madde 12); bu ölçümde aynı düğüme dönüş ve TTL'den düşen paket sayılır.

## Tanımlar

- **`PDR_açık`:** karıştırıcının açık dönemlerinde doğan paketlerin teslim oranı (`06` §3). İkizde birincilin hayalet çizelgesiyle, cephede 150–320 s.
- **Eşli fark:** aynı tohumda iki kolun farkı (ör. tam − Babel). Ortalaması sekiz tohumun ortalamasıdır; "yön" kaç tohumda artı olduğudur.
- **Fark-içinde-fark:** `DiD(s)` = [tam − Babel]birincil(s) − [tam − Babel]ikiz(s).
- **Kapı:** birincilde tam − katman kapalı.
- **"Kötü değil"** (`v2/18` §1.1): eşli fark eksi yönde ayrışmıyor. Ayrışma, ortalamanın ≤ −0,02 olması ve 8 tohumun en az 6'sında farkın eksi olmasıdır.
- **Gecikmenin p99'u, sessiz dönem, en kötü tohum:** teşhis (c)'nin tanımlarıyla (`arsiv/teshis/faz5_2_rakip_cizgisi_2026-11-15/sonuc_hesap.py`).
- **Kontrol payı:** kontrol kanal süresinin toplam gönderim süresine oranı; simülatörün tanımı, veri onayları dâhil.

## Karar kuralı (`sonuc_hesap.py`)

**K0 · Geçerlilik.**
- Her kolun 8 tohumu tam ve geçerli. Kollar arasında `arac_hash` ve `kurulum_hash` aynı, her tohumda `evren_hash` eşleşiyor, ölçüm penceresi 50–320 s.
- Aletin sayımı korunum defteriyle tutuyor (aletin kendi denetimleri).
- Simülatöre Aşama 4'te dokunulmadıysa, Babel'in tohum 1003'teki birincil satırı teşhis (c)'ninkiyle birebir olmalı (`PDR_açık`, sayaçlar; yalnız kod özetleri farklı).
- Dokunulduysa regresyon (`kalibrasyon/regresyon_satirlari.py`, taban `k249`) yalnız ilan edilen farkları göstermeli.
- K0 tutmazsa sebebi ölçülmeden hüküm verilmez.

**K1 · Ana hedef (S1):** birincilde ortalama (tam − Babel) ≥ 0,05 ve 8 tohumun en az 6'sında > 0.

**K2 · Fark-içinde-fark (S2):** ortalama `DiD` > 0 ve 8 tohumun en az 6'sında > 0.

**K3 · Mekanizma kapısı (S3):** birincilde ortalama (tam − katman kapalı) ≥ 0,02 ve 8 tohumun en az 6'sında > 0.

**K4 · Koruma ölçütleri (S4):** yedisi de tutmalı.

| ölçüt | koşul |
|---|---|
| ikizde teslim | tam, Babel'den kötü değil; tam, katman kapalıdan da kötü değil (ikiz) |
| dayanıklılık | tam, Babel'den kötü değil. +0,05 burada da hedeftir; ayrıca raporlanır, K4'ün parçası değildir |
| en kötü tohum (birincil) | tamın en kötü tohumu ≥ Babel'in en kötü tohumu − 0,02 (teşhis (c)'de 0,485 − 0,02 = 0,465) |
| sessiz dönem (birincil) | tam, Babel'den kötü değil |
| gecikmenin p99'u (birincil) | tamınki Babel'inkinden büyük değil |
| kontrol payı (birincil) | tamınki Babel'inkinden küçük; %10'u aşarsa gerekçesi yazılır |
| yer karıştırıcılı aile (cephe) | tam, Babel'den kötü değil |

**K5 · Katmanın parçaları (S5), betimleyici:** her alt bayrak için birincilde ve ikizde eşli fark (tam − kol): ortalama, tohumlar arası sapma ve yön.

**K6 · Tanılar (S6), betimleyici.**

**Hüküm ve sonraki adım** (önceden yazılı; birden çok satır tutarsa yukarıdan aşağı):

| durum | hüküm | sonraki adım |
|---|---|---|
| K0 tutmuyor | ölçüm geçersiz | sebebi ölçülür, düzeltilir, ilgili adımlar yeniden koşulur |
| K4'ten biri bozuk | koruma bozuldu | önce tanının ve ablasyonun gösterdiği mekanizma düzeltilir; gerekirse o mekanizmanın hedefli ablasyonu |
| K1 tutmuyor | hedef tutmadı | ilk kaldıraç D, kurtarma (`v2/18` §2.5, 27 Kasım kararı); tanılar ve ablasyonlar kaybın nerede kaldığını gösterir |
| K1 tutuyor, K3 tutmuyor | fark var, karıştırmaya özgü mekanizmaya bağlanamadı (`06` §0.4.5) | ana deneyde "üstün" kapıyı şart koştuğu için önce katmanın kendi payı güçlendirilir; seçenekler o zaman yazılır |
| K1 ve K3 tutuyor, K2 tutmuyor | kazanç karıştırmaya özgü değil | "karıştırmayı çözer" iddiası kurulmaz; kazanç genel diye raporlanır; 5.7'ye geçilir |
| K1–K4 tutuyor | hedef tuttu | sürüm donar (5.7: U1, U3) → Faz 6 |

Sonraki her değişiklik "sonuçtan sonra" diye işaretlenir (`06` §10'un kuralı). Değişiklik kısa, önceden yazılı bir ölçümle sınanır (birincil ve ikiz, 8 tohum); büyük ölçüm baştan yinelenmez.

**Eşiklerin gerekçesi:** `v2/18` §1.1 (24 Kasım): +0,05 ön-kaydın kendi eşiği; 0,02 ve "8'in 6'sı" Faz 5'in geliştirme kuralı.

## Öngörüler (kodlamadan ve duman koşusundan önce)

Dayanaklar:
- Bugünkü kodun aynı ailedeki kolu (eğim0): ikiz 0,943, birincil 0,665, en kötü tohum 0,470, sessiz 0,911, p99 1,08 s (`v2/18` §2.4); kontrol payı %6,0 ve %5,9, protokolün iletileri %2,6–2,7 (B6 teşhisi, `kontrol_bedeli.txt`).
- B5 teşhisinin üst sınırları: J1 0,0485; katmanın kendi payı en çok 0,016.
- B4 ekinin üst sınırları: kural 10a alt ağaç dışlanınca en çok ~0,011, yeni koşulla bunun bir kısmı; kural 4a temiz kanalda kararların %2,1'inde.
- Kapının ölçülmüş payı ~0,02 (`v2/bilesen/01-BUTUNLUK.md` §10).

| # | öngörü | olasılık |
|---|---|---|
| 1 | birincilde tam 0,68–0,70; tam − Babel +0,02–0,04 | en olası |
| 2 | K1 (+0,05) tutmaz | ~%70 |
| 3 | ikizde tam 0,94–0,95; Babel'den +0,01–0,02; kötü değil | en olası |
| 4 | `DiD` +0,00–0,02; K2 belirsiz | ~%50 |
| 5 | kapı +0,01–0,03; K3 belirsiz | ~%45 |
| 6 | katman kapalıyken ikiz, tamdan kötü değil (yanlış alarm zararı yok) | ~%85 |
| 7 | dayanıklılıkta tam − Babel +0,01–0,04; kötü değil | en olası |
| 8 | en kötü tohum 0,47–0,50; koşul tutar | ~%70 |
| 9 | sessiz dönem Babel'den −0,01 ile +0,01 arasında; kötü değil | en olası |
| 10 | p99 1,0–1,2 s; Babel'den küçük | ~%85 |
| 11 | kontrol payı %6–7 (protokolün iletileri ~%3–3,5); Babel'den küçük | ~%95 |
| 12 | cephede tam, Babel'den kötü değil | ~%70 |
| 13 | alt bayraklar birincilde tek tek 0,00–0,02 düşürür; ikizde ±0,005 | en olası |
| 14 | açlık bölümü birincilde koşu başına 60–120 (eğim0 103); tur artışı 30–60 (eğim0 32,5) | en olası |
| 15 | aynı düğüme dönüş koşu başına < 5; TTL'den düşen paket ~0 | en olası |
| 16 | süre: DESPARETE adımı 1–1,5 sa, Babel 1,5–2 sa, kâhin ~1 sa; toplam 20–28 sa | en olası |

En olası hüküm "K1 tutmadı": hedefe ulaşmak garanti değil, dayanılan paylar üst sınırdır (`v2/18` §2.5'in bedeli). Bu durumda sonraki adım yukarıdaki tabloda yazılı.

## Aletin denetimi

- Kod (Aşama 4): her kâğıdın §13'ündeki birim testleri; uçtan uca sınamalar, ardıl grafiğinin döngüsüzlüğü dâhil (B4 §13 madde 12); mimari denetimi; tam test takımı ölçümden önce.
- Ölçüm dondurulmuş kopyadan yapılır: `arsiv/teshis/faz4_2026-09-26/dondur.py`. Kopyanın commit'le birebir olduğu `kopya_ozet.py` ile gösterilir.
- Duman koşusu: her kol bir tohumla kısa koşu (`--kisa`). Aletin bütün bölümleri dolmalı. Kaydedici ya da sarmalayıcı eklendiyse satır kaydedicisiz bir koşuyla karşılaştırılır.
- K0'ın birebirlik denetimi (Babel'in bir satırı ya da regresyon).

## Süre ve kayıt

- 20 adım; adım başına 8 tohum, 8 işçi. Tahmin öngörü 16'da. Dayanaklar: bugünkü çekirdeğin adımları 51–69 dk sürdü (döngü kuralları ölçümü); teşhis (c)'de Babel'in koşuları 1,05–2,02 sa, kâhininki 0,56–1,07 sa.
- Adımlar `kosu.sh`'ta sırayla koşar; biten adım atlanır, her adımın saati `zaman.txt`e yazılır. Her parti 8 saatin altında (3–4 parti). Makinenin uyanık kalması istenir; iki ağır iş birlikte koşulmaz.
- Kayıtlar `kayit_<kol>_<hücre>.json(l)`; hesap `sonuc_hesap.py`; sonuç ayrı `sonuc.md`. Ölçümden sonra push.

## Sınırlar

- Geliştirme ölçümü: 8 tohum. Asıl hüküm ana deneyde (40 tohum, Holm, δ; `06` §0.4).
- Genel mekanizmaların ablasyonu yok; tek tek katkıları bu ölçümde bilinmez.
- Yer karıştırıcılı ailede yalnız cephe hattı; hedef koruma ölçülmez.
- Tek dünya (`referans_2026`) ve tek trafik deseni (yere toplama).
- Kâhin tavan değildir (K-110, K-248): girişimi görmez, karıştırılan bağları bilir.

## Duman koşusundan sonra (ölçümden önce)

29 Kasım. Duman koşusu (`duman.sh`) büyük ölçümün 20 hücre × kol bileşimini tohum 1003 ve kısa pencereyle koştu: koşu 50 s, karıştırıcı 5 s'de açılır, ölçüm penceresi 10–40 s; dört çağrı, 8 işçi, düz koşuyla birlikte 38 dakika. Aleti commit'ten önce sınamak için çalışma ağacından koşuldu; büyük ölçüm dondurulmuş kopyadan koşulur. Çıktılar `duman/`: `anatomi_*.txt`, `kayit_*.json`, `zaman.txt`, `duz_kosu.txt`, `sonuc_hesap.txt`, `sure_tahmini.txt`.

- **Hatasız:** 20 koşu bitti; korunum geçerli, çelişki ve atfsız düşüş yok, ikincil sayım pencere PDR'siyle tutarlı. Çizelgeli koşularda ikincil sayım aletin evre sayımına eşit çıktı (eşit olmasaydı koşu hata verirdi).
- **Alet eki** (`kalibrasyon/kayip_anatomisi.py`, 29 Kasım): K0 kod özetlerini adıyla istiyor, aletin kaydı ise onları taşımıyordu (teşhis (c) yalnız dondurulmuş kopyaya dayanmıştı). Her koşunun kaydına satırın kod özetleri ve ölçüm penceresi eklendi; ek yalnız kayda yazar, aletin testleri geçti. Dumanda simülatör kodunun özeti 20 koşuda tek; kurulum özeti her hücrenin içinde tek, ikiz, birincil ve cephede aynı, dayanıklılıkta çizelgesi yüzünden ayrı; paket evreninin özeti tohum 1003'te dört hücrede tek.
- **Alet ve simülatör teşhis (c)'den beri aynı davranıyor:** Babel'in ve kâhinin kısa pencere PDR'si teşhis (c)'nin duman koşusuyla (15 Kasım, `../faz5_2_rakip_cizgisi_2026-11-15/duman_kisa.txt`) altıda altı birebir: ikizde 0,8631 · 0,8681, birincilde 0,6260 · 0,8230, dayanıklılıkta 0,7137 · 0,8147.
- **Aletin sarmalayıcıları yeni sürümü değiştirmiyor:** tam sürümün birincil kısa koşusu aletsiz, düz bir koşuyla yinelendi (`duz_kosu.py`). PDR, defter, gecikme, 129 simülatör sayacı, 104 tanı sayacı ve 7 kod özeti birebir.
- **Aletin bölümleri doldu** (`sonuc_hesap.txt` §9). Boş kalanlar beklenen boşlardır: v0.4.1'e ve OLSR'a özgü bölümler, atfsız düşüş, ikizde karıştırıcının alan bölümleri. Evre metrikleri ve satırın `pdr_acik`'ı kısa pencerede bütün kollarda tanımsızdır, çünkü karıştırıcı pencereden önce açılır (teşhis (c)'nin dumanında da öyleydi). Tam pencerede tanımlıdır: teşhis (c)'nin Babel 1003 birincil satırında `pdr_acik` aletin açık evre PDR'siyle aynıdır.
- **Yeni sürümün tanıları:** yedi tanı grubu kayıtta; S6'nın her tanısının sayacı var. 101 sayaçtan 6'sı 12 koşunun hepsinde sıfır kaldı: simülatörde olmayan iki olay (sayacın azalması, düğümün yeniden başlaması); normal yolda kapanmayan bekletme kayıtlarının temizliği; 30 s'yi aşan kapanmış kendi aralığı (50 s'lik koşuda olamaz); B4'te yok saymanın 5 s'de çözülmeden dolması ve "uygulanamaz" açlık kökü (kısa pencerede doğmadı).
- **Hesap:** `sonuc_hesap.py` duman kaydında baştan sona çalıştı. Tanımları ayrıca teşhis (c)'nin tam kayıtlarında sınandı ve `v2/18` §1.1'in sayılarını birebir verdi: birincilde Babel 0,663 · en kötü 0,485 · sessiz 0,916 · p99 1,31 s · kontrol payı %15,0; dayanıklılıkta 0,554; ikizde 0,930; birincilde kâhin − Babel +0,116.
- **Süre** (`sure_tahmini.py`): kısa koşular 276–584 s; yeni sürümün kolları aynı hücrede Babel'e yakın. Teşhis (c)'de Babel'in ve kâhinin tam koşularının süresiyle ölçeklenince adımlar 0,7–2,2 sa, toplam ~31 sa; öngörü 16'nın (20–28 sa) üstünde. Ölçüm bu yüzden 5 partiye bölündü, her biri tahminen 5,3–6,8 sa (`kosu.sh`). İlk adım Babel-birincil; K0'ın teşhis (c) ile birebirliği ilk iki saatte görülür.

Sorular, karar kuralı ve öngörüler değiştirilmedi. Duman tek tohum ve 30 saniyelik penceredir; sayıları ölçüm değildir, hiçbir karara girmez.
