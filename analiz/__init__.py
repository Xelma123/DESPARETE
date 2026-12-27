"""Analiz katmanı: ön-kaydın analiz planı (`v2/06` §0.4, §7).

  istatistik  Wilcoxon, Holm, δ, güven aralığı, hüküm, güç
  satir       JSONL okuma, geçerlilik süzgeci, eşleştirme ve ham denetimi
  hucre       ailelerin tabloları (Aile 1, 2, 3 ve fark-içinde-fark)
  ana_deney   ana deneyin planı, saklama biçimi, geçerlik denetimi ve analiz
              tabloları (koşum `kalibrasyon/ana_deney_kosum.py`)

Simülatörden hiçbir şey içe aktarılmaz (`tests2/test_analiz.py` denetler);
analiz sonuç satırları üzerinde çalışır ve `arac_hash` onu kapsamaz.
"""
