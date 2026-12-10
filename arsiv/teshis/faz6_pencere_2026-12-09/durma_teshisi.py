"""Faz 6 · pencere üçlüsü (K-263) — uzun koşudaki durmanın teşhisi.

🔴 SONUÇTAN SONRA YAZILDI (10 Aralık). Okumadan sonra uzun pencerenin 16
koşusunun hepsinde koşu sonunda kuyruklarda tam 2 000 paket (40 düğüm × 50)
görüldü; standart pencerenin koşularında 0. Bu betik sebebi gösterir; karar
girdisi değil, teşhistir.

Sebep (`sim2/kosum/dugum.py::bekleyen_slotlari_dus`): geri çekilmede geçen
slot sayısı `floor(boş süre / slot + 1e-9)` ile hesaplanır. Kesintisiz bir
bekleyişin bitiş anı `t0 + n · slot` kayan noktada t0'ın çözünürlüğüne
yuvarlanır; t0 büyüdükçe bu çözünürlük (ULP) büyür ve 1e-9 slotluk (20 fs)
tolerans yetmez:
  · t < 256 s: ULP/2 ≤ 1,4e-14 s < 2e-14 s → sayım hep doğru;
  · 256 ≤ t < 512 s: bazı n'lerde bir slot eksik sayılır → düğüm fazladan
    bir slot (20 µs) bekler; tek slotluk bekleyiş ilerler;
  · t ≥ 512 s: tek slotluk bekleyiş hiç ilerlemez (0 slot sayılır, yeniden
    bir slot zamanlanır …) → düğüm göndermez, kuyruk dolar, ağ durur.

Kipler:
    kayitlar             — iki pencerenin kayıtlarından koşu sonundaki
                           kuyruk, kuyruk taşması ve koşunun duvar saati
    aritmetik            — yalnız hesap: zaman aralığına göre eksik sayım payı
    kucuk <bitis> <yamasiz|yamali> [tohum]
                         — küçük test dünyası (14 düğüm, karıştırıcısız,
                           sınav protokolü); slot sayımları zamana göre
                           sayılır. `yamali`: tolerans 1e-6 slot (yalnız bu
                           betiğin içinde, simülatöre dokunmaz).

    py -3.11 -I arsiv/teshis/faz6_pencere_2026-12-09/durma_teshisi.py aritmetik
    py -3.11 -I arsiv/teshis/faz6_pencere_2026-12-09/durma_teshisi.py kucuk 620 yamasiz
"""
from __future__ import annotations

import math
import random
import sys
import time
from collections import Counter
from pathlib import Path

KOK = Path(__file__).resolve().parents[3]
if str(KOK) not in sys.path:
    sys.path.insert(0, str(KOK))

SLOT_S = 20e-6
BOLGELER = ((0, 128), (128, 256), (256, 350), (350, 512), (512, 10_000))


def _eksik(t0: float, n: int) -> int:
    """Kesintisiz n slotluk bekleyişte bugünkü kodun eksik saydığı slot."""
    bos = (t0 + n * SLOT_S) - t0
    return n - int(math.floor(bos / SLOT_S + 1e-9))


def kayitlar() -> None:
    import json
    d = Path(__file__).resolve().parent
    k259 = d.parent / "faz6_duyarlilik_2026-12-02"
    print("kayıtlar (8 tohum, 1200–1207): koşu sonunda kuyruktaki · kuyruk "
          "taşması (pencerede) · duvar saati (koşu başına ortalama)")
    for ad, yol in (("standart · Babel", k259 / "kayit_ref_babel.json"),
                    ("standart · DESPARETE", k259 / "kayit_ref_tam.json"),
                    ("uzun · Babel", d / "kayit_P_babel.json"),
                    ("uzun · DESPARETE", d / "kayit_P_tam.json")):
        s = json.loads(yol.read_text(encoding="utf-8"))["sonuc"]
        kuyrukta = [r["kuyrukta"] for r in s]
        tasma = [int(r["sayaclar"].get("kuyruk_tasmasi_pencere", 0)) for r in s]
        sure = sum(r["sure_s"] for r in s) / len(s)
        print(f"  {ad:22} kuyrukta {kuyrukta}")
        print(f"  {'':22} taşma    {tasma} · duvar {sure / 3600:.2f} sa")


