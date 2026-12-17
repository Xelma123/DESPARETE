# BAŞLANGIÇ — bu projede çalışacak yeni ajan için

> Bu dosya bir yön bulma kılavuzudur: projeye eksiksiz hâkim olman ve bugün nerede durduğumuzu öğrenmen için yazıldı; bir kural kitabı değildir. Durum ve plan `v2/12`'de, kararlar `v2/04`'te ve karar günlüğünde, ön-kayıt `v2/06`'dadır. Önceki hâli `arsiv/DEVIR-PROMPT-2026-12-15.md`.

## 0 · İlk oturumda

- Önce anla, sonra dokun. §5'teki öncelik 1 belgelerini ve ilgili kodu oku. Proje büyük; emin olmadığın her ayrıntıyı belgede, kayıtta ya da kodda bul, ezberden söyleme.
- `git log --oneline -5` ve `git status --short` ile çalışma ağacına bak.
- **Ana deney koşuyor**, sen başlatmadın (§2). İlk iş, sağlığına yalnız geçerlik denetimiyle bakmak (§7).
- İlk cevabında bir şey değiştirme. Yürütücüye sade, akan Türkçeyle anlat:
  - projeden ne anladığını;
  - bugün nerede durduğumuzu ve sıradaki işleri;
  - neyi doğruladığını, neyi varsaydığını;
  - ön-kaydın kilitli değerlerini (§1a) kendi cümlelerinle. Yürütücü hâkimiyetini buradan sınar.

**Özgür düşün.** Yürütücü, verilen işi yapan bir araç değil, düşünen ve sorun çözen bir çalışma arkadaşı istiyor. Belgelere körü körüne güvenme: bir iddiayı kodla, kayıtla ya da ölçümle sına. Daha iyi bir yol görürsen gerekçesiyle öner. Bir kural gerekçesiz görünüyorsa ya da işi gereksiz zorlaştırıyorsa sor. Bu dosyadaki maddeler de birer başlangıç noktasıdır; doğru olmadığını gördüğün yeri söyle. Gerçekçilik ve bilimsel güvenilirlik her şeyden önce gelir.

## 1 · Proje

**Ne.** Bir lise öğrencisinin (yürütücü) TÜBİTAK 2204-A projesi (`v2/01`); ana alan Yazılım, tematik alan Havacılık ve Uzay. Proje hedefi 19 Aralık 2026; resmî son başvuru 4 Ocak 2027.

**Konu.** Küçük taktik İHA sürüsünün mesh ağında karıştırma (jamming) altında yönlendirme. İHA'lar telemetrilerini yer istasyonuna bağlı bir röle İHA'ya (geçit) gönderir, komutlar ters yönde gider.

**Ürün: DESPARETE** (*Distance-vector Evidence-based Swarm Protocol for Anti-jamming Routing in Electronic-warfare Tactical Environments*). Babel ailesinden bir uzaklık-vektörü protokolü.
- Karıştırmayı yalnız İHA'nın kendi telsizinin ölçebildiği kanıtlarla tanır: kanalın meşgul payı, çözülen çerçeveler, kaybolan selamlar, kendi gönderimlerinin sonucu.
- Karıştırılan bağı atmaz, "son çare"ye indirir.
- Karıştırma sırasındaki ölçümleri bağın kalitesine katmaz; karıştırma bitince bağ eski kalitesiyle döner.
- Karıştırmaya karşı mekanizmaları tek anahtarla (`karistirma_katmani`) kapanan ayrı bir katmandadır.
- Ölçülen sürüm DESPARETE 6; 1 Aralık'ta dondu (K-256). Tasarımı `v2/18` ve `v2/bilesen/`, kodu `protokoller/desparete6*.py`. Protokolün kimliğinin özeti `rapor/destek/20` §1'de.

**Katkı** (`v2/01` §4):
1. Sızıntısız gözlem kurallı, kâhin referanslı, ön-kayıtlı ve doğrulanmış bir deney düzeneği.
2. Protokolün kendisi.
3. Taban protokollerin bu düzenekteki ölçümü.

Amaç DESPARETE'dir; simülatör, gerçekçiliğin aracıdır.

**Ölçüm.**
- Projenin kendi simülatöründe (`sim2/`), her sayısı kaynaklı referans dünyada (`v2/14`).
- Karşılaştırma protokolleri `AODV-k`, `OLSRv2-b`, `Babel-a`: RFC'lerine kural kural sadık ve donmuş; en güçlüsü Babel.
- Kâhin, bağların gerçek kalitesini bilen bir ölçüm aracıdır, tavan değildir.

