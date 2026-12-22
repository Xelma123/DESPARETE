# BAŞLANGIÇ — bu projede çalışacak yeni ajan için

> Bu dosya bir yön bulma kılavuzudur: projeye eksiksiz hâkim olman ve bugün nerede durduğumuzu öğrenmen için yazıldı; bir kural kitabı değildir. Durum ve plan `v2/12`'de, kararlar `v2/04`'te ve karar günlüğünde, ön-kayıt `v2/06`'dadır; raporun planı ve kararları `rapor/00-PLAN.md`'de. Önceki hâli `arsiv/DEVIR-PROMPT-2026-12-15-aksam.md`.

## 0 · İlk oturumda

- **Önce anla, sonra dokun.** §5'teki öncelik 1 belgelerini ve ilgili kodu oku. Proje büyük; emin olmadığın her ayrıntıyı belgede, kayıtta ya da kodda bul, ezberden söyleme.
- **Çalışma ağacına bak:** `git log --oneline -5` ve `git status --short`.
- **Ana deney ya koşuyor ya da yeni bitmiş olacak** (§2; hesaba göre 19 Aralık 01:00–06:00 arası biter). İlk iş, sağlığına yalnız geçerlik denetimiyle bakmak (§7). Bittiyse §3 madde 4'ün sırasına geç, ama analizi koşmadan önce yürütücüye haber ver.
- **İlk cevabında bir şey değiştirme.** Yürütücüye sade, akan Türkçeyle anlat:
  - projeden ne anladığını;
  - bugün nerede durduğumuzu ve sıradaki işleri;
  - neyi doğruladığını, neyi varsaydığını;
  - ön-kaydın kilitli değerlerini (§1a) kendi cümlelerinle. Yürütücü hâkimiyetini buradan sınar.

**Özgür düşün.** Yürütücü, verilen işi yapan bir araç değil, düşünen ve sorun çözen bir çalışma arkadaşı istiyor. Belgelere körü körüne güvenme: bir iddiayı kodla, kayıtla ya da ölçümle sına. Daha iyi bir yol görürsen gerekçesiyle öner. Bir kural gerekçesiz görünüyorsa ya da işi gereksiz zorlaştırıyorsa sor. Bu dosyadaki maddeler de birer başlangıç noktasıdır; doğru olmadığını gördüğün yeri söyle. Gerçekçilik ve bilimsel güvenilirlik her şeyden önce gelir.

## 1 · Proje

**Ne.** Bir lise öğrencisinin (yürütücü) TÜBİTAK 2204-A projesi (`v2/01`); ana alan Yazılım, tematik alan Havacılık ve Uzay. Proje hedefi 19 Aralık 2026; resmî son başvuru 4 Ocak 2027.

**Konu.** Küçük taktik İHA sürüsünün mesh ağında karıştırma (jamming) altında yönlendirme. İHA'lar telemetrilerini yer istasyonuna bağlı bir röle İHA'ya (geçit) gönderir; komutlar ters yönde gider.

**Ürün: DESPARETE** (*Distance-vector Evidence-based Swarm Protocol for Anti-jamming Routing in Electronic-warfare Tactical Environments*). Babel ailesinden bir uzaklık-vektörü protokolü.
- Karıştırmayı yalnız İHA'nın kendi telsizinin ölçebildiği kanıtlarla tanır: kanalın meşgul payı (kanal kilidi), çözülen çerçevelerin düşmesi ve kaybolan selamlar (girişim), kendi gönderimlerinin yedi denemede de başarısız olması (göndericinin kanıtı).
- Karıştırılan bağı atmaz, "son çare"ye indirir.
- Karıştırma sırasındaki ölçümleri bağın maliyetine katmaz; kanıt kalkınca bağ eski maliyetiyle döner.
- Karıştırmaya karşı mekanizmaları tek anahtarla (`karistirma_katmani`) kapanan ayrı bir katmandadır; katman kapalıyken kalan çekirdek eksiksiz bir protokoldür (mekanizma kapısının dayanağı).
- Ölçülen sürüm DESPARETE 6; 1 Aralık'ta dondu (K-256), değişmez. Tasarımı `v2/18` ve `v2/bilesen/`, kodu `protokoller/desparete6*.py`. Kimliğinin özeti `rapor/destek/20` §1'de; raporda nasıl anlatıldığı `rapor/04-yontem.md` 2.3'te.

