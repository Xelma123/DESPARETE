# BAŞLANGIÇ — bu projede çalışacak yeni ajan için
> Bu dosya bir yön bulma kılavuzudur: projeye hâkim olman ve bugün nerede durduğumuzu öğrenmen için yazıldı. Bir kural kitabı değildir. Durum ve plan `v2/12`'de, kararlar `v2/04`'te ve karar günlüğündedir.

## 0 · İlk oturumda

- §4'teki öncelik 1 belgelerini ve ilgili kodu oku. Proje büyük: emin olmadığın her ayrıntıyı belgede ya da kodda bul, ezberden söyleme.
- `git log --oneline -5` ve `git status --short` ile çalışma ağacına bak.
- İlk cevabında bir şey değiştirme. Yürütücüye Türkçe ve sade biçimde anlat: projeden ne anladığını, bugün nerede durduğumuzu, sıradaki işleri, neyi doğruladığını ve neyi varsaydığını. Ön-kaydın kilitli değerlerini (§1a) de kendi cümlelerinle anlat; yürütücü hâkimiyetini buradan sınar.
- Sonra onunla birlikte yürü. İlk iş, onun onayıyla ana deneyi yeniden başlatmak (§2).

Kendi düşünceni ve önerini söylemekten çekinme. Yürütücü serbest düşünen ve sorun çözen bir çalışma arkadaşı ister. Gerçekçilik ve bilimsel güvenilirlik her şeyden önce gelir.

## 1 · Proje

**Ne.** Bir lise öğrencisinin, yani yürütücünün, TÜBİTAK 2204-A projesi (`v2/01`); Yazılım, tematik alanı Havacılık ve Uzay. Proje hedefi 19 Aralık 2026; resmî son başvuru 4 Ocak 2027.

**Konu.** Küçük taktik İHA sürüsünün mesh ağında karıştırma (jamming) altında yönlendirme. İHA'lar telemetrilerini yer istasyonuna bağlı bir röle İHA'ya (geçit) gönderir, komutlar ters yönde gider.

**Ürün: DESPARETE** (*Distance-vector Evidence-based Swarm Protocol for Anti-jamming Routing in Electronic-warfare Tactical Environments*). Babel ailesinden bir uzaklık-vektörü protokolüdür; karıştırmayı yalnız İHA'nın kendi telsizinin ölçebildiği kanıtlarla tanır. Karıştırmaya karşı mekanizmaları tek anahtarla (`karistirma_katmani`) kapanan ayrı bir katmandadır. Ölçülen sürüm DESPARETE 6 (1 Aralık'ta dondu, K-256); tasarımı `v2/18` ve `v2/bilesen/`, kodu `protokoller/desparete6*.py`.

**Katkı** (`v2/01` §4): (1) sızıntısız gözlem kurallı, kâhin referanslı, ön-kayıtlı ve doğrulanmış bir deney düzeneği; (2) protokolün kendisi; (3) taban protokollerin bu düzenekteki ölçümü.

**Ölçüm.** Projenin kendi simülatörü (`sim2/`) ve kaynaklı sayılarla tanımlı referans dünya (`v2/14`). Karşılaştırma protokolleri `AODV-k`, `OLSRv2-b`, `Babel-a`: RFC'lerine sadık ve donmuş; en güçlüsü Babel. Kâhin bağların gerçek kalitesini bilen bir ölçüm aracıdır, tavan değildir.

**Plan.** Faz 0–7 (K-168). Faz 6 14 Aralık'ta kapandı: ön-kayıt mühürlendi (K-279, `cd173c1`). Şimdi **Faz 7: ana deney ve rapor**.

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

## 2 · Nerede duruyoruz (14 Aralık)

Ayrıntısı `v2/12` §1'dedir.

**Son oturumda kapananlar:**
- Koşum ve analiz hattının son denetimi (`7f9812d`).
- Son doğrulama (`dfd4387`; `arsiv/teshis/faz6_son_dogrulama_2026-12-11/sonuc.md`): dumanda 14/14 koşu geçerli; regresyon `k274 ↔ k278` birebir; Faz 7'nin hesabı ~90 sa.
- README'de yeniden üretim tarifi.
- **MÜHÜR** (`cd173c1`, K-279); tam takım 1398 passed.
- Ana deney 14 Aralık 22:46'da başlatıldı (`7d30d79`). Bağlam dolduğu için 22:50'de durduruldu (`26bb15b`); hiçbir koşu bitmemişti, hiçbir sonuca bakılmadı. Son kontrol `32c3f99`.

**Yürütücünün kararları:**
- Parça planı yok: 560 koşu tek komutla.
- Ara analiz yok; sonuçlar sonunda bir kez.
- Analizin çıktısı bağlama bütünüyle okunmaz.
- Rapor işi ana deneyle başlar.
- Raporun her bölümünün olabildiğince iyi yazılmış taslağını sen hazırlarsın; yürütücü onu örnek alıp kendi cümleleriyle yazar.

