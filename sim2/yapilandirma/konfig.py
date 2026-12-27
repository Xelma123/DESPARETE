"""Konfigürasyon: bir koşuyu belirleyen bütün alanlar.

Bu nesnede olmayan hiçbir şey koşunun davranışını etkilemez; her deney kolu bir
alan değişikliğidir.

Alanların varsayılanı eski 1:50 dünyadır ve regresyonun eski vakaları için
korunur. Deneyler referans dünyada koşar (`kanal/dunya.py::referans_2026`,
`v2/14`). Her alanın referans dünyadaki değerinin gerekçesi `kokenler.py`dedir;
buradaki yorumlar alanın ne olduğunu söyler.

Çerçeve süresi `kanal/cerceve.py`de, kutu nesnesi `dunya/yerlesim.py`dedir.
"""

from __future__ import annotations

import dataclasses as _dc
import math
from dataclasses import asdict, dataclass
from typing import Any, ClassVar

from sim2.cekirdek.degismezler import DegismezHatasi as _DegismezHatasi
from sim2.cekirdek.degismezler import dogrula
from sim2.yapilandirma import kokenler as _kokenler
from sim2.yapilandirma.senaryolar import (
    KARISTIRICI_GUCU_DBM, SENARYOLAR, TEHDIT_SENARYOLARI, TRAFIK_DESENLERI,
    UYGULANMAMIS_KARISTIRICI)

__all__ = ["Konfig", "HENUZ_OKUNMAYAN"]


# 802.11b DSSS kanalının gürültü bandı, işlem kazancının paydası (G1, G2: 11
# Mchip/s Barker, 22 MHz kanal).
DSSS_KANAL_BANDI_HZ: float = 22e6
# 802.11b hızları (G1, G2): DBPSK, DQPSK, CCK, CCK.
HIZLAR_BPS: tuple[float, ...] = (1e6, 2e6, 5.5e6, 11e6)
# Taşıyıcı dinleme kipleri (K-174).
TASIYICI_DINLEME_KIPLERI: tuple[str, ...] = ("geometrik", "guc")
# Dünyalar (K-178).
DUNYALAR: tuple[str, ...] = ("olcek_1_50", "referans_2026")
# Yer-hava ortamları; `kanal/yer_hava.py::A2G_ORTAMLARI` ile aynı küme (test
# bağlar).
A2G_ORTAM_ADLARI: tuple[str, ...] = ("banliyo", "kentsel", "yogun", "yuksek")

# Bir alan ya bir `sim2/` modülünce okunur ya burada yazılıdır. Aşağıdakileri
# yalnız `Konfig`in kendi türetilmiş özellikleri okur.
HENUZ_OKUNMAYAN: frozenset[str] = frozenset({
    "isinma_s",
    "komsu_omru_katsayisi",
    "karistirici_taban_dbm",
    "karistirici_guc_override_dbm", "karistirici_konum",
})


