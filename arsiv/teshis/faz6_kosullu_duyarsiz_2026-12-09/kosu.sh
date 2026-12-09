#!/bin/sh
# Faz 6 · köken defterinin koşullu üç DUYARSIZ kaydı (K-263) — KOŞU.
# Beklenti §3–§4. K-259'un dondurulmuş kopyasından (`2d19a47`): betik bu
# klasörde durur, kodu kopyadan yükler (TESHIS_KOK). 140 kısa pencereli
# koşu, 8 işçi (~1–2 sa). Biten adım atlanır.
#     sh arsiv/teshis/faz6_kosullu_duyarsiz_2026-12-09/kosu.sh <duman|olcum>
D="$(cd "$(dirname "$0")" && pwd)"
K="$D/../faz6_duyarlilik_2026-12-02/kopya"
export PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1
export DESPARETE_DUNYA=referans_2026 TESHIS_KOK="$K"
kos() {
    ad=$1; shift
    if grep -q "^$ad bitti .* cikis 0$" "$D/zaman.txt" 2>/dev/null; then
        echo "$ad zaten bitti"; return 0
    fi
    echo "$ad basla $(date '+%d.%m %H:%M:%S')" >> "$D/zaman.txt"
    py -3.11 -u "$D/olcum.py" "$@" > "$D/$ad.txt" 2>&1
    rc=$?
    echo "$ad bitti $(date '+%d.%m %H:%M:%S') cikis $rc" >> "$D/zaman.txt"
    return $rc
}
case "$1" in
    duman) kos duman --duman --kayit "$D/kayit_duman.json" ;;
    olcum) kos olcum --kayit "$D/kayit.json" ;;
    *) echo "adım: duman | olcum"; exit 2 ;;
esac
