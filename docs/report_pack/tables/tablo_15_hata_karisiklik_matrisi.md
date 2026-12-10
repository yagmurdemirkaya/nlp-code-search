**Tablo 15.** Hata analizi: Claude ön etiketi (satır) ile son etiket (sütun) karışıklık matrisi, 60 örnek. Köşegen dışı 5 hücre doğrulayıcıların değiştirdiği etiketlerdir.

| Claude ↓ / Son → | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|
| 1 Belirsiz / kısa sorgu | 11 | 1 | 0 | 0 | 0 | 0 | 0 |
| 2 Sözcük uyuşmazlığı | 0 | 18 | 0 | 1 | 0 | 1 | 1 |
| 3 Eşdeğer fonksiyon döndü | 0 | 0 | 11 | 0 | 0 | 0 | 0 |
| 4 Docstring kodu tarif etmiyor | 0 | 0 | 0 | 3 | 0 | 0 | 0 |
| 5 Uzun fonksiyon (kesilme) | 0 | 0 | 0 | 0 | 2 | 0 | 0 |
| 6 Yanıltıcı fonksiyon adı | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| 7 Diğer | 0 | 1 | 0 | 0 | 0 | 0 | 4 |

Kaynak: `results/20261210_140950_error_analysis_verification.json`.
