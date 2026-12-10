# 12 · DURUM VE YOL HARİTASI

> Projenin durumu ve planı yalnız burada tutulur; başka belgeler buraya atıf verir. Güncel: 10 Aralık 2026 (devir için sadeleşti: Faz 6'nın sırası gelen kararları kapandı, K-257 … K-273; pencere ölçümü 16:19'da bitti, okundu ve geçersiz çıktı: uzun koşular ~512. saniyede bir simülatör kusuruyla durdu, K-263'ün eki; kusur düzeltildi, etkisi ve pencere sorusu düzeltilmiş kodla ölçülecek, K-274; ana deneyin koşum ve analiz hattı yazıldı, denetim bekliyor; kâhin yalnız birincil hücrede, ana deney 560 koşu, K-275; ön-kaydın dört ayrıntısı, K-276; köken defterinin üç kaydı güncellendi; PSR'nin kapısı kapandı, K-277; mühürün zaman kanıtı GitHub geçmişi, K-278; mühüre kadarki işler §1'de sırayla). Onaylı plan Faz 0–7 (25 Eylül, K-168). Kararlar `04`, tarihçe `kayit/KARAR-GUNLUGU.md`. Bu belgenin önceki hâlleri: `v2/arsiv/12-YOL-HARITASI-2026-12-10.md` (Faz 6'nın iş iş kaydı, ölçüm saatleri, eski güncelleme notları) ve `v2/arsiv/12-YOL-HARITASI-2026-11-29.md` (Faz 4b'nin ve Faz 5-3'ün kaydı, eski hesap tabloları).

## 1 · Nerede duruyoruz

