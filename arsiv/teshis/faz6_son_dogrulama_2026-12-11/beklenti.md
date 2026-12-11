# Faz 6 · mühürden önceki son doğrulama: koşum hattının dumanı ve son regresyon — beklenti

> 11 Aralık 2026 · **koşudan önce yazıldı**; koşum hattıyla aynı commit'le girer. İki iş sırayla, o commit'in tek bir dondurulmuş kopyasından koşulur: önce duman (§1), sonra son regresyon ve mimari denetimi (§2). Sonuç ayrı `sonuc.md`'ye yazılır, bu dosyaya dokunulmaz.

## 0 · Kopya

    export PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1
    D=arsiv/teshis/faz6_son_dogrulama_2026-12-11
    py -3.11 arsiv/teshis/faz4_2026-09-26/dondur.py $D/kopya
    py -3.11 arsiv/teshis/faz4_2026-09-26/kopya_ozet.py $D/kopya <commit> > $D/kopya_ozet.txt

Ölçüt: `kopya_ozet.txt`'te kopya commit'le birebir.

## 1 · Koşum hattının referans dünyada dumanı

**Soru.** Ana deneyin koşum ve analiz hattı (`kalibrasyon/ana_deney_kosum.py`, `analiz/ana_deney.py`) referans dünyada, standart pencerede (ısınma 50 · ölçüm bitişi 320 · koşu bitişi 350 s), planın bütün hücre ve kollarıyla uçtan uca çalışıyor mu; bir tohumun koşuları ne kadar sürüyor ve ne kadar yer tutuyor? Bu bir hat denemesidir, hipotez ölçümü değildir: hiçbir karar ve hüküm dumanın teslim oranlarına bakılarak verilmez. Hat son denetimde (11 Aralık) yalnız test dünyasında uçtan uca koştu; referans dünyada ilk kez koşulur.

**Kapsam.** Planın 14 (hücre, kol) çifti × geliştirme tohumu 1003 = 14 koşu; standart mod; 8 işçi (iki dalga, uzun kollar önce). Ana deney tohumları (2000–2039) koşulmaz; koşum onları `--ana-deney` olmadan reddeder. Satırlar kopyanın `ciktilar2/ana_deney_gelistirme/` dizinine yazılır (git dışı, kodla yeniden üretilir).

    cd $D/kopya
    py -3.11 -u kalibrasyon/ana_deney_kosum.py kos --tohumlar 1003 --isci 8 > ../kosum.txt 2>&1
    py -3.11 -I analiz/ana_deney.py analiz --tohumlar 1003 --b-guc 2000 --cikti ../analiz.md > ../analiz_cikti.txt 2>&1
    cd -

**Geçme ölçütü.**
1. Koşumun çıkışı 0; 14 koşunun 14'ü bitti; hata kaydı 0; geçersiz satır 0.
2. Denetim "Sorun yok": kimlik özetleri tek (simülatör kodu, kol başına protokol kodu, mod, dünya, ölçüm penceresi, açılma anı, hücre başına kurulum, tohum başına paket evreni; paket evreni üç hücrede ve altı kolda aynı); ham denetimi her satırda tutuyor; plan ↔ konfig ve çizelge uyumlu (birincil 15/15, dayanıklılık 10/20, ikizde çizelge yok).
3. Her koşunun sonunda kuyrukta kalan paket 50'den az. Bu, ön-kaydın geçerlik kuralı değildir; K-274'ün düzeltmesinden önceki kilitlenmenin dönmediğini gösteren işarettir.
4. Analizin çıkışı 0; bütün bölümler dolu; rapor DUMAN der; DESPARETE 6'nın tespit gecikmesi "yorumlanamaz" etiketiyle basılır (K-256). Tek tohumda testler anlamsızdır (n = 1, ulaşılan güç tanımsız); yalnız hattın çalıştığı sınanır.

**Ölçülecek.** Kol ve hücre başına koşu süresi, partinin duvar süresi, satırın ve sıkıştırılmış dosyanın boyutu (denetimin tablosu, `gunluk.txt`). Bunlar Faz 7'nin hesap bütçesine (`v2/12` §3) ve ana deneyin parça planına girdidir.

