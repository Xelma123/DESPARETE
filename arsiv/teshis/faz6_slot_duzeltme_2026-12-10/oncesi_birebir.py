"""Faz 6 · K-274 — öncesi denetimi (beklenti §4): dört tam uzunluk vakası
256 s'den önce birebir mi?

Düzeltme yalnız 256 s'den sonra davranışı değiştirebilir. Dört tam uzunluk
vakasında (`f-`, 350 s) iki şey karşılaştırılır:
  · doğum listesi (`ham.dogum_s`) birebir;
  · 256 s'den ÖNCE tamamlanan teslimler (kimlik, doğum, gecikme) birebir.
Teslim anı = doğum + gecikme. Çıkış 0: dördü de birebir; 1: değil.

    py -3.11 -I arsiv/teshis/faz6_slot_duzeltme_2026-12-10/oncesi_birebir.py [eski yeni]
    (varsayılan: k259 k274; satırlar `ciktilar2/regresyon/<etiket>.jsonl`)
"""
from __future__ import annotations

import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[3]
if str(KOK) not in sys.path:
    sys.path.insert(0, str(KOK))

SINIR_S = 256.0


def _oncesi(satir: dict) -> list[tuple]:
    h = satir["ham"]
    return sorted((k, d, g) for k, d, g in zip(h["teslim_kimlikleri"],
                                               h["teslim_dogum_s"],
                                               h["teslim_gecikmeleri_s"])
                  if d + g < SINIR_S)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    from kalibrasyon.regresyon_satirlari import _oku
    eski, yeni = (sys.argv[1], sys.argv[2]) if len(sys.argv) > 2 \
        else ("k259", "k274")
    sa, sb = _oku(eski), _oku(yeni)
    vakalar = sorted(k for k in sa if k.startswith("f-"))
    if len(vakalar) != 4 or any(k not in sb for k in vakalar):
        print(f"🔴 tam uzunluk vakaları eksik: {eski} {vakalar} · "
              f"{yeni} {sorted(k for k in sb if k.startswith('f-'))}")
        return 1
    temiz = True
    print(f"öncesi denetimi {eski} ↔ {yeni} (sınır {SINIR_S:.0f} s):")
    for k in vakalar:
        a, b = sa[k], sb[k]
        dogum = a["ham"]["dogum_s"] == b["ham"]["dogum_s"]
        oa, ob = _oncesi(a), _oncesi(b)
        teslim = oa == ob
        sonrasi_a = len(a["ham"]["teslim_kimlikleri"]) - len(oa)
        sonrasi_b = len(b["ham"]["teslim_kimlikleri"]) - len(ob)
        temiz &= dogum and teslim
        print(f"  {k}: doğum {'birebir' if dogum else 'FARKLI'} · "
              f"{SINIR_S:.0f} s'den önce teslim {len(oa)} ↔ {len(ob)} "
              f"{'birebir' if teslim else 'FARKLI'} · sonra {sonrasi_a} ↔ "
              f"{sonrasi_b}")
    print("SONUÇ: " + ("dört vaka da 256 s'den önce birebir" if temiz
                       else "🔴 256 s'den önce fark var"))
    return 0 if temiz else 1


if __name__ == "__main__":
    raise SystemExit(main())
