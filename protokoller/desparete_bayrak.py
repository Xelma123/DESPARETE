"""DESPARETE v0.4: ablasyon bayrakları (K-159).

Her mekanizma ayrı bir yapılandırma bayrağıdır (`v2/06` §5.3, §6; `v2/03` §B1).
Bütün bayraklar açıkken davranış bayraksız gerçeklemeyle aynıdır
(`PROFIL_V01`). `PROFIL_V02` üç mekanizmayı kapatır (K-161) ve kurucunun
varsayılanıdır; v0.4.1 = `PROFIL_V02` + `SECENEK_V041` (K-172).

Bayraklar ve kapalıykenki davranış:

  risk_maliyeti    `35` §4 `C_risk(R)` → 0. Postür H ve U'yu yine görür.
  kalite_maliyeti  `35` §4 `C_quality(Q)` → 0. İkisi de kapalıyken maliyet
                   atlama sayısıdır.
  postur           `22` §7 değerlendirmesi yapılmaz, doğrulama yoktur.
  bosta_sondalama  `20` §5 `T_idle_probe` PROBE'u yoktur; ACTIVE komşu yalnız
                   trafiğin kanıtıyla tazelenir.
  onarim_tamponu   `22` §8.1: REPAIRING alana giden paket tutulmaz, düşer.
  onarim_edinimi   `23` §4.4: `StartRepair` edinim başlatmaz; onarım yalnız
                   olağan ilanları bekler (en çok `T_repair_max`).
  ilan_korumasi    `20` §6.2: seçili ilan bitmeden önceki FIELD_SOLICIT yoktur.
  yeniden_edinim   K-152 §2: ulaşılamaz alan kendi paketiyle yeniden edinilmez.
                   Hiç bilinmeyen hedefin ilk edinimi sürer (`22` §11 madde 4).

Uygulanabilirlik koşulu (FD), DFSN/OIID tazeliği, ACTIVE kapısı ve Hop Limit
bayrakla kapatılamaz; döngüsüzlük bunlara dayanır (`15` §1).

Bayraklar koşu kimliğine girer (K-171, `DESPARETE.kimlik_parametreleri`).
Satır, düğümlerin gerçekten kullandığı bayrakları teşhiste taşır; analiz bunun
`kol` etiketiyle uyuştuğunu denetler.
"""

from __future__ import annotations

from dataclasses import dataclass, fields

__all__ = ["Bayraklar", "TUMU_ACIK", "TUMU_KAPALI", "PROFIL_V01",
           "PROFIL_V02", "Secenekler", "SECENEK_YOK", "SECENEK_V03",
           "SECENEK_V03_EDINIM", "SECENEK_V04", "SECENEK_V041"]


@dataclass(frozen=True, slots=True)
class Bayraklar:
    risk_maliyeti: bool = True
    kalite_maliyeti: bool = True
    postur: bool = True
    bosta_sondalama: bool = True
    onarim_tamponu: bool = True
    onarim_edinimi: bool = True
    ilan_korumasi: bool = True
    yeniden_edinim: bool = True

    @classmethod
    def adlar(cls) -> tuple[str, ...]:
        return tuple(f.name for f in fields(cls))

    def degerler(self) -> tuple[bool, ...]:
        return tuple(getattr(self, ad) for ad in self.adlar())

    def kapali(self) -> tuple[str, ...]:
        return tuple(ad for ad in self.adlar() if not getattr(self, ad))


TUMU_ACIK = Bayraklar()
TUMU_KAPALI = Bayraklar(**{ad: False for ad in Bayraklar.adlar()})

# Profiller (K-161). v0.1 bütün mekanizmalar açıktır. v0.2'de üç mekanizma
# kapalıdır; tam ölçekte kontrol yükü bu üçü birlikte kapalıyken düştü (K-161
# §2).
PROFIL_V01 = TUMU_ACIK
PROFIL_V02 = Bayraklar(bosta_sondalama=False, onarim_edinimi=False,
                       ilan_korumasi=False)


