"""OLSRv2 mesaj biçimleri, sabitleri ve gerçekleme kararları.

Kaynaklar (`v2/02` R5): RFC 7181 (OLSRv2), RFC 6130 (NHDP), RFC 5444 (tel
biçimi), RFC 5497 (zaman TLV'leri), RFC 5148 (titreşim), RFC 7779 (DAT
metriği); güncelleyenler RFC 7183, 7187, 7188, 7466. Referans uygulama olsrd2
(OONF, `protokol_kaynaklari/uygulama_kaynaklari/olsrd2/`, commit `477e716`).

RFC'nin MUST ve SHOULD'u uygulanır, MAY beyan edilir. olsrd2 yalnız RFC'nin
seçeneğe bıraktığı yerlerde izlenir, RFC dışı eklemeleri alınmaz (K-229;
`arsiv/teshis/olsrv2_2026-10-11/tasarim.md`).

Paket `olsrv2_rfc5444.py` ile RFC 5444'e göre kodlanır ve tekrarlı 8 bitlik tek
alanda taşınır (`HELLO`, `TC`). Paket başlığı 3 bayt (paket sıra numarası, DAT
için), HELLO başlığı 8 bayt, TC başlığı 12 bayttır.

Komşu ve metrik

  - Adres modeli: tek arayüz, tek adres; kaynak adresi arayüz adresidir (RFC
    7181 §7); düğüm k → 10.0.0.0 + k + 1.
  - Bağ kalitesi (NHDP §14, MAY) kullanılmaz: HYST_ACCEPT 1, HYST_REJECT 0,
    INITIAL_QUALITY 1, INITIAL_PENDING false. RFC 7466 bu yüzden uygulanmaz.
  - Bağ metriği DAT'tır (RFC 7779).
  - DAT gelen hızı sabit 1 Mbit/s'dir (802.11b temel hızı; RFC 7779 §8 sabit
    yapılandırmaya izin verir). Hız yalnız kullanılan bağlarda ölçülebilirdi;
    tek değer Dijkstra'nın sonucunu değiştirmez. olsrd2 de sürücüden hız
    alamayınca ETX'e iner (K-236).
  - DAT kayıp histerezisi ve hız süzgeci (RFC 7779 Ek C, D; bilgilendirici)
    kullanılmaz.
  - 802.11b yayını temel hızda gittiği için kayıp tahmini unicast için
    iyimserdir (RFC 7779 §3).
  - Bağ katmanı bildirimi kullanılmaz. Veri tamponu yoktur, rota yoksa paket
    düşer.

MPR ve rota

  - İlan edilen komşular (§17.3 madde 5, MAY): yalnız yönlendirme MPR
    seçicileri (olsrd2).
  - Bayrak MPR'lerinde metrik (§18.4): B seçeneği, metrik yerine 1. Bilinmeyen
    metrikli bağ ve 2-atlama demeti dışarıda kalır (olsrd2
    `_flooding_domain.metric = &_no_metric`; K-236).
  - MPR algoritması (§18, Ek B): WILL_ALWAYS, tek kapsayan, sonra W, R, D,
    küçük adres; adım 4 (isteğe bağlı) yok.
  - Yönlendirme MPR'lerinde d2(x, y) (§18.5): N2_in_metric. Metin
    "N2_out_metric" yazar, ama aynı paragrafın izin koşulu ve §4.6 gelen
    metriği kullanır; olsrd2 de öyle.
  - RFC 7187'nin yönlendirme MPR iyileştirmesi (MAY) yok.
  - 2-atlama rota kenarları (§19.1, Ek C.7, isteğe bağlı): yalnız başka yolu
    olmayan ve omurga düğümü (komşu ya da TC kaynağı) olmayan hedefe; metrik
    N2_out_metric.
  - Eşit metrikte az atlamalı yol (§19.2, SHOULD); eşitse komşu tercihi (Ek
    C.1: N_will_routing, MPR seçicisi), sonra küçük adres.

Mesajlar

  - Değişime yanıt olarak HELLO/TC (MAY) gönderilmez, yalnız periyodik.
  - Üretim titreşimi (RFC 5148 §5.1): aralık U(0, HP_MAXJITTER) ve U(0,
    TP_MAXJITTER) kısalır. İletme titreşimi (§5.3): U(0, F_MAXJITTER) gecikme.
  - Her pakette tek mesaj vardır; bağımsız titreşimli zamanlayıcılarda iki
    mesaj aynı anda çıkmaz (§13.2).
  - HELLO'da INTERVAL_TIME (SHOULD), TC'de INTERVAL_TIME ve hop count (MAY)
    konur (olsrd2). TC'ye gelen komşu metriği konmaz.
  - Simetrik olmayan göndericinin TC'si (§14.2 adım 1, isteğe bağlı) işlenir
    (olsrd2).
  - Bütünlük koruması (RFC 7183) kullanılmaz; tehdit modelinde mesaj
    sahteciliği yoktur (K-230), öteki protokoller de imzasızdır.
"""

