# Faz 6 · pencere üçlüsü (ısınma · ölçüm bitişi · koşu bitişi) — beklenti

> 9 Aralık 2026 · karar K-263 · **koşudan önce yazıldı**; commit'le girer, koşular ondan sonra yapılır. Okuma betiği (`oku.py`) de koşudan önce yazıldı ve K-259'un kayıtlarından türetilen sahte kayıtlarla sınandı. Sonuç ayrı `sonuc.md`'ye yazılır, bu dosyaya dokunulmaz.

## 1 · Soru

Ön-kaydın bir sonucu raporlanabilir saymasının ilk koşulu, sonucun koşu uzunluğundan bağımsız olmasıdır (`v2/06` §8 koşul 1: yön ve büyüklük; ısınma ve ölçüm penceresi birlikte taranır). Köken defterinde pencerenin üç değeri bu yüzden SINANMAMIŞ'tır (`isinma_s` 50 s, `olcum_bitis_s` 320 s, `kosu_bitis_s` 350 s).

Bu ölçüm şunu sorar: **DESPARETE ile Babel arasındaki fark, koşu ve ölçüm penceresi uzadığında değişiyor mu?**

## 2 · Ayarlar

| pencere | ısınma | ölçüm bitişi | koşu bitişi | koşular |
|---|---|---|---|---|
| standart | 50 s | 320 s | 350 s | K-259'un referansı (yeniden koşulmaz) |
| uzun | 100 s | 620 s | 650 s | bu ölçüm |

- Uzun pencerede ölçüm penceresi 270 s'den 520 s'ye çıkar; karıştırıcının açık dönemleri ~6'dan ~16'ya çıkar. Trafik ölçüm bitişinde durur ve iki pencerede de 30 s'lik boşalma vardır.
- **Isınma birincil ölçüye girmez.** Trafik koşunun başından üretilir; ısınma yalnız sayımın başladığı andır (`sim2/ag/trafik.py`). Karıştırıcı ilk kez 150. saniyede açılır (`karistirici_baslangic_s`); 50 ve 100 s'lik ısınmanın ikisi de bundan önce biter. Bu yüzden açık dönemler iki ısınmada aynıdır. Isınma, ön-kaydın "birlikte taranır" kuralı için uzun pencerede yine değiştirilir; etkisi yalnız betimleyici ölçülerde görülür.
- **Uzun pencere aynı tohumun başka bir çekimidir.** Akışların doğum zamanları tek sıralı bir rastgele akıştan çekilir: önce akışın fazı, sonra her doğumun titreşimi (`sim2/ag/trafik.py`). Ölçüm bitişi uzayınca her akış daha çok doğum çeker; sonraki akışların fazları bu yüzden ilk saniyeden itibaren farklı olur. D, pencerenin etkisiyle birlikte trafiğin bu yeni çekiminin etkisini de taşır; band bu dalgalanmayı da içerir. Bu, ön-kaydın sorusuna uygundur: aynı tohum başka bir uzunlukta koşulur.
- Ayar kol etiketiyle verilir: `@isinma_s=100+olcum_bitis_s=620+kosu_bitis_s=650`. Kod değişmez.

## 3 · Koşular

- Babel ve DESPARETE 6 (tam sürüm), birincil hücre, tohum **1200–1207**: K-259'un referansıyla aynı tohumlar, aynı kod (`2d19a47`, K-259'un dondurulmuş kopyası), aynı araç.
- İki adım (`P_babel`, `P_tam`), her biri bir dalga (8 işçi). 650 s'lik koşu, 350 s'liğin ~1,9 katı sürer: adım başına ~3 sa, toplam ~6 sa.
- Betik `kosu.sh`; saatler `zaman.txt`'e.
- AODV ve OLSRv2 bu ölçüme girmez (K-263): soru ana karşılaştırmanın penceresidir; AODV'nin uzun koşusu ~6 sa daha eklerdi.

## 4 · Okuma kuralı (ölçmeden önce)

Ölçü `PDR_açık` (telemetri), ham listenin sayımından. Tohum başına:

- d_std(s) = DESPARETE − Babel, standart pencere;
- d_uzun(s) = DESPARETE − Babel, uzun pencere;
- D(s) = d_uzun(s) − d_std(s).

Kural, köken defterinin DUYARSIZ kuralıdır; eşik olarak ana deneyin çözünürlüğü δ = 0,0326 kullanılır (K-261, K-262):

- band = 2 · SD(D) / √8;
- **BAĞIMSIZ:** |ortalama D| < δ ve |ortalama D| ≤ band;
- **BAĞIMLI:** aksi.

Yön ayrıca işaret testiyle raporlanır (8 tohumda artı sayısı, iki yönlü p). Okuma `oku.py` ile yapılır. Betimleyici olarak iki protokolün kendi değişimi (uzun − standart) de verilir.

BAĞIMSIZ çıkarsa pencerenin üç değeri köken defterinde SINANMAMIŞ'tan DUYARSIZ'a geçer. Bu değişiklik mühürden önce, köken defterinin öteki güncellemeleriyle birlikte ve regresyonla yapılır. BAĞIMLI çıkarsa bu bir karardır ve seçenekleriyle getirilir.

## 5 · Geçerlilik (K0)

- İki uzun pencere kolunda 1200–1207'nin 8'i vardır; hepsi geçerli ve yön ayrımlıdır.
- Kayıttaki ölçüm penceresi uzun kollarda [100, 620), referansta [50, 320) olmalıdır.
- İki uzun pencere kolunun ürettiği paket sayısı tohum başına aynıdır.
- Kod kimliği (`arac_hash`) K-259'un koşularınınkiyle aynıdır.

Bir koşu bu şartları sağlamazsa okuma yapılmaz (`oku.py` çıkış 1); sebep aranır ve yazılır.

## 6 · Öngörüler (koşudan önce; karar girdisi değil)

- Standart pencerede fark +0,007 idi (K-259). Uzun pencerede fark −0,02 … +0,04 arasında olur.
- ortalama D −0,02 … +0,03; büyük olasılıkla BAĞIMSIZ.
- İki protokolün düzeyi uzun pencerede biraz düşebilir: sürü ve karıştırıcının aracı daha çok yol alır.

## 7 · Süre ve düzen

- ~6 sa; tek ağır iş. Köken defterinin koşullu kayıtlarının ölçümünden sonra koşar.
- Makine uyanık tutulur.

## 8 · Kapsam dışı

- AODV, OLSRv2 ve kâhin; karıştırıcısız ikiz.
- Ana deneyin tohumlarına (2000–2039) dokunulmaz.
