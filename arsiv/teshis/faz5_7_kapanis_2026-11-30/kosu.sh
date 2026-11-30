#!/bin/sh
# Faz 5.7 · DESPARETE 6'nın kapanışı — regresyon k255 · U3 · G1-P · U1
# (yere toplama) · G1ç · G2ç + G4ç — dondurulmuş `kopya/`dan, ~9–10 sa.
# Ölçüt `beklenti.md`, koşudan önce commit'li. Kesilirse biten adım atlanır.
# Regresyon temiz değilse kuyruk durur; öteki adımların kalması kuyruğu
# durdurmaz (her kapının hükmü kendi çıktısında).
#     sh arsiv/teshis/faz5_7_kapanis_2026-11-30/kosu.sh
D="$(cd "$(dirname "$0")" && pwd)"
K="$D/kopya"
ANA="$D/../../.."
export PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1
YENI=u-birincil-desparete6,u-bagimsiz-surekli-desparete6-dugum_kaybi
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
mkdir -p ciktilar2/regresyon ciktilar2/aodv_uygunluk
kos uret "$D/uret.txt" py -3.11 -u kalibrasyon/regresyon_satirlari.py uret k255 || exit 1
cp -n ciktilar2/regresyon/k255.jsonl "$ANA/ciktilar2/regresyon/k255.jsonl"
kos mimari "$D/mimari.txt" py -3.11 kalibrasyon/mimari_denetimi.py
cd "$ANA" || exit 1
if ! kos karsilastir "$D/karsilastir.txt" py -3.11 -u kalibrasyon/regresyon_satirlari.py karsilastir k249 k255 --yeni "$YENI" --izin teshis.koken_kovalari; then
    echo "regresyon temiz degil: kuyruk durdu $(date +%d.%m\ %H:%M:%S)" >> "$D/zaman.txt"
    exit 1
fi
cd "$K" || exit 1
kos u3 "$D/U3.txt" py -3.11 -u "$D/u3.py"
export DESPARETE_DUNYA=referans_2026
kos g1p "$D/G1p.txt" py -3.11 -u kalibrasyon/evre_metrikleri_kapilari.py 1p
kos u1 "$D/U1_yere_toplama.txt" py -3.11 -u kalibrasyon/aodv_uygunluk.py --dunya referans_2026 --desen yere_toplama --protokol desparete6
cp -n ciktilar2/aodv_uygunluk/*.json "$ANA/ciktilar2/aodv_uygunluk/" 2>/dev/null
kos g1c "$D/G1c.txt" py -3.11 -u kalibrasyon/evre_metrikleri_kapilari.py 1c
kos g2c "$D/G2c.txt" py -3.11 -u kalibrasyon/evre_metrikleri_kapilari.py 2c
echo "kuyruk bitti $(date +%d.%m\ %H:%M:%S)" >> "$D/zaman.txt"
