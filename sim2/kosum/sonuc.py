"""Sonuç satırı: bir koşunun kaydı ve onu diske yazan yazıcı.

Satırın bölümleri kendi kayıt defterlerinden türer: sayaçlar
`cekirdek/sayaclar.py`den, konfig `Konfig.sozluk()`ten, metrikler
`olcum/metrikler.py`den. Elle yazılan yalnız bölüm adlarıdır; bu dosyada sözlük
literali kullanılmaz (test).

Uzun taramalar ortasında kesilebildiği için her satırdan sonra `fsync` yapılır.

Korunum ya da mutabakat tutmayan koşu dosyaya yazılır ve `gecerli=False` taşır;
analiz bu satırları dışlar ve sayar.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any, Iterable

from sim2.cekirdek import kimlik as K
from sim2.cekirdek.degismezler import dogrula
from sim2.cekirdek.rng import akis_listesi_hash
from sim2.cekirdek.sayaclar import kume_uyeleri, sayac_semasi_hash
from sim2.kosum.kontrol import kontrol_korunumu, kontrol_teshisi
from sim2.kosum.kurulum import Kurulum
from sim2.yapilandirma.kapsam import kapsam_bolumu
from sim2.yapilandirma.kokenler import kova_sayimi
from sim2.olcum.metrikler import metrik_sozlugu

__all__ = ["BOLUMLER", "TEDAVI_ALANLARI", "korunum_bolumu",
           "sonuc_satiri", "SatirYazici"]

# Satırın bölümleri; içerikleri türetilir.
BOLUMLER: tuple[str, ...] = (
    "kimlik", "ortam", "konfig", "kapsam", "metrikler", "korunum",
    "ham", "teshis",
)

# `kapsam`: satır kendi kapsam sınırlarını taşır.
# `ham`: paket defterinin ham listeleri. `analiz/` (sim2'yi içe aktaramaz)
# yüzdelik ve evre metriklerini buradan yeniden üretir. Tam uzunlukta satır
# ~0,5 MB'tır, %98'i `ham`dır.

# İki kolun ayrılabileceği alanlar. `kurulum_hash` bunları dışarıda bırakır;
# başka bir alan farklıysa kollar karşılaştırılamaz.
TEDAVI_ALANLARI: tuple[str, ...] = ("kol", "senaryo", "tohum", "not_",
                                    "trafik_deseni", "tehdit_senaryosu",
                                    # K-180 eksenleri
                                    "kayip_dugum_sayisi", "kayip_bas_s",
                                    "kayip_bitis_s", "telemetri_paket_hizi_hz",
                                    "komut_paket_hizi_hz", "akis_paket_hizi_hz",
                                    # Rician K ekseni (K-215): birincil 10 dB,
                                    # 6 ve 15 dB keşifsel
                                    "rician_k_db",
                                    # bağ uzunluğu ekseni (K-259): alımda ek
                                    # kayıp, referansta 0, duyarlılıkta 6 ve 12
                                    "ek_alim_kaybi_db")


def _kimlik_bolumu(kur: Kurulum, dugumler: tuple[Any, ...],
                   protokol_adi: str) -> dict[str, Any]:
    konfig = kur.konfig
    sozluk = konfig.sozluk()
    arac = K.arac_hash()
    kurulum = K.kurulum_hash(sozluk, TEDAVI_ALANLARI)
    tedavi = K.tedavi_hash(sozluk, TEDAVI_ALANLARI)
    protokol = _protokol_parmak_izi(dugumler, protokol_adi)
    evren = K.evren_hash(_evren(kur))
    sayac_sema = sayac_semasi_hash()
    akis_listesi = akis_listesi_hash()
    return dict(zip(
        ("kosu_kimligi", "calisma_kimligi", "zaman_damgasi_utc", "arac_hash",
         "kurulum_hash", "tedavi_hash", "protokol_hash", "evren_hash",
         "sayac_semasi_hash", "akis_listesi_hash", "kol", "protokol",
         "senaryo", "tohum", "not_"),
        (K.kosu_kimligi(arac=arac, kurulum=kurulum, tedavi=tedavi,
                        protokol=protokol, kol=konfig.kol,
                        tohum=konfig.tohum, sayac_semasi=sayac_sema,
                        akis_listesi=akis_listesi),
         K.calisma_kimligi(), K.zaman_damgasi_utc(), arac, kurulum, tedavi,
         protokol, evren, sayac_sema, akis_listesi, konfig.kol, protokol_adi,
         konfig.senaryo, konfig.tohum, konfig.not_)))


def _protokol_parmak_izi(dugumler: tuple[Any, ...], protokol_adi: str) -> str:
    """Protokolün kodu ve bildirdiği parametrelerden `protokol_hash` (K-171).

    Sınıfın modülü bir paketteyse paketin tamamı özetlenir, tek dosyalık
    modülde o dosya. Havuz işçisinde modül adı `__mp_main__` olduğu için dosya
    adı kullanılır. Protokol `kimlik_parametreleri()` tanımlıyorsa onun
    `repr`leri de özete girer.
    """
    kod: set[str] = set()
    parametre: set[str] = set()
    for d in dugumler:
        sinif = type(d.protokol)
        ad = sinif.__module__.split(".")[0]
        yollar = getattr(sys.modules.get(ad), "__path__", None)
        if yollar:
            kod.add(f"{ad}:{sinif.__qualname__}:"
                    f"{K.arac_hash(Path(next(iter(yollar))))}")
        else:
            dosya = Path(sys.modules[sinif.__module__].__file__)
            kod.add(f"{dosya.name}:{sinif.__qualname__}:"
                    f"{K.dosya_hash(dosya)}")
        bildiren = getattr(d.protokol, "kimlik_parametreleri", None)
        if bildiren is not None:
            parametre.add(sinif.__qualname__ + ":" + ";".join(
                f"{k}={v!r}" for k, v in sorted(bildiren().items())))
    return K.protokol_hash(ad=protokol_adi, kod=kod, parametreler=parametre)


def _akis_siniflari(kur: Kurulum) -> dict[int, str] | None:
    """Yere toplamada akış → `telemetri` (geçide) ya da `komut` (geçitten)
    (K-171).

    Komut akışı azdır; tek PDR'de toplansaydı kaybı görünmezdi. Eşler arası
    desende sınıf yoktur, `None` döner.
    """
    gecit = kur.konfig.gecit
    if gecit is None:
        return None
    return {a.kimlik: ("telemetri" if a.hedef == gecit else "komut")
            for a in kur.trafik.akislar}


def karistirici_cizelgesi(kur: Kurulum) -> tuple[float, float] | None:
    """Karıştırıcının yayın çizelgesi `(açık_s, sessiz_s)`, evre metrikleri
    için (K-209). Karıştırıcı yoksa ya da sürekliyse `None`.

    Tanımlar tehdit ailesinden (`kanal/tehdit.py`) okunur. Çizelgeli ailede
    üyelerin çizelgesi tek ve ofseti sıfır olmalıdır (bugün yalnız
    `derin_sizma`).
    """
    if kur.kanal.karistirici is None:
        return None
    from sim2.kanal.tehdit import tehdit_tanimlari
    yayinlar = {t.yayin for t in (tehdit_tanimlari(kur.konfig) or ())}
    cizelgeli = [y for y in yayinlar if y.duzen != "surekli"]
    if not cizelgeli:
        return None
    dogrula(len(yayinlar) == 1 and cizelgeli[0].ofset_s == 0.0,
            "evre metrikleri tek ve ofsetsiz bir çizelge ister")
    return (cizelgeli[0].acik_s, cizelgeli[0].sessiz_s)


def _evren(kur: Kurulum) -> tuple[tuple[int, float, int, int], ...]:
    """Ölçüm penceresindeki paket evreni: `(kimlik, doğum, kaynak, hedef)`.

    Kaynak ve hedef, defterden değil üretecin akış tablosundan okunur.
    """
    cikti = []
    for paket, akis_kimligi, dogum_s in kur.paket_defteri.dogumlar(True):
        akis = kur.trafik.akis(akis_kimligi)
        cikti.append((paket, dogum_s, akis.kaynak, akis.hedef))
    return tuple(cikti)


def korunum_bolumu(kur: Kurulum, dugumler: Iterable[Any]) -> dict[str, Any]:
    """Korunum denklemi ve mutabakat; biri tutmazsa satır geçersizdir."""
    # Rota bekleme tamponundaki paketler defterde "kuyrukta" sayılır (K-131),
    # burada da eklenir.
    dugumler = tuple(dugumler)
    kuyrukta = (sum(len(k) for k in kur.kuyruklar)
                + sum(len(d.bekleyenler) for d in dugumler))
    # El değiştirmiş paket uçuşta sayılmaz: gönderendeki `_ucustaki` onay ya da
    # zaman aşımına kadar durur, ama paket alıcıya geçmiştir.
    ucusta = sum(1 for d in dugumler
                 if d.ucustaki is not None and not d.devredildi)
    rapor = dict(kur.korunum.kontrol())
    rapor.update(kur.korunum.mutabakat(kuyrukta, ucusta))
    # İletim sonucu kapalı kümesi: her MAC denemesi ya onaylanır, ya verisi
    # ulaşmaz, ya onayı kaybolur. Toplam deneme sayısına eşit olmalıdır.
    sayac = kur.sayaclar.disa_ver()
    uyeler = kume_uyeleri("iletim_sonucu")
    toplam = sum(float(sayac.get(ad) or 0.0) for ad in uyeler)
    deneme = float(sayac.get("mac_deneme") or 0.0)
    # Koşu sonunda sonucu bekleyen denemeler (K-115): onay penceresi bitişi
    # aşan deneme sayılmış ama sonucu yazılmamıştır. Bekleme bayrağı kalkık
    # düğüm sayısı bu denemelerin sayısıdır.
    askida = sum(1 for d in dugumler if d.onay_bekleniyor)
    rapor["iletim_sonucu_toplam"] = toplam
    rapor["iletim_sonucu_askida"] = askida
    rapor["mac_deneme"] = deneme
    rapor["iletim_sonucu_tamam"] = toplam + askida == deneme
    # Enerji süre değişmezi (K-180): gönderim + alım + dinleme = telsizin açık
    # kaldığı süre, üçü de negatif olamaz.
    sureler = [d.enerji(kur.konfig.kosu_bitis_s)[1:] for d in dugumler]
    rapor["enerji_sure_tamam"] = all(min(s) >= -1e-9 for s in sureler)
    rapor["enerji_gonderim_s"] = sum(s[0] for s in sureler)
    rapor["enerji_alim_s"] = sum(s[1] for s in sureler)
    rapor["enerji_dinleme_s"] = sum(s[2] for s in sureler)
    rapor["gecerli"] = bool(rapor["korunum_tamam"]
                            and rapor["mutabakat_tamam"]
                            and rapor["iletim_sonucu_tamam"]
                            and rapor["enerji_sure_tamam"])
    # Kontrol defteri (K-112); yalnız kontrol düzlemi kullanıldıysa.
    kk = kontrol_korunumu(dugumler)
    if kk is not None:
        rapor.update(kk)
        rapor["gecerli"] = bool(rapor["gecerli"] and kk["kontrol_mesaj_tamam"]
                                and kk["kontrol_uyandirma_tamam"]
                                and kk["kontrol_jitter_tamam"])
    return rapor


def _teshis_bolumu(kur: Kurulum, dugumler: Iterable[Any]) -> dict[str, Any]:
    """Protokol teşhisleri ve ikizsiz sayaç raporu; karara girmez."""
    rapor: dict[str, Any] = dict()
    rapor["dugum"] = tuple(d.teshis() for d in dugumler)
    rapor["ikizsiz"] = dict(kur.sayaclar.ikizsiz_rapor())
    rapor["bekleyen_olay"] = kur.olaylar.bekleyen_olay_sayisi()
    rapor["cizelgelenen_dogum"] = kur.trafik.toplam_dogum
    rapor["penceredeki_dogum"] = kur.trafik.penceredeki_dogum()
    rapor["pencere_kimlik_araligi"] = kur.paket_defteri.pencere_kimlik_araligi()
    # Sönümleme önbelleğinin tavanı yetmezse ıskalama artar ve koşu yavaşlar;
    # her koşuda raporlanır.
    rapor["sonumleme_onbellegi"] = dict(kur.kanal.sonumleme.onbellek_raporu())
    # Kökeni yetersiz (`SINANMAMIS`) parametre sayısı her satıra yazılır.
    rapor["koken_kovalari"] = dict(kova_sayimi())
    kt = kontrol_teshisi(dugumler)
    if kt is not None:
        rapor["kontrol_duzlemi"] = kt
    # Yere toplamada düşüşlerin geçide mesafesi (`v2/07` §18 Y4).
    if kur.kayip_yeri is not None:
        rapor["kayip_yeri"] = kur.kayip_yeri.rapor()
    return rapor


def sonuc_satiri(kur: Kurulum, dugumler: Iterable[Any],
                 protokol_adi: str) -> dict[str, Any]:
    """Bir koşunun sonuç satırı."""
    dugumler = tuple(dugumler)
    uretici = (
        lambda: _kimlik_bolumu(kur, dugumler, protokol_adi),
        K.ortam_ozeti,
        kur.konfig.sozluk,
        lambda: kapsam_bolumu(kur.konfig),
        # Açılma anı ve akış sınıfları buradan verilir; `olcum/` konfigürasyona
        # bağımlı değildir.
        lambda: metrik_sozlugu(kur.sayaclar.disa_ver(), kur.paket_defteri,
                               kur.rota_defteri,
                               acilma_s=kur.konfig.karistirici_baslangic_s,
                               akis_siniflari=_akis_siniflari(kur),
                               cizelge=karistirici_cizelgesi(kur),
                               enerji_j=tuple(
                                   d.enerji(kur.konfig.kosu_bitis_s)[0]
                                   for d in dugumler)),
        lambda: korunum_bolumu(kur, dugumler),
        # Yön ayrımı için sınıf haritası ham bölüme de gider (K-257).
        lambda: kur.paket_defteri.ham_sozluk(_akis_siniflari(kur)),
        lambda: _teshis_bolumu(kur, dugumler),
    )
    dogrula(len(uretici) == len(BOLUMLER),
            "bölüm adı ile üreticisi ayrışmış — biri eklenmiş, öteki değil")
    return dict(zip(BOLUMLER, (f() for f in uretici)))


class SatirYazici:
    """`.jsonl` yazıcısı; her satırdan sonra `flush` ve `fsync` yapar.

    Dosyayı ekleme kipinde açar. Kopya satırları `kosu_kimligi` ile analiz
    bulur.
    """

    __slots__ = ("yol", "_dosya")

    def __init__(self, yol: str | Path) -> None:
        self.yol = Path(yol)
        self.yol.parent.mkdir(parents=True, exist_ok=True)
        self._dosya = None

    def __enter__(self) -> "SatirYazici":
        self._dosya = open(self.yol, "a", encoding="utf-8", newline="\n")
        return self

    def __exit__(self, *_) -> None:
        if self._dosya is not None:
            self._dosya.close()
            self._dosya = None

    def yaz(self, satir: dict[str, Any]) -> None:
        dogrula(self._dosya is not None,
                "yazıcı açılmadan yazılamaz — `with SatirYazici(...) as y`")
        self._dosya.write(json.dumps(satir, ensure_ascii=False,
                                     default=_donustur) + "\n")
        self._dosya.flush()
        os.fsync(self._dosya.fileno())


def _donustur(nesne: Any) -> Any:
    """JSON'un tanımadığı tipleri dönüştürür: demet listeye, küme sıralı
    listeye. Bilinmeyen tip hata verir."""
    if isinstance(nesne, tuple):
        return list(nesne)
    if isinstance(nesne, (set, frozenset)):
        return sorted(nesne)
    raise TypeError(
        f"sonuç satırına JSON'a çevrilemeyen bir tip girdi: "
        f"{type(nesne).__name__}. Şemaya girecek her değer açıkça "
        f"dönüştürülmelidir.")