**Katkı** (`v2/01` §4):
1. Sızıntısız gözlem kurallı, kâhin referanslı, ön-kayıtlı ve doğrulanmış bir deney düzeneği.
2. Protokolün kendisi.
3. Karşılaştırma protokollerinin bu düzenekteki ölçümü.

Amaç DESPARETE'dir; simülatör, gerçekçiliğin aracıdır.

**Ölçüm.**
- Projenin kendi simülatöründe (`sim2/`), her sayısı kaynaklı referans dünyada (`v2/14`).
- Karşılaştırma protokolleri `AODV-k`, `OLSRv2-b`, `Babel-a`: RFC'lerine kural kural sadık ve donmuş; en güçlüsü Babel.
- Kâhin, bağların gerçek kalitesini bilen bir ölçüm aracıdır, tavan değildir.

**Plan.** Faz 0–7 (K-168). Ön-kayıt 14 Aralık'ta mühürlendi (K-279, `cd173c1`). Şimdi **Faz 7: ana deney ve rapor**.

**Dürüst beklenti.** Geliştirme tohumlarında DESPARETE birincil senaryoda Babel'i +0,067 geçmiş, ama katman kapatılınca teslim düşmemişti (−0,001); yeni tohumlarla yapılan duyarlılık ölçümünde referanstaki fark +0,007'ye indi. Belgelerdeki beklenti "fark var, karıştırmaya özgü mekanizmaya bağlanamadı"; "ayırt edilemedi" de olası. Yürütücü bunu biliyor ve kabul ediyor: sonuç ne çıkarsa çıksın olduğu gibi raporlanır (*"rapor rapordur illa olumlu raporlanmasına gerek yok"*).

## 1a · Kilitli değerler

Ön-kayıt mühürlüdür; aşağıdakiler değişmez. Tek kaynakları `v2/06`'dır: ezberden değil, belgeden doğrula. Hükmü veren kod `analiz/istatistik.py::hukum`, `analiz/hucre.py`, `analiz/ana_deney.py`; sabitler (δ, δ_DiD, 0,05) `analiz/ana_deney.py`'de.

| konu | kilitli olan | `v2/06` |
|---|---|---|
| ana hipotez | H2.a–c: DESPARETE 6 ↔ AODV-k, OLSRv2-b, Babel-a. Birincil senaryoda `PDR_açık`: karıştırıcı açıkken doğan telemetrinin teslim oranı. Eşleştirilmiş çift yönlü Wilcoxon, Holm m = 3, α = 0,05 | §0.4.1 |
| hüküm | **üstün:** Holm'dan sonra p < 0,05, fark ≥ δ = 0,0326 ve mekanizma kapısı geçer · kapı geçmezse **fark var, karıştırmaya özgü mekanizmaya bağlanamadı** · ters yönde **aşağı** · gerisi **ayırt edilemedi** (dışlanan etki ve ulaşılan güç yazılır). Tasarım hedefi 0,05 hükme girmez | §0.4.6 |
| mekanizma kapısı | tam ↔ karıştırma katmanı kapalı, birincil senaryo, tek test; geçer: p < 0,05 ve fark > 0 | §0.4.7, §5.3 |
| fark-içinde-fark | birincil ↔ karıştırıcısız ikiz, Holm m = 3, eşik δ_DiD = 0,0461. "Karıştırmaya özgü kazanç" ancak "üstün" ve bu test p < 0,05 ve ort. ≥ 0,0461 ile pozitifse | §0.4.5 |
| dayanıklılık | 10 s açık · 20 s kapalı; H2'nin hesabı, eşik δ; kapı sorulmaz | §0.4.7 |
| H1.1 | kayıp = ikiz − birincil; AODV ↔ OLSRv2 ve AODV ↔ Babel, Holm m = 2, eşik δ_DiD | §5.1 |
| durdurma · dışlama | 40 tohum bir kez, **ara analiz yok**. Geçersiz ya da hatalı koşu yeniden koşulmaz; tohumu yalnız o koşunun girdiği karşılaştırmalardan düşer. Dış sebeple kesilen koşu aynı tohumla tamamlanır. Geçerlik şartlarından biri: koşu sonunda kuyrukta 50'den az paket (§10, 10 Aralık satırı) | §7, §0.4.7, §10 |
| plan | birincil 6 kol (üç rakip, DESPARETE 6, katman kapalı, kâhin) · ikiz 4 · dayanıklılık 4 = 14 × 40 tohum (2000–2039) = 560 koşu; kâhin hiçbir teste girmez | §1; `analiz/ana_deney.py` |