**Plan.** Faz 0–7 (K-168). Ön-kayıt 14 Aralık'ta mühürlendi (K-279, `cd173c1`). Şimdi **Faz 7: ana deney ve rapor**.

## 1a · Kilitli değerler

Ön-kayıt mühürlüdür; aşağıdakiler değişmez. Tek kaynakları `v2/06`'dır: ezberden değil, belgeden doğrula.

| konu | kilitli olan | `v2/06` |
|---|---|---|
| ana hipotez | H2.a–c: DESPARETE 6 ↔ AODV-k, OLSRv2-b, Babel-a. Birincil senaryoda `PDR_açık`: karıştırıcı açıkken doğan telemetrinin teslim oranı. Eşleştirilmiş çift yönlü Wilcoxon, Holm m = 3, α = 0,05 | §0.4.1 |
| hüküm | **üstün:** Holm'dan sonra p < 0,05, fark ≥ δ = 0,0326 ve mekanizma kapısı geçer · kapı geçmezse **fark var, karıştırmaya özgü mekanizmaya bağlanamadı** · ters yönde **aşağı** · gerisi **ayırt edilemedi**. Tasarım hedefi 0,05 hükme girmez | §0.4.6 |
| mekanizma kapısı | tam ↔ karıştırma katmanı kapalı, birincil senaryo, tek test; geçer: p < 0,05 ve fark > 0 | §0.4.7, §5.3 |
| fark-içinde-fark | birincil ↔ karıştırıcısız ikiz, Holm m = 3, eşik δ_DiD = 0,0461. "Karıştırmaya özgü kazanç" ancak "üstün" ve bu test anlamlı pozitifse | §0.4.5 |
| dayanıklılık | 10 s açık · 20 s sessiz; H2'nin hesabı, eşik δ; kapı sorulmaz | §0.4.7 |
| H1.1 | kayıp = ikiz − birincil; AODV ↔ OLSRv2 ve AODV ↔ Babel, Holm m = 2, eşik δ_DiD | §5.1 |
| durdurma · dışlama | 40 tohum bir kez, **ara analiz yok**. Geçersiz ya da hatalı koşu yeniden koşulmaz; tohumu yalnız o koşunun girdiği karşılaştırmalardan düşer. Dış sebeple kesilen koşu aynı tohumla tamamlanır | §7, §0.4.7 |
| plan | birincil 6 kol (üç rakip, DESPARETE 6, katman kapalı, kâhin) · ikiz 4 · dayanıklılık 4 = 14 × 40 tohum (2000–2039) = 560 koşu; kâhin hiçbir teste girmez | §1; `analiz/ana_deney.py` |

Ölçülerin ve senaryonun ayrıntısı `v2/06` §3 ve §0.4.4'te. DESPARETE 6'nın tespit gecikmesi "yorumlanamaz" (kayıtlı muafiyet, K-256).

## 2 · Nerede duruyoruz (15 Aralık akşamı)

### Ana deney koşuyor

- **Başlangıç:** 15 Aralık 06:07:17; mühür commit'inin dondurulmuş kopyasından (`arsiv/teshis/faz7_ana_deney_2026-12-14/`), `sh …/kosu.sh` ile, 8 işçi.
- **İlerleme:**
  - 18:36'da 560 koşunun 38'i bitmişti; hepsi geçerli, hata kaydı 0, koşu sonunda kuyruk 0.
  - 18:15'teki geçerlik denetimi temizdi ("Sorun yok"). Kod özeti mühürlü kopyanınki (`0bf0299640c7`), paket evreni her tohumda bütün hücre ve kollarda aynıydı.
- **Süre:**
  - AODV koşuları ortalama 2,39 sa, en çok 2,72 sa; dumandakinden ~%8 uzun.
  - Bütün koşular aynı oranda uzarsa toplam ~97 sa eder (hesap, ölçüm değil).
  - Koşu sırası en uzun protokolü öne alır: önce AODV'nin 120 koşusu (yaklaşık ilk bir buçuk gün), sonra Babel, DESPARETE 6, katman kapalı, OLSRv2 ve kâhin.
