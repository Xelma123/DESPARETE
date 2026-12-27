"""AODV mesaj biçimleri ve RFC 3561 sabitleri.

`MesajBicimi` alanları bit genişliğiyle listeler, boyut bu listeden hesaplanır
(`13` §02.1). Genişlikler RFC 3561 §5'in paket tablolarındandır: RREQ 24 bayt,
RREP 20 bayt, RERR 4 + 8 × hedef bayt (`tests2/test_aodv.py` denetler).

RFC'de RREQ'in TTL'i IP başlığındadır. Simülatörün kontrol düzleminde IP TTL
alanı olmadığı için burada yükte taşınır ve 1 bayt fazladan ödenir: RREQ 24
yerine 25 bayt (çerçevede 88 yerine 89, %1,1). Bu AODV'yi biraz pahalı
gösterir.

Uygulanmayan RFC özellikleri (`06` §4.4 madde 4):

  - Yerel onarım (§6.12). MAY'dir ve ns-3'te yoktur. Karıştırma altında kopma
    sık olduğu için yokluğu AODV'yi zayıflatabilir; sonuçlarla birlikte anılır.
  - RREP-ACK mesajı (§5.4). Kara liste uygulanır (§6.8, K-194); tetiği RREP'in
    bağ katmanı onayının gelmemesidir ve RFC buna izin verir ("absence of a
    link-layer or network-layer acknowledgment"). ns-3 RREP-ACK'yi yalnız ara
    düğüm, komşusu olan bir hedef için yanıt verirken ister. Burada unicast
    RREP'in 802.11 onayı aynı tek yönlü bağı sezer. Hangi mesajın başarısız
    olduğu `iletim_sonucu` ile komşu başına gönderim sırasından eşlenir
    (K-244); eşleme kayarsa RREP sayılır.
  - Çok arayüzlü düğüm ve alt ağ öneki (§5.2 Prefix Sz). Tek arayüz, düz
    adresleme.

RFC'nin seçeneğe bıraktığı yerde ns-3'ün varsayılan davranışı alınır (K-244):

  - Karşılıksız RREP (§6.3, §6.6.3): her RREQ'te G bayrağı kurulur (ns-3
    `GratuitousReply` varsayılanı). Yanıt veren ara düğüm hedefe karşılıksız
    RREP'i unicast gönderir; iletilen RREQ'te G korunur.
  - RERR'in iletim biçimi (§6.11): öncül tekse ona unicast, çoksa yayın (ns-3
    `SendRerrMessage`). (ii) durumunda veri kaynağına geçerli rota varsa onun
    sonraki atlamasına unicast, yoksa yayın (`SendRerrWhenNoRouteToForward`).

`AODV-k` ile eklenenler (K-242):

  - §6.2'nin önceki atlama ömrü: önceki atlama, kaynağa giden girdinin sonraki
    atlamasıdır (ns-3 `RouteInput`: `toOrigin.GetNextHop()`). O komşunun
    canlılığı da tazelenir, ama yalnız zaten komşuysa.
  - Yayın titreşimi: RREQ, HELLO ve RERR `U(0, YAYIN_TITRESIMI_S)` gecikmeyle
    gönderilir. ns-3 tam sayı ms çeker (`GetInteger(0, 10)`), burada sürekli
    dağılım kullanılır. HELLO zamanlayıcısının başlangıç fazı ns-3'te `U(0, 100
    ms)`, burada `U(0, HELLO_INTERVAL)`dır (`13` §03.5).
  - MY_ROUTE_TIMEOUT = 2 · max(PATH_DISCOVERY_TIME, ACTIVE_ROUTE_TIMEOUT) =
    11,2 s. RFC §10'un metni "MUST be at least 2 * PATH_DISCOVERY_TIME" der,
    aynı bölümün tablosu 6 s verir; MUST ve ns-3 izlenir.

`AOMDV-f` aynı çekirdeği kullandığı için bu değişiklikleri miras alır.

Kod RFC 3561 ile kural kural karşılaştırıldı (K-208,
`arsiv/teshis/aodv_sadakat_2026-09-30/denetim.md`). RFC'nin sustuğu ya da
çeliştiği yerde ns-3 izlenir:

  - §6.1 ("sırayı RREQ'tekiyle büyüğüne çıkar") ile §6.6.1 ("yalnız bir
    fazlasıysa artır") çelişir; ns-3 gibi §6.6.1 uygulanır.
  - §6.9: etkin rota geçerli girdi olarak yorumlanır; HELLO son aralıkta yayın
    yoksa gönderilir.

ns-3'ün RFC'de olmayan üç eklemesi alınmadı: rotası RREQ göndereninden geçen
ara düğümün RREQ'i düşürmesi, kaynağın keşifte her RREP'i kabul etmesi, RREP'in
güncelleme olmasa da iletilmesi.

HELLO'nun son yayın anı ve §10 pencereleri −∞'dan başlar (K-215); sonuç düğümün
saat ofsetine bağlı olmaz.
"""