Ölçülerin ve senaryonun ayrıntısı `v2/06` §3 ve §0.4.4'te. δ, karşılaştırma protokollerinin 1100–1119 tohumlarındaki en gürültülü eşli farkından (OLSRv2 − Babel, SD 0,103) `2 · SD / √40` ile; güç: 40 tohum 0,0365'i %80, 0,05'i %95 olasılıkla yakalar (ön-kaydın havuzu; yalnız taban çiftleriyle 0,0425 ve %90). DESPARETE 6'nın tespit gecikmesi "yorumlanamaz" (kayıtlı muafiyet, K-256).

## 2 · Nerede duruyoruz (18 Aralık 00:20)

### Ana deney

- **Başlangıç:** 15 Aralık 06:07:17; mühür commit'inin dondurulmuş kopyasından (`arsiv/teshis/faz7_ana_deney_2026-12-14/kopya/`), `sh arsiv/teshis/faz7_ana_deney_2026-12-14/kosu.sh` ile, 8 işçi. Önceki iki başlatma hiçbir koşu bitmeden kesilmişti (oturum devri; Windows Update'in yeniden başlatması); kayıt `zaman.txt` ve `v2/12`'de.
- **İlerleme (18 Aralık 00:18):** 560 koşunun 307'si bitti. Hepsi geçerli, hata kaydı 0, her koşunun sonunda kuyruk 0. Geçerlik denetimi "Sorun yok": simülatör kodunun özeti tek (`0bf0299640c7`), protokol ve kurulum özetleri tek, paket evreni 40 tohumun hepsinde bütün hücre ve kollarda aynı. Kopya mühürle birebir (191/191 dosya; zararsız 4 `.pyc`).
- **Sıra** (koşum kodu: önce protokol, sonra senaryo, sonra tohum; protokoller bir koşusu en uzun süren önde):
  1–3. AODV · birincil, dayanıklılık, ikiz: bitti.
  4–6. Babel · birincil, dayanıklılık, ikiz: bitti.
  7. DESPARETE 6 · birincil: bitti.
  8. DESPARETE 6 · dayanıklılık: 27/40 bitti, 8'i koşuyordu.
  9. DESPARETE 6 · ikiz → 10. katman kapalı DESPARETE · birincil → 11–13. OLSRv2 · birincil, dayanıklılık, ikiz → 14. kâhin · birincil (son dizi).
