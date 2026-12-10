**Tablo 5.** Havuz büyüklüğü deneyi (test): iç içe havuzlar 1.000 ⊂ 5.000 ⊂ 19.647 (tohum 42). Bir havuzun sorguları yalnız o havuzdaki fonksiyonlardan gelir.

| Yöntem | 1k MRR@10 | 1k Recall@10 | 5k MRR@10 | 5k Recall@10 | Tam MRR@10 | Tam Recall@10 |
|---|---|---|---|---|---|---|
| BM25 (a; k1 = 1,2, b = 0,75) | 0,4327 | 0,5880 | 0,3367 | 0,4812 | 0,2462 | 0,3836 |
| BM25 (c; k1 = 1,5, b = 1,0) | 0,7055 | 0,8540 | 0,5804 | 0,7554 | 0,4404 | 0,6468 |
| MiniLM (uzunluk 128) | 0,7993 | 0,9300 | 0,6707 | 0,8454 | 0,5277 | 0,7415 |
| UniXcoder (uzunluk 128) | 0,8063 | 0,9270 | 0,6769 | 0,8526 | 0,5339 | 0,7500 |

Not: Recall@1 ve Recall@5 değerleri tablo_05_havuz_buyuklugu.csv yerine results/20261117_160327_final_test_table.csv dosyasındadır.

Kaynak: `results/20261117_160327_final_test_table.csv`.
