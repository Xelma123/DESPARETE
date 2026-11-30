# Faz 5-3 · Aşama 4 · büyük geliştirme ölçümü — sonuç

> 30 Kasım 2026 · ölçüt `beklenti.md` (commit `1cacd38`, kodlamadan ve dumandan önce; duman notu `a982a0b`) · koşu (`zaman.txt`): 29 Kasım 18:57 – 30 Kasım 18:34, 5 parti, 20 adım, 160 koşu. Partiler: 1 · 5 sa 7 dk · 2 · 3 sa 44 dk · 3 · 4 sa 26 dk · 4 · 5 sa 12 dk · 5 · 5 sa 6 dk; adımların toplamı 23,5 sa (öngörü 16: 20–28 sa; duman notunun tahmini ~31 sa) · `kopya/` = `a5094fc` (184 dosya birebir; satır sonları normalleştirilerek karşılaştırıldı, `kopya_ozet.txt`) · parti denetimi `parti_denetimi.py hepsi`: 20 adımda çıkış 0, hata satırı 0, 8/8 tohum · ham çıktı `anatomi_*.txt`, kayıt `kayit_*.json` (ara kayıt `.jsonl`) · karar kuralı `sonuc_hesap.py` → `sonuc_hesap.txt`.

Hücreler (hepsi referans dünya, `formasyon · yere_toplama`, ölçüm penceresi 50–320 s): **İ** karıştırıcısız ikiz, ölçü pencere PDR'si (fark-içinde-fark için 15/15 hayaletinin açık dönemleri) · **B** birincil (`derin_sizma`, 15 s açık · 15 s sessiz, 10 W), ölçü `PDR_açık` · **D** dayanıklılık (10 s · 20 s), ölçü `PDR_açık` · **C** cephe hattı (3 sabit yer karıştırıcısı, 150 s'den sonuna kadar), ölçü 150–320 s'de doğanların teslimi. Kollar: tam sürüm (`desparete6`), katman kapalı, bit kapalı, gönderici kapalı, hariç aralık kapalı, Babel-a, kâhin. Tohum 1003–1010.

## 0 · Geçerlilik ✓ (K0)

- 160/160 koşu kayıtta · eksik 0 · korunum, doğum çelişkisi ve atfsız düşüş kusuru 0 · ikincil sayımın pencere PDR'siyle tutarsızlığı 0 · ölçüm penceresi hep 50–320 s.
- Simülatör kodunun özeti 160 koşuda tek (`69f5160825c2…`); kurulum özeti her hücrenin içinde tek; paket evreninin özeti her hücrede ve tohumda tek.
- Babel · birincil · 1003 ↔ teşhis (c) (`../faz5_2_rakip_cizgisi_2026-11-15/kayit_birincil.json`): pencere PDR'si 0,799981479766645, `PDR_açık` 0,5471226021684737 ve 129 sayaç birebir. Babel'in ve kâhinin hücre ortalamaları da teşhis (c)'ninkilerle aynı (§1).

## 1 · Düzeyler (8 tohum ortalaması ± tohumlar arası sapma)

| kol | İ · pencere PDR | B · `PDR_açık` | D · `PDR_açık` | C · `PDR_açık` |
|---|---|---|---|---|
| tam | 0,946 ± 0,024 | **0,731 ± 0,094** | 0,589 ± 0,078 | 0,877 ± 0,040 |
| katman kapalı | 0,945 ± 0,023 | 0,732 ± 0,094 | | |
| bit kapalı | 0,949 ± 0,021 | 0,724 ± 0,105 | | |
| gönderici kapalı | 0,945 ± 0,020 | 0,730 ± 0,099 | | |
| hariç kapalı | 0,942 ± 0,022 | 0,739 ± 0,088 | | |
| Babel | 0,930 ± 0,030 | 0,663 ± 0,139 | 0,554 ± 0,090 | 0,839 ± 0,053 |
| kâhin | 0,917 ± 0,029 | 0,779 ± 0,077 | 0,685 ± 0,053 | 0,853 ± 0,033 |