from __future__ import annotations

from sim2.gozlem.kontrol import MesajBicimi

__all__ = [
    "RREQ", "RREP", "RERR",
    "TIP_RREQ", "TIP_RREP", "TIP_RERR",
    "ACTIVE_ROUTE_TIMEOUT_S", "HELLO_INTERVAL_S", "ALLOWED_HELLO_LOSS",
    "NET_DIAMETER", "NODE_TRAVERSAL_TIME_S", "RREQ_RETRIES",
    "MY_ROUTE_TIMEOUT_S", "DELETE_PERIOD_K", "TTL_START", "TTL_INCREMENT",
    "TTL_THRESHOLD", "TIMEOUT_BUFFER", "RREQ_RATELIMIT", "RERR_RATELIMIT",
    "NET_TRAVERSAL_TIME_S", "PATH_DISCOVERY_TIME_S", "DELETE_PERIOD_S",
    "BLACKLIST_TIMEOUT_S", "halka_suresi_s", "SONSUZ_SIRA",
    "YAYIN_TITRESIMI_S", "BAYRAK_G", "BAYRAK_U",
]

# --- RFC 3561 §10, Configuration Parameters ---
# Değerler RFC'nin varsayılanlarıdır (`02` §R1, `06` §4.2).
ACTIVE_ROUTE_TIMEOUT_S: float = 3.0        # 3,000 ms
HELLO_INTERVAL_S: float = 1.0              # 1,000 ms
ALLOWED_HELLO_LOSS: int = 2
NET_DIAMETER: int = 35
NODE_TRAVERSAL_TIME_S: float = 0.040       # 40 ms
RREQ_RETRIES: int = 2
DELETE_PERIOD_K: int = 5                   # "K = 5 recommended"
# Genişleyen halka araması (§6.4)
TTL_START: int = 1
TTL_INCREMENT: int = 2
TTL_THRESHOLD: int = 7
TIMEOUT_BUFFER: int = 2
# Hız sınırları (§10): saniyede en çok bu kadar RREQ/RERR yayını
RREQ_RATELIMIT: int = 10
RERR_RATELIMIT: int = 10

# RFC'nin türettiği değerler
NET_TRAVERSAL_TIME_S: float = 2 * NODE_TRAVERSAL_TIME_S * NET_DIAMETER
PATH_DISCOVERY_TIME_S: float = 2 * NET_TRAVERSAL_TIME_S
# §10: "MUST be at least 2 * PATH_DISCOVERY_TIME", yani 11,2 s (K-242; ns-3 `2
# * std::max(m_pathDiscoveryTime, m_activeRouteTimeout)`).
MY_ROUTE_TIMEOUT_S: float = 2 * max(PATH_DISCOVERY_TIME_S,
                                    ACTIVE_ROUTE_TIMEOUT_S)
DELETE_PERIOD_S: float = DELETE_PERIOD_K * max(ACTIVE_ROUTE_TIMEOUT_S,
                                               HELLO_INTERVAL_S)
