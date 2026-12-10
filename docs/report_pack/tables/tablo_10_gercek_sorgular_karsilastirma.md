**Tablo 10.** 99 gerçek sorgu: eşleştirilmiş bootstrap karşılaştırmaları (A − B; %95 GA, 1.000 yeniden örnekleme, tohum 42). n = 95 (nDCG@10) ve 88 (Recall@10): eğilim olarak okunmalıdır.

| Karşılaştırma (A − B) | ΔnDCG@10 | %95 GA | ΔRecall@10 | %95 GA |
|---|---|---|---|---|
| MiniLM − BM25 (c) | +0,122 | [+0,061; +0,179] | +0,168 | [+0,081; +0,253] |
| UniXcoder − BM25 (c) | +0,000 | [−0,064; +0,065] | +0,031 | [−0,051; +0,117] |
| UniXcoder − MiniLM | −0,122 | [−0,175; −0,072] | −0,137 | [−0,209; −0,063] |
| Hibrit (RRF) − BM25 (c) | +0,146 | [+0,111; +0,183] | +0,220 | [+0,158; +0,290] |
| Hibrit (RRF) − MiniLM | +0,024 | [−0,005; +0,059] | +0,052 | [+0,003; +0,107] |

Kaynak: `results/20261128_223614_real_queries_test.json`.
