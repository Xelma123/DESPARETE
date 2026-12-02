#!/bin/sh
# Faz 6 · iki kapsam duyarlılığı (K-259) — ek kayıp ayarının regresyonu:
# k259 üretimi · mimari denetimi · k257 ↔ k259 karşılaştırması · tam takım.
# Üretim ve mimari dondurulmuş `kopya/`dan; karşılaştırma ve tam takım asıl
# çalışma ağacında (kod kopyayla aynıyken; KR-2'nin ölçüm eki: kopyada iki
# test kopyaya alınmayan dosyaları okur). Ölçüt `beklenti.md` §3.5 ve §10.3
# (koşudan önce commit'li). Kesilirse biten adım atlanır; regresyon temiz
# değilse kuyruk durur. ~1,5 sa.
#     sh arsiv/teshis/faz6_duyarlilik_2026-12-02/kosu_regresyon.sh
D="$(cd "$(dirname "$0")" && pwd)"
K="$D/kopya"
ANA="$D/../../.."
export PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1
# §10.3: yalnız bunlar ve kod kimliği farklı olabilir; ek kayıp her satırda 0.
IZIN="konfig.ek_alim_kaybi_db,kimlik.tedavi_hash,teshis.koken_kovalari.TEDAVI"
SIFIR="konfig.ek_alim_kaybi_db"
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
mkdir -p ciktilar2/regresyon
kos uret_k259 "$D/uret_k259.txt" py -3.11 -u kalibrasyon/regresyon_satirlari.py uret k259 || exit 1
cp -n ciktilar2/regresyon/k259.jsonl "$ANA/ciktilar2/regresyon/k259.jsonl"
kos mimari_k259 "$D/mimari_k259.txt" py -3.11 kalibrasyon/mimari_denetimi.py
cd "$ANA" || exit 1
if ! kos karsilastir_k259 "$D/karsilastir_k259.txt" py -3.11 -u kalibrasyon/regresyon_satirlari.py karsilastir k257 k259 --izin "$IZIN" --sifir "$SIFIR"; then
    echo "regresyon temiz degil: kuyruk durdu $(date +%d.%m\ %H:%M:%S)" >> "$D/zaman.txt"
    exit 1
fi
kos takim_k259 "$D/tam_takim_k259.txt" py -3.11 -m pytest tests2 -q -p no:cacheprovider
echo "regresyon kuyrugu bitti $(date +%d.%m\ %H:%M:%S)" >> "$D/zaman.txt"
