"""Faz 5-3 · büyük ölçümün duman koşusu · aletin birebirliği.

Tam sürümün birincil kısa koşusu (tohum 1003) aletsiz, düz bir koşuyla
yinelenir: `kalibrasyon/kayip_anatomisi.py` düğümün ve alıcı zincirinin
yöntemlerini sarar ve koşudan önce kâhinin kanal grafiğini kurar; bunların
yeni sürümün davranışını değiştirmediği buradan görülür (beklentinin
"kaydedici ya da sarmalayıcı" maddesi). Konfig aletin `_is`indekiyle aynı.
Karşılaştırılanlar: PDR, defter, simülatörün sayaçları, yeni sürümün tanı
toplamları, gecikme ve kod özetleri.

    py -3.11 arsiv/teshis/faz5_3_buyuk_olcum_2026-11-28/duz_kosu.py <duman dizini>

Çıkış kodu 0: hepsi birebir.
"""
import json
import sys
from collections import Counter
from pathlib import Path

KOK = Path(__file__).resolve().parents[3]
if str(KOK) not in sys.path:
    sys.path.insert(0, str(KOK))

from kalibrasyon import dunya_secimi as DS  # noqa: E402
from kalibrasyon.aodv_uygunluk import _fabrika  # noqa: E402
from kalibrasyon.kayip_anatomisi import KIMLIK_OZETLERI  # noqa: E402
from sim2.kosum.kosu import Kosu  # noqa: E402
from sim2.kosum.kurulum import kurulum_yap  # noqa: E402
from sim2.kosum.sonuc import sonuc_satiri  # noqa: E402

PROTOKOL, TOHUM = "desparete6", 1003


def teshis_toplami(satir: dict) -> dict:
    """`kayip_anatomisi._is`teki toplamla aynı kural."""
    teshis: Counter = Counter()
    for dt in satir["teshis"]["dugum"]:
        for k, v in dt.items():
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                teshis[k] += v
            elif k.endswith("_sayac") and isinstance(v, (tuple, list)):
                grup = k[:-len("_sayac")]
                for ad, deger in zip(dt.get(f"{grup}_adlari") or (), v):
                    if (isinstance(deger, (int, float))
                            and not isinstance(deger, bool)):
                        teshis[f"{grup}.{ad}"] += deger
    return dict(teshis)


def main() -> int:
    dizin = Path(sys.argv[1])
    DS.secimi_oku(["--dunya", "referans_2026"])
    kfg = DS.konfig(kol="anatomi", senaryo="formasyon-surekli", tohum=TOHUM,
                    trafik_deseni="yere_toplama",
                    tehdit_senaryosu="derin_sizma",
                    karistirici_baslangic_s=5.0, isinma_s=10.0,
                    olcum_bitis_s=40.0, kosu_bitis_s=50.0)
    kur = kurulum_yap(kfg)
    kosu = Kosu(kur, _fabrika(PROTOKOL, kfg))
    kosu.kostur()
    satir = sonuc_satiri(kur, kosu.dugumler, PROTOKOL)
    m, kr = satir["metrikler"], satir["korunum"]
    duz = {
        "gecerli": kr["gecerli"], "pdr": m["pdr"],
        "pdr_pencere": m["pdr_pencere"], "pdr_acik_satir": m.get("pdr_acik"),
        "uretilen": kr["uretilen"], "teslim": kr["teslim"],
        "kuyrukta": kr["kuyrukta"],
        "gecikme_s": {a: m.get(f"gecikme_{a}_s_pencere")
                      for a in ("p50", "p95", "p99")},
        "sayaclar": {k: v for k, v in kur.sayaclar.disa_ver().items()
                     if isinstance(v, (int, float))
                     and not isinstance(v, bool)},
        "teshis_toplam": teshis_toplami(satir),
        "kimlik": {a: satir["kimlik"][a] for a in KIMLIK_OZETLERI},
        "olcum_penceresi_s": list(satir["kapsam"]["olcum_penceresi_s"]),
    }
    # JSON'dan geçirilir: aletin kaydıyla aynı biçimde karşılaştırılsın.
    duz = json.loads(json.dumps(duz, ensure_ascii=False))
    (dizin / "duz_birincil.json").write_text(
        json.dumps(duz, ensure_ascii=False, indent=1), encoding="utf-8")
    kayit = json.loads((dizin / "kayit_birincil.json").read_text(
        encoding="utf-8"))
    alet = [r for r in kayit["sonuc"]
            if r["protokol"] == PROTOKOL and r["tohum"] == TOHUM]
    assert len(alet) == 1, len(alet)
    a = alet[0]
    farkli = 0
    print(f"{PROTOKOL} · birincil · tohum {TOHUM} · kısa pencere — aletin "
          f"kaydı ↔ aletsiz düz koşu")
    for anahtar, deger in duz.items():
        if a.get(anahtar) == deger:
            n = len(deger) if isinstance(deger, dict) else 1
            print(f"  {anahtar:<18} birebir ({n} değer)")
            continue
        farkli += 1
        if isinstance(deger, dict) and isinstance(a.get(anahtar), dict):
            ayri = sorted(k for k in set(deger) | set(a[anahtar])
                          if deger.get(k) != a[anahtar].get(k))
            print(f"  {anahtar:<18} FARKLI: "
                  + " · ".join(f"{k} {a[anahtar].get(k)} ↔ {deger.get(k)}"
                               for k in ayri[:12]))
        else:
            print(f"  {anahtar:<18} FARKLI: {a.get(anahtar)} ↔ {deger}")
    print("SONUÇ:", "hepsi birebir" if farkli == 0
          else f"{farkli} alan FARKLI")
    return 0 if farkli == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
