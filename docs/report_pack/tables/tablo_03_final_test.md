**Tablo 3.** Test bölümü, tam havuz (19.647 sorgu ve aday): son yapılandırmaların sonuçları (FINAL TEST RUN). Hibrit c = 2 yalnız valid üzerinde seçildi.

| Yöntem | Sorgu sayısı | MRR@10 | Recall@1 | Recall@5 | Recall@10 |
|---|---|---|---|---|---|
| BM25 (a; k1 = 1,2, b = 0,75) | 19.647 | 0,2462 | 0,1853 | 0,3288 | 0,3836 |
| BM25 (c; k1 = 1,5, b = 1,0) | 19.647 | 0,4404 | 0,3420 | 0,5733 | 0,6468 |
| MiniLM (uzunluk 128) | 19.647 | 0,5277 | 0,4247 | 0,6653 | 0,7415 |
| UniXcoder (uzunluk 128) | 19.647 | 0,5339 | 0,4308 | 0,6716 | 0,7500 |
| Hibrit RRF (BM25 c + MiniLM, c = 2) | 19.647 | 0,5462 | 0,4226 | 0,7080 | 0,7829 |

Not: Doğru fonksiyon ilk 10'da değilse karşılıklı sıra 0 sayılır; eşit skorlarda kötümser kural (doğru öğenin sırası = 1 + skoru ≥ olan diğer aday sayısı).

Kaynak: `results/20261117_160327_final_test_table.csv`, `results/20261128_223226_hybrid_test_full_rrf_c-2.json`.
