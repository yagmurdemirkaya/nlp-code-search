**Tablo 17.** Çeviri-sonra-arama (Faz 12; test, tam havuz 19.647 aday; Faz 8'in aynı 100 sorgusu). TR→EN: Türkçe sorgu opus-mt-tr-en ile yerelde İngilizceye çevrildi (açgözlü kod çözme), sonra dondurulmuş İngilizce yöntemlerle arandı. Protokol önceden kaydedildi; n = 100: eğilim olarak okunmalıdır.

| Yöntem | Sorgu | MRR@10 | Recall@1 | Recall@5 | Recall@10 |
|---|---|---|---|---|---|
| BM25 (c; k1 = 1,5, b = 1,0) | EN (özgün) | 0,3408 | 0,23 | 0,50 | 0,57 |
| BM25 (c; k1 = 1,5, b = 1,0) | TR (doğrudan) | 0,1657 | 0,13 | 0,19 | 0,27 |
| BM25 (c; k1 = 1,5, b = 1,0) | TR→EN (çeviri) | 0,2608 | 0,19 | 0,36 | 0,46 |
| MiniLM (uzunluk 128) | EN (özgün) | 0,5353 | 0,45 | 0,67 | 0,72 |
| MiniLM (uzunluk 128) | TR (doğrudan) | 0,1525 | 0,09 | 0,23 | 0,32 |
| MiniLM (uzunluk 128) | TR→EN (çeviri) | 0,4475 | 0,35 | 0,57 | 0,66 |
| UniXcoder (uzunluk 128) | EN (özgün) | 0,5070 | 0,38 | 0,69 | 0,75 |
| UniXcoder (uzunluk 128) | TR (doğrudan) | 0,0841 | 0,06 | 0,11 | 0,13 |
| UniXcoder (uzunluk 128) | TR→EN (çeviri) | 0,3766 | 0,30 | 0,50 | 0,56 |
| Hibrit RRF (BM25 c + MiniLM, c = 2) | EN (özgün) | 0,5070 | 0,36 | 0,70 | 0,76 |
| Hibrit RRF (BM25 c + MiniLM, c = 2) | TR (doğrudan) | 0,1929 | 0,15 | 0,24 | 0,33 |
| Hibrit RRF (BM25 c + MiniLM, c = 2) | TR→EN (çeviri) | 0,3835 | 0,25 | 0,57 | 0,69 |
| Çok dilli MiniLM (uzunluk 128) | TR (doğrudan) | 0,1746 | 0,12 | 0,23 | 0,30 |

Not: Çevirinin İngilizce özgün sorguya yüzeysel benzerliği (Jaccard, ortalama): TR→EN 0,46, doğrudan TR 0,12; özgün sözcük kümesini birebir veren çeviri: 5. Türkçe sorgular İngilizce docstring'lerden çevrildiği için geri çeviri özgün ifadeye yakın düşer: TR→EN sonuçları gerçek Türkçe kullanıcı sorguları için iyimser bir üst sınırdır. İngilizce teknik terim içeren 79 sorgudan 20 tanesinde en az bir terim çeviride kayboldu ya da değişti.

Kaynak: `results/20261213_130130_translate_then_search_summary.json`.
