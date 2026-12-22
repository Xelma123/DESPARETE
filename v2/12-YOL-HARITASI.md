# 12 · DURUM VE YOL HARİTASI

> Projenin durumu ve planı yalnız burada tutulur; başka belgeler buraya atıf verir. Güncel: 22 Aralık 2026. Kararlar `04`, tarihçe `kayit/KARAR-GUNLUGU.md`. İş iş kayıtlar önceki sürümlerde: ana deney ve Faz 6 `arsiv/12-YOL-HARITASI-2026-12-22.md`, Faz 5 ve Faz 4b `arsiv/12-YOL-HARITASI-2026-12-10.md` ve `arsiv/12-YOL-HARITASI-2026-11-29.md`.

## 1 · Nerede duruyoruz

| | |
|---|---|
| **faz** | **7 · Yazım.** Ön-kayıt 14 Aralık'ta mühürlendi (K-279); ana deney 19 Aralık'ta bitti ve 21 Aralık'ta bir kez analiz edildi. Geride yalnız rapor kaldı |
| **sıradaki iş** | raporun kalan adımları, sırayla (`rapor/00-PLAN.md` §2; klasör git dışı). Ayrıca ana deneyin sonuç dosyaları (183 MB, `arsiv/teshis/faz7_ana_deney_2026-12-14/kopya/ciktilar2/ana_deney/`, git dışı) ayrı bir yere yedeklenir (K-278) |
| ana deney | 560 koşu, 15 Aralık 06:07 – 19 Aralık 04:43, 94,6 saat, 8 işçi; hepsi geçerli, hata kaydı yok, hiçbir tohum düşmedi. Rapor `arsiv/teshis/faz7_ana_deney_2026-12-14/analiz.md`, sayılar `analiz.json`, sonuç dosyalarının SHA-256 listesi `sonuclar_sha256.txt` |
| DESPARETE | DESPARETE 6, 1 Aralık'ta dondu (K-256; `tests2/test_donma.py`) ve değişmez. Tasarım `18` ve `bilesen/`, kod `protokoller/desparete6*.py` |
| karşılaştırma protokolleri | `AODV-k` · `OLSRv2-b` · `Babel-a` (K-242), üçü donmuş (K-239, K-249) |
| simülatör | referans dünya (`14`); son davranış değişikliği K-274 (10 Aralık). Ana deney mühür commit'inin (`cd173c1`) dondurulmuş kopyasından koştu |
| doğrulama | tam takım 1398 test (14 Aralık, mühürlenen kod) · regresyon tabanı `k278`, 89 vaka · mimari denetimi ihlalsiz · köken defterinde SINANMAMIŞ 0 (`04` §9) |
| takvim | resmî son başvuru 4 Ocak 2027, 17:30 |

### 1.1 · Ana deneyin sonucu

Birincil ölçü `PDR_açık`: karıştırıcının açık dönemlerinde doğan telemetrinin teslim oranı, 40 tohumun ortalaması.

| kol | birincil | karıştırıcısız ikiz | dayanıklılık |
|---|---|---|---|
| AODV | 0,456 | 0,550 | 0,437 |
| OLSRv2 | 0,563 | 0,832 | 0,517 |
| Babel | 0,738 | 0,935 | 0,667 |
| DESPARETE | 0,768 | 0,954 | 0,690 |
| DESPARETE, katman kapalı | 0,770 | — | — |
| kâhin | 0,808 | — | — |

Raporda hipotezler H₁–H₅ diye anılır; ön-kayıttaki karşılıkları ve hükümleri:

