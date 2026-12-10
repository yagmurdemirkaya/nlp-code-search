**Tablo 1.** CodeSearchNet Python doğrulama (valid) ve test bölümlerinde filtreleme adımları: her adımda çıkarılan ve kalan fonksiyon sayısı (filtre sırası CLAUDE.md §3 kural 3).

| Adım | Valid: çıkarılan | Valid: kalan | Test: çıkarılan | Test: kalan |
|---|---|---|---|---|
| Ham veri | – | 23.107 | – | 22.176 |
| Boş / kullanılamaz sorgu veya docstring | 462 | 22.645 | 349 | 21.827 |
| Sorgu 3 sözcükten kısa | 777 | 21.868 | 462 | 21.365 |
| Latin dışı yazı (pay > %15) | 83 | 21.785 | 37 | 21.328 |
| Birebir aynı kod | 0 | 21.785 | 0 | 21.328 |
| Birden çok fonksiyonda aynı sorgu | 1.994 | 19.791 | 1.681 | 19.647 |

Not: Docstring'i `ast` ile silinemeyen (ayrıştırılamayan) fonksiyonlarda düzenli ifade yedeği kullanıldı: valid 290, test 225 fonksiyon (filtrelerden önce).

Kaynak: `results/20261105_235821_prepare_data.json`.
