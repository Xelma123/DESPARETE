"""
ANALİZ KATMANI — ön-kaydın analiz planı (`v2/06` §0.4, §7) · K-184.

`istatistik` : Wilcoxon (NaN tuzağı kapalı) · Holm · δ · GA · hüküm · güç
`satir`      : JSONL okuma · geçerlilik süzgeci · eşleştirme kimlik denetimi ·
               ham ikinci gerçekleme
`hucre`      : ailelerin tabloları (Aile 2, fark-içinde-fark, Aile 3'ün
               kapısı, Aile 1'in H1.1'i)
`ana_deney`  : ana deneyin planı, satırların saklanma biçimi, geçerlik
               denetimi ve analiz tabloları (koşum
               `kalibrasyon/ana_deney_kosum.py`)

🔒 Simülatörden HİÇBİR ŞEY içe aktarılmaz (`tests2/test_analiz.py` tarar):
analiz sonuç satırları üzerinde çalışır ve `arac_hash` onu kapsamaz.
"""
