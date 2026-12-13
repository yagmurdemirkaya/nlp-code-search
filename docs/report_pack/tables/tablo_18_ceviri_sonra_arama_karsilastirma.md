**Tablo 18.** Çeviri-sonra-arama: önceden kaydedilmiş eşleştirilmiş karşılaştırmalar (A − B; bootstrap %95 GA, 1.000 yeniden örnekleme, tohum 42; McNemar tam testi, ilk 10 isabeti; n = 100) ve kapanan açık = (TR→EN − TR) / (EN − TR).

| Karşılaştırma (A − B) | ΔMRR@10 | %95 GA | ΔRecall@10 | %95 GA | McNemar (yalnız A / yalnız B) | p | Kapanan açık (MRR@10) |
|---|---|---|---|---|---|---|---|
| BM25 (c): TR→EN − TR | +0,095 | [+0,030; +0,165] | +0,19 | [+0,09; +0,28] | 23 / 4 | 3,1e−4 | 0,54 |
| MiniLM: TR→EN − TR | +0,295 | [+0,211; +0,378] | +0,34 | [+0,23; +0,45] | 38 / 4 | 5,7e−8 | 0,77 |
| UniXcoder: TR→EN − TR | +0,292 | [+0,224; +0,370] | +0,43 | [+0,34; +0,53] | 43 / 0 | 2,3e−13 | 0,69 |
| Hibrit (RRF): TR→EN − TR | +0,191 | [+0,111; +0,263] | +0,36 | [+0,25; +0,47] | 40 / 4 | 1,7e−8 | 0,61 |
| BM25 (c): TR→EN − EN | −0,080 | [−0,139; −0,014] | −0,11 | [−0,20; −0,02] | 6 / 17 | 0,0347 | – |
| MiniLM: TR→EN − EN | −0,088 | [−0,156; −0,019] | −0,06 | [−0,13; +0,00] | 3 / 9 | 0,1460 | – |
| UniXcoder: TR→EN − EN | −0,130 | [−0,201; −0,061] | −0,19 | [−0,27; −0,11] | 2 / 21 | 6,6e−5 | – |
| Hibrit (RRF): TR→EN − EN | −0,124 | [−0,193; −0,054] | −0,07 | [−0,14; +0,00] | 4 / 11 | 0,1185 | – |
| MiniLM TR→EN − Çok dilli MiniLM TR | +0,273 | [+0,187; +0,357] | +0,36 | [+0,25; +0,47] | 39 / 3 | 5,6e−9 | – |

Not: En iyi TR→EN yöntemi önceden kaydedilen kurala göre (en yüksek TR→EN MRR@10) aynı 100 sorguda seçildi; son satırın GA'sı bu yüzden biraz iyimserdir. 9 karşılaştırma, çoklu karşılaştırma düzeltmesi yok.

Kaynak: `results/20261213_130130_translate_then_search_summary.json`.
