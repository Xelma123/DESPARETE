# Faz 6 · sönümlemenin duyarlılığı (K-260) — sonuç

> 8 Aralık 2026 · ölçüt `beklenti.md` (commit `d7ba138`, koşudan önce) · kod `2d19a47` (K-259'un dondurulmuş kopyası) · saatler `zaman.txt` · okuma `okuma.txt`. Sonuçtan sonra görülenler ayrı bölümdedir ve karar girdisi değildir.

## 1 · Koşular ✓

`kosu.sh hepsi`, 8 Aralık 07:55:28 – 14:38:04; çıkış 0. Başlamadan önce kopyanın özeti HEAD'le (`d7ba138`) karşılaştırıldı: kod dosyalarının 186'sı da birebir; tek fazla dosya K-259'un regresyon çıktısı. Makinede başka iş yoktu.

| adım | süre | geçerli | tohum | üretilen paket |
|---|---|---|---|---|
| R6_babel | 1 sa 55 dk | ✓ | 8/8 (1200–1207) | 102 395 |
| R6_tam | 1 sa 49 dk | ✓ | 8/8 | 102 395 |
| R15_babel | 1 sa 27 dk | ✓ | 8/8 | 102 395 |
| R15_tam | 1 sa 32 dk | ✓ | 8/8 | 102 395 |

- Çıktılarda hata yok. Aracın kendi denetimi (bütün trafiğin açık dönem oranı, satır ↔ ham liste) her adımda 8/8 "birebir".
- Toplam 6 sa 43 dk (beklenti §7: ~6–7 sa). Şiddetli sönümlemede (6 dB) adımlar daha uzun sürdü.

## 2 · Geçerlilik (beklenti §5) ✓

- 32 koşunun hepsi geçerli, tam uzunlukta ve yön ayrımlı. İki kolda aynı tohumlar ve aynı üretilen paket sayısı.
- Kod kimliği (`arac_hash`) K-259'un koşularınınkiyle aynı. Kurulum özeti referansınkiyle aynı. Tedavi özeti her tohumda referansınkinden ve iki ayarda birbirinden farklı: yalnız K değişti.

## 3 · Okuma (beklenti §4) ✓

K-259'un okuma betiğiyle, iki çağrıda (`okuma.txt`; iki çağrı da çıkış 0). Ölçü `PDR_açık` (telemetri), ham listenin sayımından.

| ayar | Rician K | Babel | DESPARETE | eşli fark | %95 GA (8 tohum, t) | artı | okuma |
|---|---|---|---|---|---|---|---|
| referans (K-259) | 10 dB | 0,670 | 0,677 | +0,007 | −0,015 … +0,029 | 3/8 | kayboldu |
| R6 | 6 dB | 0,573 | 0,616 | +0,043 | +0,007 … +0,079 | 7/8 | **sürdü** |
| R15 | 15 dB | 0,653 | 0,692 | +0,038 | +0,001 … +0,076 | 6/8 | **sürdü** |

Tohum tohum farklar `okuma.txt`'tedir.

**Okuma:** DESPARETE'nin Babel'e farkı sönümleme daha şiddetli (6 dB) ve daha hafif (15 dB) olduğunda sürdü. Referansta (10 dB), aynı tohumlarla, kaybolmuştu. Okuma betimleyicidir; "üstün" hükmü yalnız ana deneyindir.

## 4 · Öngörüler (beklenti §6; karar girdisi değil)

| ayar | öngörü | ölçülen | |
|---|---|---|---|
| R6 | −0,02 … +0,08 | +0,043 | tuttu |
| R15 | −0,03 … +0,04 | +0,038 | tuttu (üst uca yakın) |

"En olası okuma" yarı tuttu: R6'da fark sürdü; R15'te kaybolmadı, sürdü.

## 5 · Kuraldan sonra görülenler (karar girdisi değil)

1. **Düzeyler.** Babel 0,573 · 0,670 · 0,653; DESPARETE 0,616 · 0,677 · 0,692 (6 · 10 · 15 dB). Şiddetli sönümleme iki protokolü de düşürüyor.
2. **Referans yalnız kaldı.** K-259 ve bu ölçümle, referansın dışındaki altı ayarın hepsinde fark sürdü (+0,038 … +0,107). Referansa en yakın iki ayarda, yalnız K değişince, fark +0,04 civarında.
   - Referanstaki +0,007, geliştirme tohumlarındaki +0,067'nin de bu değerlerin de altında.
   - Veriyle iki açıklama da tutarlı: geliştirme tohumlarının iyimserliği (`../faz6_duyarlilik_2026-12-02/sonuc.md` §4.5) ya da referans ayarda bu sekiz tohumun düşük bir çekimi. Sebebi ölçülmedi.
   - K değişince sönümleme farklı çekilir; konumlar ve trafik aynı tohumda aynı kalır. Sekiz tohumluk eşli farkın ortalamasının standart hatası referansta 0,009, R6'da ve R15'te 0,015–0,016.

## 6 · Bundan çıkan

- **Okuma:** fark sönümlemenin iki ayarında da sürdü (6 dB'de +0,043, 15 dB'de +0,038). Hüküm yalnız ana deneyindir.
- **Ana deney için:** birincil hücre ön-kayıtta sabittir (`v2/06` §0.3); bu okuma onu değiştirmez. Referanstaki farkın büyüklüğünü ana deneyin 40 tohumu ölçer.
- **Rapor:** sonuç Bulgular'ın duyarlılık tablosuna (Tablo 7) iki satır olarak girer.
