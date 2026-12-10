**Tablo 11.** Türkçe sorgular (test, tam havuz 19.647 aday; aynı 100 sorgu İngilizce (EN) ve Türkçe (TR)). Türkçe sorgular yapay zekâ taslağı + insan son düzeltmesi, kod karışık (İngilizce teknik terimler korundu). n = 100: eğilim olarak okunmalıdır.

| Yöntem | MRR@10 EN | MRR@10 TR | Recall@1 EN | Recall@1 TR | Recall@10 EN | Recall@10 TR |
|---|---|---|---|---|---|---|
| BM25 (c; k1 = 1,5, b = 1,0) | 0,341 | 0,166 | 0,23 | 0,13 | 0,57 | 0,27 |
| MiniLM (uzunluk 128) | 0,535 | 0,153 | 0,45 | 0,09 | 0,72 | 0,32 |
| UniXcoder (uzunluk 128) | 0,507 | 0,084 | 0,38 | 0,06 | 0,75 | 0,13 |
| Çok dilli MiniLM (uzunluk 128) | 0,248 | 0,175 | 0,18 | 0,12 | 0,41 | 0,30 |

Not: BM25 (c) sorgu terimleri (sözlükte bulunan): ortalama EN 5,52, TR 2,09 (bunların İngilizce sorguyla ortak olanları 1,37); hiç terimi sözlükte olmayan TR sorgu: 14.

Kaynak: `results/20261209_214521_turkish_test_summary.json`.
