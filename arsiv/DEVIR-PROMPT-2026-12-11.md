# BAŞLANGIÇ — bu projede çalışacak yeni ajan için
> Bu dosya bir yön bulma kılavuzudur: projeye hâkim olman ve bugün nerede durduğumuzu öğrenmen için yazıldı. Bir kural kitabı değildir. Durum ve plan `v2/12`'de, kararlar `v2/04`'te ve karar günlüğündedir.

## 0 · İlk oturumda

Önce projeyi tanı:

- §4'teki belgeleri ve ilgili kodu oku.
- `git log --oneline -5` ve `git status --short` ile çalışma ağacına bak.
- Ana deneyin koşum ve analiz hattı yazıldı ama **commit'lenmedi**; son denetimi senin ilk işin (§2).
- İlk cevabında bir şey değiştirme. Yürütücüye Türkçe ve sade biçimde şunları anlat:
  - projeden ne anladığını;
  - bugün nerede durduğumuzu;
  - sıradaki işleri;
  - neyi doğruladığını, neyi varsaydığını.
- Sonra onunla birlikte yürü.

Kendi düşünceni ve önerini söylemekten çekinme. Yürütücü serbest düşünen ve sorun çözen bir çalışma arkadaşı ister. Gerçekçilik ve bilimsel güvenilirlik her şeyden önce gelir.

## 1 · Proje

**Ne.** Bir lise öğrencisinin, yani yürütücünün, TÜBİTAK 2204-A projesi (`v2/01`). Ana alanı Yazılım, tematik alanı Havacılık ve Uzay Bilimleri. Proje hedefi 19 Aralık 2026; resmî son başvuru 4 Ocak 2027.

**Konu.** Küçük taktik İHA'lardan oluşan bir sürünün mesh ağında karıştırma (jamming) altında yönlendirme. İHA'lar telemetrilerini yer istasyonuna bağlı bir röle İHA'ya (geçit, düğüm 0) gönderir; komutlar ters yönde gider. Yerdeki ve havadaki karıştırıcılar bağları bozar ya da kanalı kilitler.

**Ürün: DESPARETE** (*Distance-vector Evidence-based Swarm Protocol for Anti-jamming Routing in Electronic-warfare Tactical Environments*).

- Babel'in ailesinden bir uzaklık-vektörü protokolüdür; karıştırmayı yalnız İHA'nın kendi telsizinin ölçebildiği kanıtlarla tanır.
- Karıştırmaya karşı mekanizmaları, tek anahtarla (`karistirma_katmani`) kapanan ayrı bir katmandadır; katkıları bu anahtarla ölçülür.
- Ölçülen sürüm DESPARETE 6'dır, 1 Aralık'ta dondu (K-256); geliştirme 30 Kasım'da durdu (K-254). Tasarımı `v2/18` ve `v2/bilesen/`, kodu `protokoller/desparete6*.py`.

**Katkı** (`v2/01` §4): (1) taktik İHA karıştırmasına özel, sızıntısız gözlem kurallı, kâhin referanslı, ön-kayıtlı ve doğrulanmış bir deney düzeneği; (2) protokolün kendisi; (3) taban protokollerin bu düzenekteki ölçümü.

**Ölçüm ortamı.** Projenin kendi simülatörü (`sim2/`; Python 3.11, kesikli olay) ve kaynaklı sayılarla tanımlı **referans dünya** (`v2/14`): 802.11b, 40 İHA, 33 km. Birincil senaryo: düzen uçuşu, İHA'lardan geçide telemetri, alanın merkezindeki bir yer aracında karıştırıcı (ortalama 10 W; 15 s açık, 15 s sessiz). Ayrıca karıştırıcısız ikiz ve dayanıklılık senaryosu (10 s açık, 20 s sessiz).

**Karşılaştırma.** `AODV-k`, `OLSRv2-b`, `Babel-a`: RFC'lerine kural kural sadık, donmuş; en güçlüsü Babel. Kâhin, bağların gerçek kalitesini bilen bir ölçüm aracıdır, tavan değildir; ana deneyde yalnız birincil hücrede, betimleyici (K-275).

