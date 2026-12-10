**Tablo 16.** Süreler (valid, tam havuz 19.791 fonksiyon; MacBook Air, Apple Silicon; BM25 CPU, vektör modelleri torch MPS). Tek sorgu = 1.000 rastgele sorgunun ortalaması.

| Yöntem | Dizin / gömme süresi (s) | Tek sorgu (ms) |
|---|---|---|
| BM25 (a): dizin oluşturma | 0,41 | 0,18 |
| BM25 (c): dizin oluşturma | 0,60 | 0,12 |
| MiniLM (128): kod gömme | 25,09 | 3,88 |
| UniXcoder (128): kod gömme | 146,74 | 8,60 |

Not: BM25 tek sorgu = sözcükleme + skor + ilk 10; vektör tek sorgu = sorgu kodlama + arama. Test koşusu ikinci makinede (Windows, yalnız CPU) yapıldığı için test süreleri karşılaştırılabilir değildir.

Kaynak: `results/20261106_001239_bm25_valid_phase4_summary.json`, `results/20261106_124240_dense_valid_full_minilm_len-128.json`, `results/20261106_124240_dense_valid_full_unixcoder_len-128.json`.
