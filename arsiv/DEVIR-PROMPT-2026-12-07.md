# BAŞLANGIÇ — bu projede çalışacak yeni ajan için

> Yürütücü bu dosyayı yeni bir ajana ilk mesaj olarak verir. Güncel: 7 Aralık 2026. Önceki sürüm `arsiv/DEVIR-PROMPT-2026-12-02.md`; daha eskileri `arsiv/DEVIR-PROMPT-*.md`.
>
> Bu dosya bir yön bulma kılavuzudur: projeye hâkim olman ve bugün nerede durduğumuzu öğrenmen için yazıldı. Bir kural kitabı değildir. Durum ve plan `v2/12`'de, kararlar `v2/04`'te ve karar günlüğündedir.

## 0 · İlk oturumda

Önce projeyi tanı:

- §4'teki belgeleri ve ilgili kodu oku.
- `git log --oneline -5` ve `git status --short` ile çalışma ağacına bak.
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
- Ölçülen sürüm DESPARETE 6'dır ve 1 Aralık'ta dondu (K-256).
- Tasarımı `v2/18` ve `v2/bilesen/` altında, kodu `protokoller/desparete6*.py` dosyalarındadır.
- Protokolün geliştirilmesi 30 Kasım'da durdu (K-254).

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
- Tasarım hedefi Babel'den en az +0,05'tir. Hüküm ise karar eşiği δ, Holm düzeltmeli eşleştirilmiş Wilcoxon ve mekanizma kapısıyla verilir (`v2/06` §0.4).
- Dört hipotez vardır:
  - ana hipotez: üç şartla üstünlük;
  - kazancın karıştırmaya özgülüğü (fark-içinde-fark);
  - farklı bir karıştırma düzeninde üstünlük;
  - karşılaştırma protokollerinin aynı karıştırmada farklı bozulması (K-258).

**Plan.** Plan Faz 0–7'dir (K-168). Faz 6, ön-kayıt ve mühür aşamasıdır ve sürüyor. Faz 7 ana deneydir: 40 tohum (2000–2039), ~720 koşu, ~130 saat.

## 2 · Nerede duruyoruz (7 Aralık)

### Faz 6

Ayrıntısı `v2/12` §1–2'dedir.

**Bitenler:**

- KR-2 ve ölçüm aracı (K-257); regresyon `k257`.
- Dördüncü hipotezin daraltılması (K-258).
- K-259'un kodu (alımda ek kayıp ayarı); regresyon `k259`, 89 vaka; tam takım 1342 passed.
- Duyarlılık ölçümünün alan ve güç kalibrasyonu; duman koşusu.
- Parti 1 (referans ve 20 İHA) ve parti 2 (60 İHA). Hepsi geçerli.

**Hemen sırada: K-259'un bitirilmesi.**

- Parti 3 (6 ve 12 dB ek kayıp) 7 Aralık'ta yürütücünün kararıyla durduruldu; yeni oturumda baştan koşulacak.
  - Komut: `sh arsiv/teshis/faz6_duyarlilik_2026-12-02/kosu_kosular.sh parti3`.
  - Koşu dondurulmuş kopyadan yapılır ve ~5–7 saat sürer. Başlatmadan önce yürütücüye söyle.
- Bitince `oku.py` beklentinin okuma kuralını uygular. Okuma `sonuc.md` §3'e yazılır; ardından K-259'a ölçüm eki eklenir ve belgeler güncellenir. Sonra bütün dosyalar için commit komutları verilir.
- `sonuc.md` §3.3'te okumadan önce yazılmış bir not var: satırdaki telemetri oranının ham listeyle eşitliği koşu koşu denetlenemiyor. Okumada bu not dikkate alınır.

**Sonra:**

- Ölçümler: δ gürültüsü (1100–1119), pencere üçlüsü, R ve DUYARSIZ'ların yeniden okunması, kâhinin 96 örnekle yakınsaması, ortam duyarlılığı, Rician K'nın keşifsel tekrarı, U2–U4'ün kalanı.
- `v2/06` §9'un açık maddeleri.
- Ardından mühür.

Faz 6'nın kararlarını yürütücü sırası gelince verir: Aile 3 kolları, "üstün"ün sayısal koşulu ve teknik maddeler. Her birini seçenekleriyle, sırası geldiğinde getir.

**Faz 7'ye geçmeden** yürütücüye haber ver; ana deneyi parça parça koşma planını o anlatacak.

### Rapor

Rapor `rapor/` altındadır ve git dışıdır. Planı `rapor/00-PLAN.md`'dedir.

- Raporu yürütücü kendi cümleleriyle şablona yazıyor.
- Malzeme 3 Aralık'ta baştan kuruldu:
  - her bilgi tek yerde anlatılıyor;
  - Amaç, Giriş ve Yöntem düzyazı taslak olarak yazıldı;
  - destek dosyaları `rapor/destek/` altında.
