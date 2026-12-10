**Tablo 9.** 99 gerçek sorgu: nDCG@10 (kazanç 2^g − 1, etiketsiz fonksiyon = 0) ve Recall@10 (ilgili = ortalama not g ≥ 2). Ek sütunlar: yalnız etiketli sonuçlarla nDCG@10 ve ilk 10'daki ortalama etiketli sonuç sayısı.

| Yöntem | nDCG@10 | Recall@10 | nDCG@10 (yalnız etiketli) | İlk 10'da etiketli sonuç (ort.) |
|---|---|---|---|---|
| BM25 (c) | 0,558 | 0,670 | 0,616 | 3,33 |
| MiniLM | 0,680 | 0,838 | 0,761 | 3,72 |
| UniXcoder | 0,558 | 0,701 | 0,641 | 2,97 |
| Hibrit (RRF) | 0,704 | 0,890 | 0,776 | 4,26 |

Kaynak: `results/20261128_223614_real_queries_test.json`.
