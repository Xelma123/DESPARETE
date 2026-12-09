# Faz 6 · karar eşiğinin gürültüsü (δ, K-261) — sonuç

> 9 Aralık 2026 · ölçüt `beklenti.md` ve okuma betiği `oku.py` (commit `7ec4a80`, koşudan önce) · kod `2d19a47` (K-259'un dondurulmuş kopyası; koşudan önce HEAD'le 186/186 birebir) · saatler `zaman.txt` · okuma `okuma.txt` (B = 2 000). Sonuçtan sonra görülenler ayrı bölümdedir ve karar girdisi değildir.

## 1 · Koşular ✓

Üç parti, dondurulmuş kopyadan. Her parti başlarken makinede başka iş yoktu.

| parti | tohum | başlangıç – bitiş | süre | koşu | geçerli |
|---|---|---|---|---|---|
| p1 | 1100–1106 | 8 Aralık 16:51 – 21:42 | 4 sa 51 dk | 21 | ✓ |
| p2 | 1107–1113 | 8 Aralık 21:43 – 9 Aralık 02:38 | 4 sa 55 dk | 21 | ✓ |
| p3 | 1114–1119 | 9 Aralık 02:38 – 06:58 | 4 sa 19 dk | 18 | ✓ |

- Toplam 14 sa 5 dk (beklenti §7: ~18–20 sa). Çıktılarda hata yok; aracın kendi denetimi her koşuda "birebir".
- Her partinin geçerliği teslim oranlarına bakılmadan denetlendi. Yürütücü başında değilken sıradaki parti beklemeden başlatıldı.

## 2 · Geçerlilik (beklenti §5) ✓

`oku.py`'nin denetimi: 60 koşu; her protokolde 1100–1119'un 20'si. Hepsi geçerli, tam uzunlukta ve yön ayrımlı. Her tohumda üç protokolün ürettiği paket sayısı aynı. Kod kimliği ve kurulum özeti K-259'un referansıyla aynı.

## 3 · Okuma (beklenti §4) ✓

Düzeyler (`PDR_açık`, telemetri; 20 tohumun ortalaması, en düşük – en yüksek): AODV 0,477 (0,282–0,643) · OLSRv2 0,588 (0,249–0,802) · Babel 0,754 (0,545–0,901).

| çift | ortalama fark | tohumlar arası sapma |
|---|---|---|
| AODV − OLSRv2 | −0,110 | 0,073 |
| AODV − Babel | −0,277 | 0,061 |
| OLSRv2 − Babel | −0,167 | 0,103 |

- **SD_ref = 0,1032** (OLSRv2 − Babel).
- **δ = 2 · 0,1032 / √40 = 0,0326.**
- **δ_DiD = √2 · δ = 0,0461** (K-261).

Güç (§0.4.3; B = 2 000, n = 40, ret p < 0,05/3):

| havuz | fark | sapma | MDE₈₀ | güç δ'da | güç 0,05'te | tohum kuralı |
|---|---|---|---|---|---|---|
| A (ön-kaydın kuralı) | 76 | 0,073 | **0,0365** | 0,734 | 0,954 | tetiklenmedi |
| B (yalnız taban çiftleri) | 60 | 0,080 | 0,0425 | 0,651 | 0,896 | tetiklenmedi |

**Okuma:** karar eşiği δ 0,0326; fark-içinde-farkın eşiği 0,0461. 40 tohumla yüzde 80 olasılıkla yakalanan en küçük fark 0,0365 (havuz A); tasarım hedefinin (0,05) altında. Ön-kaydın tohum kuralı tetiklenmedi: 40 tohum yeterli. Okuma hüküm vermez; sayılar mühürdeki kararların girdisidir.

## 4 · Öngörüler (beklenti §6; karar girdisi değil)

| | öngörü | ölçülen | |
|---|---|---|---|
| AODV | 0,35–0,45 | 0,477 | bandın üstünde |
| OLSRv2 | 0,45–0,55 | 0,588 | bandın üstünde |
| Babel | 0,62–0,70 | 0,754 | bandın üstünde |
| SD_ref ve çifti | 0,06–0,10, büyük olasılıkla AODV–Babel | 0,103, OLSRv2–Babel | ikisi de tutmadı |
| δ | 0,019–0,032 | 0,0326 | bandın hemen üstünde |
| δ_DiD | 0,027–0,045 | 0,0461 | bandın hemen üstünde |
| MDE₈₀ (A) | 0,03–0,045 | 0,0365 | tuttu |
| tohum kuralı | büyük olasılıkla tetiklenmez | tetiklenmedi | tuttu |
| B'nin MDE₈₀'i A'nınkinden büyük | | 0,0425 > 0,0365 | tuttu |

