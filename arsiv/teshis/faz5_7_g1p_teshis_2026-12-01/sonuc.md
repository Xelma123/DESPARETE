# Faz 5.7 · G1-P'nin teşhisi — sonuç

> 1 Aralık 2026 · ölçüt `beklenti.md` (commit `20fe0eb`, koşudan önce) · koşu `zaman.txt`: 18:52:44 – 18:58:02, 5.7'nin dondurulmuş kopyasından · üretici `teshis.py` → `teshis.txt`, ham kayıt `teshis.json`.

## 0 · Geçerlilik (K0) ✓

Koşunun satırı G1-P'ninkiyle birebir: `pdr_temiz` 0,96675 · şok −0,019916666666666694 · kova momentleri 0,06 ve 0,11757575757575757 · tespit gecikmesi 143 s. Kaydedicinin kopma kayıtları rota defteriyle düğüm düğüm aynı (28 ↔ 28).

## 1 · Sorular

- **S4 · eşik:** temiz evrenin kova momentleri 0,0600 ve 0,1176; taranan pencere 170; kuyruk 2,94·10⁻⁴ → **eşik 5**: bir saniyede 5'ten fazla beyan tespit sayılır. Koşu boyunca 28 kopma beyanı var: temizde (50–150 s) 6, 150 s'den sonra 20. Beyanlı kovalar: 1 beyanlı 10 kova · 3 beyanlı 2 kova (56 s ve 162 s) · 4 beyanlı 1 kova (201 s) · **8 beyanlı 1 kova (292 s)**.
- **S1 · küme:** [292, 293) s kovasında 8 beyan, 8 ayrı düğümden (2, 14, 21, 24, 34, 36, 37, 39). Hepsinin ardılı **geçit (düğüm 0)**; hepsinin sebebi **ilanın ömrü** (B4 kural 4 ve 18).
- **S2 · kök:** geçidin son ilanı aralığını 0,55 s bildiriyordu (selam aralığı en kısa değerinde, I = 0,5 s); ömür sınırı 3,5 × 0,55 = 1,93 s. Sekiz düğümde ilanın yaşı 1,93–1,96 s, yani sınırı en çok 0,03 s geçmişti; son selam sekizinde de aynı andaydı. Bağların durumu olağan, sebep kümesi boş; maliyetler sonlu. Sekiz yolun hepsi 0,00–0,50 s içinde geri kuruldu (`rota_kuruldu`). Kümenin kökü tek bir olay: geçidin bir sonraki selamı, bildirdiği kısa aralığın 3,5 katından biraz geç ulaştı ve geçide bağlı sekiz düğüm aynı kancalarda kopma beyan etti. Selamın neden geç ulaştığı (geçidin kanala erişimi, kaybolan selamlar) bu kayıtta ölçülmedi.
- **S3 · fizik:** fiziksel kopma sayacı **0**. Hareketsiz, karıştırıcısız kolda bağların fiziği değişmedi.
- **S5 · kurala uyum:** kural 18'e uymayan beyan **0/28**. Her beyan bağımsız kaynaklarla denetlendi: önceki ardıl, ilanın yaşı ömür sınırının üstünde. Kodda kusur izi yok.

Bütün koşuda 28 beyanın 28'i ilanın ömründen; 56 s'deki 3'lü ve 201 s'deki 4'lü kümeler de aynı desende olabilir (ayrıca dökülmedi).

## 2 · Öngörülerle karşılaştırma

| öngörü | ölçülen | |
|---|---|---|
| eşik 5; kümede en az 6 beyan | eşik 5; 8 beyan | ✓ |
| tek bir ardılın birkaç komşuda aynı saniyede aday olmaktan çıkması; en olası sebep ilanın ömrü; yarıdan çoğu aynı ardılın | 8/8 aynı ardıl (geçit), 8/8 ilanın ömrü | ✓ |
| fiziksel kopma 0 | 0 | ✓ |
| beyanların hepsi kurala uyar (~%85) | 0/28 kural dışı | ✓ |

## 3 · Karar için olgular

**Karar (1 Aralık, K-256):** seçenek 1, K-239'un kayıtlı muafiyeti, yalnız M4 maddesi için. Uygulama `kalibrasyon/evre_metrikleri_kapilari.py`; hüküm kipiyle G1-P geçti (`hukum.txt`); donmadan sonra tam takım 1330 passed, mimari ihlalsiz (`tam_takim.txt`, `mimari_donma.txt`, `donma_zaman.txt`).

- DESPARETE 6'nın kopma beyanları kuralına uygun; kusur yok. Bu yüzden 5.7 beklentisinin kusur yolu uygulanmaz.
- Yanlış tespit, M4'ün bir varsayımından doğuyor. Boş dağılım temiz evrenin kova sayımlarından kestiriliyor; DESPARETE 6'da temiz evrede beyan çok seyrek (0,06/s), eşik bu yüzden 5. Geçit birçok düğümün ardılı olduğu için geçitteki tek bir gecikme, ona bağlı bütün düğümlerde aynı saniyede beyan doğuruyor. Sayım tek olayı sekiz kez sayıyor.
- OLSRv2'nin aynı kapıdaki tespiti de bir beyan kümesindendi (K-249: 196. saniyede 17 beyan, eşik 16).
- Seçenekler (5.7 beklentisi, "Kalan kapı, kusur ve karar"):
  1. K-239'un kayıtlı muafiyeti, yalnız M4 maddesi için: DESPARETE 6'nın tespit gecikmesi "yorumlanamaz" diye raporlanır. Birincil metrik `PDR_açık` evre metriği değildir; etkilenmez. Kodda G1-P'nin M4 maddesi için kayıt yeri açılır (ölçüm aletinin değişikliği).
  2. Kuralın yeniden düşünülmesi (sonuçtan sonra, `v2/06` §10; bütün protokollere aynı): ör. M4'te beyanlar yerine kovadaki ayrı olaylar sayılır (aynı ardılın aynı saniyedeki beyanları bir olay). Metriğin tanımı ana deneyden önce değişir; OLSRv2'nin tespitini de etkileyebilir.
