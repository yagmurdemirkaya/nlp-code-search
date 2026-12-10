**Tablo 6.** Test, tam havuz: sorgu uzunluğu (boşlukla ayrılmış sözcük) ve kod uzunluğu (boş olmayan satır, docstring'i silinmiş kod) dörde bölünmüş dilimlerine göre MRR@10. Betimleyici analiz; dilim kuralı test koşusundan önce sabitlendi.

| Özellik | Dilim | Sorgu sayısı | BM25 (a) | BM25 (c) | MiniLM | UniXcoder |
|---|---|---|---|---|---|---|
| Sorgu (sözcük) | 3–6 | 5.144 | 0,2202 | 0,3902 | 0,4929 | 0,4634 |
| Sorgu (sözcük) | 7–9 | 5.882 | 0,2278 | 0,4233 | 0,5322 | 0,5327 |
| Sorgu (sözcük) | 10–13 | 4.276 | 0,2506 | 0,4595 | 0,5511 | 0,5652 |
| Sorgu (sözcük) | 14–377 | 4.345 | 0,2973 | 0,5041 | 0,5396 | 0,5884 |
| Kod (satır) | 2–6 | 5.872 | 0,1607 | 0,4374 | 0,5356 | 0,6295 |
| Kod (satır) | 7–10 | 4.301 | 0,2364 | 0,4712 | 0,5522 | 0,5901 |
| Kod (satır) | 11–19 | 4.631 | 0,2820 | 0,4535 | 0,5333 | 0,4950 |
| Kod (satır) | 20–673 | 4.843 | 0,3242 | 0,4041 | 0,4909 | 0,4054 |

Not: Recall@10 değerleri results/20261117_160327_final_test_buckets.csv dosyasındadır.

Kaynak: `results/20261117_160327_final_test_buckets.csv`.