## 5 · DUYARSIZ hükümleri δ'ya karşı (K-262) ✓

Kural, δ ölçülmeden yazıldı: ölçülmüş en büyük |Δ| δ'dan küçükse parametre DUYARSIZ kalır. Değerler köken defterinden (`sim2/yapilandirma/kokenler.py`).

| parametre | en büyük \|Δ\| | δ'ya karşı |
|---|---|---|
| `yakalama_esigi_db` | 0,0118 | kalır |
| `gm_adim_s` | 0,0068 | kalır |
| `kuyruk_kapasitesi` | 0,0067 (OLSR) | kalır |
| `kanal_dilimi_s` | 0,0048 | kalır |
| `saat_sapma_ppm` | 0,0042 (OLSR) | kalır |
| `gm_alfa` | 0,0024 | kalır |
| `gps_hiz_sigma_ms` | 0,0000 | kalır |
| `saat_ofset_araligi_s` | 0,0000 | kalır |
| `komsu_omru_katsayisi` | 0,0000 | kalır |

Dokuzu da DUYARSIZ kalır (en büyük |Δ| 0,0118 < δ 0,0326). Etkiler kısa pencerede ölçülmüştü; bu, K-262'nin beyan edilen sınırıdır.

## 6 · Kuraldan sonra görülenler (karar girdisi değil)

1. **Düzeyler tohum kümesine göre değişiyor, eşli farklar değişmiyor.** Babel 0,754 (geliştirme tohumlarında 0,663, K-259'un tohumlarında 0,670); AODV ve OLSRv2 de ~0,08–0,09 yüksek. Eşli farklar ise kararlı: AODV − Babel −0,277 (geliştirmede −0,267) · OLSRv2 − Babel −0,167 (−0,168) · AODV − OLSRv2 −0,110 (−0,099). Geliştirme sayıları o günün ölçüsüyle, bütün trafikle.
2. **En gürültülü çift değişti.** Geliştirme tohumlarında AODV − Babel'di (0,078); burada OLSRv2 − Babel (0,103), AODV − Babel ise en sakini (0,061). OLSRv2 birkaç tohumda çok düşüyor (1119'da 0,249, 1111'de 0,284, 1107'de 0,363). En uç tohum (1119) çıkarılsa sapma 0,088 olurdu (δ 0,028) ve çift yine en gürültülüsü kalırdı. Kural 20 tohumun hepsini kullanır.
3. **Köken defterinin koşullu kayıtları.**
   - Dokuz kaydın üçünün koşulu bugünkü protokollerde tetiklenmiyor. DESPARETE 6 hız, konum ve kuyruk okumuyor (`protokoller/desparete6.py`). Dört protokolün hiçbiri koşum beacon'ını açmıyor (`kosum_beaconi = False`).
   - `kuyruk_kapasitesi` kaydı "DESPARETE mühürden önce son hâliyle yeniden" ölçülmesini istiyor; bu ölçüm yapılmadı.
   - `saat_ofset_araligi_s`, `saat_sapma_ppm` ve `kuyruk_kapasitesi` o günün protokolleriyle (AODV-j, AOMDV-f, OLSR) ölçüldü; bugünkü OLSRv2, Babel ve DESPARETE 6'yla ölçülmedi.
   - Bu üç kayıt mühürden önce kapanması gereken bir madde olarak `v2/06` §9'a yazıldı: ölçüm ya da beyan.

## 7 · Bundan çıkan

- **Karar eşiği δ = 0,0326, fark-içinde-farkın eşiği 0,0461.** 40 tohum ön-kaydın kuralına göre yeterli (MDE₈₀ 0,0365 < 0,05).
- **Mühür kararlarının girdisi** (`v2/06` §0.4.4, §9): "üstün"ün sayısal koşulu (karar eşiği mi, 0,05 mi), tasarım hedefinin yeniden değerlendirilmesi ve tohum sayısı.
- **Çözünürlük (K-262):** ana deneyin penceresinde çözünürlük δ'dır; dokuz DUYARSIZ hükmü kalır. Köken defterinin koşullu üç kaydı ayrıca kapanır (§6.3).
