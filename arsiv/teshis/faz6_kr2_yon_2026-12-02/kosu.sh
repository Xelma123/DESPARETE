#!/bin/sh
# Faz 6 · KR-2'nin gerçeklemesi (K-257) — regresyon k257 · mimari denetimi ·
# k255 ↔ k257 karşılaştırması · S2 · tam takım. Dondurulmuş `kopya/`dan,
# ~1,5 sa. Ölçüt `beklenti.md`, koşudan önce commit'li (7c314af). Kesilirse
# biten adım atlanır. Regresyon temiz değilse kuyruk durur.
#     sh arsiv/teshis/faz6_kr2_yon_2026-12-02/kosu.sh
D="$(cd "$(dirname "$0")" && pwd)"
K="$D/kopya"
ANA="$D/../../.."
export PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1
IZIN="ortam.platform,ham.dogum_akis_kimlikleri,ham.akis_siniflari,metrikler.pdr_acik_telemetri*,metrikler.pdr_acik_komut*,metrikler.pdr_sessiz_telemetri*,metrikler.pdr_sessiz_komut*"
cd "$K" || exit 1
# Çıkış kodu komuttan hemen sonra alınır (K-243'teki `$(date)` sonrası
# `$?` hatası).
kos() {
    ad=$1; cikti=$2; shift 2
    if grep -q "^$ad bitti .* cikis 0$" "$D/zaman.txt" 2>/dev/null; then
        return 0
    fi
    echo "$ad basla $(date +%d.%m\ %H:%M:%S)" >> "$D/zaman.txt"
    "$@" > "$cikti" 2>&1
    rc=$?
    echo "$ad bitti $(date +%d.%m\ %H:%M:%S) cikis $rc" >> "$D/zaman.txt"
    return $rc
}
mkdir -p ciktilar2/regresyon
kos uret "$D/uret.txt" py -3.11 -u kalibrasyon/regresyon_satirlari.py uret k257 || exit 1
cp -n ciktilar2/regresyon/k257.jsonl "$ANA/ciktilar2/regresyon/k257.jsonl"
kos mimari "$D/mimari.txt" py -3.11 kalibrasyon/mimari_denetimi.py
cd "$ANA" || exit 1
if ! kos karsilastir "$D/karsilastir.txt" py -3.11 -u kalibrasyon/regresyon_satirlari.py karsilastir k255 k257 --izin "$IZIN"; then
    echo "regresyon temiz degil: kuyruk durdu $(date +%d.%m\ %H:%M:%S)" >> "$D/zaman.txt"
    exit 1
fi
kos s2 "$D/s2.txt" py -3.11 -u "$D/s2_denetim.py" ciktilar2/regresyon/k257.jsonl
cd "$K" || exit 1
kos takim "$D/tam_takim.txt" py -3.11 -m pytest tests2 -q -p no:cacheprovider
echo "kuyruk bitti $(date +%d.%m\ %H:%M:%S)" >> "$D/zaman.txt"
