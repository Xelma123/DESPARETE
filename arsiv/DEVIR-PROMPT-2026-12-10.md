# BAŞLANGIÇ — bu projede çalışacak yeni ajan için

> Yürütücü bu dosyayı yeni bir ajana ilk mesaj olarak verir. Güncel: 10 Aralık 2026. Önceki sürüm `arsiv/DEVIR-PROMPT-2026-12-07.md`; daha eskileri `arsiv/DEVIR-PROMPT-*.md`.
>
> Bu dosya bir yön bulma kılavuzudur: projeye hâkim olman ve bugün nerede durduğumuzu öğrenmen için yazıldı. Bir kural kitabı değildir. Durum ve plan `v2/12`'de, kararlar `v2/04`'te ve karar günlüğündedir.

## 0 · İlk oturumda

Önce projeyi tanı:

- §4'teki belgeleri ve ilgili kodu oku.
- `git log --oneline -5` ve `git status --short` ile çalışma ağacına bak.
- Pencere ölçümü 10 Aralık 16:19'da bitti; sonucu henüz okunmadı (§2).
- İlk cevabında bir şey değiştirme. Yürütücüye Türkçe ve sade biçimde şunları anlat:
  - projeden ne anladığını;
  - bugün nerede durduğumuzu;
  - sıradaki işleri;
  - neyi doğruladığını, neyi varsaydığını.
- Sonra onunla birlikte yürü.

Kendi düşünceni ve önerini söylemekten çekinme. Yürütücü serbest düşünen ve sorun çözen bir çalışma arkadaşı ister. Gerçekçilik ve bilimsel güvenilirlik her şeyden önce gelir.

## 1 · Proje

**Ne.** Bir lise öğrencisinin, yani yürütücünün, TÜBİTAK 2204-A projesi (`v2/01`). Ana alanı Yazılım, tematik alanı Havacılık ve Uzay Bilimleri. Proje hedefi 19 Aralık 2026; resmî son başvuru 4 Ocak 2027.

**Konu.** Konu, küçük taktik İHA'lardan oluşan bir sürünün mesh ağında karıştırma (jamming) altında yönlendirmedir. İHA'lar telemetrilerini yer istasyonuna bağlı bir röle İHA'ya (geçit, düğüm 0) gönderir; komutlar ters yönde gider. Yerdeki ve havadaki karıştırıcılar bağları bozar ya da kanalı kilitler.

**Ürün: DESPARETE.** Açılımı *Distance-vector Evidence-based Swarm Protocol for Anti-jamming Routing in Electronic-warfare Tactical Environments*.

- Babel'in ailesinden bir uzaklık-vektörü protokolüdür.
- Karıştırmayı yalnız İHA'nın kendi telsizinin ölçebildiği kanıtlarla tanır.
- Karıştırmaya karşı mekanizmaları, tek anahtarla kapanan ayrı bir katmandadır. Katkıları bu anahtarla, ablasyonla ölçülür.
- Ölçülen sürüm DESPARETE 6'dır ve 1 Aralık'ta dondu (K-256). Protokolün geliştirilmesi 30 Kasım'da durdu (K-254).
- Tasarımı `v2/18` ve `v2/bilesen/` altında, kodu `protokoller/desparete6*.py` dosyalarındadır.

**Katkı** (`v2/01` §4) üç parçadır:

1. taktik İHA karıştırmasına özel, sızıntısız gözlem kurallı, kâhin referanslı, ön-kayıtlı ve doğrulanmış bir deney düzeneği;
2. protokolün kendisi;
3. taban protokollerin bu düzenekteki ölçümü.

**Ölçüm ortamı.** Ölçümler projenin kendi simülatöründe (`sim2/`; Python 3.11, kesikli olay) ve kaynaklı sayılarla tanımlı bir **referans dünyada** yapılır (`v2/14`).