- **Süre:** AODV koşuları ortalama 2,45–2,66 sa (dumandakinden %10–21 uzun; sekiz ağır koşu bir aradaydı), Babel 1,04–1,36 sa ve DESPARETE ~1,07 sa (dumandakinden %2–12 kısa). Bu oranlarla toplam ~91–96 sa; **bitiş 19 Aralık 01:00–06:00** (hesap, ölçüm değil). Hesabın betiği yok; yöntem: kalan koşular dumanın koşu süreleri (`arsiv/teshis/faz6_son_dogrulama_2026-12-11/kosum.txt`) × gözlenen oran, 8 işçiye sırayla dağıtılır.
- **Makine:** 15 Aralık 02:00'deki açılıştan beri yeniden başlamadı; güncellemeler 20 Ocak 2027'ye kadar duraklatıldı; uyku ve hazırda bekletme kapalı. Kullanılabilir bellek 0,6–3,7 GB arasında oynadı (en büyük kullanıcı tarayıcı); sorun çıkmadı. Claude uygulamasının boşta duran bir Python yardımcısı da görünür (üst süreci `claude`); koşuya ait değildir.
- **Kaldığı yerden sürme** (`kalibrasyon/ana_deney_kosum.py`'nin başı):
  - Her koşu ayrı süreçte koşar ve sonucu atomik yazılır: dosya ya tamdır ya yoktur.
  - Biten koşu dosyasının varlığından bilinir. Koşum kesilirse (yeniden başlama, elektrik, süreç ölümü) aynı komut (`sh …/kosu.sh`) biten koşuları atlar, kalanları koşar. **Koşu içinde ara kayıt yoktur:** kesildiği anda süren en çok 8 koşu baştan koşulur, o kadar.
  - Hata veren koşu `<tohum>.hata.json` bırakır ve **kendiliğinden yeniden koşulmaz** (ön-kayıt: hatalı koşu yeniden koşulmaz, sebebi aranır). Hata dış bir sebeptense `--hatalari-yeniden` kaydı silmeden kenara alıp koşuyu yeniden koşar; bu karar yürütücünündür. `kosu.sh` bu bayrağı kullanmaz.
  - **Bekçi:** 6 saat boyunca hiçbir koşu bitmezse havuz kapanır, betik 3 ile çıkar (`zaman.txt`: "… cikis 3"); aynı komut kaldığı yerden sürer.
  - Yeniden başlatma yürütücünün onayıyla yapılır. Koşuyu başlatan Claude Code oturumu kapatılmaz, arşivlenmez; kapatılırsa koşu ölebilir. 15 Aralık akşamki devirde oturumda `/clear` yapıldı ve koşu sürdü.
- **Durdurmak gerekirse:** `Get-Process -Name python, py | Select-Object Id, @{n='Ust';e={$_.Parent.Id}}` ile ağacı bul (`py.exe` → havuz `python` → 8 işçi), `taskkill /T /F /PID <py.exe>` ile kapat.

### Rapor

Rapor `rapor/` altında, git dışı. Yürütücünün Word dosyası; klasördeki `rapor/desparete yarım (1).docx` 14 Aralık gecesinden ve güncel değil (yürütücü başka bir kopyada yazıyor olabilir; sor). Raporun planı `rapor/00-PLAN.md`.

- **Yöntem bitti** (`rapor/04-yontem.md`):
  - 15 Aralık akşamı benzer çalışmalar örnek alınarak yeniden planlandı (`rapor/destek/18`, girdiler `19` ve `20`) ve yazıldı (~6 900 kelime, 19 denklem).
  - 16 Aralık'ta **doğruluk denetiminden** geçti: her cümle kaynağına karşı iki ayrı okumayla okundu; 48 bulgudan 44'ü kaynağında doğrulanıp düzeltildi, 4'ü bilerek değiştirilmedi. Değişen her cümle, eski ve yeni hâli ve nedeniyle `rapor/destek/21-yontem-dogruluk-denetimi.md`'de.
  - Aynı gün yürütücünün isteğiyle **öz hâline getirildi** (raporun 20 sayfaya sığması için): ~3 300 kelime, 11 denklem, iki şekil; Word'de ~8,5 sayfa (hesap; plan bütçesi 7). Değerlerin çoğu Ek 1'de; Giriş'te anlatılan ve gelecek çalışma tekrarlanmadı; uzun, denetimli hâl `rapor/arsiv/04-yontem-2026-12-16.md`. Kısa metnin her sayısı uzun hâlde ya da Ek 1'de var ve denetimde düzeltilen ifadeler kısa hâlde de düzeltilmiş biçimleriyle duruyor (betikle sınandı). Yürütücü "Bu yeterli" dedi; son sığdırmayı Word'de kendisi yapacak.
  - Her alt bölümün sonundaki "Notlar" neyin çıkıp nereye gittiğini yazar. İki "… saat" yerine ana deneyin ölçülen süresi yazılacak (2.5'in son cümlesi).
- **Şekiller sadeleştirildi** (16 Aralık): Şekil 1 DESPARETE'nin bölümleri (`rapor/sekiller/s2_mimari.*`), Şekil 2 birincil senaryonun bir anı (`s1_senaryo.*`); alt yazıları taslaktakiyle aynı; önceki hâller `rapor/arsiv/*-2026-12-15.*`. Şekiller iç terim taşımaz, sade dille yazılır.
- **Ek 1** (`rapor/10-ekler.md`) güncellendi: metinden çıkan değerler eklendi, dayanaklar düzeltildi; Babel, AODV, OLSRv2 ve DESPARETE'nin değerleri kodla doğrulandı.
- **Kaynakça** (`rapor/09-kaynaklar.md`):
  - Larman ve Basili (2003) Crossref'le doğrulandı; dört yazılım künyesinin yılları doğrulandı (PX4 2023; ArduPilot, ns-3, QGroundControl 2026); Lakens (2022) sürüm 1.0.0.
  - D. Wu (2022) ve T. Wu (2026) artık hiçbir bölümde atıf almıyor: Word'ün kaynakçasına girmez.
  - olsrd2 ve babeld'in künyeleri aday olarak hazır (Yöntem 2.5 adlarını anıyor); eklenip eklenmeyeceği yürütücünün kararı, henüz vermedi. Eklenmezse 2.5'teki cümle adlar olmadan yazılır.
- **Yürütücü şu anda Yöntem, Giriş ve Amaç'ı Word'de kendi cümleleriyle bitiriyor.** Daha önce verilen, sonucu bilinmeyen Word düzeltmeleri:
  - Amaç: DESPARETE'nin açılımında "Electronic-warfare"; birincil ölçü genel teslim oranı değil, açık dönemlerdeki telemetri; senaryo cümlesi (senaryolar yalnız karıştırmada ayrılıyor); "İHA"nın açılımı; ikinci hedef cümlesi.
  - Adın sonu ": DESPARETE"; beyanın "kullanım kapsamı" satırı `rapor/01`'e göre; Giriş'te An ve Weber için arXiv 2018 künyesi; İş-zaman'da iki satıra Eylül.
- **Öteki bölümler:** Bulgular, Sonuç ve Tartışma, Öneriler'in son hâli ana deneyden sonra; **Özet'in taslağı yazılmaz**, onu yürütücü en son kendisi yazar.

### Bu oturumda yürütücünün verdiği kararlar (15–16 Aralık; hafızada ve `rapor/00-PLAN.md` §9–§10'da)

- **Özet:** taslağı hazırlanmaz; her şey bittikten sonra yürütücü yazar.
- **Tasarım hedefinin dili:** 0,05 raporda "tasarımda hedeflenen en küçük fark (Babel'e göre, birincil ölçüde)" diye anılır; hüküm karar eşiğine (0,0326) göre verilir, ikisi karıştırılmaz.
- **Olumsuz sonuç ve üçlü sunum:** sonuç olduğu gibi raporlanır. Yürütücünün fikri: DESPARETE aynı teslime daha az kontrol yüküyle ulaşıyorsa bu Tartışma'da bir savunmadır. Sınırı: kontrol yükü ve gecikme betimleyicidir, hipotez testi yoktur; "ayırt edilemedi" "aynı teslim" demek değildir, güven aralığının dışladığı farkla yazılır. Yürütücü "aynı"yı "yaklaşık aynı" anlamında söylemişti; raporda güven aralığıyla yazılır.
- **Yöntem'in öz hâli:** 15 Aralık'taki "sayfa sınırı şimdilik ölçüt değil" kararının yerine geçer; Yöntem 20 sayfaya sığacak biçimde öz.
- **Şekiller:** daha sade ve anlaşılır.

## 3 · Sıradaki işler

1. **Sağlık denetimi:** ana deneyin ilerlemesi ve geçerlik denetimi (§7).
2. **Word denetimi:** yürütücü bir bölümü bitirip gösterdikçe yazdığını sayılara, tek yer kuralına, terimlere (`rapor/destek/18` §7) ve eksiklere karşı denetle; bekleyen Word düzeltmelerini (§2) hatırlat.
3. **Bulgular'ın şekil planı ve betikleri** (ana deney bitmeden yapılabilir). Bu oturumda önerildi, yürütücü henüz cevap vermedi; dayatmadan bir kez sor.
   - Benzer makalelerdeki gibi teslim oranlarının çubuk grafikleri, tohum tohum farklar, karıştırıcı açılıp kapanırken teslim. Tablo yerine şekil.
   - Betikler dumanın verisiyle sınanır: `arsiv/teshis/faz6_son_dogrulama_2026-12-11/analiz.json`, satırlar `…/kopya/ciktilar2/ana_deney_gelistirme/`.
   - Planın çözmesi gereken gerilim: ön-kayıt (§5.3) katmanın alt anahtarlarının geliştirme ablasyonlarını "geliştirme tohumlarında ölçüldü" etiketiyle raporlamayı söylüyor; rapor kuralı geliştirme sonuçlarını almıyor. Seçenekleriyle yürütücüye getir.
4. **Ana deney bitince, sırayla:**
   1. `zaman.txt`'te "ana_deney bitti … cikis 0" satırı ve `kosum.txt`'in sonundaki geçerlik denetimi okunur. Çıkış 1 ise sebep `kosum.txt`'tedir; 3 ise bekçi kapatmıştır.
   2. **Koşu sonu kuyruğuna elle bakılır:** ön-kayda göre kuyrukta 50 ya da daha fazla paket kalan koşu geçersizdir, ama analiz kodu bunu yalnız "dikkat (≥ 50)" diye işaretler, kendiliğinden dışlamaz. Böyle bir koşu çıkarsa yürütücüye getir. Hata kaydı varsa sebebi aranır; analizin `--hatalari-kabul` ile koşulup koşulmayacağı yürütücünün kararıdır.
   3. **Analiz yürütücüye haber verilerek, bir kez** yapılır, çıktısı dosyaya (§7). Ekrana basılan rapor bağlama okunmaz; yalnız son satır ("yazıldı: …"). Okuma biçimi yürütücüyle kararlaştırılır: Sonnet 5.5 alt ajanının özeti, bölüm bölüm okuma, kilit sayıların betikle doğrulanması.
   4. Sonuç dosyalarının SHA-256 listesi git'e girer; `kopya/ciktilar2/ana_deney/` git dışında yedeklenir (K-278).
   5. Yöntem'in 2.5'teki "… saat"i yerine ölçülen süre yazılır (`zaman.txt`'ten).
   6. `kosum.txt` ve `zaman.txt` commit'lenir; `v2/12` güncellenir.
5. **Kalan bölümler:** Bulgular, Sonuç ve Tartışma, Öneriler'in son hâli; taslakları sen, yazımı yürütücü (Özet yok).
   - Yorum yalnız Sonuç ve Tartışma'da.
   - Oraya girecekler: simülasyon–gerçeklik beyanı (`v2/01` §8, aynen); pencere ölçümünün bandın sınırında olması; modelin sınırları (uzun Yöntem'in 2.2'sindeki sınırlar paragrafı); kaynaksız iki seçimin ve saat kaymasının koşulluluğu; kontrol yükü savunması (yürütücünün fikri, `00-PLAN` §9).
   - Bulgular'da: duyarlılık ölçümlerinin sonuçları (`v2/04` §8), ana karşılaştırmalar, kapı, fark-içinde-fark, dayanıklılık, ikincil ölçüler; bölünen iki tohum (2008, 2029) tohum tohum farklar yorumlanırken anılabilir.
6. **Rapordan sonra:** hâkimiyet çalışması, yürütücü isteyince.

## 4 · Birlikte çalışma

Ayrıntılar hafızadadır. Gerekçesini görmediğin ya da işi gereksiz zorlaştıran bir şey olursa sor.

- **Dil ve rol:**
  - Yürütücüyle Türkçe, sade ve akan bir dille konuş; terimi ilk geçtiği yerde aç.
  - Kararlar (kapsam, gerçekçilik, ön-kayıt, rapor) onundur. Önce kavramı yeni başlayan birine anlatır gibi anlat, sonra seçenekleri artı ve eksisiyle ve önerinle getir.
  - Kod, test ve teknik alt kararlar senindir.
  - Jürinin sormayacağı usulü büyütme.
- **Rapor:**
  - Her bölümün olabildiğince iyi yazılmış taslağını sen hazırlarsın; yürütücü örnek alıp kendi cümleleriyle yazar. Özet hariç.
  - Yalnız güncel proje anlatılır (JarmRout, eski rakipler, eski 1:50 dünya yok).
  - Her bilgi tek yerde; her sayı ilk geçtiği yerde gerekçesiyle; tablo yerine düzyazı ve şekil.
  - Yapay zekâ yalnız beyanda anılır. Word'deki metnin taslakla aynı olması konusu kapandı; yeniden açma.
  - Taslakta, Ek 1'de ya da destek dosyalarında bir yeri değiştirirsen hangi cümleyi neden değiştirdiğini yürütücüye mutlaka haber ver.
- **Doğrula:**
  - Bir sabiti, bir atfı ya da simülatörün neyi modellediğini söylemeden önce kayda ve koda bak.
  - Hesabı ölçüm gibi yazma.
  - Uzun çıktıları ve geniş okumaları Sonnet 5.5 alt ajanına (`model: "sonnet"`) derlet. Bulgularını kaynağında doğrulamadan işleme: 16 Aralık'taki denetimde her bulgu kaynağında açıldı; 15 Aralık'ta bir alt ajanın "yanlış" dediği bir ifade doğru çıkmıştı.
- **Git yürütücüdedir:** Komutları düz metinde ver (`git add`, tek satırlık `git commit -m`, `git push`); Co-Authored-By satırı yok. `rapor/` ve `DEVIR-PROMPT.md` git dışıdır; `arsiv/` git içindedir.
- **Belgeler:**
  - Yürütücünün sesiyle yazılır: kararlar birinci tekil, işler edilgen.
  - Durum yalnız `v2/12`'de tutulur; yeni proje kararı karar günlüğüne ve `v2/04`'e, rapor kararı `rapor/00-PLAN.md` §10'a girer.
  - Dosya silinmez, `arsiv/`e taşınır; büyük bir değişiklikten önce önceki hâl arşivlenir.
- **Yapma:** Takvim uyarısı yapma; hâkimiyet çalışmasını kendiliğinden önerme; DESPARETE'de değişiklik önerme (dondu).

## 5 · Okuma haritası

| öncelik | belge | ne için |
|---|---|---|
| 1 | `v2/12` · `v2/01` · `v2/04` | durum ve plan · problem ve katkı · geçerli kararlar |
| 1 | `v2/06` (mühürlü) | ön-kayıt; özellikle §0.4, §1–§3, §5, §7, §10 |
| 1 | `rapor/00-PLAN.md` · `rapor/04-yontem.md` · `rapor/destek/21` · `rapor/10-ekler.md` | raporun planı ve kararları · Yöntem'in öz hâli · denetimde değişenler · Ek 1 |
| 1 | `arsiv/teshis/faz7_ana_deney_2026-12-14/` · `kalibrasyon/ana_deney_kosum.py` · `analiz/ana_deney.py` | ana deneyin koşumu, denetimi ve analizi |
| 2 | `rapor/destek/20` · `rapor/arsiv/04-yontem-2026-12-16.md` | protokolün kimliği ve kodla doğrulanmış olgular · Yöntem'in uzun, denetimli hâli ve sayıların dayanak tabloları |
| 2 | `v2/18` (§1 özellikle) · `v2/bilesen/00-DIZIN.md` ve `B1`–`B7` | DESPARETE'nin tasarımı ve kuralları (donmuş) |
| 2 | `v2/14` · `v2/05` · `v2/07` · `v2/08` · `v2/13` | referans dünya · gözlem · simülatör · evre ölçüleri · kontrol düzlemi |
| 2 | `rapor/destek/18` · `19` · `14` · `rapor/09-kaynaklar.md` | Yöntem'in planı · benzer çalışmalar ve formüller · sayılar ve dayanakları · kaynakça ve okuma notları |
| gerektikçe | karar günlüğü · `v2/02` · `v2/16` · `rapor/destek/11`, `13` · `protokol_kaynaklari/` | bir K-xxx'in tarihçesi · kaynaklar · gerekçelerin uzun hâli · RFC'ler ve makaleler |

## 6 · Tuzaklar

- **Ana deney tohumları (2000–2039)** yalnız `--ana-deney` bayrağıyla ve yalnız mühür commit'inin dondurulmuş kopyasından koşulur. Kopyadan bir şey koşarken `PYTHONDONTWRITEBYTECODE=1`.
- **Ara analiz yok:** ana deney sürerken yalnız geçerlik denetimi; satırların içine (`ciktilar2/ana_deney/`) bakma, sonuç basan bir şey koşma.
- **Kuyruk şartı kodda otomatik değil** (§3 madde 4.2).
- **Windows Update:** uzun koşudan önce duraklatmayı kendin denetle: `HKLM:\SOFTWARE\Microsoft\WindowsUpdate\UX\Settings` → `PauseUpdatesExpiryTime`. Sistem olaylarını `Get-WinEvent` okur; `Get-CimInstance` burada çalışmaz (`Get-WmiObject` çalışır).
- **Analiz komutu:** raporun tamamını ekrana da basar; çıktısını bir dosyaya yönlendir, yalnız son satırı oku. Kopyadan `-I` ile koşarken `-B` de ekle. Betik çıktısını kendisi UTF-8'e çevirir, kodlama sorunu çıkmaz.
- **Kendi kısa betiklerin:** `py -3.11 -I` ortam değişkenlerini yok sayar, `PYTHONIOENCODING` işlemez; Türkçe ya da simge basan betikte `-X utf8` ekle.
- **İki dünya:** `Konfig()`'un varsayılanı eski 1:50 dünyadır. Deneylerin değerleri `sim2/kanal/dunya.py::referans_2026()` ve `v2/14`'te.
- **Koşunun sağlığı:** korunum denetimi yetmez; koşu sonundaki kuyruğa (50'den az) ve süre anomalisine de bak. AODV koşularının 2,5–3 saat sürmesi olağandır.
- **Python:** `py -3.11` (`python` başka bir projenin 3.12'sini açar) ve `PYTHONIOENCODING=utf-8`. Paket kurulmaz.
- **PDF okumak:** web okuyucu PDF metnini çıkaramayabilir; kaydedilen dosyayı scratchpad'de `pdftotext` ile metne çevir.
- **Satır sonları:**
  - `v2/`'de `02`, `04`, `06`, `07`, `08`, `09`, `12`, `13`, `18` ve karar günlüğü CRLF; `01`, `03`, `05`, `14`, `16` LF.
  - Kodun çoğu CRLF (`rapor/sekiller/*.py` dâhil); README, `arsiv/teshis/` ve `rapor/` LF, ama `rapor/00-PLAN.md` ve `rapor/09-kaynaklar.md` CRLF.
  - CRLF dosyayı bayt düzeyinde bir Python betiğiyle değiştir; önce ve sonra say. Write aracı LF yazar: CRLF bir dosyayı onunla baştan yazarsan sonra CRLF'ye çevir.
- **Donmuş dosyalar:** DESPARETE 6'nın ve rakiplerin kodu, `v2/18` ve `v2/bilesen/` değişmez; ön-kayıt mühürlüdür (`v2/06` §9'daki eski "DUYARSIZ 10" gibi bayatlıklara dokunulmaz).
- **δ ile R ayrıdır:** δ = 0,0326 ana deneyin eşiğidir; R = 0,0126 yalnız kısa pencereninkidir.
- **802.11 standardı hiç açılmadı:** "±25 ppm" gibi standarda dayanan bilgiler raporda kaynak olarak kullanılmaz.
- **Bağlam sıkıştırılırsa** devam etmeden belgeleri, kodu ve hafızayı yeniden oku; sıkıştırmadan sonraki işlerini hataya karşı denetle.

## 7 · Komutlar

Hepsi `py -3.11` ve `PYTHONIOENCODING=utf-8` ile koşar. "Kopyadan" diye işaretli olanlar `arsiv/teshis/faz7_ana_deney_2026-12-14/kopya` içinden ve `PYTHONDONTWRITEBYTECODE=1` ile koşulur.

| komut | ne yapar | süre |
|---|---|---|
| kopyadan `-u kalibrasyon/ana_deney_kosum.py plan --tohumlar 2000-2039` | ilerleme (bitti · hata · bekliyor), dizi dizi | saniyeler |
| kopyadan `-u kalibrasyon/ana_deney_kosum.py denetim --tohumlar 2000-2039 > <scratchpad>/denetim.txt` | geçerlik denetimi; sonuç basmaz, kısa bir tablo; okunabilir | ~1 dk |
| `tail arsiv/teshis/faz7_ana_deney_2026-12-14/kosum.txt` ve `zaman.txt` | koşuların satırları; "bitti … cikis N" satırı koşumun sonu | anlık |
| `grep -c ' · geçerli · ' …/kosum.txt` · `grep -c GEÇERSİZ` · `grep -c 🔴` | biten, geçersiz ve hatalı koşu sayısı | anlık |
| `sh arsiv/teshis/faz7_ana_deney_2026-12-14/kosu.sh` (arka planda, onayla) | ana deney; kaldığı yerden sürer | kalanına göre |
| kopyadan `-I -B analiz/ana_deney.py analiz --tohumlar 2000-2039 --cikti ../analiz.md > ../analiz_cikti.txt 2>&1` | analiz; yalnız plan tamamlanınca, haber vererek; hata kaydı varsa `--hatalari-kabul` (kararı yürütücünün) | dakikalar |
| `-m pytest tests2 -q -p no:cacheprovider` | 1398 passed; ana deney koşarken koşma | ~20 dk |
| `arsiv/dogrulama/kayit_indeksi.py --kontrol` | kayıt indeksi güncel | saniyeler |
