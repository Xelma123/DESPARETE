"""JarmRout mesaj biçimleri, sabitleri ve gerçekleme kararları.

Kaynak: C. Pu, "Jamming-Resilient Multipath Routing Protocol for Flying Ad Hoc
Networks", IEEE Access 6:68472-68486, 2018
(`protokol_kaynaklari/pu_2018_jarmrout_ieee_access.pdf`, `v2/02` R6).
Gerçekleme ilkesi (K-229, K-231):

  1. Makalede yazan her kural olduğu gibi uygulanır, DSR'den farklı olduğu
     yerde de.
  2. Makalenin sustuğu yerde DSR (RFC 4728, `v2/02` R7) izlenir; makale DSR
     üzerine kuruludur.
  3. İkisinin de sustuğu yerde gerekçeli seçim yapılır, aşağıda "seçim" diye
     işaretlidir.

Tasarım notu `arsiv/teshis/jarmrout_2026-10-11/tasarim.md`. Mesaj boyutlarını
`tests2/test_jarmrout.py` denetler:

  RREQ (makale Şekil 2): S_id 4, D_id 4, pkt_seq 2, C_hop 1, H_route 4n,
  P_coord 4n, L_qt 4, T_ld 4; toplam 19 + 8n bayt. P_coord düğüm başına iki 16
  bitlik yatay koordinattır (metre).
  RREP (RFC 4728 §6.1, §6.3, §6.7): DSR seçenek başlığı 4, Route Reply seçeneği
  3 + 4n, Source Route seçeneği 4 + 4m, kaynağın adresi 4 (gerçekte IP
  başlığında, burada yükte); toplam 15 + 4n + 4m bayt. n rotanın adresleri
  (hedef dâhil), m dönüş yolunun ara düğümleridir.
  RERR (RFC 4728 §6.1, §6.4, §6.7): DSR seçenek başlığı 4, Route Error seçeneği
  16, Source Route seçeneği 4 + 4m; toplam 24 + 4m bayt.
  Veri başlığı (RFC 4728 §6.1, §6.7): DSR seçenek başlığı 4 + Source Route
  seçeneği 4 = `VERI_BASLIK_BAYT` 8; ara düğüm başına `ROTA_ADRES_BAYT` 4
  (K-232).

Makaleye göre farklar ve doldurulan boşluklar:

  - Trafik yükünün kanal terimi: makalede son erişimdeki NAV (ms, Eş. 6; Tablo
    2'de T_busy ≈ 7 ms). Simülatörde RTS/CTS olmadığı için, düğümün kendi
    erişimlerinde önceki erişimden bu yana CCA'nın meşgul kaldığı süre
    kullanılır (`mesgul_sure_s`). Eş. 7'nin kuyruk ölçümü aynı anlarda alınır
    (K-234).
  - Bağ kopması: makalede "sürekli teslim edemezse"; burada MAC'in vazgeçmesi
    (7 deneme, `iletim_basarisiz`; RFC 4728 §8.3.1, §8.3.4).
  - RREQ önbelleği anahtarı: `(S_id, pkt_seq)` (RFC 4728 §4.3, §8.2.2); farklı
    kaynaklar aynı sırayı taşıyabilir.
  - RREQ yeniden denemesi: RequestPeriod 0,5 s, her seferde iki katı, en çok 10
    s, en çok 16 kez (RFC 4728 §8.2, §4.3, §9).
  - Yayın titreşimi 0-10 ms (RFC 4728 §9 BroadcastJitter). Rota önbelleği ömrü
    300 s (§9 RouteCacheTimeout).
  - Keşif sürerken veri simülatörün ortak bekleme tamponundadır (64 paket, 30
    s; RFC 4728 §9 SendBufferTimeout).
  - RSSI örnek sayısı 4 (Tablo 1'in örneği: R_x … R_x+3). Eşit LQ'lu komşular
    arasında beklenen RSSI kuralı (§III.B) kullanılmaz; JarmRout komşu
    sıralamaz, yolu hedef Eş. 13 ile seçer.
  - `t_wait`: makale ve DSR'de değer yok; seçim, bkz. `T_WAIT_S`.
  - Eş. 8'in γ ve ε katsayıları: metinde yok, Tablo 2'nin örneğinden çözüldü:
    TL = (γ+ε)·T_busy + (1−γ+ε)·Q_buf, γ = 0,5, ε = 0,02 (n_a ile sağlama
    11,6282).
  - Eş. 6 ve 7'nin süzgeç sabitleri: makalede yok; seçim 0,5 (`YUK_*_SUZGECI`).
  - Eş. 13'ün mekânsal terimi γ·e^(1/Υ), Υ metre; Şekil 3'ün örneğiyle (7,4638;
    6,8831; 7,7095) sınandı. Ara düğümsüz yolda Υ tanımsızdır, terim γ alınır
    (seçim).
  - Tek yol bulunursa tek RREP gönderilir (§VI.A).
  - Konum GPS/INS konumunun yatay izdüşümüdür, 16 bit (§III.A).
  - RREP ve RERR biçimi DSR seçenekleridir (RFC 4728 §6.3, §6.4).
"""

