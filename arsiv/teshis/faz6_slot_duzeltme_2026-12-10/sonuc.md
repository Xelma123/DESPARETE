# Faz 6 · geri çekilme sayımının düzeltmesi ve pencere sorusunun yeniden ölçümü (K-274) — sonuç

> 11 Aralık 2026 · ölçüt `beklenti.md` (koşudan önce, `f4c5e3f`) · kod `f4c5e3f`, dondurulmuş `kopya/` (188 dosya commit'le birebir, `kopya_ozet.txt`; `arac_hash` `58bd6340…`) · regresyon 10 Aralık 19:00:54 – 20:29:27 · koşular 10 Aralık 20:29:51 – 11 Aralık 07:53:59 · saatler `zaman.txt` · okuma `okuma.txt`. Beklentiye dokunulmadı. Sonuçtan sonra görülenler §6'dadır ve karar girdisi değildir.

## 1 · Regresyon (soru 1) ✓

`kosu_regresyon.sh`, çıkış 0.

- **Üretim `k274`** (`uret_k274.txt`): 89 vakanın 89'u geçerli, hata 0, 88,3 dk. **Mimari denetimi** (`mimari_k274.txt`): ihlal yok.
- **Karşılaştırma `k259 ↔ k274`** (`karsilastir_k274.txt`): 85 kısa vakanın 85'i bulgusuz. Farklar yalnız beklenen sınıflarda: kod kimliği (85 vaka; kâhinlerde `protokol_hash` 11 vaka) ve önceden ilan edilen iki köken kovası (`SINANMAMIS`, `DUYARSIZ`; K-273). Dört tam uzunluk vakası ilan edildiği gibi farklı (21–95 alan); dördü de geçerli.
- **Öncesi denetimi** (`oncesi_k274.txt`): dört tam uzunluk vakasında doğum listesi birebir. 256 s'den önce tamamlanan teslimler birebir: 1 586 · 2 034 · 10 186 · 4 091. Sonrası 289 ↔ 291 · 348 ↔ 346 · 2 527 ↔ 2 535 · 1 023 ↔ 1 023.
- **Yeni regresyon tabanı `k274`.**

## 2 · Koşular ✓

`kosu.sh hepsi`; dört adımın hepsi çıkış 0.

| adım | süre | geçerli | tohum | üretilen paket | koşu sonunda kuyrukta |
|---|---|---|---|---|---|
| S_babel | 2 sa 10 dk | 8/8 | 1200–1207 | 102 395 | 0 |
| S_tam | 1 sa 59 dk | 8/8 | 1200–1207 | 102 395 | 0 |
| U_babel | 3 sa 28 dk | 8/8 | 1200–1207 | 198 392 | 0 |
| U_tam | 3 sa 47 dk | 8/8 | 1200–1207 | 198 392 | 0 |

- Çıktılarda hata yok. Aracın kendi denetimi (açık dönem oranı, satır ↔ ham liste) 32 koşunun hepsinde "birebir".
- Uzun pencerenin adımları 3,5–3,8 sa sürdü; kusurlu ölçümde 9 sa sürmüştü. Koşu başına süre: standart pencerede 0,92–2,17 sa, uzun pencerede 1,74–3,79 sa.

## 3 · Geçerlik (beklenti §7) ✓

`oku.py`'nin denetimi geçti: dört kolda 1200–1207'nin 8'i, geçerli ve yön ayrımlı; pencereler S'de [50, 320), U'da [100, 620); her pencerede iki protokolün ürettiği paket sayısı tohum başına aynı, S'ninki K-259'un referansınınkiyle aynı; kod kimliği dört kolda tek ve K-259'unkinden farklı; her koşunun sonunda kuyrukta 0 paket.

## 4 · Okuma (beklenti §6)

Ölçü `PDR_açık` (telemetri), ham listenin sayımından; eşik δ = 0,0326.

| pencere | Babel | DESPARETE | fark |
|---|---|---|---|
| standart, eski kod (K-259) | 0,670 | 0,677 | +0,0070 |
| standart, düzeltilmiş (S) | 0,668 | 0,684 | +0,0154 |
| uzun, düzeltilmiş (U) | 0,625 | 0,661 | +0,0360 |

### 4.1 · Düzeltmenin etkisi (soru 2): S − K-259'un referansı

| fark | ortalama | SD | band | %95 GA (8 tohum, t) | artı | hüküm |
|---|---|---|---|---|---|---|
| E_B (Babel) | −0,0012 | 0,0217 | 0,0154 | −0,0194 … +0,0169 | 5/8 | **DUYARSIZ** |
| E_D (DESPARETE) | +0,0071 | 0,0149 | 0,0106 | −0,0054 … +0,0196 | 6/8 | **DUYARSIZ** |
| E_d (aradaki fark) | +0,0084 | 0,0198 | 0,0140 | −0,0082 … +0,0249 | 5/8 | **DUYARSIZ** |

**Hüküm:** üçü de DUYARSIZ. Düzeltmeden önceki tam uzunluk ölçümleri (δ, K-259, K-260, Faz 5'in büyük ölçümü) olduğu gibi kalır.

### 4.2 · Pencere sorusu (soru 3): U − S

- Tohum tohum D = (DESPARETE − Babel)U − (DESPARETE − Babel)S: 1200 −0,0274 · 1201 +0,0657 · 1202 +0,0151 · 1203 +0,0273 · 1204 +0,0236 · 1205 +0,0006 · 1206 +0,0609 · 1207 −0,0004.
- Ortalama D +0,0207 · SD 0,0314 · band 0,0222 · %95 GA [−0,0056; +0,0469] · işaret testi 6/8 artı, iki yönlü p = 0,289.
- **Hüküm: BAĞIMSIZ** (|ort D| < δ ve ≤ band).
- Betimleyici, protokol başına değişim (U − S): Babel −0,0431 (SD 0,0806), DESPARETE −0,0225 (SD 0,0651).

## 5 · Öngörüler (beklenti §8; karar girdisi değil)

| öngörü | ölçülen | |
|---|---|---|
| kısa vakalar birebir; tam uzunluk vakaları 256 s'den sonra ayrışır, öncesi birebir | 85/85 birebir; dördü ayrıştı, öncesi birebir | ✓ |
| düzeltmenin etkisi: üç farkın ortalaması \|0,01\|'in altında, üçü DUYARSIZ | −0,0012 · +0,0071 · +0,0084; üçü DUYARSIZ | ✓ |
| d_U −0,02 … +0,05; ortalama D −0,03 … +0,04; büyük olasılıkla BAĞIMSIZ | +0,0360; +0,0207; BAĞIMSIZ | ✓ |
| düzey uzun pencerede biraz düşebilir | Babel −0,043, DESPARETE −0,023 | ✓ |
| U'da koşu sonunda kuyruk boş ya da neredeyse boş | 16 koşunun hepsinde 0 | ✓ |

## 6 · Sonuçtan sonra görülenler (karar girdisi değil)

1. **Pencere hükmü bandın sınırında.** Ortalama D (+0,0207) bandın (0,0222) 0,0015 altında; %95 GA'nın üst ucu (+0,047) δ'nın üstünde. Uzun pencerede fark +0,0360, standart pencerede +0,0154. Okuma kuralı BAĞIMSIZ der; bu sayılar raporda sınır olarak anılabilir.
2. **Tohum 1200 bütün adımlarda en düşük:** `PDR(pencere)` S'de 0,38 ve 0,44, U'da 0,36 ve 0,36; öteki tohumlar 0,68–0,93. Karıştırıcı açılmadan önceki dönemde de düşük (U'da 0,54–0,63; ötekilerde 0,92–0,98). K-259'un referansında da en düşük tohumdu. Sebebi incelenmedi.
3. **Kuyruk taşması** (pencere içi, 8 tohumun toplamı): S'de 905 ve 267, U'da 1 731 ve 1 188. Kusurlu uzun koşularda 20 039 ve 19 113 idi ve koşu sonunda kuyrukta 16 000 paket kalmıştı. U'daki taşmaların çoğu tohum 1200'de (1 181 ve 871).
4. **Standart pencerede düzeltilmiş kodla fark +0,0154** (eski kodla +0,0070). Değişim (E_d +0,0084) 8 tohumun gürültüsünün içinde; hüküm DUYARSIZ.
5. Standart pencerenin adımları K-259'un referans adımlarından biraz uzun sürdü (2 sa 10 dk ↔ 1 sa 41 dk; 1 sa 59 dk ↔ 1 sa 35 dk). O saatlerde makinede ayrıca kısa testler ve denetimler koştu; etkisi ölçülmedi.

## 7 · Bundan çıkan

- **Düzeltmenin etkisi DUYARSIZ:** δ (K-261), iki kapsam duyarlılığı (K-259), sönümlemenin duyarlılığı (K-260) ve Faz 5'in büyük ölçümü olduğu gibi kalır. Raporda bu ölçümlerin düzeltmeden önce yapıldığı ve düzeltmenin standart penceredeki etkisi yazılır (Babel −0,001, DESPARETE +0,007, fark +0,008; üçü de eşiğin ve bandın altında). Ana deney düzeltilmiş kodla koşar.
- **Pencere sorusu BAĞIMSIZ:** pencerenin üç değeri (`isinma_s`, `olcum_bitis_s`, `kosu_bitis_s`) köken defterinde SINANMAMIŞ'tan DUYARSIZ'a geçti (|Δ| = 0,0207). SINANMAMIŞ = 0, duyarlılık borcu 0. `v2/06` §8 koşul 1 ve §9'un pencere maddesi kapandı.
- **Yeni regresyon tabanı `k274`.** Köken defterinin kovaları bu ölçümden sonra değişti (DUYARSIZ 13, DÜNYA TANIMI 25, SINANMAMIŞ 0); mühürden önceki son regresyonda izinli fark olarak ilan edilir.