- Referans dünya: 802.11b, 40 İHA, 33 km'lik alan.
- Birincil senaryo: düzen uçuşu; İHA'lardan geçide telemetri; alanın merkezindeki bir yer aracında karıştırıcı. Karıştırıcının ortalama gücü 10 W'tır; 15 s açık, 15 s sessiz çalışır.
- Ayrıca karıştırıcısız bir ikiz ve bir dayanıklılık senaryosu (10 s açık, 20 s sessiz) vardır.

**Karşılaştırma protokolleri.** `AODV-k`, `OLSRv2-b` ve `Babel-a`; üçü de RFC'lerine kural kural sadık yazıldı ve donduruldu. En güçlüleri Babel'dir. Kâhin, bağların gerçek kalitesini bilen bir ölçüm aracıdır; tavan değildir.

**Ölçü ve hüküm:**

- Birincil ölçü `PDR_açık`'tır: karıştırıcının açık dönemlerinde doğan telemetrinin teslim oranı (K-257).
- Hüküm eşleştirilmiş Wilcoxon, Holm düzeltmesi, karar eşiği δ = 0,0326 (referans dünyada ölçüldü, K-261) ve mekanizma kapısıyla verilir. Dört hüküm `v2/06` §0.4.6'da tek tablodadır: üstün · fark var, karıştırmaya özgü mekanizmaya bağlanamadı · aşağı · ayırt edilemedi (K-264).
- Tasarım hedefi Babel'den en az +0,05'tir; hükme girmez, hükmün yanında betimleyici yazılır (K-264, K-266).
- Dört hipotez vardır:
  - ana hipotez: üç şartla üstünlük;
  - kazancın karıştırmaya özgülüğü (fark-içinde-fark; eşiği δ_DiD = 0,0461);
  - farklı bir karıştırma düzeninde üstünlük;
  - karşılaştırma protokollerinin aynı karıştırmada farklı bozulması (AODV ↔ OLSRv2 ve AODV ↔ Babel, Holm m = 2; K-258, K-270).

**Plan.** Plan Faz 0–7'dir (K-168). Faz 6, ön-kayıt ve mühür aşamasıdır ve sürüyor; sırası gelen kararlarının hepsi kapandı. Faz 7 ana deneydir: 40 tohum (2000–2039), ~640 koşu, kabaca ~118 saat (K-267).

## 2 · Nerede duruyoruz (10 Aralık)

Ayrıntısı `v2/12` §1'dedir.

### Son oturumda kapananlar (9–10 Aralık)

- Faz 6'nın açık kararları yürütücüye tek tek, seçenekleriyle getirildi ve kapandı: "üstün"ün sayısal koşulu (K-264), saat sapmasının kapsam ilanı (K-265), tasarım hedefi ve 40 tohum (K-266), Aile 3'te yalnız kapı kolu (K-267), güven aralığı (K-268), kontrol yükünün ana ölçüsü (K-269), dördüncü hipotezin testi ve durdurma kuralı (K-270), evre ölçülerinin sabitleri (K-271), temas kaybı (K-272), RSSI ve dikey konum hatası (K-273).
- Ölçülenler: δ (K-261) ve köken defterinin koşullu üç kaydı (K-263). U2 ve U4 birim testleriyle geçti (`tests2/test_u2_u4_rakipler.py`).
- Analiz kodu: hükmü veren işlev ön-kayda uyduruldu (`analiz/istatistik.py::hukum`); iki ölçü eklendi (`analiz/satir.py::kontrol_paylari`, `temas_kaybi`).
- Mimari denetiminin gözlem kuralı (D17) bulguyu artık yalnız ana deneyin protokollerinde ve onların içe aktardığı modüllerde sayar; eski protokol dosyalarındaki okumalar bilgi olarak basılır (K-273).

### Biten, okunmamış: pencere ölçümü (K-263)

