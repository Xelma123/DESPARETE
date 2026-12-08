#!/bin/sh
# Faz 6 · iki kapsam duyarlılığı (K-259) — ALAN kalibrasyonu, regresyondan
# SONRA. K-188'in ölçütü (`kalibrasyon/calisma_noktasi.py alan_taramasi`):
# statik kol, 30 tohum (1000–1029), kâhinin kullanılabilir bağ grafiği;
# kopukluk %0'ı sağlayan alanlar. Seçim kuralı beklenti §2: kendisi ve daha
# küçük bütün adaylar bağlı kalan EN BÜYÜK alan (tablodan okunur; aracın
# "SECILEN" satırı son geçen alanı basar). Izgaralar §10.6: §7'nin öngörü
# bandının iki yanına en az 4 km taşan, 1 km aralıklı (K12'de 0,5 km).
# `alan_ref` doğrulama satırıdır (karar girdisi değil): referans 33 km'yi
# bugünkü kodla aynı ölçüt veriyor mu. Dondurulmuş `kopya/`dan; biten adım
# atlanır.
#     sh arsiv/teshis/faz6_duyarlilik_2026-12-02/kosu_kalibrasyon_alan.sh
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
AN="py -3.11 -u kalibrasyon/calisma_noktasi.py --dunya referans_2026 --bolum alan_taramasi"
izgara() {   # izgara bas son adim (metre)
    awk -v a="$1" -v b="$2" -v s="$3" 'BEGIN{for(x=a;x<=b+1e-9;x+=s) printf "%d ", x}'
}
kos alan_ref "$D/alan_ref.txt" $AN $(izgara 30000 36000 1000)
kos alan_N20 "$D/alan_N20.txt" $AN --dugum 20 $(izgara 20000 32000 1000)
kos alan_N60 "$D/alan_N60.txt" $AN --dugum 60 $(izgara 32000 46000 1000)
kos alan_K6 "$D/alan_K6.txt" $AN --ek-kayip 6 $(izgara 10000 23000 1000)
kos alan_K12 "$D/alan_K12.txt" $AN --ek-kayip 12 $(izgara 2000 14000 500)
echo "alan kalibrasyonu bitti $(date +%d.%m\ %H:%M:%S)" >> "$D/zaman.txt"
