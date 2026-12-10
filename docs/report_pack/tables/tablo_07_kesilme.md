**Tablo 7.** Test, tam havuz: 128 token sınırında kesilen ve kesilmeyen belgelerde başarı. BM25 (c) hiç kesilmez; aynı bölmede kontrol olarak verilmiştir.

| Bölme (sözcükleyici) | Belge kesildi mi | Sorgu sayısı | Havuzdaki pay | Vektör modeli MRR@10 | Vektör modeli Recall@10 | BM25 (c) MRR@10 | BM25 (c) Recall@10 |
|---|---|---|---|---|---|---|---|
| MiniLM | hayır | 10.013 | %51,0 | 0,5425 | 0,7536 | 0,4453 | 0,6399 |
| MiniLM | evet | 9.634 | %49,0 | 0,5123 | 0,7290 | 0,4353 | 0,6539 |
| UniXcoder | hayır | 10.117 | %51,5 | 0,6148 | 0,8146 | 0,4443 | 0,6379 |
| UniXcoder | evet | 9.530 | %48,5 | 0,4481 | 0,6815 | 0,4362 | 0,6561 |

Not: Kesilme: özel tokenlar dahil belge token sayısı > 128.

Kaynak: `results/20261117_160327_final_test_truncation.csv`.
