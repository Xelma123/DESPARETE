#!/bin/sh
# Faz 6 · mühürden önceki son doğrulama — duman (§1) ve son regresyon (§2).
# Ölçüt `beklenti.md` (koşudan önce commit'li, 7f9812d). Duman, analiz,
# regresyonun üretimi ve mimari denetimi dondurulmuş `kopya/`dan (kopya
# 7f9812d ile birebir, `kopya_ozet.txt`); `k274 ↔ k278` karşılaştırması asıl
# ağaçta. Kesilirse biten adım atlanır; bir adım temiz değilse kuyruk durur
# (çıkış 1) ve sonraki adım başlamaz. ~5 sa (duman ~3–4 sa, regresyon ~1,5 sa).
#     sh arsiv/teshis/faz6_son_dogrulama_2026-12-11/kosu.sh
D="$(cd "$(dirname "$0")" && pwd)"
K="$D/kopya"
ANA="$D/../../.."
export PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1
IZIN="teshis.koken_kovalari.DUYARSIZ,teshis.koken_kovalari.DUNYA_TANIMI,teshis.koken_kovalari.SINANMAMIS"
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
cd "$K" || exit 1
# §1 · duman: 14 (hücre, kol) × tohum 1003, standart mod, 8 işçi
kos duman "$D/kosum.txt" py -3.11 -u kalibrasyon/ana_deney_kosum.py kos --tohumlar 1003 --isci 8 || dur duman
kos analiz "$D/analiz_cikti.txt" py -3.11 -I analiz/ana_deney.py analiz --tohumlar 1003 --b-guc 2000 --cikti ../analiz.md || dur analiz
# §2 · son regresyon ve mimari denetimi
mkdir -p ciktilar2/regresyon
kos uret_k278 "$D/uret_k278.txt" py -3.11 -u kalibrasyon/regresyon_satirlari.py uret k278 || dur uret_k278
kos mimari_k278 "$D/mimari_k278.txt" py -3.11 kalibrasyon/mimari_denetimi.py || dur mimari_k278
cd "$ANA" || exit 1
cp -n "$K/ciktilar2/regresyon/k278.jsonl" ciktilar2/regresyon/k278.jsonl
kos karsilastir_k278 "$D/karsilastir_k278.txt" py -3.11 -u kalibrasyon/regresyon_satirlari.py karsilastir k274 k278 --izin "$IZIN" || dur karsilastir_k278
echo "kuyruk bitti $(date +%d.%m\ %H:%M:%S)" >> "$D/zaman.txt"
