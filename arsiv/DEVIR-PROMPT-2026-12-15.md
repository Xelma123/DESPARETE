# BAŞLANGIÇ — bu projede çalışacak yeni ajan için

> Bu dosya bir yön bulma kılavuzudur: projeye hâkim olman ve bugün nerede durduğumuzu öğrenmen için yazıldı; bir kural kitabı değildir. Durum ve plan `v2/12`'de, kararlar `v2/04`'te ve karar günlüğündedir. Önceki hâli `arsiv/DEVIR-PROMPT-2026-12-14.md`.

## 0 · İlk oturumda

- §4'teki öncelik 1 belgelerini ve ilgili kodu oku. Proje büyük; emin olmadığın her ayrıntıyı belgede ya da kodda bul, ezberden söyleme.
- `git log --oneline -5` ve `git status --short` ile çalışma ağacına bak.
- **Ana deney koşuyor**, sen başlatmadın: §2'deki gibi önceki oturumun arka planında. İlk iş, onun sağlığına yalnız geçerlik denetimiyle bakmak (§6).
- İlk cevabında bir şey değiştirme. Yürütücüye Türkçe ve sade biçimde anlat: projeden ne anladığını, bugün nerede durduğumuzu, sıradaki işleri, neyi doğruladığını ve neyi varsaydığını. Ön-kaydın kilitli değerlerini (§1a) kendi cümlelerinle anlat; yürütücü hâkimiyetini buradan sınar.

Kendi düşünceni ve önerini söylemekten çekinme. Yürütücü serbest düşünen ve sorun çözen bir çalışma arkadaşı ister. Gerçekçilik ve bilimsel güvenilirlik her şeyden önce gelir.

## 1 · Proje

**Ne.** Bir lise öğrencisinin (yürütücü) TÜBİTAK 2204-A projesi (`v2/01`); Yazılım, tematik alan Havacılık ve Uzay. Proje hedefi 19 Aralık 2026; resmî son başvuru 4 Ocak 2027.

**Konu.** Küçük taktik İHA sürüsünün mesh ağında karıştırma (jamming) altında yönlendirme. İHA'lar telemetrilerini yer istasyonuna bağlı bir röle İHA'ya (geçit) gönderir, komutlar ters yönde gider.

**Ürün: DESPARETE** (*Distance-vector Evidence-based Swarm Protocol for Anti-jamming Routing in Electronic-warfare Tactical Environments*). Babel ailesinden bir uzaklık-vektörü protokolü; karıştırmayı yalnız İHA'nın kendi telsizinin ölçebildiği kanıtlarla tanır. Karıştırmaya karşı mekanizmaları tek anahtarla (`karistirma_katmani`) kapanan ayrı bir katmandadır. Ölçülen sürüm DESPARETE 6 (1 Aralık'ta dondu, K-256); tasarımı `v2/18` ve `v2/bilesen/`, kodu `protokoller/desparete6*.py`.

**Katkı** (`v2/01` §4): (1) sızıntısız gözlem kurallı, kâhin referanslı, ön-kayıtlı ve doğrulanmış bir deney düzeneği; (2) protokolün kendisi; (3) taban protokollerin bu düzenekteki ölçümü.

**Ölçüm.** Projenin kendi simülatörü (`sim2/`), kaynaklı sayılarla tanımlı referans dünya (`v2/14`). Karşılaştırma protokolleri `AODV-k`, `OLSRv2-b`, `Babel-a`: RFC'lerine sadık ve donmuş; en güçlüsü Babel. Kâhin bağların gerçek kalitesini bilen bir ölçüm aracıdır, tavan değildir.

**Plan.** Faz 0–7 (K-168). Ön-kayıt 14 Aralık'ta mühürlendi (K-279, `cd173c1`). Şimdi **Faz 7: ana deney ve rapor**.

## 1a · Kilitli değerler

