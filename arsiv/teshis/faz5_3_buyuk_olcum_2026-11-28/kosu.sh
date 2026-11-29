#!/bin/sh
# Faz 5-3 · Aşama 4 · büyük geliştirme ölçümü — dondurulmuş `kopya/`dan.
# Ölçütler `beklenti.md`, koşudan önce commit'li (28 Kasım). 20 adım: her adım
# bir hücre ve bir kol, 8 tohum (1003–1010), 8 işçi (bir dalga). Biten adım
# atlanır; kesilen adım ara kayıttan (`kayit_*.jsonl`) sürer. Her adımın
# saati `zaman.txt`e yazılır. Partiler 8 saatin altındadır (süreler duman
# notunda).
#     sh arsiv/teshis/faz5_3_buyuk_olcum_2026-11-28/kosu.sh <adım|parti1…parti5|hepsi>
D="$(cd "$(dirname "$0")" && pwd)"
K="$D/kopya"
export PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1
export DESPARETE_DUNYA=referans_2026
cd "$K" || exit 1
ORTAK="--dunya referans_2026 --kol formasyon --tohumlar 1003,1004,1005,1006,1007,1008,1009,1010 --isci 8"
E="@tehdit_acik_s=10+tehdit_sessiz_s=20"
kos() {
    ad=$1; sinif=$2; kol=$3; ek=$4
    if grep -q "^$ad bitti .* cikis 0$" "$D/zaman.txt" 2>/dev/null; then
        echo "$ad zaten bitti"
        return 0
    fi
    echo "$ad basla $(date '+%d.%m %H:%M:%S')" >> "$D/zaman.txt"
    # shellcheck disable=SC2086
    py -3.11 -u kalibrasyon/kayip_anatomisi.py $ORTAK --sinif "$sinif" $ek \
        --protokoller "$kol" --kayit "$D/kayit_$ad.json" \
        >> "$D/anatomi_$ad.txt" 2>&1
    rc=$?
    echo "$ad bitti $(date '+%d.%m %H:%M:%S') cikis $rc" >> "$D/zaman.txt"
    return $rc
}
# Hücreler (`beklenti.md`, "Düzen"): birincil `--sinif surekli` (aile
# `derin_sizma`, aletin varsayılanı) · ikiz `--sinif yok --hayalet 10:20` ·
# dayanıklılık kolda `$E` · cephe `--aile cephe_hatti`.
I="--hayalet 10:20"
C="--aile cephe_hatti"
# --- birincil (7) — ilk adım Babel: K0'ın teşhis (c) ile birebirliği
babel_birincil()        { kos babel_birincil surekli babel ""; }
tam_birincil()          { kos tam_birincil surekli desparete6 ""; }
katmansiz_birincil()    { kos katmansiz_birincil surekli desparete6_katmansiz ""; }
bitsiz_birincil()       { kos bitsiz_birincil surekli desparete6_bitsiz ""; }
gondericisiz_birincil() { kos gondericisiz_birincil surekli desparete6_gondericisiz ""; }
haricsiz_birincil()     { kos haricsiz_birincil surekli desparete6_haricsiz ""; }
kahin_birincil()        { kos kahin_birincil surekli en_guvenilir_kahin ""; }
# --- ikiz (7)
tam_ikiz()              { kos tam_ikiz yok desparete6 "$I"; }
katmansiz_ikiz()        { kos katmansiz_ikiz yok desparete6_katmansiz "$I"; }
bitsiz_ikiz()           { kos bitsiz_ikiz yok desparete6_bitsiz "$I"; }
gondericisiz_ikiz()     { kos gondericisiz_ikiz yok desparete6_gondericisiz "$I"; }
haricsiz_ikiz()         { kos haricsiz_ikiz yok desparete6_haricsiz "$I"; }
babel_ikiz()            { kos babel_ikiz yok babel "$I"; }
kahin_ikiz()            { kos kahin_ikiz yok en_guvenilir_kahin "$I"; }
# --- dayanıklılık (3)
tam_dayaniklilik()      { kos tam_dayaniklilik surekli "desparete6$E" ""; }
babel_dayaniklilik()    { kos babel_dayaniklilik surekli "babel$E" ""; }
kahin_dayaniklilik()    { kos kahin_dayaniklilik surekli "en_guvenilir_kahin$E" ""; }
# --- cephe (3)
tam_cephe()             { kos tam_cephe surekli desparete6 "$C"; }
babel_cephe()           { kos babel_cephe surekli babel "$C"; }
kahin_cephe()           { kos kahin_cephe surekli en_guvenilir_kahin "$C"; }
# --- partiler (her biri 8 saatin altında). Tahmin duman notunda: kısa
# koşuların süresi, teşhis (c)'de Babel'in tam koşusunun süresiyle ölçekli.
parti1() { babel_birincil && tam_birincil && katmansiz_birincil && kahin_birincil; }      # ~6,8 sa
parti2() { bitsiz_birincil && gondericisiz_birincil && haricsiz_birincil; }              # ~6,0 sa
parti3() { tam_ikiz && katmansiz_ikiz && bitsiz_ikiz && gondericisiz_ikiz && haricsiz_ikiz; }  # ~6,3 sa
parti4() { babel_ikiz && kahin_ikiz && tam_dayaniklilik && babel_dayaniklilik && kahin_dayaniklilik; }  # ~6,3 sa
parti5() { tam_cephe && babel_cephe && kahin_cephe; }                                    # ~5,3 sa
ADIMLAR="babel_birincil tam_birincil katmansiz_birincil bitsiz_birincil gondericisiz_birincil haricsiz_birincil kahin_birincil tam_ikiz katmansiz_ikiz bitsiz_ikiz gondericisiz_ikiz haricsiz_ikiz babel_ikiz kahin_ikiz tam_dayaniklilik babel_dayaniklilik kahin_dayaniklilik tam_cephe babel_cephe kahin_cephe"
for a in $ADIMLAR; do
    if [ "$1" = "$a" ]; then "$a"; exit $?; fi
done
case "$1" in
    parti1|parti2|parti3|parti4|parti5) "$1" ;;
    hepsi) parti1 && parti2 && parti3 && parti4 && parti5 ;;
    *) echo "adım: <kol>_<hücre> | parti1 … parti5 | hepsi"
       echo "adımlar: $ADIMLAR"; exit 2 ;;
esac
