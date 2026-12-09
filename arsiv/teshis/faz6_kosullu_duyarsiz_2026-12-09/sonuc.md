# Faz 6 · köken defterinin koşullu üç DUYARSIZ kaydı — sonuç

> 9 Aralık 2026 · K-263 · beklenti `beklenti.md` (koşudan önce, `09a65aa`) · koşu 9 Aralık 17:30:49 – 21:05:04 (3 sa 34 dk), K-259'un dondurulmuş kopyasından (`2d19a47`) · çıktılar `olcum.txt`, `kayit.json`, `zaman.txt`. Beklentiye dokunulmadı.

## 1 · Geçerlik (beklenti §5)

- 140 koşu, hata 0, betiğin çıkışı 0 ✓.
- Her hüküm 5 tohumla (1000–1004); GEÇERSİZ yok ✓.
- Süre 3 sa 34 dk; dumanın koşu başına sürelerinden kestirim ~2,5–3 sa idi.

## 2 · Hükümler (beklenti §4'ün kuralıyla; δ = 0,0326)

Δ = tohum başına (PDR_oynatılmış − PDR_taban) ortalaması (pencere PDR'si); band = 2 · SD / √5.

| parametre | çarpan | AODV | OLSRv2 | Babel | DESPARETE 6 |
|---|---|---|---|---|---|
| `kuyruk_kapasitesi` (50) | ×0,5 (25) | BAĞLAMIYOR | +0,0184 (band 0,0216) DUYARSIZ | BAĞLAMIYOR | BAĞLAMIYOR |
| | ×2 (100) | BAĞLAMIYOR | +0,0159 (0,0211) DUYARSIZ | BAĞLAMIYOR | BAĞLAMIYOR |
| `saat_sapma_ppm` (20) | ×0,5 (10) | BAĞLAMIYOR | BAĞLAMIYOR | −0,0035 (0,0186) DUYARSIZ | **−0,0250 (0,0181) DUYARLI** |
| | ×2 (40) | BAĞLAMIYOR | BAĞLAMIYOR | −0,0028 (0,0093) DUYARSIZ | **−0,0342 (0,0247) DUYARLI** |
| `saat_ofset_araligi_s` (±0,5 s) | ×0,5 (±0,25 s) | BAĞLAMIYOR | BAĞLAMIYOR | +0,0000 (0,0000) DUYARSIZ | +0,0000 (0,0000) DUYARSIZ |
| | ×2 (±1 s) | BAĞLAMIYOR | BAĞLAMIYOR | +0,0000 (0,0000) DUYARSIZ | +0,0000 (0,0000) DUYARSIZ |

BAĞLAMIYOR: beş tohumda iz birebir. Saat ofsetinde Babel ve DESPARETE 6'nın pencere PDR'si beş tohumda da aynı kaldı, iz ise birebir değil; kural bunu DUYARSIZ sayar.

## 3 · Okuma

- **`kuyruk_kapasitesi`:** dört protokolde de BAĞLAMIYOR ya da DUYARSIZ. Kaydın koşulu ("DESPARETE'nin son hâliyle yeniden ölçülmeli") kapanır: DESPARETE 6'da iz birebir. Kayıt DUYARSIZ kalır.
- **`saat_ofset_araligi_s`:** dört protokolde de BAĞLAMIYOR ya da DUYARSIZ. Koşulu (o günün protokolleriyle ölçülmüştü) kapanır; kayıt DUYARSIZ kalır.
- **`saat_sapma_ppm`:** AODV ve OLSRv2'de BAĞLAMIYOR, Babel'de DUYARSIZ; **DESPARETE 6'da iki çarpanda DUYARLI.** 40 ppm'de |Δ| δ'yı da aşıyor (0,0342 > 0,0326); 10 ppm'de δ'nın altında ama bandın dışında. Beklentinin kuralıyla bu bir karardır: eksen, kapsam ilanı ya da tam pencerede yeniden ölçüm (K-262'nin yolu da "tam pencerede yeniden ölçülür ya da kapsam ilanına gider"); seçenekleriyle getirilir.

