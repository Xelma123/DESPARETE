# 06 · ÖN-KAYIT TASLAĞI

> **Durum:** taslak — mühürlenmedi; mühür Faz 6'da (tarihi mühürde yazılır, `12`). Bağlayıcı hükümler (§0.2, §0.4.1–0.4.2, §4.4, §7) değişmez; sonuçtan sonra değişen her ölçüt ve mühürden sonraki her değişiklik §10'a tarihiyle yazılır. Güncel: 11 Aralık 2026 (§8, §9, §10: pencere sorusu düzeltilmiş kodla ölçüldü, BAĞIMSIZ; düzeltmenin etkisi DUYARSIZ; SINANMAMIŞ 0; K-274'ün ölçüm eki); 10 Aralık 2026 (§0.4.7 madde 5, §10: geçersiz koşunun dışlanması karşılaştırma başına, K-276'nın eki; §9, §10: mühürün zaman kanıtı GitHub geçmişi, harici zaman damgası yok; yeniden üretilebilirlik paketi sade hâliyle, K-278; §8, §9, §10: PSR'nin kapısı mevcut testler ve ölçüm aracının denetimiyle kapandı, K-277; §0.4.7, §10: ön-kaydın ayrıntı vermediği dört yer yazıldı — kapının "anlamlı düşer"i, dayanıklılık hücresinin testi, ulaşılan güç, gecikmenin kesişim oranı, K-276; §1, §10: kâhin ana deneyde yalnız birincil hücrede, betimleyici, K-275; §9, §10: geri çekilme sayımı kusuru düzeltildi; düzeltmenin etkisi ve pencere sorusu düzeltilmiş kodla, K-263'ün okuma kuralıyla ölçülecek, K-274; §9: pencere üçlüsünün uzun pencere ölçümü geçersiz — uzun koşular ~512. saniyede bir simülatör kusuruyla durdu; kusurun ele alınışı açık madde, K-263'ün eki; §9: mühürün zaman kanıtı ve yeniden üretilebilirlik paketi maddesi eklendi, K-242'nin DD-15 ve DD-16'sı; §9: §8 koşul 2'nin PSR kapısı maddesi eklendi; §9, §10: RSSI ve dikey konum hatası DUYARSIZ'a döndü, SINANMAMIŞ'ta yalnız pencere üçlüsü kaldı, K-273; §3, §10: temas kaybının tanımı ve eşiği, K-272; §9, §10: evre ölçülerinin sabitleri kalır, K-271); 9 Aralık 2026 (§1, §5.1, §7, §9, §10: dördüncü hipotezin testi ve durdurma kuralı, K-270; §3, §9, §10: kontrol yükünün ana ölçüsü protokolün kendi yükü, onaylar ayrı, K-269; §7, §9, §10: güven aralığının yöntemi yazıldı, eşli farkların yüzdelik bootstrap'ı, K-268; §1, §5.3, §6, §9, §10: Aile 3 yalnız mekanizma kapısının kolu, tek test, K-267; §0.4.4, §9, §10: tasarım hedefi 0,05 ve 40 tohum referans dünyada yeniden değerlendirildi, kaldı, K-266; §9, §10: saat sapması kapsam ilanıyla dünya tanımına, K-265; §9: köken defterinin koşullu üç kaydı ölçüldü, saat sapması DESPARETE 6'da DUYARLI, K-263; §0.4.6, §9, §10: "üstün"ün sayısal koşulu δ, dört hüküm tek tabloda, 0,05 tasarım hedefi betimleyici, K-264; §4.3, §9, §10: U2–U4 rakiplerde geçti, K-263'ün eki; §9: δ ölçüldü, 0,0326; DUYARSIZ'lar kalır; köken defterinin koşullu üç kaydı açık madde; K-263: kalan ölçümler ve beyanlar); 8 Aralık 2026 (§9, §10: ana deneyin penceresinde çözünürlük δ, K-262; §0.4.5, §9, §10: fark-içinde-farkın eşiği δ_DiD = √2 · δ, δ ölçümü yalnız birincil hücrede, K-261; §2, §10: keşifsel eksenler daraldı, K-260; sönümlemenin duyarlılığı da 1200–1207'yle); 2 Aralık 2026 (§2: iki kapsam duyarlılığının tohumları 1200–1207, K-259; Aile 1 daraldı, K-258: dördüncü hipotez yalnız H1.1, ek hücre yok — §5.1, §9, §10; KR-2 kapandı, K-257: birincil metrik yalnız telemetri, bütün trafik ön-kayıtlı ikincil, komutlar betimleyici — §3, §9, §10; §9'a iki açık madde: güven aralığının yöntemi ve kontrol yükünün ana ölçüsü); 1 Aralık 2026 (§9'a iki açık madde: "üstün"ün sayısal koşulunun tek yerde yazılması ve Aile 1'in hücreleri; hükümler değişmedi); 30 Kasım (§2: geliştirme tohumlarının sayısının gerekçesi yazıldı, değer değişmedi; 29 Kasım: §6: ölçülecek sürüm yeni tasarım; 26 Kasım: §10'a 25 Kasım'ın kanal kilidi kuralı satırı; §0.4.5'e yeni tasarımın bayrak grubu notu; önceki büyük güncelleme 14 Ekim: üçüncü rakip Babel, gecikme tavanlı ikincil metrik, G1ç/G2ç kaydı, K-242). Önceki sürümler `arsiv/06-ON-KAYIT-*.md`.

---

## 0 · Temel kavramlar

**0.1 · Faz ≠ aile.** Faz bir iş dönemidir (`12`; değişebilir). Aile bir çoklu karşılaştırma düzeltme birimidir: Holm–Bonferroni aile **içinde**; mühürden sonra değişmez.

**0.2 · Mühür neyi korur** — hipotez, eşik ve analiz planı sonuç görülmeden yazılır:
1. **Ana deney tohumlarıyla (2000–2039) mühürden önce hiçbir protokol koşulmaz** (yalnız bölünme denetimi için kanal grafikleri kuruldu, K-132).
2. **Eşikler rakiplerin gürültüsünden türer:** türetme formülü özgün protokolün ilk koşusundan önce yazılır; değeri taban protokollerin geliştirme tohumlarından hesaplanır.
3. **Parametreler mühürde sabitlenir:** rakipler RFC varsayılanında; özgün protokol mühür anındaki değerlerinde; hiçbir kol senaryoya göre ayarlanmaz.

**0.3 · Sıra:** taban protokoller yazılır, uygunluk testlerini geçer ve donar → eşiklerin türetme formülü, güç yöntemi ve aday birincil hücre özgün protokolün ilk koşusundan ÖNCE yazılır (yapıldı, §0.4) → özgün protokol geliştirme tohumlarında geliştirilir (Faz 5) → δ gürültüsü ölçülür → **MÜHÜR** (hipotezler · eşik değerleri · parametreler · tohum sayısı · birincil hücre) → ana deney. Formül önceden yazılı ve değeri rakiplerden geldiği için güvenli; birincil hücre mühürde değişirse gerekçesiyle kaydedilir ve hipotez keşifsel etiketlenir.

### 0.4 · Adım 3 — özgün protokolün ilk koşusundan ÖNCE yazıldı (23 Eylül 2026, K-153) — BAĞLAYICI

Yalnız Aile 2 (üstünlük) ve Aile 3 (mekanizma) için; Aile 1 yalnız taban protokolleri kapsar.

**0.4.1 · Birincil testler.** Rakip başına bir: **H2.a** DESPARETE ↔ AODV · **H2.b** ↔ OLSRv2 · **H2.c** ↔ Babel (K-242; K-229'da JarmRout; ilk yazımda OLSR · AOMDV) — `m` = rakip sayısı (3), Holm aile içinde. Üç rakip eşit rolde (KR-3, K-247). Her biri birincil hücrede, birincil metrikte, 40 ana deney tohumunda eşleştirilmiş, çift yönlü Wilcoxon. Gecikme ve kontrol yükü betimleyici (güven aralığıyla).

**0.4.2 · Eşiğin türetme formülü — serbest sabit yok.** Birincil hücrede, yalnız taban protokollerle, geliştirme tohumlarında (`G` = 1100–1119; ana deneyle kesişmez):

    d_XY(s) = M_X(s) − M_Y(s)          X, Y ∈ taban protokoller (AODV, OLSRv2, Babel), s ∈ G
    SD_ref  = max over X ≠ Y of SD(d_XY)
    δ       = 2 · SD_ref / √n          n = ana deney tohum sayısı (40)

`M` birincil metrik. δ, projenin çözünürlük tanımının (`R = 2 · SD / √n`) gerçek rakiplerle eşleştirilmiş hâli; en gürültülü çift alınır. Özgün protokolün hiçbir koşusu δ'ya girmez.

| H2.x'in hükmü | koşul |
|---|---|
| **üstün** | Holm'dan sonra p < α = 0,05 **ve** eşleştirilmiş ortalama fark ≥ δ, DESPARETE lehine **ve** mekanizma kapısı geçer (Aile 3; kapı mühürde, ablasyon bayraklarıyla) |
| **aşağı** | aynı iki sayısal koşul ters yönde — negatif sonuç olarak raporlanır |
| **ayırt edilemedi** | geri kalan her durum; dışlanan etki (%95 GA uçları) ve ulaşılan güç yazılır |

δ koşulu Wilcoxon'un anlamlılığından ayrıdır (sıra testi çarpık dağılımda küçük ortalama farkı da anlamlı bulabilir).

**0.4.3 · Güç yöntemi** (Faz 6'da): (1) gürültü dağılımı = §0.4.2'nin `d_XY(s)` farkları, her çift kendi ortalamasından arındırılmış; DESPARETE'nin geliştirme farkları varsa YALNIZ yayılımları havuza girer, ortalama farkı hiçbir yerde kullanılmaz · (2) her Δ için `B = 2 000` örneklem: gürültüden yerine koyarak `n` fark, Δ eklenir, çift yönlü Wilcoxon, ret `p < α / m` (muhafazakâr); güç = ret oranı · (3) çıktı `MDE₈₀` ve δ'daki güç · (4) **tohum kuralı:** `MDE₈₀ > Δ_hedef` ise mühürden ÖNCE `n' = ⌈n · (MDE₈₀ / Δ_hedef)²⌉`, sonra yeniden · (5) tümü sıfır farklar için NaN tuzağı denetlenir. *Ön tahmin — eski dünyada* (normal gürültüyle, `n = 40`, `α/m = 0,05/3`): güç δ'da 0,31, 1,7·δ'da 0,81 → `MDE₈₀ ≈ 1,7 · δ`; eşleştirilmiş çözünürlükle (~0,023) `MDE₈₀ ≈ 0,039 < Δ_hedef`. Referans dünyada Faz 6'da yeniden. Üretici: `python arsiv/teshis/guc_on_tahmin_2026-09-23/guc.py`.

**0.4.4 · Aday birincil hücre** (kararlar 23 ve 26 Eylül, gerekçesi 28 Eylül — K-153, K-186, K-192): **`formasyon · yere_toplama · derin_sizma · sürekli`, karıştırıcı 10 W toplam ortalama · birincil metrik `PDR_açık` (§3; K-222) · `Δ_hedef = 0,05`.** Pencere PDR'si betimleyici kalır: ölçüm penceresinin yalnız %33'ünde karıştırıcı açık ve DESPARETE v0.4.1'in üstünlüğü karıştırıcısız kollarda da var (denetim D-01). Araç yalnız sessizken taşınır; ölçüm penceresinde ~1,3 km → fiilen merkezde, 15 s açık · 15 s sessiz, açıkken 20 W. Sınanan: periyodik açılıp kapanmaya zamansal uyum ve kısmi karıştırmada dolaşma. İlk aday (23 Eylül, eski dünya) `hava_eslik`ti; referans dünyada kaynaklı gücünde (1–5 W) sürüyü her geometride böldüğü için bırakıldı, keşifsel eksen. Δ_hedef eski dünyanın taban protokol farklarından seçildi; Faz 6'da referans dünyanın δ ve gücüyle birlikte yeniden değerlendirilir. **Yeniden değerlendirildi (9 Aralık, K-266):** referans dünyada δ 0,0326, MDE₈₀ 0,0365 (yalnız taban çiftleriyle 0,0425), 0,05'te güç 0,95; taban aileleri arasındaki en küçük fark 0,110 (OLSRv2 − AODV, 1100–1119). Δ_hedef = 0,05 ve n = 40 kalır.

**0.4.5 · Karıştırmaya özgü kazanç ve mekanizma kapısı** (9 Ekim 2026, K-222 — DESPARETE'nin ilk koşularından SONRA yazıldı; yönü DESPARETE aleyhine tutucu, §10):
- **İkincil test — fark-içinde-fark.** Her H2.x çifti için aynı 40 tohumda karıştırıcısız ikiz hücre (`formasyon-yok`, aynı desen) koşulur; "açık" orada aynı çizelgenin hayalet dönemleridir. `DiD(s) = [PDR_açık(D) − PDR_açık(R)]_birincil − [PDR_açık(D) − PDR_açık(R)]_ikiz`; eşleştirilmiş çift yönlü Wilcoxon (DiD ↔ 0), Holm üç rakiplik ailede (`analiz/hucre.py::fark_icinde_fark_tablosu`). Eşiği δ_DiD = √2 · δ (K-261, 8 Aralık; mühürden ve ana deneyden önce; önceki metin "mühürde §0.4.2'nin formülüyle ikiz hücrenin gürültüsünden" idi, §10).
- **Mekanizma kapısı (Aile 3, H2.x "üstün" için şart).** Karıştırmaya özgü mekanizmalar (K-228'in adlarıyla Faz 5.1 karıştırma kanıtı · 5.3 postür · 5.4 PROTECT; yeni tasarımda karıştırmaya karşı mekanizmalar tek bayrak grubundadır, `karistirma_katmani`, `bilesen/00-DIZIN.md`; adlar mühürden önce kesinleşir) birlikte kapatılınca birincil hücrede `PDR_açık` tam DESPARETE'ye göre anlamlı düşmeli (eşleştirilmiş Wilcoxon, aynı 40 tohum). Geçmezse hüküm "fark var, karıştırmaya özgü mekanizmaya bağlanamadı".
- **Kapıya giriş (K-247, Faz 5'in mekanizmalarından önce).** Karıştırmaya karşı tasarlanan mekanizma kapıya girer, her zaman açık olsa bile. Amacı mekanizmanın tasarımında ve kendi A/B beklentisinde, ölçmeden önce yazılır ve sonradan değişmez. Genel iyileştirme için tasarlananlar (ör. `hedefli_canlilik`) girmez.
- **Genel katkı beyanı (K-247).** Kapıdaki her mekanizmanın geliştirme ablasyonu birincil hücrede ve karıştırıcısız ikizde koşulur (Faz 5'in hücreleri, 1003–1010). İkizdeki etkisi o mekanizmanın genel katkısı olarak, geliştirme tohumlarında ölçüldüğü belirtilerek raporlanır. Kapı kolu ana deneyde ikizde koşulmaz.
- **İddia dili.** H2.x "üstün" → *karıştırma altında daha yüksek teslim*. *Karıştırmaya özgü kazanç / karıştırmayı çözer* ancak H2.x üstün **ve** DiD anlamlı pozitif **ve** mekanizma kapısı geçerse söylenir.
- **Dayanıklılık hücresi** (denetim D-08): birincil hücrenin aynısı, çizelge 10 s açık · 20 s sessiz (ortalama güç korunur); `PDR_açık` ön-kayıtlı ikincil test. DESPARETE'nin zaman sabitleri tek bir 15/15 çizelgesine ayarlanmış olmasın diye; Faz 5'in geliştirme setinde de bulunur.

**0.4.6 · Hüküm tablosu tek yerde** (9 Aralık 2026, K-264 — mühürden ve ana deneyden önce; §0.4.2'nin tablosu ile §0.4.5'in kapı hükmünü birleştirir, ölçüt değişmez):

| H2.x'in hükmü | koşul |
|---|---|
| **üstün** | Holm'dan sonra p < α = 0,05 **ve** eşleştirilmiş ortalama fark ≥ δ, DESPARETE lehine **ve** mekanizma kapısı geçer |
| **fark var, karıştırmaya özgü mekanizmaya bağlanamadı** | aynı iki sayısal koşul DESPARETE lehine; mekanizma kapısı geçmez (§0.4.5) |
| **aşağı** | aynı iki sayısal koşul ters yönde (kapı sorulmaz) — negatif sonuç olarak raporlanır |
| **ayırt edilemedi** | geri kalan her durum; dışlanan etki (%95 GA uçları) ve ulaşılan güç yazılır |

Eşik δ'dır (§0.4.2; ölçülen değeri 0,0326, §9). Tasarım hedefi Δ_hedef = 0,05 hükme girmez: tohum sayısının yeterliliği ona göre denetlenir (§0.4.3); ana deneyde ortalama farkın yanında betimleyici yazılır (farkın 0,05'e göre yeri ve %95 GA; ayrı test yok, hükmü değiştirmez). `18` §1.1'in aktarımındaki "≥ Δ_hedef" bu tabloya girmez. Gerçekleme `analiz/istatistik.py::hukum`; iki kuralın işleyiş hesabı `arsiv/teshis/faz6_ustun_kosulu_2026-12-09/`.

**0.4.7 · Ön-kaydın ayrıntı vermediği dört yer** (10 Aralık 2026, K-276 — mühürden ve ana deneyden önce; ölçüt değişmez, hesaplanış biçimi yazıldı):
1. **Mekanizma kapısının "anlamlı düşer"i** (§0.4.5, §5.3): çift yönlü eşleştirilmiş Wilcoxon'da p < α = 0,05 **ve** ortalama fark (tam − katman kapalı) > 0. Büyüklük eşiği yoktur.
2. **Dayanıklılık hücresinin ikincil testi** (§0.4.5): H2.x'in hesabı aynen: eşleştirilmiş çift yönlü Wilcoxon, üç rakiplik ailede Holm, sayısal koşul δ; mekanizma kapısı sorulmaz.
3. **Ulaşılan güç** (§0.4.2'nin "ayırt edilemedi" satırı): §0.4.3'ün yöntemi (B = 2 000, ret p < α/m); gürültü, karşılaştırmanın kendi eşli farklarının ortalamadan arındırılmışı; güç δ'da ve 0,05'te (fark-içinde-farkta ve H1.1'de δ_DiD'de). Gözlenen farkta güç hesaplanmaz.
4. **Gecikmenin kesişim oranı** (§3): tohum başına iki kolun da teslim ettiği paketler / iki kolun teslimlerinin birleşimi.
5. **Geçersiz koşunun dışlanması** (§7'nin "tohum eşleriyle birlikte dışlanır"ı; ek, 10 Aralık): karşılaştırma başınadır. Geçersiz ya da hatalı bir koşunun tohumu yalnız o koşunun girdiği karşılaştırmalardan düşer; her karşılaştırmanın n'si ve düşen tohumlar raporda yazılır.

Gerçekleme `analiz/ana_deney.py` ve `analiz/hucre.py::mekanizma_kapisi`.

## 1 · Aileler

| aile | soru | birincil test |
|---|---|---|
| **1 · karakterizasyon** | taban protokoller karıştırma altında nasıl bozuluyor | §5.1: H1.1, iki karşılaştırma, Holm m = 2 (K-270) |
| **2 · üstünlük** | özgün protokol rakiplere göre ne yapıyor | §0.4 |
| **3 · mekanizma** | kazanç hangi mekanizmadan geliyor | §5.3: mekanizma kapısı, tek test (K-267) |

Her hipotezin tek birincil testi (hücresi) vardır; diğer hücreler betimleyici, güven aralıklarıyla tam raporlanır. Liste kısa tutulur (her yeni hipotez diğerlerinin eşiğini yükseltir). Hipotez sonuç görüldükten sonra aileler arasında taşınamaz.

**Kâhin** (ETX kâhini, `kalibrasyon/kahin.py::EnGuvenilirKahin`) ana deneyde yalnız birincil hücrede, 40 tohumla, betimleyici referans olarak koşulur; hiçbir hipotez testine girmez (K-275, 10 Aralık).

## 2 · Tohumlar

| küme | tohumlar | ne için |
|---|---|---|
| kalibrasyon ve geliştirme | 2000–2039 dışındaki her tohum (U1: 1000–1002; DESPARETE geliştirme: 1003–1010; δ'nın gürültüsü: 1100–1119; iki kapsam duyarlılığı ve sönümlemenin duyarlılığı: 1200–1207, K-259, K-260) | kalibrasyon · uygunluk · gürültü · özgün protokol geliştirme |
| **ana deney** | **2000–2039** — 40 tohum (10 Eylül) | rapora giren sonuçlar |

1000–1029 eski simülatörde ana deney için görüldüğünden ana deney tohumu olamaz.

**Geliştirme tohumlarının sayısı (8; 30 Kasım'da yazıldı, değer değişmedi):** makinede 8 paralel işçi var; bir adımın 8 tohumu tek dalgada koşar (~1–2 sa). Dört tohum yetmedi: ilk teşhisin dört tohumluk bir bulgusu sekiz tohumda doğrulanmadı (teşhis (c), `arsiv/teshis/faz5_2_rakip_cizgisi_2026-11-15/sonuc.md` §3). Birincil hücrede taban protokol çiftlerinin eşli farkının tohumlar arası sapması 0,052–0,078; 8 tohumda ortalamanın standart hatası 0,018–0,028 (40 tohumda 0,008–0,012). Geliştirme kararları elemedir; hüküm ana deneyin 40 tohumunda, §0.4'ün testleriyle verilir.

## 3 · Metrikler

**Sunum üçlüdür:** teslim · gecikme · kontrol yükü; tek metrikle sıralama yapılmaz.

| metrik | tanım |
|---|---|
| PDR | ölçüm penceresinde doğan paketlerin teslim oranı (doğum kohortu). U1 tüm koşu PDR'sini kullanır (25 Eylül) |
| **PDR_açık** | **birincil metrik** (K-222; KR-2, K-257): karıştırıcının açık dönemlerinde doğan **telemetri** paketlerinin (İHA'lardan geçide) teslim oranı, ölçüm penceresinde. İki gerçekleme: satırın sınıf başına dönem oranı ve `analiz/satir.py::donem_pdr(…, sinif="telemetri")` ham listeden (ölçüm aracının değişikliği `arsiv/teshis/faz6_kr2_yon_2026-12-02/`). Karıştırıcısız ikizde aynı çizelgenin hayalet dönemleriyle |
| PDR_açık, bütün trafik | **ikincil** (K-257): aynı oran telemetri ve komutlar birlikte (evre sözlüğünün `pdr_acik`ı; K-257'ye kadarki birincil tanım). Komutların açık dönem teslim oranı ayrıca betimleyici |
| PDR_açık, gecikme tavanlı | **ikincil** (K-242, denetim DD-03): birincilin oranı (telemetri, K-257), yalnız tavan içinde teslim edilenler sayılır. Birincil metrik teslimde süre sınırı tanımıyor ve bekletme protokole göre değişiyor (AODV ve DESPARETE bekletir, OLSRv2 ve Babel bekletmez). Ana tavan **5 s**, duyarlılık **3,5 s · 10 s** (K-246; otopilot ve yer istasyonu bağ kopması zaman aşımları, `04` §7) |
| PSR | bağ düzeyi: hedef alıcının CRC'den geçirdiği veri iletimi / veri iletim denemesi (bu çalışmanın tanımı; K-115) |
| temas kaybı | betimleyici (K-230, K-272): her İHA'nın telemetrisinin geçide varış anları (doğum + gecikme) ölçüm penceresinde; boşluk (pencerenin iki ucu dâhil) T'yi aşarsa kayıp `boşluk − T`. İHA başına temas kaybı süresi · en az bir olay yaşayan İHA sayısı · olay sayısı. T ana 5 s, duyarlılık 3,5 s ve 10 s (K-246'nın kaynakları; `analiz/satir.py::temas_kaybi`) |
| gecikme | **ortak alt küme** üzerinden; p50 · p95 · p99; kesişim oranı her zaman raporlanır (hayatta kalan yanlılığı) |
| kontrol yükü | **ana ölçü (K-269):** ölçüm penceresinde protokolün kendi kontrol iletilerinin ve veri paketlerindeki protokol başlığının kanal süresi / bütün gönderimlerin kanal süresi, MAC onayları hariç; onayların payı ve toplam (onaylar dâhil) yanında betimleyici (`analiz/satir.py::kontrol_paylari`). Sayaçlar: bayt ve kanal süresi; NRL (çerçeve · bayt · airtime) pencere ikiziyle. İkiz `[pencere başı, pencere SONU)` — sayaçlar pencerede donar (K-130; boşalmayı sayan eski tanım NRL'yi aileye göre farklı ~%10 şişiriyordu). `nrl_bayt/airtime` payı = kontrol + protokolün **veri başlığı** (K-151) |
| kopma | fiziksel · protokolün algıladığı · rota geçersizleşmesi; algılama duyarlılığı (fiziksel sayım çalkantıyı ölçer, karıştırmayı değil) |
| Δ · COR | kopmadan kurtarmaya süre · kurtarılan / açılan döngü |
| evre | şok derinliği · toparlanma tamlığı · toparlanma süresi · tespit gecikmesi (`08`) |

Analiz birimi tohumdur; havuzlanmış okuma yalnız betimleyici.

## 4 · Taban protokoller ve uygunluk

**4.1** AODV (RFC 3561; reaktif, tek yol, atlama sayısı) · OLSRv2 (RFC 7181; proaktif, bağ durumu, bağ metriği RFC 7779) · Babel (RFC 8966; proaktif uzaklık-vektörü, uygulanabilirlik koşulu, ETX; DESPARETE'nin döngüsüzlük çekirdeğiyle aynı aile: v0.4.1'de ve yeni tasarımın yolunda, B4; K-242). GPSR kapsam dışı (`01` §3).

**4.2 · Parametreler — kaynak varsayılanı.** Tek kaynak her protokolün beyan tablosudur (`protokoller/*_bicim.py`); özet:
- **AODV (RFC 3561):** HELLO_INTERVAL 1,0 s · ALLOWED_HELLO_LOSS 2 · ACTIVE_ROUTE_TIMEOUT 3,0 s · RREQ_RETRIES 2 · NODE_TRAVERSAL_TIME 40 ms · NET_DIAMETER 35.
- **OLSRv2 (RFC 7181 §5, RFC 6130):** HELLO_INTERVAL 2 s · H_HOLD_TIME 6 s · TC_INTERVAL 5 s · T_HOLD_TIME 15 s · titreşim HELLO_INTERVAL/4 · WILL_DEFAULT 7 · DAT (RFC 7779) varsayılanları.
- **Babel (RFC 8966):** Ek B'nin önerilen varsayılanları ve kablosuz bağlar için ETX (Ek A); değerler gerçeklemeyle `protokoller/babel_bicim.py`nin beyan tablosuna yazılır.

HELLO aralıkları eşitlenmez; kontrol yükü farkı raporlanır. Her protokol kendi HELLO'sunu kullanır.

**4.3 · Dört uygunluk testi**

| # | test | beklenen |
|---|---|---|
| U1 | karıştırıcısız, bağlı ağ | kâhin referansına oran (aşağıda) |
| U2 | tek bağ koptuğunda | AODV RERR + yeni keşif; OLSRv2 bağ tutma süresi (L_HOLD_TIME 6 s) dolunca günceller; Babel komşu kaybında geri çekme ve uygulanabilir başka rotaya geçiş |
| U3 | karıştırma ve hareket yok | OLSRv2 ve Babel yükü periyodik; AODV'nin yükü yalnız keşifte |
| U4 | olay izleri | RFC'nin mesaj sırası ve zamanlayıcıları |

**U1 ölçüsü** (K-136): `oran = PDR(protokol) / PDR(EnGuvenilirKahin)`, AYNI konfigürasyonda; **statik ≥ 0,90 · hareketli ≥ 0,60**. Oran biçimi "bağlı ağ" ön koşulunu nötrler. **Eşik ölçüm görüldükten SONRA seçildi** — U1 bir kabul kapısıdır, hipotez testi değil; eşik üç taban protokolü birden bağlar. Kapının yapı yarısı `tests2/` (kâhin aşılmıyor, defter kapanıyor), sayısal yarısı `kalibrasyon/aodv_uygunluk.py` (dört `-yok` kolu × 1000–1002, tam pencere; verdikt çıkış kodunda). Karıştırıcısız kâhin tavanı referans dünyada statikte 0,99–1,00, hareketlide 0,84–0,98 (yakınsamış kâhin, K-217; eski dünyada 0,996–1,000 · 0,84–0,92).

**U3'ün eski ölçümü** (K-144; eski dünyada, Faz 4'ün rakipleriyle): "AODV yükü yalnız keşifte" tutmadı; 60 → 120 s kontrol oranı AODV 2,070 · OLSR 2,130 · AOMDV 2,310 (`python -u kalibrasyon/aodv_uygunluk.py u3`). U2–U4 yeni rakiplerle mühürden önce koşulur (§9); 9 Aralık'ta geçti (K-263): U2 ve U4 birim testiyle (`tests2/test_u2_u4_rakipler.py`), U3 5.7'nin oranlarıyla (120 s / 60 s: OLSRv2 2,126 · Babel 1,850; okuması §10).

### 4.4 · Sadakat protokolü

1. RFC parametreleri önceden yazılır (§4.2). 2. Hiçbir parametre senaryoya göre değiştirilmez.
3. U1–U4 koşulur. **U1 iki parçadır** (K-137): **U1-U · uygunluk** — keşif tamamlanıyor · çok atlamalı teslim · korunum kapanıyor · kâhin aşılmıyor → kalırsa protokol KABUL EDİLMEZ. **U1-B · başarım** — oran eşiği → protokol reddedilmez ama eşik altı hücre **ölçümle açıklanmadan geçilemez** (kayıp yazılım kusurundan değil mekanizmadan). Açıklama "bilinen kusurlar düzeltildikten sonra hâlâ düşük" demektir; kusur yokluğunu kanıtlamaz (K-145). **Kâhin aşımı** (KR-1, K-192, 28 Eylül): aşım otomatik ret değil. Protokol ETX kâhinini çözünürlükten (R) fazla aşarsa üç kâhinin zarfına (üst referans) bakılır; zarfı da aşıyorsa yazılım hatası varsayılır ve aranır; aşmıyorsa "ETX kâhini bu hücrede üst sınır değil" diye beyan edilir (K-110). **Tasarım bedeli** (K-192): eşik altı hücre, mekanizması ölçülmüş ve kusur adayları (kuyruk/tampon düşüşü, bayat rota, kötü bağ seçimi) dışlanmışsa açıklanmış sayılır; mekanizmanın hücreleri doğru sıralaması aranır. **Sonuçtan sonra eklenen kurallar (§10):** kaynağına kural kural sadık bir protokolün eşik altı kalması, RFC kurallarından doğan geçici döngüler dâhil, protokolün kendi sınırıdır (K-207) · kopya gönderen protokolde kâhin aşımı, yalnız kopyayla teslim edilen paketler çıkarılınca oran ≤ 1 + R ise açıklanmıştır (K-238) · düşük hücreler, mekanizma çalışması ve her kolun en düşük hücresinde temsilci anatomiyle açıklanabilir (K-238) · zarfı da aşan hücre, ön-kayıtlı hata araması (sızıntı, sayım, korunum, kimlik) temiz çıkar ve kâhinin fazla kaybı ölçülürse "kâhin bu hücrede üst sınır değil" beyanıyla kayda girer (K-248). U1 eşiği referans dünyada da değişmez.
4. Modellenmeyen özellikler ve sapmalar beyan edilir — **tek kaynak** her protokolün biçim dosyasındaki tablo (`protokoller/aodv_bicim.py` · `olsrv2_bicim.py` · `babel_bicim.py`); özeti `04` §5. Kural: SHOULD uygulanır, MAY beyan edilir; gerekçesiz sapma düzeltilir (K-207, K-208).
5. Ana deneyde parametreler sabittir. Aynı disiplin özgün protokole uygulanır.

## 5 · Hipotezler — taslak

**5.1 · Aile 1** (K-258: tek hipotez H1.1; birincil hücre ve karıştırıcısız ikizi; test K-270):
- **H1.1 · Karşılaştırma protokolleri aynı karıştırmada farklı kayıp yaşar** (K-258'le daraldı; önceki adı "protokol ailesi bozunumu belirler" tek temsilciden sınıf yargısıydı) — AODV ile OLSRv2 ve Babel. Kayıp = ikizin hayalet açık dönemlerindeki `PDR_açık` − birincilin `PDR_açık`'ı (telemetri), tohum tohum. Test (K-270, 9 Aralık; mühürden ve ana deneyden önce): AODV ↔ OLSRv2 ve AODV ↔ Babel, kayıpların eşleştirilmiş çift yönlü Wilcoxon'u, Holm m = 2, α = 0,05; OLSRv2 ↔ Babel betimleyici. "Farklı kayıp" hükmü: Holm'dan sonra p < 0,05 **ve** kayıpların ortalama farkının büyüklüğü ≥ δ_DiD (0,0461; iki protokolün kaybının farkı yapı olarak fark-içinde-farktır, K-261). Etki büyüklüğü ve %95 GA yazılır (§7). Mekanizma betimleyicidir: kayıp anatomisi ve kontrol düzlemi davranışı gösterilir, hükmün şartı değildir (taslağın "desen yoksa sonuca bakılmaz" şartı deseni tanımlamıyordu). Yanlışlanma: Holm'dan sonra anlamlı değil ya da fark δ_DiD'den küçük. Sonuç bu üç protokole aittir, aile genellemesi kurulmaz.
- **H1.2 ve H1.3 hipotez değil** (K-258, 2 Aralık): H1.2 (çöküşün dirseği, güç taraması; 4–5 ek hücre) ve H1.3 (aynı ortalama güçte darbeli ↔ sürekli; bir ek hücre) ek hücre ister; alınmadı, gelecek çalışma (`12` §5). Önceki metinleri git geçmişinde ve `arsiv/06-ON-KAYIT-*.md`'de.
- Ölçülmüş tahminler: taramalı konak süresi (100 ms) en hızlı zamanlayıcıdan kısa · taramalının ortalama gücü 4,77 dB düşük ("taramalı zayıf" mekanizmaya yazılamaz) · aldatıcı ↔ sürekli farkı saf CSMA değil.
- Aday sorular: hareketli karıştırıcıda Δ protokol ailesine göre farklı mı (boşluk B) · karıştırıcı geçit çevresindeyken çok yollu protokolün yedekleri aynı anda mı kesiliyor.

**5.2 · Aile 2 — biçim.** H2.x: özgün protokol her rakiple ayrı ayrı birincil hücrede `PDR_açık` bakımından ön-kayıtlı eşiği geçen bir fark üretir. Yanlışlanma: %95 GA sıfırı içerir **ya da** fark ters yönde **ya da** mekanizma kapısı geçmez. Sayısal hüküm §0.4.2; karıştırmaya özgü kazanç iddiası ve iddia dili §0.4.5.

**5.3 · Aile 3 — mekanizma** (K-267, 9 Aralık; mühürden ve ana deneyden önce): tek test, mekanizma kapısı (§0.4.5). Kol: `karistirma_katmani` kapalı, genel mekanizmalar açık (`bilesen/00-DIZIN.md`); birincil hücre, 40 ana deney tohumu; ikizde koşulmaz (K-247). Test: tam DESPARETE ↔ katman kapalı, `PDR_açık` (telemetri), eşleştirilmiş çift yönlü Wilcoxon, α = 0,05; ailede tek test (m = 1). Kapı, katman kapalıyken teslim anlamlı düşerse geçer; etki büyüklüğü ve %95 GA yazılır; hüküm §0.4.6'nın tablosuyla. Katmanın üç alt bayrağı (`alici_bildirimi`, `gonderici_kaniti`, `haric_aralik`) ana deneyde koşulmaz; geliştirme ablasyonları (1003–1010; birincilde farklar 0,01'in altında, yönler karışık) betimleyici, "geliştirme tohumlarında ölçüldü" etiketiyle raporlanır. Önceki taslak (kol kendi ablasyonuna karşı; komşuların bildirdiği bilginin permütasyonu, m = 5 null) eski protokolündü.

## 6 · Özgün protokol — DESPARETE

Ölçülecek sürüm yeni tasarımdır (`18`, `bilesen/`; kodu `protokoller/desparete6*.py`); Faz 5'in kapanışında (5.7) dondu: 1 Aralık 2026, K-256 (`tests2/test_donma.py`; U1, U3 ve evre kapıları; G1-P'nin M4 maddesinde kayıtlı muafiyet). Değerleri ve bayrakları `bilesen/00-DIZIN.md`'dedir: karıştırma katmanının grup bayrağı (`karistirma_katmani`, mekanizma kapısının kolu), katmanın üç alt bayrağı ve genel mekanizmaların yedi bayrağı; Aile 3'te yalnız grup bayrağı kol olur (K-267, §5.3). Önceki sürümler kayıt içindir: v0.4.1 (`protokoller/desparete.py`; gerçekleme kararları K-150…K-172) ve 5-3'ün ilk tasarımı (`protokoller/desparete5*.py`); ilk tasarım taslağı (v0.1) bayattır ve arşivdedir (`arsiv/DESPARETE_TASARIM_PAKETI_v0.1_2026-09-22/`). Şartlar: kâhin bilgisi yok (`05`) · derin öğrenme yok · parametreler mühürde sabit · durum tutan her bileşende başlangıç koşulu sorulur. Tuzaklar: literatürdeki kâhinli ödül kodu kopyalanmaz (`02` §L) · gürültünün mutlak değeri anlamlı değil, karıştırma oranla ya da değişimle sezilir (K-110 EK-4).

## 7 · İstatistik planı

| konu | plan |
|---|---|
| tohum | 40, tüm kollarda aynı küme (2000–2039) |
| eşleştirme | ayrık rastgelelik → aynı tohum aynı senaryo; kanal rastgeleliği hash'ten (hangi protokol koşarsa koşsun aynı iletim aynı gerçeklemeyi görür) |
| test | Wilcoxon işaretli sıralar, çift yönlü |
| düzeltme | Holm–Bonferroni, aile içinde, yalnız birincil testlere |
| α | tek α = 0,05; evre metriklerinin anlamlılık sabiti buradan (`08`) |
| raporlama | etki büyüklüğü (eşleştirilmiş ortalama fark) + %95 güven aralığı: eşli farkların yüzdelik bootstrap'ı, 10 000 yeniden örnekleme, sabit tohum; bütün karşılaştırmalarda aynı (K-184, K-268; `analiz/istatistik.py::ortalama_fark_ga`); negatif sonuçta dışlanan etki ve ulaşılan güç |
| ölçütün önceliği | sonucu ya da bir kararı etkileyen her ölçümün ölçütü koşudan önce ayrı bir commit'le girer; sonuç ayrı dosyaya yazılır, ölçüt dosyasına dokunulmaz (K-222, denetim D-05). Commit zamanı ölçütün önce yazıldığının kanıtıdır |
| güç | §0.4.3; tohum mühürden önce artırılabilir, sonra artırılamaz |
| durdurma kuralı | sabit örneklem (K-270): ana deney 40 tohumla (2000–2039) bir kez koşulur; ara analiz yapılmaz, sonuca göre tohum eklenmez ya da çıkarılmaz. Parça parça koşulursa parçalar arasında yalnız geçerlik denetimi yapılır (hata, korunum, kimlik), hipotezlerin sonucuna bakılmaz. Dış sebeple kesilen koşu aynı tohumla tamamlanır; geçersiz çıkan koşu (korunum ya da kod hatası) yeniden koşulmaz, tohum eşleriyle birlikte dışlanır, sebebi aranır ve raporlanır. Eski göreli kural (GA yarı genişliği / nokta tahmini ≤ %10) sıfıra yakın farklarda tanımsızdı; işini mühürden önceki güç hesabı görür |

**NaN tuzağı:** `scipy.stats.wilcoxon` tüm farklar sıfırken NaN döndürür ve Holm'dan sonra bütün p'leri 1,00 yapar — test öncesi açıkça denetlenir.

## 8 · Bir sonucun geçerlilik koşulları — dördü birden

| # | koşul | nasıl |
|---|---|---|
| 1 | koşu uzunluğundan bağımsızlık | yön (işaret testi) ve büyüklük (GA uçları ≤ k × tohum SD; k güç analizinde); ısınma ve ölçüm penceresi birlikte taranır. **Kapandı (11 Aralık, K-274):** büyüklük ölçütü pencere ölçümünün önceden yazılmış kuralı (köken defterinin DUYARSIZ kuralı, eşik δ; K-263, K-271). Birincil hücre, Babel ve DESPARETE, 1200–1207, uzun pencere (100 · 620 · 650 s) ↔ standart, düzeltilmiş kodla: DESPARETE − Babel farkının değişimi +0,0207 (band 0,0222) → BAĞIMSIZ; yön 6/8 artı, p = 0,289 |
| 2 | metriğin ne ölçtüğü doğrulanmış | evre kapıları (`08`). PSR'nin kapısı (10 Aralık, K-277): `tests2/test_kosum.py`'nin Y1 testleri (alıcı tarafında CRC'den geçen veri sayılır; onay kaybında da başarı, yeniden denemede yeniden sayım, başkasına adresli çerçeve sayılmaz; gerçek trafikte onaya dayalı orandan büyük), `tests2/test_cekirdek.py` (pencere oranının hesabı) ve ölçüm aracının her koşuda payı ve paydayı bağımsız sayımla denetlemesi (`kalibrasyon/kayip_anatomisi.py`; K-113, K-115) |
| 3 | gizli asimetri yok | HELLO aralıkları · beacon · kapsülleme · veri onayı · beyan kanalı kancalarda (K-134) · bekleme tamponu ortak (K-131, K-198) · AODV kara listesi uygulanıyor (K-194) |
| 4 | regresyon testi | sonucu üreten kodun testi |

## 9 · Mühürden önce kapanması gerekenler

- [x] Taban protokoller donar: `OLSRv2-b` (K-239) · `AODV-k` ve `Babel-a` (K-249); üçü sadakat denetimi, U1, regresyon ve evre kapılarından geçti
- [x] rakiplerin rolü (KR-3): üçü birincil hücrede eşit rolde, Holm m = 3 (K-247)
- [x] U2–U4 yeni rakiplerle (OLSRv2, Babel); AODV'de geçti. 9 Aralık (K-263): U2 ve U4 birim testiyle geçti (`tests2/test_u2_u4_rakipler.py`, sekiz test); U3 5.7'nin oranlarıyla (OLSRv2 2,126 · Babel 1,850): yük periyodik, geçti (okuması §10)
- [x] çözünürlük R ve DUYARSIZ hükümleri ana deneyin penceresinde (denetim D-03): K-262, çözünürlük δ (0,0326); dokuz DUYARSIZ'ın en büyük |Δ|'sı 0,0118, hepsi kalır (9 Aralık)
- [x] köken defterinin koşullu DUYARSIZ kayıtları: `kuyruk_kapasitesi` DESPARETE'nin son hâliyle yeniden ölçülmeli (kaydın kendi şartı); `saat_ofset_araligi_s`, `saat_sapma_ppm` ve `kuyruk_kapasitesi` o günün protokolleriyle (AODV-j, AOMDV-f, OLSR) ölçüldü — bugünkü protokollerle ölçüm ya da beyan (9 Aralık'ta görüldü). K-263, 9 Aralık'ta ölçüldü (`arsiv/teshis/faz6_kosullu_duyarsiz_2026-12-09/sonuc.md`): `kuyruk_kapasitesi` ve `saat_ofset_araligi_s` dört protokolde DUYARSIZ ya da BAĞLAMIYOR, koşulları kapandı; `saat_sapma_ppm` DESPARETE 6'da DUYARLI (10 ppm −0,025, 40 ppm −0,034), kapsam ilanıyla kapandı (K-265): dünya tanımı, kısa penceredeki duyarlılığı raporda; defterin metni 10 Aralık'ta güncellendi (DUYARSIZ 10, mimari ihlalsiz)
- [x] Faz 7 hesap bütçesi ve önceden yazılı düşme sırası (K-222, `12` §3–§4)
- [x] SINANMAMIŞ = 0 ve duyarlılık borcu = 0 — kapandı (11 Aralık): pencere üçlüsü düzeltilmiş kodla ölçüldü, BAĞIMSIZ → DUYARSIZ (K-274'ün ölçüm eki). Kayıt: ya da borçlular eksen olarak ilan edilir (bugünkü sayım `04` §9'da). K-263: pencere üçlüsü uzun pencereyle ölçüldü, 10 Aralık; okuma betiği BAĞIMSIZ bastı, ama uzun koşular ~512. saniyede bir simülatör kusuruyla durdu, ölçüm geçersiz (`arsiv/teshis/faz6_pencere_2026-12-09/sonuc.md`); kusur düzeltildi, düzeltilmiş kodla yeniden ölçülecek (K-274); RSSI ve GPS dikey σ kapandı (10 Aralık, K-273): DUYARSIZ'a döndü, ana deneyin dört protokolünün hiçbiri bu alanları okumuyor. SINANMAMIŞ'ta yalnız pencere üçlüsü kaldı
- [x] §0.3'ün eşik formülü, güç yöntemi, aday birincil hücre (K-153)
- [x] düğüm kaybında birincil metrik (K-182) · referans dünyanın alanı ve birincil hücrenin sabitleri (K-185…K-188)
- [x] kâhin aşımı prosedürü (K-192) · U1 tüm koşu PDR'siyle, ana deney pencereyle · taban protokoller yere toplamada da sınanır
- [x] **birincil metrikte komutlar (KR-2):** kapandı (2 Aralık, K-257): birincil yalnız telemetri, bütün trafik ikincil, komutlar betimleyici. Önceki hâli: DESPARETE'nin komut taşıması V11 ile var; birincil PDR bütün trafik mi yalnız telemetri mi (karar bekliyor)
- [x] δ ve güç referans dünyada: δ 0,0326, δ_DiD 0,0461, MDE₈₀ 0,0365 (K-261, 9 Aralık; `arsiv/teshis/faz6_delta_2026-12-08/sonuc.md`) · çözünürlük referans dünyada: δ (K-262)
- [x] tohum sayısı ve tasarım hedefi: kapandı (9 Aralık, K-266): 40 tohum ve Δ_hedef = 0,05 kalır; ön-kaydın kuralı tetiklenmedi (MDE₈₀ 0,0365 < 0,05; yalnız taban çiftleriyle 0,0425), hedef referans dünyada yeniden değerlendirildi (§0.4.4)
- [x] özgün protokolün parametreleri ve ablasyon bayrakları; Aile 3'ün mekanizma kapısı: kapandı (9 Aralık, K-267): parametreler DESPARETE 6'nın donmuş değerleri (`bilesen/00-DIZIN.md`, K-256); Aile 3'te yalnız kapı kolu (`karistirma_katmani` kapalı), tek test (§5.3); alt bayraklar geliştirme ablasyonuyla betimleyici. Giriş kuralı K-247
- [x] "üstün"ün sayısal koşulu tek yerde: kapandı (9 Aralık, K-264): eşik δ, dört hüküm §0.4.6'da; 0,05 tasarım hedefi, hükmün yanında betimleyici. Önceki hâli: §0.4.2'ye göre eşleştirilmiş fark ≥ δ (`04` §8 de böyle); `18` §1.1 (donmuş) ayrıca ≥ Δ_hedef yazıyordu (1 Aralık'ta bulundu)
- [x] güven aralığının yöntemi: kapandı (9 Aralık, K-268): %95, eşli farkların yüzdelik bootstrap'ı, 10 000 yeniden örnekleme, sabit tohum (§7). Önceki hâli: §7 yöntemi yazmıyordu, kod K-184'ten beri bu yöntemi kullanıyordu (2 Aralık denetiminde bulundu)
- [x] kontrol yükünün ana ölçüsü: kapandı (9 Aralık, K-269): protokolün kendi kontrol yükü (kendi iletileri + veri başlığı), MAC onayları hariç; onayların payı ve toplam ayrıca; hüküm betimleyici (§3). Önceki hâli: bugünkü sayaç MAC onaylarını da kontrole yazar (`sim2/kosum/teslim.py::_onay_zamanla`; 27 Kasım'ın ölçümünde onaylar kontrol payının yarısından fazlası, %3,45 / %6,04, `arsiv/teshis/faz5_3_b6_kontrol_bedeli_2026-11-27/kontrol_bedeli.txt`). Düzeltme: RFC 2501 kontrol yükünü yönlendirme kontrol paketleri ve veri başlığı olarak tanımlar ("veri olmayan her şey"), MAC onaylarını anmaz; önceki metnin "onayları içermez" ifadesi fazla kesindi (2 Aralık denetiminde bulundu)
- [x] Aile 1'in hücreleri hipotezleri sınayabilmeli: kapandı (2 Aralık, K-258): Aile 1 yalnız H1.1, ek hücre yok. Önceki hâli: H1.2 (güç taraması) ve H1.3 (darbeli ↔ sürekli) birincil hücrenin dışında hücre ister; `12` §3'ün bütçesi Aile 1'e en çok iki hücre veriyor. Sınanamayan hipotez mühürden önce keşifsel diye yazılır ya da çıkarılır (1 Aralık'ta bulundu)
- [x] pencere taraması (kapandı, 11 Aralık: BAĞIMSIZ, K-274'ün ölçüm eki; pencere üçlüsü ölçüldü, 10 Aralık, K-263; ölçüm geçersiz: uzun koşular ~512. saniyede durdu, aşağıdaki kusur; düzeltilmiş kodla, aynı okuma kuralıyla yeniden ölçülecek, K-274, `arsiv/teshis/faz6_slot_duzeltme_2026-12-10/beklenti.md`); §8 koşul 1'in büyüklük ölçütü onun okuma kuralıyla (eşik δ) kapanır. Evre metriklerinin sabitleri kapandı (10 Aralık, K-271): `08`'deki gibi kalır (ızgara 1 s, pencere 15 s, α 0,05). Aile 1'in testi ve durdurma kuralı kapandı (9 Aralık, K-270): H1.1 iki karşılaştırma, Holm m = 2, eşik δ_DiD, mekanizma betimleyici (§5.1); durdurma kuralı sabit örneklem (§7)
- [x] simülatörün geri çekilme sayımı kusuru (kapandı, 11 Aralık: regresyon ölçütle birebir, standart penceredeki etkisi DUYARSIZ, K-274'ün ölçüm eki; 10 Aralık, K-263'ün eki): `sim2/kosum/dugum.py::bekleyen_slotlari_dus`'un kayan nokta payı saatin çözünürlüğünün altında kalıyor; 256 s'den sonra bekleyişlerin yaklaşık onda biri bir slot uzun sürüyor, 512 s'den sonra düğüm gönderemiyor. Standart koşular (350 s) durmaya ulaşmaz; bir slotluk sapma 256–350 s'de bütün koşularda var, teslime etkisi ölçülmedi. Karar (K-274): düzeltildi, 256 s'ye kadar davranış birebir; regresyonu ve standart penceredeki etkisi ölçülecek. Etki DUYARSIZ'sa (eşik δ) düzeltmeden önceki tam uzunluk ölçümleri kalır, DUYARLI'ysa karar
- [x] §8 koşul 2'nin PSR kapısı: kapandı (10 Aralık, K-277): K-113 ve K-115'ten beri var olan testler ve ölçüm aracının her koşudaki bağımsız sayım denetimi kapı sayıldı; §8'in metni güncellendi. Önceki hâli: §8 "PSR için kapı yazılacak" diyordu (10 Eylül'den beri)
- [ ] mühürün zaman kanıtı ve yeniden üretilebilirlik paketi (K-242: 14 Ekim denetiminin DD-15 ve DD-16'sı Faz 6'ya bırakılmıştı; 10 Aralık'ta belgelerde izlenmediği görüldü). Karar (10 Aralık, K-278): zaman kanıtı GitHub geçmişidir (commit'ler ve itmeler), harici zaman damgası yok; mühür commit'i iletisinde işaretlenir, ana deney o commit itildikten sonra başlar. Yeniden üretilebilirlik: `requirements.txt` yazıldı; README'de temiz kopyadan yeniden üretim tarifi mühürde; ana deneyin sonuç dosyalarının SHA-256 özet listesi ana deneyden sonra. Kalan: README'nin tarifi (mühürde)
- [ ] mühür sırasının son onayı

## 10 · Kayıt tablosu

| tarih | ne | sonuç |
|---|---|---|
| 17 Ağu 2026 | Ç4.4 bandı — eski simülatör, koşulmadan önce ilan | tutmadı |
| 26 Ağu 2026 | Aile 3 null çekim sayısı m = 5 | yeniden değerlendirilecek (§5.3) |
| 1 Eyl 2026 | yeniden kurgu (K-081): faz/aile ayrımı · üç rakip · sadakat protokolü | — |
| 8–9 Eyl 2026 | Li replikasyonu ön-kaydı (`09`) | H1 tutmadı, H2/H3 tuttu |
| 10 Eyl 2026 | `sim2`ye göre yeniden yazıldı · tohum 40 · PSR tanımı · sabit mühür tarihi kaldırıldı · mühür sırası gevşetildi (K-113) | taslak |
| 17 Eyl 2026 | U1 eşiği ölçüm görüldükten sonra seçildi, beyanlı (K-136 · K-137); sonra değişmedi | taslak |
| 23 Eyl 2026 | §0.4 DESPARETE'nin ilk koşusundan önce (K-153) | taslak |
| 25 Eyl 2026 | bağımsız denetimin soruları §9'a (K-166); U1 tüm koşu PDR'si ve taban protokollerin yere toplamada sınanması kararları (K-167) · belge özlendi, hükümler değişmedi | taslak |
| 28 Eyl 2026 | belge temizliği: hükümler değişmedi; eski dünyanın anlatıları ayıklandı, §9 güncellendi | taslak |
| 26–28 Eyl 2026 | referans dünyada aday birincil hücre `derin_sizma` 10 W'a geçti (K-186; sebep fizik: hava karıştırıcısı sürüyü bölüyor — DESPARETE referans dünyada hiç koşmamıştı), gerekçesi düzeltildi (K-192) · KR-1 kapandı, U1 eşiği referans dünyada değişmez (K-192) · Δ_hedef (0,05) ve §0.4.3 güç ön tahmini eski dünyanın; δ ve güç Faz 6'da referans dünyada ölçülür | taslak |
| 28 Eyl 2026 | U1-B: OLSR'ın düşük hücreleri sıralama koşulu sağlanmadan "açıklanmış, sıralamasız" (K-196) | **sonuçtan sonra** — §4.4/3 |
| 30 Eyl 2026 | U1-B: kaynağına sadık protokolün eşik altı kalması, RFC kurallarından doğan geçici döngüler dâhil, protokolün kendi sınırı (K-207) | **sonuçtan sonra** — §4.4/3 |
| 2–6 Eki 2026 | evre kapısı G2ç'nin D maddesi kâhinin karıştırıcısız koşusuna eşlendi (K-212 → K-215); asıl sebep yakınsamamış kâhindi, yakınsamış kâhinle özgün ölçütle de geçti (K-217) | **sonuçtan sonra** — `08` §08 |
| 8 Eki 2026 | örnekleme denetimi C (aldatıcı ↔ sürekli) referansta ED dışarıda sorulur, 0/270 → 270/270 · G3 → G3ç, eski çekirdek hücre tabanda (K-219) | **sonuçtan sonra** — kapının referans biçimi |
| 9 Eki 2026 | birincil metrik pencere PDR'sinden `PDR_açık`a; fark-içinde-fark ikincil test; Aile 3 mekanizma kapısı; iddia dili; dayanıklılık hücresi (K-222, denetim D-01 · D-08) | **DESPARETE'nin K-200 koşularından sonra**; yön DESPARETE aleyhine tutucu (v0.4.1'in farkı açık evrede en küçük) |
| 10 Eki 2026 | rakipler AODV · OLSR · AOMDV → AODV · OLSRv2 · JarmRout; referans dünyanın vericisi 27 dBm (K-229, kararım) | **DESPARETE'nin K-200 ve K-228 koşularından sonra**; yön DESPARETE aleyhine tutucu (bağ ölçülü ve karıştırmaya dayanıklı rakipler eklendi, eskilerden biri kaldı); DESPARETE yeni rakiplere karşı hiç koşulmadı |
| 11 Eki 2026 | verici 27 dBm kararı geri alındı (K-230) · temas kaybı betimleyici metrik olarak eklendi | birincil metrik ve testler değişmedi |
| 10 Eki 2026 | ölçütün önceliği commit zamanıyla kanıtlanır (§7; K-222, D-05) · belge üslubu (işaretler ve ses, K-225) | yöntem; hükümler değişmedi |
| 12 Eki 2026 | U1: kopya gönderen protokolde kâhin aşımının kopya kuralı · düşük hücrelerin mekanizma çalışması ve temsilci anatomiyle açıklanması (K-238) | **sonuçtan sonra** — §4.4/3 (JarmRout'un U1 sonuçları görüldükten sonra, ikinci ölçümden önce yazıldı) |
| 13 Eki 2026 | evre kapılarında kayıtlı muafiyet: kapıyı ölçülmüş bir sebeple geçemeyen protokolün evre metrikleri "yorumlanamaz", `PDR_açık`ı "bulanık" (K-239) | **sonuçtan sonra** — `08` §08; JarmRout'un kapı sonuçlarından sonra |
| 13 Eki 2026 | üçüncü rakip açık karar (K-240) · §0.4.2'nin SD_ref formülü ve §4'ün protokol adları K-229'un rakiplerine göre yazıldı (formülün kuralı aynı: en gürültülü çift) | belge; hükümler değişmedi |
| 12–13 Eki 2026 (14 Ekim'de kayda geçti) | evre kapıları G1ç ve G2ç (K-239) DESPARETE v0.4.1'i AODV, OLSRv2, JarmRout ve kâhinle aynı hücrelerde, 1003 · 1004 tohumlarında koşturdu. `PDR_açık` birincil hücrede DESPARETE 0,476 · 0,538 · OLSRv2 0,409 · 0,602 · AODV 0,401 · 0,536 · JarmRout 0,365 · 0,391; karıştırıcısız ikizde DESPARETE 0,757 · 0,786 · OLSRv2 0,817 · 0,910 (`arsiv/teshis/faz4b_kapanis2_2026-10-12/G1c.txt` · `G2c.txt`). 10 Ekim satırındaki "DESPARETE yeni rakiplere karşı hiç koşulmadı" bu tarihten sonra geçerli değil; KR-3'ün "koşulmadan önce" şartı geçildi (denetim DD-09) | geliştirme tohumları, ana deney kör; iki tohum hüküm vermez |
| 14 Eki 2026 | H2.c'nin rakibi JarmRout → Babel (K-242). Gerekçe rakibin kendi geçerliliği (K-238 toplu akış çöküşü, K-239 evre metrikleri yorumlanamaz) ve aile ilkesi (Babel, DESPARETE'nin döngüsüzlük çekirdeğiyle aynı aile); 12–13 Ekim'in iki tohumluk gözleminden türemedi. Yön karışık: JarmRout'a karşı test DESPARETE için en kolay testti, çıkışı aleyhine; δ'nın en gürültülü çifti JarmRout'suz değişir, yönü Babel ölçülmeden bilinmez; `m` = 3 kalır | **G1ç ve G2ç'den sonra**; δ ölçülmeden, mühürden önce |
| 14 Eki 2026 | gecikme tavanlı `PDR_açık` ikincil metrik (K-242, denetim DD-03); eşikler kaynakla, Faz 5'in ilk ölçümünden önce. K-238 ve K-239'un teşhisleri beklentisizdir, keşifsel sayılır (DD-10) | **G1ç ve G2ç'den sonra**; yön OLSRv2'ye karşı DESPARETE aleyhine tutucu (OLSRv2 bekletmez) |
| 15 Eki 2026 | gecikme tavanının eşikleri: ana 5 s, duyarlılık 3,5 s ve 10 s (K-246, kararım); kaynak ArduPilot, PX4, QGroundControl ve MAVLink'in bağ kopması zaman aşımları | tavanlı metrik hiçbir koşuda hesaplanmadı; eşikler sonuçtan değil kaynaktan |
| 16 Eki 2026 | KR-3 kapandı: H2.a · H2.b · H2.c birincil hücrede eşit rolde, Holm m = 3 (§0.4.1'in metni zaten buydu) · mekanizma kapısına giriş kuralı: karıştırmaya karşı tasarlanan mekanizma girer, genel katkısı ikiz hücredeki geliştirme ablasyonuyla beyan edilir (§0.4.5; K-247, kararım) | **DESPARETE'nin K-200, K-228 ve G1ç/G2ç koşularından sonra**; Faz 5'in mekanizmalarının hiçbiri tasarlanmadan ve ölçülmeden önce |
| 17 Eki 2026 | U1: zarfı da aşan hücre, hata araması temiz ve kâhinin fazla kaybı ölçülmüşse beyanla kayda girer; kâhinler tavan değil, bağ bilgisinin referansı (K-248, kararım) | **sonuçtan sonra** — §4.4/3 (U1-U); Babel'in eşler arası zarf aşımı ve hata araması görüldükten sonra |
| 17 Eki 2026 | M4: temiz evrede sıfır kopma beyanında boş dağılımın hızı 0 değil, sıfır gözlemin tek yanlı (1 − α) üst güven sınırı `−ln α / n` (`08` §05; K-249, kararım) | **sonuçtan sonra** — G1-P'de karıştırıcısız Babel'in tek beyanı "tespit" sayıldıktan sonra; yalnız tespiti kaldırır ya da geciktirir |
| 19 Eki 2026 | DESPARETE özgün bir tasarımla yeniden yazılacak; §4.1'deki aile notu v0.4.1'e daraltıldı (K-250, kararım) | belge; hükümler değişmedi |
| 25 Kas 2026 | B2 teşhisinde (`arsiv/teshis/faz5_3_b2_isaretler_2026-11-24/`) kanal kilidi kuralının hükmü (K1) önceden yazılı birimle "tutmaz"; kural (kanal meşgul payı ≥ 0,55) yeni tasarıma yine de alındı (`v2/18` §2.2, `v2/bilesen/B2-KARISTIRMA-KANITI.md` §15; kararım). Dayanak sonuçtan sonra ölçüldü: K1'in birimi gecikmeyi dönem başından sayıyor ve yer–hava görüş hattı yüzünden E birimlerinin yarısından fazlası alana dönemin 3. saniyesinden sonra giriyor; bu birimle ulaşılabilecek en yüksek erken yakalama doğrulamada 0,463, kuralınki 0,463 (`ek_hesap.txt` E8); alana girişten sayınca %90–95'i 3 s içinde (E7); teşhis (d)'de aynı işaret güçlüydü. Kuralın katkısı Aşama 4'te ablasyonla ölçülür | **sonuçtan sonra** — teşhis ölçümünün K1'i; ana deneyin hükümleri değişmedi |
| 30 Kas 2026 | 5.7'nin regresyonunda iki kayıt alanı beklentide ilan edilmemişti (`ortam.platform`: işletim sisteminin güncellemesi; `koken_kovalari.OLCULMUS` +1: 19 Ekim'de eklenen AODV-k açıklama kaydı); sebepleri yazıldı, karşılaştırma `--izin`le yinelendi (K-256, `arsiv/teshis/faz5_7_kapanis_2026-11-30/ara_not.md`; K-249'daki emsal) | **sonuçtan sonra** — ölçütün kendisi (metrikler ve ham veri birebir) değişmedi |
| 1 Ara 2026 | G1-P'nin M4 maddesinde DESPARETE 6'ya K-239'un kayıtlı muafiyeti: tespit gecikmesi "yorumlanamaz"; sebep önceden yazılı teşhisle ölçüldü (geçide bağlı sekiz düğümün aynı saniyede verdiği ilan ömrü beyanları; kusur yok). Kayıt dokuz dosyanın özetine bağlı; ölü kayıt kapıyı kırmızı yakar (K-256, `08` §08) | **sonuçtan sonra** — G1-P'nin sonucundan sonra; `PDR_açık` ve öteki evre metrikleri etkilenmez |
| 2 Ara 2026 | KR-2 kapandı (K-257): birincil metrik `PDR_açık` yalnız telemetri; bütün trafik üzerinden aynı oran ön-kayıtlı ikincil; komutların teslimi betimleyici; gecikme tavanlı ikincil de telemetriden | mühürden önce, ana deneyin hiçbir sonucu görülmeden; komutların protokollere göre teslimi hiç ölçülmediği için yönü bilinmiyor |
| 2 Ara 2026 | Aile 1 daraldı (K-258): tek hipotez H1.1, dili üç protokolle sınırlı ("AODV ile OLSRv2 ve Babel aynı karıştırmada farklı kayıp yaşar"); H1.2 ve H1.3 hipotez değil, ek hücre yok, gelecek çalışma | mühürden önce, ana deneyin hiçbir sonucu görülmeden; Aile 1 yalnız taban protokolleri kapsar, DESPARETE'nin hükmünü etkilemez |
| 7–8 Ara 2026 | keşifsel eksenler daraldı (K-260): eşler arası trafik ve hava karıştırıcısı ana deneye girmez; Rician K'nın 6 ve 15 dB tekrarı ana deneyde değil, K-259'un biçiminde kısa bir duyarlılık ölçümüyle (Babel ve DESPARETE, 1200–1207, betimleyici) | mühürden önce, ana deneyin hiçbir sonucu görülmeden; karar K-259'un okumasından önce verildi; eksenler hipotez değildi |
| 8 Ara 2026 | fark-içinde-farkın eşiği δ_DiD = √2 · δ; δ ölçümü yalnız birincil hücrede (K-261). Önceki metin ("ikiz hücrenin gürültüsünden") harfiyen okunursa fark-içinde-farkın gürültüsünü küçük tutardı: geliştirme tohumlarındaki taban protokol kestirimi 0,023 ↔ 0,036 | mühürden önce, ana deneyin hiçbir sonucu görülmeden; harfiyen okumaya göre tutucu, doğrudan ölçüme göre yaklaşık eşit (0,035 ↔ 0,036) |
| 8 Ara 2026 | ana deneyin penceresindeki çözünürlük δ'dır; DUYARSIZ hükümleri δ'ya karşı okunur, kâhin çifti tam pencerede koşulmaz (K-262; denetim D-03) | δ ölçülmeden; parametrelerin etkileri kısa pencerede kalır (beyan); δ kısa pencerenin R'sinden büyükse DUYARSIZ kalmak kolaylaşır |
| 9 Ara 2026 | U3'ün rakiplerdeki nitel ölçütü ("yük periyodik", §4.3) oranla okundu: periyodik yük süreyle orantılı büyür (oran 2'ye yakın), yalnız keşifteki yük açılışta toplanır (oran 1'e yakın); K-144'ün AODV'yi okuduğu biçim. OLSRv2 2,126 · Babel 1,850, ikisi de periyodik (K-263) | **sonuçtan sonra yazıldı** — 5.7'nin oranlarından sonra; okuma biçimi K-144'ten (19 Eylül). 5.7'nin beklentisindeki sayısal ölçüt (≤ 2,00) yalnız DESPARETE 6 içindi; rakiplere uygulansaydı OLSRv2 kalırdı. Aşımın açıklaması açılış: HELLO'su zamanlayıcının öngördüğü hızda; TC'nin ikinci dakikası birincisinden %16 fazla, açılışta ~8,5 s TC üretilmemesine eşit (TC ancak MPR seçimi kurulunca üretilir; iki sayıdan hesap, zamana dağılımı ölçülmedi) |
| 9 Ara 2026 | "üstün"ün sayısal koşulu δ (§0.4.2 aynen); 0,05 tasarım hedefi olarak hükmün yanında betimleyici; dört hüküm tek tabloda (§0.4.6: §0.4.2 + §0.4.5); hükmü veren kod §0.4.5'e uyduruldu (K-264) | mühürden önce, ana deneyin hiçbir sonucu görülmeden; bağlayıcı kural değişmedi. K-259'un yeni tohumlarındaki küçük fark (+0,007) biliniyordu; eşik 23 Eylül'ün kuralından gelir. 0,05 kuralı hedefe ulaşmış protokolü yarı yarıya "üstün" saymazdı (işleyiş hesabı `arsiv/teshis/faz6_ustun_kosulu_2026-12-09/`) |
| 9 Ara 2026 | saat sapması (`saat_sapma_ppm`, 20 ppm) DESPARETE 6'da kısa pencerede duyarlı çıktı (K-263: 10 ppm −0,025, 40 ppm −0,034); kapsam ilanı: dünya tanımına geçer, duyarlılığı raporda, yeniden ölçülmez (K-265; emsal K-225) | **sonuçtan sonra** — K-263'ün duyarlılık ölçümünden sonra; ana deneyden ve mühürden önce. Sonuçlar 20 ppm'e koşulludur |
| 9 Ara 2026 | tasarım hedefi Δ_hedef = 0,05 ve tohum sayısı 40 referans dünyada yeniden değerlendirildi, kaldı (K-266; §0.4.4'ün öngördüğü değerlendirme) | mühürden ve ana deneyden önce; değerler değişmedi. Hedef hükme girmez (K-264); tohum kuralı tetiklenmedi |
| 9 Ara 2026 | Aile 3 yalnız mekanizma kapısının kolu (`karistirma_katmani` kapalı), birincil hücre, 40 tohum, tek test; §5.3'ün eski taslağı yerine (K-267) | mühürden ve ana deneyden önce. Kapının geliştirme sonucu (−0,001, K-254) biliniyordu; karar kapının testini değiştirmez, yalnız alt bayrakların ana deney kollarını çıkarır (geliştirmede ayırt edilemediler) |
| 9 Ara 2026 | güven aralığının yöntemi §7'ye yazıldı: %95, eşli farkların yüzdelik bootstrap'ı, 10 000 yeniden örnekleme, sabit tohum (K-268) | mühürden ve ana deneyden önce; §7'nin yazmadığı bir ayrıntının tamamlanması, ölçüt değişmedi. Yöntem K-184'ten (26 Eylül) beri koddaydı |
| 9 Ara 2026 | kontrol yükünün ana ölçüsü: protokolün kendi kontrol iletileri ve veri başlığının kanal süresi payı, MAC onayları hariç; onaylar ve toplam betimleyici (K-269) | mühürden ve ana deneyden önce; hüküm betimleyici, test yok. Geliştirme ölçümünün payları biliniyordu (DESPARETE %3,81 + %3,25 onay · Babel %11,51 + %3,52). RFC 2501'in onaylar üzerine sustuğu §9'da düzeltildi |
| 9 Ara 2026 | H1.1'in testi: AODV ↔ OLSRv2 ve AODV ↔ Babel, Holm m = 2, eşik δ_DiD, mekanizma kontrolü şart olmaktan çıktı (betimleyici) · durdurma kuralı: sabit örneklem, ara analiz yok (K-270) | mühürden ve ana deneyden önce. Rakiplerin geliştirme kayıpları biliniyordu (AODV 0,136 · OLSRv2 0,313 · Babel 0,265, teşhis (c)); eşik eklenmesi hükmü zorlaştırır, mekanizma şartının kalkması tanımsız bir şartı kaldırır |
| 10 Ara 2026 | evre metriklerinin sabitleri `08`'deki gibi kalır; Babel'in 16 s'lik döküm aralığının pencereye (15 s) etkisi beyan: çizelgeli hücrelerde ŞOK açık dönemin kendisi, L yalnız şok derinliğinin hata payına girer (K-271) | mühürden ve ana deneyden önce; değişiklik yok |
| 10 Ara 2026 | temas kaybının tanımı (varışlar arası boşluk T'yi aşınca `boşluk − T`, pencerenin iki ucu dâhil) ve eşiği (ana 5 s, duyarlılık 3,5 ve 10 s; K-246'nın kaynakları) (K-272) | mühürden ve ana deneyden önce; ölçü hiçbir koşuda hesaplanmamıştı, eşikler kaynaktan |
| 10 Ara 2026 | RSSI ölçüm hatası (σ 2 dB) ve kendi konumun dikey hatası (σ 2 m) köken defterinde SINANMAMIŞ'tan DUYARSIZ'a döndü: ana deneyin dört protokolünün hiçbiri bu alanları okumuyor; değerler kaynaksız, beyanla kalır (K-273) | mühürden ve ana deneyden önce; değerler hiçbir protokolün sonucuna girmez (K-214'ün ölçümünde ve dört protokolle küçük dünyada iz birebir) |
| 10 Ara 2026 | pencere üçlüsünün ölçümü (K-263) simülatörün geri çekilme sayımı kusuru yüzünden geçersiz çıktı; kusur düzeltildi. Pencere sorusu düzeltilmiş kodla, K-263'ün okuma kuralıyla yeniden ölçülür; standart pencerenin referansı da düzeltilmiş kodla yeniden koşulur. Yeni geçerlik şartı: her koşunun sonunda kuyrukta 50'den az paket. Düzeltmenin standart penceredeki etkisi DUYARSIZ kuralıyla (eşik δ) ölçülür (K-274) | **sonuçtan sonra** — geçersiz ölçümün okumasından (BAĞIMSIZ) sonra; okuma kuralı değişmedi. Mühürden ve ana deneyden önce |
| 10 Ara 2026 | kâhin ana deneyde yalnız birincil hücrede, betimleyici referans; hiçbir teste girmez; ana deney 560 koşu (§1, K-275) | mühürden ve ana deneyden önce; kâhin hiçbir testte yoktu, hükümler değişmez |
| 10 Ara 2026 | ön-kaydın ayrıntı vermediği dört yer yazıldı: kapının "anlamlı düşer"i, dayanıklılık hücresinin testi, ulaşılan güç, gecikmenin kesişim oranı (§0.4.7, K-276) | mühürden ve ana deneyden önce; ölçüt değişmedi, hesaplanış biçimi yazıldı. Kapının geliştirme sonucu (−0,001, K-254) biliniyordu |
| 10 Ara 2026 | §8 koşul 2'nin PSR kapısı: K-113 ve K-115'ten beri var olan testler ve ölçüm aracının her koşudaki bağımsız sayım denetimi kapı olarak yazıldı (K-277) | belge; ölçüt değişmedi. Mühürden ve ana deneyden önce |
| 10 Ara 2026 | mühürün zaman kanıtı GitHub geçmişidir, harici zaman damgası yok; yeniden üretilebilirlik: sürüm dosyası, README tarifi, sonuçların özet listesi; ana deney mühür commit'i itildikten sonra başlar (K-278; denetimin DD-15 ve DD-16'sının sade hâli) | usul; mühürden ve ana deneyden önce |
| 10 Ara 2026 | geçersiz koşunun dışlanması karşılaştırma başınadır: tohum yalnız o koşunun girdiği karşılaştırmalardan düşer (§0.4.7 madde 5; K-276'nın eki) | mühürden ve ana deneyden önce; §7'nin kuralının hesaplanış biçimi, ölçüt değişmedi |
| 11 Ara 2026 | pencere sorusu düzeltilmiş kodla ölçüldü: BAĞIMSIZ (ortalama değişim +0,0207; band 0,0222; δ 0,0326); §8 koşul 1 kapandı. Düzeltmenin standart penceredeki etkisi DUYARSIZ; düzeltmeden önceki tam uzunluk ölçümleri kalır (K-274'ün ölçüm eki) | ölçüm; kurallar koşudan önce yazılmıştı (`arsiv/teshis/faz6_slot_duzeltme_2026-12-10/beklenti.md`) |

Mühürden sonraki her değişiklik tarihiyle buraya yazılır ve ilgili hipotez keşifsel etiketlenir.
