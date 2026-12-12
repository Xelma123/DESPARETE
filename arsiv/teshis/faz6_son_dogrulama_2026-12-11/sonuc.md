# Faz 6 · mühürden önceki son doğrulama: koşum hattının dumanı ve son regresyon — sonuç

> 12 Aralık 2026 · ölçüt `beklenti.md` (koşudan önce, commit `7f9812d`). Kuyruk `kosu.sh` (11 Aralık 23:39 – 12 Aralık 03:16; adımların saatleri `zaman.txt`), bütün adımlar çıkış 0. Bu belge sonuçtan sonra yazıldı.

## 0 · Kopya ✓

`kopya_ozet.txt`: commit `7f9812d` · 191 dosya birebir, fark 0. Kopyanın simülatör kodu `arac_hash` 0bf0299640c727a1887fbc4b9a59ceca; dumanın ve regresyonun bütün satırları bu özeti taşır.

## 1 · Koşum hattının dumanı ✓

Duman 2 sa 31 dk sürdü (partinin duvar süresi 2,51 sa); analiz 4 s.

| ölçüt (`beklenti.md` §1) | çıkan | |
|---|---|---|
| 1 · çıkış 0; 14/14 bitti; hata kaydı 0; geçersiz 0 | çıkış 0; 14/14 bitti ve geçerli; hata kaydı 0 (`kosum.txt`) | ✓ |
| 2 · denetim "Sorun yok"; kimlik özetleri tek; paket evreni üç hücrede ve altı kolda aynı; ham denetimi; plan ↔ konfig ve çizelge | "Sorun yok"; `arac_hash`, mod, dünya, pencere (50, 320), açılma 150 s, kol başına `protokol_hash`, hücre başına `kurulum_hash` tek; paket evreni 1 tohum, farklı 0; bütünlük sorunu 0 | ✓ |
| 3 · koşu sonunda kuyrukta 50'den az | 14 koşunun hepsinde 0 | ✓ |
| 4 · analiz çıkış 0; bölümler dolu; DUMAN; DESPARETE 6'nın tespit gecikmesi "yorumlanamaz" | çıkış 0; "veri yok" diyen bölüm 0; rapor DUMAN diyor; etiket ve muafiyet notu basıldı (`analiz.md`, `analiz.json`) | ✓ |

Ölçüm aletlerinin ve analizin kod özetleri de tek (`kalibrasyon_hash` a76e6087bd52, `analiz_hash` 014ed7f6d56c). Dumanın teslim oranlarına bakılarak hiçbir karar verilmedi.

**Ölçülenler** (8 işçi, geliştirme tohumu 1003; koşu süresi dk · satır MB · sıkıştırılmış dosya MB):

| hücre | AODV-k | OLSRv2-b | Babel-a | DESPARETE 6 | katman kapalı | kâhin |
|---|---|---|---|---|---|---|
| birincil | 133,2 · 0,63 · 0,25 | 58,2 · 0,75 · 0,30 | 83,6 · 0,87 · 0,35 | 69,0 · 0,97 · 0,36 | 59,4 · 0,99 · 0,37 | 34,7 · 0,87 · 0,35 |
| ikiz | 134,3 · 0,67 · 0,27 | 52,2 · 0,83 · 0,33 | 66,1 · 0,94 · 0,37 | 49,6 · 1,03 · 0,38 | — | — |
| dayanıklılık | 131,9 · 0,64 · 0,26 | 52,6 · 0,75 · 0,30 | 84,4 · 0,88 · 0,35 | 66,1 · 0,97 · 0,36 | — | — |

Bir tohumun 14 koşusu toplam 1 075 dk (17,9 sa) işçi süresi ve 4,6 MB sıkıştırılmış dosya tutar.

**Faz 7'nin hesabı (hesap, ölçülmedi):** 40 tohum × 17,9 sa / 8 işçi ≈ 90 sa, işçiler hiç boş kalmazsa. Hücre başına: birincil ~36,5 sa · ikiz ~25 sa · dayanıklılık ~28 sa. İşçi süresinin üçte birinden fazlası (%37) AODV-k'nindir: 120 koşu, her biri ~2,2 sa. Dumanın son saatinde yalnız AODV-k'nin üç koşusu koşuyordu; makine tam yükteyken koşular biraz uzayabilir. Önceki kaba hesap ~110 sa idi. Disk: 40 × 4,6 MB ≈ 0,18 GB.

## 2 · Son regresyon ve mimari denetimi ✓

Regresyonun üretimi 65,8 dk sürdü: 89/89 vaka geçerli, hata 0 (`uret_k278.txt`).

| ölçüt (`beklenti.md` §2) | çıkan | |
|---|---|---|
| 1 · 89/89 bulgusuz, "BİREBİR (izinli farklar dışında)"; değişen vaka ilanı yok | 89/89 bulgusuz, "BİREBİR (izinli farklar dışında)" (`karsilastir_k278.txt`) | ✓ |
| 2 · farklar yalnız kod kimliğinde (`protokol_hash` yalnız iki kâhinin 12 vakasında) ve izinli üç köken kovasında | `arac_hash`, `calisma_kimligi`, `kosu_kimligi`, `zaman_damgasi_utc` 89 vakada; `protokol_hash` 12 vakada: `en_guvenilir_kahin` 9 · `en_kisa_yol_kahin` 3; öteki 77 vakada `protokol_hash` birebir; izinli DÜNYA TANIMI, DUYARSIZ, SINANMAMIŞ 89 vakada | ✓ |
| 3 · mimari: ihlal 0; kökensiz sabit 0 | ihlal 0; taranan sabit 86, kökensiz 0; 7 not, bilgi (`mimari_k278.txt`) | ✓ |

Protokol başına `protokol_hash` sayımı `k274` ↔ `k278`'in satırlarından yapıldı: farklı yalnız iki kâhin (12 vaka); aynı kalanlar `protokoller/` paketindeki ve değişmeyen test dosyalarındaki protokoller (77 vaka).

## 3 · Öngörüler

| öngörü | çıkan | |
|---|---|---|
| dumanın süresi ~3–4 sa | 2 sa 31 dk | ✗ daha kısa |
| satır ~1 MB, dosya ~0,3 MB; 560 koşu ~0,2 GB | satır 0,63–1,03 MB, dosya 0,25–0,38 MB; 560 koşu ~0,18 GB (hesap) | ✓ |
| regresyonun üç ölçütü tutar | tuttu | ✓ |
| regresyon ~1,5 sa | 1 sa 6 dk | ✓ daha kısa |

Süre tahmini teşhis (c)'nin adım sürelerinden geliyordu. O adımlar 8 tohumun en uzununu ve ölçüm aracının kancalarıyla koşulan koşuları ölçüyordu; koşumun tek koşuları daha kısa çıktı.

## 4 · Bundan çıkan

- Koşum ve analiz hattı referans dünyada uçtan uca çalışıyor. Ana deney bu hatla, mühür commit'inin dondurulmuş kopyasından koşulabilir.
- Simülatörün ve protokollerin davranışı `k274`'ten beri değişmedi. Yeni regresyon tabanı `k278`.
- Faz 7'nin hesabı ~90 sa'e indi (hesap). Parça planı için hücre ve kol başına süreler §1'de.