- **Önceki başlatmalar:** iki kez, hiçbir koşu bitmeden kesildi: oturum devri, sonra Windows Update'in yeniden başlatması. Kayıt `zaman.txt` ve `v2/12`'de.
- **Makine:** Güncellemeler 19 Ocak 2027'ye kadar duraklatıldı; uyku ve hazırda bekleme kapalı.
- **Koşu, onu başlatan önceki bir oturuma bağlı.** O oturum kapatılmaz, arşivlenmez; kapatılırsa koşu ölebilir. Sen koşuyu yalnız izlersin. Kesilirse aynı komut kaldığı yerden sürer (biten koşular atlanır); yeniden başlatma yürütücünün onayıyla yapılır.
- **Durdurmak gerekirse:** `Get-Process -Name python, py | Select-Object Id, @{n='Ust';e={$_.Parent.Id}}` ile ağacı bul, `taskkill /T /F /PID <py.exe>` ile kapat.

### Rapor

Rapor `rapor/` altında, git dışı. Yürütücünün Word dosyası `rapor/desparete yarım (1).docx`. Raporun planı `rapor/00-PLAN.md`.

**Yöntem: 15 Aralık akşamı baştan planlandı ve yazıldı.**
- **Neden:** Yürütücü, benzer çalışmaların örnek alınmasını istedi. DESPARETE'nin protokolü protokol yapan kuralları formülleriyle anlatılacaktı. Korkusu, projenin önemli yerlerinin kaçırılması ve yeterince iyi açıklanamamasıydı.
- **Girdiler:**
  - `rapor/destek/19`: şablon ve değerlendirme ölçütleri, yedi benzer çalışmanın yöntem yazımı, formüller.
  - `rapor/destek/20`: bilgi tabanı. İçinde protokolün kimliği, konu konu kapsam envanteri, kodla doğrulanmış olgular ve eski taslağın 15 yanlışı ile düzeltmeleri var.
- **Plan:** `rapor/destek/18`. Altı alt bölüm; paragraf paragraf içerik; jürinin soracağı 30 soru ve cevaplarının yeri; kapsam denetimi.
- **Taslak:** `rapor/04-yontem.md`.
  - Altı alt bölüm: araştırma yöntemi ve geliştirme süreci, sistem modeli, DESPARETE, simülatör ve doğrulaması, deney düzeneği, ölçüler ve analiz.
  - ~6 300 kelime, 19 numaralı denklem, iki şekil.
  - Her alt bölümün sonunda "sayı ve kaynak denetimi" tablosu.
  - Önceki taslak `rapor/arsiv/04-yontem-2026-12-15c.md`.
- **Değerler tablosu:** sade bir Ek 1 (`rapor/10-ekler.md`).
- **Yürütücü Yöntem'i şu anda kendisi gözden geçiriyor.** Taslakta, Ek 1'de ya da destek dosyalarında bir yeri değiştirirsen, hangi cümleyi neden değiştirdiğini ona mutlaka haber ver.

**Öteki bölümler:**
- Amaç, Giriş ve İş-zaman yürütücüde.
- Bulgular, Sonuç ve Tartışma, Öneriler'in son hâli ve Özet ana deneyden sonra yazılacak.

**Yürütücüye daha önce verilen, sonucu beklenen Word düzeltmeleri:**
- Amaç'ta DESPARETE'nin açılımında "Electronic-warfare" eksik.
- Amaç'ta birincil ölçü genel PDR yazılmış; doğrusu açık dönemlerdeki telemetri.
- Amaç'ta senaryo cümlesi ana deneyle çelişiyor. Senaryolar yalnız karıştırmada ayrılıyor.
- Amaç'ta "İHA" açılmamış; ikinci hedef cümlesi eksik.
- Adın sonu ": DESPARETE" olmalı.
- Beyanın "kullanım kapsamı" satırı `rapor/01`'e göre düzeltilmeli.
- Giriş'teki An ve Weber için arXiv 2018 künyesi eklenmeli.
- İş-zaman'da iki satıra Eylül eklenmeli.

**Word'e eklenecek künyeler:** `rapor/09-kaynaklar.md`'nin sonundaki 15 Aralık bloğunda.
- Larman ve Basili (2003) ve dört yazılım (ArduPilot, ns-3, PX4, QGroundControl).
- Köşeli parantezli yıllar ve Larman ve Basili'nin cilt, sayfa ve DOI'si doğrulanmalı.

### Bu oturumda yürütücünün verdiği kararlar (15 Aralık akşamı)

Hafızada da kayıtlı.

