**Tablo 13.** Hata analizi: 60 başarısızlık örneğinin (grup başına 20) son kategori dağılımı. Etiketler yapay zekâ ön etiketli, insan doğrulamalı. n = 60: eğilim olarak okunmalıdır; "Tümü" sütunu üç grubu eşit ağırlıklandırır.

| Kod | Kategori | BM25 başarısız, MiniLM başarılı | MiniLM başarısız, BM25 başarılı | İkisi de başarısız | Tümü |
|---|---|---|---|---|---|
| 1 | Belirsiz / kısa sorgu | 1 (%5) | 5 (%25) | 5 (%25) | 11 (%18) |
| 2 | Sözcük uyuşmazlığı | 14 (%70) | 1 (%5) | 5 (%25) | 20 (%33) |
| 3 | Eşdeğer fonksiyon döndü | 2 (%10) | 3 (%15) | 6 (%30) | 11 (%18) |
| 4 | Docstring kodu tarif etmiyor | 1 (%5) | 1 (%5) | 2 (%10) | 4 (%7) |
| 5 | Uzun fonksiyon (kesilme) | 0 (%0) | 2 (%10) | 0 (%0) | 2 (%3) |
| 6 | Yanıltıcı fonksiyon adı | 1 (%5) | 4 (%20) | 2 (%10) | 7 (%12) |
| 7 | Diğer | 1 (%5) | 4 (%20) | 0 (%0) | 5 (%8) |

Not: Uygun (eligible) sorgu sayıları (test, tam havuz): BM25 başarısız, MiniLM başarılı 3.461; MiniLM başarısız, BM25 başarılı 1.599; İkisi de başarısız 3.479.

Kaynak: `results/20261210_141203_error_analysis_distribution.csv`, `results/20261209_220622_error_analysis_export.json`.
