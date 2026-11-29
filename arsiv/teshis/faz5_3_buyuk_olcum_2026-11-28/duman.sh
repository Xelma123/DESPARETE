#!/bin/sh
# Faz 5-3 · Aşama 4 · büyük ölçümün duman koşusu (`beklenti.md`, "Aletin
# denetimi"): büyük ölçümün 20 hücre × kol bileşimi, tohum 1003, kısa pencere
# (`--kisa`: koşu 50 s, karıştırıcı 5 s'de açılır, ölçüm penceresi 10–40 s).
# Aleti commit'ten önce sınar: çalışma ağacından koşar, çıktılar `duman/`.
# Hücre başına bir çağrı (en çok 7 koşu, 8 işçi); biten çağrı atlanır. Sonda
# tam sürümün birincil satırı aletsiz, düz bir koşuyla yinelenir
# (`duz_kosu.py`; beklentinin "kaydedici ya da sarmalayıcı" maddesi).
#     sh arsiv/teshis/faz5_3_buyuk_olcum_2026-11-28/duman.sh
D="$(cd "$(dirname "$0")" && pwd)"
K="$(cd "$D/../../.." && pwd)"
O="$D/duman"
mkdir -p "$O"
export PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1
export DESPARETE_DUNYA=referans_2026
cd "$K" || exit 1
ORTAK="--dunya referans_2026 --kol formasyon --tohumlar 1003 --isci 8 --kisa"
D6="desparete6,desparete6_katmansiz,desparete6_bitsiz,desparete6_gondericisiz,desparete6_haricsiz"
E="@tehdit_acik_s=10+tehdit_sessiz_s=20"
kos() {
    ad=$1; sinif=$2; kollar=$3; ek=$4
    if grep -q "^$ad bitti .* cikis 0$" "$O/zaman.txt" 2>/dev/null; then
        echo "$ad zaten bitti"
        return 0
    fi
    echo "$ad basla $(date '+%d.%m %H:%M:%S')" >> "$O/zaman.txt"
    # shellcheck disable=SC2086
    py -3.11 -u kalibrasyon/kayip_anatomisi.py $ORTAK --sinif "$sinif" $ek \
        --protokoller "$kollar" --kayit "$O/kayit_$ad.json" \
        >> "$O/anatomi_$ad.txt" 2>&1
    rc=$?
    echo "$ad bitti $(date '+%d.%m %H:%M:%S') cikis $rc" >> "$O/zaman.txt"
    return $rc
}
duz() {
    echo "duz basla $(date '+%d.%m %H:%M:%S')" >> "$O/zaman.txt"
    py -3.11 -u "$D/duz_kosu.py" "$O" > "$O/duz_kosu.txt" 2>&1
    rc=$?
    echo "duz bitti $(date '+%d.%m %H:%M:%S') cikis $rc" >> "$O/zaman.txt"
    return $rc
}
kos ikiz yok "$D6,babel,en_guvenilir_kahin" "--hayalet 10:20" &&
kos birincil surekli "$D6,babel,en_guvenilir_kahin" "" &&
kos dayaniklilik surekli "desparete6$E,babel$E,en_guvenilir_kahin$E" "" &&
kos cephe surekli "desparete6,babel,en_guvenilir_kahin" "--aile cephe_hatti" &&
duz