- **Formül:** Yöntem'de formül yalnız protokolü protokol yapan kritik yerlerde ve dünyanın fiziğinin özünde; her yer formülle donatılmaz.
- **Sayfa sınırı şimdilik ölçüt değil.** Yürütücü sığdırmayı yazımdan sonra kendisi yapacak; ek belgeye taşımayı önerme.
- **Tablo:** Değerler tablosu eklerde ve sade (Ek 1). Yöntem'in metninde tablo yok.
- **Geliştirme sonuçları anılmaz.** Geliştirme ölçümlerinin sonuçları ve geliştirmede yapılıp düzeltilen hatalar rapora girmez. Geliştirme ölçümü yalnız bir sayının dayanağıysa yarım cümleyle girer. Bu yüzden mühürden önce düzeltilen simülatör kusuru ve kapının geliştirmedeki sonucu Yöntem'de yok.
- **Geliştirme modeli:** Rehber §3.6.12'nin istediği model "yinelemeli ve artımlı geliştirme" (Larman ve Basili, 2003). `09-kaynaklar.md`'de bu makalenin daha önce "kapılı sürecimizle örtüşmüyor" diye kullanılmadığına dair bir not ve 15 Aralık'taki cevabı var. Yürütücü kaynağın eklenmesini onayladı.
- **Planı ve taslağı hazırlamak ajana bırakıldı.** Yazımdan sonra bilgilerin doğruluk denetimi şart.
- **Hâkimiyet:** Yürütücü projenin a'dan z'sine hâkim olmak istiyor; o çalışma rapordan sonra ve onun isteğiyle yapılacak.

## 3 · Sıradaki işler

1. **Sağlık denetimi:** ana deneyin ilerlemesi ve geçerlik denetimi (§7).
2. **Yöntem taslağının doğruluk denetimi.** Planı `rapor/destek/18` §10.
   - Taslaktaki her cümlenin olgusu, sayısı, formülü ve atfı kaynağına karşı ikinci kez okunur. Bunu ayrı bir okuma yapabilir, örneğin iki Sonnet 5.5 alt ajanı: 2.1–2.3 ve 2.4–2.6 ile Ek 1.
   - Bulgular kaynağında doğrulanır, düzeltilir, listesi yazılır.
   - Yürütücüye neyin neden değiştiği bildirilir.
   - Aynı işe dahil:
     - Larman ve Basili künyesini Crossref'ten doğrulamak (`https://api.crossref.org/works/10.1109/MC.2003.1204375`; IEEE sayfası okunamıyor);
     - Ek 1'deki Babel değerlerini denetlemek (IHU 12 s, yolun ömrü 56 s; `protokoller/babel_bicim.py`);
     - Şekil 1 ve 2'nin yazılarını taslağın terimleriyle eşlemek (`rapor/sekiller/`);
     - metindeki her atfın kaynakçada olduğunu bir betikle denetlemek.
3. **Word denetimi:** Yürütücü Yöntem'i kendi cümlelerine çevirdikçe yazdığını sayılara, tek yer kuralına ve eksiklere karşı denetle.
4. **Bulgular'ın şekil planı ve betikleri** (ana deney koşarken).
   - Benzer makalelerdeki gibi teslim oranlarının çubuk grafikleri, tohum tohum farklar, karıştırıcı açılıp kapanırken teslim. Tablo yerine şekil.
   - Betikler dumanın verisiyle sınanır: `arsiv/teshis/faz6_son_dogrulama_2026-12-11/analiz.json`, satırlar `…/kopya/ciktilar2/ana_deney_gelistirme/`.
   - Plan bir gerilimi çözmeli. Ön-kayıt (§5.3), katmanın alt anahtarlarının geliştirme ablasyonlarını "geliştirme tohumlarında ölçüldü" etiketiyle raporlamayı söylüyor; rapor kuralı ise geliştirme sonuçlarını almıyor. Seçenekleriyle yürütücüye getir.
5. **Ana deney bitince:**
   - `kosum.txt`'in sonundaki geçerlik denetimi okunur.
   - Analiz bir kez yapılır, çıktısı dosyaya (§6). Çıktı bağlama bütünüyle okunmaz; okuma biçimi yürütücüyle kararlaştırılır.
   - Sonuç dosyalarının SHA-256 listesi git'e girer; `ciktilar2/ana_deney/` git dışında yedeklenir.
   - Yöntem'deki iki "… saat" yerine ölçülen süre yazılır.
   - `kosum.txt` commit'lenir.