- Klasör `arsiv/teshis/faz6_pencere_2026-12-09/`: beklenti (`beklenti.md`), betik (`kosu.sh`) ve okuma (`oku.py`) koşudan önce yazıldı ve commit'lendi.
- Soru: DESPARETE ile Babel arasındaki fark, koşu ve ölçüm penceresi uzayınca değişiyor mu? (`v2/06` §8 koşul 1. Köken defterinde SINANMAMIŞ kalan son üç değer: ısınma, ölçüm bitişi, koşu bitişi.)
- Uzun pencere (ısınma 100, ölçüm bitişi 620, koşu bitişi 650 s), Babel ve DESPARETE 6, tohum 1200–1207, K-259'un standart pencereli referansına karşı. Koşular K-259'un dondurulmuş kopyasından yapıldı (`arsiv/teshis/faz6_duyarlilik_2026-12-02/kopya`, `2d19a47`).
- Babel adımı 9 Aralık 22:02 – 10 Aralık 07:21, DESPARETE adımı 07:21 – 16:19 sürdü; 16/16 koşu, hatasız (`zaman.txt`, `anatomi_*.txt`, `kayit_*.json`). Sonuç, devrin hazırlığında bilerek okunmadı.
- Okuma:
  - `py -3.11 -I arsiv/teshis/faz6_pencere_2026-12-09/oku.py`. Önce geçerlilik denetlenir (beklenti §5), sonra okuma kuralı uygulanır (beklenti §4).
  - Sonuç `sonuc.md`'ye yazılır; K-263'e ölçüm eki eklenir; `v2/04`, `v2/06`, `v2/12` güncellenir; commit komutları tek mesajda verilir.
  - BAĞIMSIZ çıkarsa pencere üçlüsü köken defterinde DUYARSIZ'a geçer; `v2/06` §8 koşul 1 ve §9'un pencere maddesi kapanır.
  - BAĞIMLI çıkarsa bu bir karardır: seçenekleri, gerekçesi ve önerinle yürütücüye getir.

### Sonra, sırayla

1. **Köken defterinin toplu güncellemesi** (`sim2/yapilandirma/kokenler.py`; sayım `v2/04` §9):
   - `kuyruk_kapasitesi` ve `saat_ofset_araligi_s`: gerekçelerine K-263'ün bugünkü dört protokolle ölçümü yazılır (BAĞLAMIYOR ya da DUYARSIZ; en büyük |Δ| +0,018); koşulları kapanır.
   - `saat_sapma_ppm`: DUYARSIZ'dan DÜNYA TANIMI'na geçer (K-265). DESPARETE 6'nın kısa penceredeki duyarlılığı (10 ppm −0,025, 40 ppm −0,034) gerekçeye ve rapora yazılır.
   - Pencere üçlüsü: ölçümün sonucuna göre.
   - Ardından mimari denetimi ve köken testleri. SINANMAMIŞ = 0 olmalı.
2. **Ana deneyin koşum ve analiz hattı** (K-272'de görüldü; kod işi senin):
   - Analiz modülü (`analiz/satir.py`, `analiz/hucre.py`) simülatörün tam sonuç satırıyla, ham bölümü dâhil, çalışır.
   - Ölçüm aracı (`kalibrasyon/kayip_anatomisi.py`) tam satırı koşu sırasında kurar ama kayda yalnız özet yazar. Ana deneyin verisini analiz tablolarına bağlayan bir koşum da yok.
   - Koşum tam satırı saklayacak (ya da analizin istediği her özeti hesaplayacak) biçimde hazırlanır; analiz betiği yazılır; hat, ana deney tohumları dışında küçük bir duman koşusuyla uçtan uca sınanır. Karar gerektiren bir yanı çıkarsa yürütücüye getir.
3. **Mühürün zaman kanıtı ve yeniden üretilebilirlik paketi** (`v2/06` §9, `v2/04` §10):
   - 14 Ekim denetiminin DD-15 ve DD-16'sı K-242'de Faz 6'ya bırakılmıştı; 10 Aralık'ta izden düştüğü görüldü ve belgelere geri yazıldı.
   - Denetimin önerisi `arsiv/denetim/DENETIM-RAPORU-2026-10-14.md`'de (DD-15, DD-16): sürüm sabitleyen dosya ve temiz klondan yeniden üretimin tarifi; sonuç dosyalarının SHA-256 manifesti; mühür commit'ine etiket ve harici zaman damgası.
   - Yöntem yürütücünün kararıdır: seçenekleri hazırla. Dış servis, araç kurulumu, indirme ve etiket itmek onun onayıyla ya da onun elindedir.
4. **Tam doğrulama:**
   - Tam test takımı, asıl ağaçta. Son tam koşu 2 Aralık'ta 1342 passed; sonra eklenen testler henüz tam takımda koşulmadı.
   - Regresyon (`k259`, 89 vaka). Simülatörün davranışı K-259'un kodundan beri değişmedi; birebir beklenir.
   - Mimari denetimi.
   - Ön-kaydın §8 koşul 2'sinde "PSR için kapı yazılacak" yazıyor (10 Eylül'den beri) ve §9'a 10 Aralık'ta eklendi. PSR'nin hesabını sınayan testler var (K-113, K-115; `tests2/test_kosum.py`'nin Y1 testleri, `test_olcum.py`, `test_cekirdek.py`). Bunların kapı sayılıp sayılamayacağına bak: sayılırsa §8'in metni güncellenir, sayılmazsa kapı yazılır.
