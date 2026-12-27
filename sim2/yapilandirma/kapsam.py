"""Kapsam beyanı: her sonuç satırı kendi sınırlarını taşır
(`v2/07-SIMULATOR-TASARIMI.md` §12).

  - `MODELLENMEYEN`: modelin yapısal sınırları, elle yazılır (şartname §12).
    Her giriş, sınırın sonucu hangi yöne çektiğini söyler.
  - `bu_kosumda_kapali()`: konfigden türer (ör. sönümlemesi kapalı koşu).

Anahtarla açılabilen sınırlar (`_ANAHTARLI`, K-181) satırın konfiginden okunur;
anahtar açıksa sınır o satırda beyan edilmez.
"""

from __future__ import annotations

from sim2.yapilandirma.senaryolar import bolunme_payi, mobilite_theta

__all__ = ["MODELLENMEYEN", "modellenmeyen", "bu_kosumda_kapali",
           "kapsam_bolumu"]

# --- yapısal sınırlar ---
# Biçim: (ne yok, sonucu hangi yöne çekiyor)
MODELLENMEYEN: tuple[tuple[str, str], ...] = (
    ("hiz_uyarlamasi",
     "kötü bağda 1 Mb/s'ye düşme yok; gerçek bir savunma eksik — "
     "protokollerin hepsi bu savunmadan YOKSUN, yani kollar arası "
     "karşılaştırma korunur ama mutlak PDR olduğundan DÜŞÜK"),
    ("yayilma_kazanci",
     "11 çipli Barker'ın ~10 dB'i yok → karıştırıcı gerçekte olduğundan "
     "~10 dB DAHA ETKİLİ görünüyor"),
    ("enerji_sezmeli_cca",
     "güçlü gürültü karıştırıcısı ertelemeye yol açmıyor; yalnız aldatıcı "
     "sınıf taşıyıcı dinlemeyi tetikler"),
    ("coklu_kanal",
     "PROJENİN ÖNCÜLÜ — çözüm yönlendirme katmanında aranıyor, frekans "
     "çevikliğinde değil"),
    ("rts_cts",
     "temel erişim; Bianchi doğrulaması da temel erişim için yapıldı"),
    ("yayilim_gecikmesi",
     "600 m'de 2 µs, slotun onda biri"),
    ("arazi_engel",
     "3B geometri var, engel yok"),
    ("havadan_karistirici",
     "`hava_eslik` ailesi hava platformunu yörüngesiyle taşır ama yayılımı "
     "yer referanslı karıştırıcıyla AYNI modelle hesaplanır; hava–hava "
     "kanalı ayrıca modellenmez"),
    ("hareketli_karistirici",
     "hareket koşu içinde modellenir (350 s'de derin sızma aracı ~1,6 km, "
     "yalnız sessiz dönemlerde; hava eşlik ~19 km), ama ~2 000 s'lik uzun "
     "koşu yok (öğrenci kararı K-119) — uzun süreli hareketin birikimli "
     "etkisi ölçülmez"),
    ("patlamali_trafik",
     "CBR; gerçek telemetri patlamalıdır"),
)

# Anahtarı açık olan sınır o koşuda modellenmiştir (K-181).
_ANAHTARLI = {
    "hiz_uyarlamasi": lambda k: k.hiz_uyarlamasi,             # K-177
    "yayilma_kazanci": lambda k: k.islem_kazanci,             # K-173
    "enerji_sezmeli_cca": lambda k: k.tasiyici_dinleme == "guc",  # K-174
    "yayilim_gecikmesi": lambda k: k.yayilim_gecikmesi,       # K-175
}


def modellenmeyen(konfig) -> dict[str, str]:
    """Bu satırın yapısal sınırları: `MODELLENMEYEN` eksi anahtarı açık
    olanlar."""
    return {ad: yon for ad, yon in MODELLENMEYEN
            if not (ad in _ANAHTARLI and _ANAHTARLI[ad](konfig))}


