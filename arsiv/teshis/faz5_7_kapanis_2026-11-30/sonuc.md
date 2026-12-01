# Faz 5.7 · DESPARETE 6'nın kapanışı — sonuç

> 1 Aralık 2026 · ölçüt `beklenti.md` (commit `120ce15`, kuyruktan önce; duman notu `8067a3d`) · ara not `ara_not.md` (`9cd0d55`, sonuçtan sonra: regresyonun iki izinsiz alanı) · kopya `120ce15` ile birebir (`kopya_ozet.txt`, 184 dosya) · koşu `zaman.txt`: 30 Kasım 19:40 – 1 Aralık 06:00; kâhin aşımının zarfı ve hata araması 06:09–08:27 (`../faz5_7_kahin_asimi_2026-12-01/`). Kapanış K-256'ya yazıldı (1 Aralık): G1-P'nin M4 maddesinde kayıtlı muafiyet, sürüm dondu.

## 1 · Regresyon `k249` → `k255` ✓ (izinli farklar dışında birebir)

Üretici: `kalibrasyon/regresyon_satirlari.py uret k255` (`uret.txt`), `karsilastir k249 k255 --yeni u-birincil-desparete6,u-bagimsiz-surekli-desparete6-dugum_kaybi --izin teshis.koken_kovalari,ortam.platform` (`karsilastir_2.txt`).
- 87 vakanın 87'si bulgusuz. Yeni iki vaka geçerli (korunum ve mutabakat).
- Beklenen farklar: kod kimliği (`arac_hash`, `kosu_kimligi`, `calisma_kimligi`, `zaman_damgasi_utc` 87 vakada, `protokol_hash` 82 vakada).
- İzinli farklar: `teshis.koken_kovalari.TURETILMIS` (+16, beklentide ilan edilmişti) · `teshis.koken_kovalari.OLCULMUS` ve `ortam.platform` (beklentide ilan edilmemişti; ilk karşılaştırma bu yüzden durdu, sebepleri `ara_not.md`'de: `OLCULMUS` +1 k249'dan sonra eklenen AODV-k açıklama kaydından, platform işletim sisteminin güncellemesinden; karşılaştırma izinle yinelendi, sonuçtan sonra).
- Mimari denetimi: ihlal yok, çıkış 0 (`mimari.txt`; beş SINANMAMIŞ parametresinin hatırlatması).
- Yeni taban `k255` (89 vaka).

## 2 · U3 ✓

`u3.py` → `U3.txt`, `U3.json`. Küçük test dünyası, `statik-yok`, tohum 1000; kontrol çerçevesi sayısı 120 s ↔ 60 s.

| protokol | 60 s | 120 s | oran |
|---|---|---|---|
| **DESPARETE 6** | selam 516 · tur isteği 11 | selam 942 · tur isteği 19 | **1,824** ≤ 2,00 → **geçti** |
| OLSRv2 | HELLO 469 · TC 1 292 | 947 · 2 797 | 2,126 |
| Babel | 526 | 973 | 1,850 |
| AODV-k | RREQ 1 194 · RREP 561 · RERR 51 | 2 361 · 1 214 · 159 | 2,068 |

Rakiplerin oranı karar girdisi değildir; `v2/06` §9'un "U2–U4 yeni rakiplerle" maddesinin U3 parçasıdır, hükmü Faz 6'da U2 ve U4'le birlikte verilir.

## 3 · G1-P ✗ kaldı → kayıtlı muafiyetle ✓ (K-256)

`evre_metrikleri_kapilari.py 1p` → `G1p.txt`. M4 yanlış tespit **2/8** (sınır 1/8): OLSRv2 1001 (tespit gecikmesi 47 s; K-249'un koşusunda da vardı) ve **DESPARETE 6 1000** (tespit gecikmesi 143 s; gecikme hayalet açılıştan, 150 s'den sayılır: beyan kümesi 292–293 s kovasında). M3 ≠ 0: 1/8 (Babel 1000). M1 2 SE dışında: 1/4 (Babel). DESPARETE 6'nın M1'i içeride (−0,0147; 2 SE 0,0249), M3'ü 0. Rakiplerin altı satırı K-249'un koşusuyla birebir (süre sütunu hariç).