from __future__ import annotations

from sim2.gozlem.kontrol import MesajBicimi

__all__ = [
    "HELLO", "TC",
    "HELLO_INTERVAL_S", "HELLO_MIN_INTERVAL_S", "REFRESH_INTERVAL_S",
    "H_HOLD_TIME_S", "L_HOLD_TIME_S", "N_HOLD_TIME_S", "I_HOLD_TIME_S",
    "HP_MAXJITTER_S", "HT_MAXJITTER_S",
    "TC_INTERVAL_S", "TC_MIN_INTERVAL_S", "T_HOLD_TIME_S", "A_HOLD_TIME_S",
    "RX_HOLD_TIME_S", "P_HOLD_TIME_S", "F_HOLD_TIME_S", "O_HOLD_TIME_S",
    "TP_MAXJITTER_S", "TT_MAXJITTER_S", "F_MAXJITTER_S", "TC_HOP_LIMIT",
    "WILL_NEVER", "WILL_DEFAULT", "WILL_ALWAYS", "WILL_FLOODING",
    "WILL_ROUTING", "MINIMUM_METRIC", "MAXIMUM_METRIC",
    "DAT_MAXIMUM_LOSS", "DAT_MINIMUM_BITRATE", "DAT_MEMORY_LENGTH",
    "DAT_REFRESH_INTERVAL_S", "DAT_HELLO_TIMEOUT_FACTOR",
    "DAT_SEQNO_RESTART_DETECTION", "DAT_RX_BITRATE_BPS",
    "MSG_HELLO", "MSG_TC", "MTLV_INTERVAL_TIME", "MTLV_VALIDITY_TIME",
    "MTLV_MPR_WILLING", "MTLV_CONT_SEQ_NUM", "CONT_COMPLETE",
    "ATLV_LOCAL_IF", "ATLV_LINK_STATUS", "ATLV_OTHER_NEIGHB",
    "ATLV_LINK_METRIC", "ATLV_MPR", "ATLV_NBR_ADDR_TYPE",
    "THIS_IF", "LOST", "SYMMETRIC", "HEARD", "MPR_FLOODING", "MPR_ROUTING",
    "ROUTABLE_ORIG", "ORIGINATOR", "ROUTABLE", "METRIK_GELEN_BAG",
    "METRIK_GIDEN_BAG", "METRIK_GELEN_KOMSU", "METRIK_GIDEN_KOMSU",
    "ADRES_TABANI",
]

# --- biçimler ---
# Tekrarlı tek alan: RFC 5444 paketinin baytları (`olsrv2_rfc5444.py`).
HELLO = MesajBicimi("HELLO", (), tekrarli=(("rfc5444", 8),))
TC = MesajBicimi("TC", (), tekrarli=(("rfc5444", 8),))

