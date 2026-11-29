"""
DESPARETE 6 — karıştırma altındaki taktik İHA sürüsü için tek hedefli
yönlendirme protokolü; Faz 5-3'ün yeni tasarımı (`v2/18-YENI-TASARIM.md`,
kâğıtlar `v2/bilesen/B1`…`B7`, değerler ve bayraklar `v2/bilesen/00-DIZIN.md`).

Bu dosya kabuktur: yedi bileşeni simülatörün kancalarına bağlar ve olay
sırasını uygular. Kuralların kendisi bileşen modüllerindedir:

    desparete6_bicim      değerler, bayraklar, ortak birimler
    desparete6_komsu      B1 komşu ve bağın ölçüsü
    desparete6_kanit      B2 karıştırma kanıtı
    desparete6_bag        B3 bağın durumu
    desparete6_yol        B4 yol
    desparete6_iletim     B5 iletim kararı
    desparete6_kontrol    B6 kontrol iletileri
    desparete6_bekletme   B7 bekletme ve komut

🔒 OLAY SIRASI (her niyetli kancada; `v2/bilesen/01-BUTUNLUK.md` §4):
    1. B1'in zaman olayları (zaman aşımları, silmeler)
    2. gözlemin dağıtımı; kontrol iletisini B6 çözer
    3. B2 → B3 → B4 (kanıt, bağın durumu, yol); B7 B4'ün sonucunu okur
    4. paket varsa önce B7'nin cevabı, sonra B5'in kararı
    5. B6: olaylardan doğan ve planlı selam, B4'ün tur istekleri, uyandırmalar
    6. B7: yeniden sorma uyandırması
    7. beyanlar: kopma ve rota kuruldu (B4 kural 18); düşen paketin
       `rota_gecersiz`i kararla birlikte (B7 kural 4)
Niyet döndüremeyen kancalarda (`iletim_sonucu`, `cerceve_duyuldu`) yalnız 1.
ve 2. adım yapılır; gerisi bir sonraki niyetli kancada. B1'in olay listeleri
niyetli kancanın sonunda boşalır (B1 kural 18).

🔒 KÂHİN ERİŞİMİ YOK. Yalnız `sim2/gozlem/`i içe aktarır ve `00-DIZIN`'in
"gözlemin kullanımı" tablosundakini okur: `saat_s`, `mesgul_sure_s` (yalnız
karıştırma katmanı açıkken ister), `alinan_cerceve`, kontrol iletileri, MAC
sonuçları, çözülen çerçevenin göndereni, türü, hedefi ve veri başlığı, karar
anında paketin başlığı (hedef, kaynak, `kaynak_sira`, atlama sayısı), geçidin
kimliği. RSSI, ölçülen gürültü, konum, hız, kuyruk ve simülatörün komşu
listesi okunmaz (`kosum_beaconi = False`: kendi selamı var).
"""

from __future__ import annotations

from sim2.gozlem.karar import Beyan, Karar
from sim2.gozlem.kontrol import Uyandirma
from sim2.gozlem.pencere import Gozlem
from protokoller.desparete6_bag import BagDurumu
from protokoller.desparete6_bekletme import ETIKET as ETIKET_B7, Bekletme
from protokoller.desparete6_bicim import INF, TAM, Bayraklar, Degerler
from protokoller.desparete6_iletim import Iletim
from protokoller.desparete6_kanit import KaristirmaKaniti
from protokoller.desparete6_komsu import KomsuTablosu
from protokoller.desparete6_kontrol import SELAM, TUR_ISTEGI, KontrolIletileri
from protokoller.desparete6_yol import Yol

__all__ = ["Desparete6"]

_SANIYE = "saniye"                  # periyodik zamanlayıcının etiketi (B2 kural 1)


