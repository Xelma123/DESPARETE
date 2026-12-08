# BAŞLANGIÇ — bu projede çalışacak yeni ajan için

> Yürütücü bu dosyayı yeni bir ajana ilk mesaj olarak verir. Güncel: 2 Aralık 2026 (Faz 6 açıldı: K-257 birincil metrik yalnız telemetri, K-258 dördüncü hipotez yalnız H1.1, K-259 iki kapsam duyarlılığı ölçülecek; KR-2'nin ölçüm aracı değişikliği kodlandı ve regresyonu temiz, yeni taban `k257`, tam takım 1336 passed; rapor malzemesi 2 Aralık'ta üç bağımsız denetimden geçti; yapay zekâ beyanı son biçiminde). Önceki: 1 Aralık 2026 (Faz 5 kapandı: 5.7, K-256, DESPARETE 6 dondu). Durum ve plan yalnız `v2/12`de tutulur; burada yalnız giriş için gereken kadarı var. Önceki sürümler `arsiv/DEVIR-PROMPT-*.md` (bir öncekisi `arsiv/DEVIR-PROMPT-2026-11-29.md`: büyük ölçümden önceki hâli).

## 0 · Bu devrin görevi

**Nerede duruyoruz (ayrıntısı `v2/12` §1):**
- **Büyük geliştirme ölçümü tamam** (29–30 Kasım; `arsiv/teshis/faz5_3_buyuk_olcum_2026-11-28/sonuc.md`): birincilde DESPARETE 6 0,731 ↔ Babel 0,663 (+0,067, 8/8; ana hedef tuttu), fark-içinde-fark +0,048, yedi koruma ölçütü tuttu; mekanizma kapısı tutmadı (katman kapalı −0,001). Hüküm: "fark var, karıştırmaya özgü mekanizmaya bağlanamadı".
- **K-254 (30 Kasım):** protokol geliştirmesi durdu; sürüm bu hâliyle 5.7'ye gitti. **K-255:** adın açılımı (Distance-vector Evidence-based Swarm Protocol for Anti-jamming Routing in Electronic-warfare Tactical Environments).
- **Faz 5.7 kapandı, DESPARETE 6 dondu** (1 Aralık, K-256; `arsiv/teshis/faz5_7_kapanis_2026-11-30/sonuc.md`): regresyon `k255` (89 vaka), U3, U1 (dokuz kâhin aşımı K-192 b ve K-248'le kayıtlı), G1ç, G2ç + G4ç geçti; G1-P'nin M4 maddesinde kayıtlı muafiyet (tespit gecikmesi "yorumlanamaz"; teşhis `arsiv/teshis/faz5_7_g1p_teshis_2026-12-01/`). `tests2/test_donma.py` DESPARETE 6'nın dokuz dosyasını bağlar; tam takım 1330 passed. **Faz 5 kapandı; sıradaki Faz 6.**
- **Rapor yazımı** (30 Kasım'dan; `rapor/`, git dışı): raporu yürütücü kendi cümleleriyle yazar; ajan bölüm bölüm yardım eder (`rapor/00-PLAN.md` §6b). Yazılanlar: alanlar, ad, beyan, Amaç; Giriş yazılıyor. Malzeme 1 Aralık'ta satır satır denetlendi: her iddianın kaynağı ve durumu `rapor/destek/13-dogrulama.md`'de.

- **2 Aralık (Faz 6 açıldı):**
  - **K-257 · KR-2 kapandı:** birincil metrik `PDR_açık` yalnız telemetri; bütün trafik ön-kayıtlı ikincil; komutlar betimleyici; gecikme tavanlı ikincil de telemetriden.
    - Ölçüm aracı değişikliği `5c15d9b`: ham listelere `dogum_akis_kimlikleri` ve `akis_siniflari`; evre sözlüğüne sınıf başına açık/sessiz oran; `analiz/satir.py::BIRINCIL_SINIF`, `donem_pdr(…, sinif=)`; `analiz/hucre.py` birincili telemetriden; `tests2/test_kr2_yon.py`.
    - K-259'un kodu (`2d19a47`): ek kayıp ayarı ve araç seçenekleri; regresyon temiz (`k257` ↔ `k259` 89/89, tam takım 1342 passed; `arsiv/teshis/faz6_duyarlilik_2026-12-02/sonuc.md` §1); yeni taban `k259`. Alan kalibrasyonu 23:37'den koşuyor; sonra güç kalibrasyonu ve 10 adım (17 sa koşudan önce yürütücüye haber ver).
    - KR-2'nin regresyonu temiz (`arsiv/teshis/faz6_kr2_yon_2026-12-02/sonuc.md`, K-257'nin ölçüm eki): `k255` ↔ `k257` 89/89 bulgusuz; iki gerçekleme tam eşit (tek çizelgeli vaka); mimari ihlalsiz; tam takım asıl ağaçta 1336 passed (kopyada 5 test eksik dosyadan kaldı). Yeni taban `k257`.
  - **K-258:** dördüncü hipotez (Aile 1) yalnız H1.1, dili "AODV ile OLSRv2 ve Babel aynı karıştırmada farklı kayıp yaşar". Ek hücre yok; H1.2 ve H1.3 gelecek çalışma. Faz 7 ~720 koşu, ~130 sa.
  - **K-259:** iki kapsam duyarlılığı ölçülecek.
    - Ayarlar: N 20 · 60; alımda ek kayıp 6 · 12 dB (`ek_alim_kaybi_db`, yeni ayar, varsayılan 0). Her ayarda alan K-188'in ölçütüyle ve karıştırıcı gücü ρ ≈ 0,173'e göre yeniden seçilir.
    - Koşular: Babel ve DESPARETE, birincil hücre, tohum 1200–1207, 10 adım ~17 sa.
    - Beklenti `arsiv/teshis/faz6_duyarlilik_2026-12-02/beklenti.md` (commit `49ebc3c`). Kod, KR-2'nin regresyonu commit'lendikten sonra yazılır.
  - **Rapor:**
    - Malzeme üç bağımsız denetimden geçti (`rapor/destek/13-dogrulama.md` §4).
    - Ek ilkesi (kullanıcı): ekler yalnız yardımcı kaynak ve görsel içindir, önemli içerik raporun içinde kalır.
    - Yöntem'deki her karar metnin içinde bir cümlelik nedeniyle yazılır; toplu liste `rapor/destek/14-sayilar-tablosu.md` §9.
    - Kullanıcı Amaç'ı ve Giriş'i yazmaya başladı (2 Aralık).
    - Rapor kararları (2 Aralık akşamı, hepsi verildi):
      - ad: *Elektronik Harp Ortamında Taktik İHA Mesh Ağları İçin Karıştırmaya Dayanıklı Yönlendirme Protokolü Tasarımı: DESPARETE* (14 kelime);
      - araştırma sorusu üç parçalı (DESPARETE artırır mı; mekanizmadan mı; üç protokol farklı mı bozulur);
      - Amaç'a ikinci *hedef* eklendi (üç protokolün bozulması); kısaltmalar Amaç'ta açılır;
      - taramanın yöntemi: kayıtlara dayanan cümle, Giriş §6'nın başında (üç aşama; yalnız okunan ve künyesi doğrulanan kaynaklar);
      - Sarı ve Seçinti (2024): tam metin aranmaz, yalnız özetten anlaşılanlar anılır.
    - Rapor malzemesi iki Haiku 5.5 denetçisiyle tarandı (2 Aralık akşamı); bulgular doğrulanıp işlendi (`rapor/destek/13-dogrulama.md` §4.7).
    - Faz 6'nın açık kararları (mekanizma kolları, "üstün"ün sayısal şartı, ortam duyarlılığının ölçümü, teknik maddeler): yürütücü zamanı gelince verir (2 Aralık); ilgili işin sırası gelince seçenekleriyle getir.
  - **Beyan son biçimi:** araç satırları şablonun biçimiyle, erişim ayıyla: "Claude, Opus 5, Ağustos 2026" · "Claude, Opus 5.5, Eylül 2026" (2 Aralık akşamı; şablon "erişim tarihi" ister; başlık şablondaki gibi "Yapay Zeka Araçları Kullanım Beyanı"); amaçta kaynak doğrulama; kapsamda yalnız APA 7 dönüşümü; insan müdahalesi cümlesi aynen; tek oturumluk modeller girmez (`rapor/01`).

**Bu devrin işleri:**
1. **Faz 6** (`v2/12` §1–2; sıra orada): KR-2'nin regresyonunun sonucu (`arsiv/teshis/faz6_kr2_yon_2026-12-02/sonuc.md`) → iki kapsam duyarlılığı (K-259: kod `ek_alim_kaybi_db`, testler, regresyon `k259`, alan ve güç kalibrasyonu, 10 adım; beklenti `arsiv/teshis/faz6_duyarlilik_2026-12-02/beklenti.md`) → δ gürültüsü (1100–1119), pencere üçlüsü, R ve DUYARSIZ'ların yeniden okunması, kâhinin 96 örnekle yakınsaması, ortam duyarlılığı (banliyö ↔ açık arazi), Rician K'nın keşifsel tekrarı, U2–U4'ün kalanı → `v2/06` §9'un açık maddeleri ("üstün"ün sayısal koşulu, güven aralığının yöntemi, kontrol yükünün ana ölçüsü, Aile 1'in testi, durdurma kuralı, Aile 3 kolları; SINANMAMIŞ = 0) → mühür. KR-2 (K-257) ve Aile 1 (K-258) kapandı. Faz 7'ye geçmeden yürütücüye haber ver; ana deneyi parça parça koşma planını anlatacak.
2. **Rapor yazımına yardım:** yürütücü bir bölümü bitirince birlikte okunur. Malzemeye yeni bir cümle eklenirken kaynağı aynı anda `13-dogrulama.md`'ye yazılır.