@dataclass(frozen=True, slots=True)
class Secenekler:
    """v0.2 üstüne eklenen iyileştirmeler (K-162 §5, K-163, K-164).

    Hepsi kapalıyken davranış v0.2 ile aynıdır. v0.3 = V1 + V5 + V7
    (`SECENEK_V03`, K-164); v0.4 = v0.3 + V8 + V10 (`SECENEK_V04`, K-167);
    v0.4.1 = v0.4 + V11 (`SECENEK_V041`, K-172).

      yanit_yalniz_onaysiz  V1: PROBE_REPLY yalnız sondalayan isterse
                            gönderilir. Oturumun 2. ve sonraki denemelerinde
                            PROBE bayraklarının 0. biti kurulur; alıcı yalnız o
                            bitle yanıtlar.
      ihtiyac_nitelik       V5: duyulan komşu yalnız bizim için uygulanabilir
                            bir FIELD_UPDATE'i varsa nitelendirilir (alan ya da
                            FD yok, daha yeni tur, aynı turda potansiyel < FD).
      nitelik_olcumu        V7: yeni ACTIVE olan, henüz örneği olmayan komşuya
                            tek ölçüm PROBE'u; onayı M0.1'in ilk örneğidir
                            (K-163 §2).
      ilan_sakla            V5a: ACTIVE olmayan komşunun uygulanabilir ilanı
                            saklanır; komşu ACTIVE olunca kalan ömrüyle olağan
                            kabul yolundan (`ilan_al`) uygulanır. `23` §4.1'e
                            göre değişikliktir; kararlı durumda zararlı çıktı,
                            benimsenmedi (K-164).
      hedefli_canlilik      V2+: boşta sondalama yalnız gerekli komşu için:
                            iletilebilir bir alanın ardılı ya da en iyi
                            `K_YEDEK_CANLI` uygulanabilir yedeği (K-165).
      istek_tanidik         V8: DFSN_REQUEST'i gönderen ACTIVE değilse de bana
                            hedefli bir PROBE göndermişse kabul edilir (`23` §2
                            AcceptPacket; K-166).
      soru_nitelik          V9: V5 açıkken, iletilebilir bir alanımız varsa
                            ACTIVE olmayan komşunun FIELD_SOLICIT'i nitelik
                            açar. V8'in üstüne zararlı çıktı, benimsenmedi
                            (K-167).
      aclik_nitelik         V10: V5 açıkken, alanım iletilebilir değilse aynı
                            turdan sonlu ilan yapan komşu da nitelendirilir.
                            Açlığın tanımı (`23` §5.4 FEASIBLE_STARVATION)
                            ACTIVE komşu ister; V5 o komşuları nitelendirmediği
                            için açlık görünmez oluyordu (K-167 §5).
      komut_ters_yol        V11: geçitten çıkan komut, telemetrinin bıraktığı
                            geri izle taşınır (K-172). Her düğüm kendisine
                            adreslenen, geçide giden DATA'dan kaynağın hangi
                            komşudan geldiğini öğrenir; iz yalnız daha yeni
                            `kaynak_sira` ile güncellenir ve `T_GERI_IZ_S`
                            sonra bayatlar. İz yoksa komut düşer (`hedef_yok`).
                            Kapalıyken komut `politika` ile düşer.
    """

    yanit_yalniz_onaysiz: bool = False
    ihtiyac_nitelik: bool = False
    nitelik_olcumu: bool = False
    ilan_sakla: bool = False
    hedefli_canlilik: bool = False
    istek_tanidik: bool = False
    soru_nitelik: bool = False
    aclik_nitelik: bool = False
    komut_ters_yol: bool = False

    @classmethod
    def adlar(cls) -> tuple[str, ...]:
        return tuple(f.name for f in fields(cls))

    def degerler(self) -> tuple[bool, ...]:
        return tuple(getattr(self, ad) for ad in self.adlar())


SECENEK_YOK = Secenekler()
# v0.3 (K-164): v0.2 bayrakları + V1, V5, V7.
SECENEK_V03 = Secenekler(yanit_yalniz_onaysiz=True, ihtiyac_nitelik=True,
                         nitelik_olcumu=True)
# v0.3 + V8 + V9; V9 zararlı çıktığı için benimsenmedi (K-167 §5).
SECENEK_V03_EDINIM = Secenekler(yanit_yalniz_onaysiz=True, ihtiyac_nitelik=True,
                                nitelik_olcumu=True, istek_tanidik=True,
                                soru_nitelik=True)
# v0.4 (K-167 §7): v0.3 + V8 + V10.
SECENEK_V04 = Secenekler(yanit_yalniz_onaysiz=True, ihtiyac_nitelik=True,
                         nitelik_olcumu=True, istek_tanidik=True,
                         aclik_nitelik=True)
# v0.4.1 (K-172): v0.4 + V11 komut geri izi; varsayılan. Yukarı yön v0.4 ile
# aynıdır.
SECENEK_V041 = Secenekler(yanit_yalniz_onaysiz=True, ihtiyac_nitelik=True,
                          nitelik_olcumu=True, istek_tanidik=True,
                          aclik_nitelik=True, komut_ters_yol=True)