# --- RFC 6130 §15 ---
HELLO_INTERVAL_S: float = 2.0
HELLO_MIN_INTERVAL_S: float = HELLO_INTERVAL_S / 4
REFRESH_INTERVAL_S: float = HELLO_INTERVAL_S
H_HOLD_TIME_S: float = 3 * REFRESH_INTERVAL_S
L_HOLD_TIME_S: float = H_HOLD_TIME_S
N_HOLD_TIME_S: float = L_HOLD_TIME_S
I_HOLD_TIME_S: float = N_HOLD_TIME_S
HP_MAXJITTER_S: float = HELLO_INTERVAL_S / 4
HT_MAXJITTER_S: float = HP_MAXJITTER_S

# --- RFC 7181 §20 ---
O_HOLD_TIME_S: float = 30.0
TC_INTERVAL_S: float = 5.0
TC_MIN_INTERVAL_S: float = TC_INTERVAL_S / 4
T_HOLD_TIME_S: float = 3 * TC_INTERVAL_S
A_HOLD_TIME_S: float = T_HOLD_TIME_S
RX_HOLD_TIME_S: float = 30.0
P_HOLD_TIME_S: float = 30.0
F_HOLD_TIME_S: float = 30.0
TP_MAXJITTER_S: float = HP_MAXJITTER_S
TT_MAXJITTER_S: float = HT_MAXJITTER_S
F_MAXJITTER_S: float = TT_MAXJITTER_S
TC_HOP_LIMIT: int = 255

# --- RFC 7181 §5.6 ---
WILL_NEVER: int = 0
WILL_DEFAULT: int = 7
WILL_ALWAYS: int = 15
WILL_FLOODING: int = WILL_DEFAULT       # §20.7
WILL_ROUTING: int = WILL_DEFAULT
MINIMUM_METRIC: int = 1
MAXIMUM_METRIC: int = 16776960

# --- RFC 7779 ---
DAT_MAXIMUM_LOSS: int = 8               # §6
DAT_MINIMUM_BITRATE: int = 1000
DAT_MEMORY_LENGTH: int = 64             # §7.1
DAT_REFRESH_INTERVAL_S: float = 1.0
DAT_HELLO_TIMEOUT_FACTOR: float = 1.2
DAT_SEQNO_RESTART_DETECTION: int = 256
# RFC 7779 §8'in "static configuration" seçeneği: 802.11b temel hızı.
DAT_RX_BITRATE_BPS: int = 1_000_000

# --- IANA ---
MSG_HELLO, MSG_TC = 0, 1                         # RFC 6130 §18.2, 7181 §24.1
MTLV_INTERVAL_TIME, MTLV_VALIDITY_TIME = 0, 1    # RFC 5497 §7
MTLV_MPR_WILLING, MTLV_CONT_SEQ_NUM = 7, 8       # RFC 7181 §24.4
CONT_COMPLETE = 0
ATLV_LOCAL_IF, ATLV_LINK_STATUS, ATLV_OTHER_NEIGHB = 2, 3, 4   # RFC 6130
ATLV_LINK_METRIC, ATLV_MPR, ATLV_NBR_ADDR_TYPE = 7, 8, 9       # RFC 7181
THIS_IF = 0
LOST, SYMMETRIC, HEARD = 0, 1, 2
MPR_FLOODING, MPR_ROUTING = 1, 2                 # bit alanı (RFC 7188)
ORIGINATOR, ROUTABLE, ROUTABLE_ORIG = 1, 2, 3
# LINK_METRIC değerinin 0-3. bitleri (16 bitlik değerin en anlamlı dördü).
METRIK_GELEN_BAG = 0x8000
METRIK_GIDEN_BAG = 0x4000
METRIK_GELEN_KOMSU = 0x2000
METRIK_GIDEN_KOMSU = 0x1000

# Adres modeli: düğüm k → 10.0.0.0 + k + 1.
ADRES_TABANI: int = 0x0A000000
