#!/bin/sh
# Faz 6 · sönümlemenin duyarlılığı (K-260) — KOŞULAR. Beklenti §2–§5.
# K-259'un dondurulmuş kopyasından (`../faz6_duyarlilik_2026-12-02/kopya`,
# `2d19a47`). Referans (10 dB) K-259'un ref_babel ve ref_tam koşularıdır;
# yeniden koşulmaz. Birincil hücre (formasyon, yere toplama, derin sızma,
# sürekli sınıf, 15 s · 15 s), tam uzunluk, 8 tohum (1200–1207), 8 işçi:
# her adım bir dalga. Ayar kol etiketinde (`@rician_k_db=…`; köken
# defterinde TEDAVİ). Biten adım atlanır; kesilen adım ara kayıttan sürer.
#     sh arsiv/teshis/faz6_rician_2026-12-08/kosu.sh <adım|R6|R15|hepsi>
D="$(cd "$(dirname "$0")" && pwd)"
K="$D/../faz6_duyarlilik_2026-12-02/kopya"
export PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1
export DESPARETE_DUNYA=referans_2026
cd "$K" || exit 1
TOHUMLAR="1200,1201,1202,1203,1204,1205,1206,1207"
ORTAK="--dunya referans_2026 --kol formasyon --sinif surekli --isci 8"
R6="@rician_k_db=6"
R15="@rician_k_db=15"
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
R6_babel()  { kos R6_babel  "babel$R6"; }
R6_tam()    { kos R6_tam    "desparete6$R6"; }
R15_babel() { kos R15_babel "babel$R15"; }
R15_tam()   { kos R15_tam   "desparete6$R15"; }
R6()  { R6_babel && R6_tam; }      # ~3,3 sa
R15() { R15_babel && R15_tam; }    # ~3,3 sa
ADIMLAR="R6_babel R6_tam R15_babel R15_tam"
for a in $ADIMLAR; do
    if [ "$1" = "$a" ]; then "$a"; exit $?; fi
done
case "$1" in
    R6|R15) "$1" ;;
    hepsi) R6 && R15 ;;
    *) echo "adım: <ayar>_<kol> | R6 | R15 | hepsi"
       echo "adımlar: $ADIMLAR"; exit 2 ;;
esac