from __future__ import annotations

from sim2.gozlem.kontrol import MesajBicimi

__all__ = [
    "RREQ", "RREP", "RERR", "VERI_BASLIK_BAYT", "ROTA_ADRES_BAYT",
    "AGIRLIK_BAG", "AGIRLIK_YUK", "AGIRLIK_UZAKLIK", "N_RSSI",
    "REQUEST_PERIOD_S", "MAX_REQUEST_PERIOD_S",
    "MAX_REQUEST_REXMT", "BROADCAST_JITTER_S", "ROUTE_CACHE_TIMEOUT_S",
    "T_WAIT_S", "YUK_KANAL_SUZGECI", "YUK_KUYRUK_SUZGECI",
    "YUK_KANAL_AGIRLIGI", "YUK_DUZELTME", "KONUM_BIT",
]

# --- biçimler ---
# RREQ (makale Şekil 2). Tekrarlı üç alan düğüm başınadır: H_route 32 bit +
# P_coord (x 16 + y 16) = 8 bayt.
RREQ = MesajBicimi("RREQ", (
    ("kaynak", 32),
    ("hedef", 32),
    ("pkt_seq", 16),
    ("c_hop", 8),
    ("l_qt", 32),               # yoldaki en kötü (en büyük) bağ kalitesi
    ("t_ld", 32),               # yoldaki en büyük trafik yükü
), tekrarli=(
    ("h_route", 32),
    ("x", 16),
    ("y", 16),
))

# RFC 4728 §6.1 (DSR seçenek başlığı), §6.3 (Route Reply), §6.7 (Source Route).
# `ip_hedef` IP başlığının hedef adresidir; yükte taşınır, 4 bayt fazladan
# ödenir.
RREP = MesajBicimi("RREP", (
    ("dsr_baslik", 32),         # Next Header 8, F 1, Reserved 7, Len 16
    ("rrep_secenek", 24),       # Option Type 8, Opt Data Len 8, L|Res 8
    ("kaynak_rota_secenek", 32),  # Type 8, Len 8, F L Res Salvage SegsLeft 16
    ("ip_hedef", 32),
), tekrarli=(
    ("yol", 32),                # Route Reply Address[1..n] (hedef dâhil)
    ("donus", 32),              # Source Route Address[1..m] (kaynağa dönüş)
))

# RFC 4728 §6.1, §6.4 (Route Error), §6.7 (Source Route, RERR'i kaynağa taşır).
RERR = MesajBicimi("RERR", (
    ("dsr_baslik", 32),
    ("rerr_secenek", 32),       # Type 8, Len 8, Error Type 8, Res|Salvage 8
    ("hata_kaynagi", 32),       # bağı kopan düğüm
    ("hata_hedefi", 32),        # RERR'in gittiği kaynak düğüm
    ("ulasilamaz", 32),         # kopan bağın öteki ucu
    ("kaynak_rota_secenek", 32),
), tekrarli=(
    ("donus", 32),
))

VERI_BASLIK_BAYT: int = 4 + 4   # DSR seçenek başlığı + Source Route sabiti
ROTA_ADRES_BAYT: int = 4        # Source Route Address[i]
KONUM_BIT: int = 16             # P_coord'un bir koordinatı (metre)

# --- makale ---
AGIRLIK_BAG: float = 0.2        # Eş. 13 α
AGIRLIK_YUK: float = 0.2        # Eş. 13 β
AGIRLIK_UZAKLIK: float = 0.6    # Eş. 13 γ
N_RSSI: int = 4                 # Tablo 1'in örneği: R_x … R_x+3

# --- DSR §9 ---
REQUEST_PERIOD_S: float = 0.5
MAX_REQUEST_PERIOD_S: float = 10.0
MAX_REQUEST_REXMT: int = 16
BROADCAST_JITTER_S: float = 0.010
ROUTE_CACHE_TIMEOUT_S: float = 300.0

# --- makale ve DSR'nin değer vermediği sabitler (seçim) ---
# `t_wait`: RREQ'nun düğüm-ayrık seçenekleri hedefe yayın titreşimi (atlama
# başına ≤ 10 ms) ve kanal erişimiyle birkaç on ms içinde ulaşır. 0,1 s bunları
# toplar ve kaynağın ilk yeniden denemesinden (0,5 s) kısadır.
# Eş. 6 ve 7: geçmiş ve son ölçüm eşit ağırlıklı (0,5).
T_WAIT_S: float | None = 0.1
YUK_KANAL_SUZGECI: float | None = 0.5     # Eş. 6
YUK_KUYRUK_SUZGECI: float | None = 0.5    # Eş. 7

# --- Tablo 2 ---
# Eş. 8'in katsayıları, makalenin örneğinden çözüldü (modül başlığı).
YUK_KANAL_AGIRLIGI: float | None = 0.5    # γ (süzgeç kazancı)
YUK_DUZELTME: float | None = 0.02         # ε (düzeltme çarpanı)
