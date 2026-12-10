# Faz 6 · geri çekilme sayımının düzeltmesi ve pencere sorusunun yeniden ölçümü (K-274) — beklenti

> 10 Aralık 2026 · karar K-274 · **koşudan önce yazıldı**; commit'le girer, koşular ondan sonra yapılır. Okuma betikleri (`oku.py`, `oncesi_birebir.py`) de koşudan önce yazıldı ve sahte kayıtlarla sınandı. Sonuç ayrı `sonuc.md`'ye yazılır, bu dosyaya dokunulmaz.

## 1 · Sorular

Pencere ölçümünün (K-263) uzun koşuları ~512. saniyede durdu. Sebep, geri çekilmenin slot sayımındaki kayan nokta payıydı (`../faz6_pencere_2026-12-09/sonuc.md` §4). Kusur düzeltildi (`sim2/kosum/dugum.py::gecen_slot_sayisi`, K-274). Bu ölçüm üç soruyu sırayla sorar:

1. **Regresyon:** düzeltme 256. saniyeden önce hiçbir şeyi değiştirmiyor mu?
2. **Düzeltmenin etkisi:** standart pencerede (350 s'lik koşu) teslim oranı ve DESPARETE − Babel farkı düzeltmeyle ne kadar değişiyor? Cevap, düzeltmeden önce yapılmış tam uzunluktaki ölçümlerin (δ, K-259, K-260, Faz 5'in büyük ölçümü) olduğu gibi kalıp kalamayacağını belirler.
3. **Pencere sorusu (K-263'ün sorusu, yeniden):** DESPARETE ile Babel arasındaki fark, koşu ve ölçüm penceresi uzayınca değişiyor mu? (`v2/06` §8 koşul 1.)

## 2 · Düzeltme ve koşudan önceki sınaması

- Geçen slot sayısı `floor(boş süre / slot + pay)` ile sayılır. Pay eskiden sabit 1e-9 slottu; artık `max(1e-9, 0,6 · ULP(t) / slot)`. ULP, saatin o andaki kayan nokta çözünürlüğüdür. Bitiş anının yuvarlama hatası en çok ULP'nin yarısıdır; 0,6 bunu %20 payla kapsar. 20 µs'lik slotta 256 s'nin altında 0,6 · ULP / slot < 1e-9 olduğu için eski pay aynen kalır.
- Sınama (asıl ağaçta, koşudan önce):
  - `tests2/test_slot_sayimi.py`, dört test: kesintisiz bekleyiş her saatte tam sayılır; eski formül 512 s'den sonra kilitleniyordu; 256 s'nin altında eski formülle birebir; 530 s'lik küçük bir koşuda ağ durmaz.
  - Küçük test dünyasında (14 düğüm) 250 s'lik iki koşu (karıştırıcısız ve hareketli-karıştırıcılı) eski formülle sayaçlarda ve paket defterinde birebir. 650 s'lik koşuda durma yok; süre koşu uzunluğuyla orantılı (350 → 650 s'de 1,80 kat).
  - Tam takım asıl ağaçta, düzeltmeyle (`tam_takim_k274.txt`).

## 3 · Kod ve sıra

- Koşular düzeltmenin commit'inden dondurulmuş kopyadan yapılır (`kopya/`; `../faz4_2026-09-26/dondur.py`, commit'le birebirliği `kopya_ozet.py` ile, `kopya_ozet.txt`).
- Sıra: önce regresyon (`kosu_regresyon.sh`, §4). Temiz değilse kuyruk durur, ölçüm koşuları başlamaz. Sonra S adımları, sonra U adımları (`kosu.sh`, §5).

## 4 · Regresyon (soru 1) — ölçüt

`kosu_regresyon.sh`: `k274` üretimi ve mimari denetimi kopyadan; `k259 ↔ k274` karşılaştırması ve öncesi denetimi asıl ağaçta.

- **85 kısa vaka** (koşu ≤ 110 s, 256 s'ye ulaşmaz): kod kimliği dışında birebir. İzinli farklar yalnız `teshis.koken_kovalari.SINANMAMIS` ve `teshis.koken_kovalari.DUYARSIZ`: K-273'ün iki kaydı `k259`'dan sonra SINANMAMIŞ'tan DUYARSIZ'a geçti (5 → 3 ve 9 → 11).
- **4 tam uzunluk vakası** (`f-` ile başlayanlar, 350 s): davranışı 256 s'den sonra değişebilir. `--degisen f-` ile alan karşılaştırmasından çıkar, ayrı basılır ve geçerli olmak zorundadır.
- **Öncesi denetimi** (`oncesi_birebir.py`): dört `f-` vakasında doğum listesi birebir; 256 s'den önce tamamlanan teslimler (kimlik, doğum, gecikme) birebir.
- Mimari denetimi ihlalsiz.
- Bu şartlardan biri tutmazsa ölçüm koşuları başlamaz; sebep aranır ve yazılır. Tutarsa yeni regresyon tabanı `k274`.

## 5 · Koşular (soru 2 ve 3)

`kosu.sh`. Birincil hücre (formasyon, yere toplama, derin sızma, sürekli sınıf, 15 s · 15 s), Babel ve DESPARETE 6 (tam sürüm), tohum **1200–1207** (K-259'un referansıyla aynı), 8 işçi; her adım bir dalga.

| adım | protokol | pencere (ısınma · ölçüm bitişi · koşu bitişi) |
|---|---|---|
| S_babel · S_tam | Babel · DESPARETE 6 | standart: 50 · 320 · 350 s |
| U_babel · U_tam | Babel · DESPARETE 6 | uzun: 100 · 620 · 650 s (kol etiketi `@isinma_s=100+olcum_bitis_s=620+kosu_bitis_s=650`) |

- AODV, OLSRv2 ve kâhin girmez (K-263'ün gerekçesi: soru ana karşılaştırmanın penceresidir).

## 6 · Okuma kuralları (ölçmeden önce)

Ölçü `PDR_açık` (telemetri), ham listenin sayımından (`ikincil.cizelge["15/15"]["acik_telemetri"]`), K-263'ün okumasıyla aynı. Okuma `oku.py` ile yapılır.

### 6.1 · Düzeltmenin etkisi (soru 2): S ↔ K-259'un referansı (eski kod)

Tohum başına üç fark:

- E_B(s) = Babel_S(s) − Babel_ref(s);
- E_D(s) = DESPARETE_S(s) − DESPARETE_ref(s);
- E_d(s) = [DESPARETE − Babel]_S(s) − [DESPARETE − Babel]_ref(s).

Her biri için köken defterinin DUYARSIZ kuralı, eşik δ = 0,0326 (K-261, K-262): band = 2 · SD / √8; **DUYARSIZ:** |ort E| < δ ve |ort E| ≤ band; **DUYARLI:** aksi.

- **Üçü de DUYARSIZ'sa:** düzeltmeden önceki tam uzunluktaki ölçümler (δ, K-259, K-260, Faz 5'in büyük ölçümü) olduğu gibi kalır. Raporda "düzeltmeden önce ölçüldü; düzeltmenin standart penceredeki etkisi şu kadar" diye yazılır. Ana deney düzeltilmiş kodla koşar.
- **Biri bile DUYARLI'ysa:** bu bir karardır (hangi ölçümün yineleneceği); seçenekleriyle getirilir.

### 6.2 · Pencere sorusu (soru 3): U ↔ S (ikisi de düzeltilmiş kod)

K-263'ün kuralı aynen (`../faz6_pencere_2026-12-09/beklenti.md` §4, 9 Aralık'ta koşudan önce yazıldı):

- d_S(s) = DESPARETE − Babel, standart pencere; d_U(s) = DESPARETE − Babel, uzun pencere; D(s) = d_U(s) − d_S(s);
- band = 2 · SD(D) / √8;
- **BAĞIMSIZ:** |ort D| < δ ve |ort D| ≤ band; **BAĞIMLI:** aksi;
- yön ayrıca işaret testiyle (8 tohumda artı sayısı, iki yönlü p).

BAĞIMSIZ çıkarsa pencerenin üç değeri köken defterinde SINANMAMIŞ'tan DUYARSIZ'a geçer, gerekçeye |ort D| yazılır; `v2/06` §8 koşul 1 ve §9'un pencere maddesi kapanır. BAĞIMLI çıkarsa bu bir karardır ve seçenekleriyle getirilir.

Tek fark referanstır: K-263'te standart pencere K-259'un koşularıydı (eski kod); burada S'dir (aynı tohumlar, düzeltilmiş kod). Geçersiz ölçümün okuması (BAĞIMSIZ, ort D +0,0268) biliniyor; kural ondan önce yazılmıştı ve değişmedi.

## 7 · Geçerlik (K0)

- Dört kolun her birinde 1200–1207'nin 8'i var; hepsi geçerli ve yön ayrımlı.
- Pencereler S'de [50, 320), U'da [100, 620).
- Her pencerede iki protokolün ürettiği paket sayısı tohum başına aynı; S'ninki K-259'un referansınınkiyle aynı.
- Kod kimliği (`arac_hash`) dört kolda aynı ve K-259'unkinden farklı (düzeltme).
- **Yeni:** her koşunun sonunda kuyrukta kalan paket 50'den az (bir kuyruğun dolusundan az). K-263'ün uzun koşularında 2 000'di.

Bir şart tutmazsa okuma yapılmaz (`oku.py` çıkış 1); sebep aranır ve yazılır.

## 8 · Öngörüler (koşudan önce; karar girdisi değil)

- Regresyon: kısa vakalar birebir; dört tam uzunluk vakası 256 s'den sonra ayrışır, öncesi birebir.
- Düzeltmenin etkisi küçük: üç farkın ortalaması da |0,01|'in altında, üçü de DUYARSIZ. Gerekçe: değişiklik yalnız ölçüm penceresinin son 64 saniyesinde, bekleyişlerin yaklaşık onda birinde bir slotluk (20 µs) fazla beklemeyi kaldırır. Yörünge 256 s'den sonra değişeceği için tek tek tohumlarda ±0,02'lik oynamalar görülebilir.
- Pencere: d_U −0,02 … +0,05; ortalama D −0,03 … +0,04; büyük olasılıkla BAĞIMSIZ. İki protokolün düzeyi uzun pencerede biraz düşebilir: karıştırıcının aracı sessiz dönemlerde geçide doğru ilerler ve 620. saniyede merkezden ~3,8 km batıdadır.
- U'nun koşularında koşu sonunda kuyruk boş ya da neredeyse boş.

## 9 · Süre ve düzen

- Regresyon ~1,3 sa (üretim ~77 dk). S adımları K-259'un referans adımları kadar (1 sa 41 dk ve 1 sa 35 dk). U adımları, küçük dünyadaki orana göre bunun ~1,8–1,9 katı, adım başına ~3 sa. Toplam ~11 sa. Referans dünyada sürenin koşu uzunluğuyla orantılı kalıp kalmadığı U'nun ilk adımında görülür.
- Tek ağır iş; makine uyanık tutulur. Regresyon temiz değilse kuyruk durur. Adımlar arasında beklenmez.

## 10 · Kapsam dışı

- AODV, OLSRv2 ve kâhin; karıştırıcısız ikiz. δ yeniden ölçülmez (§6.1'in sonucuna bağlı).
- Ana deneyin tohumlarına (2000–2039) dokunulmaz.
