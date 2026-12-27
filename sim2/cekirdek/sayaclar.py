"""Sayaç kayıt defteri.

Bütün sayaçlar `TANIMLAR` listesinde tanımlanır. Tek bir `Sayaclar` nesnesi
vardır; MAC, kanal, kuyruk ve sürücü onu artırır. Anlık görüntü, pencere ikizi
ve sonuç sözlüğü `TANIMLAR`dan türer, ikinci bir sayaç listesi tutulmaz.

Pencere ikizi (`*_pencere`) her sayacın ölçüm penceresindeki değeridir. Kontrol
baytının %16,62-23,03'ü pencere dışında üretildiği ve bu oran kola göre
değiştiği için kollar tüm koşu değerleriyle karşılaştırılamaz.

Üç sayaç türü vardır:

    sayim    tam sayı, monoton artan   ikiz = fark
    birikim  float, monoton artan      ikiz = fark
    tepe     maksimum                  farkla türetilemez, ayrı izlenir

İkiz `[pencere başı, pencere sonu)` aralığını sayar, boşalma aralığını saymaz.
Periyodik kontrol trafiği boşalmada da sürer, tepkisel protokollerin keşfi ise
susar; boşalma sayılsaydı NRL iki protokol ailesinde farklı şişerdi (~%10).

`pencere_icinde_olculdu`, koşu bittikten sonra yazılan ama pencerede ölçülmüş
sayaçlar içindir (`kopma_fiziksel`): değeri hem ham sayaca hem pencere anlık
görüntüsüne yazar.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from sim2.cekirdek.degismezler import dogrula

__all__ = [
    "SayacTanimi", "Turev", "TANIMLAR", "Sayaclar",
    "sayac_semasi_hash", "PENCERE_SONEKI", "kume_uyeleri",
]

PENCERE_SONEKI = "_pencere"

Tur = Literal["sayim", "birikim", "tepe"]


@dataclass(frozen=True, slots=True)
class SayacTanimi:
    ad: str
    tur: Tur
    aciklama: str
    # Varsayılan açık. Kapatmak `ikizsiz_gerekce` yazmayı gerektirir (aşağıdaki
    # yükleme denetimi).
    pencere_ikizi: bool = True
    ikizsiz_gerekce: str = ""
    # Kâhin sayaç: simülatörün bilgisiyle yazılır, yalnız rapora girer;
    # protokol göremez.
    kahin: bool = False
    # Kapalı küme üyeliği. Bazı sayaçlar bir bütünün parçalarıdır ve toplamları
    # denetlenir (ör. alım sonuçları: `Σ sebep = toplam deneme`). Kümeye
    # eklenen sayaç toplam denetimine kendiliğinden girer.
    kume: str = ""


@dataclass(frozen=True, slots=True)
class Turev:
    """İki sayacın oranı. Tüm koşu ve pencere sürümü birlikte türer.

    `ek_pay`: paya eklenen sayaçlar (K-151). Boş demette oran değişmez ve şema
    özetine girmez.
    """
    ad: str
    pay: str
    payda: str
    aciklama: str
    olcek: float = 1.0
    ek_pay: tuple[str, ...] = ()


# --- sayaç tanımları ---
TANIMLAR: tuple[SayacTanimi | Turev, ...] = (
    # --- veri düzlemi ---
    SayacTanimi("uretilen_paket", "sayim", "ölçüm penceresinde doğan paket"),
    SayacTanimi("teslim_paket", "sayim", "hedefine ulaşan benzersiz paket"),
    SayacTanimi("aktarilan_paket", "sayim", "ara düğümde ileri iletilen"),

    # --- MAC / PHY ---
    SayacTanimi("mac_gonderim_istegi", "sayim",
                "MAC'e verilen çerçeve — paket-atlama başına BİR kez, "
                "yeniden denemeler HARİÇ"),
    SayacTanimi("mac_gonderim_basarili", "sayim",
                "gönderenin ONAYLA başarılı saydığı çerçeve — "
                "`mac_basari_orani`nın payı",
                kume="iletim_sonucu"),
    SayacTanimi("mac_deneme", "sayim", "yeniden denemeler dâhil iletim"),
    # PSR'nin payı alıcı tarafında sayılır (K-113, `07` §18 Y1): çerçevenin
    # alıcıda CRC denetiminden geçmesi. Onayı kaybolan iletimde veri alınmıştır
    # ama gönderen başarısız sayar, bu yüzden onaya dayalı oran PSR değildir.
    # Tekrarlar dâhildir, payda `mac_deneme` de yeniden denemeleri sayar.
    SayacTanimi("veri_alim_hedefte", "sayim",
                "adreslenen alıcının gövdesini hatasız çözdüğü veri iletimi — "
                "tekrarlar dâhil; PSR'nin payı"),
    SayacTanimi("mac_vazgecme", "sayim", "yeniden deneme hakkı bitti"),
    # Onay gelmemesinin iki sebebi ayrı sayılır: veri alıcıya ulaşmadı ya da
    # ulaştı ama onay kayboldu (`Dugum.devredildi`).
    SayacTanimi("mac_onaysiz_veri", "sayim",
                "onay gelmedi ve veri çerçevesi alıcıya ULAŞMADI — "
                "çarpışma, gövde hatası, alıcı meşgul ya da yarı çift yönlü",
                kume="iletim_sonucu"),
    SayacTanimi("mac_kayip_askida", "sayim",
                "onay beklenirken gönderen öldü — deneme sonuçsuz kaldı "
                "(`v2/15` C1, K-180)", kume="iletim_sonucu"),
    SayacTanimi("mac_onaysiz_onay", "sayim",
                "onay gelmedi ama veri ULAŞMIŞTI — kaybolan şey ONAYDI. "
                "Gönderen bunu bilemez ve yeniden dener; 802.11'in temel "
                "ikilemi", kume="iletim_sonucu"),

    # Alım sonuçları: kapalı küme, toplamı denetlenir.
    SayacTanimi("alim_basarili", "sayim", "gövde başarıyla çözüldü",
                kume="alim_sonucu"),
    SayacTanimi("alim_red_yari_cift", "sayim", "alıcı o an gönderiyordu",
                kume="alim_sonucu"),
    SayacTanimi("alim_red_mesgul", "sayim", "alıcı başka çerçeveye kilitliydi",
                kume="alim_sonucu"),
    SayacTanimi("alim_red_onbelge", "sayim", "önbelge kilidi kurulamadı",
                kume="alim_sonucu"),
    SayacTanimi("alim_red_per", "sayim", "kilitlendi ama gövde hatalı",
                kume="alim_sonucu"),
    SayacTanimi("alim_yakalama", "sayim", "güçlü çerçeve zayıfı ezdi (capture)"),

    # --- kontrol düzlemi ---
    SayacTanimi("kontrol_cerceve", "sayim", "gönderilen kontrol çerçevesi"),
    SayacTanimi("kontrol_bayt", "birikim", "kontrol düzlemi baytı"),
    SayacTanimi("kontrol_airtime_s", "birikim", "kontrol düzlemi kanal zamanı"),
    SayacTanimi("veri_bayt", "birikim",
                "veri düzlemi baytı — protokolün veri BAŞLIĞI HARİÇ (K-151)"),
    SayacTanimi("veri_airtime_s", "birikim",
                "veri düzlemi kanal zamanı — protokol başlığı HARİÇ (K-151)"),
    # Protokolün her veri paketine eklediği yönlendirme başlığı (K-151).
    # Çerçevenin süresini ve hataya açık bitlerini artırır, ama maliyeti
    # yönlendirme ek yükü sayılır ve `nrl_bayt` ile `nrl_airtime`in payına
    # girer. Başlık taşımayan protokolde 0 kalır.
    SayacTanimi("veri_baslik_bayt", "birikim",
                "veri paketindeki protokol başlığı baytı"),
    SayacTanimi("veri_baslik_airtime_s", "birikim",
                "veri paketindeki protokol başlığının kanal zamanı"),
    # Her unicast sonucunun protokole bildirimi (K-151).
    SayacTanimi("sonuc_bildirimi", "sayim",
                "protokole bildirilen unicast sonucu (veri ve kontrol)"),
    # Çözülen her çerçevenin protokole bildirimi (`v2/15` B1).
    SayacTanimi("duyma_bildirimi", "sayim",
                "protokole bildirilen çözülmüş çerçeve (`cerceve_duyuldu`)"),
    SayacTanimi("beacon_gonderilen", "sayim", "yayınlanan beacon"),
    SayacTanimi("beacon_alinan", "sayim", "başarıyla alınan beacon"),

    # --- kontrol defteri (K-112) ---
    # `kosum/kontrol_durum.py`deki düğüm defterinin koşu toplamı. Defterin alan
    # adları buradan türer (`kontrol_` öneki atılır); `KontrolDurumu.say` düğüm
    # defterini ve bu sayacı aynı çağrıda artırır. Koşu sonunda her alanda Σ
    # düğüm defteri = sayaç olmalıdır. Kontrol düzlemi kullanmayan protokolde
    # hepsi sıfır kalır.
    SayacTanimi("kontrol_istenen", "sayim",
                "protokolün istediği kontrol mesajı", kume="kontrol_defteri"),
    SayacTanimi("kontrol_kuyruk_tasmasi", "sayim",
                "kontrol kuyruğu dolu, mesaj atıldı", kume="kontrol_defteri"),
    SayacTanimi("kontrol_yayin_gonderilen", "sayim",
                "havaya çıkıp biten yayın mesajı", kume="kontrol_defteri"),
    SayacTanimi("kontrol_unicast_onaylanan", "sayim",
                "onayı gönderene ulaşan unicast mesaj", kume="kontrol_defteri"),
    SayacTanimi("kontrol_unicast_vazgecilen", "sayim",
                "yeniden deneme hakkı biten unicast mesaj",
                kume="kontrol_defteri"),
    SayacTanimi("kontrol_iletim", "sayim",
                "kontrol mesajı iletimi — yeniden denemeler dâhil",
                kume="kontrol_defteri"),
    SayacTanimi("kontrol_teslim_yayin", "sayim",
                "yayın mesajının alıcı başına teslimi", kume="kontrol_defteri"),
    SayacTanimi("kontrol_teslim_unicast", "sayim",
                "unicast mesajın hedefe teslimi", kume="kontrol_defteri"),
    SayacTanimi("kontrol_tekrar_bastirilan", "sayim",
                "hedefte bastırılan unicast tekrarı", kume="kontrol_defteri"),
    SayacTanimi("kontrol_baskasina_adresli", "sayim",
                "çözülen ama başka düğüme adresli unicast",
                kume="kontrol_defteri"),
    SayacTanimi("kontrol_periyodik_ates", "sayim",
                "periyodik zamanlayıcı ateşi", kume="kontrol_defteri"),
    SayacTanimi("kontrol_dinamik_istenen", "sayim",
                "istenen dinamik uyandırma", kume="kontrol_defteri"),
    SayacTanimi("kontrol_dinamik_ates", "sayim",
                "ateşlenen dinamik uyandırma", kume="kontrol_defteri"),
    # MAC'in bir unicast çerçeveden vazgeçtiği protokole bildirildi.
    SayacTanimi("kontrol_basarisiz_bildirim", "sayim",
                "protokole bildirilen MAC vazgeçmesi",
                kume="kontrol_defteri"),
    # Titreşimle geciktirilen kontrol mesajı. İstenen = ateşlenen + bekleyen
    # (`kontrol_durum.py`).
    SayacTanimi("kontrol_jitter_istenen", "sayim",
                "titreşimle geciktirilen kontrol mesajı",
                kume="kontrol_defteri"),
    SayacTanimi("kontrol_jitter_ates", "sayim",
                "titreşimi dolup kuyruğa giren kontrol mesajı",
                kume="kontrol_defteri"),

    # --- kuyruk ve TTL ---
    SayacTanimi("kuyruk_tasmasi", "sayim", "kuyruk dolu, paket atıldı"),
    SayacTanimi("ttl_olumu", "sayim", "TTL tükendi"),
    SayacTanimi("hedef_yok", "sayim", "protokol sonraki atlamayı seçemedi"),
    # Adı, `tampon_dusen` gibi, düşme sebebinden ayrı tutulur.
    SayacTanimi("dugum_kaybi_dusen", "sayim",
                "düğüm öldü, paketi düştü — düşme sebebi `dugum_kaybi` "
                "(K-180)"),
    SayacTanimi("politika_dusen", "sayim",
                "protokol paketi politikası gereği taşımadı — düşme sebebi "
                "`politika` (K-171)"),
    SayacTanimi("en_yuksek_doluluk", "tepe", "kuyruktaki en yüksek paket sayısı"),

    # --- rota bekleme tamponu (K-131) ---
    # `tampon_giris` hiç tamponlamayan protokolü, tamponlayıp hep çözenden
    # ayırır. Tamponsuz protokolde üçü de sıfır kalır.
    SayacTanimi("tampon_giris", "sayim",
                "rota bekleme tamponuna giren paket — yeniden girişler dâhil"),
    # Adı düşme sebebinden (`tampon_asimi`) ayrıdır
    # (`test_IKINCI_bir_sayac_listesi_YOK`).
    SayacTanimi("tampon_dusen", "sayim",
                "tamponun paket ya da süre tavanı aşıldı, paket düştü — "
                "düşme sebebi `tampon_asimi`"),
    SayacTanimi("en_yuksek_tampon", "tepe",
                "rota bekleme tamponundaki en yüksek paket sayısı"),

    # --- rota olayları ---
    SayacTanimi("kopma_fiziksel", "sayim",
                "SINR eşiği altına inen bağ — GEOMETRİDEN bilinir", kahin=True),
    SayacTanimi("kopma_algilanan", "sayim",
                "protokolün kopma BEYAN ettiği olay"),
    SayacTanimi("kopma_rota_gecersiz", "sayim",
                "kopma yüzünden geçersizleşen rota"),
    SayacTanimi("rota_kurtarildi", "sayim", "COR'un PAYI — yeniden kurulan yol"),
    SayacTanimi("rota_etkilendi", "sayim", "COR'un PAYDASI — etkilenen yol"),

    # --- ölçüm ---
    SayacTanimi("islenen_olay", "sayim", "olay kuyruğunda işlenen olay",
                pencere_ikizi=False,
                ikizsiz_gerekce="Bir performans/teşhis sayacıdır, bir ölçüm "
                                "büyüklüğü değil; pencere payı bir sonuca "
                                "girmiyor."),

    # --- türevler ---
    # PDR burada değil, yalnız paket defterinden doğum kohortuyla hesaplanır
    # (`olcum/metrikler.py`). İkiz farkı teslimi ve doğumu ayrı kümelerde
    # sayardı.
    # PSR (K-115): pay alıcı tarafı, payda `mac_deneme`. Onaya dayalı oran
    # `mac_basari_orani`dır; ikisinin farkı onay kaybıdır.
    Turev("psr", "veri_alim_hedefte", "mac_deneme",
          "PSR — alıcının hatasız çözdüğü veri iletimi / deneme, yeniden "
          "denemeler dâhil. PDR ile BİRLİKTE okunur"),
    Turev("mac_basari_orani", "mac_gonderim_basarili", "mac_deneme",
          "onaya dayalı MAC başarı oranı — 11 Eylül 2026'ya kadar `psr` "
          "adını taşıyordu"),
    Turev("nrl_cerceve", "kontrol_cerceve", "teslim_paket",
          "teslim başına kontrol çerçevesi"),
    Turev("nrl_bayt", "kontrol_bayt", "veri_bayt",
          "veri baytı başına yönlendirme ek yükü baytı — kontrol + veri "
          "paketindeki protokol başlığı (K-151)",
          ek_pay=("veri_baslik_bayt",)),
    Turev("nrl_airtime", "kontrol_airtime_s", "veri_airtime_s",
          "veri kanal zamanı başına yönlendirme ek yükü kanal zamanı — "
          "kontrol + veri paketindeki protokol başlığı (K-151)",
          ek_pay=("veri_baslik_airtime_s",)),
    Turev("cor", "rota_kurtarildi", "rota_etkilendi",
          "iletişim kurtarma oranı"),
    Turev("algilama_duyarliligi", "kopma_algilanan", "kopma_fiziksel",
          "protokol gerçek kopmaların ne kadarını GÖRÜYOR"),
)

_SAYACLAR: tuple[SayacTanimi, ...] = tuple(
    t for t in TANIMLAR if isinstance(t, SayacTanimi))
_TUREVLER: tuple[Turev, ...] = tuple(
    t for t in TANIMLAR if isinstance(t, Turev))
_ADLAR: frozenset[str] = frozenset(t.ad for t in _SAYACLAR)

# Kurulum denetimi: modül yüklenirken bir kez.
dogrula(len(_ADLAR) == len(_SAYACLAR), "sayaç adı tekrarlı")
for _t in _TUREVLER:
    dogrula(_t.pay in _ADLAR, f"türev payı tanımsız sayaç: {_t.pay}")
    dogrula(_t.payda in _ADLAR, f"türev paydası tanımsız sayaç: {_t.payda}")
    for _e in _t.ek_pay:
        dogrula(_e in _ADLAR, f"türev ek payı tanımsız sayaç: {_e}")
dogrula(len({t.ad for t in _TUREVLER}) == len(_TUREVLER), "türev adı tekrarlı")
dogrula(not (_ADLAR & {t.ad for t in _TUREVLER}), "sayaç ve türev adı çakışıyor")
# Pencere ikizi kapatılan sayacın gerekçesi yazılı olmalıdır.
for _t in _SAYACLAR:
    dogrula(_t.pencere_ikizi or _t.ikizsiz_gerekce.strip(),
            f"{_t.ad!r}: pencere ikizi kapatılmış ama `ikizsiz_gerekce` boş. "
            f"Ölçüldü — kontrol baytının %16,62–23,03'ü pencere DIŞINDA "
            f"üretiliyor ve çarpıklık kola göre değişiyor; ikizsiz bir sayaç "
            f"eşleştirilmiş karşılaştırmayı YANLI yapar.")
    dogrula(not (_t.pencere_ikizi and _t.ikizsiz_gerekce),
            f"{_t.ad!r}: ikizi var ama `ikizsiz_gerekce` yazılmış — "
            f"gerekçe bayat.")


def kume_uyeleri(kume: str) -> tuple[str, ...]:
    """Bir kapalı kümenin üyeleri; `TANIMLAR`dan türetilir."""
    dogrula(bool(kume), "küme adı boş olamaz")
    uyeler = tuple(t.ad for t in _SAYACLAR if t.kume == kume)
    dogrula(bool(uyeler), f"boş küme: {kume!r}")
    return uyeler


def sayac_semasi_hash() -> str:
    """`TANIMLAR`ın parmak izi; sonuç satırına yazılır.

    Şema özeti farklı olan iki satır karşılaştırılamaz.
    """
    import hashlib
    h = hashlib.blake2b(digest_size=8)
    for t in TANIMLAR:
        if isinstance(t, SayacTanimi):
            h.update(f"S|{t.ad}|{t.tur}|{t.pencere_ikizi}|{t.kahin}"
                     f"|{t.kume}".encode())
        else:
            h.update(f"T|{t.ad}|{t.pay}|{t.payda}|{t.olcek}".encode())
            if t.ek_pay:
                h.update(f"|+{'+'.join(t.ek_pay)}".encode())
        h.update(b"\x1f")
    return h.hexdigest()


class Sayaclar:
    """Koşu boyunca tek örnek. Bütün katmanlar bunu artırır."""

    __slots__ = ("_deger", "_pencere_bas", "_pencere_son", "_tepe_pencere",
                 "_pencere_acik")

    def __init__(self) -> None:
        self._deger: dict[str, float] = {t.ad: 0.0 for t in _SAYACLAR}
        self._pencere_bas: dict[str, float] | None = None
        # Pencere kapandığı andaki anlık görüntü. `None` ise pencere henüz
        # kapanmamıştır ve ikiz şimdiki değere göre okunur.
        self._pencere_son: dict[str, float] | None = None
        # `tepe` farkla türetilemez, pencere boyunca ayrı izlenir.
        self._tepe_pencere: dict[str, float] = {
            t.ad: 0.0 for t in _SAYACLAR if t.tur == "tepe"}
        self._pencere_acik = False

    # --- artırma ---
    def artir(self, ad: str, adet: int = 1) -> None:
        try:
            self._deger[ad] += adet
        except KeyError:
            raise KeyError(f"tanımsız sayaç: {ad!r} — TANIMLAR'a ekle") from None

    def ekle(self, ad: str, deger: float) -> None:
        try:
            self._deger[ad] += deger
        except KeyError:
            raise KeyError(f"tanımsız sayaç: {ad!r} — TANIMLAR'a ekle") from None

    def tepe_guncelle(self, ad: str, deger: float) -> None:
        if ad not in self._tepe_pencere:
            raise KeyError(f"{ad!r} bir 'tepe' sayacı değil")
        if deger > self._deger[ad]:
            self._deger[ad] = deger
        if self._pencere_acik and deger > self._tepe_pencere[ad]:
            self._tepe_pencere[ad] = deger

    def oku(self, ad: str) -> float:
        return self._deger[ad]

    @property
    def pencere_basladi(self) -> bool:
        """Pencere açıldı mı (sonradan kapanmış olsa bile).

        Yalnız ikizin var olup olmadığını söyler: pencere hiç açılmadıysa ikiz
        `None` olur (`disa_ver`). Bir olayın ikize girip girmediği
        `pencere_acik` ile sorulur.
        """
        return self._pencere_bas is not None

    @property
    def pencere_acik(self) -> bool:
        """Pencere şu an açık mı. Mesaj biçimi dökümü (`kosum/kontrol.py`) de
        bu ölçütü kullanır; dökümün toplamı `kontrol_iletim` ile denetlenir
        (`v2/13` §03.11)."""
        return self._pencere_acik

    # --- pencere ---
    def pencere_baslat(self) -> None:
        self._pencere_bas = dict(self._deger)
        self._pencere_son = None
        self._tepe_pencere = {a: 0.0 for a in self._tepe_pencere}
        self._pencere_acik = True

    def pencere_bitir(self) -> None:
        """Pencere ikizini dondurur (modül başlığı)."""
        dogrula(self._pencere_bas is not None,
                "pencere_bitir çağrıldı ama pencere hiç açılmamıştı")
        self._pencere_son = dict(self._deger)
        self._pencere_acik = False

    def pencere_icinde_olculdu(self, ad: str, adet: float) -> None:
        """Koşu sonunda yazılan ama pencerede ölçülmüş bir büyüklük.

        Tek çağıranı `kosum/kosu.py::_fiziksel_kopmalari_say`dır.
        `kopma_fiziksel` koşu bittikten sonra geometriden, pencere aralığı için
        hesaplanır; `artir` ile yazılsaydı donmuş pencerenin ikizi 0 çıkardı.
        Pencere hiç açılmadıysa yalnız ham değer artar, ikiz `None` kalır.
        """
        self.artir(ad, adet)
        if self._pencere_son is not None:
            self._pencere_son[ad] += adet

    # --- çıktı ---
    def disa_ver(self) -> dict[str, float | None]:
        """Ham sayaçlar, pencere ikizleri ve türevler; adların hepsi
        `TANIMLAR`dan gelir."""
        cikti: dict[str, float | None] = {}
        bas = self._pencere_bas
        # Pencere kapandıysa oradaki anlık görüntü, kapanmadıysa şimdiki değer.
        son = self._pencere_son if self._pencere_son is not None else self._deger

        for t in _SAYACLAR:
            cikti[t.ad] = self._deger[t.ad]
            if not t.pencere_ikizi:
                continue
            ikiz = t.ad + PENCERE_SONEKI
            if bas is None:
                # Pencere hiç açılmadıysa ölçüm yoktur (0 değil).
                cikti[ikiz] = None
            elif t.tur == "tepe":
                cikti[ikiz] = self._tepe_pencere[t.ad]
            else:
                cikti[ikiz] = son[t.ad] - bas[t.ad]

        for tv in _TUREVLER:
            cikti[tv.ad] = _oran(_pay(cikti, tv, ""), cikti.get(tv.payda),
                                 tv.olcek)
            cikti[tv.ad + PENCERE_SONEKI] = _oran(
                _pay(cikti, tv, PENCERE_SONEKI),
                cikti.get(tv.payda + PENCERE_SONEKI), tv.olcek)
        return cikti

    def ikizsiz_rapor(self) -> dict[str, tuple[float, str]]:
        """Isınmada artmış ama ikizi olmayan sayaçlar, gerekçeleriyle."""
        bas = self._pencere_bas
        if bas is None:
            return {}
        return {t.ad: (bas[t.ad], t.ikizsiz_gerekce) for t in _SAYACLAR
                if not t.pencere_ikizi and bas[t.ad] > 0.0}


def _pay(cikti: dict, tv: Turev, sonek: str) -> float | None:
    """Türevin payı: `pay` + `ek_pay`. Biri `None` ise sonuç `None`."""
    toplam = cikti.get(tv.pay + sonek)
    for e in tv.ek_pay:
        deger = cikti.get(e + sonek)
        if toplam is None or deger is None:
            return None
        toplam += deger
    return toplam


def _oran(pay: float | None, payda: float | None, olcek: float) -> float | None:
    """Payda sıfırsa `None` döner; `0.0` ölçülmemiş hücreyi ortalamaya sokardı.
    """
    if pay is None or payda is None or payda == 0:
        return None
    return olcek * pay / payda