Ön-kayıt mühürlüdür; aşağıdakiler değişmez. Tek kaynakları `v2/06`'dır: ezberden değil, belgeden doğrula.

| konu | kilitli olan | `v2/06` |
|---|---|---|
| ana hipotez | H2.a–c: DESPARETE 6 ↔ AODV-k, OLSRv2-b, Babel-a; birincil senaryoda `PDR_açık` (açık dönemlerde doğan telemetrinin teslim oranı); eşleştirilmiş çift yönlü Wilcoxon, Holm m = 3, α = 0,05 | §0.4.1 |
| hüküm | **üstün:** Holm'dan sonra p < 0,05, fark ≥ δ = 0,0326 ve mekanizma kapısı geçer · kapı geçmezse **fark var, karıştırmaya özgü mekanizmaya bağlanamadı** · ters yönde **aşağı** · gerisi **ayırt edilemedi**. Tasarım hedefi 0,05 hükme girmez | §0.4.6 |
| mekanizma kapısı | tam ↔ karıştırma katmanı kapalı, birincil senaryo, tek test; geçer: p < 0,05 ve fark > 0 | §0.4.7, §5.3 |
| fark-içinde-fark | birincil ↔ karıştırıcısız ikiz, Holm m = 3, eşik δ_DiD = 0,0461; "karıştırmaya özgü kazanç" ancak üstün ve bu test anlamlı pozitifse | §0.4.5 |
| dayanıklılık | 10 s açık · 20 s sessiz; H2'nin hesabı, eşik δ, kapı sorulmaz | §0.4.7 |
| H1.1 | kayıp = ikiz − birincil; AODV ↔ OLSRv2 ve AODV ↔ Babel, Holm m = 2, eşik δ_DiD | §5.1 |
| durdurma · dışlama | 40 tohum bir kez, **ara analiz yok**; geçersiz ya da hatalı koşu yeniden koşulmaz, tohumu yalnız o koşunun girdiği karşılaştırmalardan düşer; dış sebeple kesilen koşu aynı tohumla tamamlanır | §7, §0.4.7 |
| plan | birincil 6 kol (üç rakip, DESPARETE 6, katman kapalı, kâhin) · ikiz 4 · dayanıklılık 4 = 14 × 40 tohum (2000–2039) = 560 koşu; kâhin hiçbir teste girmez | §1; `analiz/ana_deney.py` |

Ölçülerin ve senaryonun ayrıntısı `v2/06` §3 ve §0.4.4'te. DESPARETE 6'nın tespit gecikmesi "yorumlanamaz" (kayıtlı muafiyet, K-256).

## 2 · Nerede duruyoruz (15 Aralık sabahı)

Ayrıntısı `v2/12` §1'dedir.

### Ana deney koşuyor

- **Başlangıç:** 15 Aralık 06:07, mühür commit'inin dondurulmuş kopyasından (`arsiv/teshis/faz7_ana_deney_2026-12-14/`), `sh …/kosu.sh` ile, 8 işçi. Hesap ~90 sa; ilk dalga AODV'nin birincil koşuları, tam yükte ~2,5 sa.
- **Önceki iki başlatma:**
  - 14 Aralık 22:46'da başlatıldı, devir için 22:50'de durduruldu.
  - 23:27'de yeniden başlatıldı, 15 Aralık 01:59'da Windows Update'in planlı yeniden başlatmasıyla kesildi. Sebep: güncelleme duraklatmasının süresi bitmişti.
  - İkisinde de hiçbir koşu bitmemişti, hata kaydı ve yarım dosya yoktu, kopya birebirdi; kayıt `zaman.txt` ve `v2/12`'de.
  - Güncellemeler şimdi 19 Ocak 2027'ye kadar duraklatılmış.
