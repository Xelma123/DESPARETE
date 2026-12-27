"""Gönderim: bir çerçevenin havaya çıkışı ve sonucu.

`kosu.py` olay döngüsünü, bu modül çerçevenin havaya verilmesini yürütür:
kimler duyar, kimin geri çekilmesi donar, hangi sayaçlar artar. Fonksiyonlar
`Kosu`yu ilk argüman olarak alır.
"""

from __future__ import annotations

from dataclasses import replace

from sim2.cekirdek.degismezler import dogrula
from sim2.kanal.cerceve import cerceve_kur
from sim2.kanal.girisim import Iletim
from sim2.kosum.dugum import Dugum
from sim2.yapilandirma.konfig import HIZLAR_BPS

__all__ = ["alim_say", "beacon_cercevesi", "beacon_gonder", "gonder",
           "veri_gonder", "veri_cercevesi_kur", "iletime_basla", "vazgec",
           "rota_adres_bayti"]


def rota_adres_bayti(dugumler) -> int:
    """Protokolün kaynak rotasında adres başına baytı, yoksa 0 (K-232).

    DSR ailesinde rota veri paketinin başlığında taşınır; her adres çerçeveyi
    uzatır ve yönlendirme ek yüküne sayılır.
    """
    degerler = {int(getattr(d.protokol, "rota_adres_bayt", 0))
                for d in dugumler}
    dogrula(len(degerler) == 1, "düğümlerin rota adres baytı farklı")
    deger = degerler.pop()
    dogrula(deger >= 0, "rota adres baytı negatif olamaz")
    return deger


def veri_cercevesi_kur(kur, dugumler) -> tuple:
    """Koşunun veri çerçevesi: `(çerçeve, başlık baytı, süresi)` (K-151).

    Protokol sınıfı isteğe bağlı `veri_baslik_bayt` ile her veri paketine
    eklediği yönlendirme başlığını bildirir. Kurulum protokolden bağımsız
    kalır, başlıklı çerçeve koşuda türer. Başlığın süresi iki çerçevenin
    farkıdır.
    """
    basliklar = {int(getattr(d.protokol, "veri_baslik_bayt", 0))
                 for d in dugumler}
    dogrula(len(basliklar) == 1, "düğümlerin veri başlığı farklı")
    baslik = basliklar.pop()
    dogrula(baslik >= 0, "veri başlığı negatif olamaz")
    k = kur.konfig
    if k.hiz_uyarlamasi:
        # Hız uyarlamasında koşunun en uzun veri çerçevesi (en düşük hız)
        # alınır; iletim defterinin budaması bunu kapsamalıdır. Asıl çerçeve
        # gönderimde seçilir (K-177).
        yuk = cerceve_kur(k, "veri", hiz_bps=HIZLAR_BPS[0])
        cerceve = (cerceve_kur(k, "veri", bayt=k.paket_bayt + baslik,
                               hiz_bps=HIZLAR_BPS[0]) if baslik else yuk)
        return cerceve, baslik, cerceve.sure_s - yuk.sure_s
    if not baslik:
        return kur.veri_cercevesi, 0, 0.0
    cerceve = cerceve_kur(k, "veri", bayt=k.paket_bayt + baslik)
    return cerceve, baslik, cerceve.sure_s - kur.veri_cercevesi.sure_s


def _hizda_veri_cerceveleri(kosu, hiz: float, ek: int = 0) -> tuple:
    """Verilen hızda `(başlıklı çerçeve, yük çerçevesi)`, önbellekli (K-177).
    `ek` kaynak rotasının baytıdır (K-232)."""
    anahtar = ("veri", hiz) if not ek else ("veri", hiz, ek)
    c = kosu._cerceve_onbellegi.get(anahtar)
    if c is None:
        k = kosu.kur.konfig
        yuk = cerceve_kur(k, "veri", hiz_bps=hiz)
        baslik = kosu.veri_baslik_bayt + ek
        baslikli = (cerceve_kur(k, "veri", bayt=k.paket_bayt + baslik,
                                hiz_bps=hiz)
                    if baslik else yuk)
        c = kosu._cerceve_onbellegi[anahtar] = (baslikli, yuk)
    return c


def _rotali_cerceve(kosu, ek: int):
    """Hız uyarlaması kapalıyken kaynak rotalı veri çerçevesi, önbellekli
    (K-232)."""
    anahtar = ("veri_rota", ek)
    c = kosu._cerceve_onbellegi.get(anahtar)
    if c is None:
        k = kosu.kur.konfig
        c = kosu._cerceve_onbellegi[anahtar] = cerceve_kur(
            k, "veri", bayt=k.paket_bayt + kosu.veri_baslik_bayt + ek)
    return c