# Kara liste süresi (§6.8, §10; K-194). Genişleyen halka araması
# kullanıldığında RFC §10'un formülü: {[(TTL_THRESHOLD -
# TTL_START)/TTL_INCREMENT] + 1 + RREQ_RETRIES} * NET_TRAVERSAL_TIME = (3 + 1 +
# 2) × 2,8 s = 16,8 s.
BLACKLIST_TIMEOUT_S: float = (
    ((TTL_THRESHOLD - TTL_START) // TTL_INCREMENT) + 1 + RREQ_RETRIES
) * NET_TRAVERSAL_TIME_S
# Yayın titreşimi (K-242). RFC 3561 değer vermez; ns-3 RREQ, HELLO ve RERR'i
# `GetInteger(0, 10)` ms sonra gönderir.
YAYIN_TITRESIMI_S: float = 0.010


def halka_suresi_s(ttl: int) -> float:
    """`RING_TRAVERSAL_TIME` (RFC §10):

        2 * NODE_TRAVERSAL_TIME * (TTL_VALUE + TIMEOUT_BUFFER)
    """
    return 2 * NODE_TRAVERSAL_TIME_S * (ttl + TIMEOUT_BUFFER)


# "Bilinmeyen sıra numarası". RFC'de sıra numaraları 1'den başladığı için 0 bu
# anlamda kullanılır. U bayrağı biçimde yine durur ve bayt bedeli ödenir.
SONSUZ_SIRA: int = 0

# §5.1 RREQ bayrakları, sıra J, R, G, D, U (en anlamlı bit J). U hedef
# sırasının bilinmediğini gösterir ve `SONSUZ_SIRA` ile birlikte kurulur; G
# karşılıksız RREP ister (K-244).
BAYRAK_G: int = 0b00100
BAYRAK_U: int = 0b00001

# --- RFC 3561 §5, Message Formats ---

# §5.1: Type(8), J R G D U(5), Reserved(11), Hop Count(8), RREQ ID(32), Dest
# IP(32), Dest Seq(32), Orig IP(32), Orig Seq(32) = 192 bit = 24 bayt. `ttl`
# RFC'de IP başlığındadır, burada yükte 8 bit olarak taşınır (modül başlığı).
RREQ = MesajBicimi("RREQ", (
    ("tip", 8),
    ("bayraklar", 5),          # J, R, G, D, U
    ("ayrilmis", 11),
    ("atlama", 8),
    ("rreq_kimlik", 32),
    ("hedef", 32),
    ("hedef_sira", 32),
    ("kaynak", 32),
    ("kaynak_sira", 32),
    ("ttl", 8),                # RFC'de IP başlığında
))

# §5.2: Type(8), R A(2), Reserved(9), Prefix Sz(5), Hop Count(8), Dest IP(32),
# Dest Seq(32), Orig IP(32), Lifetime(32) = 160 bit = 20 bayt. HELLO ayrı bir
# mesaj değildir (§6.9): TTL'i 1 olan, hedefi kendisi olan bir RREP'tir.
RREP = MesajBicimi("RREP", (
    ("tip", 8),
    ("bayraklar", 2),          # R, A
    ("ayrilmis", 9),
    ("onek_boyu", 5),
    ("atlama", 8),
    ("hedef", 32),
    ("hedef_sira", 32),
    ("kaynak", 32),
    ("omur_ms", 32),
))

# §5.3: Type(8), N(1), Reserved(15), DestCount(8) + DestCount × (Unreachable
# Dest IP(32) + Unreachable Dest Seq(32)) = 4 + 8 × n bayt. Ulaşılamaz hedef
# listesi `tekrarli` alandır (`13` §02.1).
RERR = MesajBicimi("RERR", (
    ("tip", 8),
    ("bayraklar", 1),          # N
    ("ayrilmis", 15),
    ("hedef_sayisi", 8),
), tekrarli=(
    ("ulasilamaz", 32),
    ("ulasilamaz_sira", 32),
))

# RFC §5'in tip numaraları
TIP_RREQ: int = 1
TIP_RREP: int = 2
TIP_RERR: int = 3
