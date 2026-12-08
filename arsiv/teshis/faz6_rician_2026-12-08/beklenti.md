# Faz 6 · sönümlemenin duyarlılığı: Rician K 6 ve 15 dB — beklenti

> 8 Aralık 2026 · karar K-260 (7 Aralık) · **koşudan önce yazıldı**; commit'le girer, koşular ondan sonra yapılır. Sonuç ayrı `sonuc.md`'ye yazılır, bu dosyaya dokunulmaz. Kuraldan sonra görülenler orada ayrı bölümdedir ve karar girdisi değildir.
>
> Bu beklenti K-259'un okumasından sonra yazıldı; 10 dB'lik referansın değeri biliniyor (+0,007, 3/8, `../faz6_duyarlilik_2026-12-02/sonuc.md` §3.4). Okuma kuralı K-259'unkidir ve değiştirilmedi; öngörüler bu bilgiyle yazıldı.

## 1 · Soru

Hızlı sönümlemenin şiddeti (Rician K), hava–hava bağı için doğrudan ölçülmemiş bir değerdir. Dolaylı aralık 6–15 dB, referans 10 dB'dir (`v2/14` §2). Faz 4'te simülatörün buna duyarlı olduğu ölçüldü: kâhinin teslimi 10 dB'ye göre 5 dB'de 0,126 düştü, 20 dB'de 0,077 arttı (K-214).

Bu ölçüm şunu sorar: **DESPARETE ile Babel arasındaki fark, sönümleme daha şiddetli (6 dB) ya da daha hafif (15 dB) olduğunda değişiyor mu?**

Bu bir duyarlılık analizidir, hipotez testi değil. Hüküm ana deneyde verilir.

## 2 · Ayarlar

| ayar | Rician K | geri kalan |
|---|---|---|
| referans | 10 dB | K-259'un referansı: 40 İHA, 33 km, ek kayıp 0, karıştırıcı 10 W ortalama (taban 40 dBm) |
| R6 | 6 dB | referansla aynı |
| R15 | 15 dB | referansla aynı |

- **Yalnız K değişir.** Alan ve karıştırıcının gücü yeniden seçilmez: soru, aynı dünyada sönümlemenin şiddetinin etkisidir. K'nın engellenen bağ oranına (ρ) etkisi ölçülmez.
- **Referans yeniden koşulmaz.** Referans koşuları K-259'unkilerdir (`../faz6_duyarlilik_2026-12-02/kayit_ref_babel.json`, `kayit_ref_tam.json`): aynı kod (`2d19a47`), aynı tohumlar, aynı araç, aynı ölçü.
- **Ayar kol etiketiyle verilir:** `@rician_k_db=6` ve `@rician_k_db=15`. Etiket referans dünyanın değerini ezer (`sim2/kanal/dunya.py::referans_2026`: ek alanlar dünyanın değerlerinden sonra uygulanır). Kod değişmez.
- `rician_k_db` köken defterinde TEDAVİ eksenidir: tedavi özetine girer, kurulum özetine girmez.

## 3 · Koşular

- Babel ve DESPARETE 6 (tam sürüm), birincil hücre, tam uzunluk (350 s), tohumlar **1200–1207**.
- İki ayar × iki kol = **4 adım**; her adım bir dalga (8 işçi).
- Araç `kalibrasyon/kayip_anatomisi.py`, K-259'un dondurulmuş kopyasından (`../faz6_duyarlilik_2026-12-02/kopya`). Koşudan önce kopyanın özeti yeniden alınır: kod dosyaları `2d19a47`'yle birebir olmalıdır.
- Betik `kosu.sh`; saatler `zaman.txt`'e yazılır.

## 4 · Okuma kuralı (ölçmeden önce; K-259'un beklentisinin §5'iyle aynı)

Her ayar için şunlar raporlanır:

- eşli farkın ortalaması (DESPARETE − Babel, `PDR_açık`, telemetri);
- 8 tohuma dayanan %95 güven aralığı (eşli farkların t aralığı);
- artı çıkan tohum sayısı.

Okuma kuralı:

- **fark sürdü:** ortalama > 0 ve 8 tohumun en az 6'sında artı;
- **fark kayboldu:** ortalama ≤ 0 ya da artı sayısı ≤ 4;
- **belirsiz:** geri kalan durum (ortalama > 0 ve 5 artı).

Okuma K-259'un okuma betiğiyle, iki çağrıda yapılır:

    py -3.11 -I arsiv/teshis/faz6_duyarlilik_2026-12-02/oku.py --dizin arsiv/teshis/faz6_duyarlilik_2026-12-02 --ayarlar ref
    py -3.11 -I arsiv/teshis/faz6_duyarlilik_2026-12-02/oku.py --dizin arsiv/teshis/faz6_rician_2026-12-08 --ayarlar R6,R15

Ayarlar referansla yan yana verilir. Okuma betimleyicidir; "üstün" sözcüğü kullanılmaz, o hüküm yalnız ana deneyindir.

## 5 · Geçerlilik (K0)

Her koşu geçerli olmalıdır:

- paket sayımı tutar, ölçüm penceresi 50–320 s'dir, satırda yön ayrımı (telemetri sayımı) vardır;
- iki kolda aynı tohumlar ve aynı üretilen paket sayısı vardır.

Ayar ve kod kayıttan denetlenir:

- kod kimliği (`arac_hash`) K-259'un koşularınınkiyle aynıdır (`82aa9afbc02ce52f45c542fca5376af1`);
- kurulum özeti referansınkiyle aynıdır, çünkü yalnız tedavi ekseni değişir;
- tedavi özeti her tohumda referansınkinden ve iki ayarda birbirinden farklıdır (ayar uygulanmış).

Bir ayar bu şartları sağlamazsa o ayar raporlanmaz; sebebi yazılır.

## 6 · Öngörüler (koşudan önce; karar girdisi değil)

Dayanak: K-259'da fark, bağların zayıfladığı ayarlarda büyüdü (6 dB ek kayıpta +0,080, 12 dB'de +0,107); referansta yeni tohumlarla kayboldu (+0,007). Şiddetli sönümleme (düşük K) bağları zayıflatır ve dalgalandırır; hafif sönümleme (yüksek K) onları kararlı kılar.

| ayar | aralık | not |
|---|---|---|
| R6 | −0,02 … +0,08 | bağlar daha dalgalı; fark büyüyebilir |
| R15 | −0,03 … +0,04 | bağlar daha kararlı; referansa yakın |

En olası okuma: R15'te fark kaybolur; R6'da belirsiz kalır ya da sürer.

## 7 · Süre ve düzen

- 4 adım. K-259'da referansın adımları 1 sa 35 dk ve 1 sa 41 dk sürdü; adım başına ~1,3–1,8 sa, toplam ~6–7 sa, tek partide (8 saatin altında).
- Koşu dondurulmuş kopyadan, tek ağır iş olarak yapılır; makine uyanık tutulur.

## 8 · Kapsam dışı

- AODV, OLSRv2 ve kâhin koşulmaz; karıştırıcısız ikiz koşulmaz.
- Alan ve karıştırıcının gücü yeniden seçilmez.
- K başka bir eksenle birlikte değiştirilmez.
- Ana deneyin tohumlarına (2000–2039) dokunulmaz.
- Raporda sonuç Bulgular'ın duyarlılık tablosuna (Tablo 7) iki satır olarak girer.
