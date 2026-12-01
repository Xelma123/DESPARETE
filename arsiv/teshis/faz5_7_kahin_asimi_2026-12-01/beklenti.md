# Faz 5.7 · U1'in kâhin aşımı — zarf ve hata araması (DESPARETE 6, yere toplama)

> 1 Aralık 2026, 06:20 · koşudan önce yazıldı. Ölçüt yeni değildir: 5.7 beklentisinin §4 madde 2'si (`../faz5_7_kapanis_2026-11-30/beklenti.md`, commit `120ce15`, kuyruktan önce). Bu belge o maddenin nasıl uygulandığını yazar. Commit'i koşudan sonra yapılabilir; ölçüt ve karar kuralı 5.7 beklentisindeki gibidir, burada değişmez.

## Tetik

U1'in yere toplama koşusu (`../faz5_7_kapanis_2026-11-30/U1_yere_toplama.txt`, 1 Aralık 01:59) U1-B'de temiz: 12 hücrenin hepsi eşiğin üstünde. U1-U'da kâhin aşımı var: hareketli dokuz hücrede DESPARETE 6'nın teslim oranı ETX kâhinininkinden yüksek. Aşım (DESPARETE 6 − ETX, U1'in kaydından, `ciktilar2/aodv_uygunluk/desparete6_referans_2026_yere_toplama_son.json`):

| hücre | DESPARETE 6 | ETX | aşım | |
|---|---|---|---|---|
| formasyon 1000 | 0,962260 | 0,960150 | +0,0021 | R (0,0126) içinde: kayıt yeter |
| formasyon 1001 | 0,955075 | 0,946715 | +0,0084 | R içinde: kayıt yeter |
| formasyon 1002 | 0,963747 | 0,949527 | +0,0142 | zarfa bakılır |
| bağımsız 1000 | 0,836693 | 0,820441 | +0,0163 | zarfa bakılır |
| bağımsız 1001 | 0,938355 | 0,888194 | +0,0502 | zarfa bakılır |
| bağımsız 1002 | 0,921322 | 0,833424 | +0,0879 | zarfa bakılır |
| görev 1000 | 0,937334 | 0,907798 | +0,0295 | zarfa bakılır |
| görev 1001 | 0,912962 | 0,867880 | +0,0451 | zarfa bakılır |
| görev 1002 | 0,940152 | 0,899836 | +0,0403 | zarfa bakılır |

## Zarf (K-192 b)

- Kâhinler protokolden bağımsız koşar: aynı hücre ve tohumda aynı sonucu verirler. Dört hücrenin zarfı Babel'in K-244 kuyruğunda ölçüldü (`../babel_zarf_2026-10-15/`; `kalibrasyon/aodv_uygunluk.py::KAHIN_ASIMI_ACIKLANMIS["babel"]`): bağımsız 1001 en olası teslim 0,9663 · en kısa yol 0,6762; bağımsız 1002 0,8803 · 0,6311; görev 1001 0,9261 · 0,5826; görev 1002 0,9626 · 0,6739. O dört hücrede ETX kâhininin bugünkü değeri o kayıtla aynıdır (0,8882 · 0,8334 · 0,8679 · 0,8998); bu değerler yeniden kullanılır.
- Zarfı ölçülmemiş üç hücrede (bağımsız 1000, görev 1000, formasyon 1002) en olası teslim ve en kısa yol kâhinleri `aomdv_zarf_hucre.py`'nin kurulumuyla (`kol="u1"`, U1'in yapılandırması) koşulur. ETX kâhini U1'in kaydından alınır.
- Karar: DESPARETE 6 ≤ zarf ise "ETX kâhini bu hücrede üst sınır değil" beyanıyla kayda girer.

## Hata araması (K-248'in maddeleri; 5.7 beklentisi §4 madde 2)

Zarfı aşan hücrede (bağımsız 1002 zarfı aşıyor: 0,9213 > 0,8803; formasyon 1002 zarfa göre belirsiz olduğu için önceden eklendi) DESPARETE 6, ETX kâhini ve en olası teslim kâhini paket kaydıyla yeniden koşulur:
1. **Kimlik:** DESPARETE 6 ve ETX U1'in kaydıyla birebir; en olası teslim zarf kaydıyla 4 basamak aynı. Tutmazsa düzen hatalıdır.
2. **Sayım ve korunum:** korunum geçerli; DESPARETE 6'da kopya 0; doğan paket sayısı kâhinlerinkiyle aynı; teslim kimliklerinde tekrar yok (paket defteri çift teslimi `teslim_edildi`'de yapısal olarak reddeder).
3. **Sızıntı:** mimari denetimi ihlalsiz (`../faz5_7_kapanis_2026-11-30/mimari.txt`, kuyruğun ilk adımı, çıkış 0).
4. **Kâhinin fazla kaybı** sebebine göre: düşme sebeplerinin farkı (kâhin − DESPARETE 6) ve yalnız birinin teslim ettiği paketler; dilim içi evreye göre teslim (kâhin grafiğinin bayatlığı, M1).

Karar: 1–3 temiz ve kâhinin fazla kaybı ölçülmüşse hücre "kâhin bu hücrede üst sınır değil" beyanıyla `KAHIN_ASIMI_ACIKLANMIS["desparete6"]`a ve `KAYITLI_ORAN`a girer (K-248). Temiz değilse kusur aranır, protokol donmaz.

## Koşu

`teshis.py`, 5.7'nin dondurulmuş kopyasından (`KOK=../faz5_7_kapanis_2026-11-30/kopya`). 11 koşu, 8 işçi, iki dalga; tahmin ~1,5 sa (U1'de hareketli kollarda DESPARETE 6 39–60 dk, kâhin 36–42 dk). Önce kısa pencereli bir duman koşusu (`TESHIS_KISA=1`, iki koşu).

## Öngörüler (ölçüt değil)

- Bağımsız 1000 ve görev 1000 zarfın içinde kalır: hareketli kollarda en olası teslim kâhini ETX'ten 0,05–0,08 yüksektir (Babel'in dört hücresi).
- Formasyon 1002'de en olası teslim ETX'in altında kalabilir (Babel'in eşler arası formasyon 1001'inde 0,8891 ↔ 0,9424); o zaman zarf ETX'tir ve hücre hata aramasına girer.
- Hata araması temiz çıkar; kâhinin fazla kaybı iletim başarısızlığındadır (K-248'in deseni: kâhin yolu kanal modelinden seçer, trafiğin yükünü ve çarpışmaları görmez).

## Ölçümden sonra (1 Aralık 08:01; ölçüt değişmedi)

İlk koşunun sonucu `teshis.txt`te. Zarfın içinde: bağımsız 1000 · 1001, görev 1001 · 1002. Zarfın dışında: bağımsız 1002, formasyon 1002 ve **görev 1000** (0,9373 > en olası teslim 0,9241). İlk ikisinin hata araması koşuldu, temiz. Görev 1000 hata aramasına önceden eklenmemişti; 5.7 beklentisinin §4 madde 2'si ("zarfı da aşan hücrede K-248'in hata araması aynı maddelerle yapılır") gereği eklendi: DESPARETE 6 ve ETX kâhini paket kaydıyla yeniden koşulur (en olası teslimin paket kaydı ilk koşuda var). Sonuç `teshis_2.txt`.
