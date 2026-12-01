# Faz 5.7 · U1'in kâhin aşımı — sonuç

> 1 Aralık 2026 · ölçüt 5.7 beklentisinin §4 madde 2'si (`../faz5_7_kapanis_2026-11-30/beklenti.md`, commit `120ce15`); uygulanışı bu klasörün `beklenti.md`'si (koşudan önce yazıldı; sonundaki "ölçümden sonra" bölümü görev 1000'in eklenmesini yazar). Koşular (`zaman.txt`): 06:09–08:01 (11 koşu) ve 08:02–08:27 (2 koşu), 5.7'nin dondurulmuş kopyasından. Üretici `teshis.py` → `teshis.txt`, `teshis_2.txt`; ham kayıt `teshis.jsonl`; hüküm `hukum.txt`.

## 1 · Zarf (K-192 b)

| hücre | DESPARETE 6 | ETX | en olası teslim | en kısa yol | zarf | |
|---|---|---|---|---|---|---|
| bağımsız 1000 | 0,8367 | 0,8204 | 0,8465 | 0,6333 | 0,8465 | içinde |
| bağımsız 1001 | 0,9384 | 0,8882 | 0,9663* | 0,6762* | 0,9663 | içinde |
| bağımsız 1002 | 0,9213 | 0,8334 | 0,8803* | 0,6311* | 0,8803 | **dışında** (+0,0410) |
| görev 1000 | 0,9373 | 0,9078 | 0,9241 | 0,6899 | 0,9241 | **dışında** (+0,0133) |
| görev 1001 | 0,9130 | 0,8679 | 0,9261* | 0,5826* | 0,9261 | içinde |
| görev 1002 | 0,9402 | 0,8998 | 0,9626* | 0,6739* | 0,9626 | içinde |
| formasyon 1002 | 0,9637 | 0,9495 | 0,9577 | 0,8223 | 0,9577 | **dışında** (+0,0060) |

\* Babel'in K-244 kuyruğundaki zarf koşusundan; kâhinler protokolden bağımsızdır ve ETX'in değerleri o kayıtla aynıdır. Bağımsız 1002'de en olası teslim bu koşuda yeniden ölçüldü: 0,880303 (kayıt 0,8803). Formasyon 1000 (+0,0021) ve 1001 (+0,0084) R içinde, zarf adımı gerekmez.

## 2 · Hata araması (K-248'in maddeleri)

| | bağımsız 1002 | formasyon 1002 | görev 1000 |
|---|---|---|---|
| kimlik (U1 kaydıyla) | DESPARETE 6 ve ETX birebir; en olası teslim 4 basamak aynı | birebir | birebir |
| korunum · kopya · teslimde tekrar | geçerli · 0 · yok | geçerli · 0 · yok | geçerli · 0 · yok |
| doğan paket (DESPARETE 6 = kâhinler) | 12 799 | 12 799 | 12 798 |
| mimari denetimi | ihlalsiz (`../faz5_7_kapanis_2026-11-30/mimari.txt`) | aynı | aynı |
| yalnız DESPARETE 6 · yalnız kâhin · ikisi | 1 362 · 837 · 10 430 | 507 · 430 · 11 828 | 878 · 708 · 11 118 |
| kâhinin fazla kaybı (kâhin − DESPARETE 6) | iletim başarısızlığı +417, kuyruk taşması +219 (DESPARETE 6'da "hedef yok" 111) | iletim başarısızlığı +128 ("hedef yok" 50) | iletim başarısızlığı +230 ("hedef yok" 60) |
| kâhin grafiğinin dilim içi bayatlığı (M1) | yok: kâhinin teslimi dilim boyunca 0,870 → 0,875 | yok: 0,958 → 0,955 | yok: 0,926 → 0,928 |

Üç hücrede de kusur izi yok; kâhinin fazla kaybı ölçüldü ve iletim başarısızlığında toplanıyor. Bu, Babel'in eşler arası aşımlarındaki desenle aynıdır (K-248): kâhin yolu kanal modelinden seçer, trafiğin yükünü ve çarpışmaları görmez.

## 3 · Kayıt ve hüküm

- Dokuz aşım `kalibrasyon/aodv_uygunluk.py`'de `KAHIN_ASIMI_ACIKLANMIS["desparete6"]`a (zarf içindeki dört hücre K-192 b, zarfı aşan üç hücre K-248, R içindeki iki hücre) ve `KAYITLI_ORAN["desparete6"]`a girdi.
- `aodv_uygunluk.py --dunya referans_2026 --desen yere_toplama --protokol desparete6 hukum ciktilar2/aodv_uygunluk/desparete6_referans_2026_yere_toplama_son.json` → `hukum.txt`: **U1-U geçti · U1-B temiz.**
- Kayıtlara dokunan testler (`tests2/test_aodv.py`, `tests2/test_desparete6.py`): 66 geçti.

## 4 · Öngörülerle karşılaştırma

| öngörü | ölçülen | |
|---|---|---|
| bağımsız 1000 ve görev 1000 zarfın içinde | bağımsız 1000 içinde; görev 1000 dışında (+0,0133) | kısmen |
| formasyon 1002'de zarf ETX olabilir, hücre hata aramasına girer | zarf en olası teslim (0,9577 > ETX 0,9495); hücre yine dışında | kısmen |
| hata araması temiz; kâhinin fazla kaybı iletim başarısızlığında | öyle | ✓ |
