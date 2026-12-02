# Faz 6 · iki kapsam seçiminin duyarlılığı: düğüm sayısı ve bağ uzunluğu — beklenti

> 2 Aralık 2026 · karar K-259 · **kodlamadan ve kalibrasyondan önce yazıldı**; commit'le girer. Kod, testler, regresyon, kalibrasyon ve koşular ondan sonra yapılır. Sonuç ayrı `sonuc.md`'ye yazılır, bu dosyaya dokunulmaz. Kuraldan sonra görülenler orada ayrı bölümdedir ve karar girdisi değildir.

## 1 · Soru

Referans dünyanın iki kapsam seçimi, 40 İHA ve ~9–10 km'lik bağ, kaynakla sabitlenemiyor (`rapor/11` §1.1–1.2). Bu ölçüm şunu sorar: **DESPARETE'nin Babel'e karşı farkı, sürü 20 ya da 60 İHA olduğunda ve bağlar yarıya ya da dörtte bire indiğinde sürüyor mu?**

Bu bir duyarlılık analizidir, hipotez testi değil. Hüküm ana deneyde verilir. Bu ölçümün sonucu raporda duyarlılık analizi olarak yer alır.

## 2 · Ayarlar

| ayar | düğüm | ek kayıp | alan | karıştırıcının gücü |
|---|---|---|---|---|
| referans | 40 | 0 dB | 33 km | 10 W ortalama (bugünkü) |
| N20 | 20 | 0 dB | yeniden seçilir | yeniden seçilir |
| N60 | 60 | 0 dB | yeniden seçilir | yeniden seçilir |
| K6 | 40 | 6 dB | yeniden seçilir | yeniden seçilir |
| K12 | 40 | 12 dB | yeniden seçilir | yeniden seçilir |

- **Ek kayıp (`ek_alim_kaybi_db`, yeni ayar):**
  - Alıcıya ulaşan her sinyalden, İHA'lardan ve karıştırıcıdan gelenlerden, aynı miktar düşülür.
  - Modelin içermediği gövde gölgelemesinin ve anten yöneliminin temsilidir.
  - Serbest uzayda 6 dB bağı yaklaşık yarıya, 12 dB dörtte bire indirir.
  - Varsayılanı 0'dır; o zaman simülatör birebir eskisidir.
  - Geçidin yer istasyonuna bağı (kayıpsız kabul) etkilenmez.
- **Alanın seçimi:** K-188'in ölçütüyle, `kalibrasyon/calisma_noktasi.py`, 30 tohum, kâhin grafiği. Seçilen alan, kendisi ve daha küçük bütün aday alanlar bağlı kalan en büyük alandır.
- **Karıştırıcının gücü:**
  - Derin sızma ailesinde engellenen bağ oranını (ρ) referansın 0,173'üne en yakın yapan güç seçilir (`kalibrasyon/karistirici_gucu.py`'nin ρ ölçüsü, yeni alanda).
  - Çizelge (15 s açık, 15 s sessiz), aracın yolu ve açılış anı değişmez.
  - Referansta güç bugünkü 10 W'tır; yeniden seçilmez.
- **Değişmeyenler:** birincil hücrenin geri kalanı (formasyon, yere toplama, telemetri ve komut yükü, pencere). DESPARETE 6 ve Babel donmuş kodlarıyla koşar; protokol dosyalarına dokunulmaz (`tests2/test_donma.py`).

## 3 · Kod değişikliği (kodlamadan önceki tanımı)

1. **`sim2/yapilandirma/konfig.py`:** `ek_alim_kaybi_db: float = 0.0` eklenir. Köken defterine kaydı girer (`kokenler.py`): duyarlılık ekseni, K-259.
2. **Kanal:** alım gücünün hesaplandığı yerde her alımdan `ek_alim_kaybi_db` düşülür. Bu, İHA'dan İHA'ya ve karıştırıcıdan İHA'ya gelen sinyallerin hepsini kapsar. Kâhinin kanal grafiği aynı hesabı kullandığı için onu da kapsar.
3. **Araçlar:** `calisma_noktasi.py` ve `karistirici_gucu.py`'ye `--dugum N` ve `--ek-kayip X` seçenekleri eklenir. Varsayılanlar bugünkü davranıştır.
4. **Testler:**
   - varsayılanda (0 dB) alım gücü birebir aynı;
   - X dB'de her alım tam X dB düşük (İHA ve karıştırıcı sinyali);
   - araçların yeni seçenekleri konfiglere doğru geçer.
5. **Regresyon:** varsayılan 0 dB olduğu için `k259`, `k257`'yle birebir olmalı. Yalnız kodun özeti ve köken kaydı farklı olabilir.

## 4 · Koşular