def alim_say(kosu, sonuc) -> None:
    """Bir alım denemesinin sonucunu sayar. Önbelge, gövde ve yarı çift
    sonuçlarının hepsi buradan geçer (`Σ sebep = toplam deneme`)."""
    if sonuc is None:
        return
    kosu.kur.sayaclar.artir(sonuc.sebep)
    if sonuc.yakalama:
        kosu.kur.sayaclar.artir("alim_yakalama")


def beacon_cercevesi(kosu, ek_bayt: int):
    """Beacon çerçevesi, protokolün taşıdığı yük kadar uzar (K-111).

    Yük yoksa kurulumdaki çerçeve döner. Boyuta göre önbelleklenir; beacon koşu
    başına yaklaşık 14 000 kez gönderilir.
    """
    if ek_bayt == 0:
        return kosu.kur.beacon_cercevesi
    cerceve = kosu._cerceve_onbellegi.get(ek_bayt)
    if cerceve is None:
        cerceve = cerceve_kur(kosu.kur.konfig, "beacon",
                              bayt=kosu.kur.konfig.beacon_bayt + ek_bayt)
        kosu._cerceve_onbellegi[ek_bayt] = cerceve
    return cerceve


def beacon_gonder(kosu, d: Dugum, t: float) -> None:
    """Beacon'ı havaya verir; çekişme kararı `kosu._beacon`da verilmiştir.

    Bedel çerçevenin boyutundan okunur.
    """
    yuk, ek_bayt = d.beacon_yuku(t)
    cerceve = beacon_cercevesi(kosu, ek_bayt)
    s = kosu.kur.sayaclar
    s.artir("beacon_gonderilen")
    s.artir("kontrol_cerceve")
    s.ekle("kontrol_bayt", cerceve.bayt)
    s.ekle("kontrol_airtime_s", cerceve.sure_s)
    gonder(kosu, d.kimlik, Iletim(d.kimlik, cerceve, t,
                                  kosu.kur.kanal.yayilim.verici_gucu_w),
           ("beacon", yuk))


def gonder(kosu, n: int, iletim: Iletim, yuk) -> None:
    """Çerçeveyi havaya verir: duyanlara olay, gönderene bitiş.

    Duyma kümesi geometriktir (girişim menzili, `kurulum.py`). Hem alım
    denemesini hem geri çekilme donmasını aynı küme belirler.
    """
    t = kosu.olaylar.simdi
    if kosu.dugumler[n].olu:
        return                  # ölümden önce zamanlanmış onay
    kosu.dugumler[n].mesgul_guncelle(t)          # durum değişmeden önce
    kosu.dugumler[n].gonderim_ekle(t, iletim.cerceve.sure_s)    # K-180
    kosu.kur.kanal.ortam.ekle(iletim)
    alim_say(kosu, kosu.dugumler[n].alici.gonderime_basla(t))
    bitis = t + iletim.cerceve.sure_s
    for m in range(kosu.kur.dugum_sayisi):
        d = kosu.dugumler[m]
        if m == n or d.olu or not d.duyar_mi(n, t):      # ölü düğüm duymaz
            continue
        # Varış d/c sonradır (K-175); anahtar kapalıyken gecikme 0.
        g = d.gecikme_s(n, t)
        kosu.olaylar.ekle(t + g, kosu._cerceve_geldi, m, iletim, yuk)
        kosu.olaylar.ekle(bitis + g, kosu._cerceve_bitti, m, iletim, yuk)
        # Güç kipinde (K-174) donma alım kararından sonra, `_cerceve_geldi`de
        # yapılır: önbelge kilitlendiyse ya da enerji ED eşiğini aştıysa.
        if not d.guc_kipi:
            if g > 0.0:                 # donma varış anında
                kosu.olaylar.ekle(t + g, kosu.dondur, d, t + g)
            else:
                kosu.dondur(d, t)
    kosu.olaylar.ekle(bitis, kosu._iletim_bitti, n, iletim, yuk)


