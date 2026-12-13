# Terim sözlüğü (bölüm 2, Faz 13c)

Raporda ilk kullanımda Türkçe terim, parantez içinde İngilizce karşılığıyla verilir. Bu ilk kullanımdan sonra yalnız "Metinde kullanılan" sütunundaki biçim kullanılır. "İlk kullanım" sütunu, terimin İngilizcesiyle birlikte ilk geçtiği paragrafı gösterir (paragraf kimlikleri `report/rapor.md` içindeki `<!-- [P…] -->` yorumlarıdır ve `report/claims.md` ile aynıdır).

| Türkçe terim (ilk kullanım) | İngilizce | Metinde kullanılan | İlk kullanım |
|---|---|---|---|
| doğal dille kod arama | natural-language code search | doğal dille kod arama | P2.1.1 |
| aday havuzu | candidate pool | aday havuzu, havuz | P2.1.1 |
| docstring (çevrilmedi; Python'da fonksiyonun başındaki belgeleme metni) | docstring | docstring | P2.1.1 |
| tek doğru cevap varsayımı | single-correct-answer assumption | tek doğru cevap varsayımı | P2.1.1 |
| karşılıklı sıra | reciprocal rank | karşılıklı sıra | P2.1.1 |
| ince ayar | fine-tuning | ince ayar | P2.1.2 |
| dondurulmuş öznitelik çıkarıcı | frozen feature extractor | dondurulmuş öznitelik çıkarıcı | P2.1.2 |
| araştırma sorusu (AR) | research question | AR1 … AR7 | P2.1.2 |
| sözcüksel erişim | lexical retrieval | sözcüksel erişim | P2.1.2 (AR1) |
| gömme | embedding | gömme | P2.1.2 (AR1) |
| yoğun vektör tabanlı erişim | dense retrieval | yoğun erişim | P2.1.2 (AR1) |
| sözcükleme | tokenization | sözcükleme; sözcükleme türü (a)/(b)/(c); sözcükleyici | P2.1.2 (AR2) |
| kesilme | truncation | kesilme, kesilen belge | P2.1.2 (AR3) |
| karşılıklı sıra füzyonu | Reciprocal Rank Fusion (RRF) | RRF, füzyon | P2.1.2 (AR4) |
| makine çevirisi | machine translation | makine çevirisi | P2.1.2 (AR6) |
| doğrulama bölümü | validation split | valid (bölümü) | P2.2.1 |
| test bölümü | test split | test bölümü | P2.2.1 |
| eğitim bölümü | train split | train bölümü | P2.2.1 |
| soyut sözdizimi ağacı | abstract syntax tree (AST) | AST | P2.2.2 |
| düzenli ifade (yedeği) | regular expression (fallback) | düzenli ifade yedeği | P2.2.2 |
| sızıntı | data leakage | sızıntı | P2.2.4 |
| ters dizin | inverted index | ters dizin | P2.3.1 |
| ters belge sıklığı | inverse document frequency (IDF) | IDF | P2.3.1 |
| tanımlayıcı | identifier | tanımlayıcı | P2.3.1 |
| durak sözcük | stopword | durak sözcük | P2.3.1 |
| tam ve kaba kuvvet arama | exhaustive (brute-force) search | kaba kuvvet arama | P2.3.2 |
| yalnız kodlayıcı kipi | encoder-only mode | yalnız kodlayıcı kipi | P2.3.2 |
| ortalama havuzlama | mean pooling | ortalama havuzlama | P2.3.2 |
| azami girdi uzunluğu | maximum input length | azami girdi uzunluğu (tabloda "Azami girdi (token)"); "en çok girdi uzunluğu" kullanılmaz | P2.3.2 |
| token (çevrilmedi) | token | token | P2.3.2 |
| ön eğitim | pre-training | ön eğitim | P2.3.3 |
| hibrit erişim | hybrid retrieval | hibrit | P2.3.4 |
| kötümser eşitlik kuralı | pessimistic tie rule | kötümser eşitlik kuralı | P2.3.5 |
| ortalama karşılıklı sıra | Mean Reciprocal Rank (MRR@10) | MRR@10 | P2.4.1 |
| geri getirme oranı | recall (Recall@1, Recall@5, Recall@10) | Recall@k | P2.4.1 |
| normalleştirilmiş indirimli birikimli kazanç | normalized Discounted Cumulative Gain (nDCG@10) | nDCG@10 | P2.4.1 |
| güven aralığı | confidence interval (CI) | GA | P2.4.2 |
| eşleştirilmiş bootstrap | paired bootstrap | (eşleştirilmiş) bootstrap | P2.4.2 |
| isabet | hit | isabet | P2.4.2 |
| uyumsuz çiftler | discordant pairs | uyumsuz çiftler | P2.4.2 |
| kesin McNemar testi | exact McNemar test | McNemar testi | P2.4.2 |
| önceden sabitlenmiş seçim kuralı | pre-fixed selection rule | önceden sabitlenmiş (seçim) kuralı | P2.4.3 |
| sözlük | vocabulary | sözlük | P2.5.1 |
| aşırı uyum | overfitting | aşırı uyum | P2.5.3 |
| dondurulmuş yapılandırma | frozen configuration | dondurulmuş yapılandırma, dondurulmuş yöntemler | P2.5.4 |
| ilgililik notu | relevance grade | not, ilgililik notu | P2.6.1 |
| etiketlenmemiş (fonksiyon) | unjudged | etiketlenmemiş | P2.6.1 |
| üstel kazanç | exponential gain | üstel kazanç | P2.6.1 |
| yapay zekâ taslağı, insan son düzeltmesi | AI-drafted, human post-edited | yapay zekâ taslağı ve insan son düzeltmesi | P2.6.2 |
| kod karışık (sorgu) | code-mixed (query) | kod karışık | P2.6.2 |
| çok dilli | multilingual | çok dilli (MiniLM) | P2.6.2 |
| çeviri-sonra-arama | translate-then-search | çeviri-sonra-arama | P2.6.3 |
| açgözlü kod çözme | greedy decoding | açgözlü kod çözme | P2.6.3 |
| kapanan açık | gap closed | kapanan açık | P2.6.3 |
| yapay zekâ ön etiketli, insan doğrulamalı | AI pre-labeled, human-verified | yapay zekâ ön etiketli, insan doğrulamalı | P2.6.4 |
| çapalama yanlılığı | anchoring bias | çapalama yanlılığı | P2.6.4 |
| uyum oranı | agreement rate | uyum oranı | P2.6.4 |
| Cohen kappa katsayısı | Cohen's kappa | Cohen kappa katsayısı, κ | P2.6.4 |
| geri çeviri | round-trip (translation) | geri çeviri | P2.8.12 |

Kısaltmalar: EN = özgün İngilizce sorgu; TR = kod karışık Türkçe sorgu; TR→EN = Türkçe sorgunun yerel makine çevirisi. Yöntem adları (BM25 (a), BM25 (c), MiniLM, UniXcoder, hibrit) çevrilmez.

Not: AR4'teki "karşılıklı sıra füzyonu" terimi ekip tarafından onaylandı (Faz 13c-2).

Üslup (Faz 13c-2): sınırda kalan bir GA için "kıl payı" değil "sınırda"; iki sıralamanın yer değiştirmesi için "sıralama ters yöndeydi" yazılır.