**Bu devrin dersi (1 Aralık):** simülatörün ya da protokolün neyi modellediği ve ne yaptığı hafızadan söylenmez; önce kod ve belge okunur, `dosya::ad` verilir. Bir çıktı sütunu, onu üreten kod okunmadan yorumlanmaz. Literatür cümlesi okuma notunun söylediğine bağlanır; `09`'daki ✓ yalnız kaynağın açıldığını gösterir.

**İş bölümü:**
- Proje, kapsam ve gerçekçilik kararları yürütücünündür.
- Seçenekleri ajan hazırlar ve sade anlatır; onaylanmış bir kararı yeniden tartışmaya açmaz. Yeni bir kanıt onu sarsıyorsa kanıtla birlikte getirir.

**İlk oturumda:** §4'teki okuma haritasını oku (belgeler ve kod birlikte); `git log --oneline -5`, `git status --short` ve kayıt indeksiyle (§6) doğrula; ilk cevabında hiçbir şeyi değiştirme. Yürütücüye Türkçe, sade ve kısa olarak projeden anladıklarını, kalan yol haritasını (5.7'nin kapanışı → Faz 6 → Faz 7) ve neyi doğrulayıp neyi varsaydığını anlat; sonra onay bekle.

## 1 · Proje

- **Ne:** bir lise öğrencisinin TÜBİTAK 2204-A projesi (Yazılım / Havacılık ve Uzay; `v2/01`). Proje hedefi 19 Aralık 2026, resmî son başvuru 4 Ocak 2027. Mühür tarihi 5-3'ten sonra yeniden yazılır. Takvim uyarısı yapma, zamana takılma.
- **Konu:** karıştırma (jamming) altındaki taktik İHA sürüsünde mesh yönlendirme. Telemetri İHA'lardan yer istasyonuna (geçit, düğüm 0) gider, komutlar ters yönde. Yer ve hava karıştırıcıları bağları bozar ya da kanalı kilitler.
- **Amaç:** projenin ürünü bu çalışmada önerilen **DESPARETE** protokolüdür. Simülatör, onu gerçek fiziğe ve saha koşullarına yakın bir ortamda rakiplerle karşılaştırmak içindir. Taban protokollerin bu koşullarda nasıl bozulduğu ikinci, bağımsız katkıdır.
- **Kıyas tabanı:** `AODV-k`, `OLSRv2-b`, `Babel-a` (RFC 8966). Üçü de donmuş (K-239, K-249). En güçlüsü Babel: 8 tohumda ikiz 0,930, birincil 0,663, dayanıklılık 0,554. Kâhin birincilde 0,779 (`v2/18` §1.1).
- **Ölçüm ortamı:** projenin kendi simülatörü `sim2/`: Python, kesikli olay; 802.11b, 1:1 referans dünya; 40 İHA, 33 km'lik alan, geçit düğüm 0.
  - Birincil hücre: formasyon, yere toplama, `derin_sizma`, sürekli karıştırıcı, 10 W, 15 s açık · 15 s sessiz.
  - Karıştırıcısız ikiz; dayanıklılık hücresi (10/20); yer karıştırıcılı aile (büyük ölçümde cephe hattı).