Birincilde tohum başına:

| B | 1003 | 1004 | 1005 | 1006 | 1007 | 1008 | 1009 | 1010 |
|---|---|---|---|---|---|---|---|---|
| tam | 0,633 | 0,790 | 0,631 | 0,824 | 0,850 | 0,716 | 0,784 | 0,616 |
| katman kapalı | 0,655 | 0,802 | 0,625 | 0,823 | 0,847 | 0,729 | 0,770 | 0,605 |
| Babel | 0,547 | 0,787 | 0,485 | 0,764 | 0,834 | 0,668 | 0,731 | 0,488 |
| kâhin | 0,748 | 0,844 | 0,657 | 0,825 | 0,900 | 0,783 | 0,764 | 0,710 |

Birincilde öteki ölçüler: sessiz dönem tam 0,949 · katman kapalı 0,939 · Babel 0,916 · kâhin 0,916; gecikmenin p99'u tam 0,992 s · katman kapalı 1,165 s · Babel 1,313 s · kâhin 0,331 s; kontrol payı tam %7,06 (protokolün iletileri %3,81 + MAC onayları %3,25) · Babel %15,03 (%11,51 + %3,52) · kâhin %5,56.

## 2 · Karar kuralı

- **K1 · ana hedef: TUTUYOR.** Birincilde tam − Babel **+0,067 ± 0,050**, 8 tohumun 8'inde artı (1003 +0,086 · 1004 +0,003 · 1005 +0,146 · 1006 +0,060 · 1007 +0,017 · 1008 +0,048 · 1009 +0,053 · 1010 +0,128).
- **K2 · fark-içinde-fark: TUTUYOR.** Birincilde fark +0,067, ikizde (hayalet 15/15) +0,019; DiD **+0,048 ± 0,049**, 6/8 artı (1003 +0,088 · 1004 −0,020 · 1005 +0,107 · 1006 +0,039 · 1007 −0,008 · 1008 +0,034 · 1009 +0,039 · 1010 +0,106).
- **K3 · mekanizma kapısı: TUTMUYOR.** Birincilde tam − katman kapalı **−0,001 ± 0,013**, 5/8 artı (1003 −0,022 · 1004 −0,012 · 1005 +0,006 · 1006 +0,001 · 1007 +0,004 · 1008 −0,013 · 1009 +0,014 · 1010 +0,012).
- **K4 · koruma ölçütleri: TUTUYOR** (yedisi de):

  | ölçüt | ölçülen |
  |---|---|
  | ikizde teslim | tam − Babel +0,016 (7/8 artı); tam − katman kapalı +0,001 |
  | dayanıklılık | tam − Babel +0,035 (6/8 artı); +0,05 hedefi (K4'ün parçası değil) tutmuyor |
  | en kötü tohum (birincil) | tam 0,616 ≥ Babel 0,485 − 0,02 |
  | sessiz dönem (birincil) | tam − Babel +0,033 (8/8 artı) |
  | gecikmenin p99'u (birincil) | tam 0,992 s ≤ Babel 1,313 s |
  | kontrol payı (birincil) | tam %7,1 < Babel %15,0 |
  | yer karıştırıcılı aile (cephe) | tam − Babel +0,038 (8/8 artı) |

- **K5 · katmanın parçaları (betimleyici).** Tam − kol, birincilde: katman kapalı −0,001 · bit kapalı +0,007 (6/8) · gönderici kapalı +0,001 (4/8) · hariç kapalı −0,008 (4/8). İkizde: −0,001 ile +0,004 arası (bit kapalı −0,003, 6/8 eksi).
- **K6 · tanılar (betimleyici; birincil, koşu başına).** Kanal kilidine giriş 53,9 · girişime giriş 70,4 · bit değişimi 217,6 · bildirim aralığı 1 125 · göndericinin olayı 138,4 · olağandan son çareye geçiş 1 081 · son çaredeki ardıla giden telemetri 361 (olağan ardıla 39 087) · açlık bölümü 72,4 (süre 115 s) · tur artışı 79,8 · aynı düğüme dönüş 7,9 · TTL'den düşen 0. Bütün hücrelerde TTL'den düşen 0; tam sürümün kontrol payı %6,9–7,2.

**Hüküm** (beklentinin tablosu, yukarıdan aşağı): K0 ve K4 tutuyor, K1 tutuyor, **K3 tutmuyor** → **fark var, karıştırmaya özgü mekanizmaya bağlanamadı** (`v2/06` §0.4.5). **Sonraki adım:** ana deneyde "üstün" hükmü mekanizma kapısını şart koştuğu için önce karıştırma katmanının kendi payı güçlendirilir; seçenekler şimdi yazılır.

## 3 · Öngörüler

| # | öngörü | ölçülen | |
|---|---|---|---|
| 1 | birincilde tam 0,68–0,70; tam − Babel +0,02–0,04 | 0,731; +0,067 | ✗ üstünde |
| 2 | K1 tutmaz (~%70) | tuttu | ✗ |
| 3 | ikizde tam 0,94–0,95; Babel'den +0,01–0,02; kötü değil | 0,946; +0,016 | ✓ |
| 4 | DiD +0,00–0,02; K2 belirsiz | +0,048; tuttu | ✗ üstünde |
| 5 | kapı +0,01–0,03; K3 belirsiz (~%45) | −0,001; tutmadı | ✗ altında |
| 6 | katman kapalıyken ikiz tamdan kötü değil (~%85) | tam − katman kapalı +0,001 | ✓ |
| 7 | dayanıklılıkta tam − Babel +0,01–0,04; kötü değil | +0,035 | ✓ |
| 8 | en kötü tohum 0,47–0,50; koşul tutar (~%70) | 0,616; tuttu | aralık ✗, koşul ✓ |
| 9 | sessiz dönem Babel'den −0,01…+0,01; kötü değil | +0,033 | aralık ✗, koşul ✓ |
| 10 | p99 1,0–1,2 s; Babel'den küçük (~%85) | 0,992 s | aralığın hemen altı, koşul ✓ |
| 11 | kontrol payı %6–7 (iletiler ~%3–3,5); Babel'den küçük (~%95) | %7,06 (iletiler %3,81) | aralığın hemen üstü, koşul ✓ |
| 12 | cephede tam Babel'den kötü değil (~%70) | +0,038, 8/8 | ✓ |
| 13 | alt bayraklar birincilde 0,00–0,02 düşürür; ikizde ±0,005 | birincil +0,007 · +0,001 · −0,008; ikiz −0,003 · +0,001 · +0,004 | kısmen (hariç aralık birincilde eksi) |
| 14 | açlık bölümü 60–120; tur artışı 30–60 | 72,4; 79,8 | kısmen (tur artışı üstünde) |
| 15 | aynı düğüme dönüş < 5; TTL'den düşen ~0 | 7,9; 0 | kısmen |
| 16 | DESPARETE adımı 1–1,5 sa, Babel 1,5–2, kâhin ~1; toplam 20–28 sa | 0,80–1,74 · 1,23–2,06 · 0,63–1,30; 23,5 sa | kısmen (toplam tuttu) |

16 öngörünün 4'ü tam tuttu. 4'ünde koşul tuttu ama sayısal aralık tutmadı, 4'ü kısmen tuttu, 4'ü tutmadı (1, 2, 4, 5). Tutmayanların gerekçesi:
- **Çekirdeğin kazancını küçük gördüm.** Öngörüler `eğim0`'ın düzeyine (0,665) ve üst sınır paylara dayanıyordu. Yeni çekirdek katman kapalıyken bile 0,732'ye çıktı. Çekirdeğin yenilikleri şunlardı: eşikle düşürmeyen bağ durumu (B3), süre dolmadan istek ve tercih edilir istek (B4 kural 4a ve 10a), uyarlanır selam ve kısa bekletme (B6, B7).
- **Katmanın kendi payını büyük gördüm.** Kapının ölçülmüş payı ~0,02 diye yazılmıştı (`v2/bilesen/01-BUTUNLUK.md` §10). B5 teşhisi ise J1'in çoğunun çekirdeğin kanıtıyla da görüldüğünü söylüyordu (`../faz5_3_b5_iletim_kaybi_2026-11-26/ek_hesap.txt` E7; katmanın kendi payı en çok 0,016). Ölçülen pay −0,001.

## 4 · Kuraldan sonra görülenler (karar girdisi değil)

- **Kazancın kaynağı çekirdek.** Katman kapalı kol birincilde Babel'in +0,069 önünde (0,732 ↔ 0,663). Çekirdeğin kazancı karıştırma altında daha büyük (ikizde +0,015, birincilde +0,069). Ama çekirdeğin mekanizmaları ön-kaydın sınıflamasında geneldir (K-247), bu yüzden kapıya girmez.
- **Katman çalışıyor ama açık dönemdeki teslime dokunmuyor.** Birincilde koşu başına ~1 080 bağ son çareye düşüyor. Ama son çaredeki ardıla giden telemetri kararların ~%0,9'u (361 ↔ katman kapalıyken 147). Katman açlığı (72,4 ↔ 88,9 bölüm; 115 ↔ 168 s), bekletmeyi (195 ↔ 265 paket) ve rotası geçersiz düşüşü (11,5 ↔ 42,0) azaltıyor. Sessiz dönemi +0,010 (0,949 ↔ 0,939) ve p99'u (0,992 ↔ 1,165 s) iyileştiriyor. `PDR_açık`'ı ise değiştirmiyor (−0,001).
- **Alt bayraklar ayırt edilemiyor:** tek tek kapatıldıklarında birincilde fark 0,01'in altında, yönler karışık.
- **Kâhin tavan değil** (K-248'in deseni): ikizde tam kâhinin üstünde (0,946 ↔ 0,917; oran 1,032), cephede de (0,877 ↔ 0,853).
- **Dayanıklılık** hücresinde +0,035; +0,05 hedefi orada tutmuyor (K4'ün parçası değil, ayrıca raporlanır).
- **Süre:** adımlar duman notunun tahmininden (~31 sa) kısa sürdü (23,5 sa). DESPARETE kolları ikizde 0,80–0,94 sa, birincilde 1,09–1,36 sa, cephede 1,74 sa.

## 5 · Bundan çıkan

- **Ana hedef geliştirme tohumlarında tuttu:** birincilde tam sürüm 0,731, Babel 0,663, fark +0,067 ve 8 tohumun 8'inde aynı yön. Fark-içinde-fark pozitif, yedi koruma ölçütünün yedisi de tutuyor. Kontrol payı Babel'inkinin yarısından az.
- **Kazanç karıştırmaya özgü mekanizmaya bağlanamadı:** katman kapatılınca birincilde teslim değişmiyor. Sürüm bu hâliyle mühürlenirse, ana deneyde "üstün" hükmünün şartı olan mekanizma kapısı (`v2/06` §0.4.2, §0.4.5) büyük olasılıkla geçmez. O zaman hüküm "fark var, karıştırmaya özgü mekanizmaya bağlanamadı" olur.
- **Sonraki adım** (beklentinin tablosu): karıştırma katmanının kendi payı güçlendirilir. Seçenekler, bedelleri ve gereken kısa ölçüm yazılır; ana seçenek benim kararım. Her değişiklik `v2/06` §10'a "sonuçtan sonra" diye yazılır ve kısa, önceden yazılı bir ölçümle sınanır (birincil ve ikiz, 8 tohum); büyük ölçüm baştan yinelenmez.
