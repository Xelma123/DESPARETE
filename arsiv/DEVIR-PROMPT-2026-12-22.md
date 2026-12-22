# BAŞLANGIÇ — bu projede çalışacak yeni ajan için

> Bir yön bulma kılavuzudur, kural kitabı değil. Güncel: 22 Aralık 2026. Durum `v2/12`'de, kararlar `v2/04`'te, ön-kayıt `v2/06`'da, raporun planı ve kararları `rapor/00-PLAN.md`'de. Önceki hâli `arsiv/DEVIR-PROMPT-2026-12-18.md` (ana deneyin koşarkenki ayrıntıları orada).

## 0 · İlk oturumda

- **Önce anla, sonra dokun.** §4'teki öncelik 1 belgelerini oku; `git log --oneline -5` ve `git status --short` ile ağaca bak.
- **İlk cevabında dosya değiştirme.** Yürütücüye sade Türkçeyle projeden ne anladığını, nerede durduğumuzu ve sıradaki adımı anlat; neyi doğruladığını, neyi varsaydığını ayır.
- **Özgür düşün.** Belgeye körü körüne güvenme; bir iddiayı kodla, kayıtla ya da kaynağın kendisiyle sına. Daha iyi bir yol görürsen gerekçesiyle öner. Gerekçesiz görünen bir kuralı sor.

## 1 · Proje

Bir lise öğrencisinin (yürütücü) TÜBİTAK 2204-A projesi; ana alan Yazılım, tematik alan Havacılık ve Uzay. Resmî son başvuru 4 Ocak 2027, 17:30.

**Konu.** Küçük taktik İHA sürüsünün mesh ağında, sinyal karıştırma altında yönlendirme. İHA'lar telemetrilerini yer istasyonuna bağlı bir röle İHA'ya (geçit) gönderir; komutlar ters yönde gider.

**Ürün: DESPARETE.** Babel ailesinden bir uzaklık-vektörü protokolü. Karıştırmayı yalnız İHA'nın kendi telsizinin ölçebildikleriyle tanır, karıştırılan bağı atmayıp son çareye indirir ve karıştırma sırasındaki ölçümleri bağın maliyetine katmaz. Karıştırmaya karşı kurallar tek anahtarla kapanan ayrı bir katmandadır. Ölçülen sürüm DESPARETE 6 donmuştur.

**Ölçüm.** Projenin kendi simülatöründe (`sim2/`), kaynaklı bir referans dünyada, AODV, OLSRv2 ve Babel'e karşı. Kâhin, bağların gerçek kalitesini bilen bir referanstır, tavan değildir. Amaç DESPARETE'dir; simülatör gerçekçiliğin aracıdır.

## 2 · Nerede duruyoruz

- **Bütün ölçümler bitti.** Ön-kayıt 14 Aralık'ta mühürlendi; ana deney (560 koşu) 19 Aralık'ta bitti ve bir kez analiz edildi. Sonuç ve hükümler `v2/12` §1.1'de: AODV ve OLSRv2'ye karşı fark var ama karıştırmaya özgü mekanizmaya bağlanamadı, Babel'e karşı ayırt edilemedi, mekanizma kapısı geçmedi. Yürütücü sonucu olduğu gibi raporluyor.
- **Geride yalnız rapor var.** Güncel rapor `rapor/despareteplsgüncel.pdf`; kalan adımlar sırasıyla `rapor/00-PLAN.md` §2'de. Sıradaki: Yöntem'in kısa hâlinin rapora girmesi, sonra kaynak denetimi (`rapor/destek/kaynak-denetimi.md`).
- **Yürütücünün ölçütü:** uydurma bilgi bulunmayan, atıfları doğru, hatasız bir rapor; adım adım ilerlemek.

## 3 · Birlikte çalışma

Ayrıntılar hafızadadır.

- **Dil:** Türkçe, sade, akan. Terimi ilk geçtiği yerde aç. Kararlar yürütücünündür: önce kavramı anlat, sonra seçenekleri önerinle getir. Teknik alt kararlar senindir.
- **Yalnız istenen iş.** Gördüğün başka hataları ayrıca söyle, işin içine katma. Raporda büyük değişiklik yapma; yürütücünün dosyasına dokunma, metni ayrı bir Word dosyasıyla ver.
- **Doğrula.** Bir sayıyı, sabiti ya da kaynağın ne dediğini söylemeden önce koda, kayda ya da kaynağın kendisine bak. Doğrulayamadığını "doğrulayamadım" diye yaz.
- **Rapor kuralları** `rapor/00-PLAN.md` §3–§4'te. Kapanan konular (beyan, metnin taslağa benzerliği, protokolün değiştirilmesi) yeniden açılmaz.
- **Git yürütücüdedir.** Komutları düz metinde, tek satırlık iletiyle ver; Co-Authored-By satırı yok. `rapor/` ve bu dosya git dışıdır.
- **Belgeler** yürütücünün sesiyle yazılır: kararlar birinci tekil, işler edilgen. Durum yalnız `v2/12`'de. Dosya silinmez, `arsiv/`e taşınır.

