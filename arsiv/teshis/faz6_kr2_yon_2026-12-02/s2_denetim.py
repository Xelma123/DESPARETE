"""Faz 6 · KR-2 · S2'nin denetimi (beklenti §3, K-257).

Çizelgeli ve yön ayrımlı her regresyon satırında:
  (1) satırdaki sınıf başına açık ve sessiz dönem oranları ham listeden TAM
      eşitlikle yeniden üretilir (`analiz.satir.ham_denetimi`);
  (2) sınıfların doğan ve teslim sayılarının toplamı bütün trafiğinkine eşittir.
Öngörü (karar girdisi değil): |`pdr_acik_telemetri` − `pdr_acik`| ≤ 0,02.

    PYTHONIOENCODING=utf-8 py -3.11 -u \
        arsiv/teshis/faz6_kr2_yon_2026-12-02/s2_denetim.py \
        ciktilar2/regresyon/k257.jsonl

Çıkış kodu: denetlenen satır yoksa ya da tek bir eşitsizlik varsa 1.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[3]
if str(KOK) not in sys.path:
    sys.path.insert(0, str(KOK))

from analiz.satir import donem_sayim, ham_denetimi  # noqa: E402


def main() -> int:
    yol = Path(sys.argv[1])
    satirlar = [json.loads(s) for s in yol.open(encoding="utf-8")
                if s.strip()]
    print(f"S2 — {yol.name}: {len(satirlar)} satır")
    sayilan = sorun = ongoru_disi = 0
    for s in satirlar:
        m, h, k = s["metrikler"], s["ham"], s["kimlik"]
        if m.get("evre_cizelge_s") is None or not h.get("akis_siniflari"):
            continue
        sayilan += 1
        ad = f'{k["senaryo"]} · {k["protokol"]} · {k["tohum"]}'
        d = ham_denetimi(s)
        esitlik = []
        for sinif in sorted(h["akis_siniflari"]):
            for donem in ("pdr_acik", "pdr_sessiz"):
                anahtar = f"{donem}_{sinif}"
                esitlik.append(anahtar in d and d[anahtar][2] is True)
        toplam = []
        for acik in (True, False):
            teslim, dogan = donem_sayim(s, acik)
            parca = [donem_sayim(s, acik, sinif=c)
                     for c in h["akis_siniflari"]]
            toplam.append(sum(p[0] for p in parca) == teslim
                          and sum(p[1] for p in parca) == dogan)
        tamam = all(esitlik) and all(toplam)
        sorun += not tamam
        fark = None
        if m.get("pdr_acik") is not None and \
                m.get("pdr_acik_telemetri") is not None:
            fark = m["pdr_acik_telemetri"] - m["pdr_acik"]
            ongoru_disi += abs(fark) > 0.02
        print(f"  {'✓' if tamam else '✗'} {ad}: bütün {m.get('pdr_acik')} · "
              f"telemetri {m.get('pdr_acik_telemetri')} · komut "
              f"{m.get('pdr_acik_komut')} (n {m.get('pdr_acik_komut_n')}) · "
              f"fark {fark if fark is None else round(fark, 4)}")
    print(f"denetlenen {sayilan} · eşitsizlik {sorun} · "
          f"öngörünün (|fark| ≤ 0,02) dışında {ongoru_disi}")
    return 1 if sorun or sayilan == 0 else 0


if __name__ == "__main__":
    raise SystemExit(main())
