#!/bin/sh
# Faz 6 · karar eşiğinin gürültüsü (K-261) — KOŞULAR. Beklenti §2–§3.
# K-259'un dondurulmuş kopyasından (`../faz6_duyarlilik_2026-12-02/kopya`,
# `2d19a47`). Birincil hücre (formasyon, yere toplama, derin sızma, sürekli
# sınıf, 15 s · 15 s), tam uzunluk, AODV · OLSRv2 · Babel, tohum 1100–1119,
# 8 işçi. Üç parti (7 · 7 · 6 tohum); her parti tek çağrı, üç protokolün
# işleri tek havuzda karışır, en uzun süren AODV önce sıraya girer. Her parti
# 8 saatin altında (tahmin ~6–7 sa). Biten parti atlanır; kesilen parti ara
# kayıttan sürer.
#     sh arsiv/teshis/faz6_delta_2026-12-08/kosu.sh <p1|p2|p3>
D="$(cd "$(dirname "$0")" && pwd)"
K="$D/../faz6_duyarlilik_2026-12-02/kopya"
export PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1
export DESPARETE_DUNYA=referans_2026
cd "$K" || exit 1
ORTAK="--dunya referans_2026 --kol formasyon --sinif surekli --isci 8"
PROT="aodv,olsrv2,babel"
kos() {
    ad=$1; tohumlar=$2
    if grep -q "^$ad bitti .* cikis 0$" "$D/zaman.txt" 2>/dev/null; then
        echo "$ad zaten bitti"
        return 0
    fi
    echo "$ad basla $(date '+%d.%m %H:%M:%S')" >> "$D/zaman.txt"
    # shellcheck disable=SC2086
    py -3.11 -u kalibrasyon/kayip_anatomisi.py $ORTAK --tohumlar "$tohumlar" \
        --protokoller "$PROT" --kayit "$D/kayit_$ad.json" \
        >> "$D/anatomi_$ad.txt" 2>&1
    rc=$?
    echo "$ad bitti $(date '+%d.%m %H:%M:%S') cikis $rc" >> "$D/zaman.txt"
    return $rc
}
p1() { kos p1 "1100,1101,1102,1103,1104,1105,1106"; }   # ~6–7 sa
p2() { kos p2 "1107,1108,1109,1110,1111,1112,1113"; }   # ~6–7 sa
p3() { kos p3 "1114,1115,1116,1117,1118,1119"; }        # ~5,5–6,5 sa
case "$1" in
    p1|p2|p3) "$1" ;;
    *) echo "parti: p1 | p2 | p3"; exit 2 ;;
esac
