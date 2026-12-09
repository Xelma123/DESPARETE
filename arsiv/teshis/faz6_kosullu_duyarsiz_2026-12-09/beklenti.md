# Faz 6 · köken defterinin koşullu üç DUYARSIZ kaydı — beklenti

> 9 Aralık 2026 · karar K-263 · **koşudan önce yazıldı**; commit'le girer, ölçüm ondan sonra yapılır. Ölçüm betiği (`olcum.py`) eski yöntemin betiğinden (`arsiv/teshis/faz4_4_k215_2026-10-06/protokol_kontrol.py`) türetildi ve bir duman koşusuyla sınandı (karar girdisi değil). Sonuç ayrı `sonuc.md`'ye yazılır, bu dosyaya dokunulmaz.

## 1 · Soru

Köken defterinde (`sim2/yapilandirma/kokenler.py`) üç DUYARSIZ kayıt bir koşul taşıyor:

- `kuyruk_kapasitesi` (50 paket): kayıt, DESPARETE'nin mühürden önce son hâliyle yeniden ölçülmesini istiyor.
- `saat_ofset_araligi_s` (±0,5 s), `saat_sapma_ppm` (20 ppm) ve `kuyruk_kapasitesi` o günün protokolleriyle (AODV-j, AOMDV-f, OLSR) ölçüldü; bugünkü OLSRv2, Babel ve DESPARETE 6'yla ölçülmedi.

Bu ölçüm şunu sorar: **bu üç parametre bugünkü dört protokolde de duyarsız mı?**

## 2 · Yöntem (eski ölçümün aynısı)

- Birincil hücre, kısa pencere: karıştırıcı 5. saniyede açılır, ölçüm 10–40 s, koşu 50 s (`kalibrasyon/duyarlilik.py::PENCERE`).
- 5 tohum: 1000–1004.
- Çarpanlar ×0,5 ve ×2: kuyruk 25 · 100 paket; saat sapması 10 · 40 ppm; saat ofseti ±0,25 · ±1 s (`duyarlilik._oynat`).
- Protokoller: AODV (AODV-k), OLSRv2 (OLSRv2-b), Babel (Babel-a), DESPARETE 6 (tam sürüm); her protokolde üç parametre.
- 4 protokol × (1 taban + 3 parametre × 2 çarpan) × 5 tohum = **140 koşu**.
- Ölçü pencere PDR'sidir; eski kayıtlarla aynı ölçü.
- Kod K-259'un dondurulmuş kopyasından yüklenir (`2d19a47`). Koşudan önce kopyanın özeti HEAD'le birebir olmalıdır.

## 3 · Koşu

- `kosu.sh olcum`: tek çağrı, 8 işçi; ~2,5–3 sa.
- Duman (`kosu.sh duman`; 9 Aralık 17:11–17:24, çıkış 0; `duman.txt`): tek tohum, dört protokolün taban konfigi. Dördü de hatasız koştu. Koşu başına süre AODV 12,6 dk, OLSRv2 4,9 dk, Babel 7,6 dk, DESPARETE 7,4 dk. Teslim oranları karar girdisi değildir.

## 4 · Okuma kuralı (ölçmeden önce)

Protokol × parametre × çarpan başına (`olcum.py`):

- Δ = tohum başına (PDR_oynatılmış − PDR_taban) ortalaması; band = 2 · SD / √5.
- Beş tohumda iz birebir → **BAĞLAMIYOR**.
- |Δ| < δ ve |Δ| ≤ band → **DUYARSIZ**; δ = 0,0326, ana deneyin çözünürlüğü (K-262).
- Aksi → **DUYARLI**.

Kural eski kuralın aynısıdır; yalnız eşik, kısa pencerenin R'si (0,0142) yerine δ'dır (K-262).

- Bir parametre dört protokolün hepsinde ve iki çarpanda BAĞLAMIYOR ya da DUYARSIZ çıkarsa kaydı DUYARSIZ kalır ve koşulu kapanır.
- Herhangi birinde DUYARLI çıkarsa bu bir karardır (eksen, kapsam ilanı ya da tam pencerede yeniden ölçüm) ve seçenekleriyle getirilir.

Köken defterinin metni mühürden önce, öteki güncellemelerle birlikte ve regresyonla güncellenir.

## 5 · Geçerlilik (K0)

- 140 koşunun hepsi hatasızdır (betiğin çıkışı 0); her hüküm 5 tohumladır.

## 6 · Öngörüler (koşudan önce; karar girdisi değil)

- Saat ofseti ve sapması: protokoller yalnız süre ölçer; etkiler küçük, büyük olasılıkla BAĞLAMIYOR ya da DUYARSIZ (|Δ| < 0,01).
- Kuyruk kapasitesi: karıştırma altında kuyruklar dolabilir; |Δ| < 0,02, büyük olasılıkla DUYARSIZ.
- En olası okuma: hiçbir hüküm DUYARLI çıkmaz.

## 7 · Kapsam dışı

- Tam pencerede ölçüm; ana deneyin tohumları (2000–2039).
- `gps_dikey_sigma_m` ve `rssi_olcum_sigma_db` (SINANMAMIŞ; ayrıca karara bağlanır).
