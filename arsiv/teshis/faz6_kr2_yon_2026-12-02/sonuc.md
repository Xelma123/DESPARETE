# Faz 6 · KR-2'nin gerçeklemesi: birincil metrik yalnız telemetri — sonuç

> 2 Aralık 2026 · ölçüt `beklenti.md` (commit `7c314af`, kodlamadan önce) · kod `5c15d9b` · koşu `kosu.sh`, saatleri `zaman.txt`: kopya 17:09:03 (HEAD `5c15d9b`, 185 dosya birebir, `kopya_ozet.txt`) · üretim 17:09:17–18:24:09 · mimari, karşılaştırma ve S2 18:24:09–18:24:20 · tam takım kopyada 18:24:20–18:39:48, asıl çalışma ağacında yeniden (§1 S3). Sonuçtan sonra görülenler §3'tedir ve karar girdisi değildir.

## 0 · Geçerlilik

Üretimde 89 vakanın 89'u geçerli (paket sayımı tuttu), hata 0, süre 74,8 dk (`uret.txt`). Yeni taban `ciktilar2/regresyon/k257.jsonl`, 89 satır:
- 66'sı eşler arası desen: yeni ham alanlar `None`;
- 23'ü yere toplama: 39 telemetri ve 4 komut akışı; `dogum_akis_kimlikleri` her satırda `dogum_s` ile aynı uzunlukta.

## 1 · Sorular

- **S1 · Davranış değişmedi mi? ✓** `karsilastir k255 k257 --izin …` (`karsilastir.txt`), çıkış 0: **89/89 bulgusuz**, "BİREBİR (izinli farklar dışında)".
  - Kod kimliği (beklenen sınıf): `arac_hash`, `kosu_kimligi`, `calisma_kimligi`, `zaman_damgasi_utc` 89 vakada; `protokol_hash` 12 vakada (sebebi §3.2).
  - İzinli farklar yalnız ilan edilen alanlarda:
    - `ham.dogum_akis_kimlikleri` 89 vakada;
    - `ham.akis_siniflari` 66 vakada (eşler arası, `None`) ve `.telemetri` ile `.komut` 23 vakada (yere toplama);
    - `metrikler.pdr_acik_telemetri`, `pdr_acik_komut`, `pdr_sessiz_telemetri`, `pdr_sessiz_komut` ve `_n`'leri 1 vakada.
  - Eski hiçbir alan değişmedi: metrikler, sayaçlar, ham listeler ve köken kovaları birebir. `ortam.platform` izin listesindeydi, farklı çıkmadı (iki dosyada `Windows-10-10.0.26300-SP0`).
- **S2 · İki gerçekleme tutuyor mu? ✓ (tek satırda)** `s2_denetim.py` (`s2.txt`), çıkış 0: denetlenen 1 satır, eşitsizlik 0.
  - Satır `u-birincil-evre-en_guvenilir_kahin`: formasyon, sürekli karıştırıcı, ETX kâhini, tohum 1003; pencere 10–100 s, karıştırıcı 40 s'de açılır.
  - Satırdaki `pdr_acik_telemetri` ile `analiz/satir.py::donem_pdr(…, sinif="telemetri")` tam eşit (`ham_denetimi`; açık ve sessiz dönem, iki sınıf).
  - Açık ve sessiz dönemde telemetrinin ve komutun doğan ve teslim sayılarının toplamı bütün trafiğinkine eşit.
  - Değerler: bütün trafik 0,73645 · telemetri 0,73612 · komut 0,75 (28 paket).
- **S3 · Testler:**
  - Mimari denetimi ihlalsiz (`mimari.txt`; 8 bilgi notu; SINANMAMIŞ 5, bugünkü sayım).
  - Tam takım, dondurulmuş kopyada (`tam_takim.txt`, çıkış 1): **1331 passed, 5 failed**. Beşi de `FileNotFoundError`: kopyada olmayan iki dosya.
    - `v2/bilesen/00-DIZIN.md` → `tests2/test_desparete6_bicim.py::test_degerler_dizinin_tablosuyla_birebir`;
    - `arsiv/teshis/faz5_3_b2_isaretler_2026-11-24/isaret.py` → `tests2/test_desparete6_kanit.py::test_17_olculen_kuralla_esdegerlik` (dört hücre).

    Dondurma aracı yalnız kodu kopyalar; bu iki test bir belgeyi ve bir teşhis dosyasını okur.
  - Tam takım, asıl çalışma ağacında yeniden (`tam_takim_ana.txt`; `zaman.txt`: 18:42:08–18:59:04, çıkış 0): **1336 passed** (16 dk 54 s). Bu sayı K-256'nın 1330 testi ile KR-2'nin 6 yeni testidir; kopyada kalan beş test burada geçti. Kod kopyayla aynıdır: `5c15d9b`'den bu yana `sim2/`, `protokoller/`, `kalibrasyon/`, `analiz/` ve `tests2/`'de fark yok. Çalışma ağacındaki değişiklikler yalnız belgelerde; testlerin okuduğu tek belge (`v2/bilesen/00-DIZIN.md`) donmuştur ve değişmedi.

