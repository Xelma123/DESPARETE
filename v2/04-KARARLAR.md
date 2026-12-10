# 04 · GEÇERLİ KARARLAR

> Bugün geçerli kararlar, konu konu. Yazılı değilse verilmemiştir. Bir kararın nasıl ve neden verildiği, kodda geçen `K-xxx` atıfları ve eski dünyanın (1:50) kararları: `kayit/KARAR-GUNLUGU.md`. Kod ile bu belge çelişirse hangisinin yanlış olduğu ölçülerek bulunur.
> Güncel: 10 Aralık 2026 (K-276: ön-kaydın ayrıntı vermediği dört yer — kapı, dayanıklılık testi, ulaşılan güç, kesişim oranı, §8; K-275: kâhin ana deneyde yalnız birincil hücrede, ana deney 560 koşu, §8; K-274: geri çekilmenin slot sayımı kusuru düzeltildi, etkisi ve pencere sorusu düzeltilmiş kodla ölçülecek, ana deney düzeltilmiş simülatörle, §2, §9, §10; K-263'ün pencere eki: uzun koşular ~512. saniyede bu kusurla durdu, ölçüm geçersiz; §10: mühürün zaman kanıtı ve yeniden üretilebilirlik paketi açık karar olarak eklendi, K-242'nin DD-15 ve DD-16'sı; K-273: RSSI ve dikey konum hatası DUYARSIZ'a döndü, SINANMAMIŞ 3, §9; K-272: temas kaybının tanımı ve eşiği, §7, §10; K-271: evre ölçülerinin sabitleri kalır, §7); 9 Aralık 2026 (K-270: dördüncü hipotezin testi ve durdurma kuralı, §8; K-269: kontrol yükünün ana ölçüsü protokolün kendi yükü, §7; K-268: güven aralığı eşli farkların bootstrap'ı, §8; K-267: Aile 3 yalnız kapı kolu, tek test, §8; K-266: tasarım hedefi 0,05 ve 40 tohum kalır, §8; K-265: saat sapması kapsam ilanıyla dünya tanımına, DESPARETE'deki kısa pencere duyarlılığı raporda, §9; K-263'ün ölçüm eki: koşullu üç kayıttan saat sapması DESPARETE 6'da DUYARLI, §9; K-264: "üstün"ün eşiği δ, 0,05 tasarım hedefi betimleyici, dört hüküm, §8; K-263'ün U2–U4 eki: OLSRv2 ve Babel'de U2 ve U4 birim testiyle, U3 5.7'nin oranlarıyla geçti, §5; K-263: Faz 6'nın kalan işleri, ölçülenler ve beyanlar, §9, §10; δ ölçüldü: 0,0326, δ_DiD 0,0461, §8; DUYARSIZ'ların okuması, §7, §9); 8 Aralık 2026 (son K-262: ana deneyin penceresinde çözünürlük δ, DUYARSIZ'lar δ'ya karşı, §7, §9; K-261: δ ölçümü yalnız birincil hücrede, fark-içinde-farkın eşiği √2 · δ, §8; K-260: keşifsel eksenler daraldı, §2, §3, §10, ve sonucu, §8; K-259'un sonucu, §8); 2 Aralık 2026 (K-259: iki kapsam duyarlılığı ölçülecek, §8; K-258: Aile 1 yalnız H1.1, §8, §10; K-257: birincil metrik yalnız telemetri, §7, §10; §8'in tohumları ve §9'un regresyon tabanı güncellendi); 1 Aralık 2026 (K-256: Faz 5.7'nin kapanışı, DESPARETE 6 dondu, §6; §5'e OLSRv2'nin denetlenen kural sayısı); 30 Kasım (son K-255: adın açılımı; K-254: büyük ölçümden sonra protokol geliştirmesi durdu, sürüm 5.7'ye; K-253, 24 Kasım'ın yeniden tasarım kararı; yeni tasarımın yedi bileşeni onaylandı, tasarım dondu (28 Kasım, `18`) ve kodlandı (29 Kasım); önceki tasarım `arsiv/17-TASARIM-KARARLARI.md`); önceki sürümler `arsiv/04-KARARLAR-*.md`.

## 1 · Proje ve kapsam

- **Soru:** karıştırma altındaki taktik İHA sürüsünde yönlendirme. Ürün, bu çalışmada önerilen DESPARETE protokolüdür. Taban protokollerin karıştırma altındaki ölçümü ikinci, bağımsız katkıdır (`01`).
- **Kıyas tabanı:** AODV ve OLSRv2 (K-229) ve Babel (RFC 8966, K-242). Babel, DESPARETE'nin döngüsüzlük çekirdeğiyle aynı aileden (proaktif uzaklık-vektörü, uygulanabilirlik koşulu; v0.4.1'de ve yeni tasarımın yolunda, B4); K-242'nin seçim gerekçesi buydu. Babel bağ kalitesine bakan en güçlü rakiptir.
- **Yön (K-168):** önce gerçekçilik (1:1, kaynaklı taktik sürü; gözlem = gerçek telsiz ve otopilotun verdiği), sonra DESPARETE'nin karıştırma altındaki başarımı. Bir ölçütle gerçekçilik çatışırsa gerçekçi olan seçilir (K-185).
- **Kapsam dışı:** gerçek RF/SDR/uçuş · frekans çevikliği ve çoklu kanal (öncül: çözüm yönlendirmede) · GPSR · derin öğrenme (SWaP) · GPS karıştırması · RTS/CTS · protokol farkında karıştırıcı · içeriden saldırılar (seçici iletim, kara delik, sahte rota; K-230) · ~2 000 s'lik uzun koşu (`12` §5).
- **Negatif sonuç** raporlanır; önceden ilan edilen bir yanlışlanma tetiklenirse sonuç teşhis edilmiş bir negatif sonuçtur.

## 2 · Referans dünya — deneylerin dünyası (`14`, K-169…K-181, K-185…K-188)