- Amaç'ın ikinci hedefine DESPARETE eklendi (3 Aralık). Hedef artık dört protokolün karıştırma altındaki kaybıdır; hipotezler değişmedi.
- **Yöntem yeniden planlanacak (7 Aralık).**
  - Yürütücü 3 Aralık taslağını beğenmedi: gereksiz uzatmalar, tekrarlar ve özensiz bir yazım var.
  - Projeyle ilgili hiçbir bilginin eksik bırakılmamasını istedi.
  - Denetim, "mutlaka kalacaklar" listesi ve bir öneri `rapor/destek/17-yontem-denetimi.md`'de.
  - Bu, yeni oturumun ilk rapor işidir. Planı yürütücüyle birlikte kur; taslağa ondan sonra dokun.
- Bulgular, Sonuç ve Tartışma, Öneriler ve Özet ana deneyden sonra yazılır.

### Çalışma ağacı

Son commit `2d19a47`'dir. Commit'lenmemiş dosyalar:

- `v2/04`, `v2/12`, `README.md`;
- `arsiv/DEVIR-PROMPT-2026-12-02.md`;
- `arsiv/teshis/faz6_duyarlilik_2026-12-02/` altındaki çıktılar: kalibrasyon, duman, parti 1–2, betikler, `oku.py`, `sonuc.md`, `zaman.txt`.

Yürütücü partili ölçümde commit komutlarının, ölçüm ve sonucu bitince tek mesajda verilmesini ister.

## 3 · Birlikte çalışma

Aşağıdakiler yürütücünün tercihleri ve projenin güvenilirliğini koruyan alışkanlıklardır. Gerekçesini görmediğin ya da işi gereksiz zorlaştıran bir şey olursa sor.

- **Dil ve rol.**
  - Yürütücüyle Türkçe, sade ve akan bir dille konuşulur; terimler ilk geçtikleri yerde açılır.
  - Kararlar (kapsam, gerçekçilik, protokol, rapor) onundur. Sen seçenekleri hazırlar ve önerini söylersin.
  - Onaylanmış bir karar yeni bir kanıt olmadan yeniden açılmaz.
- **Git.**
  - Okuma komutları serbesttir. Commit, push ve dal işlemleri yürütücüdedir.
  - Komutları mesajın düz metninde ver: `git add …`, `git commit -m "<tek satır>"`, `git push`. Co-Authored-By satırı eklenmez.
  - "Commit ettim" denince `git log` ile bak.
- **Ölçümün dürüstlüğü.**
  - Sonucu ya da bir kararı etkileyen ölçümün beklentisi koşudan önce yazılır ve commit'lenir.
  - Sonuç ayrı bir `sonuc.md`'ye yazılır. Sonuç görüldükten sonra fark edilenler ayrı bölümde durur.
  - Ana deney tohumları (2000–2039) mühürden önce hiçbir protokolle koşulmaz.
- **Uzun koşu.**
  - Koşu dondurulmuş kopyadan yapılır (`arsiv/teshis/faz4_2026-09-26/dondur.py`, `kopya_ozet.py`).
  - Süresi önceden söylenir. Aynı anda iki ağır iş koşulmaz; makine uyanık tutulur.
  - Partiler arasında yürütücü yokken bekleme; başındayken onay al.
- **Doğrula.**
  - Belgeler, kod yorumları ve özetler, bu dosya da dâhil, bayat olabilir.
  - Bir iddiayı kodla, ölçümle ya da birincil kaynakla doğrula. Yürütücüye bir söz atfetmeden önce kayda bak.
  - Simülatörün neyi modellediğini hafızadan söyleme.
- **Belgeler.**
  - Durum yalnız `v2/12`'de tutulur. Kararlar `v2/kayit/KARAR-GUNLUGU.md`'dedir (son K-259, 170 kayıt); geçerli hâlleri `v2/04`'tedir.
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
| 1 | `v2/18` · `v2/bilesen/00-DIZIN.md` · `B1`…`B7` | DESPARETE'nin tasarımı, kuralları ve değerleri |
| 1 | `v2/06` | ön-kayıt: hipotezler, karar kuralları, güç yöntemi, §9 açık maddeler, §10 değişiklikler |
| 1 | `arsiv/teshis/faz6_duyarlilik_2026-12-02/` (`beklenti.md`, `sonuc.md`, `kosu_kosular.sh`, `oku.py`) | yarım kalan duyarlılık ölçümü |
| 1 · rapor | `rapor/00-PLAN.md` · `rapor/02`–`04` · `rapor/destek/17-yontem-denetimi.md` | raporun planı, taslaklar, Yöntem'in denetimi |
| 2 | `v2/05` · `v2/13` · `v2/07` · `v2/14` | protokolün gördüğü · yapabildiği · simülatör · referans dünya |
| 2 | `arsiv/teshis/faz5_3_buyuk_olcum_2026-11-28/sonuc.md` · `faz5_7_kapanis_2026-11-30/sonuc.md` · `faz6_kr2_yon_2026-12-02/sonuc.md` | son büyük ölçümler |
| 3 | `v2/02` · `v2/16` · `v2/03` · `v2/08` | kaynaklar · kaynakça · yöntem kuralları · evre ölçüleri |
| gerektikçe | `v2/kayit/KARAR-GUNLUGU.md` | bir K-xxx'in tarihçesi |