- **Koşu önceki oturuma bağlı.** Koşuyu önceki oturum arka planda başlattı. O oturum kapatılmaz, arşivlenmez; kapatılırsa koşu ölür. Sen koşuyu yalnız izlersin (§6). Kesilirse aynı komut kaldığı yerden sürer (biten koşular atlanır); yeniden başlatma yürütücünün onayıyla yapılır.
- **Durdurmak gerekirse:** `Get-Process -Name python, py | Select-Object Id, @{n='Ust';e={$_.Parent.Id}}` ile ağacı bul, `taskkill /T /F /PID <py.exe>` ile kapat.

### Rapor

Rapor `rapor/` altında, git dışı; yürütücünün Word dosyası `rapor/desparete yarım (1).docx`.

**Bölümlerin durumu:**
- Amaç, Giriş ve İş-zaman yürütücüde.
- **Yöntem'in taslağı bitti** (15 Aralık, `rapor/04-yontem.md`, ~3 250 kelime; plan `rapor/destek/18-yontem-plani.md`); yürütücünün okuması ve onayı bekleniyor.
  - Her alt bölümün sonunda bir "sayı denetimi" var.
  - Atıfların 28'i Word kaynakçasında var.
  - Dört yazılım künyesi (ArduPilot, ns-3, PX4, QGroundControl) `rapor/09-kaynaklar.md`'nin sonunda taslak hâlinde; Word'e eklenmeli, köşeli parantezli yıllar doğrulanmalı.
- Öneriler'in yeni taslağı `rapor/08-oneriler.md`'nin sonunda; şablonun istediği "benzer çalışmalar için öneriler" ilk paragraf.
- Bulgular, Sonuç ve Tartışma ve Özet ana deneyden sonra.

**Yürütücüye verilen ve sonucu beklenen Word düzeltmeleri:**
- Amaç'ta DESPARETE'nin açılımında "Electronic-warfare" eksik.
- Amaç'ta birincil ölçü genel PDR yazılmış; ön-kayıtta açık dönemlerdeki telemetridir.
- Amaç'taki senaryo cümlesi ana deneyle çelişiyor. Hareketlilik ve yük bütün senaryolarda var ama değiştirilmiyor; senaryolar yalnız karıştırmada ayrılıyor.
- Amaç'ta "İHA" açılmamış.
- Amaç'ın ikinci hedef cümlesi yazılmalı.
- Adın sonu ": DESPARETE" olmalı.
- Beyanın "Kullanım kapsamı" satırı `rapor/01`'deki metne göre düzeltilmeli.
- Giriş'teki "(An ve Weber, 2018)" için kaynakçaya arXiv 2018 künyesi girmeli.
- İş-zaman çizelgesinde iki satıra Eylül eklenmeli.

### Bu oturumda verilen rapor kararları

Gerekçeleri `rapor/destek/18` §6 ve §10'da.

- **Her sayı gerekçesiyle, metnin içinde.** Sayı ilk geçtiği yerde gerekçesiyle yazılır: kaynak, hesap, ölçüm ya da gerekçeli kapsam seçimi. Ek tablo yok. Gerekçesi zayıf sayı metne girmez. Dayanakların tek yeri `rapor/destek/14`.
- **Tablo yerine düzyazı ve şekil.** Yöntem'de iki şekil var:
  - Şekil 1: DESPARETE'nin bölümleri (`sekiller/s2_mimari`, sade dille).
  - Şekil 2: senaryo haritası (`sekiller/s1_senaryo`).
  - Deney tasarımı şekli istenmedi.
- **Yapay zekâ beyan dışında hiçbir yerde anılmaz.** "Bağımsız denetim" de denmez.
- **Depo ve "bütün değerler belgelidir" cümlesi rapora girmez.**
- **Duyarlılık ölçümleri kısa girer:** Yöntem'de bir paragraf, sonuçları Bulgular'da.
- **Geliştirme süreci yalnız süreç modeliyle, sade dille girer.**

## 3 · Sıradaki işler