- Babel ve DESPARETE 6 (tam sürüm), birincil hücre, tam uzunluk (350 s), tohumlar **1200–1207**.
- Beş ayar × iki kol = **10 adım**; her adım bir dalga (8 işçi).
- Araç `kalibrasyon/kayip_anatomisi.py`. Ayar farkları kolun etiketine yazılır, örneğin `babel@dugum_sayisi=60+alan_en_m=…+alan_boy_m=…+karistirici_guc_override_dbm=…`.
- Ölçü `PDR_açık`'tır (telemetri, K-257), iki gerçeklemesiyle (satır ↔ ham liste).
- Her ayarda DESPARETE − Babel eşli farkı hesaplanır; aynı tohum bir eşleştirme birimidir.

## 5 · Okuma kuralı (ölçmeden önce)

Her ayar için şunlar raporlanır:
- eşli farkın ortalaması;
- 8 tohuma dayanan %95 güven aralığı (eşli farkların t aralığı);
- artı çıkan tohum sayısı.

Okuma kuralı:
- **fark sürdü:** ortalama > 0 ve 8 tohumun en az 6'sında artı;
- **fark kayboldu:** ortalama ≤ 0 ya da artı sayısı ≤ 4;
- **belirsiz:** geri kalan durum (ortalama > 0 ve 5 artı).

Bu okuma betimleyicidir. "Üstün" sözcüğü kullanılmaz; o hüküm yalnız ana deneyindir. Ayarların farkı referansla yan yana verilir. Referans, aynı tohumlarla ve aynı ölçüyle yeniden koşulduğu için tek karşılaştırma ölçeğidir.

## 6 · Geçerlilik (K0)

Her koşu geçerli olmalıdır: paket sayımı tutar, ölçüm penceresi 50–320 s'dir, satırda yön ayrımı vardır. Satırdaki `pdr_acik_telemetri` ham listeden tam eşitlikle yeniden üretilir (`arsiv/teshis/faz6_kr2_yon_2026-12-02/s2_denetim.py`'nin kuralı).

Kalibrasyonlar da tutarlı olmalıdır:
- seçilen alanda 30 tohumun hepsinde ağ bağlıdır;
- seçilen güçte ρ, 0,173'ün ±0,03'ü içindedir.

Bir ayar bu şartları sağlamazsa o ayar raporlanmaz; sebebi yazılır.

## 7 · Öngörüler (kodlamadan önce; karar girdisi değil)

- **Alan:**
  - N20 ≈ 24–28 km;
  - N60 ≈ 36–42 km;
  - K6 ≈ 14–19 km;
  - K12 ≈ 6–10 km.
  - Dayanak: bağlı bir ağ için alan kabaca N/log N ile ve bağ uzunluğunun karesiyle büyür; yer–hava açıları ve gölgeleme hücresi ölçeklenmediği için bant geniş tutuldu.
- **Karıştırıcının gücü (ρ ≈ 0,173 için):**
  - N20 ve N60: 37–43 dBm (alan az değişir).
  - K6 ve K12: 30–42 dBm.
  - Küçük alanda İHA'lar karıştırıcıya daha dik açıyla bakar ve görüş hattı artar; bu yüzden aynı ρ için gücün düşmesi en olasıdır.
- **DESPARETE − Babel farkı (`PDR_açık`, telemetri):**

  | ayar | aralık | not |
  |---|---|---|
  | referans | +0,03 … +0,10 | geliştirmede bütün trafikle +0,067; yeni tohumlarda biraz küçülebilir |
  | N20 | 0,00 … +0,08 | daha az aktarma, yönlendirmenin payı küçülür |
  | N60 | +0,03 … +0,12 | — |
  | K6 | +0,02 … +0,10 | — |
  | K12 | −0,02 … +0,10 | en belirsiz ayar: yer–hava açıları ve hız oranları değişir |

  En olası okuma: fark referansta, N60'ta ve K6'da sürer; N20 ve K12 belirsiz olabilir.

## 8 · Süre ve düzen

1. **Kod, testler ve regresyon:** ~1,5 sa. KR-2'nin regresyonu commit'lendikten sonra başlar.
2. **Kalibrasyon:** dört ayar için alan ve güç taramaları; yalnız kâhin grafiği, kısa (~1–2 sa).
3. **Koşular:** 10 adım, ~17 sa, üç partide; her parti 8 saatin altında.
   - Referans: Babel ~1,8 sa, DESPARETE ~1,3 sa.
   - N20: ~yarı süre.
   - N60: ~iki kat süre.
   - K6 ve K12: referans kadar.
4. **Kopya:** koşular dondurulmuş kopyadan, tek ağır iş olarak; makine uyanık tutulur. Saatler `zaman.txt`'e yazılır.

## 9 · Kapsam dışı

- AODV, OLSRv2 ve kâhin bu ölçümde koşulmaz.
- Karıştırıcısız ikiz koşulmaz: soru farkın sürüp sürmediğidir, karıştırmaya özgülüğü değil.
- Düğüm sayısı ve bağ uzunluğu birlikte değiştirilmez; her eksen tek başına değişir.
- Ana deneyin tohumlarına (2000–2039) dokunulmaz.