### İlk iş: ana deneyi yeniden başlatmak (yürütücünün onayıyla)

    sh arsiv/teshis/faz7_ana_deney_2026-12-14/kosu.sh

- **Önce:** `git status` temiz olmalı; kopyanın çıktı dizininde (`…/kopya/ciktilar2/ana_deney/`) yalnız `kosum.json` ve `gunluk.txt` bulunmalı. Kopyanın commit'le birebirliği `py -3.11 arsiv/teshis/faz4_2026-09-26/kopya_ozet.py <kopya> cd173c1` ile görülür: bu iki dosya "fazla" görünür, kod dosyalarının 191'i birebir olmalı.
- **Koşu:** arka planda koştur (~90 sa). Betik kopyanın içinden 560 koşuyu 8 işçiyle koşar; kesilirse aynı komut kaldığı yerden sürer.
- **Makine:** yürütücüye hatırlat: oturumun "Keep awake for this session" anahtarı açık olsun, Windows güncellemeleri duraklatılsın, bilgisayar prizde kalsın. Koşuyu başlatan oturum kapatılmaz.
- **Durdurmak gerekirse:** `Get-Process -Name python, py | Select-Object Id, @{n='Ust';e={$_.Parent.Id}}` ile ağacı bul, `taskkill /T /F /PID <py.exe>` ile kapat. `Get-CimInstance` burada çalışmıyor.

### Koşu sürerken

- **Yalnız geçerlik denetimi:** kopyanın içinden `denetim` ya da `plan` (§6); ikisi de sonuç basmaz.
- **Hata kaydı çıkarsa:** sebebi aranır ve yürütücüye anlatılır. Sebep kod ya da korunumsa koşu yeniden koşulmaz. Dış bir etkiyse (bellek, disk) `--hatalari-yeniden` ile aynı tohumla tamamlanır. Karar yürütücünündür.
- **Rapor işi:** önce raporun bütün bölümlerinin yapısı. Sonra Yöntem'in planı: 10 Aralık isteği, rapor yalnız ana deneyi anlatır; geliştirme süreci ve ara ölçümler girmez (`rapor/destek/18`, `17` §2 buna göre gözden geçirilir). Ardından ölçümlerin özeti ve şekil planı, sonra taslaklar. Şekil ve tablo betikleri dumanın verisiyle sınanır (`arsiv/teshis/faz6_son_dogrulama_2026-12-11/`: satırlar `kopya/ciktilar2/ana_deney_gelistirme/`, analizi `analiz.json`).

### Ana deney bitince

1. `kosum.txt`'in sonundaki geçerlik denetimi.
2. Analiz bir kez (§6). Çıktısı bağlama bütünüyle okunmaz; okuma biçimi yürütücüyle kararlaştırılır: alt ajanın özeti, bölüm bölüm okuma, kilit sayıların betikle doğrulanması.
3. Sonuç dosyalarının SHA-256 listesi git'e girer; `ciktilar2/ana_deney/` git dışında yedeklenir (K-278).
4. Hükümler ve iddia dili analizin `hukum` ve `iddia_dili` alanlarından alınır. Ardından Bulgular, Sonuç ve Tartışma, Öneriler ve Özet yazılır.

## 3 · Birlikte çalışma

Ayrıntıları hafızadadır. Gerekçesini görmediğin ya da işi gereksiz zorlaştıran bir şey olursa sor.

- **Dil ve rol.**
  - Yürütücüyle Türkçe, sade ve akan bir dille konuş; terimleri ilk geçtikleri yerde aç.
  - Kararlar (kapsam, gerçekçilik, ön-kayıt, rapor) onundur: önce kavramı anlat, seçenekleri artı ve eksisiyle, önerinle getir, tek tek sor.
  - Kod, test ve teknik alt kararlar senindir.
  - Jürinin sormayacağı usulü büyütme.
- **Doğrula.**
  - Emin olmadığını kodda, kayıtta ya da kaynakta bul.
  - Hesabı ölçüm gibi yazma.
  - Uzun çıktıları Sonnet 5.5 alt ajanına (`model: "sonnet"`) derlet ve kilit sayıları betikle doğrula.
- **Git yürütücüdedir.** Komutları düz metinde ver: `git add`, tek satırlık `git commit -m`, `git push`; Co-Authored-By satırı eklenmez. "Commit ettim" denince `git log` ile bak.
- **Belgeler.**
  - Belgeler yürütücünün sesiyle yazılır: kararlar birinci tekil, işler edilgen; "ajan", "öğrenci" ve emoji yok.
  - Durum yalnız `v2/12`'de. Yeni karar karar günlüğüne (son K-279) ve `v2/04`'e girer, ardından `arsiv/dogrulama/kayit_indeksi.py` koşulur.
  - Dosya silinmez, `arsiv/`e taşınır; paket kurulmaz.