def veri_gonder(kosu, d: Dugum, paket, hedef: int) -> None:
    """Uçuştaki paketi bir kez gönderir (ilk deneme ya da yeniden deneme).

    Yük paketin yanında uçuş numarasını taşır; alıcı tekrarları, gönderen onayı
    bununla eşler.
    """
    cerceve, yuk = kosu.veri_cercevesi, kosu.kur.veri_cercevesi
    baslik_s = kosu.veri_baslik_sure_s
    baslik = kosu.veri_baslik_bayt
    # Kaynak rotasının adresleri başlıktadır (K-232): çerçeveyi uzatır ve
    # yönlendirme ek yüküne sayılır.
    ek = kosu.rota_adres_bayt * len(paket.rota)
    if d.hiz_denetcisi is not None:                      # K-177
        cerceve, yuk = _hizda_veri_cerceveleri(
            kosu, d.hiz_denetcisi.hiz(hedef), ek)
        baslik_s = cerceve.sure_s - yuk.sure_s
    elif ek:
        cerceve = _rotali_cerceve(kosu, ek)
        baslik_s = cerceve.sure_s - yuk.sure_s
    if ek:
        baslik += ek
        # İletim defterinin budama penceresi en uzun çerçeveyi kapsamalıdır
        # (`kosu.py`).
        kosu._temizleme_s = max(kosu._temizleme_s, 2.0 * cerceve.sure_s)
    iletim = Iletim(d.kimlik, cerceve, kosu.olaylar.simdi,
                    kosu.kur.kanal.yayilim.verici_gucu_w)
    s = kosu.kur.sayaclar
    s.artir("mac_deneme")
    # Veri düzlemi yalnız yükü sayar; protokolün başlığı yönlendirme ek yüküdür
    # ve ayrı sayılır (K-151).
    s.ekle("veri_bayt", yuk.bayt)
    s.ekle("veri_airtime_s", yuk.sure_s)
    if baslik:
        s.ekle("veri_baslik_bayt", baslik)
        s.ekle("veri_baslik_airtime_s", baslik_s)
    d.dcf.gonderime_basladi()
    d.dcf.onay_bekle()
    d.onay_bekle(True)
    d.iletim_kaydet(iletim, hedef, None)
    gonder(kosu, d.kimlik, iletim, ("veri", (paket, hedef, d.ucus_no)))


def iletime_basla(kosu, d: Dugum) -> None:
    """Geri çekilme bitti, sıradaki çerçeve havaya çıkıyor.

    Protokole atlama başına bir kez sorulur; uçuşta paket varsa bu bir yeniden
    denemedir ve aynı komşuya gider.

    Protokol kuyruk başındaki paket için "beklet" derse paket tampona geçer ve
    sıradaki sorulur (K-131). Paket kuyruk başında bekletilseydi tek bir
    rotasız paket bütün kuyruğu tıkardı. Rotası olmayan paket düşerse düğüm
    çekişmeye yeniden başlar.
    """
    if d.ucustaki is not None:
        veri_gonder(kosu, d, d.ucustaki, d.ucus_hedefi)
        return
    while not d.kuyruk.bos_mu:
        # Eşin sonraki atlaması kopya anında verilmiştir, protokole yeniden
        # sorulmaz (D-23, K-231).
        zorunlu = d.kopya_sonraki_al(d.kuyruk.bak())
        if zorunlu is not None:
            kosu.kur.korunum.kuyruktan_al()
            kosu.kur.sayaclar.artir("mac_gonderim_istegi")
            d.ucusa_al(d.kuyruk.al(), zorunlu)
            veri_gonder(kosu, d, d.ucustaki, zorunlu)
            return
        karar = d.sonraki_atlama(d.kuyruk.bak(), kosu.olaylar.simdi)
        if karar.beklet:
            d.beklemeye_al(d.kuyruk.al(), kosu.olaylar.simdi, kosu.olaylar)
            continue
        if karar.sonraki is None:
            d.kuyruk.al()
            # Düşme sebebi beyana göre seçilir (K-134): rota hiç bulunamadıysa
            # `hedef_yok`, rota vardı ve koptuysa `rota_gecersiz` (RFC 3561
            # §6.11), protokol paketi bilerek taşımıyorsa `politika` (K-171).
            sebep = ("politika" if karar.beyanlar("politika")
                     else "rota_gecersiz" if karar.beyanlar("rota_gecersiz")
                     else "hedef_yok")
            d.dus(sebep, nereden="kuyruk")
            d.dcf.vazgec()
            kosu.cekismeye_basla(d)
            return
        kosu.kur.korunum.kuyruktan_al()
        kosu.kur.sayaclar.artir("mac_gonderim_istegi")
        paket = d.kuyruk.al()
        if karar.rota is not None:                       # K-232
            paket = replace(paket, rota=karar.rota)
        d.ucusa_al(paket, karar.sonraki)
        for i, komsu in enumerate(karar.kopyalar):       # D-23, K-231
            no = kosu.kopya_no.get(paket.kimlik, 0) + 1
            kosu.kopya_no[paket.kimlik] = no
            d.kopya_kuyruga_al(paket, komsu, no,
                               karar.kopya_rotalari[i]
                               if karar.kopya_rotalari else None)
        veri_gonder(kosu, d, d.ucustaki, karar.sonraki)
        return
    # Kuyruğun tamamı tampona geçti, gönderilecek veri yok. Paketleri tamponun
    # yeniden sorulması (`kosum/kontrol.py`) ya da süre sınırı geri getirir.
    d.dcf.vazgec()
    kosu.cekismeye_basla(d)


def vazgec(kosu, d: Dugum) -> None:
    """Yeniden deneme hakkı bitti.

    Paket el değiştirdiyse düşürülmez: alıcıya geçmiştir ve defterde artık
    uçuşta değildir.
    """
    devredildi = d.devredildi
    d.ucustan_indir()
    if not devredildi:
        d.dus("iletim_basarisiz", nereden="ucus")
    kosu.cekismeye_basla(d)