1. **Yöntem'in onayı.** Düzeltme gelirse işlenir; sayıların gerekçesi korunur.
2. **Ana deneyin ölçümlerinin özeti ve Bulgular'ın şekil planı.**
   - Benzer makalelerdeki gibi teslim oranlarının çubuk grafikleri; tohum tohum farklar; karıştırıcı açılıp kapanırken teslim.
   - Tablo yerine şekil.
   - Betikler dumanın verisiyle sınanır: `arsiv/teshis/faz6_son_dogrulama_2026-12-11/`, satırlar `kopya/ciktilar2/ana_deney_gelistirme/`, analizi `analiz.json`.
3. **Koşu sürerken** yalnız geçerlik denetimi (§6).
   - Hata kaydı çıkarsa sebebi aranır ve yürütücüye anlatılır.
   - Sebep kod ya da korunumsa koşu yeniden koşulmaz.
   - Dış etkiyse `--hatalari-yeniden` ile aynı tohumla tamamlanır.
   - Karar yürütücünündür.
4. **Ana deney bitince:**
   - `kosum.txt`'in sonundaki geçerlik denetimi.
   - Analiz bir kez, çıktısı dosyaya yönlendirilerek (§5). Analizin çıktısı bağlama bütünüyle okunmaz; okuma biçimi yürütücüyle kararlaştırılır.
   - Sonuç dosyalarının SHA-256 listesi git'e girer, `ciktilar2/ana_deney/` git dışında yedeklenir.
   - Yöntem'deki "~90 saat" ölçülen süreyle değişir.
   - Bulgular, Sonuç ve Tartışma, Öneriler'in son hâli, Özet.

## 4 · Birlikte çalışma

Ayrıntılar hafızadadır. Gerekçesini görmediğin ya da işi gereksiz zorlaştıran bir şey olursa sor.

- **Dil ve rol.**
  - Yürütücüyle Türkçe, sade ve akan bir dille konuş; terimleri ilk geçtikleri yerde aç.
  - Kararlar (kapsam, gerçekçilik, ön-kayıt, rapor) onundur: önce kavramı anlat, seçenekleri artı ve eksisiyle, önerinle getir.
  - Kod, test ve teknik alt kararlar senindir.
  - Jürinin sormayacağı usulü büyütme.
- **Rapor.**
  - Her bölümün olabildiğince iyi yazılmış bir taslağını sen hazırlarsın; yürütücü onu örnek alıp kendi cümleleriyle yazar.
  - Yorum yalnız Sonuç ve Tartışma'dadır.
  - Her bilgi tek yerde anlatılır.
  - Sınır 20 sayfa.
  - Yalnız güncel proje anlatılır.
  - Rapor yalnız ana deneyi anlatır. Kesilecek olan geliştirmenin tarihçesidir, sayıların gerekçesi değil.
  - Word'deki metnin taslakla aynı olması konusu iki kez söylendi; yeniden açma.
- **Doğrula.**
  - Emin olmadığını kodda, kayıtta ya da kaynakta bul.
  - Hesabı ölçüm gibi yazma.
  - Atfı okuma notuna bağla (`rapor/09-kaynaklar.md`, `v2/02`).
  - Uzun çıktıları Sonnet 5.5 alt ajanına (`model: "sonnet"`) derlet.
- **Git yürütücüdedir.**
  - Komutları düz metinde ver: `git add`, tek satırlık `git commit -m`, `git push`.
  - Co-Authored-By satırı eklenmez.
- **Belgeler.**
  - Yürütücünün sesiyle yazılır: kararlar birinci tekil, işler edilgen.
  - Durum yalnız `v2/12`'de tutulur.
  - Dosya silinmez, `arsiv/`e taşınır.
- **Yapma.** Takvim uyarısı yapma; hâkimiyet çalışması önerme.

## 5 · Tuzaklar