## 2 · Öngörülerle karşılaştırma

| öngörü (beklenti §4) | ölçülen | |
|---|---|---|
| S1: 89/89 vakada eski alanlar birebir; farklar yalnız ilan edilen alanlarda | 89/89; farklar yalnız yeni alanlarda ve kod kimliğinde | ✓ |
| S2: bütün çizelgeli yere toplama vakalarında tam eşitlik | matristeki tek çizelgeli yere toplama vakasında tam eşitlik | ✓ (1 satır, §3.1) |
| büyüklük: \|`pdr_acik_telemetri` − `pdr_acik`\| ≤ 0,02 | −0,0003 | ✓ |
| komutun kendi oranı az paketle dalgalı | 0,75, 28 paketle | — |
| S3: yeni testler ve tam takım geçer; mimari denetiminde ihlal yok | tam takım asıl ağaçta 1336 passed; mimari ihlalsiz | ✓ (kopyada 5 test ortamdan kaldı, §3.3) |
| süre: üretim ~1 sa 15 dk · karşılaştırma birkaç saniye · tam takım ~16 dk | 74,8 dk · 2 s · 15 dk 28 s (kopyada), 16 dk 54 s (asıl ağaçta) | ✓ |

## 3 · Kuraldan sonra görülenler (karar girdisi değil)

1. **S2'nin kapsamı tek satırdır.**
   - Beklenti S2'de örnek olarak `u-birincil-desparete6`'yı da saydı; o vaka çizelgeli evre yolunu sınamıyor.
   - Birincil hücrenin regresyon vakaları kısa penceredir: ölçüm 10–40 s, karıştırıcı 5 s'de açılır. Açılma anı pencerenin dışında olduğu için bu vakalarda evre metrikleri ve sınıf başına dönem oranları hesaplanmaz (`metrikler.evre_cizelge_s` boş). Çizelgeli evre yolunu yalnız `u-birincil-evre-en_guvenilir_kahin` sınar (`kalibrasyon/regresyon_satirlari.py`, denetim D-13 notu).
   - Örnek, vakanın tanımı okunmadan yazılmıştı.
   - İki gerçeklemenin gerçek satırlarda daha geniş denetimi iki kapsam duyarlılığının 80 koşusunda yapılır: onun geçerlilik şartı aynı kuraldır (`arsiv/teshis/faz6_duyarlilik_2026-12-02/beklenti.md` §6).
2. **12 vakada `protokol_hash` farkı.**
   - Hepsi kâhin vakasıdır (ETX kâhini ve en kısa yol kâhini).
   - Protokolün kod özeti, sınıfı bir paketteyse paketin tamamını özetler (`sim2/kosum/sonuc.py::_protokol_parmak_izi`); kâhinler `kalibrasyon/` paketindedir.
   - `k255`'in kopyasından (`120ce15`) bu yana `kalibrasyon/`'da üç dosya değişti: `aodv_uygunluk.py` ve `evre_metrikleri_kapilari.py` (`e0b3438`, K-256), `kayip_anatomisi.py` (`5c15d9b`).
   - Fark beklentinin "kodun özeti" iznine girer. Protokol dosyalarının hiçbiri değişmedi: `git diff 120ce15 5c15d9b -- protokoller/` boş; `sim2/`'de yalnız ölçüm katmanının dört dosyası değişti (`olcum/paket_defteri.py`, `olcum/evre.py`, `olcum/metrikler.py`, `kosum/sonuc.py`).
3. **Tam takımın yeri.** Koşu betiği tam takımı kopyanın içinde koşturdu; önceki kapanışta (K-256, 1330 passed) takım asıl ağaçta koşmuştu. Sonraki koşu betiklerinde tam takım asıl ağaçta koşulur, kod kopyayla aynıyken.
4. **`ortam.platform`:** betiğin izin listesine beklentide ilan edilmeden konmuştu (K-256'nın emsali). İki dosyada aynı olduğu için kullanılmadı.

## 4 · Hüküm

S1, S2 ve S3 tuttu: regresyon birebir, iki gerçekleme tam eşit, mimari denetimi temiz, tam takım 1336 passed. Ölçüm aracının değişikliği simülasyonun davranışını değiştirmedi. Birincil metrik artık telemetriden, iki gerçeklemeyle hesaplanır: satırın sınıf başına dönem oranı ve ham listeden `analiz/satir.py`. **Geçerli regresyon tabanı `k257` (89 vaka).** Sıradaki iş K-259'un ek kayıp ayarı (beklenti `arsiv/teshis/faz6_duyarlilik_2026-12-02/beklenti.md`).
