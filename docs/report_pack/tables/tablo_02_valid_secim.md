**Tablo 2.** Doğrulama (valid) bölümünde ayar seçimi, tam havuz (19.791 sorgu). Seçim kuralı her deneyden önce sabitlendi: en yüksek valid MRR@10. Test bölümü seçimde hiç kullanılmadı.

| Yapılandırma | Seçildi | MRR@10 | Recall@1 | Recall@5 | Recall@10 |
|---|---|---|---|---|---|
| BM25, sözcükleme (a), k1 = 1,2, b = 0,75 (ders kitabı) | temel | 0,2585 | 0,1953 | 0,3413 | 0,4007 |
| BM25, sözcükleme (b), k1 = 1,2, b = 0,75 |  | 0,4011 | 0,3013 | 0,5340 | 0,6061 |
| BM25, sözcükleme (c), k1 = 1,2, b = 0,75 |  | 0,4339 | 0,3311 | 0,5717 | 0,6481 |
| BM25, sözcükleme (c), k1 = 1,5, b = 1,0 | evet | 0,4472 | 0,3471 | 0,5814 | 0,6556 |
| MiniLM, en çok 128 token | evet | 0,5317 | 0,4276 | 0,6728 | 0,7452 |
| MiniLM, en çok 256 token |  | 0,5154 | 0,4107 | 0,6565 | 0,7335 |
| MiniLM, en çok 512 token |  | 0,4935 | 0,3915 | 0,6306 | 0,7094 |
| UniXcoder, en çok 128 token | evet | 0,5265 | 0,4231 | 0,6654 | 0,7424 |
| UniXcoder, en çok 256 token |  | 0,5231 | 0,4188 | 0,6625 | 0,7392 |
| UniXcoder, en çok 512 token |  | 0,5094 | 0,4065 | 0,6476 | 0,7258 |
| Hibrit RRF (BM25 c + MiniLM), c = 2 | evet | 0,5521 | 0,4282 | 0,7148 | 0,7883 |
| Hibrit RRF (BM25 c + MiniLM), c = 10 |  | 0,5520 | 0,4276 | 0,7173 | 0,7932 |
| Hibrit RRF (BM25 c + MiniLM), c = 60 |  | 0,5398 | 0,4242 | 0,6904 | 0,7665 |

Not: BM25 ızgarası: sözcükleme (c), robertson IDF, k1 ∈ {0,9; 1,2; 1,5; 2,0}, b ∈ {0,5; 0,75; 0,9; 1,0}; ızgaranın tamamı results/20261106_001239_bm25_valid_phase4_table.csv ve results/20261106_001725_bm25_valid_b_extension_summary.json dosyalarındadır.

Kaynak: `results/20261106_001239_bm25_valid_full_tok-a_robertson_k1-1.2_b-0.75.json`, `results/20261106_001239_bm25_valid_full_tok-b_robertson_k1-1.2_b-0.75.json`, `results/20261106_001239_bm25_valid_full_tok-c_robertson_k1-1.2_b-0.75.json`, `results/20261106_001725_bm25_valid_full_grid_tok-c_robertson_k1-1.5_b-1.0.json`, `results/20261106_124240_dense_valid_full_minilm_len-128.json`, `results/20261106_003235_dense_valid_full_minilm_len-256.json`, `results/20261106_003235_dense_valid_full_minilm_len-512.json`, `results/20261106_124240_dense_valid_full_unixcoder_len-128.json`, `results/20261106_003235_dense_valid_full_unixcoder_len-256.json`, `results/20261106_003235_dense_valid_full_unixcoder_len-512.json`, `results/20261128_223152_hybrid_valid_full_rrf_c-2.json`, `results/20261128_223152_hybrid_valid_full_rrf_c-10.json`, `results/20261128_223152_hybrid_valid_full_rrf_c-60.json`.