- `sim2/kanal/dunya.py::referans_2026()` bütün gerçekçilik anahtarlarını açar. **`Konfig()` varsayılanı eski 1:50 dünyadır** (eski regresyon vakaları onunla birebir). Araçlar dünyayı `kalibrasyon/dunya_secimi` üzerinden seçer (`--dunya referans_2026` ya da `DESPARETE_DUNYA`); bir AST testi bunu zorlar (K-183).
- **Telsiz:**
  - 802.11b DSSS, kanal 6, 22 MHz · EIRP 20 dBm · dipol 2,15 dBi. Çalışma noktası: AB/TR 2,4 GHz sınırındaki telsizin erişim sınırına gerilmiş seyrek ağı (1 Mb/s'te PER %10 yarıçapı 8,9 km; gölgeleme, sönümleme ve yeniden denemeyle etkin bağ ~9–10 km; geçide medyan 2 atlama). Taktik telsiz gücündeki (27–33 dBm) aynı alan yoğun ağdır (derece 32–33, en çok 2 atlama) ve keşifseldir. K-230'un "güç yalnız mesafeyi ölçekler, taktik sürünün ölçekli karşılığı" gerekçesi tutmaz: hızlar, gölgeleme hücresi, yayılım gecikmesi ve yer–hava açıları ölçeklenmez (denetim DD-02, K-242).
  - İşlem kazancı (Eb/N0 = SNR·B/R) · ARF hız uyarlaması 1/2/5,5/11 Mb/s (ns-3) · güce dayalı taşıyıcı dinleme + ED-CCA −76 dBm, 15 µs · yayılım gecikmesi.
  - En çok 7 iletim denemesi (6 yeniden deneme; dot11ShortRetryLimit, K-223) · CW 31/1023 · veri onayı yalnız gönderen çözdüyse (K-115) · veri paketinin IP TTL'i 64 (RFC 1700, ns-3; K-215).
- **Kanal:**
  - Serbest uzay α = 2 · gölgeleme σ 3 dB, hücre 2,5 km · yer–hava kanalı Al-Hourani (banliyö).
  - Rician K 10 dB — **eksen** (K-215): birincil test 10 dB'de; 6 ve 15 dB'de K-259'un biçiminde kısa bir duyarlılık ölçümü (K-260: Babel ve DESPARETE, 1200–1207).
  - Sönümleme durumsuz FIR, referans dünyada blok üreteciyle (K-198); statik kolda bağ başına donuk tek çekim.
- **Sürü:** N = 40 · alan 33 km (K-188) · irtifa 50–300 m · 40–120 km/h (bağımsız ve görev kolları; formasyonda istasyon tutma, ortak transit yok, `14` §3) · dört hareket kolu (statik · bağımsız · görev · formasyon) · kendi konumu GPS/INS 1,5 m CEP.
- **Trafik:** yere toplama birincildir: her düğümden geçide 1 pkt/s × 512 B telemetri + geçitten 4 düğüme 0,25 pkt/s komut (K-126). Eşler arası ana deneye girmez: DESPARETE 6 yalnız geçide yol kurar (K-260). Araç deseni açıkça vermeli (`Konfig` varsayılanı `esler_arasi`).
- **Senaryo eksenleri:** düğüm kaybı (birincil metrikte kohort: doğumda iki ucu yaşayan paketler, K-182) · trafik yoğunluğu · telsiz enerjisi (raporlanır, tasarım ölçütü değil).
- **Ölçüm penceresi:** ısınma 50 s · ölçüm bitişi 320 s (trafik üretimi burada durur) · koşu bitişi 350 s. Duyarlılığı uzun pencereyle ölçüldü (10 Aralık, K-263), ama uzun koşular ~512. saniyede bir simülatör kusuruyla durdu; ölçüm geçersiz. Kusur düzeltildi (K-274, §9); pencere düzeltilmiş kodla yeniden ölçülecek (§10).

## 3 · Tehdit ve birincil hücre

- **Sınıflar:** sürekli · darbeli · reaktif · aldatıcı · taramalı.
- **Aileler:** tekli merkez · cephe hattı · derin sızma · hedef koruma · hava eşlik; her ailede toplam ortalama güç eşit, referans taban 10 W (K-186).
- **Rejim sınırı:** onlarca watt'lık karıştırıcı sürünün tamamını karartır; orada yönlendirme teslimi kurtaramaz. Birincil hücre, etki alanı sürüden küçük "kısmi karıştırma" rejiminde kurulur (`14` §4).
- **Birincil hücre (K-186, K-192):** `formasyon · yere_toplama · derin_sizma · sürekli`, 10 W.
  - Araç yalnız sessizken taşınır; ölçüm penceresinde ~1,3 km yol alır, fiilen merkezdedir.
  - Çizelge: 15 s açık · 15 s sessiz; açıkken 20 W.
  - Sınanan: periyodik açılıp kapanmaya zamansal uyum ve kısmi karıştırmada dolaşma.
- **Hava karıştırıcısı** (1–5 W) sürüyü böldüğü için birincil değil; ana deneye girmez (K-260).

## 4 · Protokolün gördüğü ve yapabildiği

- **Gözlem sözleşmesi (`05`):** protokol yalnız gerçek bir telsizin ve otopilotun verebileceğini görür: RSSI, gürültü, kanal doluluğu, PHY hatası, kulak misafiri çerçeveler, kendi konum/hız. Karıştırıcıyı, gerçek bağ kalitesini ve topolojiyi göremez. Yüzey 30 alan; sızıntı testle kapalı.
- **Kontrol düzlemi (`13`):** protokol çağırmaz, niyet döndürür; her kontrol baytı kanalda ödenir; unicast sonucu ve iletim başarısızlığı kancalarla bildirilir.
- **Bekleme tamponu** simülatördedir; kapasitesi herkes için aynıdır: 64 paket · 30 s, taşmada en eski düşer (ns-3 AODV ile aynı, K-198). Kullanımı protokole bağlıdır: AODV ve DESPARETE rotasız paketi bekletir, OLSRv2 ve Babel bekletmez (RFC'lerinde tampon yok). Bu yüzden `PDR_açık`ın gecikme tavanlı biçimi ikincil metriktir (§7, K-242). Birincil hücrede kapasite bağlamıyor: 256 paket ve 60 s birebir aynı sonucu verdi (K-200, Faz 4'ün rakipleriyle).
- **Uçtan uca kopya (K-231):** protokol gönderdiği paketin eşlerini başka komşulara da yollayabilir (`13` §07). Hedefte ilk varan teslim sayılır; eşlerin yayın süresi veri yüküdür.
- **Kaynak rotası (K-232):** DSR ailesi için paket başlığında ara düğümler; adres başına 4 bayt çerçeveye ve yönlendirme ek yüküne sayılır (`13` §07).
- **Kâhin bilgisi hiçbir protokol kararına girmez.** Kâhinler yalnız ölçüm aleti ve referanstır.
- **Gürültü gözlemi protokol kararına girmez (K-227):** simülatörde anlık ve hatasızdır; gerçek sürücü onu 30 s'de bir, 5 ölçümün ortancasıyla ve kırparak verir (`02` G18). Mimari denetimi okunmasını engeller. Karıştırma kanıtı kanal doluluğu, PHY hatası, MAC sonucu ve RSSI'den kurulur.

## 5 · Taban protokoller — AODV · OLSRv2 · Babel (K-242)

Donmuş: `AODV-k` (K-249; önceki `AODV-j`) · `OLSRv2-b` (K-239) · `Babel-a` (K-249). AODV-k ve Babel K-244 kuyruğunda regresyon, U1 (iki desen), evre kapıları ve G1-P'den geçti. U2–U4 AODV'de daha önce geçti (U3'te "yük yalnız keşifte" beklentisi tutmadı, K-144); OLSRv2 ve Babel'de 9 Aralık'ta: U2 ve U4 birim testiyle (`tests2/test_u2_u4_rakipler.py`), U3 5.7'nin oranlarıyla (K-263).

**Ortak kurallar:**
- Kaynağına sadık kurulur; parametreler RFC ya da makale varsayılanıdır, hiçbiri senaryoya göre ayarlanmaz.
- Her protokol kendi HELLO'sunu kullanır; HELLO aralıkları eşitlenmez (`06` §4.2).
- **Hakem ilkesi (K-244):** RFC'nin MUST ve SHOULD'u uygulanır; RFC açık bir değer ya da yordam veriyorsa o alınır. RFC'nin sustuğu, kendi içinde çeliştiği, seçeneğe ya da MAY'e bıraktığı yerde referans uygulamanın varsayılanı alınır (AODV'de ns-3, OLSRv2'de olsrd2, Babel'de babeld); referans uygulama yapmıyorsa alınmaz. Referans uygulamanın RFC'nin MUST ya da SHOULD'una uymadığı yerde RFC alınır. RFC'de olmayan eklemeleri alınmaz. Rakibi güçlendirir, DESPARETE açısından muhafazakârdır.
- Sapmalar ve modellenmeyen özellikler her protokolün beyan tablosunda gerekçesiyle durur (`protokoller/*_bicim.py`); gerekçesiz sapma düzeltilir.
- Kod `tests2/test_donma.py`ye bağlıdır. Bir dosya değişirse yeni K kaydı, U1 ve regresyon gerekir.

**AODV (RFC 3561), donmuş `AODV-k` (K-243 · K-244 · K-249; önceki `AODV-j`):**
- Kural kural sadakat denetimi K-208 (`arsiv/teshis/aodv_sadakat_2026-09-30/denetim.md`), 42 kurala tamamlandı (K-244, `arsiv/teshis/aodv_sadakat_2026-10-14/denetim.md`). §6.1–§6.6.1 çelişkisinde §6.6.1 (ns-3). ns-3'ün RFC dışı eklemeleri alınmadı.
- Başlangıç durumu −∞ (K-215).
- K-242 (denetim DD-04): yayınlarda U(0, 10 ms) titreşim · §6.2'nin önceki atlama ömrü · MY_ROUTE_TIMEOUT 11,2 s · başarısız keşfin tamponu düşer.
- K-244 (ns-3'ün varsayılanları): her RREQ'te G bayrağı ve yanıt veren ara düğümden hedefe karşılıksız RREP (§6.6.3) · RERR tek öncüle tek-yayın, çok öncüle yayın; (ii)'de veri kaynağına rota varsa tek-yayın (§6.11) · kara liste yalnız RREP başarısızlığında (`iletim_sonucu` ile tür eşlemesi).
- Beyanlı sapmalar: yerel onarım §6.12 (MAY, ns-3'te yok) · RREP-ACK mesajı (tek-yayın RREP'in bağ katmanı onayı aynı tek yönlü bağı sezer, K-194) · TTL yükte · sıra karşılaştırması sarmasız.
- RERR durum (ii) öncül süzmesizdir (RFC'nin süzme cümlesi normatif değil; ns-2/ns-3 ile aynı; K-210).
- RFC'nin kendi kurallarından doğan geçici döngüler protokolün mekanizmasıdır (K-207).

**OLSRv2 (RFC 7181), `OLSRv2-b`:**
- Kapsam: NHDP (RFC 6130) + bağ metriği DAT (RFC 7779); tel biçimi RFC 5444 bayt bayt (RFC 6130 Ek B'nin örnekleri birebir).
- olsrd2 yalnız RFC'nin seçeneğe bıraktığı yerde hakemdir.
- Sadakat denetimi `arsiv/teshis/olsrv2_sadakat_2026-10-11/denetim.md` (K-235, K-236; 61 kural, RFC 5444/5497 tel biçimi, 6130, 7181 ve 7779): gerekçesiz sapma yok. RFC metninin iki iç tutarsızlığı (§18.5'in d2'si, Ek C.7'nin metriği) normatif bağlamla çözüldü.
- Bayrak MPR'leri atlama sayısıyla (§18.4 B), yönlendirme MPR'leri ve rotalar metrikle.
- Bütünlük koruması (RFC 7183) kullanılmaz: tehdit modelinde mesaj sahteciliği yok.
- DAT'ın gelen hızı sabittir (RFC 7779 §8).
- U1 iki desende temiz; evre kapılarını geçti.

**Babel (RFC 8966), gerçekleme K-244 (`protokoller/babel*.py`):**
- Hakem babeld 1.14 (`protokol_kaynaklari/uygulama_kaynaklari/babeld/`). Parametreler Ek B; bağ maliyeti babeld'in ETX'i (Ek A.2.2'nin seçeneği); histerezis Ek A.3, düzgünleştirme yarı ömrü 4 s; tetik eşikleri, IHU sıklığı, yinelemeler, joker istek ve kötüleşmede rota isteği babeld'in varsayılanları.
- Sadakat denetimi 55 kural (`arsiv/teshis/babel_sadakat_2026-10-14/denetim.md`). Giden TLV'ler hedef başına tamponda birleşir (§3.1); yerelde üretilen her sıra isteği bekleyen istekler tablosunda (§3.2.7). babeld'in RFC'den ayrıldığı üç yerde RFC alındı: seçili rotanın aynı router-id'li uygulanamaz güncellemesi (yok sayılır) · uygulanamaz güncellemede sıra isteği (her seferinde) · istek listesinin karşılaştırma yönü.
- Tel biçimi RFC 8966 §4 bayt bayt, IPv4 (AE 1); IPv6 yerine IPv4 beyanlı (simülatörün tek ağ katmanı).
- DESPARETE'yle aynı aileden (uygulanabilirlik koşulu: v0.4.1'de ve yeni tasarımın yolunda, B4); K-242'nin seçim gerekçesi buydu. Bağ kalitesine bakan en güçlü rakiptir.

**U1 — kabul kapısı (K-136, K-137, K-192, K-238):**
- Oran = PDR(protokol) / PDR(ETX kâhini), aynı konfig, tüm koşu PDR'si. Eşik: statik ≥ 0,90 · hareketli ≥ 0,60.
- **U1-U** uygunluk kapısıdır (keşif, çok atlamalı teslim, korunum, kâhin aşılmıyor); kalırsa protokol kabul edilmez.
- **U1-B** başarım bulgusudur: eşik altı hücre ölçümle açıklanır, kusur izleri dışlanır. Kaynağına sadık bir protokolün eşik altı kalması protokolün kendi sınırıdır (K-207).
- **Kâhin aşımı** otomatik ret değildir. Çözünürlükten (R) küçükse kayıt yeter. Büyükse üç kâhinin zarfına bakılır (K-192); kopya gönderen protokolde kopya kuralı uygulanır: yalnız kopyayla teslim edilenler çıkarılınca oran ≤ 1 + R (K-238). İkisi de tutmazsa sızıntı ya da yazılım hatası aranır. Hata araması (sızıntı, sayım, korunum, kimlik) temiz çıkar ve kâhinin fazla kaybı ölçülürse hücre "kâhin bu hücrede üst sınır değil" beyanıyla kayda girer (K-248). Kâhinler bağ bilgisinin referansıdır, tavan değil: kanal modelinden yönlendirir, trafiğin yükünü ve çarpışmaları görmez.

## 6 · DESPARETE

- **Ad (K-255, 30 Kasım):** DESPARETE bir kısaltmadır: *Distance-vector Evidence-based Swarm Protocol for Anti-jamming Routing in Electronic-warfare Tactical Environments* (elektronik harp altındaki taktik ortamlarda karıştırmaya karşı yönlendirme için kanıta dayalı uzaklık-vektörü sürü protokolü).
- **Güncel tasarım `18`de** (24 Kasım'dan beri yeniden tasarım, K-253): protokol baştan, bileşen bileşen ve eksiksiz tasarlanır. Her bileşende sorun ve ölçülmüş kanıt, en az iki seçenek, kararım, eksiksizlik listesine göre kural kâğıdı (`bilesen/`) ve onayım. Tasarım sırasında A/B yapılmaz; bir kararın girdisi eksikse kısa, önceden yazılı bir teşhis ölçümü yapılır. Ölçüm tasarım donduktan sonra, tek büyük ölçümle yapılır (Aşama 4). Değerler, bayraklar ve gözlemin kullanımı tek yerde: `bilesen/00-DIZIN.md`.
- **Hedef ve başarı ölçütü** (`18` §1.1, 24 Kasım): birincil hücrede `PDR_açık`'ta Babel'den en az +0,05; fark-içinde-fark ve mekanizma kapısı; yedi koruma ölçütü (ikizde zarar yok, dayanıklılık hücresi, en kötü tohum, sessiz dönem, gecikmenin p99'u, kontrol payı, yer karıştırıcılı aile). Asıl hüküm ana deneyde, `06`'nın kurallarıyla.
- **Mimari iskelet** (`18` §1.4): yedi bileşen B1–B7; tek yönlü akış ve gözlemlerin sahibine gitmesi; karıştırmaya karşı mekanizmalar ayrı bir katmandır ve tek bayrak grubuyla (`karistirma_katmani`) kapanır; rota durumu ile paket kararı ayrıdır.
- **Bileşen kararları** (`18` §2; kâğıtlar `bilesen/`, hepsi onaylı):
  - B1 komşu ve bağın ölçüsü (24 Kasım): selamın ölçüsü ve verinin kendi ölçüsü, ham ve aynı birimde;
  - B2 karıştırma kanıtı (24–25 Kasım): alıcı ve gönderici birlikte; kurallar önceden yazılı teşhis ölçümüyle seçildi, kanal kilidi kuralı sonuçtan sonra karara bağlandı (`06` §10);
  - B3 bağın durumu (25–26 Kasım): maliyet selamdan, eşikle düşürme yok, veri yalnız güvenlik ağı; karıştırılan bağ son çare;
  - B4 yol (26 Kasım; eki 27 Kasım): uygulanabilirlik koşulu, Babel ailesi; olağan bağlar son çaredekilerden önce; RFC 8966'nın iki SHOULD'u (süre dolmadan istek, tercih edilir uygulanamaz ilanda istek);
  - B5 iletim kararı (27 Kasım): A, tek yol; kopya, sapma ve kurtarma yok. Kurtarma, büyük ölçümde hedef tutmasaydı ilk kaldıraç olacaktı; hedef tuttu (K-254);
  - B6 kontrol iletileri (27 Kasım): Z1, uyarlanır aralık (0,5 → 2 s, olayda 0,5 s);
  - B7 bekletme ve komut (27 Kasım): H1, kısa bekletme (yol yokken atlama başına en çok 1 s); K1, geri iz.

  Bütünlük denetimi (`bilesen/01-BUTUNLUK.md`) ve bağımsız denetim (`../arsiv/denetim/DENETIM-TASARIM-KAPANIS-2026-11-28.md`) 28 Kasım'da kapandı.
- **Donma ve büyük ölçüm** (28 Kasım; `18` Aşama 3 madde 3): yeni tasarım (`18`, `bilesen/`) dondu. Donmadan sonraki değişiklikler `bilesen/00-DIZIN.md`'nin tablosuna yazılır; davranışı değiştirenler onayımla yapılır. Büyük ölçümün beklentisi `../arsiv/teshis/faz5_3_buyuk_olcum_2026-11-28/beklenti.md`: dört hücre (ikiz, birincil, dayanıklılık, cephe hattı); kollar tam sürüm, karıştırma katmanı ve üç alt bayrağı, Babel ve kâhin. Yalnız en önemli parçaların ablasyonu yapılır; genel mekanizmalarınki sonuçtan sonra, gerekirse hedefli.
- **Büyük ölçümün sonucu ve geliştirmenin sonu (30 Kasım, K-254):** ana hedef tuttu (birincilde Babel'den +0,067, 8/8), fark-içinde-fark pozitif, yedi koruma ölçütü tuttu; mekanizma kapısı tutmadı (katman kapalı −0,001). Katmanın payını güçlendirme adımı uygulanmadı; sürüm bu hâliyle 5.7'ye gider. Ana deneyde beklenen hüküm "fark var, karıştırmaya özgü mekanizmaya bağlanamadı"; "karıştırmaya özgü kazanç" iddiası kurulmaz (`../arsiv/teshis/faz5_3_buyuk_olcum_2026-11-28/sonuc.md`).
- **Faz 5.7'nin kapanışı ve donma (1 Aralık, K-256):** DESPARETE 6 dondu (`tests2/test_donma.py`, dokuz dosya). Regresyon (`k255`, 89 vaka), U3 (1,824), U1 (yere toplama: dokuz kâhin aşımı K-192 b ve K-248'le kayıtlı, U1-B temiz), G1ç ve G2ç + G4ç geçti. G1-P'nin M4 maddesinde kayıtlı muafiyet: tespit gecikmesi "yorumlanamaz"; `PDR_açık` ve öteki evre metrikleri etkilenmez (`08` §08; `../arsiv/teshis/faz5_7_kapanis_2026-11-30/sonuc.md`).
- **Özgünlük (K-250 · K-251, 19 Ekim):** DESPARETE özgün bir protokoldür: mevcut bir protokolü alıp üstüne ekleme yaparak yeni protokol diye sunulmaz. Başka protokollerden özellik alınabilir; kaynağı her kâğıdın "Kaynak" bölümünde yazılır. Amacım, protokole çalışma mantığından formüllerine kadar hâkim olmak ve onu kendim üretmek. Faz 5 üç aşamalıdır: (1) mevcut DESPARETE'ye (v0.4.1) tam hâkimiyet · (2) araştırma ve öğrenim · (3) geliştirme (`12` §1.2).
- **Kod:** yeni tasarım `protokoller/desparete6*.py`'dedir (29 Kasım; kabuk `desparete6.py`; ölçüm aletinde beş kol: tam sürüm ve büyük ölçümün dört ablasyon kolu). Önceki iki tasarım karşılaştırma ve kayıt için kodda durur:
  - **5-3'ün ilk tasarımı** (`protokoller/desparete5*.py`): kararları `17` (T-1…T-20), kuralları `arsiv/kural/KK-00…KK-05`; ölçümleri `12` §1.3.
  - **v0.4.1** (`protokoller/desparete.py`): bayrak profili `PROFIL_V02` (yalın) + `SECENEK_V041` (V1 · V5 · V7 · V8 · V10 · V11 komut geri izi); sekiz ablasyon bayrağı; güvenlik değişmezleri bayrakla kapanmaz (K-159…K-172). İlk tasarım taslağı (v0.1, 22 Eylül) bayattır ve arşivdedir: `arsiv/DESPARETE_TASARIM_PAKETI_v0.1_2026-09-22/`. Kod yorumlarındaki `protokol_kaynaklari/DESPARETE_TASARIM_PAKETI/` yolları bu klasörü gösterir.
- **Komutlar:** DESPARETE yalnız geçide giden yolu kurar; komut telemetrinin geri iziyle taşınır (v0.4.1'de V11, 5-3'ün ilk tasarımında `17` T-20, yeni tasarımda B7'nin K1'i); trafik herkes için aynıdır (K-160, K-172).
- **v0.4.1'in ölçümleri** (geliştirme tohumları; Faz 5.0, K-244 kuyruğu ve teşhis (c); ayrıntısı K-228, K-242, K-244): son ölçüm teşhis (c) (16 Kasım, 1003–1010; `arsiv/teshis/faz5_2_rakip_cizgisi_2026-11-15/sonuc.md`): birincil 0,567 · dayanıklılık 0,453 · ikiz 0,785 ↔ Babel 0,663 · 0,554 · 0,930.
- **5-3'ün ölçümleri ve bugünkü yer:** `12` §1 ve §1.3; özeti `18` §1.1 ve §1.3.
- **Faz 5'in planı ve hedefi (K-252):** hedefler en güçlü rakip Babel'e göre yazılır; plan `12` §1.2 (hâkimiyet → araştırma ve öğrenim → geliştirme). K-228 ve K-242'nin mekanizma sırası geçersizdir. 5-3'ün yöntemi 24 Kasım'da değişti (K-253).

## 7 · Ölçüm

- **Metrikler üçlü sunulur:** teslim · gecikme · kontrol yükü; tek metrikle sıralama yok.
- **Birincil metrik `PDR_açık`** (K-222; yalnız telemetri, KR-2 · K-257): karıştırıcının açık dönemlerinde doğan telemetri paketlerinin (İHA'lardan geçide) teslim oranı. Bütün trafik (telemetri + komut) üzerinden aynı oran ön-kayıtlı ikincil metriktir; komutların teslimi betimleyicidir. Pencere PDR'si (ölçüm penceresinde doğan paketler) betimleyicidir.
- **Gecikme tavanlı `PDR_açık`** (ön-kayıtlı ikincil, K-242): birincilin oranı (telemetri, K-257), yalnız tavan içinde teslim edilenler sayılır. Gerekçe: bekletme protokole göre değişir (§4) ve geç gelen telemetrinin sahada değeri azdır. Eşikler (K-246): **ana tavan 5 s** (ArduPilot'un GCS failsafe'i: Copter `FS_GCS_TIMEOUT`, Plane `FS_LONG_TIMEOUT`; MAVLink: 1 Hz heartbeat, 4–5 kaçan mesajda kopma) · duyarlılık **3,5 s** (QGroundControl'ün kopma ilanı) ve **10 s** (PX4 `COM_DL_LOSS_T`). Kaynaklar `protokol_kaynaklari/uygulama_kaynaklari/otopilot/`; sabitler `analiz/satir.py`. Zaman aşımları heartbeat'ler arası boşluğu ölçer; veri yaşı tavanı olarak kullanılması modelleme seçimidir.
- **Gecikme** ortak alt küme üzerinden raporlanır. **Kontrol yükü** bayt ve kanal süresiyle ölçülür; protokolün veri başlığı dâhildir (K-151). Ana ölçü protokolün kendi kontrol yükünün kanal süresi payıdır (kendi iletileri + veri başlığı), MAC onayları hariç; onayların payı ve toplam yanında betimleyici (K-269, `analiz/satir.py::kontrol_paylari`).
- **Evre metrikleri (`08`):** şok derinliği · toparlanma tamlığı · toparlanma süresi · tespit gecikmesi. Hata payı kümelenmeye dayanıklıdır; tespitin boş dağılımı negatif binomdur (K-196). Kapıları geçmeyen protokol kayıtlı muafiyetle etiketlenir (K-239). Sabitleri (ızgara 1 s, pencere 15 s, α 0,05) olduğu gibi kalır; ana deneyde betimleyicidir (K-271).
- **Temas kaybı (betimleyici, K-230, K-272):** her İHA'nın telemetrisinin geçide varış anları arasındaki boşluk (pencerenin iki ucu dâhil) T'yi aşarsa kayıp `boşluk − T`; İHA başına süre, olay yaşayan İHA sayısı, olay sayısı. T ana 5 s, duyarlılık 3,5 ve 10 s (K-246'nın kaynakları; `analiz/satir.py::temas_kaybi`).
- **Kâhinler:** ETX kâhini (U1 paydası) kesin tavan değildir; üst referans üç kâhinin tohum başına zarfıdır (K-110). Kâhin grafiği karıştırıcının açık/sessiz çizelgesini görür (K-195). Kâhin ile protokol arasındaki fark, protokolün gözlem kısıtının bedelidir.
- **Kayıp anatomisi** (`kalibrasyon/kayip_anatomisi.py`): düşüş sebebi × karıştırıcı bölgesi (alıcıda) × açık/sessiz evre × bağ kalitesi bandı; Faz 5 hedefleri buradan çıkar. Bölge anlık güçle ve etki alanıyla (karıştırıcı açık olsaydı alınacak ortalama güç) okunur (K-202).
- **Çözünürlük:** eşleştirilmiş R = 0,0126 (K-224; birincil hücre, yakınsamış kâhin, 50 s'lik kısa pencere kesiti). Ana deneyin penceresinde çözünürlük δ'nın kendisidir (K-262): taban protokollerin eşli farkından, tam pencerede, n = 40 için; ölçülen değeri 0,0326 (9 Aralık). DUYARSIZ hükümleri δ'ya karşı yeniden okunur; |Δ| < δ olan DUYARSIZ kalır, aşan tam pencerede yeniden ölçülür ya da kapsam ilanına gider. Parametrelerin etkileri kısa pencerede ölçüldü; sınır olarak yazılır.

## 8 · Deney tasarımı ve istatistik (`06`)

- **Tohumlar** (`06` §2 tek kaynak): ana deney **2000–2039** (40 tohum) mühürden önce hiçbir protokolle koşulmaz. Geri kalan tohumlar geliştirme ve kalibrasyon içindir: U1 1000–1002 · Faz 5 1003–1010 · R 1000–1039 · duyarlılık 1000–1019 · δ gürültüsü 1100–1119 · iki kapsam duyarlılığı ve sönümlemenin duyarlılığı 1200–1207 (K-259, K-260).
- **Aileler:**
  - 1 · karakterizasyon (taban protokoller; tek hipotez H1.1, birincil hücrenin ve ikizinin verisiyle, ek hücre yok; H1.2 ve H1.3 gelecek çalışma, K-258; testi AODV ↔ OLSRv2 ve AODV ↔ Babel, Holm m = 2, eşik δ_DiD, mekanizma betimleyici, K-270);
  - 2 · üstünlük (H2.x: DESPARETE ↔ her rakip, birincil hücrede `PDR_açık`, çift yönlü eşleştirilmiş Wilcoxon, Holm aile içinde; üç rakip eşit rolde, m = 3, KR-3 · K-247);
  - 3 · mekanizma: yalnız mekanizma kapısının kolu (`karistirma_katmani` kapalı), birincil hücre, 40 tohum, tek test (`06` §5.3, K-267); katmanın alt bayrakları ana deneyde koşulmaz, geliştirme ablasyonları betimleyici.
- **İkincil testler (K-222):** karıştırıcısız ikiz hücreyle fark-içinde-fark · dayanıklılık hücresi (10 s açık · 20 s sessiz).
- **Eşik:** δ = 2·SD_ref/√n; SD_ref taban protokol çiftlerinin en gürültülüsünden. DESPARETE'nin hiçbir koşusu δ'ya girmez. Fark-içinde-farkın eşiği δ_DiD = √2 · δ (K-261). δ yalnız birincil hücrede ölçülür: AODV · OLSRv2 · Babel × 1100–1119 (beklenti `../arsiv/teshis/faz6_delta_2026-12-08/beklenti.md`). **Ölçüldü (9 Aralık):** δ = 0,0326 (SD_ref 0,103, OLSRv2 − Babel), δ_DiD = 0,0461; MDE₈₀ 0,0365, tohum kuralı tetiklenmedi (`../arsiv/teshis/faz6_delta_2026-12-08/sonuc.md`).
- **Tasarım hedefi ve tohum sayısı (K-266, 9 Aralık):** Δ_hedef = 0,05 ve n = 40 referans dünyada yeniden değerlendirildi ve kaldı: MDE₈₀ 0,0365 < 0,05 (tohum kuralı tetiklenmedi), 0,05'te güç 0,95; taban aileleri arasındaki en küçük fark 0,110. Hedef hükme girmez (K-264): deneyin büyüklüğünü denetler ve hükmün yanında betimleyici yazılır.
- **Kâhin ve ana deneyin büyüklüğü (K-275, 10 Aralık):** kâhin (ETX) ana deneyde yalnız birincil hücrede, 40 tohum, betimleyici referans; hiçbir teste girmez. Ana deney 560 koşu: birincil 5 kol (dört protokol ve kâhin) · ikiz 4 · dayanıklılık 4 · kapı kolu 1; hepsi × 40.
- **Ön-kaydın dört ayrıntısı (K-276, 10 Aralık; `06` §0.4.7):** kapı geçer = Wilcoxon p < 0,05 ve ortalama (tam − kapalı) > 0, büyüklük eşiği yok · dayanıklılık hücresinin testi H2.x'in hesabı (Holm üç rakip, δ), kapı sorulmaz · ulaşılan güç §0.4.3'ün yöntemiyle δ'da ve 0,05'te (fark-içinde-farkta ve H1.1'de δ_DiD'de) · gecikmenin kesişim oranı ortak teslim / iki kolun teslimlerinin birleşimi.
- **Güven aralığı (K-268, 9 Aralık):** %95, eşli farkların yüzdelik bootstrap'ı (10 000 yeniden örnekleme, sabit tohum; K-184'ten beri kodda), bütün karşılaştırmalarda aynı (`06` §7).
- **Durdurma kuralı (K-270, 9 Aralık):** sabit örneklem: 40 tohum bir kez; ara analiz yok, sonuca göre tohum eklenmez ya da çıkarılmaz; parçalar arasında yalnız geçerlik denetimi; geçersiz koşu yeniden koşulmaz, tohumu eşleriyle birlikte düşer ve raporlanır (`06` §7).
- **"Üstün"** = Holm'dan sonra p < 0,05 **ve** fark ≥ δ **ve** mekanizma kapısı: karıştırmaya özgü mekanizmalar kapatılınca `PDR_açık` anlamlı düşmeli (K-153, K-222). Kapıya karıştırmaya karşı tasarlanan mekanizmalar girer, her zaman açık olsalar bile; amaç ölçmeden önce yazılır. Genel katkıları ikiz hücredeki geliştirme ablasyonuyla beyan edilir (K-247). **Dört hüküm** (`06` §0.4.6, K-264): üstün · fark var, karıştırmaya özgü mekanizmaya bağlanamadı (sayısal şartlar var, kapı geçmez) · aşağı · ayırt edilemedi. Eşik δ'dır; 0,05 tasarım hedefidir, hükmün yanında betimleyici yazılır (farkın 0,05'e göre yeri ve güven aralığı).
- **"Karıştırmaya özgü kazanç"** ancak ayrıca fark-içinde-fark anlamlı pozitifse söylenir (`06` §0.4.5).
- **İki kapsam seçiminin duyarlılığı (K-259, Faz 6):** düğüm sayısı 20 · 60 ve alımda ek kayıp 6 · 12 dB (`ek_alim_kaybi_db`; gövde gölgelemesinin ve anten yöneliminin temsili, bağ ~yarı ve ~dörtte bir). Her ayarda alan K-188'in ölçütüyle, karıştırıcının gücü derin sızmada ρ ≈ 0,173'e göre yeniden seçilir. Babel ve DESPARETE, birincil hücre, 1200–1207; ölçü `PDR_açık` (telemetri), DESPARETE − Babel eşli farkı. Okuma betimleyicidir, hüküm vermez; "üstün" yalnız ana deneyindir (beklenti `../arsiv/teshis/faz6_duyarlilik_2026-12-02/beklenti.md`). **Sonuç (8 Aralık):** referans +0,007 (3/8) kayboldu; N20 +0,041, N60 +0,053, K6 +0,080, K12 +0,107 sürdü (7/8–8/8). Geliştirme tohumlarındaki fark yeni tohumlarda yinelenmedi (`../arsiv/teshis/faz6_duyarlilik_2026-12-02/sonuc.md` §3.4, §4).
- **Sönümlemenin duyarlılığı (K-260, Faz 6):** Rician K 6 ve 15 dB; Babel ve DESPARETE, birincil hücre, 1200–1207. 10 dB'lik referans K-259'un referans koşularıdır. Okuma K-259'un kuralıyla, betimleyici (beklenti `../arsiv/teshis/faz6_rician_2026-12-08/beklenti.md`). **Sonuç (8 Aralık):** 6 dB +0,043 (7/8), 15 dB +0,038 (6/8) sürdü (`../arsiv/teshis/faz6_rician_2026-12-08/sonuc.md`).
- **Mühür** Faz 6'nın sonunda (`12` §1; tarihi mühürde yazılır): hipotezler, eşik değerleri, parametreler, tohum sayısı (güç analiziyle), birincil metrik. Mühürden önce kapanması gerekenler `06` §9'da.

## 9 · Yazılım altyapısı

- **Rastgelelik:** durum tutan kaynaklar ayrı sıralı akışlardadır; kanal rastgeleliği protokolden bağımsız hash alanlarındadır. Aynı tohumda her protokol aynı dünyayı görür (eşleştirme yapısal).
- **Geri çekilmenin slot sayımı (K-274, 10 Aralık):** geçen slot `floor(boş süre / slot + pay)`, pay `max(1e-9, 0,6 · ULP(t) / slot)`. Eski sabit pay (1e-9 slot) 256 s'den sonra bekleyişlerin yaklaşık onda birinde bir slot eksik saydırıyor, 512 s'den sonra düğümü kilitliyordu (K-263'ün pencere eki). 256 s'ye kadar davranış birebir (`tests2/test_slot_sayimi.py`); standart penceredeki etkisi ölçülecek (`../arsiv/teshis/faz6_slot_duzeltme_2026-12-10/`).
- **Korunum:** `üretilen = teslim + düşen + kuyrukta + uçuşta` her koşuda denetlenir (kopyada `13` §07); düşme sebepleri kapalı kümedir.
- **Köken defteri** (`sim2/yapilandirma/kokenler.py`, K-203): her parametre sekiz kovadan birindedir: TÜRETİLMİŞ · ÖLÇÜLMÜŞ · KAYNAK · DUYARSIZ · TEDAVİ · KOL TANIMI · DÜNYA TANIMI · SINANMAMIŞ. Gerekçeler referans dünyanın değerini anlatır. Mühürden önce SINANMAMIŞ = 0 ve duyarlılık borcu boş olmalı (ya da eksen/kapsam ilanı).
  - **DÜNYA TANIMI:** onaylanmış referans dünya tanımları ve birincil hücre (33 km, N 40, 40–120 km/h, 10 W …). Projenin kapsamıdır, duyarlılık borcu taşımaz.
  - **Sayımın tek yeri burasıdır.** Bugün **SINANMAMIŞ 3**: pencere üçlüsü (Faz 6; uzun pencere ölçümü 10 Aralık'ta simülatör kusuru yüzünden geçersiz çıktı, K-263'ün eki; kusur düzeltildi, düzeltilmiş kodla yeniden ölçülecek, K-274) · duyarlılık borcu 0. `rssi_olcum_sigma_db` (2 dB) ve `gps_dikey_sigma_m` (2 m) kaynaksızdır ve DUYARSIZ'a döndü (K-273, 10 Aralık): ana deneyin dört protokolünün hiçbiri bu alanları okumuyor, iki değer iki katına çıkınca dört protokolün satırı birebir aynı kalıyor (`tests2/test_donma.py`); okumayı mimari denetimi ana deneyin protokollerinde denetler (D17).
  - **DUYARSIZ 11** (ölçülen |Δ| defterde; ana deneyin penceresindeki okuması δ'ya karşı, K-262: en büyük |Δ| 0,0118 < δ 0,0326, dokuzu da kalır, 9 Aralık; K-273'ün iki kaydında |Δ| = 0, iz birebir, 10 Aralık; koşullu üç kaydı ölçüldü, K-263, 9 Aralık: kuyruk kapasitesi ve saat ofseti dört protokolde DUYARSIZ ya da BAĞLAMIYOR, saat sapması DESPARETE 6'da DUYARLI → kapsam ilanı, K-265: DÜNYA TANIMI'na geçer, kısa penceredeki duyarlılığı raporda; defter mühürden önce güncellenir) · `gm_hiz_sigma_ms` DUYARLI → DÜNYA TANIMI, ölçülen duyarlılığı raporda (K-225) · Rician K eksen (§2).
  - **Kapsam ilanı 13** (K-204, K-215, K-222): darbeli · reaktif · taramalı sabitleri, tekli merkezin konumu, hava eşlik hızı, görev müfreze sayısı, GM eğimi, görev kolu jitter'ı. Birincil hücrenin kod yoluna girmezler; o kolların sonucu bu değerlere koşulludur; rapor kapsam bölümünde yazılır.
  - **Kaynaksız DÜNYA TANIMI'lar** (ölçülen duyarlılıklarıyla raporda): gölgeleme hücresi · CBR titreşimi · istasyon tutma (K-220) · formasyon manevra gürültüsü (K-225) · komut akış sayısı (K-223).
  - **KAYNAK'a bağlananlar:** TTL 64 · kâhinin beacon'ı = AODV HELLO (84 B, 1 s) (K-215). Kâhinin sönümleme örneği 48 (K-215; 12 ve 24 örnekte plato ölçülmüştü, 96 ölçülmedi: beyan, K-263). Yer–hava ortamı banliyö; kaynakta açık arazi yok, başka ortam ölçülmedi (beyan, K-263). Uzun bağlarda ACK zaman aşımı yayılım gecikmesiyle genişletildi, zaman dilimi ve kapsama sınıfı standart kaldı; duyarlılığı ölçülmedi (beyan, K-263).
- **Sonuç satırı** kendi konfigini, kimliğini (kod özetleri dâhil), kapsam sınırlarını ve metrikleri yeniden üretecek ham veriyi taşır.
- **Regresyon** (`kalibrasyon/regresyon_satirlari.py`, taban `k259`, 89 vaka, 2 Aralık, K-259'un ek kayıp ayarından sonra; önceki `k257`, KR-2'nin ölçüm aracı, K-257) ve **mimari denetimi** davranış değiştiren her simülatör değişikliğinden sonra koşulur.

## 10 · Açık kararlar

| konu | gereken | ne zaman |
|---|---|---|
| pencere üçlüsü (ısınma · ölçüm bitişi · koşu bitişi): koşu uzunluğundan bağımsızlık, birincil hücrede, DESPARETE ve Babel (K-263). Trafik ölçüm bitişinde durduğu için uzun bekleyişli protokolde son doğumlar boşalan ağda teslim edilir (K-239) | ölçüldü 10 Aralık; okuma betiği BAĞIMSIZ bastı ama uzun koşular ~512. saniyede durdu (aşağıdaki kusur), ölçüm geçersiz (K-263'ün eki). Düzeltilmiş kodla, K-263'ün okuma kuralıyla yeniden ölçülecek (K-274; beklenti `../arsiv/teshis/faz6_slot_duzeltme_2026-12-10/beklenti.md`) | Faz 6 |
| geri çekilmenin slot sayımı kusuru (K-263'ün eki): kayan nokta payı saatin çözünürlüğünün altında kalıyordu; 256 s'den sonra bekleyişlerin yaklaşık onda biri bir slot uzun, 512 s'den sonra düğüm hiç gönderemiyordu. Standart koşularda (350 s) bir slotluk sapma 256–350 s'de vardı | karar verildi (K-274): düzeltildi (§9). Regresyon `k259 ↔ k274` ve standart penceredeki etkisi ölçülecek (DUYARSIZ kuralı, eşik δ); DUYARLI çıkarsa hangi ölçümün yineleneceği kararı | mühürden önce |
| mühürün zaman kanıtı ve yeniden üretilebilirlik paketi (K-242; 14 Ekim denetiminin DD-15 ve DD-16'sı; 10 Aralık'ta izden düştüğü görüldü) | yöntem: sürüm sabitleyen dosya, temiz klondan yeniden üretimin tarifi, sonuç dosyalarının SHA-256 manifesti, mühür commit'ine etiket ve harici zaman damgası (denetimin önerisi; `arsiv/denetim/DENETIM-RAPORU-2026-10-14.md`) | mühürden önce |
