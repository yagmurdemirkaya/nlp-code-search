**Tablo 14.** Hata analizi: Claude ön etiketleri ile insan doğrulamasından sonraki son etiketlerin uyumu. Doğrulayıcılar yapay zekâ etiketini önce gördü (çapalama yanlılığı); bu oranlar bağımsız iki insan arasındaki uyumun üst sınırı gibi okunmalıdır.

| Kapsam | n | Uyum (değiştirilmeyen) | Oran |
|---|---|---|---|
| Tümü | 60 | 55 | %91,7 |
| Doğrulayıcı: Yağmur Demirkaya | 30 | 27 | %90,0 |
| Doğrulayıcı: Toprak Tahir Omaç | 30 | 28 | %93,3 |
| Grup: BM25 başarısız, MiniLM başarılı | 20 | 20 | %100,0 |
| Grup: MiniLM başarısız, BM25 başarılı | 20 | 19 | %95,0 |
| Grup: İkisi de başarısız | 20 | 16 | %80,0 |

Not: Cohen's kappa (Claude ön etiketi – son etiket): 0,895 (ders kitabı §3.9).

Kaynak: `results/20261210_140950_error_analysis_verification.json`.