**Öngörü (karar girdisi değil).** Partinin süresi ~3–4 sa. En uzun koşular AODV-k'ninkiler: teşhis (c)'de 8 işçiyle adım süresi birincilde 2,67–3,37 sa, ikizde 2,96–3,72 sa, dayanıklılıkta 2,37–3,06 sa (`v2/12` §3); öteki kollar 0,6–2 sa ve AODV koşarken boşalan işçilerde biter. Koşum ölçüm aracının kancalarını taşımadığı için biraz daha hızlı olabilir. Satır ~1 MB, sıkıştırılmış dosya ~0,3 MB (hesap, ölçülmedi); 560 koşu ~0,2 GB.

## 2 · Son regresyon ve mimari denetimi

**Soru.** Simülatörün ve protokollerin davranışı regresyon tabanı `k274`'ten (10 Aralık) bu yana değişti mi? O tarihten sonra simülatörde yalnız köken defteri (`sim2/yapilandirma/kokenler.py`) değişti; koşum hattı simülatörün dışındadır.

Köken kovalarının sayımı (`kova_sayimi()`): `k274`'ün satırlarında DUYARSIZ 11 · DÜNYA TANIMI 24 · SINANMAMIŞ 3; bugün 13 · 25 · 0 (K-265: saat sapması DÜNYA TANIMI'na; K-274'ün ölçüm eki: pencere üçlüsü DUYARSIZ'a). Öteki beş kova aynı (TÜRETİLMİŞ 83 · ÖLÇÜLMÜŞ 20 · KAYNAK 46 · TEDAVİ 40 · KOL TANIMI 16).

Duman bittikten sonra, aynı kopyadan (iki ağır iş aynı anda koşulmaz):

    cd $D/kopya
    mkdir -p ciktilar2/regresyon
    py -3.11 -u kalibrasyon/regresyon_satirlari.py uret k278 > ../uret_k278.txt 2>&1
    py -3.11 kalibrasyon/mimari_denetimi.py > ../mimari_k278.txt 2>&1
    cd -
    cp -n $D/kopya/ciktilar2/regresyon/k278.jsonl ciktilar2/regresyon/k278.jsonl
    py -3.11 -u kalibrasyon/regresyon_satirlari.py karsilastir k274 k278 --izin teshis.koken_kovalari.DUYARSIZ,teshis.koken_kovalari.DUNYA_TANIMI,teshis.koken_kovalari.SINANMAMIS > $D/karsilastir_k278.txt 2>&1

**Geçme ölçütü.**
1. Karşılaştırma: 89 vakanın 89'u bulgusuz, "BİREBİR (izinli farklar dışında)"; değişmesi ilan edilen vaka yok (`--degisen` verilmez).
2. Farklar yalnız iki sınıfta: kod kimliği (`arac_hash`, `calisma_kimligi`, `kosu_kimligi`, `zaman_damgasi_utc`; `protokol_hash` yalnız iki kâhinin 12 vakasında: kâhinlerin kod özeti `kalibrasyon/` klasörünün tamamından hesaplanır ve klasöre koşum betiği girdi; `k259 ↔ k274`'te de aynı 12 vaka bu yüzden ayrışmıştı. Öteki protokollerin kodu `protokoller/` paketinde ya da değişmeyen test dosyalarındadır) ve izinli üç köken kovası. Öteki 77 vakanın `protokol_hash`'i birebir aynı kalır (sayım `sonuc.md`'de protokol başına); donmuş protokollerin kodu ayrıca `tests2/test_donma.py`'yle sınanır.
3. Mimari denetimi: ihlal 0; kökensiz sabit 0.

**Öngörü.** Üç ölçüt de tutar: köken defteri yalnız gerekçe ve kova bilgisidir, hiçbir koşunun davranışına girmez. Süre ~1,5 sa (K-274'ün regresyonu 1 sa 29 dk).