Beklentinin kuralı: sebep ayrı, önceden yazılı bir teşhisle ölçülür ve karar bana getirilir (K-239'un kayıtlı muafiyeti ya da kuralın yeniden düşünülmesi; protokolün ayarı değişmez).

**Teşhis** (`../faz5_7_g1p_teshis_2026-12-01/sonuc.md`, beklenti commit `20fe0eb`, koşu 1 Aralık 18:52–18:58; K0 birebir): kovadaki 8 beyanın sekizi de ardılı geçit olan sekiz ayrı düğümden, sebebi ilanın ömrü. Geçidin son ilanı 0,55 s'lik aralık bildiriyordu (ömür 1,93 s); ilanın yaşı sekiz düğümde 1,93–1,96 s'ye ulaştı, sekiz yol 0,00–0,50 s içinde geri kuruldu. Fiziksel kopma 0; kural 18'e uymayan beyan 0/28; kusur yok. Yanlış tespit, tek bir olayın (geçidin geç ulaşan selamı) ona bağlı bütün düğümlerde aynı saniyede beyan doğurmasından ve M4'ün bunları ayrı beyanlar diye saymasından gelir. **Kararım (1 Aralık, K-256): K-239'un kayıtlı muafiyeti, yalnız M4 maddesi için.** DESPARETE 6'nın tespit gecikmesi "yorumlanamaz" diye raporlanır; `PDR_açık` ve öteki evre metrikleri etkilenmez. Seçilmeyen: M4'ün kuralını değiştirmek (sonuçtan sonra bütün protokollerin metriğini değiştirirdi). Uygulama `kalibrasyon/evre_metrikleri_kapilari.py` (`EVRE_YORUMLANAMAZ["desparete6"]["G1P_M4"]`, dokuz dosyanın özetine bağlı; ölü kayıt kırmızı); test `tests2/test_evre.py::test_K256_G1P_M4_…`. Hüküm kipiyle **G1-P geçti** (M4 1/8; `../faz5_7_g1p_teshis_2026-12-01/hukum.txt`).

## 4 · U1, yere toplama — U1-U ✓ (kâhin aşımları kayıtlı) · U1-B ✓

`aodv_uygunluk.py --dunya referans_2026 --desen yere_toplama --protokol desparete6` → `U1_yere_toplama.txt`; kayıt `ciktilar2/aodv_uygunluk/desparete6_referans_2026_yere_toplama_son.json`.

| kol | 1000 | 1001 | 1002 | eşik |
|---|---|---|---|---|
| statik | 0,972 | 0,991 | 0,983 | 0,90 |
| bağımsız | 1,020 | 1,056 | 1,105 | 0,60 |
| görev | 1,033 | 1,052 | 1,045 | 0,60 |
| formasyon | 1,002 | 1,009 | 1,015 | 0,60 |

- **U1-B temiz:** 12 hücrenin hepsi eşiğin üstünde.
- **U1-U:** rota kurulumu, çok atlamalı teslim ve korunum tamam; araç kâhin aşımı yüzünden "KALDI" yazdı. Dokuz hareketli hücrede DESPARETE 6 ETX kâhinini aşıyor. İkisi R (0,0126) içinde: formasyon 1000 (+0,0021) ve 1001 (+0,0084); kayıt yeter. Yedisi R dışında: zarf ve gerekirse hata araması, beklentinin §4 madde 2'siyle (`../faz5_7_kahin_asimi_2026-12-01/`). Dört hücrenin zarfı Babel'in K-244 kuyruğundan bilinir (ETX değerleri o kayıtla aynı); bağımsız 1002 zarfı da aşıyor (0,9213 > 0,8803).
- **Rota tamponu:** en yüksek doluluk 33/64, süre tavanından düşen 0.
- **Zarf ve hata araması** (`../faz5_7_kahin_asimi_2026-12-01/sonuc.md`, 1 Aralık 06:09–08:27): dört hücre zarfın içinde (bağımsız 1000 · 1001, görev 1001 · 1002); üçü zarfı da aşıyor (bağımsız 1002 +0,0410 · görev 1000 +0,0133 · formasyon 1002 +0,0060). Üçünün hata araması temiz: koşular kayıtla birebir, korunum geçerli, kopya 0, doğan paket kâhinlerle aynı, teslimde tekrar yok, mimari ihlalsiz. Kâhinin fazla kaybı iletim başarısızlığında (+417 · +230 · +128; bağımsız 1002'de ayrıca kuyruk taşması +219); kâhin grafiğinin dilim içi bayatlığı yok (K-248'in deseni).
- **Kayıt ve hüküm:** dokuz aşım `KAHIN_ASIMI_ACIKLANMIS["desparete6"]`a ve `KAYITLI_ORAN["desparete6"]`a girdi; `hukum` → **U1-U geçti · U1-B temiz** (`../faz5_7_kahin_asimi_2026-12-01/hukum.txt`). Kayıtlara dokunan testler geçti (66).

## 5 · G1ç ✓

`evre_metrikleri_kapilari.py 1c` → `G1c.txt`. M4 yanlış tespit 0/8 · M1 2 SE dışında 1/4 (Babel) · D iki tohumda dışarıda kalan yok. DESPARETE 6: M1 +0,004 ve −0,004 (kol ortalaması −0,0001, 2 SE 0,0161); D +0,013 ve −0,006, içeride; tespit yok. Rakiplerin satırları K-244 kuyruğunun G1ç'siyle birebir.

## 6 · G2ç + G4ç ✓

`evre_metrikleri_kapilari.py 2c` → `G2c.txt`. Kâhinin M1'i kol ortalamasında +0,1124 (2 SE 0,0231), etkili; D boş kolunkine göre 2 SE içinde (1003: fark −0,0147, 2 SE 0,0221 · 1004: +0,0016, 0,0132). G4ç: her protokolde p99 açık dönemden (15 s) kısa; DESPARETE 6 1,384 s (1003) ve 0,399 s (1004). p99 ≥ 1 s olduğu için 1 s'lik profil AODV, OLSRv2 ve DESPARETE 6'da "bulanık" etiketlidir (betimleyici). Kâhinin ve rakiplerin satırları K-244'ünkiyle birebir.

## 7 · Öngörülerle karşılaştırma

| öngörü | ölçülen | |
|---|---|---|
| regresyon: fark yalnız kimlikte ve TURETILMIS'te | ayrıca `OLCULMUS` ve platform (ara not) | ✗ kısmen |
| U3: DESPARETE 6 1,7–1,95 | 1,824 | ✓ |
| U3: OLSRv2 2,0–2,15 · Babel 1,9–2,2 · AODV-k 2,0–2,1 | 2,126 · 1,850 · 2,068 | Babel altında |
| G1-P: DESPARETE 6'da M4 tespiti ve M3 ≠ 0 beklenmez; kapının kalma olasılığı ~%30 | M4 tespiti var; kapı kaldı | ✗ |
| U1: statik ≥ 0,95 | 0,972–0,991 | ✓ |
| U1: hareketli 0,75–1,0; eşik altı yok | 1,002–1,105; eşik altı yok | aralığın üstünde · ✓ |
| U1: formasyonda kâhin aşımı R'yi geçer | 3 hücrenin 1'inde | kısmen |
| U1: kâhinin fazla kaybı iletim başarısızlığında (K-248'in deseni); zarfın içinde mi dışında mı belirsiz | zarfı aşan üç hücrede iletim başarısızlığı (+128 … +417); dört hücre içinde, üçü dışında | ✓ |
| G1ç: DESPARETE 6'nın M1'i ve D'si içeride, tespit yok | öyle | ✓ |
| G4ç: DESPARETE 6'nın p99'u ~1 s | 1,384 · 0,399 s | ✓ yaklaşık |
| süre 9–10 sa | adımların toplamı ~7,5 sa | ✓ altında |

## 8 · Süreler (`zaman.txt`)

Regresyon üretimi 1 sa 13 dk · mimari 8 s · U3 29 s · G1-P 23 dk 46 s · U1 1 sa 51 dk 55 s · G1ç 1 sa 48 dk 21 s · G2ç + G4ç 2 sa 13 dk 14 s. Adımların toplamı ~7,5 sa; arada regresyonun durmasından sonra 2 sa 49 dk beklendi (ara not).

## 9 · Donmanın şartları (bugün)

- regresyon temiz ✓ (ara notun izinleriyle) · U3 ✓ · U1-U ✓ (kâhin aşımları K-192 b ve K-248'le kayıtlı) · U1-B ✓ · G1ç ✓ · G2ç + G4ç ✓ · G1-P ✓ (kayıtlı muafiyetle, K-256).

**Donma (1 Aralık, K-256):** `tests2/test_donma.py`'ye `protokoller/desparete6*.py`'nin dokuz dosyası kopyanın özetleriyle eklendi. Tam takım **1330 passed** (15 dk 26 s); mimari denetimi ihlalsiz (`../faz5_7_g1p_teshis_2026-12-01/tam_takim.txt`, `mimari_donma.txt`). `v2/18` ve `v2/bilesen/` donmuş işaretli; `v2/04` §6, `v2/06` §6 ve §10, `v2/08`, `v2/12` güncellendi. **Faz 5 kapandı.**
