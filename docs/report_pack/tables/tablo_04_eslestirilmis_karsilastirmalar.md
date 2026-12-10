**Tablo 4.** Test, tam havuz: yöntem çiftleri arasındaki eşleştirilmiş karşılaştırmalar (A − B). ΔMRR@10 için yüzdelik bootstrap %95 güven aralığı (1.000 yeniden örnekleme, tohum 42); Recall@10 isabetleri için kesin McNemar testi.

| Karşılaştırma (A − B) | ΔMRR@10 | %95 GA | b (A isabet, B kaçırdı) | c (A kaçırdı, B isabet) | McNemar p |
|---|---|---|---|---|---|
| MiniLM − BM25 (c) | +0,0873 | [+0,0812; +0,0934] | 3.461 | 1.599 | 2,0e−154 |
| UniXcoder − BM25 (c) | +0,0936 | [+0,0875; +0,0999] | 3.541 | 1.512 | 4,2e−184 |
| UniXcoder − MiniLM | +0,0063 | [+0,0004; +0,0123] | 2.117 | 1.950 | 0,0092 |
| Hibrit (RRF) − BM25 (c) | +0,1058 | [+0,1018; +0,1096] | 2.908 | 234 | < 1e−300 |
| Hibrit (RRF) − MiniLM | +0,0185 | [+0,0148; +0,0225] | 1.377 | 565 | 6,2e−78 |

Not: p = 0 olarak kaydedilen değer kayan nokta alt sınırının altındadır ("< 1e−300" olarak gösterildi).

Kaynak: `results/20261117_160327_final_test_comparisons.csv`, `results/20261128_223226_hybrid_test_summary.json`.
