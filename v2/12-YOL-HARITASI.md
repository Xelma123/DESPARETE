# 12 · DURUM VE YOL HARİTASI

> Projenin durumu ve planı yalnız burada tutulur; başka belgeler buraya atıf verir. Güncel: 2 Aralık 2026 (KR-2'nin ölçüm aracı tamam: regresyon tabanı `k257`, tam takım 1336 passed; iki kapsam duyarlılığı ölçülecek, K-259; Faz 6 açıldı ve KR-2 kapandı, K-257: birincil metrik yalnız telemetri; Aile 1 daraldı, K-258: dördüncü hipotez yalnız H1.1, Faz 7 ~720 koşu); 1 Aralık 2026 (Faz 5 kapandı: 5.7, K-256; DESPARETE 6 dondu; sıradaki Faz 6); 30 Kasım (büyük ölçümün sonucu; sayıların gerekçesi ve Faz 6'nın iki duyarlılık kararı). Onaylı plan Faz 0–7 (25 Eylül, K-168). Kararlar `04`, tarihçe `kayit/KARAR-GUNLUGU.md`. Bu belgenin iş iş ayrıntılı önceki hâli (Faz 4b'nin ve Faz 5-3'ün kaydı, eski hesap tabloları): `arsiv/12-YOL-HARITASI-2026-11-29.md`.

## 1 · Nerede duruyoruz

