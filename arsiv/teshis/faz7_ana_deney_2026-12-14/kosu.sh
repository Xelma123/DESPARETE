#!/bin/sh
# Faz 7 · ANA DENEY — ön-kaydın planı (`v2/06`; mühür `cd173c1`, K-279):
# 14 (hücre, kol) çifti × tohum 2000–2039 = 560 koşu, standart pencere,
# 8 işçi, uzun koşular önce. Kod dondurulmuş `kopya/`dan (`cd173c1` ile
# birebir, `kopya_ozet.txt`). Koşum sonunda yalnız geçerlik denetimi basar;
# hipotezlerin hiçbir ölçüsü basılmaz (`v2/06` §7, K-270). Analiz bu kuyrukta
# yoktur: plan tamamlanınca ayrı komutla bir kez yapılır.
# Kesilirse aynı komut kaldığı yerden sürer (biten koşular diskte); hata
# kaydı bırakan koşu kendiliğinden yeniden koşulmaz (§7). ~90 sa (hesap).
#     sh arsiv/teshis/faz7_ana_deney_2026-12-14/kosu.sh
D="$(cd "$(dirname "$0")" && pwd)"
K="$D/kopya"
export PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1
cd "$K" || exit 1
echo "ana_deney basla $(date +%d.%m\ %H:%M:%S)" >> "$D/zaman.txt"
py -3.11 -u kalibrasyon/ana_deney_kosum.py kos --tohumlar 2000-2039 --ana-deney --isci 8 >> "$D/kosum.txt" 2>&1
rc=$?
echo "ana_deney bitti $(date +%d.%m\ %H:%M:%S) cikis $rc" >> "$D/zaman.txt"
exit $rc
