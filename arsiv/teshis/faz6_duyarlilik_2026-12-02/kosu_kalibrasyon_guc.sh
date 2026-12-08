#!/bin/sh
# Faz 6 · iki kapsam duyarlılığı (K-259) — GÜÇ kalibrasyonu, alanlardan SONRA.
# Ölçü `kalibrasyon/karistirici_gucu.py aile_tarama`: derin sızma ailesinin ρ'su
# (statik kol, sürekli sınıf, 30 tohum × 9 an; `b_aile_guc.py`nin aynısı).
# §10.5: ilk satır referansı (40 İHA, 33 km, 0 dB) 40 dBm'de bugünkü kodla
# yeniden ölçer; hedef ρ odur. Her ayarda hedefe en yakın ρ'yu veren güç
# seçilir; geçerlilik §6: ±0,03 içinde. Alanlar §2'nin kuralıyla seçildi
# (sonuc.md §2): N20 25 km · N60 42 km · K6 17 km · K12 8,5 km. Izgaralar
# §7'nin öngörü bandını kuşatan 1 dB aralıklı. Dondurulmuş `kopya/`dan
# (`2d19a47`); biten adım atlanır.
#     sh arsiv/teshis/faz6_duyarlilik_2026-12-02/kosu_kalibrasyon_guc.sh
D="$(cd "$(dirname "$0")" && pwd)"
K="$D/kopya"
export PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1
cd "$K" || exit 1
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
KG="py -3.11 -u kalibrasyon/karistirici_gucu.py --dunya referans_2026"
izgara() {   # izgara bas son (dBm, 1 dB adım) → "a,b,c"
    awk -v a="$1" -v b="$2" 'BEGIN{s=""; for(x=a;x<=b;x++) s=s (s==""?"":",") x; print s}'
}
kos guc_ref "$D/guc_ref.txt" $KG --alan 33000 --gucler 40 aile_tarama
kos guc_N20 "$D/guc_N20.txt" $KG --dugum 20 --alan 25000 --gucler $(izgara 34 44) aile_tarama
kos guc_N60 "$D/guc_N60.txt" $KG --dugum 60 --alan 42000 --gucler $(izgara 36 48) aile_tarama
kos guc_K6 "$D/guc_K6.txt" $KG --ek-kayip 6 --alan 17000 --gucler $(izgara 28 42) aile_tarama
kos guc_K12 "$D/guc_K12.txt" $KG --ek-kayip 12 --alan 8500 --gucler $(izgara 24 42) aile_tarama
echo "guc kalibrasyonu bitti $(date +%d.%m\ %H:%M:%S)" >> "$D/zaman.txt"