def aritmetik() -> None:
    rng = random.Random(1)
    print("aritmetik (rastgele 2 000 başlangıç anı × n = 1…63, slot 20 µs):")
    for bas, son in ((64, 128), (128, 256), (256, 512), (512, 1024)):
        toplam = eksik = takilan = 0
        for _ in range(2000):
            t0 = rng.uniform(bas, son)
            for n in range(1, 64):
                toplam += 1
                eksik += _eksik(t0, n) > 0
            takilan += _eksik(t0, 1) > 0
        print(f"  [{bas:4d}, {son:4d}) s: bir slot eksik sayılan bekleyiş "
              f"{eksik / toplam:6.1%} · tek slotluk bekleyiş ilerlemiyor "
              f"{takilan / 2000:6.1%}")


def kucuk(bitis: float, yamali: bool, tohum: int) -> None:
    from protokoller.kosum_kosumu import EnYakinKimlik
    from sim2.kosum import dugum as dugum_mod
    from sim2.kosum.kosu import Kosu
    from sim2.kosum.kurulum import kurulum_yap
    from sim2.yapilandirma.konfig import Konfig

    v = Konfig(kol="t")
    n_dugum = 14                                   # tests2/test_kosum.py::KUCUK
    en = v.alan_en_m * (n_dugum / v.dugum_sayisi) ** 0.5
    kucuk_dunya = dict(dugum_sayisi=n_dugum, akis_sayisi=4, alan_en_m=en,
                       alan_boy_m=en, gorev_grup_sayisi=2,
                       gorev_grup_yaricapi_m=v.gorev_grup_yaricapi_m * en
                       / v.alan_en_m)
    tol = 1e-6 if yamali else 1e-9
    cagri: Counter = Counter()
    eksik: Counter = Counter()
    asil = dugum_mod.Dugum.bekleyen_slotlari_dus

    def bolge(t: float) -> tuple[int, int]:
        return next(b for b in BOLGELER if b[0] <= t < b[1])

    def sayan(self, t_s: float) -> None:          # asılla aynı, tol dışında
        if self._bekleme_bas_s is None or self.dcf.durum != "geri_cekilme":
            return
        bos = self._bos_sure_s(self._bekleme_bas_s, t_s)
        if bos > 0.0:
            x = bos / self.kur.zamanlar.slot_s
            b = bolge(t_s)
            cagri[b] += 1
            if abs(x - round(x)) < 1e-6 and math.floor(x + 1e-9) < round(x):
                eksik[b] += 1
            self.dcf.slot_gecti(int(math.floor(x + tol)))
        self._bekleme_bas_s = None
        self._bitis_ani_s = None

    dugum_mod.Dugum.bekleyen_slotlari_dus = sayan
    try:
        k = Konfig(kol="teshis", senaryo="statik-yok", tohum=tohum,
                   isinma_s=10.0, olcum_bitis_s=bitis - 30.0,
                   kosu_bitis_s=bitis, **kucuk_dunya)
        kur = kurulum_yap(k)
        kosu = Kosu(kur, lambda i: EnYakinKimlik())
        t0 = time.time()
        kosu.kostur()
        sure = time.time() - t0
    finally:
        dugum_mod.Dugum.bekleyen_slotlari_dus = asil
    s = kur.sayaclar.disa_ver()
    print(f"küçük dünya · {'yamalı (tolerans 1e-6 slot)' if yamali else 'yamasız (bugünkü kod, 1e-9 slot)'}"
          f" · tohum {tohum} · koşu {bitis:.0f} s · duvar saati {sure:.0f} s")
    print(f"  işlenen olay {int(s.get('islenen_olay', 0))} · kuyruk taşması "
          f"{int(s.get('kuyruk_tasmasi', 0))} · koşu sonunda kuyruktaki "
          f"{sum(len(d.kuyruk) for d in kosu.dugumler)}")
    for b in BOLGELER:
        if cagri[b]:
            print(f"  [{b[0]:4d}, {min(b[1], int(bitis)):4d}) s: slot sayımı "
                  f"{cagri[b]:9d} · bugünkü kodla eksik sayılan {eksik[b]:9d} "
                  f"({eksik[b] / cagri[b]:6.2%})")


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) > 1 and sys.argv[1] == "kayitlar":
        kayitlar()
        return 0
    if len(sys.argv) > 1 and sys.argv[1] == "aritmetik":
        aritmetik()
        return 0
    if len(sys.argv) > 3 and sys.argv[1] == "kucuk":
        kucuk(float(sys.argv[2]), sys.argv[3] == "yamali",
              int(sys.argv[4]) if len(sys.argv) > 4 else 1000)
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
