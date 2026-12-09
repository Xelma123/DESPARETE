#!/bin/sh
# Faz 6 · pencere üçlüsü (K-263) — KOŞULAR. Beklenti §2–§3.
# K-259'un dondurulmuş kopyasından (`../faz6_duyarlilik_2026-12-02/kopya`,
# `2d19a47`). Birincil hücre (formasyon, yere toplama, derin sızma, sürekli
# sınıf, 15 s · 15 s), Babel ve DESPARETE 6, tohum 1200–1207, 8 işçi: her
# adım bir dalga. Uzun pencere kol etiketinde: ısınma 100 s, ölçüm bitişi
# 620 s, koşu bitişi 650 s. Standart pencerenin (50 · 320 · 350 s) koşuları
# K-259'un referansıdır; yeniden koşulmaz. Biten adım atlanır; kesilen adım
# ara kayıttan sürer. Adım başına ~3 sa (650 s'lik koşu).
#     sh arsiv/teshis/faz6_pencere_2026-12-09/kosu.sh <P_babel|P_tam|hepsi>
D="$(cd "$(dirname "$0")" && pwd)"
K="$D/../faz6_duyarlilik_2026-12-02/kopya"
export PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1
export DESPARETE_DUNYA=referans_2026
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
P_babel() { kos P_babel "babel$W"; }
P_tam()   { kos P_tam   "desparete6$W"; }
case "$1" in
    P_babel|P_tam) "$1" ;;
    hepsi) P_babel && P_tam ;;
    *) echo "adım: P_babel | P_tam | hepsi"; exit 2 ;;
esac