5. **Raporun Yöntem'i:** "mutlaka kalacaklar" listesi ve plan yürütücüyle gözden geçirilir (`rapor/00-PLAN.md` §7, `rapor/destek/17-yontem-denetimi.md` §2, `rapor/destek/18-yontem-plani.md`).
6. **Mühür:** `v2/06` §9'un son maddesi, mühür sırasının son onayı yürütücüdedir.

**Faz 7'ye geçmeden** yürütücüye haber ver; ana deneyi parça parça koşma planını o anlatacak. Ana deney tohumları (2000–2039) mühürden önce hiçbir protokolle, duman koşusunda bile koşulmaz.

### Rapor

Rapor `rapor/` altındadır ve git dışıdır. Planı `rapor/00-PLAN.md`'dedir.

- Raporu yürütücü kendi cümleleriyle şablona yazıyor. Sen malzemeyi, sayıların kaynağını ve tuzakları verir, yazılanı denetlersin.
- Amaç ve Giriş düzyazı taslaktır (3 Aralık). Yöntem'in planı 7 Aralık'ta kuruldu; Yöntem mühürden sonra, ana deney koşarken, alt bölüm alt bölüm yazılır ve her biri onaya sunulur.
- Yeni bir karar verildiğinde gerekçesi `rapor/destek/11-sayilarin-gerekcesi.md`'ye ve `14-sayilar-tablosu.md`'ye de işlenir. Rapora giren cümlenin kaynağı `rapor/destek/13-dogrulama.md`'ye yazılır.
- Bulgular, Sonuç ve Tartışma, Öneriler ve Özet ana deneyden sonra yazılır.

### Çalışma ağacı

Son uzak commit K-273'tür (`75ee505`). Devirden önce yürütücüye iki commit komutu verildi: bu devrin belgeleri ve pencere ölçümünün ham çıktıları (`anatomi_*.txt`, `kayit_*.json`, `kayit_*.jsonl`, `zaman.txt`). `git log` ve `git status` ile atılıp atılmadıklarına bak; atılmadıysa yürütücüye hatırlat. Okumanın `sonuc.md`'si ve belge güncellemeleri ayrıca commit'lenir.

## 3 · Birlikte çalışma

Aşağıdakiler yürütücünün tercihleri ve projenin güvenilirliğini koruyan alışkanlıklardır. Gerekçesini görmediğin ya da işi gereksiz zorlaştıran bir şey olursa sor.

- **Dil ve rol.**
  - Yürütücüyle Türkçe, sade ve akan bir dille konuşulur; terimler ilk geçtikleri yerde açılır. Kesik madde dili, simge ve iç kod yığını anlaşılmıyor.
  - Kararlar (kapsam, gerçekçilik, protokol, rapor) onundur. Karar sorarken önce kavramı sade anlat, sonra seçenekleri artı ve eksisiyle, önerinle getir; kararları tek tek sor.
  - Kod, test ve simülatör işleri ve teknik alt kararlar senindir; seçimini ve gerekçesini kısaca bildir.
  - Onaylanmış bir karar yeni bir kanıt olmadan yeniden açılmaz.