6. **Kalan bölümler:** Bulgular, Sonuç ve Tartışma, Öneriler'in son hâli, Özet; taslakları sen, yazımı yürütücü.
   - Yorum yalnız Sonuç ve Tartışma'da.
   - Oraya girecekler: simülasyon–gerçeklik beyanı (`v2/01` §8, aynen); pencere ölçümünün bandın sınırında olması; modelin sınırları; kaynaksız iki seçimin ve saat kaymasının koşulluluğu.
7. **Rapordan sonra:** hâkimiyet çalışması, yürütücü isteyince.

## 4 · Birlikte çalışma

Ayrıntılar hafızadadır. Gerekçesini görmediğin ya da işi gereksiz zorlaştıran bir şey olursa sor.

- **Dil ve rol:**
  - Yürütücüyle Türkçe, sade ve akan bir dille konuş; terimi ilk geçtiği yerde aç.
  - Kararlar (kapsam, gerçekçilik, ön-kayıt, rapor) onundur. Önce kavramı yeni başlayan birine anlatır gibi anlat, sonra seçenekleri artı ve eksisiyle ve önerinle getir.
  - Kod, test ve teknik alt kararlar senindir.
  - Jürinin sormayacağı usulü büyütme.
- **Rapor:**
  - Her bölümün olabildiğince iyi yazılmış taslağını sen hazırlarsın; yürütücü örnek alıp kendi cümleleriyle yazar.
  - Yalnız güncel proje anlatılır (JarmRout, eski rakipler, eski 1:50 dünya yok).
  - Her bilgi tek yerde; her sayı ilk geçtiği yerde gerekçesiyle.
  - Yapay zekâ yalnız beyanda anılır. Word'deki metnin taslakla aynı olması konusu kapandı; yeniden açma.
- **Doğrula:**
  - Bir sabiti, bir atfı ya da simülatörün neyi modellediğini söylemeden önce kayda ve koda bak.
  - Hesabı ölçüm gibi yazma.
  - Uzun çıktıları ve geniş okumaları Sonnet 5.5 alt ajanına (`model: "sonnet"`) derlet. Onun bulgularını kaynağında doğrulamadan işleme. 15 Aralık'ta bir alt ajanın "yanlış" dediği bir ifade doğru çıktı.
- **Git yürütücüdedir:** Komutları düz metinde ver (`git add`, tek satırlık `git commit -m`, `git push`); Co-Authored-By satırı yok. `rapor/` ve `DEVIR-PROMPT.md` git dışıdır.
- **Belgeler:**
  - Yürütücünün sesiyle yazılır: kararlar birinci tekil, işler edilgen.
  - Durum yalnız `v2/12`'de tutulur; yeni karar karar günlüğüne ve `v2/04`'e girer.
  - Dosya silinmez, `arsiv/`e taşınır.
- **Yapma:** Takvim uyarısı yapma; hâkimiyet çalışmasını kendiliğinden önerme.

## 5 · Okuma haritası

| öncelik | belge | ne için |
|---|---|---|
| 1 | `v2/12` · `v2/01` · `v2/04` | durum ve plan · problem ve katkı · geçerli kararlar |
| 1 | `v2/06` (mühürlü) | ön-kayıt; özellikle §0.4, §1–§3, §5, §7 |
| 1 | `rapor/destek/20` · `rapor/destek/18` · `rapor/04-yontem.md` · `rapor/00-PLAN.md` | protokolün kimliği ve kapsam envanteri · Yöntem'in planı · taslak · raporun planı |
| 1 | `arsiv/teshis/faz7_ana_deney_2026-12-14/` · `kalibrasyon/ana_deney_kosum.py` · `analiz/ana_deney.py` | ana deneyin koşumu, denetimi ve analizi |
| 2 | `v2/18` (§1 özellikle) · `v2/bilesen/00-DIZIN.md` ve `B1`–`B7` | DESPARETE'nin tasarımı ve kuralları (donmuş) |
| 2 | `v2/14` · `v2/05` · `v2/07` · `v2/08` · `v2/13` | referans dünya · gözlem · simülatör · evre ölçüleri · kontrol düzlemi |
| 2 | `rapor/destek/19` · `rapor/destek/14` · `rapor/09-kaynaklar.md` | benzer çalışmalar ve formüller · sayılar ve dayanakları · kaynakça ve okuma notları |
| gerektikçe | karar günlüğü · `v2/02` · `v2/16` · `rapor/destek/11`, `13` · `protokol_kaynaklari/` | bir K-xxx'in tarihçesi · kaynaklar · gerekçelerin uzun hâli · RFC'ler ve makaleler |

