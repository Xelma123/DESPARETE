# 12 · DURUM VE YOL HARİTASI

> Projenin durumu ve planı yalnız burada tutulur; başka belgeler buraya atıf verir. Güncel: 14 Aralık 2026 (ana deney 22:46'da başlatıldı, oturum devri için 22:50'de durduruldu, hiçbir koşu bitmedi; yeni oturumda aynı kopyadan yeniden başlatılır; ön-kayıt mühürlendi, K-279: Faz 6 kapandı, Faz 7 açıldı; 12 Aralık: son doğrulama geçti: koşum hattının dumanı 14/14 geçerli, son regresyon `k274 ↔ k278` birebir, Faz 7'nin hesabı ~90 sa; README'de yeniden üretim tarifi; 11 Aralık: koşum hattının son denetimi, raporun yazım biçimi ve zamanı, §1.2; Faz 6'nın ölçümleri bitti: geri çekilme sayımı kusuru düzeltildi, etkisi DUYARSIZ, pencere BAĞIMSIZ, SINANMAMIŞ 0, K-274; ana deney 560 koşu, K-275; ön-kaydın ayrıntıları, K-276; PSR'nin kapısı, K-277; zaman kanıtı GitHub geçmişi, K-278; mühüre kadar kalan işler §1'de sırayla). Onaylı plan Faz 0–7 (25 Eylül, K-168). Kararlar `04`, tarihçe `kayit/KARAR-GUNLUGU.md`. Bu belgenin önceki hâlleri: `v2/arsiv/12-YOL-HARITASI-2026-12-10.md` (Faz 6'nın iş iş kaydı, ölçüm saatleri, eski güncelleme notları) ve `v2/arsiv/12-YOL-HARITASI-2026-11-29.md` (Faz 4b'nin ve Faz 5-3'ün kaydı, eski hesap tabloları).

## 1 · Nerede duruyoruz

