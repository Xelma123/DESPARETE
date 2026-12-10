#!/bin/sh
# Faz 6 · geri çekilme sayımının düzeltmesi (K-274) — REGRESYON. Ölçüt
# `beklenti.md` §4 (koşudan önce commit'li). `k274` üretimi ve mimari
# denetimi dondurulmuş `kopya/`dan; `k259 ↔ k274` karşılaştırması ve öncesi
# denetimi asıl çalışma ağacında. Tam takım commit'ten önce asıl ağaçta
# koşuldu (`tam_takim_k274.txt`). Kesilirse biten adım atlanır; bir adım
# temiz değilse kuyruk durur (çıkış 1) ve `kosu.sh` başlamaz. ~1,3 sa.
#     sh arsiv/teshis/faz6_slot_duzeltme_2026-12-10/kosu_regresyon.sh
D="$(cd "$(dirname "$0")" && pwd)"
K="$D/kopya"
ANA="$D/../../.."
export PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1
# §4: kod kimliği dışında yalnız K-273'ün iki kovası farklı olabilir; dört tam
# uzunluk vakası (f-) 256 s'den sonra ayrışabilir, geçerli olmak zorunda.
IZIN="teshis.koken_kovalari.SINANMAMIS,teshis.koken_kovalari.DUYARSIZ"
DEGISEN="f-"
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
dur() {
    echo "$1 temiz degil: kuyruk durdu $(date +%d.%m\ %H:%M:%S)" >> "$D/zaman.txt"
    exit 1
}
mkdir -p ciktilar2/regresyon
kos uret_k274 "$D/uret_k274.txt" py -3.11 -u kalibrasyon/regresyon_satirlari.py uret k274 || dur uret_k274
cp -n ciktilar2/regresyon/k274.jsonl "$ANA/ciktilar2/regresyon/k274.jsonl"
kos mimari_k274 "$D/mimari_k274.txt" py -3.11 kalibrasyon/mimari_denetimi.py || dur mimari_k274
cd "$ANA" || exit 1
kos karsilastir_k274 "$D/karsilastir_k274.txt" py -3.11 -u kalibrasyon/regresyon_satirlari.py karsilastir k259 k274 --izin "$IZIN" --degisen "$DEGISEN" || dur karsilastir_k274
kos oncesi_k274 "$D/oncesi_k274.txt" py -3.11 -I "$D/oncesi_birebir.py" k259 k274 || dur oncesi_k274
echo "regresyon kuyrugu bitti $(date +%d.%m\ %H:%M:%S)" >> "$D/zaman.txt"