- **Ana deney tohumları (2000–2039)** yalnız `--ana-deney` bayrağıyla ve yalnız mühür commit'inin dondurulmuş kopyasından koşulur.
- **Windows Update.** Uzun koşudan önce duraklatmayı kendin denetle: `HKLM:\SOFTWARE\Microsoft\WindowsUpdate\UX\Settings` → `PauseUpdatesExpiryTime`. Sistem olaylarını `Get-WinEvent` okur; `Get-CimInstance` burada çalışmaz.
- **Analiz komutu.** Raporun tamamını ekrana da basar: çıktısını bir dosyaya yönlendir, yalnız son satırı oku. Kopyadan `-I` ile koşarken `-B` de ekle: `-I` ortam değişkenlerini yok saydığı için `PYTHONDONTWRITEBYTECODE` işlemez. Kopyada zaten zararsız dört `.pyc` var.
- **Uzun komutlar.** Bash aracı çok uzun komutu reddeder; metni Write ile bir dosyaya yaz, kısa bir komutla koş.
- **İki dünya.** `Konfig()`'un varsayılanı eski 1:50 dünyadır; koşum hattı referans dünyayı kendisi kurar.
- **Koşunun sağlığı.** Korunum denetimi yetmez; koşu sonundaki kuyruğa (50'den az) ve süre anomalisine de bak.
- **Python.** `py -3.11` ve `PYTHONIOENCODING=utf-8`; kopyanın içinde ayrıca `PYTHONDONTWRITEBYTECODE=1`.
- **Satır sonları.**
  - `v2/`'de `02`, `04`, `06`, `07`, `08`, `09`, `12`, `13`, `18` ve karar günlüğü CRLF; `01`, `03`, `05`, `14`, `16` LF.
  - Kodun çoğu CRLF; README, `rapor/` ve `arsiv/teshis/` LF.
  - Yazmadan önce say, bayt düzeyinde koru.
- **Donmuş dosyalar.** DESPARETE 6'nın ve rakiplerin kodu, `v2/18` ve `v2/bilesen/` değişmez; ön-kayıt mühürlüdür.
- **δ ile R ayrıdır.** δ = 0,0326 ana deneyin eşiğidir; R = 0,0126 yalnız kısa pencereninkidir.
- **Bağlam sıkıştırılırsa** devam etmeden belgeleri ve kodu yeniden oku.

## 6 · Komutlar

Hepsi `py -3.11` ve `PYTHONIOENCODING=utf-8` ile koşar. "Kopyadan" diye işaretli olanlar `arsiv/teshis/faz7_ana_deney_2026-12-14/kopya` içinden ve `PYTHONDONTWRITEBYTECODE=1` ile koşulur.

| komut | ne yapar | süre |
|---|---|---|
| kopyadan `-u kalibrasyon/ana_deney_kosum.py plan --tohumlar 2000-2039` | ilerleme (bitti · hata · bekliyor) | saniyeler |
| kopyadan `-u kalibrasyon/ana_deney_kosum.py denetim --tohumlar 2000-2039` | geçerlik denetimi; sonuç basmaz | dakikalar |
| `tail arsiv/teshis/faz7_ana_deney_2026-12-14/kosum.txt` ve `zaman.txt` | koşuların satırları; "bitti" satırı koşumun sonu | anlık |
| `sh arsiv/teshis/faz7_ana_deney_2026-12-14/kosu.sh` (arka planda, onayla) | ana deney; kaldığı yerden sürer | ~90 sa |
| kopyadan `-I -B analiz/ana_deney.py analiz --tohumlar 2000-2039 --cikti ../analiz.md > ../analiz_cikti.txt 2>&1` | analiz; yalnız plan tamamlanınca, hata kaydı varsa `--hatalari-kabul` | dakikalar |
| `-m pytest tests2 -q -p no:cacheprovider` | 1398 passed; ana deney koşarken koşma | ~20 dk |
| `arsiv/dogrulama/kayit_indeksi.py --kontrol` | indeks güncel | saniyeler |
