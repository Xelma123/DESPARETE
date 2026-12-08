#!/bin/sh
# Faz 6 · iki kapsam duyarlılığı (K-259) — KOŞULAR. Beklenti §4; ölçüt §5–§6;
# §10'un notu. Dondurulmuş `kopya/`dan (`2d19a47`). Birincil hücre (formasyon,
# yere toplama, derin sızma, sürekli sınıf, 15 s · 15 s), tam uzunluk, 8 tohum
# (1200–1207), 8 işçi: her adım bir dalga. Ayar farkları kol etiketinde
# (`kalibrasyon/kayip_anatomisi.py::_konfig_farklari`). Alanlar ve güçler
# kalibrasyondan (`sonuc.md` §2): N20 25 km · 38 dBm · N60 42 km · 42 dBm ·
# K6 17 km · 39 dBm · K12 8,5 km · 37 dBm; referans 33 km · 40 dBm (bugünkü,
# etiketsiz). Güç TABAN güçtür (`karistirici_taban_dbm`, §10.4). Görev
# grubunun yarıçapı `2r < alan` için alanın 0,45 katı (düzen uçuşu okumaz).
# Biten adım atlanır; kesilen adım ara kayıttan sürer. Partiler 8 saatin
# altında (tahmin §8).
#     sh arsiv/teshis/faz6_duyarlilik_2026-12-02/kosu_kosular.sh <duman|adım|parti1…parti3|hepsi>
D="$(cd "$(dirname "$0")" && pwd)"
K="$D/kopya"
export PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1
export DESPARETE_DUNYA=referans_2026
cd "$K" || exit 1
TOHUMLAR="1200,1201,1202,1203,1204,1205,1206,1207"
ORTAK="--dunya referans_2026 --kol formasyon --sinif surekli --isci 8"
N20="@dugum_sayisi=20+alan_en_m=25000+alan_boy_m=25000+gorev_grup_yaricapi_m=11250+karistirici_taban_dbm=38"
N60="@dugum_sayisi=60+alan_en_m=42000+alan_boy_m=42000+karistirici_taban_dbm=42"
K6="@ek_alim_kaybi_db=6+alan_en_m=17000+alan_boy_m=17000+gorev_grup_yaricapi_m=7650+karistirici_taban_dbm=39"
K12="@ek_alim_kaybi_db=12+alan_en_m=8500+alan_boy_m=8500+gorev_grup_yaricapi_m=3825+karistirici_taban_dbm=37"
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
# Duman: on kolun hepsi kısa pencerede, tek tohumla (konfiglerin kurulduğunu
# ve satırların geçerli olduğunu görmek için; karar girdisi değil).
duman() {
    if grep -q "^duman bitti .* cikis 0$" "$D/zaman.txt" 2>/dev/null; then
        echo "duman zaten bitti"; return 0
    fi
    echo "duman basla $(date '+%d.%m %H:%M:%S')" >> "$D/zaman.txt"
    py -3.11 -u kalibrasyon/kayip_anatomisi.py $ORTAK --kisa --tohumlar 1200 \
        --protokoller "babel,desparete6,babel$N20,desparete6$N20,babel$N60,desparete6$N60,babel$K6,desparete6$K6,babel$K12,desparete6$K12" \
        --kayit "$D/kayit_duman.json" > "$D/duman.txt" 2>&1
    rc=$?
    echo "duman bitti $(date '+%d.%m %H:%M:%S') cikis $rc" >> "$D/zaman.txt"
    return $rc
}
ref_babel()  { kos ref_babel  "babel"; }
ref_tam()    { kos ref_tam    "desparete6"; }
N20_babel()  { kos N20_babel  "babel$N20"; }
N20_tam()    { kos N20_tam    "desparete6$N20"; }
N60_babel()  { kos N60_babel  "babel$N60"; }
N60_tam()    { kos N60_tam    "desparete6$N60"; }
K6_babel()   { kos K6_babel   "babel$K6"; }
K6_tam()     { kos K6_tam     "desparete6$K6"; }
K12_babel()  { kos K12_babel  "babel$K12"; }
K12_tam()    { kos K12_tam    "desparete6$K12"; }
parti1() { ref_babel && ref_tam && N20_babel && N20_tam; }          # ~4,7 sa
parti2() { N60_babel && N60_tam; }                                   # ~6,2 sa
parti3() { K6_babel && K6_tam && K12_babel && K12_tam; }             # ~6,2 sa
ADIMLAR="ref_babel ref_tam N20_babel N20_tam N60_babel N60_tam K6_babel K6_tam K12_babel K12_tam"
for a in duman $ADIMLAR; do
    if [ "$1" = "$a" ]; then "$a"; exit $?; fi
done
case "$1" in
    parti1|parti2|parti3) "$1" ;;
    hepsi) parti1 && parti2 && parti3 ;;
    *) echo "adım: duman | <ayar>_<kol> | parti1 … parti3 | hepsi"
       echo "adımlar: $ADIMLAR"; exit 2 ;;
esac
