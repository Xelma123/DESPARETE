#!/bin/sh
# Faz 5.7 · kuyruğun kalanı — `kosu.sh` regresyonun karşılaştırmasında durdu
# (20:53, iki kayıt alanı; sebepleri `ara_not.md`). Karşılaştırma
# `--izin teshis.koken_kovalari,ortam.platform` ile yinelenir, ardından
# U3 · G1-P · U1 (yere toplama) · G1ç · G2ç + G4ç aynı dondurulmuş
# kopyadan (~8 sa). Biten adım atlanır; ölçüt `beklenti.md`.
#     sh arsiv/teshis/faz5_7_kapanis_2026-11-30/kalan.sh
D="$(cd "$(dirname "$0")" && pwd)"
K="$D/kopya"
ANA="$D/../../.."
export PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1
YENI=u-birincil-desparete6,u-bagimsiz-surekli-desparete6-dugum_kaybi
kos() {
    ad=$1; cikti=$2; shift 2
    if grep -q "^$ad bitti .* cikis 0$" "$D/zaman.txt" 2>/dev/null; then
        return 0
    fi
    echo "$ad basla $(date +%d.%m\ %H:%M:%S) (kalan.sh)" >> "$D/zaman.txt"
    "$@" > "$cikti" 2>&1
    rc=$?
    echo "$ad bitti $(date +%d.%m\ %H:%M:%S) cikis $rc" >> "$D/zaman.txt"
    return $rc
}
cd "$ANA" || exit 1
if ! kos karsilastir_2 "$D/karsilastir_2.txt" py -3.11 -u kalibrasyon/regresyon_satirlari.py karsilastir k249 k255 --yeni "$YENI" --izin teshis.koken_kovalari,ortam.platform; then
    echo "regresyon temiz degil (izinli farklar disinda): kuyruk durdu $(date +%d.%m\ %H:%M:%S)" >> "$D/zaman.txt"
    exit 1
fi
cd "$K" || exit 1
mkdir -p ciktilar2/aodv_uygunluk
kos u3 "$D/U3.txt" py -3.11 -u "$D/u3.py"
export DESPARETE_DUNYA=referans_2026
kos g1p "$D/G1p.txt" py -3.11 -u kalibrasyon/evre_metrikleri_kapilari.py 1p
kos u1 "$D/U1_yere_toplama.txt" py -3.11 -u kalibrasyon/aodv_uygunluk.py --dunya referans_2026 --desen yere_toplama --protokol desparete6
cp -n ciktilar2/aodv_uygunluk/*.json "$ANA/ciktilar2/aodv_uygunluk/" 2>/dev/null
kos g1c "$D/G1c.txt" py -3.11 -u kalibrasyon/evre_metrikleri_kapilari.py 1c
kos g2c "$D/G2c.txt" py -3.11 -u kalibrasyon/evre_metrikleri_kapilari.py 2c
echo "kuyruk bitti $(date +%d.%m\ %H:%M:%S)" >> "$D/zaman.txt"