## 4 · Öngörülerle karşılaştırma (beklenti §6)

| öngörü | ölçülen | |
|---|---|---|
| saat ofseti ve sapması BAĞLAMIYOR ya da DUYARSIZ, \|Δ\| < 0,01 | ofset: dördünde de ✓ · sapma: AODV, OLSRv2, Babel ✓; DESPARETE 6 −0,025 ve −0,034 | kısmen |
| kuyruk \|Δ\| < 0,02, DUYARSIZ | en büyük +0,018 (OLSRv2), DUYARSIZ | ✓ |
| hiçbir hüküm DUYARLI çıkmaz | 2 DUYARLI (DESPARETE 6, saat sapması) | ✗ |

## 5 · Sonuç görüldükten sonra görülenler (karar girdisi değil)

- **Yön tutarlı.** DESPARETE 6'nın saat sapmasındaki on farkının onu da eksi: 10 ppm'de −0,0025 · −0,0417 · −0,0033 · −0,0384 · −0,0392; 40 ppm'de −0,0200 · −0,0492 · −0,0234 · −0,0743 · −0,0042 (tohum 1000–1004). Sapmayı yarıya indirmek de iki katına çıkarmak da teslimi düşürdü. İki çarpan aynı taban koşusunu paylaştığı için iki farkı birbirinden bağımsız değildir. Babel'de yönler karışık (+0,0309 … −0,0242).
- **Simülatörün saat modeli** (kodda bakıldı): her düğümün sapması N(0, σ) ppm'den çekilir; σ'yı değiştirmek bütün düğümlerin sapmasını aynı oranda ölçekler (`sim2/cekirdek/saat.py`). Yerel saat t_yerel = t · (1 + sapma) + ofset'tir ve simülatörde yalnız üç yerde kullanılır: protokolün gözlemindeki saat, komşu tablosunun son duyulma anı ve komşu kayıtlarının bellek temizliği (`sim2/kosum/dugum.py`). Uyandırmalar yerel saatle çizelgelenmez. DESPARETE 6 yerel saati her kancada "şimdi" olarak okur (`protokoller/desparete6.py`), öteki protokoller de öyle. Etkinin DESPARETE'nin hangi kuralından geldiği incelenmedi.
- **Kapsam:** kısa pencere (ölçüm 10–40 s, karıştırıcı 5. saniyede açılır) ve 5 tohum. Ana deneyin penceresi (50–320 s) ve tohum sayısı farklıdır.
- 20 ppm'in kaynağı köken defterinde: 802.11'in ±25 ppm toleransının içinde, tipik kristal; 20 ppm'lik bir düğümde 350 s'de 7 ms. Sapma normal dağılımdan çekildiği için ±25 ppm'in dışında kalan düğümlerin payı σ = 10'da ~%1, 20'de ~%21, 40'ta ~%53'tür (normal dağılımla hesap).

## 6 · Bundan çıkan

- `kuyruk_kapasitesi` ve `saat_ofset_araligi_s`: DUYARSIZ kalır, koşulları kapanır. Köken defterinin metni mühürden önce, öteki güncellemelerle birlikte ve regresyonla güncellenir (beklenti §4).
- `saat_sapma_ppm`: DESPARETE 6'da DUYARLI → karar. Seçenekler: tam pencerede yeniden ölçüm (ana deneyin penceresiyle, DESPARETE ve Babel), kapsam ilanı (sonuçlar 20 ppm'e koşullu, kısa penceredeki duyarlılık raporda), eksen. Karar verilene kadar kayıt DUYARSIZ yazılmaz.
- **Karar (9 Aralık, K-265):** kapsam ilanı — `saat_sapma_ppm` dünya tanımına geçer, kısa penceredeki duyarlılığı raporda; yeniden ölçülmez.