| rapor | ön-kayıt (`06`) | sonuç (DESPARETE − karşılaştırılan) | hüküm |
|---|---|---|---|
| H₁ ana karşılaştırma | H2.a–c, δ = 0,0326 | AODV +0,311 [0,294; 0,328] · OLSRv2 +0,205 [0,188; 0,224] · Babel +0,030 [0,015; 0,046] | AODV ve OLSRv2: fark var, karıştırmaya özgü mekanizmaya bağlanamadı · Babel: ayırt edilemedi (p 0,0004, δ'nın altında) |
| H₂ fark-içinde-fark | §0.4.5, δ_DiD = 0,0461 | AODV −0,092 · OLSRv2 +0,083 · Babel +0,011 | AODV: ters yönde · OLSRv2: lehine · Babel: ayırt edilemedi |
| H₃ dayanıklılık | §0.4.7, δ | AODV +0,253 · OLSRv2 +0,174 · Babel +0,023 | AODV ve OLSRv2: lehine · Babel: ayırt edilemedi |
| H₄ karşılaştırma protokollerinin kaybı | H1.1, δ_DiD | kayıp: AODV 0,094 · Babel 0,197 · OLSRv2 0,269 | tuttu |
| H₅ mekanizma kapısı | §5.3 | tam − katman kapalı −0,002 [−0,008; 0,004], p 0,91 | geçmedi |

"Üstün" ve "karıştırmaya özgü kazanç" hiçbir karşılaştırma protokolü için söylenmez.

### 1.2 · Çalışma kuralı

Bir işe, geride yarım iş ve bayat belge bırakmadan geçilir; işler sırayla yürür.

## 2 · Fazlar

| faz | iş | bitişi |
|---|---|---|
| 0 | referans dünya (K-169) | 25 Eylül |
| 1–3 | simülatörün gerçekçiliği, gözlem sözleşmesi, senaryo eksenleri (K-171 … K-182) | 26 Eylül |
| 4 | yeniden kalibrasyon ve doğrulama (K-221) | 8 Ekim |
| 4b | karşılaştırma protokolleri: `AODV-k`, `OLSRv2-b`, `Babel-a` (K-250) | 19 Ekim |
| 5 | DESPARETE: tasarım, kod, büyük geliştirme ölçümü, donma (K-256) | 1 Aralık |
| 6 | ön-kayıt, duyarlılık ölçümleri ve mühür (K-257 … K-279) | 14 Aralık |
| **7** | **ana deney (bitti) ve yazım (sürüyor)** | — |

Yazımdan sonra: simülasyonun görselleştirilmesi (isteğe bağlı) ve jüri sorularına hazırlık.

## 3 · Hesap bütçesi

Ana deneyde ölçülen koşu süreleri (350 s'lik koşu, 8 işçi, 40 koşunun ortalaması; `arsiv/teshis/faz7_ana_deney_2026-12-14/kosum.txt`), dakika:

| kol | birincil | ikiz | dayanıklılık |
|---|---|---|---|
| AODV | 147 | 158 | 160 |
| Babel | 82 | 62 | 74 |
| DESPARETE | 64 | 44 | 62 |
| DESPARETE, katman kapalı | 51 | — | — |
| OLSRv2 | 64 | 55 | 63 |
| kâhin | 46 | — | — |

Test takımı ~20 dakika, 89 vakalık regresyon 1–1,5 saat sürer. Önceki ölçümlerin süreleri `arsiv/12-YOL-HARITASI-2026-12-22.md` §3'te.

## 4 · Riskler

- **Tek makine:** ana deneyin ham sonuçları yalnız bu bilgisayarda; yedeklenmeden silinmez, taşınmaz. Git'te özet listesi ve analiz durur.
- **Hedef tutmadı:** Babel'e karşı fark δ'yı geçmedi ve mekanizma kapısı tutmadı (§1.1). Sonuç ön-kaydın hükümleriyle, olduğu gibi raporlanır (`06` §0.4.6).
- **Mühür:** ön-kayıt değişmez. Mühürden sonra bir değişiklik gerekirse `06` §10'a tarihiyle yazılır ve ilgili hipotez keşifsel etiketlenir.
- **Rapor:** 20 sayfa kesin sınırdır; kaynağıyla karşılaştırılmamış cümle raporda kalmaz.

## 5 · Gelecek çalışma olarak beyan edilecekler

Komutların yönlendirilmesi · iki geçit · ~2 000 s'lik uzun koşu · protokol farkında karıştırıcı · GPS karıştırması ve aldatması · RTS/CTS · OFDM telsizler · derin öğrenme · GPSR · gerçek RF/SDR/uçuş testi · karıştırıcı gücünün taranması ve aynı ortalama güçte darbeli ↔ sürekli karşılaştırma (Aile 1'in H1.2 ve H1.3'ü, K-258) · eşler arası trafik ve hava karıştırıcısı (K-260) · DESPARETE'nin farklı kristal sapmasındaki davranışı (K-265).