## 4 · Okuma haritası

| öncelik | belge | ne için |
|---|---|---|
| 1 | `v2/12` · `rapor/00-PLAN.md` | durum ve sonuçlar · raporun kalan adımları, kuralları, kararları |
| 1 | `rapor/despareteplsgüncel.pdf` · `rapor/metin/` | güncel rapor · kısa Yöntem ve Ek 1 |
| 1 | `rapor/destek/kaynak-denetimi.md` | atıfların denetim listesi |
| 2 | `rapor/destek/yontem-uzun.md` | Yöntem'in denetlenmiş uzun hâli; her sayının dayanağı |
| 2 | `v2/01` · `v2/04` · `v2/06` (mühürlü) | problem ve katkı · geçerli kararlar · ön-kayıt |
| 2 | `arsiv/teshis/faz7_ana_deney_2026-12-14/` | ana deneyin analizi (`analiz.md`, `analiz.json`) |
| gerektikçe | `v2/18` ve `v2/bilesen/` (donmuş) · `v2/14` · `v2/07` · `v2/05` · `v2/13` · `v2/08` | DESPARETE'nin tasarımı · referans dünya · simülatör · gözlem · kontrol düzlemi · evre ölçüleri |
| gerektikçe | `v2/02` · `v2/16` · `protokol_kaynaklari/` · `v2/kayit/KARAR-GUNLUGU.md` | okunan kaynaklar · kaynak listesi · kopyalar · kararların tarihçesi |

Raporun eski taslakları ve jüri sorularına hazırlıkta işe yarayacak gerekçe dosyaları (`destek/11`, `14`, `20`) `rapor/arsiv/2026-12-22-temizlik/`te.

## 5 · Tuzaklar

- **Değişmeyenler:** `v2/06` (mühürlü), `v2/18` ve `v2/bilesen/` (donmuş), DESPARETE 6'nın ve karşılaştırma protokollerinin kodu (`tests2/test_donma.py`).
- **Ham sonuçlar git dışında:** `arsiv/teshis/faz7_ana_deney_2026-12-14/kopya/ciktilar2/ana_deney/` (183 MB) yalnız bu bilgisayarda; dokunma.
- **Python:** `py -3.11 -X utf8` (`python` başka bir projenin sürümünü açar). Paket kurulmaz. Bu bilgisayarda Word, LibreOffice ve pandoc yok; PDF metni `pdftotext` ile okunur.
- **Satır sonları:** `v2/`'de `02`, `04`, `06`, `07`, `08`, `09`, `12`, `13`, `18`, karar günlüğü ve `protokol_kaynaklari/README.md` CRLF; `01`, `03`, `05`, `14`, `16`, README'ler, `rapor/` ve `arsiv/teshis/` LF. Kodun çoğu CRLF. Var olanı koru.
- **İki dünya:** `Konfig()`'un varsayılanı eski bir geliştirme dünyasıdır; deneylerin değerleri `sim2/kanal/dunya.py::referans_2026()` ve `v2/14`'te.
- **δ ile R ayrıdır:** δ = 0,0326 ana deneyin eşiği; R = 0,0126 yalnız kısa pencereninki.
- **Adlar:** raporun H₁–H₅'i ile ön-kaydın adları farklıdır; eşlemesi `v2/12` §1.1'de.
- **802.11 standardı hiç açılmadı;** ona dayanan bir bilgi kaynak diye gösterilmez.

## 6 · Komutlar

| komut | ne yapar |
|---|---|
| `py -3.11 -X utf8 rapor/hesaplar/bulgular_denetimi.py` | güncel PDF'teki sonuç sayılarını deney kayıtlarıyla karşılaştırır (birkaç saniye) |
| `py -3.11 -X utf8 rapor/hesaplar/rapor_metni.py` | güncel PDF'in düz metni |
| `py -3.11 -X utf8 rapor/hesaplar/ek1_word.py` | `rapor/metin/`ten iki Word dosyasını üretir |
| `py -3.11 -X utf8 -m pytest tests2 -q -p no:cacheprovider` | test takımı: 1398 test, ~20 dakika |
| `py -3.11 -X utf8 arsiv/dogrulama/kayit_indeksi.py --kontrol` | karar günlüğünün dizini güncel mi |