**Ölçü ve hüküm.** Birincil ölçü `PDR_açık`: karıştırıcının açık dönemlerinde doğan telemetrinin teslim oranı (K-257). Hüküm eşleştirilmiş Wilcoxon, Holm, karar eşiği δ = 0,0326 (K-261) ve mekanizma kapısıyla; dört hüküm `v2/06` §0.4.6'da: üstün · fark var, karıştırmaya özgü mekanizmaya bağlanamadı · aşağı · ayırt edilemedi. Tasarım hedefi Babel'den +0,05, hükme girmez (K-264, K-266). Ön-kaydın hesaplanış ayrıntıları `v2/06` §0.4.7'de (K-276). Dört hipotez: ana hipotez, fark-içinde-fark (δ_DiD 0,0461), dayanıklılık hücresinde üstünlük, karşılaştırma protokollerinin farklı bozulması (AODV ↔ OLSRv2, AODV ↔ Babel; K-270).

**Plan.** Faz 0–7 (K-168). Faz 6 (ön-kayıt ve mühür) sürüyor; ölçümleri ve kararları bitti. Faz 7 ana deney: 40 tohum (2000–2039), 560 koşu, kabaca ~110 saat (K-275).

## 2 · Nerede duruyoruz (11 Aralık)

Ayrıntısı `v2/12` §1'dedir.

### Son oturumda kapananlar (10–11 Aralık)