| | |
|---|---|
| **faz** | **6 · Ön-kayıt ve mühür** açıldı (2 Aralık, K-257). Faz 5 (K-250) 1 Aralık'ta kapandı (K-256): yeni tasarım (K-253, `18`) kodlandı, büyük ölçümle sınandı (ana hedef tuttu, mekanizma kapısı tutmadı), geliştirme durdu (K-254), DESPARETE 6 dondu |
| **sıradaki iş** | **Faz 6** (§2). KR-2 kapandı (K-257: birincil metrik yalnız telemetri, bütün trafik ikincil, komutlar betimleyici). Sırada: (1) KR-2'nin ölçüm aracı tamam (`5c15d9b`; `arsiv/teshis/faz6_kr2_yon_2026-12-02/sonuc.md`): regresyon `k255` ↔ `k257` 89/89 bulgusuz, iki gerçekleme tam eşit, mimari ihlalsiz, tam takım 1336 passed; yeni taban `k257`. K-259: ek kayıp ayarı kodlandı (`Konfig.ek_alim_kaybi_db`, TEDAVİ ekseni, `kanal/yayilim.py::yavas_kayip_db` tek kapı; araçlara `--dugum` · `--ek-kayip`, `karistirici_gucu.py aile_tarama`; 6 yeni test, ilgili 279 test geçti, mimari ihlalsiz; koşudan önceki not beklentinin §10'unda). Sırada regresyon `k259` (`arsiv/teshis/faz6_duyarlilik_2026-12-02/kosu_regresyon.sh`), sonra alan ve güç kalibrasyonu, 10 adım. (2) Aile 1 daraldı (K-258: yalnız H1.1, ek hücre yok); iki kapsam duyarlılığı ölçülecek (K-259: N 20 · 60; alımda ek kayıp 6 · 12 dB; her ayarda alan ve karıştırıcı gücü aynı ölçütle; Babel ve DESPARETE; tohum 1200–1207; beklenti `arsiv/teshis/faz6_duyarlilik_2026-12-02/`); kalan kararlarım: Aile 3 kolları, "üstün"ün sayısal koşulu; teknik alt kararlar (güven aralığının yöntemi, kontrol yükünün ana ölçüsü, durdurma kuralı); (3) Faz 6'nın beklentisi ve ölçümleri (δ gürültüsü 1100–1119, pencere üçlüsü, kâhin yakınsaması, ortam duyarlılığı, Rician K'nın keşifsel tekrarı); (4) mühür. Faz 7'ye geçmeden ana deneyi parça parça koşma planım konuşulur. **Rapor yazımı birlikte yürür** (§1.4) |
| simülatör | referans dünya (`14`); Faz 4'te kalibre edildi ve doğrulandı (K-221). Davranışı 18 Kasım'dan beri değişmedi (o gün yalnız açıklama metni eklendi). 2 Aralık'ta ölçüm katmanına yön ayrımı eklendi (K-257, `5c15d9b`): ham listelere doğumların akışı ve akış sınıfları, satıra sınıf başına açık ve sessiz dönem oranları; davranışın değişmediği regresyonla sınanıyor (`k257`). Sırada K-259'un ek kayıp ayarı (varsayılanı 0, simülatör birebir eskisi) |
| taban protokoller | `AODV-k` · `OLSRv2-b` · `Babel-a` (K-242), üçü donmuş (K-239, K-249); en güçlüsü Babel. Regresyon tabanı `k257` (89 vaka, 2 Aralık; önceki `k255`) |
| DESPARETE | **DESPARETE 6 dondu** (1 Aralık, K-256; `tests2/test_donma.py`): U1 (yere toplama; dokuz kâhin aşımı K-192 b ve K-248'le kayıtlı), U3, G1ç, G2ç + G4ç geçti; G1-P'nin M4 maddesinde kayıtlı muafiyet (tespit gecikmesi "yorumlanamaz"). Yeni tasarım (`18`, `bilesen/`; 28 Kasım'da dondu) kodda: `protokoller/desparete6*.py`, ölçüm aletinde beş kol (tam sürüm ve `_katmansiz`, `_bitsiz`, `_gondericisiz`, `_haricsiz`). Büyük ölçümde (30 Kasım, 8 tohum): birincilde 0,731 ↔ Babel 0,663 (+0,067, 8/8; kâhin 0,779), katman kapalı 0,732; ikizde 0,946 ↔ 0,930; dayanıklılıkta 0,589 ↔ 0,554; cephede 0,877 ↔ 0,839; kontrol payı %7,1 ↔ %15,0. Önceki sürümler karşılaştırma ve kayıt için kodda durur: v0.4.1 (`desparete.py`) ve 5-3'ün ilk tasarımı (`desparete5*.py`; kararları `arsiv/17-TASARIM-KARARLARI.md`, kuralları `arsiv/kural/`). Hedef (`18` §1.1): birincilde `PDR_açık`'ta Babel'den en az +0,05. İlk tasarımın yeri (8 tohum, 1003–1010): birincilde 0,659–0,666 ↔ Babel 0,663 (kâhin 0,779); ikizde 0,943–0,958 ↔ Babel 0,930 |
| doğrulama | tam takım `1336 passed` (2 Aralık, KR-2'nin 6 testiyle; asıl ağaçta) · mimari denetimi ihlalsiz (2 Aralık) · regresyon tabanı `k257` (89 vaka, 2 Aralık) · R = 0,0126 (K-224) · köken sayımı `04` §9 · kayıt indeksi güncel (170 kayıt, 2 Aralık) |
| arkada koşan | yok |
| takvim | proje hedefi 19 Aralık 2026 · resmî son başvuru 4 Ocak 2027, 17:30 (TÜBİTAK 2204-A sayfası); mühür tarihi 5-3'ten sonra yazılır |

### 1.1 · Faz 4b — kapandı (K-250)

> **Kural (29 Eylül):** bir faza geride iş kalmadan, yazılım ve yapı denetiminden geçmiş bir simülatörle ve güncel belgelerle geçilir; fazlar paralel yürümez. Faz 4 bu kapıdan geçti (K-221); Faz 5'e geçiş bağımsız denetimden ve düzeltmelerinden sonra yapıldı (K-226, K-250).

Yeni rakipler kaynaklarına kural kural sadık yazıldı, U1'den, evre kapılarından ve regresyondan geçti ve dondu: `OLSRv2-b` (K-235, K-239), `AODV-k` ve `Babel-a` (K-243, K-244, K-249). Bağımsız tam denetim (13–14 Ekim, `arsiv/denetim/DENETIM-RAPORU-2026-10-14.md`; kararlar K-242) ve Faz 5'ten önceki işleri tamam. İş iş kaydı önceki hâlin §1.1'inde.

### 1.2 · Faz 5 — açıldı (K-250)

**Çalışma biçimi (19 Ekim; K-250 · K-251):** DESPARETE özgün bir protokol olacak; mevcut bir protokolü alıp üstüne ekleme yaparak yeni protokol diye sunulmaz, özellik alınabilir. Amacım, protokole çalışma mantığından formüllerine kadar hâkim olmak ve onu kendim üretmek.

**Hedef (K-252):** en güçlü rakip Babel; başarı ölçütü `18` §1.1.

**Plan (K-252, sırayla):**
1. **5-1 · hâkimiyet** ✓ (14 Kasım): v0.4.1, teorik, sekiz ders.
2. **5-2 · araştırma ve öğrenim** ✓ (17 Kasım): kaynak taraması (`protokol_kaynaklari/faz5_arastirma_2026-10-21/NOTLAR.md`); dört teşhis ölçümü, sonuçları `arsiv/teshis/faz5_2_*/sonuc.md`: kayıp anatomisi, v0.4.1'in iki seçeneği, rakiplerin çizgisi (teşhis (c)), karıştırmanın yerel işaretleri (teşhis (d)); tasarım kararları (`arsiv/17-TASARIM-KARARLARI.md`).
3. **5-3 · geliştirme, ilk tasarım** (17–24 Kasım): mekanizma başına A/B'li yol (§1.3); yerini 3b aldı.

3b. **5-3 · yeniden tasarım (24 Kasım, K-253):** protokol baştan, bileşen bileşen ve eksiksiz tasarlanır; yöntem, aşamalar ve eksiksizlik listesi `18`de. Aşamalar: 1 · zemin · 2 · bileşen bileşen tasarım (B1–B7) · 3 · bütünlük denetimi, bağımsız denetim, donma · 4 · kod ve tek büyük ölçüm (ikiz, birincil, dayanıklılık, cephe hattı; tam sürüm ve karıştırma katmanının ablasyonu). Tasarım sırasında A/B yok; bir kararın girdisi eksikse kısa, önceden yazılı teşhis ölçümü yapılır.
4. **5.7 · kapanış** ✓ (30 Kasım – 1 Aralık, K-256): regresyon `k255`, U3, U1, G1ç, G2ç + G4ç geçti; G1-P'nin M4 maddesinde kayıtlı muafiyet; sürüm dondu; `18` ve `bilesen/` donmuş işaretli (`arsiv/teshis/faz5_7_kapanis_2026-11-30/sonuc.md`) → Faz 6.

### 1.3 · Faz 5-3'ün kaydı

**İlk tasarım** (17–24 Kasım; kararları `arsiv/17-TASARIM-KARARLARI.md`, kuralları `arsiv/kural/KK-*`, kodu `protokoller/desparete5*.py`). Üç sürüm ölçüldü (8 tohum); her biri bir sorunu çözerken başkasını açtı:
- 18 Kasım çekirdeği (`arsiv/teshis/faz5_3_cekirdek_2026-11-18/sonuc.md`): ikizde Babel'in gerisinde (0,810 ↔ 0,930), açığın tamamı rota yokluğunda. Açlık teşhisi (`arsiv/teshis/faz5_3_aclik_2026-11-18/sonuc.md`): kökü %99 veri tetiğinin iyi ardıl bağlarını düşürmesi.
- 19 Kasım çekirdeği (`arsiv/teshis/faz5_3_yeni_cekirdek_2026-11-19/sonuc.md`): ikizde 0,954 ↔ 0,930 (8/8 önde), birincilde 0,663 ↔ 0,663; eğimli kollarda koşu başına binlerce döngü, en kötü tohumda 0,314 ↔ eğim0 0,470.
- 20 Kasım döngü kuralları (`arsiv/teshis/faz5_3_dongu_kurallari_2026-11-24/sonuc.md`): geri+sınır ikizde 0,958; birincilde 0,659 ↔ eğim0 0,665, en kötü tohum 0,408 ↔ 0,470; hiçbir kol eğim0 düzeyine gelmedi.

**Yeniden tasarım** (24 Kasım'dan; K-253). Bileşenlerin sorunu, kanıtı, seçenekleri ve kararım `18` §2.1–2.7'de, kuralları `bilesen/B1`…`B7`'de, değerleri `bilesen/00-DIZIN.md`'de.
- **Aşama 1 · zemin** (24 Kasım, `18` §1.1–1.4): hedef ve başarı ölçütü, kısıtlar, kanıt envanteri, mimari iskelet (yedi bileşen; karıştırmaya karşı mekanizmalar ayrı katman).
- **Aşama 2 · bileşenler** (24–27 Kasım): B1 komşu ve bağın ölçüsü · B2 karıştırma kanıtı (teşhis `arsiv/teshis/faz5_3_b2_isaretler_2026-11-24/`) · B3 bağın durumu (teşhis `arsiv/teshis/faz5_3_b3_bag_olculeri_2026-11-25/`) · B4 yol (eki 27 Kasım) · B5 iletim kararı (teşhis `arsiv/teshis/faz5_3_b5_iletim_kaybi_2026-11-26/`; tek yol, kurtarma hedef tutmazsa ilk kaldıraç) · B6 kontrol iletileri (`arsiv/teshis/faz5_3_b6_kontrol_bedeli_2026-11-27/`) · B7 bekletme ve komut (`arsiv/teshis/faz5_3_b7_bekletme_2026-11-27/`).
- **Aşama 3 · bütünlük ve donma** (28 Kasım): bütünlük denetimi (`bilesen/01-BUTUNLUK.md`); bağımsız denetim (rapor `arsiv/denetim/DENETIM-RAPORU-TASARIM-2026-11-28.md`, kapanış `arsiv/denetim/DENETIM-TASARIM-KAPANIS-2026-11-28.md`: 1 engelleyici, 5 önemli ve 6 küçük bulgu işlendi, ikinci okumada engelleyici kalmadı); tasarım, büyük ölçümün beklentisiyle aynı commit'te dondu.
- **4.1 · Kod** (29 Kasım; simülatöre dokunulmadan): `protokoller/desparete6*.py`, dört parçada (biçim, B1, B2 · B3, B4 · B7, B5, B6 · kabuk ve ölçüm aletine bağlama). Birim testleri kâğıtların §13'ünden (113 test): B2'nin saf makinesi B2 teşhisinin kayıtlarında teşhisin işlevleriyle saniye saniye aynı; B4'ün döngüsüzlüğü simülatörsüz bir test dünyasında sınandı (uygulanabilirlik koşulu kapatılınca döngü yakalanıyor). Uçtan uca sınamalar simülatörün küçük test dünyasında (`tests2/test_desparete6.py`, 13 test): bütünlük denetiminin altı senaryosu; her kancadan sonra bütün düğümlerin ardıl grafiği döngüsüz; hiçbir komut aynı düğüme iki kez uğramaz; bayraklar; yasak gözlem alanı; tek yönlü akış. Kodlamada beş metin netleştirmesi (`bilesen/00-DIZIN.md`, "Donmadan sonraki değişiklikler"; davranış değişmedi).
- **4.2 · Büyük ölçüm** (29 Kasım'dan; `arsiv/teshis/faz5_3_buyuk_olcum_2026-11-28/`): duman koşusu tamam (20 hücre × kol bileşimi, tohum 1003, kısa pencere; notu `beklenti.md`'nin sonunda). Hatasız; Babel ve kâhin teşhis (c)'nin dumanıyla altıda altı birebir; aletin sarmalayıcıları yeni sürümü değiştirmiyor (aletsiz düz koşuyla birebir); K0 için alete kayda kod özetleri yazan bir ek yapıldı (`kalibrasyon/kayip_anatomisi.py`); hesap betiğinin tanımları `18` §1.1'in sayılarını birebir veriyor. **Ölçüm tamam** (29 Kasım 18:57 – 30 Kasım 18:34; 160 koşu, 20 adımın hepsi temiz; `sonuc.md`). Birincilde tam 0,731 ↔ Babel 0,663: +0,067, 8/8 (K1 tuttu); fark-içinde-fark +0,048, 6/8 (K2 tuttu); katman kapalı 0,732, kapı −0,001 (K3 tutmadı); yedi koruma ölçütü tuttu (K4). Hüküm: fark var, karıştırmaya özgü mekanizmaya bağlanamadı. Kazanç çekirdekten geliyor; katman çalışıyor (koşu başına ~1 080 bağ son çareye düşüyor), açlığı, bekletmeyi, sessiz dönemi ve p99'u iyileştiriyor ama açık dönemdeki teslimi değiştirmiyor. Beklentinin yazılı sonraki adımı (katmanın kendi payını güçlendirmek) 30 Kasım kararımla uygulanmadı (K-254): protokol geliştirmesi durdu, sürüm bu hâliyle 5.7'ye gider; ana deneyde beklenen hüküm "fark var, karıştırmaya özgü mekanizmaya bağlanamadı".

### 1.4 · Rapor hazırlığı (29 Kasım kararım)

Büyük ölçüm makineyi ~31 sa meşgul ederken rapor hazırlığına başlanır. Rapor yazımı için bir klasör açılır (`rapor/`): rapora girecek proje bilgisi oraya yazılır, rapor oradan yararlanılarak yazılır. Önce raporun nasıl yazılacağı belirlenir (TÜBİTAK 2204-A'nın biçimi, 20 sayfanın bütçesi); sonra klasöre yalnız gerekli bilgi girer, gereksiz ve aşırı ayrıntıdan kaçınılır. Değişmeyecek bölümler (problem, simülatör ve referans dünya, rakipler, yöntem) şimdi hazırlanır; DESPARETE'nin ayrıntılı tasarımı büyük ölçümün hükmünden, sonuçlar ana deneyden sonra. Raporda yalnız güncel proje anlatılır: bugünkü rakipler (AODV-k, OLSRv2-b, Babel-a) ve referans dünya. 30 Kasım: raporda geçen her sayının türü, kaynağı ve savunması çıkarıldı, benzer çalışmaların düzenekleriyle karşılaştırıldı (rapor klasöründe; projenin belgelerine yansıyanlar `01` §8, `02` G20–G23, `06` §2, `14` §1–3, `16` [70]–[73]); ön-kaydın güç yöntemiyle 40 tohumun yeterli olduğu ön tahminle görüldü (yakalanabilen en küçük fark 0,035). 30 Kasım: rapor yazımına başlandı (K-254); özet ve anahtar kelimeler en son, bulgular ve öneriler ana deneyden sonra yazılır; yorum yalnız Sonuç ve Tartışma'da.

## 2 · Fazlar

**Faz 0 · Referans dünya ✓** (25 Eylül): `14` onaylandı (K-169), yapı paketi onaylandı (K-170; artık `arsiv/`).
**Faz 1 · Fizik ve MAC gerçekçiliği ✓** (26 Eylül): işlem kazancı · ED-CCA · ARF · yayılım gecikmesi · gerçekçi karıştırıcı · 1:1 girdiler (K-171…K-181).
**Faz 2 · Gözlem sözleşmesi v2 ✓** (26 Eylül): RSSI · kulak misafiri · kanal doluluğu · PHY hatası · kendi GPS/INS (K-172, K-179, K-180).
**Faz 3 · Senaryo eksenleri ✓** (26 Eylül): düğüm kaybı · trafik yoğunluğu · enerji (K-180, K-182).
**Faz 4 · Yeniden kalibrasyon ve doğrulama ✓** (8 Ekim, K-221): çalışma noktası (alan 33 km, N 40, karıştırıcı rejimi ve birincil hücre; K-185…K-188) · doğrulama (Li, Bianchi, PER eğrileri, kâhin; K-187) · taban protokollerin U1'i ve donması (K-218, K-224) · köken defteri, kapsam ilanı ve R (K-203…K-220, K-224) · doğrulama listesi ve bütçe (K-219, K-226).
**Faz 4b · Yeni rakipler ✓** (K-250): §1.1.

### Faz 5 · DESPARETE (şimdiki faz; plan §1.2, durum §1, kayıt §1.3)

Kural (K-222, denetim D-08): her karıştırma mekanizmasının ablasyon bayrağı ve önceden yazılı beklentisi olur; ölçüm geliştirme tohumlarında (1003–1010), birincil hücrede, dayanıklılık hücresinde (10 s açık · 20 s sessiz; zaman sabitleri tek çizelgeye ayarlanmasın) ve bir yer karıştırıcılı ailede yapılır; ölçüt birincilde `PDR_açık` artışı ve karıştırıcısız kolda zarar yok. Yeni tasarımda bu, Aşama 4'ün tek büyük ölçümüdür. K-228'in aday mekanizma listesi ve sırası K-252 ile kalktı (listesi önceki hâlin §2'sinde).

### Faz 6 · Ön-kayıt ve mühür (tarih 5-3'ten sonra yazılır)

δ için gürültü ölçümü (AODV · OLSRv2 · Babel × 20 tohum 1100–1119, birincil hücre) · yer–hava ortamının duyarlılığı (banliyö ↔ açık arazi, K-242) · **iki kapsam seçiminin duyarlılığı** — düğüm sayısı (40, referans dünyada duyarlılığı ölçülmedi; `14` §3) ve bağ uzunluğu (modelin ~9–10 km'lik bağı sahada ölçülenlerin üstünde, `01` §8; ek kurulum kaybıyla kısalan bağlar, alan ve karıştırıcı aynı ölçütle yeniden seçilerek). 30 Kasım kararım: ölçüm kısa sürerse ölçülür ve sonuçları rapora girer, uzun sürerse kapsam beyanıyla yazılır. **2 Aralık (K-259): ölçülür** — N 20 · 60; alımda ek kayıp 6 · 12 dB; her ayarda alan ve karıştırıcı gücü aynı ölçütle; Babel ve DESPARETE; birincil hücre; 1200–1207; ~17 sa koşu. Beş ayar (referans aynı tohumlarla yeniden koşulur) × iki kol = 10 adım; alan ve gücün kalibrasyonu yalnız kâhin grafiğiyle, ~1–2 sa; beklenti `arsiv/teshis/faz6_duyarlilik_2026-12-02/beklenti.md` (30 Kasım'ın kaba kestirimi referanssız ~8 adım, ~10–12 sa idi) · güç benzetimi ve tohum sayısı · ön-kayıdın kesinleşmesi (`06`): birincil metrik (KR-2 kapandı: yalnız telemetri, K-257), hipotezler (Aile 1 yalnız H1.1, K-258), Aile 3 kolları, çekirdek matris, durdurma kuralı, fark-içinde-fark eşiği · pencere üçlüsü (ısınma · ölçüm bitişi · koşu bitişi; SINANMAMIŞ 3) · ana deneyin penceresinde R ve DUYARSIZ hükümlerinin yeniden okunması (δ koşularından, denetim D-03) · uzun bağlarda slot zamanlamasının duyarlılığı (D-11) · kâhinin 96 sönümleme örneğiyle yakınsaması (D-15) · Rician K ekseninin keşifsel tekrarı (6 · 15 dB, K-215) · U2–U4'ün kalanı (OLSRv2 ve Babel; U3'ün oranları 5.7'de ölçüldü, K-256; `06` §9) · **mühür**. (`06` H1.3'ün aldatıcı ↔ sürekli maddesi H1.3'le birlikte kalktı, K-258.)

### Faz 7 · Ana deney ve yazım (mühürden sonra – 19 Aralık)

Ana deney 40 tohum (birincil hücre ve ikizi + dayanıklılık hücresi + Aile 3 kolları; Aile 1 birincilin verisiyle, ek hücresiz, K-258; keşifsel eksenler az tohumla); ana deneyi tek seferde değil parça parça koşma planım var, ana deneye geçilirken yazılır (30 Kasım) · rapor hazırlığı 29 Kasım'dan (§1.4), sonuç bölümleri ana deneyden sonra · simülasyonun görselleştirilmesi · jüri soru bankası · TÜBİTAK biçim gereklilikleri.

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
| Faz 5-3 Aşama 4 · büyük geliştirme ölçümü (beklenti `arsiv/teshis/faz5_3_buyuk_olcum_2026-11-28/beklenti.md`) | 160 | ölçüldü: adımların toplamı 23,5 sa, 5 parti (tahmin ~31 sa); 5.7'nin U1 ve U3'ü ayrıca |
| Faz 6: δ gürültüsü (3 taban × 20) · pencere üçlüsü · tam pencere R ve DUYARSIZ'ların yeniden okunması · Rician 6 · 15 dB · kâhin 96 örnek | ~200 | ~45 sa |
| Faz 6: iki kapsam duyarlılığı (K-259; beklenti `arsiv/teshis/faz6_duyarlilik_2026-12-02/beklenti.md`): beş ayar × Babel ve DESPARETE × 8 tohum (1200–1207); alan ve gücün kalibrasyonu ayrıca | 80 | ~17 sa, üç partide (+ kalibrasyon ~1–2 sa) |
| Faz 7: birincil 5 kol × 40 · karıştırıcısız ikiz 5 × 40 · dayanıklılık hücresi 5 × 40 · Aile 3 (≤ 3 kol × 40); Aile 1'in ek hücresi yok (K-258) | ~720 | kabaca ~130 sa (Aile 1'in iki hücresi ~60 sa tutuyordu) |

Faz 7'nin hesabı mühürden hemen sonra başlar; yazım hesapla paralel yürür.

## 4 · Riskler

- **Hedef tutmazsa:** büyük ölçümün hükmü ve sonraki adımı beklentide önceden yazılı (ilk kaldıraç kurtarma, `18` §2.5). Ana deneyde mekanizmalar kazanç göstermezse negatif sonuç raporlanır; neden çalışmadığı ölçülür.
- **Yapay zekâ kullanımı:** TÜBİTAK'ın Üretken Yapay Zekâ Rehberi önemli ölçüde kullanımın beyanını istiyor; beyanın metni benimdir.
- **Takvim ve hesap:** Aralık başında ~1 hafta tampon. Düşme sırası (önceden yazıldı, K-222): keşifsel eksenler (20 tohumla yetinilir: Rician 6 · 15 dB, eşler arası, hava eşlik) → görselleştirmenin zenginliği → Aile 3 kol sayısı (en çok 3) → dayanıklılık hücresi 20 tohuma. Güç benzetimi n > 40 isterse dayanıklılık hücresi düşer (Aile 1'in ek hücresi K-258'le kalktı). Korunanlar: birincil hücre ve karıştırıcısız ikizi, üç taban protokol, DESPARETE, 40 tohum.
- **Tek makine:** her ölçümden sonra commit + push (denetim D-05); kesintide uzun kuyruk biten adımları atlayarak sürer.

## 5 · Gelecek çalışma olarak beyan edilecekler

Komutların yönlendirilmesi · iki geçit · ~2 000 s'lik uzun koşu · protokol farkında karıştırıcı · GPS karıştırması ve aldatması · RTS/CTS · OFDM telsizler · derin öğrenme · GPSR · gerçek RF/SDR/uçuş testi · karıştırıcı gücünün taranması ve aynı ortalama güçte darbeli ↔ sürekli karşılaştırma (Aile 1'in H1.2 ve H1.3'ü, K-258).
