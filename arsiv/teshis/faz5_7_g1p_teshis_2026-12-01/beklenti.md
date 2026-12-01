# Faz 5.7 · G1-P'nin teşhisi — DESPARETE 6'nın karıştırıcısız, hareketsiz koldaki kopma beyanı kümesi — beklenti (ölçmeden önce)

> 1 Aralık 2026 · 5.7 kuyruğunun G1-P'si kaldı (`../faz5_7_kapanis_2026-11-30/G1p.txt`): M4 yanlış tespit 2/8, sınır 1/8. Birincisi OLSRv2 1001 (tespit gecikmesi 47 s); K-249'un koşusunda da vardı ve kapı o gün 1/8'le geçti. İkincisi DESPARETE 6 1000: tespit gecikmesi 143 s. Bu kolda karıştırıcı yoktur; gecikme, hayalet açılış anından (150 s) sayılır. Yani beyan kümesi 292–293 s kovasındadır. M3 1/8 (Babel 1000) ve M1 1/4 (Babel) K-249'unkiyle aynıdır; DESPARETE 6'nın M1'i 2 SE içindedir (−0,0147; 2 SE 0,0249). Rakiplerin altı satırı K-249'un koşusuyla birebirdir.
>
> 5.7 beklentisinin kuralı ("Kalan kapı, kusur ve karar"): bir evre kapısı DESPARETE 6 yüzünden kalırsa sebep ayrı, önceden yazılı bir teşhisle ölçülür ve karar bana getirilir. Seçenekler K-239'un kayıtlı muafiyeti ya da kuralın yeniden düşünülmesidir. Protokolün ayarı değişmez (K-254). Bu belge o teşhisin beklentisidir.

## 1 · Sorular

- **S1 · Küme.** 292–293 s kovasında kaç kopma beyanı var? Hangi düğümler, hangi ardıl için ve B4 kural 18'in hangi sebebiyle beyan etti (komşu silindi · bağ kullanılmaz · ilanın ömrü doldu)? Beyanlar tek bir ardılın kaybına mı bağlı?
- **S2 · Kök.** Kümeyi açan olay ne? Her beyan için: ilanın yaşı ve ömür sınırı (`ILAN_OMUR_KAT` × komşunun aralığı), son selamdan beri geçen süre, bağın B3 durumu, sebepleri ve maliyeti.
- **S3 · Fizik.** Hareketsiz kolda konumlar sabit, sönümleme donuktur; bağların fiziksel kalitesi değişmez. Simülatörün fiziksel kopma sayacı (kâhinin gördüğü, protokolden bağımsız) bu koşuda kaç?
- **S4 · Ölçütün eşiği.** Temiz evrenin kova momentleri (0,06 · 0,118) ve taranan pencere sayısıyla (170) M4'ün eşiği kaç beyan? Koşunun bütününde kova başına beyan sayısının dağılımı ne?
- **S5 · Kurala uyum.** Her kopma beyanı kural 18'in üç sebebinden birine dayanıyor mu, beyan edilen komşu bir önceki niyetli kancanın sonunda ardıl mıydı? Uymayan beyan bir kusurdur.

## 2 · Koşu

- `teshis.py`, 5.7'nin dondurulmuş kopyasından (`../faz5_7_kapanis_2026-11-30/kopya`, `120ce15` ile birebir, `kopya_ozet.txt`). Kurulum G1-P'nin işçisiyle aynıdır (`kalibrasyon/evre_metrikleri_kapilari.py::_g1p_is`): referans dünya, `statik-yok`, yere toplama, tohum 1000, tam pencere, protokol fabrikası `kalibrasyon/aodv_uygunluk.py::_fabrika("desparete6")`. Tek koşu, ~11 dk (G1p.txt'te 653 s). Kuyruk bittikten sonra, makinede başka ağır iş yokken koşulur.

      PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1 py -3.11 -u arsiv/teshis/faz5_7_g1p_teshis_2026-12-01/teshis.py arsiv/teshis/faz5_7_kapanis_2026-11-30/kopya > arsiv/teshis/faz5_7_g1p_teshis_2026-12-01/teshis.txt

- **Kaydedici yalnız okur.** B4'ün `Yol.guncelle` ve `Yol._beyan` yöntemleri sarmalanır; özgün yöntemler değişmeden çağrılır. Kopma beyanının sebebi `_beyan`ın kendi koşullarıyla, beyandan hemen sonra aynı bilgiden okunur. Kayıt rota defterinin kopma olaylarıyla düğüm başına sırayla eşleştirilir; ham kayıt `teshis.json`'a yazılır.
- **K0 · birebirlik.** Koşunun satırı G1p.txt'tekiyle birebir olmalı: `pdr_temiz` 0,96675 · şok −0,019916666666666694 · kova momentleri 0,06 ve 0,11757575757575757 · tespit gecikmesi 143 s. Değilse kaydedici davranışı değiştiriyordur ya da kod farklıdır; teşhis geçersizdir. Kaydedicinin kayıt sayısı rota defterinin kopma sayısına düğüm düğüm eşit olmalı.

## 3 · Karar kuralı

Teşhis karar vermez; olguları verir. Karar benimdir:
- **S5'te uymayan beyan varsa** bu bir kusurdur: 5.7 beklentisinin kusur kuralı uygulanır (yalnız kusur düzeltmesi, `v2/06` §10'a "sonuçtan sonra", birincil ve ikiz 8 tohumla yeniden, kuyruk yinelenir).
- **Beyanlar kurala uyuyorsa** seçenekler, 5.7 beklentisindeki gibi:
  1. **K-239'un kayıtlı muafiyeti, M4 maddesi için.** DESPARETE 6'nın tespit gecikmesi "yorumlanamaz" diye raporlanır. Birincil metrik `PDR_açık` evre metriği değildir; bu muafiyetten etkilenmez. Muafiyet kaydı ölçüldüğü dosyaların özetine bağlanır (DD-12). Kodda G1-P'nin M4 maddesi için kayıt yeri yoktur (bugünkü kayıt yalnız G1ç'nin D'si ve G4ç'nin p99'u için); seçilirse `kalibrasyon/evre_metrikleri_kapilari.py`'ye eklenir. Bu ölçüm aletinin değişikliğidir; protokol ve simülatör değişmez.
  2. **Kuralın yeniden düşünülmesi.** M4'ün ya da G1-P'nin sınırının değişmesi sonuçtan sonradır; `v2/06` §10'a öyle yazılır ve bütün protokollere aynı uygulanır.
- Kararla birlikte K-256 (5.7'nin kapanışı) yazılır.

## 4 · Öngörüler (ölçüt değil)

- **S4:** eşik 5'tir (kestirim: negatif binom, ortalama 0,06, varyans 0,1176, kuyruk olasılığı 0,05 / 170); yani kümede bir saniyede en az 6 beyan var.
- **S1–S2:** küme tek bir ardılın birkaç komşuda aynı saniyede aday olmaktan çıkmasıyla açıldı. En olası sebep ilanın ömrünün dolmasıdır (kural 4): o komşunun selamları birkaç aralık boyunca alıcılarına ulaşmadı. İkinci olasılık komşunun silinmesidir. Kümenin yarısından çoğu aynı ardıla aittir.
- **S3:** fiziksel kopma sayacı 0'dır; küme bağların fiziğinden değil, selam kayıplarından doğar.
- **S5:** beyanların hepsi kurala uyar (~%85).