| | |
|---|---|
| **faz** | **7 · Ana deney ve yazım** (14 Aralık'ta açıldı: ön-kayıt mühürlendi, K-279). Faz 6: 2–14 Aralık (K-257 … K-279). Faz 5 1 Aralık'ta kapandı (K-256): DESPARETE 6 dondu, geliştirme durdu (K-254) |
| **Faz 6'da biten** | **Ölçümler:** iki kapsam duyarlılığı (K-259; `arsiv/teshis/faz6_duyarlilik_2026-12-02/sonuc.md`) · Rician K'nın kısa duyarlılığı (K-260; `arsiv/teshis/faz6_rician_2026-12-08/sonuc.md`) · δ gürültüsü (K-261; `arsiv/teshis/faz6_delta_2026-12-08/sonuc.md`: δ 0,0326, δ_DiD 0,0461, MDE₈₀ 0,0365, 40 tohum yeterli) · köken defterinin koşullu üç kaydı (K-263, K-265; `arsiv/teshis/faz6_kosullu_duyarsiz_2026-12-09/sonuc.md`). **Birim testiyle:** U2 ve U4 (OLSRv2, Babel; `tests2/test_u2_u4_rakipler.py`), U3 5.7'nin oranlarıyla (K-263). **Beyan:** uzun bağlarda zaman dilimi, yer–hava ortamı, kâhinin 96 örneği (K-263). **Ön-kaydın kararları:** birincil ölçü yalnız telemetri (K-257) · Aile 1 yalnız H1.1 (K-258), testi iki karşılaştırma, Holm m = 2, eşik δ_DiD (K-270) · keşifsel eksenler daraldı (K-260) · çözünürlük δ, DUYARSIZ'lar δ'ya karşı (K-262) · "üstün"ün koşulu δ, dört hüküm tek tabloda (K-264) · saat sapması kapsam ilanı (K-265) · tasarım hedefi 0,05 ve 40 tohum kalır (K-266) · Aile 3 yalnız kapı kolu (K-267) · güven aralığı eşli farkların bootstrap'ı (K-268) · kontrol yükü protokolün kendi yükü, MAC onayları ayrı (K-269) · durdurma kuralı sabit örneklem (K-270) · evre ölçülerinin sabitleri kalır (K-271) · temas kaybı, eşik 5 s (K-272) · RSSI ve dikey konum hatası DUYARSIZ (K-273) · **Son doğrulama (11–12 Aralık):** koşum hattı ön-kayda karşı denetlendi (iki küçük düzeltme: ana deney tohumlarının korumasını sınayan test, DESPARETE 6'nın tespit gecikmesine kayıtlı muafiyet etiketi) ve commit'lendi (`7f9812d`); referans dünyada dumanı ve son regresyon geçti (`arsiv/teshis/faz6_son_dogrulama_2026-12-11/sonuc.md`); README'de yeniden üretim tarifi |
| **son ölçüm** | **Mühürden önceki son doğrulama** (11–12 Aralık; `arsiv/teshis/faz6_son_dogrulama_2026-12-11/sonuc.md`; beklenti koşudan önce, `7f9812d`'de). Koşum hattının referans dünyada dumanı geçti: geliştirme tohumu 1003, planın 14 koşusu, hepsi geçerli, denetim temiz, koşu sonunda kuyruk 0, analizin bütün bölümleri dolu; partinin süresi 2 sa 31 dk. Son regresyon `k274 ↔ k278` 89/89 birebir: farklar yalnız kod kimliğinde (`protokol_hash` yalnız iki kâhinin 12 vakasında) ve ilan edilen üç köken kovasında; mimari ihlalsiz. Yeni regresyon tabanı `k278`. Önceki ölçüm: geri çekilme sayımının düzeltmesi ve pencere sorusu (K-274; `arsiv/teshis/faz6_slot_duzeltme_2026-12-10/sonuc.md`): düzeltmenin etkisi DUYARSIZ, pencere BAĞIMSIZ, SINANMAMIŞ 0. Arkada koşan iş yok: ana deney devir için durduruldu, yeni oturumda yeniden başlatılır (sıradaki iş, 1) |
| **sıradaki iş** | Sırayla: (1) **Ana deneyin yeniden başlatılması** (`arsiv/teshis/faz7_ana_deney_2026-12-14/`): 14 Aralık 22:46'da başlatıldı (`7d30d79`) ve oturum devri için 22:50'de durduruldu; hiçbir koşu bitmemişti, yarım ya da hata kaydı yok, hiçbir sonuca bakılmadı (dış sebeple kesilen koşu aynı tohumla tamamlanır, §7). Yeni oturumda aynı kopyadan, aynı komutla yeniden başlatılır (`sh arsiv/teshis/faz7_ana_deney_2026-12-14/kosu.sh`; biten koşular atlanır). Kopya mühür commit'inin (`cd173c1`) dondurulmuş kopyasıdır (commit'le birebir); 560 koşu tek parça, 8 işçi, uzun koşular önce; ~90 sa (hesap, §3). Parça planından vazgeçtim: koşular art arda, tek komutla. Koşu sürerken yalnız geçerlik denetimi yapılır (hata, korunum, kimlik; sonuçlara bakılmaz, K-270). Plan tamamlanınca analiz ayrı komutla bir kez yapılır; çıktısı dosyada durur, bütünüyle okunmaz, okunma biçimi ayrıca kararlaştırılır. Sonuç dosyalarının SHA-256 özet listesi ve yedeği ana deneyden sonra (K-278). (2) **Rapor işi ana deneyle başlar** (kararım, 11 Aralık; mühürden önce rapor işi yapılmaz): raporun bütün bölümlerinin yapısı (Yöntem; ana deneyden sonra yazılacak Bulgular, Sonuç ve Tartışma, Öneriler ve Özet), Yöntem'in planı ve "mutlaka kalacaklar" listesi, ana deneyin ölçümlerinin özeti ve şekil planı, ardından taslaklar. Rapor yalnız ana deneyi anlatır; Yöntem, ana deneyi anlamak ve ona güvenmek için gerekenleri sade ve verimli biçimde içerir, geliştirme süreci ve uzatmalar girmez (benzer çalışmalardaki gibi teslim oranlarının çubuk grafikleri vb.; `rapor/00-PLAN.md` §6–§7, `rapor/destek/17-yontem-denetimi.md` §2, `rapor/destek/18-yontem-plani.md`). Şekil planı ana deneyi bekletmez: ham veri saklanıyor |
| simülatör | referans dünya (`14`); Faz 4'te kalibre edildi ve doğrulandı (K-221). Son davranış değişikliği K-274 (10 Aralık, `f4c5e3f`): geri çekilmenin slot sayımındaki kayan nokta payı düzeltildi; 256 s'ye kadar davranış birebir, standart penceredeki etkisi DUYARSIZ (11 Aralık). Öncesi `2d19a47` (2 Aralık: ölçüm katmanında yön ayrımı, K-257; alımda ek kayıp ayarı, K-259). Sonra yalnız analiz kodu, köken defteri, mimari denetimi ve ana deneyin koşum hattı değişti; davranışın değişmediği son regresyonla gösterildi (`k274 ↔ k278` birebir, 12 Aralık) |
| taban protokoller | `AODV-k` · `OLSRv2-b` · `Babel-a` (K-242), üçü donmuş (K-239, K-249); en güçlüsü Babel. Regresyon tabanı `k278` (89 vaka, 12 Aralık) |
| DESPARETE | **DESPARETE 6 dondu** (1 Aralık, K-256; `tests2/test_donma.py`): U1, U3, G1ç, G2ç + G4ç geçti; G1-P'nin M4 maddesinde kayıtlı muafiyet. Tasarım `18` ve `bilesen/` (28 Kasım'da dondu), kod `protokoller/desparete6*.py`; ölçüm aletinde beş kol (tam sürüm, `_katmansiz`, `_bitsiz`, `_gondericisiz`, `_haricsiz`). Büyük geliştirme ölçümü (30 Kasım, 8 tohum 1003–1010): birincilde 0,731 ↔ Babel 0,663 (+0,067, 8/8; kâhin 0,779), katman kapalı 0,732; ikizde 0,946 ↔ 0,930; dayanıklılıkta 0,589 ↔ 0,554; kontrol payı %7,1 ↔ %15,0; hükmü "fark var, karıştırmaya özgü mekanizmaya bağlanamadı" (K-254). Duyarlılık ölçümünde (K-259, yeni tohumlar 1200–1207): referansta +0,007 (3/8); 20 ve 60 İHA'da, 6 ve 12 dB ek kayıpta +0,041 … +0,107; Rician K'nın 6 ve 15 dB'sinde +0,043 ve +0,038 (K-260). Önceki sürümler kayıt için kodda durur (`desparete.py`, `desparete5*.py`) |
| doğrulama | tam takım `1398 passed` (14 Aralık, mühürlenen kodda, asıl ağaçta; `arsiv/teshis/faz6_son_dogrulama_2026-12-11/tam_takim_muhur.txt`) · mimari denetimi ihlalsiz (12 Aralık) · regresyon tabanı `k278` (89 vaka, 12 Aralık; `k274` ile birebir) · R = 0,0126 (K-224; yalnız kısa pencerenin eşiği) · köken sayımı `04` §9 (SINANMAMIŞ 0) · kayıt indeksi güncel |
| takvim | proje hedefi 19 Aralık 2026 · resmî son başvuru 4 Ocak 2027, 17:30 (TÜBİTAK 2204-A sayfası); mühür 14 Aralık 2026 (K-279, `cd173c1`) |

### 1.1 · Faz geçiş kuralı ve önceki fazların kaydı

**Kural (29 Eylül):** bir faza geride iş kalmadan, yazılım ve yapı denetiminden geçmiş bir simülatörle ve güncel belgelerle geçilir; fazlar paralel yürümez. Faz 7'ye geçiş mühürle olur.

Faz 4b'nin (yeni rakipler, K-250) ve Faz 5'in (DESPARETE, K-256) iş iş kaydı `v2/arsiv/12-YOL-HARITASI-2026-12-10.md` §1.1–1.3'te; ayrıntıları karar günlüğünde ve `arsiv/teshis/` altındaki sonuç belgelerinde.

### 1.2 · Rapor

Rapor `rapor/` altında, git dışı; planı `rapor/00-PLAN.md`. Amaç ve Giriş düzyazı taslak (3 Aralık). Yöntem'in planı kuruldu (7 Aralık, `rapor/destek/18-yontem-plani.md`). Kararım: Yöntem mühürden sonra, ana deney koşarken, bir kez ve son hâliyle yazılır. Bulgular, Sonuç ve Tartışma, Öneriler ve Özet ana deneyden sonra yazılır. Raporda yalnız güncel proje anlatılır. Kararım (11 Aralık): her bölümün olabildiğince iyi yazılmış bir taslağı hazırlanır, rapor bu taslak örnek alınarak kendi cümlelerimle yazılır; rapor işi ana deneyle başlar, mühürden önce yapılmaz: raporun bütün bölümlerinin yapısı, Yöntem'in planı ve "mutlaka kalacaklar" listesi, ölçümlerin özeti ve şekil planı ana deney koşarken ele alınır.

## 2 · Fazlar

**Faz 0 · Referans dünya ✓** (25 Eylül): `14` onaylandı (K-169), yapı paketi onaylandı (K-170; artık `arsiv/`).
**Faz 1 · Fizik ve MAC gerçekçiliği ✓** (26 Eylül): işlem kazancı · ED-CCA · ARF · yayılım gecikmesi · gerçekçi karıştırıcı · 1:1 girdiler (K-171…K-181).
**Faz 2 · Gözlem sözleşmesi v2 ✓** (26 Eylül): RSSI · kulak misafiri · kanal doluluğu · PHY hatası · kendi GPS/INS (K-172, K-179, K-180).
**Faz 3 · Senaryo eksenleri ✓** (26 Eylül): düğüm kaybı · trafik yoğunluğu · enerji (K-180, K-182).
**Faz 4 · Yeniden kalibrasyon ve doğrulama ✓** (8 Ekim, K-221): çalışma noktası (alan 33 km, N 40, karıştırıcı rejimi ve birincil hücre; K-185…K-188) · doğrulama (Li, Bianchi, PER eğrileri, kâhin; K-187) · taban protokollerin U1'i ve donması (K-218, K-224) · köken defteri, kapsam ilanı ve R (K-203…K-220, K-224) · doğrulama listesi ve bütçe (K-219, K-226).
**Faz 4b · Yeni rakipler ✓** (K-250): `OLSRv2-b`, `AODV-k` ve `Babel-a` kaynaklarına kural kural sadık yazıldı; U1'den, evre kapılarından ve regresyondan geçti ve dondu. Bağımsız tam denetim 13–14 Ekim'de yapıldı (kararlar K-242).
**Faz 5 · DESPARETE ✓** (1 Aralık, K-256): hâkimiyet, araştırma, ilk tasarım, yeniden tasarım (K-253, `18`), kod ve büyük ölçüm, 5.7'nin kapanışı; DESPARETE 6 dondu.

### Faz 6 · Ön-kayıt ve mühür ✓ (14 Aralık, K-279)

Biten: δ gürültüsü · iki kapsam duyarlılığı · Rician K'nın kısa duyarlılığı · köken defterinin koşullu kayıtları · U2–U4 · üç beyan · ön-kaydın açık kararları (K-257 … K-278) · geri çekilme sayımının düzeltmesi ve pencere sorusu (K-274: etkisi DUYARSIZ, pencere BAĞIMSIZ) · köken defteri (SINANMAMIŞ 0) · PSR'nin kapısı (K-277) · koşum hattının son denetimi (11 Aralık) · son doğrulama: koşum hattının dumanı ve son regresyon (12 Aralık) · README'nin yeniden üretim tarifi. Mühür 14 Aralık'ta (K-279): `06` §9'un bütün maddeleri kapandı. (`06` H1.3'ün aldatıcı ↔ sürekli maddesi H1.3'le birlikte kalktı, K-258.)

### Faz 7 · Ana deney ve yazım (şimdiki faz; 14 Aralık'ta açıldı – 19 Aralık)

Ana deney 40 tohum, 560 koşu (birincil hücre ve ikizi + dayanıklılık hücresi + Aile 3'te yalnız mekanizma kapısının kolu, K-267; kâhin yalnız birincil hücrede, betimleyici, K-275; Aile 1 birincilin verisiyle, ek hücresiz, K-258; keşifsel eksen yok, K-260); parça planından vazgeçtim (14 Aralık): koşular art arda, tek komutla; 14 Aralık 22:46'da başlatıldı, oturum devri için 22:50'de durduruldu (hiçbir koşu bitmemişti), yeni oturumda yeniden başlatılır · rapor işi ana deneyle başlar (§1.2; Amaç ve Giriş'in taslağı 3 Aralık'tan): bütün bölümlerin yapısı, Yöntem'in planı, ölçümlerin özeti ve şekil planı, taslaklar; sonuç bölümleri ana deneyden sonra · simülasyonun görselleştirilmesi · jüri soru bankası · TÜBİTAK biçim gereklilikleri.

## 3 · Hesap bütçesi

Koşu başına süre, 350 s'lik koşu, 8 işçi; bir adımın 8 tohumu bir dalgada koşar, adımın süresi en uzun tohumunkidir. Teşhis (c)'nin koşuları (15–16 Kasım; `arsiv/teshis/faz5_2_rakip_cizgisi_2026-11-15/sonuc.md` §5), saat:

| protokol | ikiz | birincil | dayanıklılık |
|---|---|---|---|
| kâhin | 0,59–0,74 | 0,76–1,07 | 0,56–0,82 |
| OLSRv2 | 0,85–1,25 | 1,17–1,45 | 1,04–1,27 |
| Babel | 1,05–1,53 | 1,39–2,02 | 1,25–1,64 |
| AODV-k | 2,96–3,72 | 2,67–3,37 | 2,37–3,06 |

Yeni sürümün adımları dumanın kısa koşularından, aynı hücrede Babel'e oranla tahmin edildi (`arsiv/teshis/faz5_3_buyuk_olcum_2026-11-28/sure_tahmini.py`): ikizde 1,10–1,35 sa · birincilde 1,70–2,10 sa · dayanıklılıkta ~1,5 sa · cephede ~2,2 sa (aynı hücrede Babel ~2,1 sa, kâhin ~1,05 sa). Büyük ölçümde ölçülen (30 Kasım, 8 işçi; `zaman.txt`): DESPARETE kolları ikizde 0,80–0,94 sa · birincilde 1,09–1,36 sa · dayanıklılıkta 1,13 sa · cephede 1,74 sa; Babel 1,23 · 1,75 · 1,44 · 2,06 sa; kâhin 0,63 · 0,91 · 0,76 · 1,30 sa.

**Kaba plan** (denetim D-09):

| iş | koşu | süre |
|---|---|---|
| Faz 6'nın biten ölçümleri: δ gürültüsü (60) · iki kapsam duyarlılığı (80) · Rician K (32) · koşullu kayıtlar (140 kısa koşu) | 312 | ölçüldü: 14 sa 5 dk · 19 sa 42 dk (+ kalibrasyon ~40 dk) · 6 sa 43 dk · 3 sa 34 dk |
| Faz 6: pencere üçlüsü (K-263; uzun pencere, 650 s): Babel ve DESPARETE × 8 tohum | 16 | ölçüldü: Babel adımı 9 sa 18 dk, DESPARETE adımı 8 sa 57 dk (toplam 18 sa 16 dk); ölçüm geçersiz (simülatör kusuru, K-263'ün eki) |
| Faz 6: düzeltmenin ölçümü (K-274): regresyon (89 vaka) · Babel ve DESPARETE × 8 tohum, standart ve uzun pencere, düzeltilmiş kod | 89 + 32 | ölçüldü: regresyon 1 sa 29 dk · standart 2 sa 10 dk + 1 sa 59 dk · uzun 3 sa 28 dk + 3 sa 47 dk (toplam ~12 sa 53 dk); uzun pencerenin süresi kusursuz kodla standardın ~1,8 katı |
| Faz 6: son doğrulama: koşum hattının dumanı (14 koşu, tohum 1003, 8 işçi) · son regresyon (89 vaka) | 14 + 89 | ölçüldü: duman 2 sa 31 dk (koşu başına: AODV-k 132–134 dk · Babel-a 66–84 · DESPARETE 6 50–69 · katman kapalı 59 · OLSRv2-b 52–58 · kâhin 35) · regresyon 1 sa 6 dk |
| Faz 7: birincil 5 kol × 40 (dört protokol ve kâhin) · karıştırıcısız ikiz 4 × 40 · dayanıklılık hücresi 4 × 40 · Aile 3 yalnız kapı kolu (1 kol × 40, K-267); kâhin yalnız birincilde (K-275); Aile 1'in ek hücresi yok (K-258) | 560 | ~90 sa (hesap: dumanın koşu süreleriyle 40 × 17,9 sa / 8 işçi; hücre başına birincil ~36,5 · ikiz ~25 · dayanıklılık ~28 sa; tam yükte biraz uzayabilir; önceki kaba hesap ~110 sa) |

Uzun pencerede süre koşu uzunluğundan hızlı büyüdü (iki adım da standart pencerenin ~5,5 katı). Sebebi simülatör kusurudur: 512. saniyeden sonra kilitlenen her düğüm her slotta bir olay işler (K-263'ün eki). Ana deney standart pencerede koşar ve hesap ona göredir. Faz 7'nin hesabı mühürden hemen sonra başlar; yazım hesapla paralel yürür.

## 4 · Riskler

- **Hedef tutmazsa:** ana deneyde fark δ'yı geçmez ya da mekanizma kapısı tutmazsa sonuç ön-kaydın hükümleriyle olduğu gibi raporlanır, negatif sonuç dâhil (`06` §0.4.6); neden çalışmadığı ölçülür. Büyük geliştirme ölçümünün hükmü "fark var, karıştırmaya özgü mekanizmaya bağlanamadı" idi; protokolün geliştirilmesi durdu, sürüm değişmez (K-254, K-256).
- **Yapay zekâ kullanımı:** TÜBİTAK'ın Üretken Yapay Zekâ Rehberi önemli ölçüde kullanımın beyanını istiyor; beyanın metni benimdir.
- **Takvim ve hesap:** ana deneyin hesabı ~90 sa (§3). Mühürden sonra planın küçültülmesi ön-kaydın değişikliği sayılır: `06` §10'a tarihiyle yazılır ve ilgili hipotez keşifsel etiketlenir. Mühürden önce yazılan düşme sırası (K-222: görselleştirmenin zenginliği → dayanıklılık hücresi 20 tohuma) bu yüzden ancak böyle bir kayıtla uygulanabilir. Korunanlar: birincil hücre ve karıştırıcısız ikizi, üç taban protokol, DESPARETE, 40 tohum.
- **Tek makine:** her ölçümden sonra commit + push (denetim D-05); kesintide uzun kuyruk biten adımları atlayarak sürer.

## 5 · Gelecek çalışma olarak beyan edilecekler

Komutların yönlendirilmesi · iki geçit · ~2 000 s'lik uzun koşu · protokol farkında karıştırıcı · GPS karıştırması ve aldatması · RTS/CTS · OFDM telsizler · derin öğrenme · GPSR · gerçek RF/SDR/uçuş testi · karıştırıcı gücünün taranması ve aynı ortalama güçte darbeli ↔ sürekli karşılaştırma (Aile 1'in H1.2 ve H1.3'ü, K-258) · eşler arası trafik ve hava karıştırıcısı (K-260) · DESPARETE'nin farklı kristal sapmasındaki davranışı (K-265).