- **Birincil metrik:** `PDR_açık`, karıştırıcının açık dönemlerinde doğan telemetri paketlerinin (İHA'lardan geçide) teslim oranı (K-257); bütün trafik üzerinden aynı oran ön-kayıtlı ikincil, komutlar betimleyici.
  - Hedef (`v2/18` §1.1): birincilde Babel'den en az +0,05.
  - "Karıştırmaya özgü kazanç" ancak fark-içinde-fark ve mekanizma kapısıyla kurulur (`v2/06` §0.4.5).
  - Yedi koruma ölçütü: ikizde zarar yok, dayanıklılık, en kötü tohum, sessiz dönem, gecikmenin p99'u, kontrol payı, yer karıştırıcılı aile.

## 2 · Doğrulama ilkesi

- **Hiçbir şeyi doğrulamadan kesin doğru kabul etme.** Bu dosya, `v2/` belgeleri, kâğıtlar, kod yorumları, karar günlüğü ve önceki ajanların özetleri bayat ya da yanlış olabilir. Bir iddiayı kullanmadan önce kodla, ölçümle ya da birincil kaynakla doğrula; doğrulayamıyorsan varsayım diye işaretle.
- **Sabitleri bellekten değil, koddan ya da kayıttan oku.** Dünyaya bağlı sabitlerde konfig varsayılanına değil referans dünyaya bak (`sim2/kanal/dunya.py`). Referans dünyada MAC en çok 7 deneme yapar (yeniden deneme sınırı 6, K-223) ve TTL 64'tür. Konfigürasyon varsayılanı farklıdır; geçmişte iki kez yanlış sabit yazıldı.
- **Kullanıcıya söz ya da fikir atfetmeden önce kayda bak.** Belgelerdeki kararların çoğu, sunulan seçeneklerin kabulüdür.
- **Çelişkide ölç.** Belge ile kod çelişirse hangisinin yanlış olduğunu ölçerek bul. Beklenmeyen sonuçta önce sebebi ölç; parametre oynatıp sonucu tutturma.
- **Tek tohum ve duman koşusu karar girdisi değildir.** Ölçülmemiş bir şeyi bulgu diye yazma.
- **Kendi denetimin yetmez:** önemli bir aşama geçişinden önce bağımsız denetim ayrı bir oturumda yapılır. Son istem (yeni tasarımın denetimi, 28 Kasım) `arsiv/denetim/DENETIM-PROMPT-TASARIM-2026-11-28.md`; git dışı çalışma kopyası `arsiv/denetim/DENETIM-PROMPT.md`; eski istemler ve kapanışları `arsiv/denetim/`de.

## 3 · Çalışma kuralları (yürütücü kararları)

1. **Dil:** yürütücüyle Türkçe konuşulur. Yeni başlayan birine anlatır gibi sade yaz: terimi ilk geçtiği yerde aç, örnek sayı ver, kısaltma yığma. Kontrolü tek kısa soruyla yap.
2. **Git:**
   - Okuma komutları (`status`, `diff`, `log`, `show`) serbesttir. Commit, push ve dal işlemleri **yalnız yürütücüdedir**.
   - Komutu mesajın düz metninde, soru kutusundan önce ver. Her bloğa tek komut koy: `git add <dosyalar>` · `git commit -m "<tek satır>"` · `git push`.
   - Mesaj tek satırdır ve Co-Authored-By satırı taşımaz (yürütücünün commit'leri böyle).
   - "Commit ettim" denince `git log` ile doğrula. Her ölçümden sonra push.
3. **Ölçüm süreci (denetim D-05):**
   - Her sayı üretici komutuyla yazılır.
   - Sonucu ya da bir kararı etkileyen her ölçümün beklentisi (`beklenti.md`: sorular, karar kuralı, öngörüler) ölçmeden önce yazılır ve koşudan önce yürütücünün commit'iyle girer.
   - Öngörüler duman koşusundan önce yazılır. Duman notu beklentinin sonunda ayrı bir bölümdür ve ayrı commit'le girer; öngörüler ve karar kuralı değişmez.
   - Sonuç ayrı `sonuc.md`ye yazılır; beklentiye dokunulmaz. Kuraldan sonra görülenler ayrı bölümdedir ve karar girdisi değildir.
   - Sonuçtan sonra değişen bir ölçüt `v2/06` §10'a "sonuçtan sonra" diye yazılır.
4. **Tohumlar:** geliştirme 1003–1010. Ana deney tohumları 2000–2039 mühürden önce hiçbir protokolle koşulmaz.
5. **Protokoller:**
   - Protokol kâhin bilgisi göremez; yalnız `v2/05`'in sözleşmesindekini okur. `olculen_gurultu_w` karara girmez (K-227, mimari denetimi D17).
   - Bileşenin okuduğu ve okumadığı alanlar `bilesen/00-DIZIN.md`'nin "gözlemin kullanımı" tablosunda yazılır.
   - Rakipler kaynağına sadıktır, donmuştur (`tests2/test_donma.py`) ve senaryoya göre ayarlanmaz.
6. **Uzun koşu** (~30 dk üstü):
   - Süresini önceden söyle. İki ağır işi aynı anda koşma (12 mantıksal çekirdek, havuz 8 işçi). Arka plan işinden önce süreç listesine bak.
   - Uzun koşu dondurulmuş kopyadan yapılır: `py -3.11 arsiv/teshis/faz4_2026-09-26/dondur.py <klasör>/kopya`. Kopyanın commit'le birebir olduğunu `arsiv/teshis/faz4_2026-09-26/kopya_ozet.py <kopya> <commit> > <klasör>/kopya_ozet.txt` ile göster.
   - Adımlar bir kabuk betiğinde (`kosu.sh`) sırayla koşar; her adımın saati `zaman.txt`e yazılır ve her adım 8 saatin altında kalır. Makinenin uyanık kalmasını iste.
   - Önce kısa bir duman koşusuyla aleti sına; ham veriyi analizden önce diske yaz.
7. **Simülatörün davranışını değiştiren** her değişiklikten sonra regresyon ve mimari denetimi koşulur. Tam test takımı iş kapanışında koşulur.
8. **Dosyalar:** dosya silinmez; eskiyen belge `arsiv/`e (v2 belgeleri `v2/arsiv/`e) taşınır. Paket kurulmaz; indirme yürütücünün izniyle yapılır.
9. **Kararlar ve belgeler, her bilgi tek yerde:**
   - **Durum ve plan:** yalnız `v2/12`.
   - **Proje ve yöntem kararları:** `v2/kayit/KARAR-GUNLUGU.md` (K-xxx, son K-259) ve geçerli hâlleri `v2/04`. Günlüğe kayıt eklenince indeks üretilir: `py -3.11 arsiv/dogrulama/kayit_indeksi.py`.
   - **DESPARETE'nin güncel tasarımı:** bileşen kararları `v2/18`de, kuralları `v2/bilesen/`de. Değerler, bayraklar ve gözlemin kullanımı yalnız `bilesen/00-DIZIN.md`'de.
   - **Önceki tasarım:** `v2/arsiv/17-TASARIM-KARARLARI.md` (T-n) ve `v2/arsiv/kural/KK-*`. `protokoller/desparete5*.py`'nin belgesidir; 28 Kasım'da arşive taşındı.
10. **Belge üslubu:**
    - Belgeler yürütücünün kendi sesiyle yazılır: kararlar birinci tekil ("kararım"), işler edilgen ("ölçüldü").
    - "Yürütücü", "ajan", "öğrenci" ve "X şöyle dedi" kullanılmaz. Bilgi düzeyinde yazılır; emoji yok.
    - Belgelere yapay zekânın rolü yazılmaz; README'deki genel beyan yeterlidir, yeniden açma.
    - Bu yönerge ve sohbet mesajları bu kuralın dışındadır.
11. **Gerçekçilik esastır:** bir ölçütle gerçekçilik çatışırsa gerçekçi olan seçilir ve gerekçesi yazılır (K-185).
12. **Kusurun ele alınışı:**
    - Bilimsel güvenilirliği bozan zafiyet düzeltilir.
    - Savunulabilir bir seçim için simülatör sarsılmaz; her sorun bulgu diye yazılmaz.
    - Tek protokolün sonucundan sınıf yargısı kurulmaz.
13. **Yeniden tasarımda çalışma biçimi** (K-253, `v2/18` "Yöntem"):
    - **Her bileşende aynı adımlar:**
      - sorun ve ölçülmüş kanıt;
      - en az iki seçenek, bedelleriyle;
      - yürütücünün kararı: `v2/18`'in bileşen bölümüne yazılır;
      - kural kâğıdı: `v2/18`'in 17 maddelik eksiksizlik listesinin hepsi cevaplanır;
      - sade anlatım ve onay;
      - durum işaretleri ve commit komutu.
    - **Onaydan sonra işaretlenenler:** kâğıdın "Durum" satırı · `00-DIZIN`'in kâğıt tablosu (sıradaki bileşen "sırada") · `v2/18`'in durum satırı ve bileşen bölümündeki "Kâğıt" satırı · `v2/12`'nin durum satırı ve §1.3.
    - **Bağımsız denetimin kapanışı:** her bulgu kaynağından doğrulanır; karar gerektirenler (ana seçenek, kapsam) seçenekleriyle yürütücüye getirilir, teknik düzeltmeler kâğıtlara işlenir. Kapanış `arsiv/denetim/`e yazılır (örnek `DENETIM-KURAL-KAPANIS-2026-11-17.md`).
    - **Tasarım sırasında A/B yapılmaz.** Bir kararın girdisi eksikse kısa, önceden yazılı bir teşhis ölçümü yapılır (madde 3 ve 6). Örnekleri: `arsiv/teshis/faz5_3_b2_isaretler_2026-11-24/` ve `arsiv/teshis/faz5_3_b3_bag_olculeri_2026-11-25/`. Yapıları beklenti, kaydedici (`olcum.py`), saf işlevler ve sınaması (`isaret.py` · `bag.py`, `sinama/`), `kosu.sh`, `sonuc_hesap.py`, `ek_hesap.py` ve `sonuc.md`'dir. Seçim ve doğrulama yarıları kullanılır: 1003–1006 ve 1007–1010.
    - **Kâğıt yazarken** ödünç alınan kuralları birincil kaynaktan yeniden oku (ör. `protokol_kaynaklari/rfc8966_babel.txt`) ve bölüm numarasını yaz. Önceki kâğıttan kopyalama.
    - **Değerler:** her değerin kaynağını, neyi etkilediğini, küçük ve büyük olursa ne olacağını ve taranıp taranmayacağını `00-DIZIN`'e yaz.
    - **Karar istemeden önce öğret:**
      - kavramı örnek sayılarla anlat;
      - seçenekleri artı ve eksileriyle sun, önerini söyle;
      - yürütücünün kendi fikrine alan bırak.
      Zaman değerlerini sahaya göre sorgular; bir değerin kaynağını ve neyi etkilediğini söyle.
14. **Rapor hazırlığı** 29 Kasım'dan büyük ölçümle birlikte yürür (§0 B). **Hâkimiyet çalışmasını önerme** (kâğıt ve kod özetleri, jüri soru bankası): rapor yazıldıktan sonra yapılır.

## 4 · Okuma haritası

**Belgeler** (önce bunlar):

| öncelik | belge | ne için |
|---|---|---|
| 1 | `v2/12` | durum, plan, Faz 5-3'ün kaydı (§1.3), hesap bütçesi |
| 1 | `v2/18` (tamamı) | yeni tasarım: hedef ve başarı ölçütü, kısıtlar, kanıt envanteri, mimari iskelet ve sözleşme, yöntem, B1–B7'nin sorun–kanıt–seçenek–kararı, eksiksizlik listesi |
| 1 | `v2/bilesen/00-DIZIN.md` · `B1`…`B7` · `01-BUTUNLUK.md` (tamamı) | onaylı kurallar; değerler, bayraklar, gözlemin kullanımı; yedi bileşenin birlikte denetimi; Aşama 4'e kalanlar |
| 1 | `v2/04` · `v2/05` · `v2/13` | geçerli kararlar · protokolün gördüğü · protokolün yapabildiği (sözleşmeler) |
| 1 · Faz 6 için | `v2/06` (§2 tohumlar, §3 birincil telemetri, §5.1 H1.1, §9 açık maddeler, §10) · `arsiv/teshis/faz6_kr2_yon_2026-12-02/` (`beklenti.md`, `kosu.sh`, `s2_denetim.py`, `sonuc.md`) · `arsiv/teshis/faz6_duyarlilik_2026-12-02/beklenti.md` · K-257…K-259 | birincil ölçünün yön ayrımı ve regresyonu; iki kapsam duyarlılığının ayarları, okuma kuralı, öngörüleri |
| 2 · 5.7 için (kapandı) | `arsiv/teshis/faz5_7_kapanis_2026-11-30/` (`beklenti.md`, `ara_not.md`, `sonuc.md`) · `arsiv/teshis/faz5_7_g1p_teshis_2026-12-01/` · `arsiv/teshis/faz5_7_kahin_asimi_2026-12-01/` |
| 2 · büyük ölçüm (tamam) | `arsiv/teshis/faz5_3_buyuk_olcum_2026-11-28/beklenti.md` (duman notu sonunda) · aynı klasörde `kosu.sh`, `sonuc_hesap.py`, `duman/` · `v2/18` Aşama 3 madde 3 (donma) ve Aşama 4 · `v2/06` §0.4.5, §10 | büyük ölçümün hücreleri, kolları, karar kuralı ve öngörüleri; donmanın kuralı |
| 1 · rapor için | `v2/12` §1.4 · `v2/01` (§8 simülasyon–gerçeklik beyanı, rapora aynen girer) · `v2/14` · `v2/07` · `v2/16` (kaynakça, IEEE biçimi) · `README.md` (yapay zekâ kullanımı) | rapor hazırlığının kararı ve hazır malzeme |
| 2 · tasarımın denetimi | `arsiv/denetim/DENETIM-RAPORU-TASARIM-2026-11-28.md` · `DENETIM-TASARIM-KAPANIS-2026-11-28.md` | bağımsız denetimin bulguları, ikinci okuması ve kapanışı |
| 2 | `arsiv/teshis/faz5_3_b5_iletim_kaybi_2026-11-26/` (`beklenti.md`, `sonuc.md`, `ek_hesap.txt`) · `faz5_3_b6_kontrol_bedeli_2026-11-27/` · `faz5_3_b7_bekletme_2026-11-27/` · `faz5_3_butunluk_2026-11-27/` | B5–B7'nin ve bütünlük denetiminin dayandığı sayılar |
| 2 | `v2/arsiv/17-TASARIM-KARARLARI.md` · `v2/arsiv/kural/KK-00…05` | önceki tasarım (arşivde); `desparete5*`'in belgesi |
| 2 | B2 ve B3 teşhislerinin `beklenti.md` ve `sonuc.md`'si · `arsiv/teshis/faz5_3_yeni_cekirdek_2026-11-19/sonuc.md` · `faz5_3_aclik_2026-11-18/sonuc.md` · `faz5_2_rakip_cizgisi_2026-11-15/sonuc.md` | kâğıtların dayandığı ölçümler; teşhis ölçümünün nasıl yazıldığı |
| 2 | `protokol_kaynaklari/rfc8966_babel.txt` · iki araştırma notu | döngüsüzlüğün ve seçimin kaynağı; seçenekler |
| 2 | `v2/06` §0, §10 · `v2/08` | ön-kayıt (bağlayıcı hükümler, mekanizma kapısı, sonuçtan sonra değişenler) · evre metrikleri |
| 3 | `v2/01` · `v2/07` · `v2/14` · `v2/03` · `v2/02` · `v2/16` | problem ve kapsam · simülatör · referans dünya · yöntem kuralları · kaynaklar · kaynakça |
| 3 | `arsiv/denetim/` (5-2 ve kural kâğıtlarının denetimleri ve kapanışları) | önceki tasarımın neden böyle yazıldığı |
| gerektikçe | `v2/kayit/KARAR-GUNLUGU.md` | bir `K-xxx` atfının tarihçesi |

**Kod:**

| alan | dosya | ne için |
|---|---|---|
| protokol yüzeyi | `sim2/gozlem/pencere.py` · `protokol.py` · `karar.py` · `kontrol.py` | gözlem alanları (30), kancalar, `Karar` (sonraki, beklet, kopyalar, rota, beyan, niyetler), `KontrolIstegi`, `Uyandirma`, `MesajBicimi` |
| paket kararının anı | `sim2/kosum/gonderim.py` (`iletime_basla`, `vazgec`) · `kosu.py` (`_onay_penceresi`) | protokole atlama başına bir kez, geri çekilme bitip çerçeve havaya çıkarken sorulur; MAC aynı komşuya en çok 7 kez dener; vazgeçilen paket düşer (alıcı çözdüyse düşmez); önce `iletim_sonucu`, sonra `iletim_basarisiz` |
| kontrol düzlemi ve tampon | `sim2/kosum/kontrol.py` (`zamanlayicilari_kur`) · `dugum.py` | kancaların sırası; periyodik zamanlayıcının düğüm başına fazı; bekletme tamponu (64 paket, 30 s; yalnız uyanmadan sonra dökülür, K-135); kopya kuyruğu |
| çalışan örnek | `protokoller/babel.py` · `babel_bicim.py` | aynı arayüzle yazılmış Babel: selam geçmişi, FD, sıra isteği, zamanlayıcılar |
| yeni tasarımın kodu | `protokoller/desparete6.py` (kabuk: kancalar ve olay sırası) · `desparete6_bicim.py` (değerler, bayraklar) · `desparete6_komsu` · `_kanit` · `_bag` · `_yol` · `_iletim` · `_kontrol` · `_bekletme` (B1–B7) · `tests2/test_desparete6*.py` | kâğıtların kodu; birim testleri kâğıtların §13'ünden, uçtan uca sınamalar küçük test dünyasında (`tests2/test_desparete6.py`) |
| önceki tasarımlar | `protokoller/desparete5*.py` (`desparete5.py` `sonraki_atlama`) · `protokoller/desparete.py` | 5-3'ün ilk tasarımı (KK-*) · v0.4.1 (geçidin kimliği, geri iz V11) |
| bağlama | `kalibrasyon/aodv_uygunluk.py` | `_fabrika`, `PROTOKOLLER`, `DESPARETE6_PROFILLERI` (yeni tasarımın beş kolu) |
| aletler | `kalibrasyon/kahin.py` · `kayip_anatomisi.py` · `karistirma_isaretleri.py` · B3 teşhisinin `olcum.py`'si | kâhin (tavan değil) · kayıp anatomisi · karıştırma işaretleri · kaydedici örneği |
| denetim | `kalibrasyon/mimari_denetimi.py` · `regresyon_satirlari.py` · `tests2/test_donma.py` · `arsiv/dogrulama/kayit_indeksi.py` | yapı ve köken · regresyon · donmuş dosyalar · karar günlüğünün indeksi |
| analiz | `analiz/satir.py` · `hucre.py` | `PDR_açık` (birincil yalnız telemetri: `BIRINCIL_SINIF`, `donem_pdr(…, sinif=)`), ikincil metrikler, istatistik planı |
| ölçüm katmanı | `sim2/olcum/paket_defteri.py` (`ham_sozluk(akis_siniflari)`, `SinifGorunumu`) · `evre.py` (`evre_sozlugu(…, akis_siniflari=)`) | ham listeler ve satırın sınıf başına açık/sessiz dönem oranları (K-257) |
| kanalın alım gücü | `sim2/kanal/yayilim.py::yavas_kayip_db` · `karistirici.py::_kayip_db` | İHA'dan İHA'ya ve karıştırıcıdan İHA'ya bütün alımların yavaş kaybı tek kapıdan geçer (K-259'un ek kaybı buraya girer); `kalibrasyon/calisma_noktasi.py::_yaricap` yol kaybını doğrudan hesaplar (teşhis yarıçapları) |

## 5 · Bilinmesi gereken tuzaklar

- **İki dünya:** `Konfig()` varsayılanı eski 1:50 dünyadır; deneyler **referans dünyada** koşar (`referans_2026`; `--dunya referans_2026` ya da `DESPARETE_DUNYA=referans_2026`).
- **Python 3.11:** bütün komutlar `py -3.11` ile ve `PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1` ile koşar; `python` başka bir 3.12'yi açar. `Pool` kullanan betikte `if __name__ == "__main__":` gerekir.
- **Satır sonları:**
  - Depoda `core.autocrlf=true`: git LF saklar, çalışma kopyasında var olan dosyaların çoğu CRLF'dir.
  - Var olan dosyada satır sonunu koru. Çok satırlı ya da büyük değişikliği scratchpad'deki bir Python betiğiyle bayt düzeyinde yap; her değişikliğin tam bir kez uygulandığını ve `\r\n` sayısını doğrula. Edit aracı satır sonunu korur.
  - Yeni dosya LF yazılabilir; git normalleştirir. "LF will be replaced by CRLF" uyarısı zararsızdır.
- **Paket başlığına değer yazılamaz** (K-232); yazılabilen yalnız kaynak rotasıdır. Kopya eşinin kimliği ara düğüme görünmez (`v2/13` §07). Gönderenin maliyeti gibi bilgiler ancak kontrol iletisiyle gelir.
- **Kancalar:**
  - Kontrol kancaları hepsi ya da hiçbiridir; `iletim_sonucu` ve `cerceve_duyuldu` isteğe bağlıdır ve niyet döndüremez; işleri bir sonraki niyetli kancada yapılır.
  - Kendi selamı olan protokol `kosum_beaconi = False` der.
- **Sürekli karıştırıcı sınıfında `gecis_anlari` boş döner;** açılıp kapanma anı evre örneklemesiyle bulunur.
- **Aletle ölçerken birebirlik:** kaydedici ya da sarmalayıcı ekleyince satırı kaydedicisiz bir koşuyla (PDR, sayaçlar) karşılaştır. B2 ve B3 teşhislerinin duman notlarında örnekleri var.
- **Birincil ölçü telemetridir (K-257):** `analiz/satir.py::donem_sayim(…, sinif="telemetri")` yön ayrımı olmayan satırda (`ham.akis_siniflari` yok: `5c15d9b`'den önceki satırlar ve eşler arası desen) `AnalizHatasi` verir; sessizce bütün trafiğe düşmez. Eski satırlardan yalnız bütün trafik (`sinif=None`) hesaplanır.
- **Tam takım dondurulmuş kopyada koşulmaz:** iki test kopyaya alınmayan dosyaları okur (`v2/bilesen/00-DIZIN.md`, B2 teşhisinin `isaret.py`'si) ve orada kalır. Takım asıl ağaçta, kod kopyayla aynıyken koşulur (K-257'nin ölçüm eki).
- **Kâhin tavan değildir** (K-110, K-248): girişimi görmez, karıştırılan bağları bilir. Kâhin bilgisi protokole girmez.
- **Arka plan kabuğu ~9,5 sa'te kesilebilir:** uzun işi < 8 sa'lik adımlara böl; adım betiği biten adımı atlasın.
- **Gürültülü tek koşu:** kısa pencerede tek tohumun PDR'si ±0,15 oynar.
- **Mimari denetiminde "ihlal" ile "bulgu" ayrıdır:** çıkış koduna bak. Protokol yeni bir gözlem alanı okumaya başlarsa o alanın hata parametresi DUYARSIZ kalamaz (D17). RSSI'nin ve dikey konumun hatası SINANMAMIŞ'tır (`v2/04` §9).
- **Eski protokol dosyaları:** `protokoller/jarmrout*.py`, `olsr*.py`, `aomdv*.py` rakip değildir; yalnız eski regresyon vakaları için durur (kopya ve kaynak rotası yollarını yalnız JarmRout'un vakaları sınar). Belgelerde ve raporda anılmazlar (29 Kasım).
- **Bu dosya ve denetim istemleri git dışıdır** (`.gitignore`); arşiv kopyaları `arsiv/`de izlenir.
- **Bağlam sıkıştırılırsa** devam etmeden önce bu haritadaki belgeleri ve ilgili kodu yeniden oku.

## 6 · Doğrulama — referans dünyada geçerli olanlar

Bütün komutlar `py -3.11` ve `PYTHONIOENCODING=utf-8` ile koşulur.

| komut | beklenen | süre |
|---|---|---|
| `-m pytest tests2 -q` (asıl ağaçta) | `1342 passed` (2 Aralık, K-259'un 6 testiyle) | ~15–20 dk |
| `sh arsiv/teshis/faz5_3_buyuk_olcum_2026-11-28/kosu.sh parti1` … `parti5` | büyük ölçüm, dondurulmuş `kopya/`dan; biten adım atlanır | parti başına tahminen 5,3–6,8 sa |
| `arsiv/teshis/faz5_3_buyuk_olcum_2026-11-28/sonuc_hesap.py [dizin]` | beklentinin karar kuralı (K0–K6) ve hüküm; `duman/` ile kısa pencere | saniyeler |
| `kalibrasyon/mimari_denetimi.py` | ihlal 0 | < 1 dk |
| `-u kalibrasyon/regresyon_satirlari.py uret <etiket>` · `karsilastir k259 <etiket> …` | ilan edilen farklar dışında BİREBİR (taban `k259`, 89 vaka, 2 Aralık; önceki `k257`) | ~75 dk + < 1 dk |
| `arsiv/dogrulama/kayit_indeksi.py --kontrol` | indeks güncel (170 kayıt, 2 Aralık) | saniyeler |
| `arsiv/teshis/faz4_2026-09-26/dondur.py <klasör>/kopya` · `kopya_ozet.py <kopya> <commit>` | kopya commit'le birebir | dakikalar |
| `-u kalibrasyon/kayip_anatomisi.py --dunya referans_2026 [--sinif yok] --kol formasyon --protokoller <p> --tohumlar <…> --kayit <json>` | düşme sebepleri, ikincil metrikler, veri denemesinin sonucu | 8 işçide adım başına ~1–3,7 sa |
| `-u kalibrasyon/karistirma_isaretleri.py --dunya referans_2026 --sinif yok\|surekli --protokoller babel[@…] --tohumlar <…> --kayit <json>` | karıştırma işaretlerinin dağılımları; satır kayıp anatomisiyle birebir | 8 işçide adım başına ~1,8–2,1 sa |

Koşu sürelerinin bütçesi `v2/12` §3'te.