| | |
|---|---|
| **faz** | **6 · Ön-kayıt ve mühür** (2 Aralık'ta açıldı, K-257). Faz 5 1 Aralık'ta kapandı (K-256): DESPARETE 6 dondu, geliştirme durdu (K-254) |
| **Faz 6'da biten** | **Ölçümler:** iki kapsam duyarlılığı (K-259; `arsiv/teshis/faz6_duyarlilik_2026-12-02/sonuc.md`) · Rician K'nın kısa duyarlılığı (K-260; `arsiv/teshis/faz6_rician_2026-12-08/sonuc.md`) · δ gürültüsü (K-261; `arsiv/teshis/faz6_delta_2026-12-08/sonuc.md`: δ 0,0326, δ_DiD 0,0461, MDE₈₀ 0,0365, 40 tohum yeterli) · köken defterinin koşullu üç kaydı (K-263, K-265; `arsiv/teshis/faz6_kosullu_duyarsiz_2026-12-09/sonuc.md`). **Birim testiyle:** U2 ve U4 (OLSRv2, Babel; `tests2/test_u2_u4_rakipler.py`), U3 5.7'nin oranlarıyla (K-263). **Beyan:** uzun bağlarda zaman dilimi, yer–hava ortamı, kâhinin 96 örneği (K-263). **Ön-kaydın kararları:** birincil ölçü yalnız telemetri (K-257) · Aile 1 yalnız H1.1 (K-258), testi iki karşılaştırma, Holm m = 2, eşik δ_DiD (K-270) · keşifsel eksenler daraldı (K-260) · çözünürlük δ, DUYARSIZ'lar δ'ya karşı (K-262) · "üstün"ün koşulu δ, dört hüküm tek tabloda (K-264) · saat sapması kapsam ilanı (K-265) · tasarım hedefi 0,05 ve 40 tohum kalır (K-266) · Aile 3 yalnız kapı kolu (K-267) · güven aralığı eşli farkların bootstrap'ı (K-268) · kontrol yükü protokolün kendi yükü, MAC onayları ayrı (K-269) · durdurma kuralı sabit örneklem (K-270) · evre ölçülerinin sabitleri kalır (K-271) · temas kaybı, eşik 5 s (K-272) · RSSI ve dikey konum hatası DUYARSIZ (K-273) |
| **son ölçüm** | **Pencere üçlüsü okundu, geçersiz** (K-263'ün eki; `arsiv/teshis/faz6_pencere_2026-12-09/sonuc.md`): Babel ve DESPARETE 6 × 1200–1207, uzun pencere (ısınma 100 · ölçüm bitişi 620 · koşu bitişi 650 s), K-259'un standart pencereli referansına karşı; 16/16 koşu hatasız, 18 sa 16 dk. Okuma betiği BAĞIMSIZ bastı (ortalama D +0,0268 < δ). Okumadan sonra görüldü: uzun koşuların hepsinde ağ ~512. saniyede durmuş (koşu sonunda bütün kuyruklar dolu). Sebep simülatörde: geri çekilmenin slot sayımında kayan nokta payı (`sim2/kosum/dugum.py::bekleyen_slotlari_dus`); 256 s'den sonra bekleyişlerin yaklaşık onda biri bir slot uzun, 512 s'den sonra düğüm gönderemiyor. Küçük test dünyasında yinelendi; pay büyütülünce durma kalkıyor (`durma_teshisi.py`). Hüküm kullanılmaz; pencere üçlüsü SINANMAMIŞ kalır. **Karar (K-274):** kusur düzeltildi; yeniden ölçüm hazır, commit'ten sonra başlar |
| **sıradaki iş** | Sırayla: (1) **Düzeltmenin ölçümü** (K-274; `arsiv/teshis/faz6_slot_duzeltme_2026-12-10/`, beklenti ve okuma betikleri koşudan önce): dondurulmuş kopya → regresyon `k259 ↔ k274` (~1,3 sa; temiz değilse durur) → düzeltmenin standart penceredeki etkisi (Babel ve DESPARETE × 1200–1207, ~3,3 sa) → pencere sorusu, uzun pencere (~6 sa). Okuma `oku.py`; etki DUYARLI ya da pencere BAĞIMLI çıkarsa karar. (2) **Köken defterinin toplu güncellemesi** (`sim2/yapilandirma/kokenler.py`): üç kayıt güncellendi (10 Aralık: `kuyruk_kapasitesi` ve `saat_ofset_araligi_s`'nin gerekçesinde K-263'ün dört protokolle ölçümü; `saat_sapma_ppm` DÜNYA TANIMI'nda, K-265; DUYARSIZ 10; mimari ihlalsiz). Kalan: pencere üçlüsü (1'in ölçümüne göre); SINANMAMIŞ = 0. (3) **Ana deneyin koşum ve analiz hattı** (K-272'de görüldü): yazıldı (10 Aralık): `kalibrasyon/ana_deney_kosum.py` (tam satırı saklar, biten koşuyu atlar, kesilince sürer, hücre-kol-tohum alt kümesiyle koşar; ana deney tohumlarını bayraksız reddeder), `analiz/ana_deney.py` (ön-kaydın bütün testleri ve tabloları; dört ayrıntı K-276), testler. Kalan: kâhin planı K-275'e göre; son denetim (kod, testler, kısıtlar); referans dünyada duman (geliştirme tohumu 1003, ölçüm kuyruğundan sonra); commit. (4) **Mühürün zaman kanıtı ve yeniden üretilebilirlik paketi:** karar verildi (K-278): zaman kanıtı GitHub geçmişi, harici zaman damgası yok; `requirements.txt` yazıldı; README'de temiz kopyadan yeniden üretim tarifi mühürde, koşum hattının komutlarıyla; ana deneyin sonuç dosyalarının SHA-256 özet listesi ana deneyden sonra; sonuç dosyaları ayrıca yedeklenir. (5) **Tam doğrulama:** tam test takımı (asıl ağaçta), regresyon (taban `k274`; köken kovalarının farkı izinli olarak ilan edilir) ve mimari denetimi. PSR'nin kapısı kapandı (10 Aralık, K-277: mevcut testler ve ölçüm aracının bağımsız sayım denetimi). (6) **Raporun Yöntem'i ve şekilleri:** rapor yalnız ana deneyi anlatır. Yöntem, ana deneyi anlamak ve ona güvenmek için gerekenleri sade ve verimli biçimde içerir; geliştirme süreci, ara ölçümler ve uzatmalar girmez. Mühürden önceki işler bitince Yöntem'de bulunacakların planı, ana deneyin ölçümlerinin özeti ve şekil-tablo planı (benzer çalışmalardaki gibi protokollerin teslim oranlarının çubuk grafikleri vb.) hazırlanır ve birlikte gözden geçirilir (`rapor/00-PLAN.md` §6–§7, `rapor/destek/17-yontem-denetimi.md` §2, `rapor/destek/18-yontem-plani.md`). (7) **Mühür:** `06` §9'un son maddesi; mühür sırasının son onayı bende. (8) Faz 7'ye geçmeden ana deneyi parça parça koşma planım konuşulur |
| simülatör | referans dünya (`14`); Faz 4'te kalibre edildi ve doğrulandı (K-221). Davranışı K-259'un kodundan beri değişmedi (`2d19a47`, 2 Aralık: ölçüm katmanında yön ayrımı, K-257; alımda ek kayıp ayarı, varsayılanı 0, K-259). Sonra yalnız analiz kodu (K-264, K-269, K-272), köken defteri ve mimari denetimi (K-273) değişti. **Kusur bulundu (10 Aralık, K-263'ün eki):** geri çekilmenin slot sayımı 256 s'den sonra bekleyişlerin yaklaşık onda birinde bir slot eksik sayıyor, 512 s'den sonra kilitleniyor; standart koşular (350 s) kilitlenmeye ulaşmaz. Düzeltildi (K-274, `sim2/kosum/dugum.py::gecen_slot_sayisi`; 256 s'ye kadar birebir); regresyonu ve etkisi ölçülecek |
| taban protokoller | `AODV-k` · `OLSRv2-b` · `Babel-a` (K-242), üçü donmuş (K-239, K-249); en güçlüsü Babel. Regresyon tabanı `k259` (89 vaka, 2 Aralık) |
| DESPARETE | **DESPARETE 6 dondu** (1 Aralık, K-256; `tests2/test_donma.py`): U1, U3, G1ç, G2ç + G4ç geçti; G1-P'nin M4 maddesinde kayıtlı muafiyet. Tasarım `18` ve `bilesen/` (28 Kasım'da dondu), kod `protokoller/desparete6*.py`; ölçüm aletinde beş kol (tam sürüm, `_katmansiz`, `_bitsiz`, `_gondericisiz`, `_haricsiz`). Büyük geliştirme ölçümü (30 Kasım, 8 tohum 1003–1010): birincilde 0,731 ↔ Babel 0,663 (+0,067, 8/8; kâhin 0,779), katman kapalı 0,732; ikizde 0,946 ↔ 0,930; dayanıklılıkta 0,589 ↔ 0,554; kontrol payı %7,1 ↔ %15,0; hükmü "fark var, karıştırmaya özgü mekanizmaya bağlanamadı" (K-254). Duyarlılık ölçümünde (K-259, yeni tohumlar 1200–1207): referansta +0,007 (3/8); 20 ve 60 İHA'da, 6 ve 12 dB ek kayıpta +0,041 … +0,107; Rician K'nın 6 ve 15 dB'sinde +0,043 ve +0,038 (K-260). Önceki sürümler kayıt için kodda durur (`desparete.py`, `desparete5*.py`) |
| doğrulama | tam takım `1365 passed` (10 Aralık, K-274'ün düzeltmesiyle, asıl ağaçta) · mimari denetimi ihlalsiz (10 Aralık) · regresyon tabanı `k259` (89 vaka) · R = 0,0126 (K-224; yalnız kısa pencerenin eşiği) · köken sayımı `04` §9 · kayıt indeksi güncel (184 kayıt, 10 Aralık) |
| takvim | proje hedefi 19 Aralık 2026 · resmî son başvuru 4 Ocak 2027, 17:30 (TÜBİTAK 2204-A sayfası); mühür tarihi mühürde yazılır |

### 1.1 · Faz geçiş kuralı ve önceki fazların kaydı

**Kural (29 Eylül):** bir faza geride iş kalmadan, yazılım ve yapı denetiminden geçmiş bir simülatörle ve güncel belgelerle geçilir; fazlar paralel yürümez. Faz 7'ye geçiş mühürle olur.

Faz 4b'nin (yeni rakipler, K-250) ve Faz 5'in (DESPARETE, K-256) iş iş kaydı `v2/arsiv/12-YOL-HARITASI-2026-12-10.md` §1.1–1.3'te; ayrıntıları karar günlüğünde ve `arsiv/teshis/` altındaki sonuç belgelerinde.

### 1.2 · Rapor

Rapor `rapor/` altında, git dışı; planı `rapor/00-PLAN.md`. Amaç ve Giriş düzyazı taslak (3 Aralık). Yöntem'in planı kuruldu (7 Aralık, `rapor/destek/18-yontem-plani.md`). Kararım: Yöntem mühürden sonra, ana deney koşarken, bir kez ve son hâliyle yazılır; mühürden önce yalnız "mutlaka kalacaklar" listesi ve plan gözden geçirilir. Bulgular, Sonuç ve Tartışma, Öneriler ve Özet ana deneyden sonra yazılır. Raporda yalnız güncel proje anlatılır.

## 2 · Fazlar

**Faz 0 · Referans dünya ✓** (25 Eylül): `14` onaylandı (K-169), yapı paketi onaylandı (K-170; artık `arsiv/`).
**Faz 1 · Fizik ve MAC gerçekçiliği ✓** (26 Eylül): işlem kazancı · ED-CCA · ARF · yayılım gecikmesi · gerçekçi karıştırıcı · 1:1 girdiler (K-171…K-181).
**Faz 2 · Gözlem sözleşmesi v2 ✓** (26 Eylül): RSSI · kulak misafiri · kanal doluluğu · PHY hatası · kendi GPS/INS (K-172, K-179, K-180).
**Faz 3 · Senaryo eksenleri ✓** (26 Eylül): düğüm kaybı · trafik yoğunluğu · enerji (K-180, K-182).
**Faz 4 · Yeniden kalibrasyon ve doğrulama ✓** (8 Ekim, K-221): çalışma noktası (alan 33 km, N 40, karıştırıcı rejimi ve birincil hücre; K-185…K-188) · doğrulama (Li, Bianchi, PER eğrileri, kâhin; K-187) · taban protokollerin U1'i ve donması (K-218, K-224) · köken defteri, kapsam ilanı ve R (K-203…K-220, K-224) · doğrulama listesi ve bütçe (K-219, K-226).
**Faz 4b · Yeni rakipler ✓** (K-250): `OLSRv2-b`, `AODV-k` ve `Babel-a` kaynaklarına kural kural sadık yazıldı; U1'den, evre kapılarından ve regresyondan geçti ve dondu. Bağımsız tam denetim 13–14 Ekim'de yapıldı (kararlar K-242).
**Faz 5 · DESPARETE ✓** (1 Aralık, K-256): hâkimiyet, araştırma, ilk tasarım, yeniden tasarım (K-253, `18`), kod ve büyük ölçüm, 5.7'nin kapanışı; DESPARETE 6 dondu.

### Faz 6 · Ön-kayıt ve mühür (şimdiki faz)

Biten: δ gürültüsü · iki kapsam duyarlılığı · Rician K'nın kısa duyarlılığı · köken defterinin koşullu kayıtları · U2–U4 · üç beyan · ön-kaydın açık kararları (K-257 … K-273). Ölçüldü, geçersiz: pencere üçlüsü (K-263'ün eki: uzun koşular simülatör kusuruyla ~512. saniyede durdu). Kalan: düzeltmenin ölçümü ve pencere sorusunun yeniden ölçümü (K-274) · köken defterinin güncellenmesi · ana deneyin koşum ve analiz hattı · mühürün zaman kanıtı ve yeniden üretilebilirlik paketi · tam doğrulama · **mühür** (§1). (`06` H1.3'ün aldatıcı ↔ sürekli maddesi H1.3'le birlikte kalktı, K-258.)

### Faz 7 · Ana deney ve yazım (mühürden sonra – 19 Aralık)

Ana deney 40 tohum, 560 koşu (birincil hücre ve ikizi + dayanıklılık hücresi + Aile 3'te yalnız mekanizma kapısının kolu, K-267; kâhin yalnız birincil hücrede, betimleyici, K-275; Aile 1 birincilin verisiyle, ek hücresiz, K-258; keşifsel eksen yok, K-260); ana deneyi tek seferde değil parça parça koşma planım var, ana deneye geçilirken yazılır (30 Kasım) · rapor hazırlığı 29 Kasım'dan (§1.2), sonuç bölümleri ana deneyden sonra · simülasyonun görselleştirilmesi · jüri soru bankası · TÜBİTAK biçim gereklilikleri.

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
| Faz 6: düzeltmenin ölçümü (K-274): regresyon (89 vaka) · Babel ve DESPARETE × 8 tohum, standart ve uzun pencere, düzeltilmiş kod | 89 + 32 | tahmin ~11 sa (regresyon ~1,3 · standart ~3,3 · uzun ~6; uzun pencerenin süresi küçük dünyada koşu uzunluğuyla orantılı ölçüldü) |
| Faz 7: birincil 5 kol × 40 (dört protokol ve kâhin) · karıştırıcısız ikiz 4 × 40 · dayanıklılık hücresi 4 × 40 · Aile 3 yalnız kapı kolu (1 kol × 40, K-267); kâhin yalnız birincilde (K-275); Aile 1'in ek hücresi yok (K-258) | 560 | kabaca ~110 sa (standart pencere, 350 s'lik koşu; kâhinin çıkan iki hücresi ~7–9 sa idi) |

Uzun pencerede süre koşu uzunluğundan hızlı büyüdü (iki adım da standart pencerenin ~5,5 katı). Sebebi simülatör kusurudur: 512. saniyeden sonra kilitlenen her düğüm her slotta bir olay işler (K-263'ün eki). Ana deney standart pencerede koşar ve hesap ona göredir. Faz 7'nin hesabı mühürden hemen sonra başlar; yazım hesapla paralel yürür.

## 4 · Riskler

- **Hedef tutmazsa:** ana deneyde fark δ'yı geçmez ya da mekanizma kapısı tutmazsa sonuç ön-kaydın hükümleriyle olduğu gibi raporlanır, negatif sonuç dâhil (`06` §0.4.6); neden çalışmadığı ölçülür. Büyük geliştirme ölçümünün hükmü "fark var, karıştırmaya özgü mekanizmaya bağlanamadı" idi; protokolün geliştirilmesi durdu, sürüm değişmez (K-254, K-256).
- **Yapay zekâ kullanımı:** TÜBİTAK'ın Üretken Yapay Zekâ Rehberi önemli ölçüde kullanımın beyanını istiyor; beyanın metni benimdir.
- **Takvim ve hesap:** Düşme sırası (önceden yazıldı, K-222; keşifsel eksenler K-260'la çıktı): görselleştirmenin zenginliği → Aile 3 kol sayısı (K-267'yle zaten 1: yalnız zorunlu kapı kolu) → dayanıklılık hücresi 20 tohuma. Güç benzetimi n > 40 isterse dayanıklılık hücresi düşer (Aile 1'in ek hücresi K-258'le kalktı). Korunanlar: birincil hücre ve karıştırıcısız ikizi, üç taban protokol, DESPARETE, 40 tohum.
- **Tek makine:** her ölçümden sonra commit + push (denetim D-05); kesintide uzun kuyruk biten adımları atlayarak sürer.

## 5 · Gelecek çalışma olarak beyan edilecekler

Komutların yönlendirilmesi · iki geçit · ~2 000 s'lik uzun koşu · protokol farkında karıştırıcı · GPS karıştırması ve aldatması · RTS/CTS · OFDM telsizler · derin öğrenme · GPSR · gerçek RF/SDR/uçuş testi · karıştırıcı gücünün taranması ve aynı ortalama güçte darbeli ↔ sürekli karşılaştırma (Aile 1'in H1.2 ve H1.3'ü, K-258) · eşler arası trafik ve hava karıştırıcısı (K-260) · DESPARETE'nin farklı kristal sapmasındaki davranışı (K-265).
