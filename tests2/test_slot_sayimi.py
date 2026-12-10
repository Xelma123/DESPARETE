"""
K-274 — geri çekilmenin slot sayımı (`sim2/kosum/dugum.py::gecen_slot_sayisi`).

🔴 NEDEN BU DOSYA VAR
=====================
Geçen slot sayısı `floor(boş süre / slot + 1e-9)` ile sayılıyordu. Kesintisiz
bir bekleyişin bitiş anı `t0 + n · slot` kayan noktada saatin çözünürlüğüne
yuvarlanır; saat büyüdükçe sabit pay yetmez oldu. 256 s'den sonra bekleyişlerin
yaklaşık onda biri bir slot eksik sayıldı, 512 s'den sonra tek slotluk bekleyiş
hiç ilerlemedi: düğümler göndermedi, kuyruklar doldu, ağ durdu. 650 s'lik
koşuların hepsi bu yüzden geçersiz çıktı
(`arsiv/teshis/faz6_pencere_2026-12-09/sonuc.md` §4).

Üç kapı:
  1. kesintisiz n slotluk bekleyiş, saat kaç olursa olsun, tam n sayılır;
  2. 256 s'nin altında sayım eski formülle BİREBİR aynıdır (eski koşular
     256 s'ye kadar değişmez);
  3. 512 s'yi aşan küçük bir koşuda ağ durmaz: koşu sonunda kuyruk boştur.
"""

from __future__ import annotations

import math
import random
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
if str(KOK) not in sys.path:
    sys.path.insert(0, str(KOK))

from protokoller.kosum_kosumu import DogrudanKomsu  # noqa: E402
from sim2.kosum.dugum import gecen_slot_sayisi  # noqa: E402
from sim2.kosum.kosu import Kosu  # noqa: E402
from sim2.kosum.kurulum import kurulum_yap  # noqa: E402
from sim2.yapilandirma.konfig import Konfig  # noqa: E402

SLOT_S = Konfig(kol="t").slot_s


def _eski(bos_s: float, slot_s: float) -> int:
    """K-274'ten önceki formül."""
    return int(math.floor(bos_s / slot_s + 1e-9))


def test_K274_kesintisiz_bekleyis_saat_kac_olursa_olsun_TAM_sayilir():
    rng = random.Random(274)
    for bas, son in ((0.0, 256.0), (256.0, 512.0), (512.0, 1024.0),
                     (1024.0, 4096.0)):
        for _ in range(400):
            t0 = rng.uniform(bas, son)
            for n in (1, 2, 3, 7, 15, 31, 63, 127, 1023):
                bitis = t0 + n * SLOT_S
                assert gecen_slot_sayisi(bitis - t0, SLOT_S, bitis) == n, \
                    (t0, n)


def test_K274_eski_formul_kusuru_GOSTERIYORDU():
    """Kapı boş geçmesin: aynı bekleyişler eski formülle 512 s'den sonra
    eksik sayılıyordu, tek slotluk bekleyiş hiç ilerlemiyordu."""
    rng = random.Random(274)
    takilan = 0
    for _ in range(200):
        t0 = rng.uniform(512.0, 1024.0)
        bitis = t0 + SLOT_S
        takilan += _eski(bitis - t0, SLOT_S) == 0
    assert takilan == 200


def test_K274_256_saniyenin_altinda_ESKI_FORMULLE_BIREBIR():
    rng = random.Random(1274)
    for _ in range(20_000):
        t = rng.uniform(0.0, 256.0)
        n = rng.randint(0, 1023)
        # tam katlar, tam katın hemen altı/üstü ve rastgele aralıklar
        for bos in (n * SLOT_S, n * SLOT_S * (1 - 1e-12),
                    n * SLOT_S * (1 + 1e-12), rng.uniform(0.0, 1024 * SLOT_S)):
            if bos > 0.0:
                assert gecen_slot_sayisi(bos, SLOT_S, t) == _eski(bos, SLOT_S)


def test_K274_512_saniyeyi_asan_kosuda_ag_DURMAZ():
    """Dört düğüm, tek akış, karıştırıcısız, 530 s. Eski formülle koşu sonunda
    kuyrukta 31 paket kalıyordu (512 s'den sonra düğüm gönderemiyor)."""
    v = Konfig(kol="t")
    en = v.alan_en_m * (4 / v.dugum_sayisi) ** 0.5
    k = Konfig(kol="test", senaryo="statik-yok", tohum=1000, dugum_sayisi=4,
               akis_sayisi=1, alan_en_m=en, alan_boy_m=en,
               gorev_grup_sayisi=2,
               gorev_grup_yaricapi_m=v.gorev_grup_yaricapi_m * en / v.alan_en_m,
               isinma_s=10.0, olcum_bitis_s=520.0, kosu_bitis_s=530.0)
    kur = kurulum_yap(k)
    kosu = Kosu(kur, lambda i: DogrudanKomsu())
    kosu.kostur()
    sayac = kur.sayaclar.disa_ver()
    assert sum(len(d.kuyruk) for d in kosu.dugumler) == 0
    assert sayac.get("kuyruk_tasmasi", 0) == 0
    assert sayac["islenen_olay"] < 100_000          # eski formülle ~910 000
