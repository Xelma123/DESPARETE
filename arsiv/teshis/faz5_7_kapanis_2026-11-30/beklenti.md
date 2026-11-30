# Faz 5.7 · DESPARETE 6'nın kapanışı — regresyon · U3 · G1-P · U1 · G1ç · G2ç + G4ç — beklenti (ölçmeden önce)

> 30 Kasım 2026 · `v2/12` §1 adım 5.7 · K-254'ten sonra: protokol geliştirmesi durdu, DESPARETE 6 büyük ölçümdeki hâliyle donar. Ölçülen commit `a5094fc`'den beri `protokoller/`, `sim2/`, `kalibrasyon/`, `analiz/` ve `tests2/` değişmedi (`git diff --stat a5094fc HEAD` boş). Bu kuyruk, rakiplerin Ekim'deki kapanışının (K-244 kuyruğu, `../rakipler_k244_2026-10-14/`) DESPARETE 6 için eşidir; ölçütlerin hiçbiri değişmez. Kod bu beklentinin commit'indedir:
> - `kalibrasyon/regresyon_satirlari.py`: DESPARETE 6'nın iki vakası ve fabrikası (tam sürüm, U1'in fabrikasıyla aynı kurulum);
> - `kalibrasyon/evre_metrikleri_kapilari.py`: G1-P'nin ve çizelgeli kapıların kümesinde `desparete` (v0.4.1) yerine `desparete6`;
> - bu klasörde `u3.py` ve `kosu.sh`.
>
> Koşu dondurulmuş kopyadan yapılır (`kopya/`, commit'le birebir, `kopya_ozet.txt`). Simülatörün davranışı k249'dan beri değişmedi. `sim2/`deki tek değişiklik, köken defterine eklenen 16 TÜRETİLMİŞ kayıttır (f956c48, 18 Kasım; `kalibrasyon/karistirma_isaretleri.py`'nin teşhis sabitleri, simülasyona girmez). R = 0,0126 ve G3ç geçerli kalır, yeniden koşulmaz.

## Kuyruk (sırayla, tek ağır iş; ~9–10 sa)

| adım | ne | süre (kestirim) |
|---|---|---|
| 1 | regresyon: `uret k255`, mimari denetimi, `karsilastir k249 k255` | ~1,5 sa |
| 2 | U3: `u3.py` (küçük dünya, 4 protokol × 60 ve 120 s) | ~10 dk |
| 3 | G1-P: `evre_metrikleri_kapilari.py 1p` | ~30 dk |
| 4 | U1, yere toplama: `aodv_uygunluk.py --dunya referans_2026 --desen yere_toplama --protokol desparete6` | ~3,5 sa |
| 5 | G1ç: `evre_metrikleri_kapilari.py 1c` | ~1,5–2 sa |
| 6 | G2ç + G4ç: `evre_metrikleri_kapilari.py 2c` | ~2–2,5 sa |

Süreler önceki koşulardan: K-244 kuyruğu (regresyon 79 dk; iki protokol ve kâhinle U1 5 sa 20 dk; G1ç 1 sa 48 dk; G2ç + G4ç 2 sa 15 dk), K-249'un G1-P'si (22 dk) ve büyük ölçümde DESPARETE 6'nın adım süreleri (ikiz 0,80–0,94 sa, birincil 1,09–1,36 sa). G1-P kısa ve kalma olasılığı en yüksek kapı olduğu için U1'den önce koşar.

## 1 · Regresyon k249 → k255

- **Yeni iki vaka** (`--yeni`): `u-birincil-desparete6` (birincil hücre, 1003) · `u-bagimsiz-surekli-desparete6-dugum_kaybi` (hareketli kolda beş düğüm 15–35 s arasında kaybolur, 1010). İkisi de Babel'in vakalarının eşidir ve geçerli olmalı: `korunum_tamam` · `mutabakat_tamam`.
- **Öteki 87 vaka BİREBİR.** İzinli farklar:
  - kod kimliği (`arac_hash`, `kosu_kimligi`, `protokol_hash`); araç bunlara kendiliğinden izin verir;
  - `teshis.koken_kovalari` (`--izin`): köken defterinin f956c48'deki 16 kaydı. Beklenen fark yalnız `TURETILMIS` kovasında ve +16'dır. İzin önekle verildiği için bu ayrıca denetlenir. Başka bir kova oynamışsa ilan edilmemiş bir değişiklik vardır; sebebi bulunmadan kuyruğun sonuçları kullanılmaz.
- **Mimari denetimi:** yapısal ihlal yok, çıkış 0.
- Karşılaştırma temiz değilse (çıkış ≠ 0) kuyruk durur. Yeni taban `k255` olur.

## 2 · U3 — karıştırma ve hareket yokken kontrol yükü

Soru: DESPARETE 6'nın kontrol iletileri sakin bir ağda zamanla büyüyor mu?

- **Koşu** (`u3.py`): `aodv_uygunluk.py::_u3_is`in kendisi (küçük test dünyası, `statik-yok`, tohum 1000, 60 s ve 120 s). DESPARETE 6 yere toplama deseninde koşar. Oran, 120 s'lik koşunun kontrol çerçevesi sayısının 60 s'liğinkine bölümüdür.
- **Karar kuralı (yalnız DESPARETE 6):** oran ≤ 2,00 ise geçti. Bu, ikinci dakikanın yükünün açılışı da içeren ilk dakikanınkini aşmaması demektir.
  - Oran > 2,00 ise yük süreyle büyüyor demektir. Selamı öne çeken olayların dökümü çıkarılır (yeni komşu, maliyetin %15'lik değişimi, geri çekme, istek yanıtı). Sebep açıklanmadan protokol donmaz.
- **Rakipler** (OLSRv2, Babel, AODV-k) aynı koşuda ölçülür. Bunlar `v2/06` §9'daki "U2–U4 yeni rakiplerle" maddesinin U3 parçasıdır. Hükümleri `v2/06` §4.3'ün nitel beklentisiyle ("yük periyodik") Faz 6'da U2 ve U4'le birlikte verilir; bu kuyrukta karar girdisi değildir.

## 3 · G1-P — ölçüt K-196, K-249'un sıfır gözlem kuralıyla

Referans dünya `statik-yok`, yere toplama, AODV · OLSRv2 · Babel · DESPARETE 6 × 1000 · 1001, tam pencere:
- M4 yanlış tespit ≤ 1/8 koşu;
- M3 (toparlanma süresi ≠ 0) ≤ 1/8 koşu;
- M1 kol ortalaması 2 SE dışında ≤ 1/4 protokol.

Simülatör ve rakipler değişmediği için rakiplerin altı satırı K-249'un koşusuyla (`../m4_sifir_gozlem_2026-10-17/G1p.txt`) birebir olmalı. Değilse sebep aranır. O koşuda üç madde de sınırdaydı: M4 1/8 (OLSRv2 1001), M3 1/8 (Babel 1000), M1 1/4 (Babel). Yani DESPARETE 6'nın tek bir yanlış tespiti, sıfırdan farklı bir toparlanma süresi ya da 2 SE dışındaki M1'i kapıyı kaldırır.

## 4 · U1, yere toplama — eşikler değişmez (statik 0,90 · hareketli 0,60, K-136; R 0,0126)

Dört karıştırıcısız kol (`statik-yok`, `bagimsiz-yok`, `gorev-yok`, `formasyon-yok`) × 1000–1002, tam pencere; kâhin aynı koşumda. Eşler arası desen koşulmaz: DESPARETE yalnız yere toplama trafiği için tasarlandı ve U1'i bu desende verilir (aletin belgesi, `TRAFIK_DESENI`).

1. **U1-U** (rota kurulumu, çok atlamalı teslim, korunum, kâhin aşılmıyor) dört kolda ✓ olmalı. U1-U kalırsa protokol donmaz, kusur aranır.
2. **Kâhin aşımı** (`v2/04` §5, K-192, K-238, K-248):
   - aşım R'den küçükse kayıt yeter;
   - büyükse hücrede üç kâhinin zarfına bakılır: `aodv_sadakat_2026-09-30/aomdv_zarf_hucre.py yere_toplama <kol> <tohum> <DESPARETE 6 PDR> <ETX PDR>` (`ZARF_KOK=<kopya>`);
   - DESPARETE 6 kopya göndermez (`desparete6_iletim.py`: "kopyalı mı (hayır)"), bu yüzden K-238'in kopya kuralı uygulanmaz;
   - zarfı da aşan hücrede K-248'in hata araması aynı maddelerle yapılır: hücrenin koşusu kayıtla birebir yinelenir; korunum geçerli ve doğan paket sayısı kâhininkiyle aynıdır; paket defteri çift teslimi reddeder; mimari denetimi ihlalsizdir; kâhinin fazla kaybı sebebine göre ölçülür (kayıp anatomisi, kâhin ↔ DESPARETE 6).
   - Arama temizse hücre "kâhin bu hücrede üst sınır değil" beyanıyla `KAHIN_ASIMI_ACIKLANMIS["desparete6"]`a ve `KAYITLI_ORAN`a girer. Temiz değilse kusur aranır, protokol donmaz.
3. **U1-B:** eşik altı her hücre için koşullu adım: `kayip_anatomisi.py --dunya referans_2026 --sinif yok --kol <kol> --protokoller desparete6 --tohumlar <t>`. Açıklama yalnız dört şartın hepsi sağlanırsa geçerlidir:
   - korunum ve mutabakat tamam; çelişki ve atfsız düşüş yok;
   - döngü/TTL düşüşü 0 (B4'ün uygulanabilirlik koşulu döngüye izin vermez);
   - geçersiz paket 0;
   - en büyük düşüş sebebi protokolün mekanizmasıyla uyumlu (hedef yok, rota geçersiz, iletim başarısızlığı, bekletmenin süresinin dolması).
   Açıklanan hücre `ACIKLANMIS_DUSUK_REFERANS`a ve `KAYITLI_ORAN`a `desparete6` etiketiyle girer. Şartlardan biri tutmazsa kusur aranır, protokol donmaz.
4. Kayıtlar girince hüküm `aodv_uygunluk.py --dunya referans_2026 --protokol desparete6 hukum` ile verilir (aynı değerlendirme kodu, koşu yinelenmez).

## 5 · G1ç — ölçüt değişmez (`v2/08` §08)

Birincil hücrenin hareketliliğinde karıştırıcısız kol (`formasyon-yok`), hayalet çizelgeyle; AODV · OLSRv2 · Babel · DESPARETE 6 × 1003 · 1004:
- M4 yanlış tespit ≤ 1/8 koşu;
- M1 kol ortalaması 2 SE dışında ≤ 1/4 protokol;
- D iki tohumda da 2 SE dışında kalan protokol yok.

Rakiplerin satırları K-244 kuyruğunun G1ç'siyle (`../rakipler_k244_2026-10-14/G1c.txt`) birebir olmalı. O koşuda M1 2 SE dışında 1/4'tü (Babel). DESPARETE 6'nın M1'i de dışarıda kalırsa kapı kalır.

## 6 · G2ç + G4ç — ölçüt değişmez

Birincil hücre, kâhin ve dört protokol × 1003 · 1004:
- **G2ç:** kâhinin M1'i etkili ve D'si boş kolunkine göre 2 SE içinde. Kâhin değişmedi; satırları K-244'ün G2ç'siyle birebir olmalı.
- **G4ç:** her protokolde gecikmenin p99'u açık dönemden (15 s) kısa.

## Kalan kapı, kusur ve karar

- Bir evre kapısı DESPARETE 6 yüzünden kalırsa sebep ayrı, önceden yazılı bir teşhisle ölçülür ve karar bana getirilir. Seçenekler K-239'un kayıtlı muafiyeti (evre metrikleri o protokolde "yorumlanamaz") ya da kuralın yeniden düşünülmesidir. Protokolün ayarı değişmez (K-254).
- Bir kusur bulunursa (U1-U, hata araması ya da U3'ün dökümü), düzeltme yalnız kusur düzeltmesidir: davranış ayarı değişmez. Düzeltme `v2/06` §10'a "sonuçtan sonra" diye yazılır. Düzeltilmiş sürümle birincil ve ikiz hücre 8 tohumla yeniden ölçülür, çünkü büyük ölçümün sonucu düzeltilmemiş sürüme aittir. Ardından bu kuyruk yinelenir.

## Donma (yeni K kaydı)

Şartlar:
- regresyon temiz;
- U3 geçti;
- U1-U ✓ ve U1-B temiz (eşik altı hücreler açıklanmış);
- G1-P, G1ç, G2ç ve G4ç geçti ya da kalan kapı için kararım yazıldı.

Şartlar tamamsa:
- `tests2/test_donma.py`'nin tablosuna `protokoller/desparete6*.py`'nin dokuz dosyası, ölçülen kopyanın özetleriyle eklenir; ardından tam takım ve mimari denetimi koşulur.
- `v2/18` ve `v2/bilesen/` donmuş olarak işaretlenir; `v2/06` §6 ve §9 ile `v2/12` güncellenir.

## Öngörüler (ölçüt değil)

- **Regresyon:** 87 vaka birebir; fark yalnız kimlikte ve `koken_kovalari.TURETILMIS`'te (+16). Yeni iki vaka geçerli.
- **U3:**
  - DESPARETE 6'nın oranı 1,7–1,95 arasında olur. Selam aralığı açılışta 0,5 s'dir, sakin ağda 2 s'ye çıkar (B6, Trickle); açılıştaki fazla selam ilk dakikanın sayısını büyütür.
  - Rakiplerde oran 2'ye yakın olur (OLSRv2 2,0–2,15 · Babel 1,9–2,2 · AODV-k 2,0–2,1), çünkü üçü de sabit aralıkla selam gönderir.
- **G1-P:**
  - DESPARETE 6'da M4 tespiti ve M3 ≠ 0 beklenmez.
  - En belirsiz madde M1'dir: eski sürümde +0,0175, 2 SE 0,0189'du.
  - Rakipler üç maddede de sınırda olduğu için kapının kalma olasılığı küçük değildir (~%30).
- **U1:**
  - Statik kolda oran ≥ 0,95; hareketli kollarda 0,75–1,0; eşik altı hücre beklenmez.
  - Formasyon kolunda kâhin aşımı büyük olasılıkla R'yi geçer. Büyük ölçümün ikizinde oran 1,032'ydi (0,946 ↔ 0,917).
  - Kâhinin fazla kaybı iletim başarısızlığındadır: aynı ikizde tohum 1003'te kâhin %10,3, DESPARETE 6 %6,4. Kâhin yolu kanal modelinden seçer, trafiğin yükünü ve çarpışmaları görmez (K-248'in deseni).
  - Zarfın içinde mi dışında mı kalacağı belirsizdir.
- **G1ç:** karıştırıcısız kolda katman çalışmadığı için DESPARETE 6'nın M1'i ve D'si 2 SE içinde kalır, M4 tespiti olmaz.
- **G4ç:** DESPARETE 6'nın p99'u ~1 s (büyük ölçümün birincil hücresinde 0,992 s), 15 s'nin çok altında.
- **Süre:** 9–10 sa.

## Duman notu (30 Kasım, beklentinin commit'inden sonra, kuyruktan önce)

Öngörüler ve karar kuralı commit'li (`120ce15`); bu not onlara dokunmaz. Duman ana depodan koşuldu ve kayıt dosyası yazmadı. Saatleri `duman_zaman.txt`de.

- **Regresyonun yeni iki vakası** (`duman_regresyon.py` → `duman_regresyon.txt`): ikisi de tek başına koştu ve geçerli (korunum ve mutabakat tamam).
  - PDR'leri 0,728 (birincil hücre, 363 s) ve 0,070 (düğüm kaybı, 157 s).
  - Babel'in eş vakaları `k249`'da 0,584 ve 0,088. Kısa pencere; karşılaştırma değil, yalnız aletin yolu.
- **U1'in duman kipi** (`duman_u1.txt`; `statik-yok`, 1000, kısa pencere: ısınma 10 s, koşu 50 s):
  - Alet DESPARETE 6'yı ve kâhini yere toplama deseninde koştu; U1-U geçti.
  - Kısa pencerenin oranı 0,868'dir: DESPARETE 6 0,857, kâhin 0,988 (tüm koşu PDR'si). Alet bu oranın kapının oranı olmadığını basıyor.
- **Kısa pencerenin kayıp dökümü** (`duman_anatomi.txt`, `kayip_anatomisi.py --kisa`; karar girdisi değil):
  - DESPARETE 6'nın kaybı iki yerde. Birincisi iletim başarısızlığı: %10,8; 173 paketin 84'ü 37 → geçit bağında (24 km). Bu bağı kâhin de kullanıyor ve orada 8 paket kaybediyor. İkincisi "hedef yok": %3,4; 54 paketin hepsi ilk 10 saniyede.
  - Karar verilen bağların %15'i tek denemede kötü bantta; kâhinde bu pay %1.
  - Bu tablo, bağ ölçüsünün henüz oturmadığı açılış dönemiyle uyumlu. Bağ ölçüsünün örnekleri sakin ağda ~35 s'de doluyor (`v2/18` §2.6), kısa pencerenin ısınması ise 10 s.
  - Tam pencerede (350 s) açılışın payı küçüktür; U1'in öngörüsü ve karar kuralı değişmedi. Statik kol tam pencerede eşik altında kalırsa §4 madde 3'ün anatomi adımı uygulanır.
- **Öteki adımlar** (G1-P, G1ç, G2ç + G4ç) U1'le aynı protokol fabrikasını (`aodv_uygunluk.py::_fabrika`) kullandığı için ayrıca denenmedi. U3 kuyruğun ilk dakikalarında koşar.