def bu_kosumda_kapali(konfig) -> tuple[str, ...]:
    """Koşuda kapatılmış model bileşenleri, konfigden türer."""
    kapali: list[str] = []
    if not konfig.golgeleme_acik:
        kapali.append("golgeleme")
    if not konfig.sonumleme_acik:
        kapali.append("sonumleme")
    if not konfig.anten_deseni_acik:
        kapali.append("anten_deseni")
    if not konfig.yakalama_etkisi_acik:
        kapali.append("yakalama_etkisi")
    if konfig.karistirici_sinifi == "yok":
        kapali.append("karistirici")
    if not konfig.hareketli:
        kapali.append("mobilite")
    return tuple(kapali)


def kapsam_bolumu(konfig) -> dict[str, object]:
    """Sonuç satırının `kapsam` bölümü."""
    return {
        "modellenmeyen": modellenmeyen(konfig),
        "bu_kosumda_kapali": bu_kosumda_kapali(konfig),
        # Evre metrikleri açılma anına bağlıdır, satırda da yazılır.
        "karistirici_baslangic_s": konfig.karistirici_baslangic_s,
        # Hangi dünya (K-178); sayılar dünyalar arasında karşılaştırılamaz.
        "dunya": konfig.dunya,
        "olcum_penceresi_s": konfig.olcum_penceresi,
        # Θ her taban protokol için ayrıdır (`v2/07` §03.3). Üçüncü sayı hiç
        # kopmayan çiftlerin oranıdır; yüksekse Θ yalnız eşiğin kıyısındaki
        # çiftlerden hesaplanmıştır ve aşağı yanlıdır (formasyon kolu, K-122).
        **dict(zip(("theta_olsr", "theta_aodv", "theta_kopmayan_oran"),
                   mobilite_theta(konfig.mobilite_kolu, konfig.dunya))),
        # Bu tohumda ağ ölçüm penceresi içinde bölünmüş müydü (K-132).
        # Bölünmede kaybın bir kısmı yönlendirmeden bağımsızdır. `None`
        # ölçülmediğini, `0.0` bölünme olmadığını gösterir (`senaryolar.py`).
        "bolunme_payi": bolunme_payi(konfig.mobilite_kolu, konfig.tohum,
                                     konfig.dunya),
        "trafik_deseni": konfig.trafik_deseni,
        # Rota bekleme tamponunu simülatör sağlar, bütün kollarda aynıdır
        # (K-131).
        "rota_tamponu": {
            "kapasite_paket": konfig.rota_tamponu_kapasitesi,
            "omur_s": konfig.rota_tamponu_omru_s,
            "kaynak": "ns-3 AODV `RequestQueue` varsayılanları (64 paket · "
                      "30 s), köken KAYNAK (K-198); birincil hücrede "
                      "bağlamıyor (K-200)",
        },
        # Karıştırıcı kümesinin biçimi ve ailenin sınırları (K-119).
        "tehdit_senaryosu": konfig.tehdit_senaryosu,
        **({"tehdit_sinirlari": {
            "yerlesim": "eşit aralık ve simetriden türetildi; geçit konumu ve "
                        "trafik deseninden bağımsız",
            "guc": "toplam ORTALAMA yayılan güç tek merkezle eşit; tepe = "
                   "1 / (K × açık oranı); ρ bir sonuç",
            "hizlar": f"kaynaksız varsayım: araç "
                      f"{konfig.tehdit_arac_hiz_kmh:g} km/h · hava "
                      f"{konfig.tehdit_hava_hiz_kmh:g} km/h",
            "uzun_kosu": "yok — hareketin koşu içi etkisi yayın düzeni ve "
                         "hava geçişiyle sınırlı ölçülür",
        }} if konfig.tehdit_senaryosu != "tekli_merkez" else {}),
        # Yere toplamanın sınırları (`v2/07` §18 Y4).
        **({"desen_sinirlari": {
            "gecit_yer_bagi": "ideal — uçtan uca teslimi olduğundan İYİ "
                              "gösterir; bütün kollarda ortak, sıralamayı "
                              "değiştirmez",
            "yer_istasyonlu_mimari": "yok — sonuçlar röle İHA geçitli sürü "
                                     "için geçerli; hava–yer kanalı "
                                     "doğrulanmadı",
            "tek_gecit_darbogazi": "kaybın bir kısmı yönlendirmeden bağımsız "
                                   "olabilir; ayrımı `teshis.kayip_yeri`",
            "telemetri_hizi": "kaynaksız; yük ölçütle seçilir (`v2/02` §S4)",
        }} if konfig.yere_toplama else {}),
    }