- **Pencere ölçümü (K-263) geçersiz çıktı**, uzun koşular ~512. saniyede durmuştu. Sebep simülatördeydi: geri çekilmenin slot sayımındaki kayan nokta payı saatin çözünürlüğünün altında kalıyordu (256 s'den sonra bekleyişlerin onda biri bir slot uzun, 512 s'den sonra kilitlenme). `arsiv/teshis/faz6_pencere_2026-12-09/sonuc.md`.
- **Kusur düzeltildi (K-274, `f4c5e3f`; `sim2/kosum/dugum.py::gecen_slot_sayisi`).** Regresyon `k259 ↔ k274` ölçütle birebir; yeni taban `k274`. Düzeltmenin standart penceredeki etkisi DUYARSIZ (Babel −0,001, DESPARETE +0,007, fark +0,008): δ ve eski ölçümler kalır. Pencere sorusu BAĞIMSIZ (ortalama değişim +0,021; band 0,022). `arsiv/teshis/faz6_slot_duzeltme_2026-12-10/sonuc.md`.
- **Köken defteri tamamlandı:** SINANMAMIŞ 0, DUYARSIZ 13, duyarlılık borcu 0; mimari ihlalsiz.
- **Kararlar:** K-275 (kâhin yalnız birincil hücrede; ana deney 560 koşu) · K-276 (ön-kaydın ayrıntıları: kapının "anlamlı düşer"i, dayanıklılık testi, ulaşılan güç, kesişim oranı, karşılaştırma başına dışlama; `v2/06` §0.4.7) · K-277 (PSR'nin kapısı mevcut testler) · K-278 (mühürün zaman kanıtı GitHub geçmişi; `requirements.txt`).

### Yarım iş: ana deneyin koşum ve analiz hattı (commit'lenmedi) — ilk işin

Ayrı bir oturumda (Sonnet 5.5) yazıldı. Dosyalar: yeni `kalibrasyon/ana_deney_kosum.py`, `analiz/ana_deney.py`, `tests2/test_ana_deney.py`; değişen `analiz/hucre.py`, `analiz/istatistik.py`, `analiz/__init__.py`, `tests2/test_analiz.py`. O oturumun tasarım notu: `C:\Users\Xelma123\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\side-session-notes\local_e72fceec-c469-4fb4-860d-c60c43850270\ana_deney_kosum_hatti.md`.

- **Ne yapar:** plan 14 (hücre, kol) çifti × 40 tohum = 560 koşu; her koşunun tam satırını (ham dâhil) sıkıştırılmış ayrı dosyaya atomik yazar; biteni atlar, kesileni sürdürür; hücre, kol ve tohum alt kümesiyle koşar (yürütücünün parça planı için). Ana deney tohumlarını `--ana-deney` bayrağı olmadan reddeder; geliştirme tohumları ayrı dizine (`ciktilar2/ana_deney_gelistirme/`) yazılır. Analiz, ön-kaydın bütün testlerini ve betimleyicilerini üretir; ana deney tohumlarıyla yalnız plan tamamken çalışır (ara analiz yok, K-270).
- **Denetlenenler:** bağımsız bir incelemede (salt okuma) kritik bulgu çıkmadı; yedi bulgu düzeltildi (kod özeti kapısı yalnız `arac_hash` ve `protokol_hash`; sonucu elle bilinen sentetik testler; havuz bekçisi; ayrı geliştirme dizini; hata kaydında açık onay; açıklama düzeltmesi). Eşli farklar kesirle hesaplanır (Wilcoxon'un bağları bozulmasın). 61 test geçti, mimari ihlalsiz, satır sonları CRLF.
- **Kalan (yürütücü "işinin sonucunu doğru olduğunu en sonda sen kontrol et" dedi):**
  1. Farkı oku; özellikle `analiz/ana_deney.py::analiz_et`'in hücre ve kolları testlere bağlayışını ve `analiz/hucre.py`'nin değişikliklerini `v2/06` §0.4, §0.4.6, §0.4.7, §5'e karşı.
  2. Hızlı testler ve tam takım (asıl ağaçta; son tam takım 1365 passed, hattın testleri yokken).
  3. Referans dünyada duman: geliştirme tohumu 1003, 14 çift, dondurulmuş kopyadan; koşu süresini ve satır boyutunu ölç; analizi duman kipinde çalıştır. Tahmin 3–4 sa (ölçülmedi).
  4. Commit komutları.

### Sonra, sırayla

1. **Son regresyon ve mimari denetimi.** Köken defterinin kovaları `k274`'ten sonra değişti (DUYARSIZ 13, DÜNYA TANIMI 25, SINANMAMIŞ 0): `teshis.koken_kovalari.*` izinli fark olarak ilan edilir; ötekiler birebir beklenir. Kâhin vakalarının `protokol_hash`'i kod kimliği sınıfında değişir.
2. **README'de temiz kopyadan yeniden üretim tarifi** (K-278), koşum hattının komutlarıyla.
3. **Raporun Yöntem planı, ana deneyin ölçümlerinin özeti ve şekil planı** (yürütücünün 10 Aralık isteği): rapor yalnız ana deneyi anlatır; Yöntem, ana deneyi anlamak ve ona güvenmek için gerekenleri sade ve verimli anlatır; geliştirme süreci, ara ölçümler ve uzatmalar girmez. Benzer makalelerdeki gibi teslim oranlarının çubuk grafikleri vb. planlanır. Hazırla ve mühürden önce birlikte gözden geçir; duman koşarken yapılabilir. Şekil planı ana deneyi bekletmez (ham veri saklanıyor).
4. **Mühür.** `v2/06` §9'un son maddesi; mühür sırasının son onayı yürütücüde. `v2/06`'nın durumu "taslak" → "mühürlendi"; mühür commit'i iletisinde işaretlenir ve itilir.
5. **Faz 7'ye geçmeden yürütücüye haber ver:** ana deneyi parça parça koşma planını o anlatacak. Ana deney mühür commit'inin dondurulmuş kopyasından koşar; ana deney tohumları (2000–2039) mühürden önce hiçbir protokolle, duman koşusunda bile koşulmaz.

### Rapor

Rapor `rapor/` altındadır, git dışıdır; planı `rapor/00-PLAN.md`.

- Raporu yürütücü kendi cümleleriyle yazıyor. Sen malzemeyi, sayıların kaynağını ve tuzakları verir, yazılanı denetlersin.
- Amaç ve Giriş düzyazı taslak; yürütücü beğendi. Eski Yöntem taslağını "çorba" buldu; Yöntem yeniden, sade planlanacak (yukarıda madde 3) ve mühürden sonra, ana deney koşarken alt bölüm alt bölüm yazılır.
- Yeni bir kararın gerekçesi `rapor/destek/11-sayilarin-gerekcesi.md`'ye ve `14-sayilar-tablosu.md`'ye de işlenir; rapora giren cümlenin kaynağı `13-dogrulama.md`'ye.
- Bulgular, Sonuç ve Tartışma, Öneriler ve Özet ana deneyden sonra.

### Çalışma ağacı

Son oturumun sonunda yürütücüye iki commit komutu verildi: K-274'ün ölçüm eki (sonuç, ham çıktılar, köken defteri, belgeler) ve bu devrin belgeleri (README, `arsiv/DEVIR-PROMPT-2026-12-10.md`). `git log` ile bak; atılmadıysa hatırlat. Koşum hattının yedi dosyası denetimden sonra ayrıca commit edilecek.

## 3 · Birlikte çalışma

Aşağıdakiler yürütücünün tercihleri ve projenin güvenilirliğini koruyan alışkanlıklardır. Gerekçesini görmediğin ya da işi gereksiz zorlaştıran bir şey olursa sor.

- **Dil ve rol.**
  - Yürütücüyle Türkçe, sade ve akan bir dille konuşulur; terimler ilk geçtikleri yerde açılır. Kesik madde dili, simge ve iç kod yığını anlaşılmıyor.
  - Kararlar (kapsam, gerçekçilik, protokol, rapor) onundur. Karar sorarken önce kavramı sade anlat, sonra seçenekleri artı ve eksisiyle, önerinle getir; kararları tek tek sor.
  - Kod, test ve simülatör işleri ve teknik alt kararlar senindir; seçimini ve gerekçesini kısaca bildir.
  - Jürinin sormayacağı usul ayrıntısını büyütme; basit ve raporda açıklanabilir yolu öner (10 Aralık: *"fazla düşünüyorsun"*).
- **Bağlam ve alt ajanlar.**
  - Uzun çıktıları (anatomi dosyaları, kayıt JSON'ları, regresyon ayrıntısı, uzun günlükler) doğrudan okuma; Sonnet 5.5 alt ajanına derlet. Modeli **açıkça** ver: alt ajanda `model: "sonnet"`, ayrı oturumda `model: "claude-sonnet-5-5"`; boş bırakılırsa Opus'u miras alır.
  - Kısa çıktılar (okuma betiğinin tablosu, `pytest -q`'nun son satırları, `zaman.txt`) doğrudan okunur. Alt ajanın kilit sayıları belgeye girmeden kısa bir betikle doğrulanır.
  - Ayrı oturuma ya da alt ajana verilen iş en sonda senin tarafından denetlenir.
- **Doğrula, tahmin etme.** Emin olmadığını koda, kayda ya da birincil kaynağa bak. Hesapla çıkan açıklamayı ölçülmüş gibi yazma. Yürütücüye bir söz atfetmeden önce kayda bak.
- **Asıl sorudan sapma.** Ölçüm yalnız bir kararı değiştirecekse ve en kısa hâliyle yapılır.
- **Git.** Okuma komutları serbest; commit, push ve dal işlemleri yürütücüde. Komutları mesajın düz metninde ver (`git add <dosyalar>`, `git commit -m "<tek satır>"`, `git push`); Co-Authored-By satırı eklenmez. "Commit ettim" denince `git log` ile bak.
- **Ölçümün dürüstlüğü.** Sonucu ya da bir kararı etkileyen ölçümün beklentisi koşudan önce yazılır ve commit'lenir; sonuç ayrı `sonuc.md`'ye, sonuçtan sonra fark edilenler ayrı bölüme yazılır.
- **Uzun koşu.** Dondurulmuş kopyadan (`arsiv/teshis/faz4_2026-09-26/dondur.py`, `kopya_ozet.py`); süresi önceden söylenir, yeni bir biçimin süresi kısa bir dumanla ölçülür; aynı anda iki ağır iş koşulmaz; makine uyanık tutulur; yürütücü yokken adımlar arasında beklenmez.
- **Belgeler.** Durum yalnız `v2/12`'de; kararlar karar günlüğünde (son K-278, 189 kayıt), geçerli hâlleri `v2/04`'te. Kayıt eklenince `arsiv/dogrulama/kayit_indeksi.py` koşulur. Belgeler yürütücünün sesiyle yazılır (kararlar birinci tekil, işler edilgen; "ajan", "öğrenci" ve emoji yok). Dosya silinmez, `arsiv/`e taşınır; paket kurulmaz; indirme izinle.
- **Rapor.** Yorum yalnız Sonuç ve Tartışma'da; her bilgi tek yerde; jürinin anlayacağı dil; sayfa sınırı 20; yalnız güncel proje (eski 1:50 dünya, JarmRout ve eski rakipler anılmaz).
- **Yapma.** Takvim uyarısı yapma. Hâkimiyet çalışması (kâğıt özetleri, jüri soru bankası) önerme; rapordan sonra.

## 4 · Okuma haritası

| öncelik | belge | ne için |
|---|---|---|
| 1 | `v2/12` | durum ve plan |
| 1 | `v2/01` · `v2/04` | problem, kapsam ve katkı · geçerli kararlar |
| 1 | `v2/06` | ön-kayıt: §0.4 (hüküm tablosu §0.4.6, ayrıntılar §0.4.7), §1, §3, §5, §7, §8, §9, §10 |
| 1 | koşum hattının dosyaları ve tasarım notu (§2) | ilk iş: son denetim |
| 1 | `arsiv/teshis/faz6_slot_duzeltme_2026-12-10/` (`beklenti.md`, `sonuc.md`) · `faz6_pencere_2026-12-09/sonuc.md` | kusur, düzeltme, son ölçüm |
| 1 · rapor | `rapor/00-PLAN.md` · `rapor/destek/17-yontem-denetimi.md` · `rapor/destek/18-yontem-plani.md` | Yöntem ve şekil planının malzemesi |
| 2 | `v2/18` · `v2/bilesen/00-DIZIN.md` | DESPARETE'nin tasarımı, değerleri, bayrakları |
| 2 | `arsiv/teshis/faz6_*` (`sonuc.md`) · `faz5_3_buyuk_olcum_2026-11-28/sonuc.md` | Faz 6'nın ölçümleri · DESPARETE'nin büyük ölçümü |
| 2 | `v2/05` · `v2/13` · `v2/07` · `v2/14` · `v2/08` | gözlem · kontrol düzlemi · simülatör · referans dünya · evre ölçüleri |
| 3 | `v2/02` · `v2/16` · `v2/03` | kaynaklar · kaynakça · yöntem kuralları |
| gerektikçe | `v2/kayit/KARAR-GUNLUGU.md` | bir K-xxx'in tarihçesi |

**Kod:** `sim2/` (simülatör; köken defteri `yapilandirma/kokenler.py`) · `protokoller/` (`desparete6*.py`, donmuş rakipler `aodv.py`, `olsrv2.py`, `babel.py`, `*_bicim.py`) · `analiz/` (`satir.py`, `istatistik.py`, `hucre.py`, yeni `ana_deney.py`) · `kalibrasyon/` (`kayip_anatomisi.py` ölçüm aracı, yeni `ana_deney_kosum.py`, `regresyon_satirlari.py`, `mimari_denetimi.py`, `kahin.py`, `aodv_uygunluk.py`) · `tests2/`.

## 5 · Tuzaklar

- **İki dünya.** `Konfig()`'un varsayılanı eski 1:50 dünyadır; deneyler `referans_2026`'da koşar (`--dunya referans_2026` ya da `DESPARETE_DUNYA=referans_2026`).
- **Zamanlama kusuru (K-274).** Eski kodda 256 s'den uzun koşular bozuktu; düzeltildi. Bir koşunun sağlığına korunum denetimi yetmez: kilitlenen ağda paketler "kuyrukta" doğru sayılır. Koşu sonundaki kuyruk doluluğuna ve süre anomalisine bak.
- **Regresyon tabanı `k274`.**
- **Python.** `py -3.11` ve `PYTHONIOENCODING=utf-8`; `-I` ile koşan betik ortam değişkenlerini görmez (`sys.stdout.reconfigure(encoding="utf-8")`); `Pool` kullanan betikte `if __name__ == "__main__":`. Python 3.11'de f-string ifadesinde ters bölü olmaz.
- **Satır sonları.** `v2/`'de `02`, `04`, `06`, `07`, `08`, `09`, `12`, `13`, `18` ve karar günlüğü CRLF; `01`, `03`, `05`, `14`, `16` LF. Kodun çoğu CRLF; README, `rapor/`, `arsiv/teshis/` notları ve betikleri LF. Yazmadan önce Python'la say ve koru; büyük değişikliği bayt düzeyinde bir betikle yap.
- **Donmuş dosyalar değişmez:** DESPARETE 6'nın ve rakiplerin kodu (`tests2/test_donma.py`), `v2/18` ve `v2/bilesen/`. Ön-kaydın bağlayıcı hükümleri (`v2/06` başlığı) değişmez.
- **δ ile R ayrıdır.** δ = 0,0326 ana deneyin eşiği; R = 0,0126 yalnız kısa pencerenin çözünürlüğü.
- **Birincil ölçü telemetridir** (`analiz/satir.py::donem_sayim(…, sinif="telemetri")`).
- **DESPARETE 6'nın fabrikası geçit ister:** `Desparete6(i, gecit)`.
- **Tam takım** asıl ağaçta koşulur (iki test kopyada olmayan dosyaları okur).
- **Kâhin tavan değildir;** bilgisi hiçbir protokol kararına girmez.
- **Arka plan işi** durdurulunca alt Python süreçleri yaşamaya devam edebilir; süreç listesine bak.
- **Bağlam sıkıştırılırsa** devam etmeden belgeleri ve kodu yeniden oku; sıkıştırmadan sonraki işleri hataya karşı denetle.

## 6 · Sık kullanılan komutlar

Bütün komutlar `py -3.11` ve `PYTHONIOENCODING=utf-8` ile koşar.

| komut | beklenen | süre |
|---|---|---|
| `-m pytest tests2 -q -p no:cacheprovider` (asıl ağaçta) | hepsi geçer (10 Aralık: 1365 passed, koşum hattının testleri yokken) | ~17 dk |
| `-m pytest tests2/test_ana_deney.py tests2/test_analiz.py -q` | koşum hattının testleri (61) | ~2 dk |
| `kalibrasyon/mimari_denetimi.py` | ihlal 0 | < 1 dk |
| `-u kalibrasyon/regresyon_satirlari.py uret <etiket>` · `karsilastir k274 <etiket> --izin teshis.koken_kovalari.DUYARSIZ,teshis.koken_kovalari.DUNYA_TANIMI,teshis.koken_kovalari.SINANMAMIS` | kod kimliği ve ilan edilen farklar dışında birebir | ~88 dk + < 1 dk |
| `arsiv/dogrulama/kayit_indeksi.py --kontrol` | indeks güncel (189 kayıt) | saniyeler |
| `arsiv/teshis/faz4_2026-09-26/dondur.py <klasör>/kopya` · `kopya_ozet.py <kopya> <commit>` | kopya commit'le birebir | dakikalar |
| `-u kalibrasyon/ana_deney_kosum.py plan --tohumlar 1003` | planın seçilen kesiti, simülasyon yok | saniyeler |
| `-u kalibrasyon/ana_deney_kosum.py kos --tohumlar 1003 [--hucreler …] [--kollar …]` | geliştirme tohumuyla koşu (duman); ana deney için `--tohumlar 2000-2039 --ana-deney` (yalnız mühürden sonra) | 14 çift, 1 tohum: ~3–4 sa (tahmin) |
| `-I analiz/ana_deney.py denetim …` · `-I analiz/ana_deney.py analiz …` | geçerlik denetimi · ön-kaydın tabloları (seçenekler betiğin başında) | saniyeler–dakikalar |
| `-u kalibrasyon/kayip_anatomisi.py --dunya referans_2026 --kol formasyon --sinif surekli --protokoller <p> --tohumlar <…> --kayit <json>` | düşme sebepleri ve ikincil ölçüler (teşhis aracı) | 8 işçide adım başına ~1–4 sa |

Koşu sürelerinin bütçesi `v2/12` §3'tedir.