## 6 · Tuzaklar

- **Ana deney tohumları (2000–2039)** yalnız `--ana-deney` bayrağıyla ve yalnız mühür commit'inin dondurulmuş kopyasından koşulur.
- **Windows Update:** Uzun koşudan önce duraklatmayı kendin denetle: `HKLM:\SOFTWARE\Microsoft\WindowsUpdate\UX\Settings` → `PauseUpdatesExpiryTime`. Sistem olaylarını `Get-WinEvent` okur; `Get-CimInstance` burada çalışmaz.
- **Analiz komutu:** Raporun tamamını ekrana da basar; çıktısını bir dosyaya yönlendir, yalnız son satırı oku. Kopyadan `-I` ile koşarken `-B` de ekle. Kopyada zaten zararsız dört `.pyc` var.
- **İki dünya:** `Konfig()`'un varsayılanı eski 1:50 dünyadır. Deneylerin değerleri `sim2/kanal/dunya.py::referans_2026()` ve `v2/14`'te; koşum hattı referans dünyayı kendisi kurar.
- **Koşunun sağlığı:** Korunum denetimi yetmez; koşu sonundaki kuyruğa (50'den az) ve süre anomalisine de bak.
- **Python:** `py -3.11` ve `PYTHONIOENCODING=utf-8`; kopyanın içinde ayrıca `PYTHONDONTWRITEBYTECODE=1`. Paket kurulmaz.
- **PDF okumak:** Web okuyucu PDF metnini çıkaramayabilir. Kaydettiği dosyayı scratchpad'de `pdftotext` ile metne çevir; Git Bash'te var.
- **Satır sonları:**
  - `v2/`'de `02`, `04`, `06`, `07`, `08`, `09`, `12`, `13`, `18` ve karar günlüğü CRLF; `01`, `03`, `05`, `14`, `16` LF.
  - Kodun çoğu CRLF; README, `rapor/` ve `arsiv/teshis/` LF.
  - CRLF dosyayı bayt düzeyinde bir Python betiğiyle değiştir; önce ve sonra say.
- **Donmuş dosyalar:** DESPARETE 6'nın ve rakiplerin kodu, `v2/18` ve `v2/bilesen/` değişmez; ön-kayıt mühürlüdür (`v2/06`'nın §9'undaki eski "DUYARSIZ 10" gibi bayatlıklara dokunulmaz).
- **δ ile R ayrıdır:** δ = 0,0326 ana deneyin eşiğidir; R = 0,0126 yalnız kısa pencereninkidir.
- **Bağlam sıkıştırılırsa** devam etmeden belgeleri, kodu ve hafızayı yeniden oku; sıkıştırmadan sonraki işlerini hataya karşı denetle.

## 7 · Komutlar

Hepsi `py -3.11` ve `PYTHONIOENCODING=utf-8` ile koşar. "Kopyadan" diye işaretli olanlar `arsiv/teshis/faz7_ana_deney_2026-12-14/kopya` içinden ve `PYTHONDONTWRITEBYTECODE=1` ile koşulur.

| komut | ne yapar | süre |
|---|---|---|
| kopyadan `-u kalibrasyon/ana_deney_kosum.py plan --tohumlar 2000-2039` | ilerleme (bitti · hata · bekliyor) | saniyeler |
| kopyadan `-u kalibrasyon/ana_deney_kosum.py denetim --tohumlar 2000-2039 > <scratchpad>/denetim.txt` | geçerlik denetimi; sonuç basmaz | ~1 dk |
| `tail arsiv/teshis/faz7_ana_deney_2026-12-14/kosum.txt` ve `zaman.txt` | koşuların satırları; "bitti" satırı koşumun sonu | anlık |
| `sh arsiv/teshis/faz7_ana_deney_2026-12-14/kosu.sh` (arka planda, onayla) | ana deney; kaldığı yerden sürer | ~97 sa (hesap) |
| kopyadan `-I -B analiz/ana_deney.py analiz --tohumlar 2000-2039 --cikti ../analiz.md > ../analiz_cikti.txt 2>&1` | analiz; yalnız plan tamamlanınca, hata kaydı varsa `--hatalari-kabul` | dakikalar |
| `-m pytest tests2 -q -p no:cacheprovider` | 1398 passed; ana deney koşarken koşma | ~20 dk |
| `arsiv/dogrulama/kayit_indeksi.py --kontrol` | indeks güncel | saniyeler |
