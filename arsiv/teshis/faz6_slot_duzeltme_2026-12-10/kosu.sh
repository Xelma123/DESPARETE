#!/bin/sh
# Faz 6 · geri çekilme sayımının düzeltmesi (K-274) — KOŞULAR. Beklenti §5.
# Dondurulmuş `kopya/`dan (düzeltmenin commit'i). Birincil hücre (formasyon,
# yere toplama, derin sızma, sürekli sınıf, 15 s · 15 s), Babel ve DESPARETE
# 6, tohum 1200–1207 (K-259'un referansıyla aynı), 8 işçi: her adım bir
# dalga. S: standart pencere (50 · 320 · 350 s); U: uzun pencere (100 · 620 ·
# 650 s, kol etiketinde). Regresyon kuyruğu temiz bitmeden başlamaz. Biten
# adım atlanır; kesilen adım ara kayıttan sürer. S adımı ~1,6 sa, U adımı ~3 sa.
#     sh arsiv/teshis/faz6_slot_duzeltme_2026-12-10/kosu.sh <S_babel|S_tam|U_babel|U_tam|hepsi>
D="$(cd "$(dirname "$0")" && pwd)"
K="$D/kopya"
export PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1
export DESPARETE_DUNYA=referans_2026
if ! grep -q "^regresyon kuyrugu bitti" "$D/zaman.txt" 2>/dev/null; then
    echo "regresyon kuyrugu temiz bitmedi; kosular baslamaz"
    exit 1
fi
cd "$K" || exit 1
TOHUMLAR="1200,1201,1202,1203,1204,1205,1206,1207"
ORTAK="--dunya referans_2026 --kol formasyon --sinif surekli --isci 8"
W="@isinma_s=100+olcum_bitis_s=620+kosu_bitis_s=650"
kos() {
    ad=$1; kol=$2
    if grep -q "^$ad bitti .* cikis 0$" "$D/zaman.txt" 2>/dev/null; then
        echo "$ad zaten bitti"
        return 0
    fi
    echo "$ad basla $(date '+%d.%m %H:%M:%S')" >> "$D/zaman.txt"
    # shellcheck disable=SC2086
    py -3.11 -u kalibrasyon/kayip_anatomisi.py $ORTAK --tohumlar "$TOHUMLAR" \
        --protokoller "$kol" --kayit "$D/kayit_$ad.json" \
        >> "$D/anatomi_$ad.txt" 2>&1
    rc=$?
    echo "$ad bitti $(date '+%d.%m %H:%M:%S') cikis $rc" >> "$D/zaman.txt"
    return $rc
}
S_babel() { kos S_babel "babel"; }
S_tam()   { kos S_tam   "desparete6"; }
U_babel() { kos U_babel "babel$W"; }
U_tam()   { kos U_tam   "desparete6$W"; }
case "$1" in
    S_babel|S_tam|U_babel|U_tam) "$1" ;;
    hepsi) S_babel && S_tam && U_babel && U_tam ;;
    *) echo "adım: S_babel | S_tam | U_babel | U_tam | hepsi"; exit 2 ;;
esac