- **Rapor.** Yorum yalnız Sonuç ve Tartışma'da; her bilgi tek yerde; sınır 20 sayfa; yalnız güncel proje.
- **Yapma.** Takvim uyarısı yapma; hâkimiyet çalışması önerme.

## 4 · Okuma haritası

| öncelik | belge | ne için |
|---|---|---|
| 1 | `v2/12` · `v2/01` · `v2/04` | durum ve plan · problem ve katkı · geçerli kararlar |
| 1 | `v2/06` (mühürlü) | ön-kayıt; özellikle §0.4 (§0.4.6, §0.4.7), §3, §5, §7 |
| 1 | `arsiv/teshis/faz7_ana_deney_2026-12-14/` · `arsiv/teshis/faz6_son_dogrulama_2026-12-11/sonuc.md` | ana deneyin koşumu · son doğrulama ve koşu süreleri |
| 1 | `analiz/ana_deney.py` · `kalibrasyon/ana_deney_kosum.py` | koşum ve analiz hattı |
| 1 · rapor | `rapor/00-PLAN.md` · `rapor/destek/17-yontem-denetimi.md` · `rapor/destek/18-yontem-plani.md` | rapor işinin malzemesi |
| 2 | `v2/18` · `v2/bilesen/00-DIZIN.md` · `v2/14` · `v2/05` · `v2/07` · `v2/08` · `v2/13` | DESPARETE'nin tasarımı · referans dünya · gözlem · simülatör · evre ölçüleri · kontrol düzlemi |
| gerektikçe | `v2/kayit/KARAR-GUNLUGU.md` · `v2/02` · `v2/16` | bir K-xxx'in tarihçesi · kaynaklar |

## 5 · Tuzaklar

- **Ana deney tohumları (2000–2039)** yalnız `--ana-deney` bayrağıyla ve yalnız mühür commit'inin dondurulmuş kopyasından koşulur; test ya da denemede kullanılmaz.
- **İki dünya.** `Konfig()`'un varsayılanı eski 1:50 dünyadır; koşum hattı referans dünyayı kendisi kurar.
- **Koşunun sağlığı.** Korunum denetimi yetmez; koşu sonundaki kuyruğa ve süre anomalisine de bak.
- **Regresyon tabanı `k278`.** Tam takım asıl ağaçta koşulur: 1398 passed, ~20 dk.
- **Python.** `py -3.11` ve `PYTHONIOENCODING=utf-8`; kopyanın içinde ayrıca `PYTHONDONTWRITEBYTECODE=1`. `-I` ile koşan betik ortam değişkenlerini görmez.
- **Satır sonları.**
  - `v2/`'de `02`, `04`, `06`, `07`, `08`, `09`, `12`, `13`, `18` ve karar günlüğü CRLF; `01`, `03`, `05`, `14`, `16` LF.
  - Kodun çoğu CRLF; README, `rapor/` ve `arsiv/teshis/` LF.
  - Yazmadan önce say, bayt düzeyinde koru.
- **Donmuş dosyalar.** DESPARETE 6'nın ve rakiplerin kodu, `v2/18`, `v2/bilesen/` değişmez; ön-kayıt mühürlüdür.
- **δ ile R ayrıdır.** δ = 0,0326 ana deneyin eşiğidir; R = 0,0126 yalnız kısa pencereninkidir.
- **Bağlam sıkıştırılırsa** devam etmeden belgeleri ve kodu yeniden oku.

## 6 · Komutlar

Hepsi `py -3.11` ve `PYTHONIOENCODING=utf-8` ile koşar. "Kopyadan" diye işaretli olanlar `arsiv/teshis/faz7_ana_deney_2026-12-14/kopya` içinden koşulur.

| komut | ne yapar | süre |
|---|---|---|
| `sh arsiv/teshis/faz7_ana_deney_2026-12-14/kosu.sh` (arka planda) | ana deney; kaldığı yerden sürer | ~90 sa |
| kopyadan `-u kalibrasyon/ana_deney_kosum.py plan --tohumlar 2000-2039` | ilerleme (bitti · hata · bekliyor) | saniyeler |
| kopyadan `-u kalibrasyon/ana_deney_kosum.py denetim --tohumlar 2000-2039` | geçerlik denetimi | dakikalar |
| kopyadan `-I analiz/ana_deney.py analiz --tohumlar 2000-2039 --cikti ../analiz.md` | analiz; yalnız plan tamamlanınca, hata kaydı varsa `--hatalari-kabul` ile | dakikalar |
| `-m pytest tests2 -q -p no:cacheprovider` | 1398 passed | ~20 dk |
| `kalibrasyon/mimari_denetimi.py` | "Yapisal ihlal YOK." | < 1 dk |
| `arsiv/dogrulama/kayit_indeksi.py --kontrol` | indeks güncel (190 kayıt) | saniyeler |