class Desparete6:
    """DESPARETE'nin Faz 5-3 yeni tasarımı."""

    ad = "desparete6"
    kosum_beaconi = False               # kendi selamı var (B6)

    __slots__ = ("kimlik", "gecit", "d", "b", "b1", "b2", "b3", "b4", "b5",
                 "b6", "b7")

    def __init__(self, kimlik: int, gecit: int | None,
                 bayraklar: Bayraklar = TAM,
                 degerler: Degerler | None = None) -> None:
        if gecit is None:
            raise ValueError("DESPARETE 6 tek hedeflidir: geçit gerekir "
                             "(yere toplama deseni)")
        if not 0 <= kimlik < 256:
            raise ValueError("selamın adres alanı 8 bit: düğüm < 256")
        d = degerler if degerler is not None else Degerler()
        self.kimlik, self.gecit, self.d, self.b = kimlik, gecit, d, bayraklar
        self.b1 = KomsuTablosu(d)
        self.b2 = KaristirmaKaniti(d, bayraklar)
        self.b3 = BagDurumu(d, bayraklar, gecit)
        self.b4 = Yol(kimlik, gecit, d, bayraklar)
        self.b5 = Iletim()
        self.b6 = KontrolIletileri(kimlik, d, bayraklar)
        self.b7 = Bekletme(kimlik, gecit, d, bayraklar)

    @property
    def kanal_dolulugu_ister(self) -> bool:
        """`mesgul_sure_s` yalnız karıştırma katmanı açıkken istenir (B2 §2)."""
        return self.b.katman_etkin

    # ==================================================================
    # Olay sırasının adımları
    # ==================================================================
    def _bas(self, t: float) -> None:
        """Adım 1 (her niyetli kancanın başı): B1'in zaman olayları; bileşen
        olaylarının boşalması (bir sonraki kancanın başında)."""
        self.b1.zaman_isle(t)
        self.b2.kanca_basi()
        self.b3.kanca_basi()
        self.b4.kanca_basi()

    def _orta(self, t: float) -> None:
        """Adım 3: B2 → B3 → B4; B7 B4'ün sonucunu (açlıktan çıkış) ve B1'in
        silinen komşularını okur."""
        self.b2.kayitlari_isle(self.b1)
        self.b3.guncelle(t, self.b1, self.b2)
        self.b4.guncelle(t, self.b1, self.b2, self.b3)
        self.b7.guncelle(t, self.b1, self.b4)

    def _son(self, t: float, etiket: str | None = None) -> tuple[list, list]:
        """Adım 5–7: B6'nın niyetleri, B7'nin uyandırması, beyanlar."""
        niyet = self.b6.adim(t, self.b1, self.b2, self.b3, self.b4, etiket)
        u = self.b7.uyandirma(t)
        if u is not None:
            niyet.append(Uyandirma(u[0], u[1]))
        beyan = [Beyan(tip, komsu=k) for tip, k in self.b4.beyanlar]
        self.b1.olaylari_bosalt()
        return niyet, beyan

    # ==================================================================
    # Kontrol kancaları (hepsi niyetli)
    # ==================================================================
    def zamanlayicilar(self) -> dict:
        return {_SANIYE: self.d.TIK_S}

    def zamanlayici_doldu(self, gozlem: Gozlem, etiket: str) -> tuple:
        """Saniyelik zamanlayıcı: B2'nin saniye sonu (kural 1–9)."""
        t = float(gozlem.saat_s)
        self._bas(t)
        self.b2.saniye(t, gozlem.mesgul_sure_s, gozlem.alinan_cerceve, self.b1)
        self._orta(t)
        niyet, beyan = self._son(t)
        return tuple(niyet) + tuple(beyan)

    def uyandi(self, gozlem: Gozlem, etiket: str) -> tuple:
        """B6'nın (selam, son tarih) ya da B7'nin (yeniden sorma)
        uyandırması; simülatör bekletme tamponunu bundan sonra döker."""
        t = float(gozlem.saat_s)
        self._bas(t)
        if etiket.startswith(ETIKET_B7):
            self.b7.uyandi(etiket)
        self._orta(t)
        niyet, beyan = self._son(t, etiket)
        return tuple(niyet) + tuple(beyan)

    def kontrol_alindi(self, gozlem: Gozlem, gonderen: int, bicim: str,
                       yuk, yayin: bool) -> tuple:
        """Adım 2: iletiyi B6 çözer; selamın sırası, aralığı ve oranı B1'e,
        biti B2'ye, ilanı B4'e; tur isteği B4'e."""
        t = float(gozlem.saat_s)
        self._bas(t)
        if bicim == SELAM.ad:
            c = self.b6.selam_coz(yuk)
            self.b1.selam_al(gonderen, t, c.sira, c.aralik_s, c.oran)
            self.b2.selam_al(gonderen, t, c.bit, self.b1)
            self.b4.ilan_al(gonderen, t, c.tur, c.maliyet, self.b1)
        elif bicim == TUR_ISTEGI.ad:
            istenen, kalan = self.b6.istek_coz(yuk)
            self.b4.istek_al(gonderen, t, istenen, kalan)
        self._orta(t)
        niyet, beyan = self._son(t)
        return tuple(niyet) + tuple(beyan)

    def iletim_basarisiz(self, gozlem: Gozlem, hedef: int | None,
                         tur: str) -> tuple:
        """MAC vazgeçti; sonucu `iletim_sonucu` önce kaydetti (B1 kural 8)."""
        t = float(gozlem.saat_s)
        self._bas(t)
        self._orta(t)
        niyet, beyan = self._son(t)
        return tuple(niyet) + tuple(beyan)

    # ==================================================================
    # Niyet döndürmeyen kancalar: yalnız adım 1 ve 2
    # ==================================================================
    def iletim_sonucu(self, gozlem: Gozlem, hedef: int, basarili: bool,
                      tekrar: int, tur: str) -> None:
        """B1 kural 2 ve 8 (K-151: gönderenin kendi MAC'inin bildiği)."""
        t = float(gozlem.saat_s)
        self.b1.zaman_isle(t)
        self.b1.veri_sonucu(hedef, t, basarili, tekrar, tur)
        return None

    def cerceve_duyuldu(self, gozlem: Gozlem, gonderen: int, tur: str,
                        hedef: int | None, rssi_dbm: int, paket) -> None:
        """B1 kural 2 (komşu hâlâ orada) · B7 kural 6 (geri iz). Alınan güç
        okunmaz (B1 §2)."""
        t = float(gozlem.saat_s)
        self.b1.zaman_isle(t)
        self.b1.cerceve_duyuldu(gonderen, t, tur)
        if paket is not None:
            self.b7.cerceve_duyuldu(t, gonderen, tur, hedef, paket.kaynak,
                                    paket.hedef, paket.kaynak_sira)
        return None

    # ==================================================================
    # Veri kararı (adım 4)
    # ==================================================================
    def sonraki_atlama(self, gozlem: Gozlem) -> Karar:
        t = float(gozlem.saat_s)
        p = gozlem.paket
        self._bas(t)
        if p is not None:                               # B4 kural 17 (tanı)
            self.b4.paket_gordu(p.kaynak, p.kaynak_sira, p.atlama_sayisi)
        self._orta(t)
        if p is None:
            niyet, beyan = self._son(t)
            return Karar(beyan=tuple(beyan), niyetler=tuple(niyet))
        cevap = self.b7.cevap(t, p.kaynak, p.hedef, p.kaynak_sira, self.b3,
                              self.b4)                  # B7 önce (kural 10)
        s = self.b5.karar(p.hedef == self.gecit, self.b4, cevap)
        niyet, beyan = self._son(t)
        if s.rota_gecersiz:
            beyan.append(Beyan("rota_gecersiz", komsu=p.hedef))
        return Karar(sonraki=s.sonraki, beklet=s.beklet, beyan=tuple(beyan),
                     niyetler=tuple(niyet))

    # ==================================================================
    # Koşum beacon'ı kullanılmaz · kimlik · teşhis
    # ==================================================================
    def beacon_yuku(self, gozlem: Gozlem) -> dict:
        return {}

    def beacon_alindi(self, gozlem: Gozlem, komsu: int, yuk) -> None:
        return None

    def kimlik_parametreleri(self) -> dict:
        """Davranışı değiştiren kurucu değerleri — koşu kimliğine girer
        (K-171)."""
        return {"gecit": self.gecit, "bayraklar": self.b, "degerler": self.d}

    def teshis(self, dugum: int) -> dict:
        """🔴 Yalnız sonuç satırına; karara GİRMEZ (en çok 32 alan). Sayaç
        grupları ad + değer demetidir (kayıp anatomisi aleti toplar)."""
        kanit = dict(self.b2.sayac)
        kanit["aciklanan_olay"] = self.b2.aciklanan_olay_sayisi()
        kapali = [s - b for b, s in self.b2.kendi_araliklar() if s != INF]
        kanit["aralik_kapali_s"] = sum(kapali)
        kanit["aralik_uzun"] = sum(1 for x in kapali if x > self.d.HARIC_UST_S)
        cikti: dict = {
            "bayraklar_adlari": Bayraklar.adlar(),
            "bayraklar": self.b.degerler(),
            "komsu_sayisi": len(self.b1.komsu_kumesi()),
            "ardil_var": self.b4.ardil is not None,
            "tur": self.b4.ilan()[0],
            "maliyet": self.b4.C,
        }
        for ad, sayac in (("komsu", self.b1.sayac), ("kanit", kanit),
                          ("bag", self.b3.sayac), ("yol", self.b4.sayac),
                          ("iletim", self.b5.sayac), ("kontrol", self.b6.sayac),
                          ("bekletme", self.b7.sayac)):
            cikti[f"{ad}_adlari"] = tuple(sayac)
            cikti[f"{ad}_sayac"] = tuple(sayac.values())
        return cikti