**Kod:**

| yer | ne |
|---|---|
| `sim2/` | simülatör: `kanal/dunya.py::referans_2026`, `kanal/yayilim.py` (bütün alımların kaybı tek kapıdan), `kosum/` (koşu, gönderim, kontrol düzlemi, tampon), `olcum/` (paket defteri, evre), `gozlem/` (protokolün görebildikleri) |
| `protokoller/` | `desparete6*.py` (ölçülen sürüm) · `aodv.py`, `olsrv2.py`, `babel.py` ve `*_bicim.py` (donmuş karşılaştırma protokolleri) · eskiler: `desparete.py`, `desparete5*.py`, `jarmrout*.py`, `olsr.py`, `aomdv.py` (yalnız eski regresyon vakaları için) |
| `analiz/` | `satir.py` (`PDR_açık`, birincil yalnız telemetri), `hucre.py` (istatistik planı) |
| `kalibrasyon/` | `kayip_anatomisi.py` · `kahin.py` · `regresyon_satirlari.py` · `mimari_denetimi.py` · `aodv_uygunluk.py` (protokol fabrikası ve DESPARETE'nin kolları) · `dunya_secimi.py` |
| `tests2/` | otomatik testler; `test_donma.py` donmuş dosyaları kilitler |

## 5 · Tuzaklar

- **İki dünya.** `Konfig()`'un varsayılanı eski 1:50 dünyadır. Deneyler `referans_2026` dünyasında koşar (`--dunya referans_2026` ya da `DESPARETE_DUNYA=referans_2026`).
- **Python.**
  - Komutlar `py -3.11` ile ve `PYTHONIOENCODING=utf-8` ortamıyla koşar.
  - `-I` ile koşan betik ortam değişkenlerini görmez; çıktıyı `sys.stdout.reconfigure(encoding="utf-8")` ile ayarla.
  - `Pool` kullanan betikte `if __name__ == "__main__":` gerekir.
- **Satır sonları.** `v2/` belgelerinin ve kodun çoğunda satır sonu CRLF'dir ve korunur. Edit aracı korur; büyük değişikliği bayt düzeyinde bir betikle yap ve `\r\n` sayısını denetle.
- **Birincil ölçü telemetridir.** `analiz/satir.py::donem_sayim(…, sinif="telemetri")`, yön ayrımı olmayan eski satırlarda hata verir.
- **Tam takım** dondurulmuş kopyada değil, asıl ağaçta koşulur; iki test kopyada olmayan dosyaları okur.
- **Kâhin tavan değildir.** Girişimi görmez; bilgisi protokole girmez.
- **Uzun arka plan işi.**
  - Kabuk ~9,5 saatte kesilebilir; adımlar 8 saatin altında tutulur ve betik biten adımı atlar.
  - Bir arka plan işi durdurulunca alt Python süreçleri yaşamaya devam edebilir; süreç listesine bak.
- **Bağlam sıkıştırılırsa** devam etmeden önce belgeleri ve kodu yeniden oku.

## 6 · Sık kullanılan komutlar

Bütün komutlar `py -3.11` ve `PYTHONIOENCODING=utf-8` ile koşar.

| komut | beklenen | süre |
|---|---|---|
| `-m pytest tests2 -q` (asıl ağaçta) | `1342 passed` (2 Aralık) | ~15–20 dk |
| `kalibrasyon/mimari_denetimi.py` | ihlal 0 | < 1 dk |
| `-u kalibrasyon/regresyon_satirlari.py uret <etiket>` · `karsilastir k259 <etiket>` | ilan edilen farklar dışında birebir (taban `k259`, 89 vaka) | ~75 dk + < 1 dk |
| `arsiv/dogrulama/kayit_indeksi.py --kontrol` | indeks güncel (170 kayıt) | saniyeler |
| `arsiv/teshis/faz4_2026-09-26/dondur.py <klasör>/kopya` · `kopya_ozet.py <kopya> <commit>` | kopya commit'le birebir | dakikalar |
| `sh arsiv/teshis/faz6_duyarlilik_2026-12-02/kosu_kosular.sh parti3` | K6 ve K12, 4 adım, 8 tohum; biten adım atlanır | ~5–7 sa |
| `-I arsiv/teshis/faz6_duyarlilik_2026-12-02/oku.py` | beş ayarın okuma tablosu, beklenti §5–§6 | saniyeler |
| `-u kalibrasyon/kayip_anatomisi.py --dunya referans_2026 --kol formasyon --sinif surekli --protokoller <p> --tohumlar <…> --kayit <json>` | düşme sebepleri ve ikincil ölçüler | 8 işçide adım başına ~0,2–5 sa |

Koşu sürelerinin bütçesi `v2/12` §3'tedir.