@dataclass(frozen=True)
class Konfig:
    # --- kimlik ---
    kol: str                          # hangi protokol kolu
    senaryo: str = "statik-yok"       # `senaryolar.SENARYOLAR` anahtarı
    tohum: int = 1000

    # --- zaman (saniye) ---
    # ısınma 50, ölçüm penceresi 270, boşalma 30 s (`06` §8 koşul 1)
    isinma_s: float = 50.0
    olcum_bitis_s: float = 320.0      # trafik üretimi burada durur
    kosu_bitis_s: float = 350.0       # yoldaki paketler bu aralıkta boşalır

    # --- dünya ---
    # Referansta 40 İHA, 33 km kare alan (`kanal/dunya.py`, K-188); eski
    # dünyada 1 800 m.
    dugum_sayisi: int = 40
    alan_en_m: float = 1800.0
    alan_boy_m: float = 1800.0

    # Ölçek: referansta 1 (1:1). Eski dünya 1:50 geometrik ölçek modeliydi.
    # `olcek` gerçek dünya eşlemesini verir. Dalga boyu (Doppler gerçek hızdan)
    # ve yerçekimi (dönüş hızı gerçek hızdan) ölçeklenmez.
    olcek: float = 50.0

    # İrtifa bandı (referansta 50-300 m AGL) hem başlangıç yerleşiminin hem
    # kutunun dikey sınırıdır.
    irtifa_min_m: float = 20.0
    irtifa_maks_m: float = 120.0

    # Referansta verici gücü girdidir (`verici_eirp_dbm`) ve `nominal_bag_m` o
    # güçle ortalama SNR'ın `menzil_snr_db` olduğu mesafedir; menzil değil, güç
    # çapasıdır (K-220). Eski dünyada ikisi `None`dur: güç bu mesafeden türer
    # ve orada SNR = β.
    nominal_bag_m: float = 280.0
    # Dünya anahtarı (K-178): 'olcek_1_50' ya da 'referans_2026'.
    dunya: str = "olcek_1_50"
    verici_eirp_dbm: float | None = None
    menzil_snr_db: float | None = None
    # Alıcı anteninin en büyük kazancı (dBi); desen kaybı buna göre normalize
    # edilir. EIRP vericininkini içerir. Eski dünyada 0.
    alici_anten_kazanci_dbi: float = 0.0
    # Bağ uzunluğunun duyarlılık ekseni (K-259): alıcıya ulaşan her sinyalden
    # (İHA'lardan ve karıştırıcıdan) aynı miktar düşülür
    # (`kanal/yayilim.py::yavas_kayip_db`). Modelin içermediği gövde
    # gölgelemesini ve anten yönelimini temsil eder; serbest uzayda 6 dB bağı
    # yaklaşık yarıya, 12 dB dörtte bire indirir. `nominal_bag_m` değişmez.
    ek_alim_kaybi_db: float = 0.0

    # --- 3B Gauss-Markov ---
    # Hız sınırları referansta 40-120 km/h (`v2/14` §3), eski dünyada ölçekli
    # 0,25-0,75 m/s. Θ = rota ömrü / 15 s ≥ 3 bir kapıdır (K-101; kol başına Θ
    # `senaryolar.MOBILITE_THETA_REFERANS`). `gm_alfa` ve `gm_azimut_sigma_rad`
    # araç dinamiğidir, ölçeklenmez: hız korelasyonu ~30 s, α = exp(−0,5/30) =
    # 0,983; koordineli dönüş ω = g·tan(φ)/v, 90 km/h'de 30° yatış, 0,5 s
    # adımda 0,11 rad.
    gm_alfa: float = 0.983
    gm_adim_s: float = 0.5
    gm_hiz_min_ms: float = 0.25
    gm_hiz_maks_ms: float = 0.75
    gm_hiz_sigma_ms: float = 0.075
    gm_azimut_sigma_rad: float = 0.11
    # Ortalama pitch 0: sıfırdan farklı ortalama kalıcı tırmanıştır (0,05 rad,
    # 350 s'de +299 m). σ 0,05 ile tipik |pitch| ≈ 2,3°.
    gm_pitch_ort_rad: float = 0.0
    gm_pitch_sigma_rad: float = 0.05

    # --- görev tabanlı kol (RPGM) ---
    # Müfreze sayısı ve yarıçap, ortalama dereceyi bağımsız kolla eşitleyecek
    # biçimde seçildi. Referansta yarıçap 16 km (`kanal/dunya.py`, K-188).
    # Üyeler görev merkeziyle birlikte hareket eder (`dunya/mobilite.py`).
    gorev_grup_sayisi: int = 10
    gorev_grup_yaricapi_m: float = 650.0
    gorev_jitter_hiz_ms: float = 0.05

    # --- formasyon kolu ---
    # Birincil hücrenin kolu. İstasyonlar yerleşim çekimleridir; tutma zaman
    # sabiti `mobilite.ISTASYON_TUTMA_S`, manevra gürültüsü GM alanlarından
    # gelir. `istasyon_kayma_hiz_ms` > 0 keşifsel eksendir (istasyonların yavaş
    # yeniden düzenlenmesi).
    istasyon_kayma_hiz_ms: float = 0.0

    # Sınır kuralının parametresi yoktur; yansımada ortalama yön de aynalanır
    # (`dunya/mobilite.py`).

    # --- fiziksel katman ---
    # 802.11b DSSS: veri 2 Mb/s DQPSK (ARF açıkken başlangıç hızı); önbelge ve
    # başlık 192 µs, her zaman 1 Mb/s DBPSK. Önbelgenin bit sayısı
    # `kanal/cerceve.py`de türer. Önbelge gövdeden dayanıklı olduğu için
    # `alim_red_onbelge` ile `alim_red_per` ayrıdır. Bant ve frekans referansta
    # 22 MHz ve 2 437 MHz (kanal 6).
    bit_hizi_bps: float = 2e6
    onbelge_s: float = 192e-6
    temel_bit_hizi_bps: float = 1e6
    bant_genisligi_hz: float = 2e6
    frekans_hz: float = 2.4e9
    # α = 2: hava-hava serbest uzay (ölçümler 1,92-2,6, `02` G10); iki ışın
    # kırılma mesafesi bağ mesafelerinin çok üstündedir.
    yol_kaybi_usteli: float = 2.0     # α, hava-hava serbest uzay

    # β: referansta `kanal/dunya.py` türetir, SNR(PER %50, 2 Mb/s, işlem
    # kazancıyla) + 2σ gölgeleme payı ≈ 6 dB; eski dünyada 16 dB.
    # `nominal_bag_m` veri yolunu sınırlamaz: kimin duyacağını alınan güç ve
    # SINR belirler (K-096).
    sinr_esigi_db: float = 16.0       # β, menzil sınırının SINR'i
    gurultu_figuru_db: float = 6.0
    sicaklik_k: float = 290.0

    # 2 Mb/s DQPSK; önbelge ve yayın 1 Mb/s DBPSK.
    modulasyon: str = "dqpsk"
    # DSSS işlem kazancı (K-173). Açıkken BER'in girdisi Eb/N0 = SINR · (B /
    # bit hızı): gürültü ve girişim 22 MHz'de ölçülür, alıcı 11 çiplik Barker
    # dizisini toplar (G1 Pei ve Henderson, G2 Boer; ns-3 `DsssErrorRateModel`:
    # 1 Mb/s ×22, 2 Mb/s ×11). Kapalıyken SINR doğrudan Eb/N0 sayılır; bu,
    # girişime karşı ~10,4 dB fazla zarar demektir. `bant_genisligi_hz` = 22
    # MHz gerektirir.
    islem_kazanci: bool = False
    # Hız uyarlaması (K-177). Açıkken unicast veri ve kontrol çerçeveleri komşu
    # başına ARF hızıyla gider (G14, ns-3 `ArfWifiManager`: art arda 10 başarı
    # ya da 15 iletimde bir hız yukarı; kurtarmada ilk, normalde art arda 2
    # başarısızlıkta bir hız aşağı). Yayınlar ve onaylar temel hızdadır (1
    # Mb/s). Hızlar `HIZLAR_BPS`; CCK'nın hata modeli G1 ve G12. İşlem kazancı
    # gerektirir.
    hiz_uyarlamasi: bool = False
    arf_basari_esigi: int = 10
    arf_zamanlayici_esigi: int = 15

    # Kanal rastgeleliği sıralı akıştan değil hash'ten gelir.
    kanal_dilimi_s: float = 1e-4

    # --- gölgeleme ---
    # Log-normal, bağ-simetrik ve konuma bağlı (hücrelenmiş hash, trilineer
    # yumuşatma). Referansta σ 3 dB, hücre 2,5 km.
    golgeleme_acik: bool = True
    golgeleme_sigma_db: float = 3.0
    golgeleme_hucre_m: float = 50.0

    # --- sönümleme ---
    # Hava-hava bağda güçlü doğrudan görüş olduğu için Rician (referansta K 10
    # dB). Parça başına çekilir: 190 µs ≤ T_c/4 (en büyük bağıl hız 66,7 m/s'de
    # T_c ≈ 0,78 ms); Doppler gerçek hızdan. Üreteç (K-198): `tekil` her
    # yenilik için bir blake2b özeti (eski dünya), `blok` bağ başına özet ve
    # SplitMix64 (referans dünya).
    sonumleme_acik: bool = True
    rician_k_db: float = 6.0
    sonumleme_parca_suresi_s: float = 190e-6
    sonumleme_uretec: str = "tekil"

    # --- anten deseni ---
    # Dipol; izotropik desen yakın komşularda modeli iyimser yapardı.
    anten_deseni_acik: bool = True

    # --- alıcı zinciri ---
    yakalama_etkisi_acik: bool = True
    yakalama_esigi_db: float = 10.0
    # Yakalama penceresi = önbelge süresi (192 µs). Alıcı senkronizasyon
    # aşamasındayken daha güçlü bir çerçeveye geçebilir, gövde çözümüne
    # başladıktan sonra kilidi bırakmaz. Önbelge aritmetiği `cerceve.py`de
    # kalsın diye sayı `onbelge_s`ten türetilmez.
    yakalama_penceresi_s: float = 192e-6
    # RSSI ölçüm hatası (K-170). Telsizin raporladığı güç = alıcının
    # kilitlendiği güç + N(0, σ²), tamsayı dBm. Yalnız `cerceve_duyuldu`
    # kancasını taşıyan protokole gider, alım kararına girmez.
    rssi_olcum_sigma_db: float = 2.0
    # Kendi GPS/INS'i (K-179): her düğüm kendi konumunu küçük bir hatayla
    # bilir. Hata hash'ten çekilir, `gps_tazeleme_s` dilimi boyunca sabittir.
    # GPS karıştırması kapsam dışıdır.
    gps_yatay_cep_m: float = 1.5
    gps_dikey_sigma_m: float = 2.0
    gps_hiz_sigma_ms: float = 0.1
    gps_tazeleme_s: float = 1.0

    # --- MAC: CSMA/CA, 802.11b değerleri ---
    slot_s: float = 20e-6
    sifs_s: float = 10e-6
    # CCA gecikmesi sıfır olamaz; geri sayımı aynı slotta biten iki düğüm hiç
    # çarpışmazdı.
    cca_s: float = 4e-6
    # Taşıyıcı dinleme kipi (K-174). "geometrik" (eski dünya): girişim
    # menzilindeki her iletim ve CSMA'ya görünen karıştırıcı kanalı meşgul
    # eder. "guc": 802.11b CCA mod 3 (G2): önbelge sezme (alıcı bir çerçeveye
    # kilitli) ya da enerji sezme (düğümdeki toplam alınan güç, karıştırıcılar
    # dâhil, `ed_esigi_dbm`i aşar). Sezme `cca_s` sürer.
    tasiyici_dinleme: str = "geometrik"
    ed_esigi_dbm: float = -76.0
    # Hareketli ya da gerçekçi karıştırıcı yüzünden donmuş düğümün yeniden
    # denetimi; yalnız "guc" kipinde.
    karistirici_denetim_araligi_s: float = 0.010
    # Yayılım gecikmesi (K-175). Açıkken çerçeve alıcıya d/c sonra ulaşır; onay
    # bekleme en uzak duyma mesafesinin gidiş-dönüşünü kapsar (802.11 kapsama
    # sınıfı). Girişim hesabı gönderim anlarıyla yapılır (hata ≤ d/c, 8 km'de
    # 27 µs; çerçeve 2,5 ms).
    yayilim_gecikmesi: bool = False
    # Karıştırıcı gerçekçiliği (K-176). Açıkken:
    # (1) karıştırıcı bağlarında hızlı sönümleme vardır (aynı Rician model,
    # bağıl hız karıştırıcının yörüngesinden);
    # (2) yer platformları (`sabit_yer`, `arac`) `yer_karistirici_yukseklik_m`
    # yüksekliktedir ve bağları Al-Hourani yer-hava kanalından geçer (G6,
    # K-242);
    # (3) reaktif karıştırıcı iletimi ancak aldığı güç `reaktif_esik_dbm`i
    # aşarsa sezer;
    # (4) aldatıcının sahte çerçevesi, başını yakalayan boştaki alıcıyı önbelge
    # PER'iyle kilitler ve o sürede gerçek çerçeve alınamaz.
    karistirici_gercekci: bool = False
    yer_karistirici_yukseklik_m: float = 3.0
    a2g_ortam: str = "banliyo"
    reaktif_esik_dbm: float = -90.0
    reaktif_sezme_olasiligi: float = 0.95
    cw_min: int = 31
    cw_max: int = 1023
    yeniden_deneme_siniri: int = 4
    onay_bayt: int = 14

    # --- saat ---
    # Protokol beacon'a zaman damgası koyabilir ama alıcı ofseti görür.
    saat_senkron: bool = False        # ablasyon: True ise tek küresel saat
    saat_ofset_araligi_s: float = 0.5  # ofset ~ U(−bu, +bu)
    saat_sapma_ppm: float = 20.0       # sapma ~ N(0, bu)

    # --- trafik ---
    # Telemetri 512 B (`v2/14` §5). Eşler arası (keşifsel): 10 akış × 4 pkt/s =
    # 40 pkt/s, yere toplamayla aynı yük (K-126).
    paket_bayt: int = 512
    akis_sayisi: int = 10
    akis_paket_hizi_hz: float = 4.0
    cbr_titresim_s: float = 0.05      # periyodik süreçler kilitlenmesin

    # Trafik deseni (`v2/07` §6). `yere_toplama` birincildir: her düğümden
    # geçide (düğüm 0, sabit röle) telemetri, geçitten birkaç düğüme komut; 39
    # × 1,0 + 4 × 0,25 = 40 pkt/s. `esler_arasi` keşifseldir ve varsayılandır;
    # ana deney aleti deseni açıkça verir.
    trafik_deseni: str = "esler_arasi"
    gecit_konumu: str = "kenar"        # kenar ya da merkez
    telemetri_paket_hizi_hz: float = 1.0
    komut_akis_sayisi: int = 4
    komut_paket_hizi_hz: float = 0.25
    # Düğüm kaybı (K-180), tedavi ekseni. Pencere içinde bu kadar İHA düşer;
    # hangileri ve ne zaman hash'ten gelir, geçit düşmez. Telsiz kapanır,
    # protokole haber verilmez (`kosum/kayip.py`).
    kayip_dugum_sayisi: int = 0
    kayip_bas_s: float = 0.0
    kayip_bitis_s: float = 0.0
    # Enerji (K-180). Telsiz gücü (G7, taktik mesh telsizi): gönderimde, alımda
    # ve dinlemede. Raporlanır, tasarım ölçütü değildir.
    enerji_gonderim_w: float = 10.6
    enerji_alim_w: float = 2.0

    # --- kuyruk ve TTL ---
    kuyruk_kapasitesi: int = 50
    # --- rota bekleme tamponu, `Karar.beklet` (K-131) ---
    # Paket sayısı ve süreyle sınırlıdır; aşan paket `tampon_asimi` ile düşer.
    # Değerler ns-3 AODV'sinden (`MaxQueueLen` 64, `MaxQueueTime` 30 s, K-198).
    rota_tamponu_kapasitesi: int = 64
    rota_tamponu_omru_s: float = 30.0
    # TTL olmasaydı döngüye giren paket sonsuza dek uçuşta kalırdı.
    ttl_baslangic: int = 32

    # --- kontrol düzlemi ---
    beacon_araligi_s: float = 1.0
    beacon_bayt: int = 32
    # Bellek sınırlaması; tazelik kararı protokole aittir. Protokolü
    # kısıtlamasın diye geniş tutulur.
    komsu_omru_katsayisi: float = 10.0

    # --- karıştırıcı ---
    # Sınıf senaryodan gelir, parametreler buradadır.
    karistirici_guc_override_dbm: float | None = None  # yalnız güç taraması
    # Referans dünyanın karıştırıcı taban gücü (K-186); darbeli sınıfta tepe
    # telafisi eklenir. Eski dünyada `None` (`KARISTIRICI_GUCU_DBM`).
    karistirici_taban_dbm: float | None = None
    karistirici_konum: tuple[float, float] | None = None  # None: alan merkezi

    # Açılma anı: temiz evre [50, 150), karıştırılmış evre [150, 320). Birincil
    # hücrede açılmadan sonra 15 s açık, 15 s sessiz çizelge uygulanır.
    # Karıştırıcısız kolda okunmaz.
    karistirici_baslangic_s: float = 150.0
    darbe_periyodu_s: float = 2.7     # trafik aralığının tam katı değil
    darbe_gorev_cevrimi: float = 0.5  # tepe telafisi bundan türer
    reaktif_sezme_s: float = 16e-6
    reaktif_patlama_s: float = 144e-6
    taramali_konak_suresi_s: float = 0.1
    taramali_konak_sayisi: int = 3

    # Tehdit senaryosu (K-119): sinyal sınıfı senaryo adından, küme biçimi bu
    # eksenden (`kanal/tehdit.py`). Birincil hücre `derin_sizma` (K-186).
    # Çekirdek süre 15 s = OLSR TOP_HOLD_TIME; hızlar km/h ÷ 3,6 ÷ `olcek`.
    tehdit_senaryosu: str = "tekli_merkez"
    tehdit_acik_s: float = 15.0             # yay-sus-taşın: yayın dönemi
    tehdit_sessiz_s: float = 15.0  # yay-sus-taşın: sessiz dönem, taşınma
    tehdit_arac_hiz_kmh: float = 60.0
    tehdit_hava_hiz_kmh: float = 200.0

    not_: str = ""

    UYGULANMAMIS_ALANLAR: ClassVar[frozenset[str]] = frozenset()

    def __post_init__(self) -> None:
        dogrula(bool(self.kol.strip()), "kol adı boş olamaz")
        if self.senaryo not in SENARYOLAR:
            raise ValueError(
                f"bilinmeyen senaryo: {self.senaryo!r} — "
                f"seçenekler: {sorted(SENARYOLAR)}")

        dogrula(0.0 <= self.isinma_s < self.olcum_bitis_s <= self.kosu_bitis_s,
                "zaman sınırları tutarsız: 0 ≤ ısınma < ölçüm_bitiş ≤ koşu_bitiş")
        dogrula(self.dugum_sayisi >= 2, "en az iki düğüm gerekli")
        dogrula(self.alan_en_m > 0 and self.alan_boy_m > 0,
                "alan boyutları pozitif olmalı")
        dogrula(0.0 <= self.irtifa_min_m < self.irtifa_maks_m,
                "irtifa bandı artan ve negatif olmayan olmalı")
        dogrula(self.nominal_bag_m > 0, "nominal bağ pozitif olmalı")
        # Ek kayıp negatif olamaz, gizli bir kazanç olurdu (K-259).
        dogrula(math.isfinite(self.ek_alim_kaybi_db)
                and self.ek_alim_kaybi_db >= 0.0,
                "ek alım kaybı sonlu ve negatif olmayan olmalı (dB)")
        dogrula(0.0 <= self.gm_alfa < 1.0, "gm_alfa [0, 1) aralığında olmalı")
        dogrula(self.gm_adim_s > 0.0, "mobilite adımı pozitif olmalı")
        dogrula(0.0 < self.gm_hiz_min_ms <= self.gm_hiz_maks_ms,
                "hız bandı tutarsız")

        # β > 1 ve α > 0 ise girişim menzili iletim menzilinden geniştir ve
        # gizli terminal mümkündür.
        dogrula(self.sinr_esigi_db > 0 and self.yol_kaybi_usteli > 0,
                "SINR eşiği ve yol kaybı üsteli pozitif olmalı")
        dogrula(self.bit_hizi_bps > 0 and self.bant_genisligi_hz > 0,
                "bit hızı ve bant genişliği pozitif olmalı")
        dogrula(not self.hiz_uyarlamasi or self.islem_kazanci,
                "hız uyarlaması işlem kazancı ister — CCK'nın Eb/N0 eşlemesi "
                "ancak gerçek kanal bandında anlamlı")
        dogrula(self.arf_basari_esigi >= 1 and self.arf_zamanlayici_esigi >= 1,
                "ARF eşikleri pozitif olmalı")
        dogrula(not self.islem_kazanci
                or self.bant_genisligi_hz == DSSS_KANAL_BANDI_HZ,
                "işlem kazancı açıkken gürültü bandı 802.11b DSSS kanalının "
                "bandı (22 MHz) olmalı — 2 MHz eski dünyanın birim seçimidir")
        dogrula(self.golgeleme_sigma_db >= 0.0, "gölgeleme σ negatif olamaz")
        dogrula(self.golgeleme_hucre_m > 0.0, "gölgeleme hücresi pozitif olmalı")
        dogrula(self.sonumleme_parca_suresi_s > 0.0, "parça süresi pozitif olmalı")
        dogrula(self.sonumleme_uretec in ("tekil", "blok"),
                f"bilinmeyen sönümleme üreteci: {self.sonumleme_uretec!r} — "
                f"'tekil' ya da 'blok'")
        dogrula(self.kanal_dilimi_s > 0.0, "kanal dilimi pozitif olmalı")
        dogrula(self.dunya in DUNYALAR,
                f"bilinmeyen dünya: {self.dunya!r} — seçenekler: {DUNYALAR}")
        dogrula((self.verici_eirp_dbm is None) == (self.menzil_snr_db is None),
                "verici EIRP'si ve menzildeki SNR birlikte verilir")
        dogrula(self.dunya != "referans_2026"
                or (self.olcek == 1.0 and self.verici_eirp_dbm is not None
                    and self.islem_kazanci),
                "referans dünya: ölçek 1, verici gücü girdi, işlem kazancı "
                "açık — `kanal/dunya.py::referans_2026` kurar")
        dogrula(self.tasiyici_dinleme in TASIYICI_DINLEME_KIPLERI,
                f"bilinmeyen taşıyıcı dinleme kipi: {self.tasiyici_dinleme!r} "
                f"— seçenekler: {TASIYICI_DINLEME_KIPLERI}")
        dogrula(self.karistirici_denetim_araligi_s > 0.0,
                "karıştırıcı denetim aralığı pozitif olmalı")
        dogrula(0 <= self.kayip_dugum_sayisi < self.dugum_sayisi
                and 0.0 <= self.kayip_bas_s <= self.kayip_bitis_s,
                "düğüm kaybı: sayı [0, N) ve pencere sıralı olmalı")
        dogrula(self.enerji_gonderim_w >= 0.0 and self.enerji_alim_w >= 0.0,
                "telsiz güçleri negatif olamaz")
        dogrula(min(self.gps_yatay_cep_m, self.gps_dikey_sigma_m,
                    self.gps_hiz_sigma_ms) >= 0.0
                and self.gps_tazeleme_s > 0.0,
                "GPS hataları negatif olamaz, tazeleme pozitif olmalı")
        dogrula(self.a2g_ortam in A2G_ORTAM_ADLARI,
                f"bilinmeyen yer–hava ortamı: {self.a2g_ortam!r}")
        dogrula(self.yer_karistirici_yukseklik_m > 0.0,
                "yer karıştırıcı yüksekliği pozitif olmalı")
        dogrula(0.0 < self.reaktif_sezme_olasiligi <= 1.0,
                "reaktif sezme olasılığı (0, 1] aralığında olmalı")
        dogrula(self.cca_s > 0.0,
                "CCA gecikmesi sıfır olamaz — aynı-slot çarpışması silinir")
        dogrula(1 <= self.cw_min <= self.cw_max, "çekişme penceresi tutarsız")
        dogrula(self.yeniden_deneme_siniri >= 0, "yeniden deneme sınırı negatif")
        dogrula(self.kuyruk_kapasitesi > 0, "kuyruk kapasitesi sonlu ve pozitif")
        dogrula(self.rota_tamponu_kapasitesi > 0,
                "rota bekleme tamponu kapasitesi sonlu ve pozitif olmalı — "
                "tavansız tampon sonsuz kuyruktur")
        dogrula(self.rota_tamponu_omru_s > 0.0,
                "rota bekleme tamponu ömrü pozitif olmalı")
        dogrula(self.ttl_baslangic > 0, "TTL pozitif olmalı")
        dogrula(self.akis_sayisi >= 1 and self.akis_paket_hizi_hz > 0,
                "trafik parametreleri pozitif olmalı")
        if self.trafik_deseni not in TRAFIK_DESENLERI:
            raise ValueError(
                f"bilinmeyen trafik deseni: {self.trafik_deseni!r} — "
                f"seçenekler: {TRAFIK_DESENLERI}")
        if self.trafik_deseni == "esler_arasi":
            dogrula(2 * self.akis_sayisi <= self.dugum_sayisi,
                    "akış sayısı düğüm sayısının yarısını aşamaz — "
                    "aynı düğüm birden çok akışın kaynağı olurdu")
        else:
            dogrula(self.gecit_konumu in ("kenar", "merkez"),
                    "geçit konumu `kenar` ya da `merkez` olmalı")
            dogrula(self.telemetri_paket_hizi_hz > 0
                    and self.komut_paket_hizi_hz > 0,
                    "telemetri ve komut hızı pozitif olmalı")
            dogrula(0 <= self.komut_akis_sayisi <= self.dugum_sayisi - 1,
                    "komut akışı sayısı geçit dışındaki düğüm sayısını aşamaz")
        dogrula(1 <= self.gorev_grup_sayisi <= self.dugum_sayisi,
                "mufreze sayisi 1 ile dugum sayisi arasinda olmali")
        dogrula(self.gorev_grup_yaricapi_m > 0.0
                and 2.0 * self.gorev_grup_yaricapi_m
                < min(self.alan_en_m, self.alan_boy_m),
                "grup capi alandan buyuk olamaz")
        dogrula(self.gorev_jitter_hiz_ms >= 0.0,
                "titresim hizi negatif olamaz")
        dogrula(self.istasyon_kayma_hiz_ms >= 0.0,
                "istasyon kayma hızı negatif olamaz")
        dogrula(0.0 < self.darbe_gorev_cevrimi <= 1.0,
                "darbe görev çevrimi (0, 1] aralığında olmalı")
        if self.tehdit_senaryosu not in TEHDIT_SENARYOLARI:
            raise ValueError(
                f"bilinmeyen tehdit senaryosu: {self.tehdit_senaryosu!r} — "
                f"seçenekler: {TEHDIT_SENARYOLARI}")
        dogrula(self.tehdit_acik_s > 0.0 and self.tehdit_sessiz_s > 0.0,
                "tehdit süreleri pozitif olmalı")
        dogrula(self.tehdit_arac_hiz_kmh > 0.0
                and self.tehdit_hava_hiz_kmh > 0.0,
                "tehdit platform hızları pozitif olmalı")
        dogrula(self.saat_ofset_araligi_s >= 0.0 and self.saat_sapma_ppm >= 0.0,
                "saat parametreleri negatif olamaz")

        # Güç override yalnız güç taraması içindir ve nihai güçtür; darbeli
        # senaryoyla birleşirse ortalama güç eşitliği bozulur.
        if (self.karistirici_guc_override_dbm is not None
                and SENARYOLAR[self.senaryo].darbeli):
            raise ValueError(
                "karistirici_guc_override_dbm darbeli senaryoyla "
                "birleştirilemez: override nihai güçtür, tepe telafisi "
                "uygulanmaz ve 'aynı ortalama güç' koşulu kırılır.")


    # --- türetilenler ---
    @property
    def mobilite_kolu(self) -> str:
        """Mobilite kolu: `statik`, `bagimsiz` (Gauss-Markov), `gorev`
        (koordineli sürü) ya da `formasyon` (istasyon tutma, birincil hücre).
        """
        return SENARYOLAR[self.senaryo].mobilite_kolu

    @property
    def hareketli(self) -> bool:
        """`statik` dışındaki her kol hareketlidir."""
        return SENARYOLAR[self.senaryo].hareketli

    @property
    def karistirici_sinifi(self) -> str:
        return SENARYOLAR[self.senaryo].karistirici_sinifi

    @property
    def karistirici_darbeli(self) -> bool:
        return SENARYOLAR[self.senaryo].darbeli

    @property
    def karistirici_var_mi(self) -> bool:
        return SENARYOLAR[self.senaryo].karistirici_var_mi

    # --- ölçek eşlemesi ---
    @property
    def gercek_alan_km(self) -> float:
        """Kutunun gerçek dünyadaki kenar uzunluğu."""
        return self.alan_en_m * self.olcek / 1000.0

    @property
    def gercek_capa_km(self) -> float:
        """Güç çapasının gerçek karşılığı."""
        return self.nominal_bag_m * self.olcek / 1000.0

    @property
    def gercek_hiz_araligi_kmh(self) -> tuple[float, float]:
        """Simüle edilen hızların gerçek karşılığı."""
        return (self.gm_hiz_min_ms * self.olcek * 3.6,
                self.gm_hiz_maks_ms * self.olcek * 3.6)

    @property
    def gercek_irtifa_km(self) -> tuple[float, float]:
        return (self.irtifa_min_m * self.olcek / 1000.0,
                self.irtifa_maks_m * self.olcek / 1000.0)

    @property
    def olcek_guc_farki_db(self) -> float:
        """`Pt_gerçek = Pt_sim + bu`: eski dünyanın ölçek eşlemesi. Sonuç
        fiziksel olarak var olabilecek bir verici olmalıdır."""
        return 10.0 * self.yol_kaybi_usteli * math.log10(self.olcek)

    @property
    def girisim_orani(self) -> float:
        """Girişim menzilinin iletim menziline oranı (türetilmiş).

        Menzilde girişimsiz SNR `snr_R` ise, gücü gürültü tabanına eşit
        girişimcinin mesafesi D = snr_R^(1/α) · R. Referansta snr_R =
        `menzil_snr_db` (nominal bağ, 10 dB paylı), eski dünyada β.
        """
        snr_db = (self.sinr_esigi_db if self.menzil_snr_db is None
                  else self.menzil_snr_db)
        return (10.0 ** (snr_db / 10.0)) ** (1.0 / self.yol_kaybi_usteli)

    @property
    def girisim_menzili_m(self) -> float:
        return self.nominal_bag_m * self.girisim_orani

    @property
    def difs_s(self) -> float:
        return self.sifs_s + 2 * self.slot_s

    @property
    def komsu_omru_s(self) -> float:
        """Komşu kaydının bellekte tutulduğu süre (beacon aralığının katı).
        Tazelik eşiği değildir; yalnız komşu tablosunun büyümesini sınırlar."""
        return self.komsu_omru_katsayisi * self.beacon_araligi_s

    @property
    def olcum_penceresi(self) -> tuple[float, float]:
        """Metriklerin hesaplandığı aralık. Korunum denklemi bütün koşu
        üzerinden denetlenir."""
        return (self.isinma_s, self.olcum_bitis_s)

    @property
    def tepe_telafisi_db(self) -> float:
        """Darbeli karıştırıcının tepe gücüne eklenen telafi (türetilmiş).

        Ortalama = tepe × görev çevrimi; ortalamayı sürekli karıştırıcıya
        eşitlemek için tepe 1/d kadar yükseltilir.
        """
        return 10.0 * math.log10(1.0 / self.darbe_gorev_cevrimi)

    @property
    def karistirici_guc_dbm(self) -> float | None:
        """Karıştırıcının tepe gücü; `None` ölçülmedi demektir."""
        if self.karistirici_guc_override_dbm is not None:
            return self.karistirici_guc_override_dbm
        taban = (KARISTIRICI_GUCU_DBM[self.karistirici_sinifi]
                 if self.karistirici_taban_dbm is None
                 else self.karistirici_taban_dbm)
        if taban is None:
            return None
        return taban + self.tepe_telafisi_db if self.karistirici_darbeli else taban

    @property
    def karistirici_merkez(self) -> tuple[float, float]:
        """Karıştırıcının konumu, varsayılan alanın merkezi. Rastgele konum
        tohumlar arası varyansı artırırdı."""
        return self.karistirici_konum or (self.alan_en_m / 2.0,
                                          self.alan_boy_m / 2.0)

    @property
    def yere_toplama(self) -> bool:
        return self.trafik_deseni == "yere_toplama"

    @property
    def gecit(self) -> int | None:
        """Geçit düğümü: yere toplamada düğüm 0, eşler arası desende `None`."""
        return 0 if self.yere_toplama else None

    @property
    def sunulan_paket_hizi_hz(self) -> float:
        """Ağa sunulan toplam paket hızı."""
        if self.yere_toplama:
            return ((self.dugum_sayisi - 1) * self.telemetri_paket_hizi_hz
                    + self.komut_akis_sayisi * self.komut_paket_hizi_hz)
        return self.akis_sayisi * self.akis_paket_hizi_hz

    def sozluk(self) -> dict[str, Any]:
        """Sonuç satırına yazılacak tam konfigürasyon."""
        return asdict(self)


# --- köken kapsaması ---
# `Konfig`in her alanı `kokenler.KOKENLER`de bir kovaya yazılmalıdır. Denetim
# içe aktarma anında koşar; eksik alan varsa modül yüklenmez.
_eksik, _fazla = _kokenler.eksik_alanlar(
    tuple(_a.name for _a in _dc.fields(Konfig)))
if _eksik:
    raise _DegismezHatasi(
        f"kökeni yazılmamış Konfig alanı: {_eksik}. Her parametre "
        f"sim2/yapilandirma/kokenler.py'de bir kovaya yazılmak zorundadır "
        f"(kovalar: `kokenler.KOVALAR`).")
if _fazla:
    raise _DegismezHatasi(
        f"artık var olmayan alan için köken kaydı: {_fazla}. Kayıt "
        f"defterinde ölü giriş bırakmak, kaydın güvenilirliğini bitirir.")
