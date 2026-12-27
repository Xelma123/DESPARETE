"""Teslim: paketin el değiştirmesi.

Paket, alıcı çerçeveyi çözdüğü anda el değiştirir; onay geldiğinde değil:

    alıcı çözdü        paket alıcının kuyruğunda, defterde el değişti
    onay kayboldu      gönderen bilmez, yeniden gönderir
    tekrar geldi       alıcı bastırır ama yine onaylar
    gönderen vazgeçti  paketi düşüremez, paket alıcıdadır

El değiştirme onaya bağlansaydı onayı kaybolan paket hem kaybolmuş hem alıcının
kuyruğunda sayılırdı.

Tekrarlar `(gönderen, uçuş_no)` ile bastırılır. Uçuş numarası her atlamada
artar, yeniden denemede sabit kalır; böylece yönlendirme döngüsünde aynı
paketin aynı komşuya ikinci gelişi tekrar sayılmaz.
"""

from __future__ import annotations

from sim2.cekirdek.degismezler import dogrula
from sim2.kanal.girisim import Iletim
from sim2.kosum import kontrol
from sim2.kosum.dugum import Dugum
from sim2.kosum.gonderim import gonder

__all__ = ["veri_alindi", "onay_alindi"]


def veri_alindi(kosu, d: Dugum, gonderen: int, bilgi) -> None:
    """Veri çerçevesi çözüldü; bu düğüme adresliyse el değiştirir ve onaylanır.
    """
    paket, hedef, ucus_no = bilgi
    if hedef != d.kimlik:
        return                          # bu düğüme adresli değil
    # PSR'nin payı: adreslenen alıcı gövdeyi hatasız çözdü. Yeniden denemenin
    # başarılı alımı da sayılır.
    kosu.kur.sayaclar.artir("veri_alim_hedefte")
    if not d.tekrar_mi(gonderen, ucus_no):
        d.gorduk(gonderen, ucus_no)
        kosu.dugumler[gonderen].devret(ucus_no)
        _yerlestir(kosu, d, paket)
    _onay_zamanla(kosu, d, gonderen, ucus_no)


def _yerlestir(kosu, d: Dugum, paket) -> None:
    """Paket el değiştirdi: teslim edilir, kuyruğa girer ya da düşer. Üç yol da
    deftere yazılır."""
    if paket.hedef == d.kimlik:
        if kosu.kur.paket_defteri.teslim_edildi_mi(paket.kimlik):
            # Eşi önce varmış, ikinci kez teslim sayılmaz (D-23, K-231).
            kosu.kur.korunum.kopya_bastir()
            return
        kosu.kur.korunum.teslim_et()
        kosu.kur.sayaclar.artir("teslim_paket")
        kosu.kur.paket_defteri.teslim_edildi(paket.kimlik, kosu.olaylar.simdi)
        return
    kosu.kur.korunum.ucustan_kuyruga()
    kosu.kur.sayaclar.artir("aktarilan_paket")
    # TTL aktarmada düşer; kalan 1 ise paket ilerletilemez.
    if paket.ttl_kalan <= 1:
        d.dus("ttl", nereden="kuyruk")
        return
    if d.kuyruga_al(paket.ttl_azalt(), uretim=False):
        kosu.cekismeye_basla(d)


def _onay_zamanla(kosu, d: Dugum, gonderen: int, ucus_no: int) -> None:
    """SIFS sonra onay. Tekrarlara da onay verilir; yoksa onayı bir kez
    kaybolan paket gönderen vazgeçene kadar yeniden denenirdi."""
    cerceve = kosu.kur.onay_cercevesi
    onay = Iletim(d.kimlik, cerceve,
                  kosu.olaylar.simdi + kosu.kur.zamanlar.sifs_s,
                  kosu.kur.kanal.yayilim.verici_gucu_w)
    s = kosu.kur.sayaclar
    s.artir("kontrol_cerceve")
    s.ekle("kontrol_bayt", cerceve.bayt)
    s.ekle("kontrol_airtime_s", cerceve.sure_s)
    kosu.olaylar.ekle(onay.baslangic_s, gonder, kosu, d.kimlik, onay,
                      ("onay", (gonderen, ucus_no)))


def onay_alindi(kosu, n: int, bilgi) -> None:
    """Onay `n` düğümünde çözüldü; `n` göndericinin kendisiyse gönderen serbest
    kalır.

    Onayı başka bir düğümün çözmesi göndericiye bilgi vermez (K-115). Uçuş
    numarası eşleşmeyen onay bayattır ve yok sayılır; eşleşiyorsa paket el
    değiştirmiş olmalıdır.
    """
    hedef, ucus_no = bilgi
    if n != hedef:
        return                          # başka düğüm çözdü, gönderen bilmez
    d = kosu.dugumler[hedef]
    if not d.onay_bekleniyor or ucus_no != d.ucus_no:
        return
    dogrula(d.devredildi, "onay geldi ama paket el değiştirmemiş — "
                          "alım ile onayın modeli ayrışmış")
    komsu = d.ucus_hedefi             # uçuştan indirilmeden ve
    deneme = d.dcf.deneme             # DCF sayacı sıfırlanmadan önce okunur
    d.arf_bildir(komsu, True)         # K-177
    d.onay_bekle(False)
    d.ucustan_indir()
    d.dcf.onay_geldi()
    d.iletim_sonucu("onay")
    kosu.kur.sayaclar.artir("mac_gonderim_basarili")
    kontrol.iletim_sonucu(kosu, d, komsu, True, deneme, "veri")
    kosu.cekismeye_basla(d)