- **Doğrula, tahmin etme.**
  - Emin olmadığın bir şeyi tahminle söyleme; koda, kayda ya da birincil kaynağa bak (yürütücü 9 Aralık'ta bunu açıkça istedi).
  - Belgeler, kod yorumları ve özetler, bu dosya da dâhil, bayat olabilir. Simülatörün neyi modellediğini hafızadan söyleme.
  - Hesapla çıkan bir açıklamayı ölçülmüş gibi yazma. Yürütücüye bir söz atfetmeden önce kayda bak.
- **Asıl sorudan sapma.** Ölçüm yalnız bir kararı değiştirecekse ve en kısa hâliyle yapılır. Yürütücü gereksiz ayrıntıya girilmesini istemiyor.
- **Git.**
  - Okuma komutları serbesttir. Commit, push ve dal işlemleri yürütücüdedir.
  - Komutları mesajın düz metninde ver: `git add <dosyalar>`, `git commit -m "<tek satır>"`, `git push`. Co-Authored-By satırı eklenmez.
  - "Commit ettim" denince `git log` ile bak.
- **Ölçümün dürüstlüğü.**
  - Sonucu ya da bir kararı etkileyen ölçümün beklentisi koşudan önce yazılır ve commit'lenir.
  - Sonuç ayrı bir `sonuc.md`'ye yazılır. Sonuç görüldükten sonra fark edilenler ayrı bölümde durur.
  - Ana deney tohumları (2000–2039) mühürden önce hiçbir protokolle koşulmaz.
- **Uzun koşu.**
  - Koşu dondurulmuş kopyadan yapılır (`arsiv/teshis/faz4_2026-09-26/dondur.py`, `kopya_ozet.py`).
  - Süresi önceden söylenir. Yeni bir koşu biçiminin süresini oranla tahmin etme, kısa bir dumanla ölç.
  - Aynı anda iki ağır iş koşulmaz; makine uyanık tutulur.
  - Partiler arasında yürütücü yokken bekleme; başındayken onay al.
- **Belgeler.**
  - Durum yalnız `v2/12`'de tutulur. Kararlar `v2/kayit/KARAR-GUNLUGU.md`'dedir (son K-273, 184 kayıt); geçerli hâlleri `v2/04`'tedir. Kayıt eklenince `arsiv/dogrulama/kayit_indeksi.py` koşulur.
  - Belgeler yürütücünün sesiyle yazılır: kararlar birinci tekil, işler edilgen; "ajan" ve "öğrenci" sözcükleri ve emoji kullanılmaz.
  - Dosya silinmez, `arsiv/`e taşınır. Paket kurulmaz; indirme izinle yapılır.
- **Rapor.**
  - Yorum yalnız Sonuç ve Tartışma'da yapılır; her bilgi tek yerde anlatılır.
  - Dil jürinin anlayacağı gibidir; sayfa sınırı 20'dir.
  - Yalnız güncel proje anlatılır: eski 1:50 dünya, JarmRout ve eski rakipler anılmaz.
- **Yapma.** Takvim uyarısı yapılmaz. Hâkimiyet çalışması (kâğıt özetleri, jüri soru bankası) önerilmez; rapordan sonra yapılır.

## 4 · Okuma haritası

| öncelik | belge | ne için |
|---|---|---|
| 1 | `v2/12` | durum ve plan |
| 1 | `v2/01` · `v2/04` | problem, kapsam ve katkı · geçerli kararlar |
| 1 | `v2/06` | ön-kayıt: hipotezler, karar kuralları (§0.4; hüküm tablosu §0.4.6), §8 koşullar, §9 açık maddeler, §10 değişiklikler |
| 1 | `arsiv/teshis/faz6_pencere_2026-12-09/` (`beklenti.md`, `kosu.sh`, `oku.py`) | biten, okunmamış pencere ölçümü |
| 1 | `v2/18` · `v2/bilesen/00-DIZIN.md` · `B1`…`B7` | DESPARETE'nin tasarımı, kuralları ve değerleri |
| 1 · rapor | `rapor/00-PLAN.md` · `rapor/destek/17-yontem-denetimi.md` · `rapor/destek/18-yontem-plani.md` | raporun planı, Yöntem'in denetimi ve planı |
| 2 | `arsiv/teshis/faz6_duyarlilik_2026-12-02/` · `faz6_rician_2026-12-08/` · `faz6_delta_2026-12-08/` · `faz6_kosullu_duyarsiz_2026-12-09/` (`sonuc.md`) | Faz 6'nın ölçümleri |
| 2 | `arsiv/teshis/faz5_3_buyuk_olcum_2026-11-28/sonuc.md` · `faz5_7_kapanis_2026-11-30/sonuc.md` | DESPARETE'nin büyük ölçümü ve donması |
| 2 | `v2/05` · `v2/13` · `v2/07` · `v2/14` · `v2/08` | protokolün gördüğü · yapabildiği · simülatör · referans dünya · evre ölçüleri |
| 2 | `arsiv/denetim/DENETIM-RAPORU-2026-10-14.md` (DD-15, DD-16) | mühürün zaman kanıtı ve yeniden üretilebilirlik |
| 3 | `v2/02` · `v2/16` · `v2/03` | kaynaklar · kaynakça · yöntem kuralları |
| gerektikçe | `v2/kayit/KARAR-GUNLUGU.md` | bir K-xxx'in tarihçesi |

**Kod:**

| yer | ne |
|---|---|
| `sim2/` | simülatör: `kanal/dunya.py::referans_2026`, `kanal/yayilim.py` (bütün alımların kaybı tek kapıdan), `kosum/` (koşu, gönderim, kontrol düzlemi, tampon, sonuç satırı), `olcum/` (paket defteri, evre), `gozlem/` (protokolün görebildikleri), `yapilandirma/kokenler.py` (köken defteri, 8 kova) |
| `protokoller/` | `desparete6*.py` (ölçülen sürüm) · `aodv.py`, `olsrv2.py`, `babel.py` ve `*_bicim.py` (donmuş karşılaştırma protokolleri) · eskiler: `desparete.py`, `desparete5*.py`, `jarmrout*.py`, `olsr.py`, `aomdv.py` (yalnız eski regresyon vakaları için) |
| `analiz/` | `satir.py` (`PDR_açık` ve dönem sayımı, birincil yalnız telemetri; `kontrol_paylari`, K-269; `temas_kaybi`, K-272) · `istatistik.py` (hüküm, Holm, bootstrap güven aralığı) · `hucre.py` (istatistik planı, ailelerin tabloları) |
| `kalibrasyon/` | `kayip_anatomisi.py` (ölçüm aracı) · `kahin.py` · `regresyon_satirlari.py` · `mimari_denetimi.py` (D17: okunan gözlem alanı → köken kaydı, ana deneyin protokollerinde, K-273) · `aodv_uygunluk.py` (protokol fabrikası ve DESPARETE'nin kolları) · `dunya_secimi.py` |
| `tests2/` | otomatik testler; `test_donma.py` donmuş dosyaları kilitler; `test_kosum.py::_konfig` küçük test dünyasını kurar |

## 5 · Tuzaklar

- **İki dünya.** `Konfig()`'un varsayılanı eski 1:50 dünyadır. Deneyler `referans_2026` dünyasında koşar (`--dunya referans_2026` ya da `DESPARETE_DUNYA=referans_2026`).
- **Python.**
  - Komutlar `py -3.11` ile ve `PYTHONIOENCODING=utf-8` ortamıyla koşar.
  - `-I` ile koşan betik ortam değişkenlerini görmez; çıktıyı `sys.stdout.reconfigure(encoding="utf-8")` ile ayarla.
  - `Pool` kullanan betikte `if __name__ == "__main__":` gerekir.
- **Satır sonları dosyadan dosyaya değişir.** `v2/`'de `02`, `04`, `06`, `07`, `08`, `09`, `12`, `13`, `18` ve karar günlüğü CRLF; `01`, `03`, `05`, `14`, `16` LF. Kodun çoğu CRLF; README, `rapor/` ve `arsiv/teshis/` notları LF. Depo `core.autocrlf=true` ile LF saklar. Yazmadan önce dosyanın satır sonunu Python'la say ve koru; Edit aracı korur, büyük değişikliği bayt düzeyinde bir betikle yap.
- **Donmuş dosyalar değişmez:** DESPARETE 6'nın ve rakiplerin kodu (`tests2/test_donma.py` kilitler), tasarım belgeleri `v2/18` ve `v2/bilesen/`. Ön-kaydın bağlayıcı hükümleri de değişmez (`v2/06` başlığı).
- **δ ile R ayrıdır.** Ana deneyin karar eşiği δ = 0,0326'dır; R = 0,0126 yalnız kısa pencerenin çözünürlüğüdür (K-224). İkisi karıştırılmaz.
- **Birincil ölçü telemetridir.** `analiz/satir.py::donem_sayim(…, sinif="telemetri")`, yön ayrımı olmayan eski satırlarda hata verir.
- **Analiz tam satır ister.** `analiz/` işlevleri sonuç satırının ham bölümünü okur; ölçüm aracının kaydı yalnız özettir (§2, iş 2).
- **DESPARETE 6'nın fabrikası geçit ister:** `Desparete6(i, gecit)`; öteki protokoller sınıfın kendisiyle kurulur.
- **Tam takım** dondurulmuş kopyada değil, asıl ağaçta koşulur; iki test kopyada olmayan dosyaları okur.
- **Kâhin tavan değildir.** Girişimi görmez; bilgisi protokole girmez.
- **Uzun arka plan işi.**
  - Uzun pencere (650 s) koşusu standart pencerenin (350 s) ~5,5 katı sürdü; süre koşu uzunluğuyla doğru orantılı büyümüyor.
  - Eski bir gözleme göre kabuk ~9,5 saatte kesilebiliyordu; pencere ölçümünde kabuk 18 sa 16 dk kesilmeden sürdü. Betikler biten adımı ve ara kayıttaki koşuları atlar.
  - Bir arka plan işi durdurulunca alt Python süreçleri yaşamaya devam edebilir; süreç listesine bak.
- **Bağlam sıkıştırılırsa** devam etmeden önce belgeleri ve kodu yeniden oku; sıkıştırmadan sonra yaptığın işleri hataya karşı denetle.

## 6 · Sık kullanılan komutlar

Bütün komutlar `py -3.11` ve `PYTHONIOENCODING=utf-8` ile koşar.

| komut | beklenen | süre |
|---|---|---|
| `-m pytest tests2 -q` (asıl ağaçta) | hepsi geçer (2 Aralık: 1342 passed; sonra testler eklendi) | ~15–20 dk |
| `kalibrasyon/mimari_denetimi.py` | ihlal 0 | < 1 dk |
| `-u kalibrasyon/regresyon_satirlari.py uret <etiket>` · `karsilastir k259 <etiket>` | ilan edilen farklar dışında birebir (taban `k259`, 89 vaka) | ~75 dk + < 1 dk |
| `arsiv/dogrulama/kayit_indeksi.py --kontrol` | indeks güncel (184 kayıt) | saniyeler |
| `arsiv/teshis/faz4_2026-09-26/dondur.py <klasör>/kopya` · `kopya_ozet.py <kopya> <commit>` | kopya commit'le birebir | dakikalar |
| `-I arsiv/teshis/faz6_pencere_2026-12-09/oku.py` | geçerlilik ve okuma tablosu (beklenti §4–§5) | saniyeler |
| `-u kalibrasyon/kayip_anatomisi.py --dunya referans_2026 --kol formasyon --sinif surekli --protokoller <p> --tohumlar <…> --kayit <json>` | düşme sebepleri ve ikincil ölçüler | 8 işçide adım başına ~0,2–5 sa (350 s'lik koşu) |

Koşu sürelerinin bütçesi `v2/12` §3'tedir.
