<!--
Rapor kaynağı (Faz 13a iskeleti). Metin henüz yazılmadı; köşeli parantezler yer tutucudur.
Kurallar: her sayı {{num:<id>}} biçiminde report/numbers.yaml'dan gelir; çıplak rakam yazılmaz
(yıllar, bölüm numaraları, "Tablo n", "Şekil n" ve allowlist hariç). Denetim:
python -m report.check_numbers ; derleme: python -m report.build_report
Atıflar: metinde {{cite:anahtar}} / {{citet:anahtar}}, KAYNAKLAR'da her girdi ayrı paragrafta
{{ref:anahtar}} (anahtarlar report/references.md); atıf yapılan her eser listede, listedeki her
eser metinde olmalı; liste alfabetik.
Bölüm planı: report/outline.md. Resmî başlıklar şablondaki gibi kalır; 2.8 ve 2.9 eklendi.
-->

# [Rapor başlığı] {.center}

# ÖZET (25–450 kelime)

[Özet metni.]

**Anahtar Kelimeler:** [anahtar kelime; anahtar kelime; …]

# 1.1 KONUNUN ÖNEMİ VE ARAŞTIRMA ÖNERİSİNİN BİLİMSEL NİTELİĞİ

**[Kalın paragraf başlığı].** [Paragraf metni.]

# 1.2 AMAÇ VE HEDEFLER

[Paragraf metni.]

**Hedef 1:** [Hedef metni.]

# 2. YÖNTEM

<!-- Faz 13c: bölüm 2 metni (taslak, ekip okuyacak). Paragraf kimlikleri [P2.x.y] report/claims.md ile eşleşir; derlemede görünmez. -->

Bu bölümde önce görev, veri, yöntemler, deney düzeni ve ek deneyler anlatılmış; bulgular araştırma sorularına göre Bölüm 2.8'de sunulmuş ve Bölüm 2.9'da tartışılmıştır.

## 2.1 Problem Tanımı, Kapsam ve Araştırma Soruları

<!-- [P2.1.1] -->
Çalışmada doğal dille kod arama (natural-language code search) görevi ele alınmıştır. Girdi kısa bir İngilizce doğal dil sorgusu, çıktı ise bir aday havuzundaki (candidate pool) Python fonksiyonlarının ilgiye göre sıralanmış ilk {{num:param.top_k}} sonucudur. Sorgu, bir fonksiyonun docstring'inden (Python'da fonksiyonun başına yazılan belgeleme metni) türetilmiş ve o sorgunun tek doğru cevabı docstring'in ait olduğu fonksiyon kabul edilmiştir (tek doğru cevap varsayımı, single-correct-answer assumption). Filtrelenmiş bir veri bölümündeki her fonksiyon hem aday hem sorgu olarak kullanılmıştır; aday havuzu doğrulama bölümünde {{num:data.valid.final}}, test bölümünde {{num:data.test.final}} fonksiyondan oluşmaktadır. Doğru fonksiyon ilk {{num:param.top_k}} sonuç arasında yer almadığında o sorgunun karşılıklı sırası (reciprocal rank) sıfır sayılmış ve sorgu ortalamada tutulmuştur.

<!-- [P2.1.2] -->
Kapsam yalnız Python dilini, fonksiyon düzeyindeki aramayı ve İngilizce sorguları içermektedir; Türkçe sorgular ek deney olarak değerlendirilmiştir. Hiçbir model eğitilmemiş ya da ince ayar (fine-tuning) ile uyarlanmamış, önceden eğitilmiş modeller dondurulmuş öznitelik çıkarıcılar (frozen feature extractors) olarak kullanılmıştır (ders kitabı §11.6). Hipotez yerine aşağıdaki araştırma soruları (AR) tanımlanmıştır:

- **AR1.** Sözcüksel erişim (lexical retrieval) yöntemi BM25, hazır gömmelere (embedding) dayanan yoğun vektör tabanlı erişimle (dense retrieval; genel amaçlı MiniLM ve koda özel UniXcoder) karşılaştırıldığında test bölümünde nasıl bir başarım gösterir?
- **AR2.** Koda duyarlı sözcükleme (tokenization) BM25'i ne ölçüde iyileştirir?
- **AR3.** Havuz büyüklüğü, sorgu ve kod uzunluğu ile girdinin kesilmesi (truncation) sonuçları nasıl etkiler?
- **AR4.** BM25 ve MiniLM sıralamalarının karşılıklı sıra füzyonu (Reciprocal Rank Fusion, RRF) ile birleştirilmesi kazanç sağlar mı?
- **AR5.** Docstring sorgularıyla elde edilen sıralama gerçek kullanıcı sorgularında korunur mu?
- **AR6.** Türkçe sorgularda yöntemlerin başarımı ne kadar düşer ve yerel makine çevirisi (machine translation) bu açığın ne kadarını kapatır?
- **AR7.** Yöntemler hangi tür sorgularda başarısız olur?

## 2.2 Veri ve Önişleme

<!-- [P2.2.1] -->
Veri olarak CodeSearchNet {{cite:husain2019}} veri kümesinin Python alt kümesi kullanılmıştır. Hugging Face Hub'daki veri deposundan sabit bir revizyonda ({{num:data.revision}}) yalnız doğrulama ve test dosyaları parquet biçiminde indirilmiş, her dosyanın SHA-256 özeti kaydedilmiş ve her yüklemede doğrulanmıştır. Eğitim (train) bölümü bu deneylerde kullanılmamıştır; tek ve kayıtlı istisna, gerçek sorgu deneyinde insan etiketli fonksiyonların aranmasıdır (Bölüm 2.6). Ham veri doğrulama bölümünde {{num:data.valid.raw}} fonksiyon ({{num:data.valid.n_repos}} depo), test bölümünde {{num:data.test.raw}} fonksiyondur ({{num:data.test.n_repos}} depo). Doğrulama bölümü (validation split; bundan sonra valid) bütün ayar ve seçimler için, test bölümü yalnız son değerlendirmeler için kullanılmıştır.

<!-- [P2.2.2] -->
Sorgu, docstring'in ilk paragrafından çıkarılmış; parametre, dönüş değeri ve hata bölümleri ile doctest satırları kesilmiştir. Kaynak verinin docstring alanında kalan dizgi öneki ve tırnaklar (valid {{num:data.valid.docstring_prefix_share}}, test {{num:data.test.docstring_prefix_share}}) temizlenmiştir. Dizine eklenen belge, docstring'i soyut sözdizimi ağacı (abstract syntax tree, AST) ile silinmiş fonksiyon kodudur; fonksiyonun adı ve imzası korunmuştur. Kod yalnız ayrıştırılmış, hiçbir aşamada çalıştırılmamıştır. Ayrıştırılamayan fonksiyonlarda (valid {{num:data.valid.parse_fail_share}}, test {{num:data.test.parse_fail_share}}; çoğunlukla eski Python sözdizimi) belgelenmiş bir düzenli ifade (regular expression) yedeği kullanılmıştır; filtrelerden sonra bu yedekle işlenen fonksiyon sayısı valid bölümünde {{num:data.valid.regex_fallback_after_filters}}, test bölümünde {{num:data.test.regex_fallback_after_filters}} olmuştur.

<!-- [P2.2.3] -->
Tablo 1'de gösterilen filtreler sırasıyla uygulanmıştır: docstring'i silindikten sonra boş ya da kullanılamaz kalan kayıtlar, {{num:data.min_query_words}} sözcükten kısa sorgular, Latin dışı yazı sistemine ait harflerin payı {{num:data.lang_threshold}} eşiğini aşan sorgular, boşlukları normalleştirildiğinde birebir aynı olan kodlar ve birden fazla fonksiyonda aynı olan sorgular. Son filtre, cevabı belirsiz olan sorguların tamamını çıkarmaktadır. Filtrelerden sonra kalan pay valid bölümünde {{num:data.valid.final_share}}, test bölümünde {{num:data.test.final_share}} olmuştur. Dil filtresi Latin alfabesiyle yazılmış İngilizce dışı sorguları ayıklamamaktadır.

| Adım | Valid: çıkarılan | Valid: kalan | Test: çıkarılan | Test: kalan |
|---|---|---|---|---|
| Ham veri | – | {{num:data.valid.raw}} | – | {{num:data.test.raw}} |
| Boş veya kullanılamaz sorgu ya da docstring | {{num:data.valid.filter.empty_or_unusable.removed}} | {{num:data.valid.filter.empty_or_unusable.remaining}} | {{num:data.test.filter.empty_or_unusable.removed}} | {{num:data.test.filter.empty_or_unusable.remaining}} |
| Sorgu {{num:data.min_query_words}} sözcükten kısa | {{num:data.valid.filter.query_under_3_words.removed}} | {{num:data.valid.filter.query_under_3_words.remaining}} | {{num:data.test.filter.query_under_3_words.removed}} | {{num:data.test.filter.query_under_3_words.remaining}} |
| Latin dışı yazı (pay > {{num:data.lang_threshold}}) | {{num:data.valid.filter.non_latin_query.removed}} | {{num:data.valid.filter.non_latin_query.remaining}} | {{num:data.test.filter.non_latin_query.removed}} | {{num:data.test.filter.non_latin_query.remaining}} |
| Birebir aynı kod | {{num:data.valid.filter.duplicate_code.removed}} | {{num:data.valid.filter.duplicate_code.remaining}} | {{num:data.test.filter.duplicate_code.removed}} | {{num:data.test.filter.duplicate_code.remaining}} |
| Birden çok fonksiyonda aynı sorgu | {{num:data.valid.filter.shared_query.removed}} | {{num:data.valid.filter.shared_query.remaining}} | {{num:data.test.filter.shared_query.removed}} | {{num:data.test.filter.shared_query.remaining}} |

Tablo 1. CodeSearchNet Python valid ve test bölümlerinde filtreleme adımları: her adımda çıkarılan ve kalan fonksiyon sayısı. Kaynak: {{num:file.20261105_235821_prepare_data_json}}.

<!-- [P2.2.4] -->
Sızıntı (data leakage) denetiminde sorgu sözcüklerinin kodda bulunma oranı ölçülmüştür. Bu oran docstring silinmeden önce {{num:data.test.overlap_before}} (tam örtüşme) iken silindikten sonra valid bölümünde {{num:data.valid.overlap_after}}, test bölümünde {{num:data.test.overlap_after}} olmuştur; kalan örtüşme fonksiyon ve argüman adlarından ve yorumlardan gelmektedir. Sorgunun silme sonrasında kendi kodunda birebir geçtiği fonksiyonlarda (valid {{num:data.valid.query_in_code_after}}, test {{num:data.test.query_in_code_after}}) özet cümle yazarca bir yorumda ya da iletide tekrarlanmıştır; bunlar önişleme kaynaklı sızıntı olmadığından tutulmuştur. Ayrıca {{num:data.leakage_sample_n}} rastgele (sorgu, kod) çifti elle incelenmiştir ({{num:file.docs_leakage_check_md}}).

<!-- [P2.2.5] -->
Havuz büyüklüğü deneyi için test bölümünden iç içe havuzlar ({{num:data.pool.1k}} ⊂ {{num:data.pool.5k}} ⊂ tam havuz) tek bir rastgele permütasyonla (tohum {{num:stat.seed}}) oluşturulmuştur. Bir havuzun sorguları yalnız o havuzdaki fonksiyonlardan alınmıştır.

## 2.3 Erişim Yöntemleri

<!-- [P2.3.1] -->
**BM25.** Sözcüksel erişim için BM25 {{cite:robertson2009}} numpy ve scipy.sparse ile ters dizin (inverted index) üzerinde yeniden uygulanmıştır. Ters belge sıklığı (inverse document frequency, IDF) için ders kitabındaki Robertson biçimi kullanılmış {{cite:textbook}}, negatif IDF değerleri kırpılmamış ve her farklı sorgu terimi bir kez sayılmıştır. BM25 türleri arasındaki farklar sonuçları etkileyebildiğinden {{cite:kamphuis2020}} uygulama BM25S kütüphanesiyle {{cite:lu2024}} çapraz denetlenmiş ve aynı sıralamaları verdiği görülmüştür. Üç sözcükleme türü karşılaştırılmıştır: (a) küçük harfe çevrilmiş harf, rakam ve alt çizgi dizileri, yani tanımlayıcılar (identifier) bütün kalır; (b) (a)'ya ek olarak snake_case ve camelCase tanımlayıcılar parçalarına ayrılır; (c) (b)'ye ek olarak Python anahtar sözcükleri ve İngilizce durak sözcükleri (stopword; Lucene listesi) atılır. Sorgu ve kod aynı sözcükleyiciden geçirilmiş, sözlükte bulunmayan sorgu terimleri atılmıştır. Temel yöntem ders kitabı değerleriyle BM25 (a) (k1 = {{num:param.bm25_a.k1}}, b = {{num:param.bm25_a.b}}), seçilen yapılandırma BM25 (c) (k1 = {{num:param.bm25_c.k1}}, b = {{num:param.bm25_c.b}}) olmuştur (Bölüm 2.5).

<!-- [P2.3.2] -->
**Yoğun erişim.** Yoğun erişimde sorgu ve belge aynı kodlayıcıyla birer gömmeye dönüştürülmüş, gömmeler L2 normuyla normalleştirilmiş ve kosinüs benzerliği iç çarpım olarak hesaplanmıştır. Arama, yaklaşık yöntemler yerine numpy ile tam ve kaba kuvvet (exhaustive) olarak yapılmıştır. Genel amaçlı model olarak MiniLM mimarisine {{cite:wang2020}} dayanan ve sentence-transformers ile {{cite:reimers2019}} ince ayarlanmış all-MiniLM-L6-v2 kullanılmış, model sentence-transformers kütüphanesiyle yüklenmiştir. Koda özel model UniXcoder {{cite:guo2022}} transformers kütüphanesiyle {{cite:wolf2020}} çalıştırılmıştır. Modelin resmî kod arama kullanımındaki gibi yalnız kodlayıcı kipi (encoder-only mode) ve ortalama havuzlama (mean pooling) kullanılmış, girdi biçimi resmî CodeBERT deposundaki örnekten (commit {{num:model.codebert.commit}}) yeniden yazılmış ve model kartındaki örnek benzerlik değerleri birebir yeniden üretilmiştir. Azami girdi uzunluğu belge ve sorgu için {{num:param.max_len}} token'dır (Bölüm 2.5); daha uzun girdiler kesilmiştir. Kullanılan modeller Tablo 2'de özetlenmiştir.

<!-- [P2.3.3] -->
**Sızıntı riski.** Her iki yoğun modelin eğitim verisinde CodeSearchNet yer almaktadır. all-MiniLM-L6-v2'nin model kartı, ince ayar verileri arasında CodeSearchNet (docstring, kod) çiftlerini saymaktadır. UniXcoder'ın ön eğitim (pre-training) verisi ise C4 ve CodeSearchNet'tir {{cite:guo2022}}; bu bilgi makalenin Ek B bölümünde yer almaktadır. İki kaynak da hangi veri bölümlerinin kullanıldığını belirtmediğinden, iki modelin de bu çalışmanın değerlendirme fonksiyonlarını eğitim sırasında görmüş olabileceği varsayılmıştır ({{num:file.docs_model_notes_md}}). BM25 ise hiçbir veriyle eğitilmemektedir; IDF ve ortalama belge uzunluğu yalnız değerlendirilen havuzdan hesaplanır, dolayısıyla bu tür bir maruziyet taşımaz. Bu nedenle yoğun modellerin mutlak skorları şişkin olabilir, BM25 ile aralarındaki farkın bir bölümü bu maruziyetten kaynaklanıyor olabilir ve genel amaçlı ile koda özel model arasındaki fark yalnız alan eğitimine bağlanamaz.

| Model | Kullanım | Revizyon | Azami girdi (token) | Havuzlama | Lisans | Eğitim verisinde CodeSearchNet |
|---|---|---|---|---|---|---|
| all-MiniLM-L6-v2 | genel amaçlı İngilizce gömme | {{num:model.minilm.revision}} | {{num:param.max_len}} | ortalama + L2 | Apache-2.0 | var (ince ayar verisi; bölümler belirtilmemiş) |
| unixcoder-base | koda özel gömme | {{num:model.unixcoder.revision}} (safetensors dönüşümü) | {{num:param.max_len}} | yalnız kodlayıcı kipi, ortalama + L2 | Apache-2.0 | var (ön eğitim verisi; bölümler belirtilmemiş) |
| paraphrase-multilingual-MiniLM-L12-v2 | çok dilli gömme (yalnız Türkçe sorgu deneyi) | {{num:model.multilingual.revision}} | {{num:param.max_len.multilingual}} | ortalama + L2 | Apache-2.0 | model kartında bilgi yok |
| opus-mt-tr-en | Türkçe→İngilizce makine çevirisi (yalnız çeviri-sonra-arama) | {{num:tts.model_revision}} (safetensors dönüşümü) | – | – | Apache-2.0 | bilinen yok |

Tablo 2. Kullanılan önceden eğitilmiş modeller. Revizyonlar Hugging Face Hub commit kimliklerinin ilk sekiz karakteridir; hiçbir model eğitilmemiş ya da ince ayar ile uyarlanmamıştır. Kaynak: {{num:file.docs_model_notes_md}}, {{num:file.docs_sources_md}}.

<!-- [P2.3.4] -->
**Hibrit erişim.** Hibrit erişimde (hybrid retrieval) BM25 (c) ve MiniLM sıralamaları RRF ile {{cite:cormack2009}} birleştirilmiştir: bir belgenin füzyon skoru, yer aldığı her listede, sırasının c sabitiyle toplamının tersi alınarak bulunan değerlerin toplamıdır. Her liste ilk {{num:param.rrf.depth}} sırada kesilmiş, listede yer almayan bir belge o listeden katkı almamıştır; c = {{num:param.rrf.c}} valid üzerinde seçilmiştir. Hibritte MiniLM'in kullanılması, "en iyi yoğun model en yüksek valid MRR@10 değerine sahip olandır" kuralının sonucudur (Bölüm 2.5).

<!-- [P2.3.5] -->
**Eşit skorlar.** Bütün deneylerde kötümser eşitlik kuralı (pessimistic tie rule) uygulanmıştır: doğru fonksiyonla aynı ya da daha yüksek skor alan diğer bütün adaylar doğru fonksiyonun önüne yerleştirilmiştir. Böylece eşit skorlar hiçbir yönteme sıra avantajı sağlamamıştır.

## 2.4 Deney Düzeni, Ölçütler ve İstatistiksel Karşılaştırma

<!-- [P2.4.1] -->
Birincil ölçüt ilk {{num:param.top_k}} sonuçta ortalama karşılıklı sıradır (Mean Reciprocal Rank, MRR@10): her sorgu için doğru fonksiyonun sırasının tersi alınır, doğru fonksiyon ilk {{num:param.top_k}} sonuçta değilse değer sıfırdır. İkincil ölçütler geri getirme oranı (Recall@1, Recall@5, Recall@10; doğru fonksiyonun ilk k sonuçta bulunduğu sorguların payı) ve normalleştirilmiş indirimli birikimli kazançtır (normalized Discounted Cumulative Gain, nDCG@10) {{cite:jarvelin2002}}. Tek doğru cevaplı ana deneyde nDCG@10, MRR@10 ile büyük ölçüde aynı bilgiyi taşıdığı için yalnız Tablo 4'te verilmiştir; derecelendirilmiş ilgililik notlarının bulunduğu gerçek sorgu deneyinde ise birincil ölçüttür (ders kitabı Bölüm 16).

<!-- [P2.4.2] -->
Yöntem karşılaştırmaları sorgular üzerinden eşleştirilmiştir. A − B farkı için {{num:stat.confidence}} güven aralığı (confidence interval; GA), yüzdelik eşleştirilmiş bootstrap (paired bootstrap) yöntemiyle {{cite:efron1993}} hesaplanmıştır ({{num:stat.n_resamples}} yeniden örnekleme, tohum {{num:stat.seed}}); eşleştirilmiş bootstrap ve anlamlılık testlerinin bilgi erişiminde kullanımı için bkz. {{citet:smucker2007}}. Recall@10 isabetleri (hit) için uyumsuz çiftler (discordant pairs) üzerinde kesin McNemar testi (exact McNemar test) {{cite:mcnemar1947}} uygulanmıştır (ders kitabı §4.7 ile §4.8). Bir fark yalnız GA sıfırı içermediğinde anlamlı sayılmış, çoklu karşılaştırma düzeltmesi yapılmamıştır. Tam test havuzunda sorgu sayısı yüksek olduğundan çok küçük farklar da anlamlı çıkabilmektedir; bu nedenle istatistiksel anlamlılık ile farkın pratik büyüklüğü ayrı ayrı değerlendirilmiştir.

<!-- [P2.4.3] -->
Bütün ayar ve model seçimleri valid bölümünde ({{num:valid.n_queries}} sorgu) yapılmıştır. Her seçimin kuralı ("en yüksek valid MRR@10") ilgili deneyden önce projenin karar günlüğüne yazılmış, yani önceden sabitlenmiş bir seçim kuralı (pre-fixed selection rule) olarak uygulanmıştır. Test bölümü yalnız son değerlendirme olarak tanımlanan fazlarda ve her deney için bir kez değerlendirilmiş; deney betikleri açık bir son test bayrağı olmadan test bölümünü işlememiştir. Test sonuçları hiçbir ayarın değiştirilmesinde kullanılmamıştır. Sonraki fazlarda (Faz 9 ve Faz 12) dondurulmuş yapılandırmalar test bölümünde yalnız yeniden üretilebilirliği doğrulamak amacıyla yeniden hesaplanmış; yeniden hesaplanan sıralar saklanan sıralarla aynı çıkmış (Faz 9: her yöntemde {{num:ea.rank_agreement_n}}/{{num:ea.export_n}} sorgu; Faz 12: her koşulda {{num:tts.identical_ranks.minilm_en}}/{{num:tr.n_queries}} sorgu) ve hiçbir ayar değiştirilmemiştir. Faz 8b'nin değerlendirme kuralları herhangi bir ölçümden önce, Faz 8a örneklemesiyle aynı commit'te kaydedildi ({{num:git.commit.2136a3c}}); Faz 12'nin protokolü ayrıca tek başına commit edildi ({{num:git.commit.445ccdd}}).

<!-- [P2.4.4] -->
Deneyler bir MacBook Air (Apple Silicon, MPS) üzerinde, ana test koşusu (Faz 6) ise ikinci bir makinede (Windows, CPU) yürütülmüştür (uyum için bkz. 2.7).

## 2.5 Doğrulama Bölümünde Ayar Seçimi

<!-- [P2.5.1] -->
Valid bölümündeki seçimler Tablo 3'te özetlenmiştir. Ders kitabı parametreleriyle sözcükleme türleri karşılaştırıldığında MRR@10 değeri (a) türünde {{num:valid.bm25.tok_a.mrr10}}, (b) türünde {{num:valid.bm25.tok_b.mrr10}}, (c) türünde {{num:valid.bm25.tok_c.mrr10}} olmuştur. Tanımlayıcıların bölünmesi ((b) − (a)) ΔMRR@10 = {{num:cmp.valid.tok_b_vs_a.dmrr10}} (GA {{num:cmp.valid.tok_b_vs_a.ci}}, McNemar p {{num:cmp.valid.tok_b_vs_a.p}}), anahtar ve durak sözcüklerin atılması ((c) − (b)) ΔMRR@10 = {{num:cmp.valid.tok_c_vs_b.dmrr10}} (GA {{num:cmp.valid.tok_c_vs_b.ci}}, p = {{num:cmp.valid.tok_c_vs_b.p}}) kazanç sağlamıştır. Bölme işlemi sözlüğü (vocabulary) {{num:valid.bm25.tok_a.vocab}} terimden {{num:valid.bm25.tok_b.vocab}} terime indirmiştir; hiçbir terimi sözlükte bulunmayan sorgu sayısı (a) türünde {{num:valid.bm25.tok_a.no_term_queries}}, (b) türünde {{num:valid.bm25.tok_b.no_term_queries}} olmuştur.

<!-- [P2.5.2] -->
BM25 (c) için k1 ∈ {{{num:param.grid.k1.0.9}}; {{num:param.grid.k1.1.2}}; {{num:param.grid.k1.1.5}}; {{num:param.grid.k1.2.0}}} ve b ∈ {{{num:param.grid.b.0.5}}; {{num:param.grid.b.0.75}}; {{num:param.grid.b.0.9}}} ızgarası denenmiştir. En iyi değer ızgaranın kenarında (b = {{num:param.grid.b.0.9}}) çıktığı için ızgara, ekip kararıyla b = {{num:param.grid.b.1.0}} ile bir kez genişletilmiş ve k1 = {{num:param.bm25_c.k1}}, b = {{num:param.bm25_c.b}} seçilmiştir (MRR@10 = {{num:valid.bm25.selected.mrr10}}). b = {{num:param.grid.b.0.9}} ile farkı küçüktür: ΔMRR@10 = {{num:cmp.valid.b10_vs_b09.dmrr10}} (GA {{num:cmp.valid.b10_vs_b09.ci}}), Recall@10 isabetlerinde ise anlamlı değildir (McNemar p = {{num:cmp.valid.b10_vs_b09.p}}). b parametresinin tanım aralığının üst sınırına ulaşıldığından ızgara daha fazla genişletilememiştir. IDF türü önceden Robertson olarak sabitlenmiş, yalnız k1 ve b ayarlanmıştır. k1 = {{num:param.grid.k1.1.5}}, b = {{num:param.grid.b.0.9}} noktasında lucene ({{num:cmp.valid.lucene_vs_robertson.dmrr10}}, GA {{num:cmp.valid.lucene_vs_robertson.ci}}) ve atire ({{num:cmp.valid.atire_vs_robertson.dmrr10}}, GA {{num:cmp.valid.atire_vs_robertson.ci}}) türlerinin farkları anlamlı, ancak pratikte ihmal edilebilir büyüklüktedir.

<!-- [P2.5.3] -->
Yoğun modellerde azami girdi uzunluğu önce {{num:param.max_len.256}} ve {{num:param.max_len.512}} token için denenmiş, iki modelde de {{num:param.max_len.512}} token daha kötü sonuç vermiştir (MiniLM: ΔMRR@10 = {{num:cmp.valid.minilm_512_vs_256.dmrr10}}, GA {{num:cmp.valid.minilm_512_vs_256.ci}}; UniXcoder: {{num:cmp.valid.unixcoder_512_vs_256.dmrr10}}, GA {{num:cmp.valid.unixcoder_512_vs_256.ci}}). Izgara ekip kararıyla {{num:param.max_len.128}} token ile genişletilmiş ve iki model için de {{num:param.max_len.128}} seçilmiştir. MiniLM'de kazanç açıktır ({{num:cmp.valid.minilm_128_vs_256.dmrr10}}, GA {{num:cmp.valid.minilm_128_vs_256.ci}}); UniXcoder'da ise küçüktür ({{num:cmp.valid.unixcoder_128_vs_256.dmrr10}}, GA {{num:cmp.valid.unixcoder_128_vs_256.ci}}; Recall@10 için McNemar p = {{num:cmp.valid.unixcoder_128_vs_256.p}}). Daha kısa uzunluk denenmemiştir: MiniLM'in ince ayarı model kartına göre {{num:param.max_len.128}} token sınırıyla yapılmıştır, UniXcoder'daki kazanç küçülmüştür ve ızgaranın valid üzerinde tekrar tekrar genişletilmesi aşırı uyum (overfitting) riski taşır. Bu ayarda valid belgelerinin yaklaşık yarısı kesilmektedir (MiniLM {{num:valid.minilm.docs_over_128_share}}, UniXcoder {{num:valid.unixcoder.docs_over_128_share}}). {{num:param.max_len.128}} token'da iki model valid üzerinde istatistiksel olarak berabere kalmıştır (UniXcoder − MiniLM: ΔMRR@10 = {{num:cmp.valid.unixcoder_vs_minilm_128.dmrr10}}, GA {{num:cmp.valid.unixcoder_vs_minilm_128.ci}}, p = {{num:cmp.valid.unixcoder_vs_minilm_128.p}}). {{num:param.max_len.256}} token'da sıralama ters yöndeydi ({{num:cmp.valid.unixcoder_vs_minilm_256.dmrr10}}, GA {{num:cmp.valid.unixcoder_vs_minilm_256.ci}}). Hibrit için MiniLM'in seçilmesi bu beraberlik içinde yalnız önceden sabitlenmiş kurala dayanmaktadır.

<!-- [P2.5.4] -->
RRF sabiti c ∈ {{{num:param.rrf.grid.2}}; {{num:param.rrf.grid.10}}; {{num:param.rrf.grid.60}}} arasından seçilmiştir. c = {{num:param.rrf.grid.2}} ({{num:valid.hybrid.c2.mrr10}}) ile c = {{num:param.rrf.grid.10}} ({{num:valid.hybrid.c10.mrr10}}) pratikte berabere kalmış, kurala göre c = {{num:param.rrf.c}} seçilmiştir. Bu seçimlerden sonra dört yöntem ve hibrit için yapılandırma dondurulmuş ve test bölümü bu dondurulmuş yapılandırmayla (frozen configuration) değerlendirilmiştir.

| Yapılandırma | Seçildi | MRR@10 | Recall@1 | Recall@5 | Recall@10 |
|---|---|---|---|---|---|
| BM25 (a), k1 = {{num:param.bm25_a.k1}}, b = {{num:param.bm25_a.b}} (ders kitabı) | temel yöntem | {{num:valid.bm25.tok_a.mrr10}} | {{num:valid.bm25.tok_a.r1}} | {{num:valid.bm25.tok_a.r5}} | {{num:valid.bm25.tok_a.r10}} |
| BM25 (b), k1 = {{num:param.bm25_a.k1}}, b = {{num:param.bm25_a.b}} | | {{num:valid.bm25.tok_b.mrr10}} | {{num:valid.bm25.tok_b.r1}} | {{num:valid.bm25.tok_b.r5}} | {{num:valid.bm25.tok_b.r10}} |
| BM25 (c), k1 = {{num:param.bm25_a.k1}}, b = {{num:param.bm25_a.b}} | | {{num:valid.bm25.tok_c.mrr10}} | {{num:valid.bm25.tok_c.r1}} | {{num:valid.bm25.tok_c.r5}} | {{num:valid.bm25.tok_c.r10}} |
| BM25 (c), k1 = {{num:param.bm25_c.k1}}, b = {{num:param.bm25_c.b}} | evet | {{num:valid.bm25.selected.mrr10}} | {{num:valid.bm25.selected.r1}} | {{num:valid.bm25.selected.r5}} | {{num:valid.bm25.selected.r10}} |
| MiniLM, {{num:param.max_len.128}} token | evet | {{num:valid.minilm.len128.mrr10}} | {{num:valid.minilm.len128.r1}} | {{num:valid.minilm.len128.r5}} | {{num:valid.minilm.len128.r10}} |
| MiniLM, {{num:param.max_len.256}} token | | {{num:valid.minilm.len256.mrr10}} | {{num:valid.minilm.len256.r1}} | {{num:valid.minilm.len256.r5}} | {{num:valid.minilm.len256.r10}} |
| MiniLM, {{num:param.max_len.512}} token | | {{num:valid.minilm.len512.mrr10}} | {{num:valid.minilm.len512.r1}} | {{num:valid.minilm.len512.r5}} | {{num:valid.minilm.len512.r10}} |
| UniXcoder, {{num:param.max_len.128}} token | evet | {{num:valid.unixcoder.len128.mrr10}} | {{num:valid.unixcoder.len128.r1}} | {{num:valid.unixcoder.len128.r5}} | {{num:valid.unixcoder.len128.r10}} |
| UniXcoder, {{num:param.max_len.256}} token | | {{num:valid.unixcoder.len256.mrr10}} | {{num:valid.unixcoder.len256.r1}} | {{num:valid.unixcoder.len256.r5}} | {{num:valid.unixcoder.len256.r10}} |
| UniXcoder, {{num:param.max_len.512}} token | | {{num:valid.unixcoder.len512.mrr10}} | {{num:valid.unixcoder.len512.r1}} | {{num:valid.unixcoder.len512.r5}} | {{num:valid.unixcoder.len512.r10}} |
| Hibrit (BM25 (c) + MiniLM), c = {{num:param.rrf.grid.2}} | evet | {{num:valid.hybrid.c2.mrr10}} | {{num:valid.hybrid.c2.r1}} | {{num:valid.hybrid.c2.r5}} | {{num:valid.hybrid.c2.r10}} |
| Hibrit (BM25 (c) + MiniLM), c = {{num:param.rrf.grid.10}} | | {{num:valid.hybrid.c10.mrr10}} | {{num:valid.hybrid.c10.r1}} | {{num:valid.hybrid.c10.r5}} | {{num:valid.hybrid.c10.r10}} |
| Hibrit (BM25 (c) + MiniLM), c = {{num:param.rrf.grid.60}} | | {{num:valid.hybrid.c60.mrr10}} | {{num:valid.hybrid.c60.r1}} | {{num:valid.hybrid.c60.r5}} | {{num:valid.hybrid.c60.r10}} |

Tablo 3. Valid bölümünde ayar seçimi, tam havuz ({{num:valid.n_queries}} sorgu). Seçim kuralı (en yüksek valid MRR@10) her deneyden önce sabitlenmiştir. Tam k1 × b ızgarası {{num:file.20261106_001239_bm25_valid_phase4_summary_json}} ve {{num:file.20261106_001725_bm25_valid_b_extension_summary_json}} dosyalarındadır. Kaynak: {{num:file.20261106_001239_bm25_valid_phase4_summary_json}}, {{num:file.20261106_124240_dense_valid_len_extension_summary_json}}, {{num:file.20261106_003235_dense_valid_phase5_summary_json}}, {{num:file.20261128_223152_hybrid_valid_summary_json}}.

## 2.6 Ek Deneyler

<!-- [P2.6.1] -->
**Gerçek sorgular (Faz 7).** CodeSearchNet'in {{num:real.n_queries}} gerçek kullanıcı sorgusu ve bunlara verilmiş insan ilgililik notları (relevance grades) {{cite:husain2019}} sabit bir commit'ten ({{num:real.commit}}) alınmıştır. Etiketli fonksiyonlar URL ile eşleştirildiğinde train bölümü olmadan eşleşme oranı yalnız {{num:real.match_rate_without_train}} olmuştur. Bu nedenle ekip kararıyla train dosyası yalnız etiketli fonksiyonları bulmak için okunmuş (hiçbir şey eğitilmemiş ya da ayarlanmamıştır) ve eşleşme oranı {{num:real.match_rate}} olmuştur. Havuz, test havuzuna eşleşen {{num:real.pool_extra}} etiketli fonksiyonun eklenmesiyle {{num:real.pool}} fonksiyona çıkmıştır. Bir (sorgu, fonksiyon) çiftinin notu etiketçilerin notlarının ortalaması olarak alınmıştır. nDCG@10 üstel kazançla (exponential gain) hesaplanmış, etiketlenmemiş (unjudged) fonksiyonlar ilgisiz sayılmıştır (ders kitabı §16.9.1). Recall@10 için ortalama notu en az {{num:real.recall_min_grade}} olan fonksiyonlar ilgili kabul edilmiştir. İlgili hiçbir eşleşmiş fonksiyonu olmayan {{num:real.excluded_no_g1}} sorgu çıkarılmış; {{num:real.n_evaluated}} sorgu (Recall@10 için {{num:real.n_recall}}) değerlendirilmiştir. Bu kurallar herhangi bir ölçümden önce sabitlenmiştir.

<!-- [P2.6.2] -->
**Türkçe sorgular (Faz 8).** Test havuzundan tohum {{num:stat.seed}} ile {{num:tr.n_queries}} sorgu örneklenmiştir. Kod biçimli öğeler içeren ({{num:tr.sample.excluded_code}}) ve {{num:tr.sample.max_words}} sözcükten uzun ({{num:tr.sample.excluded_long}}) sorgular örneklemeden önce dışlanmış, {{num:tr.sample.eligible}} uygun sorgu kalmıştır. Türkçe sorgular yapay zekâ taslağı ve insan son düzeltmesiyle (AI-drafted, human post-edited) hazırlanmıştır: taslakları Claude Code üretmiş, satırların yarısını bir ekip üyesi, diğer yarısını öteki ekip üyesi okuyup düzeltmiştir ({{num:tr.postedit.identical}} sorgu taslakla aynı kalmış, {{num:tr.postedit.changed}} sorgu değiştirilmiştir). Sorgular kod karışıktır (code-mixed): Türkçe cümlelerde İngilizce teknik terimler ve tanımlayıcılar (ör. dict, key, URL) korunmuştur. Her sorgu, tam test havuzunda İngilizce ve Türkçe biçimiyle dondurulmuş yöntemlerle ve ayrıca çok dilli (multilingual) bir MiniLM modeliyle {{cite:reimers2020}} (Tablo 2; ayar yapılmadan) aranmıştır. Türkçe − İngilizce farkları için bootstrap GA hesaplanmıştır.

<!-- [P2.6.3] -->
**Çeviri-sonra-arama (translate-then-search; Faz 12).** Aynı {{num:tr.n_queries}} Türkçe sorgu, opus-mt-tr-en modeliyle {{cite:tiedemann2020}} yerel olarak İngilizceye çevrilmiş ve dondurulmuş İngilizce yöntemlerle aranmıştır. Çeviride açgözlü kod çözme (greedy decoding; ışın sayısı {{num:tts.num_beams}}) ve en çok {{num:tts.max_new_tokens}} yeni token kullanılmıştır. Üç koşul karşılaştırılmıştır: özgün İngilizce (EN), Türkçe (TR) ve Türkçeden çevrilmiş İngilizce (TR→EN). Kapanan açık (gap closed), (TR→EN − TR)/(EN − TR) oranı olarak tanımlanmıştır. Karşılaştırmalarda bootstrap GA ve kesin McNemar testi kullanılmıştır. Protokol, herhangi bir çeviri ya da ölçümden önce tek başına commit edilmiştir ({{num:git.commit.445ccdd}}). Test bölümü bu deney için bir kez değerlendirilmiştir.

<!-- [P2.6.4] -->
**Hata analizi (Faz 9).** Test sorguları, doğru fonksiyonu ilk {{num:param.top_k}} sonuçta bulup bulamamalarına göre BM25 (c) ve MiniLM için üç gruba ayrılmıştır: BM25 başarısız ve MiniLM başarılı ({{num:ea.eligible.bm25_fail_minilm_ok}} sorgu), MiniLM başarısız ve BM25 başarılı ({{num:ea.eligible.minilm_fail_bm25_ok}}), ikisi de başarısız ({{num:ea.eligible.both_fail}}). Her gruptan tohum {{num:stat.seed}} ile toplam {{num:ea.export_n}} örnek çekilmiş, zaman kısıtı nedeniyle ve herhangi bir etiketlemeden önce bu sayı {{num:ea.subset_n}} örneğe (grup başına {{num:ea.subset_per_group}}) indirilmiştir. Örnekler, sabit bir karar sırasına sahip {{num:ea.n_categories}} kategoriden birine atanmıştır ({{num:file.docs_error_labeling_guide_md}}). Etiketleme yapay zekâ ön etiketli ve insan doğrulamalıdır (AI pre-labeled, human-verified): bütün örnekleri Claude ön etiketlemiş, her ekip üyesi {{num:ea.agree.yagmur.n}} örneği doğrulamıştır. Doğrulayıcılar yapay zekâ etiketini karar vermeden önce gördüğünden ölçülen uyum çapalama yanlılığı (anchoring bias) içerir. Ön etiketler ile son etiketler arasındaki uyum, uyum oranı (agreement rate) ve Cohen kappa katsayısıyla (Cohen's kappa) {{cite:cohen1960}} raporlanmıştır (ders kitabı §3.9).

## 2.7 Tekrarlanabilirlik, Güvenlik ve Etik

<!-- [P2.7.1] -->
Veri ve modellerin her indirmesi sabit bir revizyona bağlanmış (Tablo 2), dosyaların SHA-256 özetleri bir manifestoda tutulmuş ve her yüklemede doğrulanmıştır. Uzak kod çalıştırılmamış (trust_remote_code kullanılmamış, veri kümesi yükleme betikleri çalıştırılmamış), proje kodunda pickle kullanılmamış ve sonuçlar JSON, CSV ve parquet biçiminde saklanmıştır. Model ağırlıkları yalnız safetensors biçiminde yüklenmiştir. UniXcoder ve opus-mt-tr-en modellerinin ana dalında yalnız pickle tabanlı ağırlıklar bulunduğundan Hub'ın safetensors dönüşüm revizyonları kullanılmıştır. UniXcoder dönüşümü model kartındaki örnek benzerliklerin birebir yeniden üretilmesiyle, opus-mt-tr-en dönüşümü ise bütün tensörlerin özgün ağırlıklarla bayt düzeyinde aynı olduğunun pickle açılmadan denetlenmesiyle doğrulanmıştır.

<!-- [P2.7.2] -->
İşlenmiş test verisinin SHA-256 özeti iki makinede aynıdır ({{num:repro.processed_test_sha}}). Windows'ta (CPU) yapılan ana test koşusunun sıraları MacBook'ta (MPS) yeniden hesaplandığında BM25 (c) için {{num:repro.test_bm25c_identical_ranks}} sorgunun tamamında, MiniLM için {{num:repro.test_minilm_identical_ranks}}/{{num:repro.test_minilm_n}} sorguda aynı sıra elde edilmiştir; kalan farkların kayan nokta hesabındaki donanım farkından (MPS ve CPU) kaynaklandığı düşünülmektedir. Hızlı tekrar koşusu ({{num:repro.quick.n_queries}} sorgu) iki önceki koşuyla karşılaştırıldığında her yöntemde sırası farklı olan sorgu sayısı {{num:repro.quick.ref1.minilm.ranks_differ}} olmuştur; bu koşuda gömmeler doğrulanmış önbellekten okunduğu için tekrar, kodlamayı değil arama ve değerlendirme hattını kapsamaktadır. Depoda {{num:repro.tests_collected}} otomatik test bulunmakta, bağımlılık denetimi (pip-audit) "{{num:repro.pip_audit}}" sonucunu vermektedir. Her deney parametreleri, revizyonları ve sorgu başına sıraları içeren bir sonuç dosyası yazmış; rapordaki her sayı bu dosyalardan otomatik olarak yeniden türetilen bir sayı kaydından (report/numbers.yaml) alınmıştır.

<!-- [P2.7.3] -->
Raporda ve demoda gösterilen bütün örnekler, e-posta adreslerini ve anahtar benzeri dizgileri maskeleyen bir işlevden geçirilmiş; her kod örneğinde kaynak deposu atıf olarak verilmiştir. CodeSearchNet'teki her örnek kendi kaynak deposunun lisansını taşıdığından veri depoya konmamış ve yeniden dağıtılmamıştır; gerçek sorgular MIT, modeller Apache-2.0 lisanslıdır. Kayıtlı istisnalar, train dosyasının yalnız etiketli fonksiyonları bulmak için okunması ve Faz 8'deki docstring alıntılarının kaynak URL'leriyle depoya eklenmesidir; tam üçüncü taraf kodu içeren hata analizi dosyaları depoya konmamıştır. Üretken yapay zekâ kullanımı Bölüm 5'te beyan edilmiştir.

## 2.8 Bulgular

**AR1 — BM25 ile hazır yoğun gömmelerin karşılaştırılması**

<!-- [P2.8.1] -->
Test bölümünün tam havuzundaki sonuçlar Tablo 4 ve Şekil 1'de, eşleştirilmiş karşılaştırmalar Tablo 5'te verilmiştir. MRR@10 değeri BM25 (c) için {{num:test.full.bm25_c.mrr10}}, MiniLM için {{num:test.full.minilm.mrr10}}, UniXcoder için {{num:test.full.unixcoder.mrr10}} olmuştur. İki yoğun model de BM25 (c)'nin anlamlı biçimde üzerindedir: MiniLM − BM25 (c) ΔMRR@10 = {{num:cmp.test.minilm_vs_bm25c.dmrr10}} (GA {{num:cmp.test.minilm_vs_bm25c.ci}}, McNemar p = {{num:cmp.test.minilm_vs_bm25c.p}}), UniXcoder − BM25 (c) ΔMRR@10 = {{num:cmp.test.unixcoder_vs_bm25c.dmrr10}} (GA {{num:cmp.test.unixcoder_vs_bm25c.ci}}, p = {{num:cmp.test.unixcoder_vs_bm25c.p}}). Üstünlük tek yönlü değildir: MiniLM'in doğru fonksiyonu ilk {{num:param.top_k}} sonuçta bulup BM25 (c)'nin bulamadığı {{num:cmp.test.minilm_vs_bm25c.mcnemar_b}} sorguya karşılık, tersinin geçerli olduğu {{num:cmp.test.minilm_vs_bm25c.mcnemar_c}} sorgu vardır.

<!-- [P2.8.2] -->
UniXcoder − MiniLM farkı ΔMRR@10 = {{num:cmp.test.unixcoder_vs_minilm.dmrr10}} (GA {{num:cmp.test.unixcoder_vs_minilm.ci}}, p = {{num:cmp.test.unixcoder_vs_minilm.p}}) olarak ölçülmüştür. Bu fark istatistiksel olarak anlamlı, ancak pratikte çok küçüktür; GA'nın alt sınırı sıfıra çok yakındır. Aynı iki model valid bölümünde berabere kalmıştır (Bölüm 2.5). Bu nedenle iki yoğun modelin sırası bölümden bölüme kararlı değildir ve modeller bu karşılaştırmada pratikte eşdeğer kabul edilmiştir. nDCG@10 değerleri aynı sıralamayı vermektedir (Tablo 4). Hazır gömmeler, ayarlanmış BM25'e karşı tutarlı bir üstünlük göstermiştir; ancak bu üstünlüğün bir bölümü yoğun modellerin CodeSearchNet'e maruz kalmış olmasından kaynaklanıyor olabilir (Bölüm 2.3).

| Yöntem | MRR@10 | Recall@1 | Recall@5 | Recall@10 | nDCG@10 |
|---|---|---|---|---|---|
| BM25 (a), k1 = {{num:param.bm25_a.k1}}, b = {{num:param.bm25_a.b}} | {{num:test.full.bm25_a.mrr10}} | {{num:test.full.bm25_a.r1}} | {{num:test.full.bm25_a.r5}} | {{num:test.full.bm25_a.r10}} | {{num:test.full.bm25_a.ndcg10}} |
| BM25 (c), k1 = {{num:param.bm25_c.k1}}, b = {{num:param.bm25_c.b}} | {{num:test.full.bm25_c.mrr10}} | {{num:test.full.bm25_c.r1}} | {{num:test.full.bm25_c.r5}} | {{num:test.full.bm25_c.r10}} | {{num:test.full.bm25_c.ndcg10}} |
| MiniLM ({{num:param.max_len}} token) | {{num:test.full.minilm.mrr10}} | {{num:test.full.minilm.r1}} | {{num:test.full.minilm.r5}} | {{num:test.full.minilm.r10}} | {{num:test.full.minilm.ndcg10}} |
| UniXcoder ({{num:param.max_len}} token) | {{num:test.full.unixcoder.mrr10}} | {{num:test.full.unixcoder.r1}} | {{num:test.full.unixcoder.r5}} | {{num:test.full.unixcoder.r10}} | {{num:test.full.unixcoder.ndcg10}} |
| Hibrit (RRF, c = {{num:param.rrf.c}}) | {{num:test.full.hybrid.mrr10}} | {{num:test.full.hybrid.r1}} | {{num:test.full.hybrid.r5}} | {{num:test.full.hybrid.r10}} | {{num:test.full.hybrid.ndcg10}} |

Tablo 4. Test bölümü, tam havuz ({{num:test.n_queries}} sorgu ve aday): dondurulmuş yapılandırmaların sonuçları. Doğru fonksiyon ilk {{num:param.top_k}} sonuçta değilse karşılıklı sıra sıfırdır; eşit skorlarda kötümser kural uygulanmıştır. nDCG@10 saklanan sorgu başına sıralardan türetilmiştir. Kaynak: {{num:file.final_table_csv}}, {{num:file.20261128_223226_hybrid_test_full_rrf_c-2_json}}.

![Şekil 1. Test bölümü, tam havuz: yöntemlere göre MRR@10, Recall@1, Recall@5 ve Recall@10 (Tablo 4'teki değerler).](docs/report_pack/figures/sekil_01_test_yontemler.png)

| Karşılaştırma (A − B) | ΔMRR@10 | {{num:stat.confidence}} GA | A isabet, B kaçırdı | A kaçırdı, B isabet | McNemar p |
|---|---|---|---|---|---|
| MiniLM − BM25 (c) | {{num:cmp.test.minilm_vs_bm25c.dmrr10}} | {{num:cmp.test.minilm_vs_bm25c.ci}} | {{num:cmp.test.minilm_vs_bm25c.mcnemar_b}} | {{num:cmp.test.minilm_vs_bm25c.mcnemar_c}} | {{num:cmp.test.minilm_vs_bm25c.p}} |
| UniXcoder − BM25 (c) | {{num:cmp.test.unixcoder_vs_bm25c.dmrr10}} | {{num:cmp.test.unixcoder_vs_bm25c.ci}} | {{num:cmp.test.unixcoder_vs_bm25c.mcnemar_b}} | {{num:cmp.test.unixcoder_vs_bm25c.mcnemar_c}} | {{num:cmp.test.unixcoder_vs_bm25c.p}} |
| UniXcoder − MiniLM | {{num:cmp.test.unixcoder_vs_minilm.dmrr10}} | {{num:cmp.test.unixcoder_vs_minilm.ci}} | {{num:cmp.test.unixcoder_vs_minilm.mcnemar_b}} | {{num:cmp.test.unixcoder_vs_minilm.mcnemar_c}} | {{num:cmp.test.unixcoder_vs_minilm.p}} |
| Hibrit − BM25 (c) | {{num:cmp.test.hybrid_vs_bm25c.dmrr10}} | {{num:cmp.test.hybrid_vs_bm25c.ci}} | {{num:cmp.test.hybrid_vs_bm25c.mcnemar_b}} | {{num:cmp.test.hybrid_vs_bm25c.mcnemar_c}} | {{num:cmp.test.hybrid_vs_bm25c.p}} |
| Hibrit − MiniLM | {{num:cmp.test.hybrid_vs_minilm.dmrr10}} | {{num:cmp.test.hybrid_vs_minilm.ci}} | {{num:cmp.test.hybrid_vs_minilm.mcnemar_b}} | {{num:cmp.test.hybrid_vs_minilm.mcnemar_c}} | {{num:cmp.test.hybrid_vs_minilm.p}} |

Tablo 5. Test bölümü, tam havuz: eşleştirilmiş karşılaştırmalar (A − B). GA: yüzdelik eşleştirilmiş bootstrap ({{num:stat.n_resamples}} yeniden örnekleme, tohum {{num:stat.seed}}); McNemar: Recall@10 isabetlerinin uyumsuz çiftleri üzerinde kesin test. Kaynak: {{num:file.20261117_160327_final_test_summary_json}}, {{num:file.20261128_223226_hybrid_test_summary_json}}.

**AR2 — Koda duyarlı sözcükleme**

<!-- [P2.8.3] -->
Testte BM25'in MRR@10 değeri, temel yapılandırma olan BM25 (a) ile {{num:test.full.bm25_a.mrr10}} iken koda duyarlı sözcükleme ve ayarlanmış parametrelerle BM25 (c) ile {{num:test.full.bm25_c.mrr10}} olmuştur (Tablo 4). Bu iki yapılandırma testte eşleştirilmiş olarak karşılaştırılmamıştır; adımların katkısı valid ablasyonunda ölçülmüştür (Bölüm 2.5, Tablo 3). Kazancın en büyük bölümü tanımlayıcıların bölünmesinden ((b) − (a): ΔMRR@10 = {{num:cmp.valid.tok_b_vs_a.dmrr10}}), daha küçük bir bölümü anahtar ve durak sözcüklerin atılmasından ((c) − (b): {{num:cmp.valid.tok_c_vs_b.dmrr10}}) gelmiştir. Docstring'deki sözcükler genellikle ayrı İngilizce sözcüklerdir, kod ise aynı sözcükleri tanımlayıcılarda birleştirir. Bölme işlemi bu sözcükleri eşleşebilir kılmaktadır. En kısa kod diliminde BM25 (a) ile BM25 (c) arasındaki farkın en büyük olması ({{num:test.bucket.code_lines.0.bm25_a.mrr10}} ve {{num:test.bucket.code_lines.0.bm25_c.mrr10}}; Şekil 3) bu yorumla tutarlıdır. Bunun olası bir açıklaması, kısa fonksiyonların büyük ölçüde ad ve imzadan, yani tanımlayıcılardan oluşması ve bölmenin en çok bu durumda yararlı olmasıdır; bu bir yorumdur ve ayrıca test edilmemiştir.

**AR3 — Havuz büyüklüğü, uzunluk ve kesilme**

<!-- [P2.8.4] -->
Şekil 2'de görüldüğü gibi havuz büyüdükçe bütün yöntemlerin MRR@10 değeri düşmüştür. Havuz {{num:data.pool.1k}}, {{num:data.pool.5k}} ve {{num:test.n_queries}} fonksiyonken BM25 (c) için değerler {{num:test.1k.bm25_c.mrr10}}, {{num:test.5k.bm25_c.mrr10}} ve {{num:test.full.bm25_c.mrr10}}, MiniLM için {{num:test.1k.minilm.mrr10}}, {{num:test.5k.minilm.mrr10}} ve {{num:test.full.minilm.mrr10}}, UniXcoder için {{num:test.1k.unixcoder.mrr10}}, {{num:test.5k.unixcoder.mrr10}} ve {{num:test.full.unixcoder.mrr10}} olmuştur. Yöntemlerin sırası her havuzda aynıdır. Küçük havuzlar için eşleştirilmiş test yapılmamış, karşılaştırmalar yalnız tam havuzda test edilmiştir. Mutlak değerler havuz büyüklüğüne bağlı olduğundan farklı havuz büyüklüklerinde elde edilen sonuçlar birbirleriyle ya da başka çalışmalarla doğrudan karşılaştırılamaz.

![Şekil 2. Test bölümü: iç içe havuzlarda havuz büyüklüğüne göre MRR@10 (yatay eksen logaritmik).](docs/report_pack/figures/sekil_02_havuz_buyuklugu.png)

<!-- [P2.8.5] -->
Sorgu ve kod uzunluğuna göre dilimler Şekil 3'te verilmiştir; bu analiz betimseldir ve GA içermemektedir. Sorgu uzadıkça BM25 (c) ({{num:test.bucket.query_words.0.bm25_c.mrr10}} → {{num:test.bucket.query_words.3.bm25_c.mrr10}}) ve UniXcoder ({{num:test.bucket.query_words.0.unixcoder.mrr10}} → {{num:test.bucket.query_words.3.unixcoder.mrr10}}) belirgin biçimde iyileşmiş, MiniLM'deki değişim ({{num:test.bucket.query_words.0.minilm.mrr10}} → {{num:test.bucket.query_words.3.minilm.mrr10}}) daha küçük kalmıştır. Kod uzadıkça UniXcoder en kısa dilimden ({{num:test.bucket.code_lines.0.range}} satır, {{num:test.bucket.code_lines.0.unixcoder.mrr10}}) en uzun dilime ({{num:test.bucket.code_lines.3.range}} satır, {{num:test.bucket.code_lines.3.unixcoder.mrr10}}) belirgin biçimde gerilemiş, MiniLM'in değeri ({{num:test.bucket.code_lines.0.minilm.mrr10}} → {{num:test.bucket.code_lines.3.minilm.mrr10}}) daha az değişmiştir.

![Şekil 3. Test bölümü, tam havuz: sorgu uzunluğu (sözcük) ve kod uzunluğu (boş olmayan satır) çeyrek dilimlerine göre MRR@10. Betimsel analizdir; GA hesaplanmamıştır.](docs/report_pack/figures/sekil_03_uzunluk_dilimleri.png)

<!-- [P2.8.6] -->
Kesilmenin etkisi Tablo 6'da verilmiştir. {{num:param.max_len}} token sınırını aşan test belgelerinin payı MiniLM sözcükleyicisinde {{num:test.trunc.minilm.cut.share}}, UniXcoder sözcükleyicisinde {{num:test.trunc.unixcoder.cut.share}} olmuştur. UniXcoder'ın MRR@10 değeri kesilmeyen belgelerde {{num:test.trunc.unixcoder.kept.dense.mrr10}}, kesilen belgelerde {{num:test.trunc.unixcoder.cut.dense.mrr10}} olmuştur; MiniLM'de fark daha küçüktür ({{num:test.trunc.minilm.kept.dense.mrr10}} ve {{num:test.trunc.minilm.cut.dense.mrr10}}). Hiç kesilmeyen BM25 (c) aynı iki grupta hemen hemen aynı başarıyı göstermiştir ({{num:test.trunc.unixcoder.kept.bm25c.mrr10}} ve {{num:test.trunc.unixcoder.cut.bm25c.mrr10}}). Dolayısıyla kesilen grubun sorguları genel olarak daha zor görünmemektedir. Ancak kesilen belgeler aynı zamanda daha uzun fonksiyonlardır; uzunluk ile kesilmenin etkisi bu düzende ayrıştırılamaz ve bulgu nedensel bir sonuç olarak okunmamalıdır.

| Model (sözcükleyici) | Belge kesildi mi | Sorgu sayısı | Havuzdaki pay | Yoğun model MRR@10 | Yoğun model Recall@10 | BM25 (c) MRR@10 | BM25 (c) Recall@10 |
|---|---|---|---|---|---|---|---|
| MiniLM | hayır | {{num:test.trunc.minilm.kept.n}} | {{num:test.trunc.minilm.kept.share}} | {{num:test.trunc.minilm.kept.dense.mrr10}} | {{num:test.trunc.minilm.kept.dense.r10}} | {{num:test.trunc.minilm.kept.bm25c.mrr10}} | {{num:test.trunc.minilm.kept.bm25c.r10}} |
| MiniLM | evet | {{num:test.trunc.minilm.cut.n}} | {{num:test.trunc.minilm.cut.share}} | {{num:test.trunc.minilm.cut.dense.mrr10}} | {{num:test.trunc.minilm.cut.dense.r10}} | {{num:test.trunc.minilm.cut.bm25c.mrr10}} | {{num:test.trunc.minilm.cut.bm25c.r10}} |
| UniXcoder | hayır | {{num:test.trunc.unixcoder.kept.n}} | {{num:test.trunc.unixcoder.kept.share}} | {{num:test.trunc.unixcoder.kept.dense.mrr10}} | {{num:test.trunc.unixcoder.kept.dense.r10}} | {{num:test.trunc.unixcoder.kept.bm25c.mrr10}} | {{num:test.trunc.unixcoder.kept.bm25c.r10}} |
| UniXcoder | evet | {{num:test.trunc.unixcoder.cut.n}} | {{num:test.trunc.unixcoder.cut.share}} | {{num:test.trunc.unixcoder.cut.dense.mrr10}} | {{num:test.trunc.unixcoder.cut.dense.r10}} | {{num:test.trunc.unixcoder.cut.bm25c.mrr10}} | {{num:test.trunc.unixcoder.cut.bm25c.r10}} |

Tablo 6. Test bölümü, tam havuz: {{num:param.max_len}} token sınırında kesilen ve kesilmeyen belgelerde başarı (kesilme: özel token'lar dahil belge uzunluğu sınırı aşıyor). BM25 (c) hiç kesilmez ve aynı gruplarda karşılaştırma için verilmiştir. Betimsel analizdir. Kaynak: {{num:file.20261117_160327_final_test_summary_json}} (kesilme tablosu).

**AR4 — Hibrit erişim**

<!-- [P2.8.7] -->
Hibrit, test bölümünde en yüksek MRR@10 değerine ulaşmıştır ({{num:test.full.hybrid.mrr10}}; Tablo 4). Hibrit − BM25 (c) farkı ΔMRR@10 = {{num:cmp.test.hybrid_vs_bm25c.dmrr10}} (GA {{num:cmp.test.hybrid_vs_bm25c.ci}}, p {{num:cmp.test.hybrid_vs_bm25c.p}}), hibrit − MiniLM farkı ΔMRR@10 = {{num:cmp.test.hybrid_vs_minilm.dmrr10}} (GA {{num:cmp.test.hybrid_vs_minilm.ci}}, p = {{num:cmp.test.hybrid_vs_minilm.p}}) olmuştur (Tablo 5). Kazanç Recall@5 ({{num:test.full.hybrid.r5}} ve MiniLM'de {{num:test.full.minilm.r5}}) ile Recall@10 ({{num:test.full.hybrid.r10}} ve {{num:test.full.minilm.r10}}) değerlerinde görülmekte, Recall@1 değerinde görülmemektedir ({{num:test.full.hybrid.r1}} ve {{num:test.full.minilm.r1}}; bu fark test edilmemiştir). Hibrit ile UniXcoder karşılaştırması önceden tanımlanmadığı için yapılmamıştır. BM25 (c) ve MiniLM'in kısmen farklı sorgularda başarısız olması (Tablo 5'teki uyumsuz çiftler) füzyonun kazanç sağlayabildiğine işaret etmektedir; ancak bu kazanç Recall@5 ve Recall@10 değerlerinde görülmekte, birinci sırada görülmemektedir (Recall@1: hibrit {{num:test.full.hybrid.r1}}, MiniLM {{num:test.full.minilm.r1}}).

**AR5 — Gerçek kullanıcı sorguları**

<!-- [P2.8.8] -->
Gerçek sorgulardaki sonuçlar Tablo 7'de verilmiştir. nDCG@10 değeri BM25 (c) için {{num:real.bm25_c.ndcg10}}, MiniLM için {{num:real.minilm.ndcg10}}, UniXcoder için {{num:real.unixcoder.ndcg10}}, hibrit için {{num:real.hybrid.ndcg10}} olmuştur. MiniLM (ΔnDCG@10 = {{num:cmp.real.minilm_vs_bm25c.ndcg10}}, GA {{num:cmp.real.minilm_vs_bm25c.ndcg10_ci}}) ve hibrit ({{num:cmp.real.hybrid_vs_bm25c.ndcg10}}, GA {{num:cmp.real.hybrid_vs_bm25c.ndcg10_ci}}) BM25 (c)'nin üzerindedir. UniXcoder ile BM25 (c) arasında fark saptanmamıştır ({{num:cmp.real.unixcoder_vs_bm25c.ndcg10}}, GA {{num:cmp.real.unixcoder_vs_bm25c.ndcg10_ci}}). UniXcoder, docstring sorgularının aksine MiniLM'in açıkça gerisinde kalmıştır ({{num:cmp.real.unixcoder_vs_minilm.ndcg10}}, GA {{num:cmp.real.unixcoder_vs_minilm.ndcg10_ci}}). Hibrit − MiniLM farkı nDCG@10'da anlamlı değildir ({{num:cmp.real.hybrid_vs_minilm.ndcg10}}, GA {{num:cmp.real.hybrid_vs_minilm.ndcg10_ci}}); Recall@10'da GA sıfırı yalnız sınırda dışarıda bırakmaktadır ({{num:cmp.real.hybrid_vs_minilm.r10}}, GA {{num:cmp.real.hybrid_vs_minilm.r10_ci}}), dolayısıyla bu fark zayıf bir bulgu olarak kabul edilmiştir.

<!-- [P2.8.9] -->
Yalnız etiketli sonuçlarla hesaplanan nDCG@10 aynı yöntem sırasını vermektedir. Ancak ilk {{num:param.top_k}} sonuçtaki ortalama etiketli sonuç sayısı yöntemden yönteme değişmektedir (UniXcoder {{num:real.unixcoder.judged_in_top10}}, hibrit {{num:real.hybrid.judged_in_top10}}); bu nedenle etiketlenmemiş sonuçların ilgisiz sayılması yöntemleri eşit etkilememektedir. Gerçek sorgular docstring sorgularından kısadır (ortanca {{num:real.qlen_median}} ve {{num:real.docstring_qlen_median}} sözcük). UniXcoder'ın gerilemesi için iki açıklama olasıdır: MiniLM'in kısa soru ve arama çiftleriyle ince ayar görmüş olması ve UniXcoder'ın test bölümünde uzun sorgulardan daha çok yararlanmış olması (Şekil 3). Bu açıklamalar test edilmemiştir. Sonuçlar {{num:real.n_evaluated}} sorguya dayandığından eğilim olarak okunmalıdır. İlgili fonksiyonlardan {{num:real.relevant_train}}/{{num:real.relevant_total}} tanesi train bölümündendir; bu nedenle sızıntı bu deneyde de dışlanamaz (Bölüm 2.9).

| Yöntem | nDCG@10 | Recall@10 | nDCG@10 (yalnız etiketli) | İlk {{num:param.top_k}} sonuçta etiketli sonuç (ort.) |
|---|---|---|---|---|
| BM25 (c) | {{num:real.bm25_c.ndcg10}} | {{num:real.bm25_c.r10}} | {{num:real.bm25_c.ndcg10_judged}} | {{num:real.bm25_c.judged_in_top10}} |
| MiniLM | {{num:real.minilm.ndcg10}} | {{num:real.minilm.r10}} | {{num:real.minilm.ndcg10_judged}} | {{num:real.minilm.judged_in_top10}} |
| UniXcoder | {{num:real.unixcoder.ndcg10}} | {{num:real.unixcoder.r10}} | {{num:real.unixcoder.ndcg10_judged}} | {{num:real.unixcoder.judged_in_top10}} |
| Hibrit (RRF) | {{num:real.hybrid.ndcg10}} | {{num:real.hybrid.r10}} | {{num:real.hybrid.ndcg10_judged}} | {{num:real.hybrid.judged_in_top10}} |

Tablo 7. CodeSearchNet gerçek sorguları: {{num:real.n_evaluated}} sorgu (Recall@10 için {{num:real.n_recall}}), havuz {{num:real.pool}} fonksiyon. nDCG@10'da etiketlenmemiş fonksiyonlar ilgisiz sayılmıştır; Recall@10'da ilgili = ortalama not en az {{num:real.recall_min_grade}}. Kaynak: {{num:file.20261128_223614_real_queries_test_json}}.

**AR6 — Türkçe sorgular ve çeviri-sonra-arama**

<!-- [P2.8.10] -->
{{num:tr.n_queries}} sorguluk örneklemdeki sonuçlar Tablo 8'de, karşılaştırmalar Tablo 9'da verilmiştir. Sorgular Türkçe yazıldığında bütün yöntemlerin başarısı düşmüştür. TR − EN ΔMRR@10 değeri BM25 (c) için {{num:cmp.tr.bm25c.tr_vs_en.mrr10}} (GA {{num:cmp.tr.bm25c.tr_vs_en.mrr10_ci}}), MiniLM için {{num:cmp.tr.minilm.tr_vs_en.mrr10}} (GA {{num:cmp.tr.minilm.tr_vs_en.mrr10_ci}}), UniXcoder için {{num:cmp.tr.unixcoder.tr_vs_en.mrr10}} (GA {{num:cmp.tr.unixcoder.tr_vs_en.mrr10_ci}}), çok dilli MiniLM için {{num:cmp.tr.multilingual.tr_vs_en.mrr10}} (GA {{num:cmp.tr.multilingual.tr_vs_en.mrr10_ci}}) olmuştur. Çok dilli model en küçük düşüşü göstermiştir, ancak İngilizce sorgularda bile yalnız {{num:tr.multilingual_minilm.en.mrr10}} değerine ulaşmıştır. Türkçe sorgulardaki değeri, İngilizce MiniLM'in değerinin belirgin biçimde altındadır ({{num:cmp.tr.multilingual_tr_vs_minilm_en.mrr10}}, GA {{num:cmp.tr.multilingual_tr_vs_minilm_en.mrr10_ci}}). BM25 (c)'nin Türkçe sorgulardaki başarısı büyük ölçüde kod karışık sorgularda korunan İngilizce terimlere dayanmaktadır: Türkçe sorguyla doğru fonksiyonun ilk {{num:param.top_k}} sonuca girdiği sorgulardan {{num:tr.bm25.tr_hits10_shared}}/{{num:tr.bm25.tr_hits10}} tanesinde Türkçe sorgu, İngilizce sorguyla en az bir terim paylaşmaktadır. {{num:tr.bm25.zero_term_queries}} Türkçe sorguda ise sözlükte hiçbir terim bulunmamaktadır.

<!-- [P2.8.11] -->
Çeviri-sonra-arama bütün yöntemlerde Türkçe aramaya göre anlamlı kazanç sağlamıştır (p değerleri Recall@10 isabetleri üzerindeki McNemar testine aittir). TR→EN − TR ΔMRR@10 değeri BM25 (c) için {{num:cmp.tts.bm25c.tr2en_vs_tr.mrr10}} (GA {{num:cmp.tts.bm25c.tr2en_vs_tr.mrr10_ci}}, p = {{num:cmp.tts.bm25c.tr2en_vs_tr.p}}), MiniLM için {{num:cmp.tts.minilm.tr2en_vs_tr.mrr10}} (GA {{num:cmp.tts.minilm.tr2en_vs_tr.mrr10_ci}}, p = {{num:cmp.tts.minilm.tr2en_vs_tr.p}}), UniXcoder için {{num:cmp.tts.unixcoder.tr2en_vs_tr.mrr10}} (GA {{num:cmp.tts.unixcoder.tr2en_vs_tr.mrr10_ci}}, p = {{num:cmp.tts.unixcoder.tr2en_vs_tr.p}}), hibrit için {{num:cmp.tts.hybrid.tr2en_vs_tr.mrr10}} (GA {{num:cmp.tts.hybrid.tr2en_vs_tr.mrr10_ci}}, p = {{num:cmp.tts.hybrid.tr2en_vs_tr.p}}) olmuştur. En iyi TR→EN yöntemi olan MiniLM, Türkçe sorgularda çok dilli modelin üzerindedir ({{num:cmp.tts.best_tr2en_vs_multilingual_tr.mrr10}}, GA {{num:cmp.tts.best_tr2en_vs_multilingual_tr.mrr10_ci}}, p = {{num:cmp.tts.best_tr2en_vs_multilingual_tr.p}}). MRR@10'da açığın kapanan oranı BM25 (c) için {{num:tts.gap_closed.bm25_c.mrr10}}, MiniLM için {{num:tts.gap_closed.minilm.mrr10}}, UniXcoder için {{num:tts.gap_closed.unixcoder.mrr10}}, hibrit için {{num:tts.gap_closed.hybrid.mrr10}} olmuştur.

<!-- [P2.8.12] -->
Çeviri İngilizce düzeye ulaşmamıştır. Dört yöntemin hepsinde TR→EN − EN ΔMRR@10 değerinin GA'sı sıfırın altındadır (Tablo 9). Recall@10'da ise durum yönteme göre değişmektedir: BM25 (c) ({{num:cmp.tts.bm25c.tr2en_vs_en.r10}}, GA {{num:cmp.tts.bm25c.tr2en_vs_en.r10_ci}}, p = {{num:cmp.tts.bm25c.tr2en_vs_en.p}}) ve UniXcoder ({{num:cmp.tts.unixcoder.tr2en_vs_en.r10}}, GA {{num:cmp.tts.unixcoder.tr2en_vs_en.r10_ci}}, p = {{num:cmp.tts.unixcoder.tr2en_vs_en.p}}) için açık anlamlıdır. MiniLM ({{num:cmp.tts.minilm.tr2en_vs_en.r10}}, GA {{num:cmp.tts.minilm.tr2en_vs_en.r10_ci}}, p = {{num:cmp.tts.minilm.tr2en_vs_en.p}}) ve hibrit ({{num:cmp.tts.hybrid.tr2en_vs_en.r10}}, GA {{num:cmp.tts.hybrid.tr2en_vs_en.r10_ci}}, p = {{num:cmp.tts.hybrid.tr2en_vs_en.p}}) için ise GA'nın üst sınırı sıfıra dayanmakta ve McNemar testi anlamlı çıkmamaktadır. Bu iki yöntemde İngilizceye göre geride kalma yalnız MRR@10 için gösterilebilmiştir. TR→EN değerleri iyimser bir üst sınırdır: Türkçe sorgular İngilizce docstring'lerden çevrilerek üretildiği için geri çeviri (round-trip) özgün ifadeye yakın düşmektedir. İngilizce sorguyla ortalama Jaccard benzerliği çevirilerde {{num:tts.jaccard.tr2en.mean}}, Türkçe sorgularda {{num:tts.jaccard.tr.mean}} olmuş; {{num:tts.jaccard.tr2en.n_equal_1}} çeviri İngilizce sözcük kümesini birebir yeniden üretmiştir. Gerçek Türkçe kullanıcı sorgularında kazancın daha düşük olması beklenir. Öte yandan {{num:tts.terms.queries_lost_or_altered}} sorguda korunan İngilizce terimlerden en az biri çeviride kaybolmuş ya da bozulmuştur (ör. "authorization" → "autolysis"). Bu örneklemde hibrit MiniLM'in gerisindedir (EN: {{num:tts.hybrid.en.mrr10}} ve {{num:tts.minilm.en.mrr10}}; test edilmemiştir); BM25'in güçlü olduğu kod biçimli sorguların örneklemden dışlanmış olması olası bir nedendir. n = {{num:tr.n_queries}} olduğundan bütün bu bulgular eğilim olarak okunmalıdır.

| Yöntem | EN MRR@10 | TR MRR@10 | TR→EN MRR@10 | EN Recall@10 | TR Recall@10 | TR→EN Recall@10 |
|---|---|---|---|---|---|---|
| BM25 (c) | {{num:tts.bm25_c.en.mrr10}} | {{num:tts.bm25_c.tr.mrr10}} | {{num:tts.bm25_c.tr2en.mrr10}} | {{num:tts.bm25_c.en.r10}} | {{num:tts.bm25_c.tr.r10}} | {{num:tts.bm25_c.tr2en.r10}} |
| MiniLM | {{num:tts.minilm.en.mrr10}} | {{num:tts.minilm.tr.mrr10}} | {{num:tts.minilm.tr2en.mrr10}} | {{num:tts.minilm.en.r10}} | {{num:tts.minilm.tr.r10}} | {{num:tts.minilm.tr2en.r10}} |
| UniXcoder | {{num:tts.unixcoder.en.mrr10}} | {{num:tts.unixcoder.tr.mrr10}} | {{num:tts.unixcoder.tr2en.mrr10}} | {{num:tts.unixcoder.en.r10}} | {{num:tts.unixcoder.tr.r10}} | {{num:tts.unixcoder.tr2en.r10}} |
| Hibrit (RRF) | {{num:tts.hybrid.en.mrr10}} | {{num:tts.hybrid.tr.mrr10}} | {{num:tts.hybrid.tr2en.mrr10}} | {{num:tts.hybrid.en.r10}} | {{num:tts.hybrid.tr.r10}} | {{num:tts.hybrid.tr2en.r10}} |
| Çok dilli MiniLM | {{num:tr.multilingual_minilm.en.mrr10}} | {{num:tts.multilingual_minilm.tr.mrr10}} | – | {{num:tr.multilingual_minilm.en.r10}} | {{num:tts.multilingual_minilm.tr.r10}} | – |

Tablo 8. Türkçe sorgu örneklemi ({{num:tr.n_queries}} test sorgusu, tam test havuzu): özgün İngilizce (EN), kod karışık Türkçe (TR; yapay zekâ taslağı, insan son düzeltmesi) ve yerel makine çevirisiyle İngilizceye çevrilmiş Türkçe (TR→EN). TR→EN değerleri iyimser bir üst sınırdır (geri çeviri). Çok dilli MiniLM'in EN değerleri Faz 8'den alınmıştır. Kaynak: {{num:file.20261213_130130_translate_then_search_summary_json}}, {{num:file.20261209_214521_turkish_test_summary_json}}.

| Yöntem | TR − EN ΔMRR@10 [GA] | TR→EN − TR ΔMRR@10 [GA] (McNemar p) | TR→EN − EN ΔMRR@10 [GA] | TR→EN − EN ΔRecall@10 [GA] (McNemar p) | Kapanan açık (MRR@10) |
|---|---|---|---|---|---|
| BM25 (c) | {{num:cmp.tr.bm25c.tr_vs_en.mrr10}} {{num:cmp.tr.bm25c.tr_vs_en.mrr10_ci}} | {{num:cmp.tts.bm25c.tr2en_vs_tr.mrr10}} {{num:cmp.tts.bm25c.tr2en_vs_tr.mrr10_ci}} ({{num:cmp.tts.bm25c.tr2en_vs_tr.p}}) | {{num:cmp.tts.bm25c.tr2en_vs_en.mrr10}} {{num:cmp.tts.bm25c.tr2en_vs_en.mrr10_ci}} | {{num:cmp.tts.bm25c.tr2en_vs_en.r10}} {{num:cmp.tts.bm25c.tr2en_vs_en.r10_ci}} ({{num:cmp.tts.bm25c.tr2en_vs_en.p}}) | {{num:tts.gap_closed.bm25_c.mrr10}} |
| MiniLM | {{num:cmp.tr.minilm.tr_vs_en.mrr10}} {{num:cmp.tr.minilm.tr_vs_en.mrr10_ci}} | {{num:cmp.tts.minilm.tr2en_vs_tr.mrr10}} {{num:cmp.tts.minilm.tr2en_vs_tr.mrr10_ci}} ({{num:cmp.tts.minilm.tr2en_vs_tr.p}}) | {{num:cmp.tts.minilm.tr2en_vs_en.mrr10}} {{num:cmp.tts.minilm.tr2en_vs_en.mrr10_ci}} | {{num:cmp.tts.minilm.tr2en_vs_en.r10}} {{num:cmp.tts.minilm.tr2en_vs_en.r10_ci}} ({{num:cmp.tts.minilm.tr2en_vs_en.p}}) | {{num:tts.gap_closed.minilm.mrr10}} |
| UniXcoder | {{num:cmp.tr.unixcoder.tr_vs_en.mrr10}} {{num:cmp.tr.unixcoder.tr_vs_en.mrr10_ci}} | {{num:cmp.tts.unixcoder.tr2en_vs_tr.mrr10}} {{num:cmp.tts.unixcoder.tr2en_vs_tr.mrr10_ci}} ({{num:cmp.tts.unixcoder.tr2en_vs_tr.p}}) | {{num:cmp.tts.unixcoder.tr2en_vs_en.mrr10}} {{num:cmp.tts.unixcoder.tr2en_vs_en.mrr10_ci}} | {{num:cmp.tts.unixcoder.tr2en_vs_en.r10}} {{num:cmp.tts.unixcoder.tr2en_vs_en.r10_ci}} ({{num:cmp.tts.unixcoder.tr2en_vs_en.p}}) | {{num:tts.gap_closed.unixcoder.mrr10}} |
| Hibrit (RRF) | – | {{num:cmp.tts.hybrid.tr2en_vs_tr.mrr10}} {{num:cmp.tts.hybrid.tr2en_vs_tr.mrr10_ci}} ({{num:cmp.tts.hybrid.tr2en_vs_tr.p}}) | {{num:cmp.tts.hybrid.tr2en_vs_en.mrr10}} {{num:cmp.tts.hybrid.tr2en_vs_en.mrr10_ci}} | {{num:cmp.tts.hybrid.tr2en_vs_en.r10}} {{num:cmp.tts.hybrid.tr2en_vs_en.r10_ci}} ({{num:cmp.tts.hybrid.tr2en_vs_en.p}}) | {{num:tts.gap_closed.hybrid.mrr10}} |

Tablo 9. Türkçe sorgu örneklemi ({{num:tr.n_queries}} sorgu): eşleştirilmiş farklar ({{num:stat.confidence}} bootstrap GA; McNemar testi Recall@10 isabetleri üzerinde ve yalnız Faz 12 karşılaştırmalarında). Hibritin TR değeri Faz 12'de hesaplanmıştır; TR − EN karşılaştırması önceden tanımlanmadığı için yapılmamıştır. Kapanan açık = (TR→EN − TR)/(EN − TR). Kaynak: {{num:file.20261209_214521_turkish_test_summary_json}}, {{num:file.20261213_130130_translate_then_search_summary_json}}.

**AR7 — Hata analizi**

<!-- [P2.8.13] -->
{{num:ea.subset_n}} başarısızlık örneğinin son kategorileri Tablo 10'da verilmiştir. BM25 (c)'nin başarısız, MiniLM'in başarılı olduğu grupta sözcük uyuşmazlığı baskındır ({{num:ea.dist.bm25_fail_minilm_ok.2}}/{{num:ea.subset_per_group}} örnek). MiniLM'in başarısız, BM25 (c)'nin başarılı olduğu grupta örnekler daha dağınıktır: belirsiz ya da kısa sorgu {{num:ea.dist.minilm_fail_bm25_ok.1}}, yanıltıcı fonksiyon adı {{num:ea.dist.minilm_fail_bm25_ok.6}}, diğer {{num:ea.dist.minilm_fail_bm25_ok.7}}, eşdeğer fonksiyon {{num:ea.dist.minilm_fail_bm25_ok.3}}, kesilen uzun fonksiyon {{num:ea.dist.minilm_fail_bm25_ok.5}} örnektir. İki yöntemin de başarısız olduğu grupta en sık kategori eşdeğer fonksiyonun döndürülmesidir ({{num:ea.dist.both_fail.3}}). Bu grubu belirsiz ya da kısa sorgu ({{num:ea.dist.both_fail.1}}) ve sözcük uyuşmazlığı ({{num:ea.dist.both_fail.2}}) izlemektedir. Üç grupta toplam {{num:ea.dist.all.3}}/{{num:ea.subset_n}} örnekte başarısız sayılan yöntem doğru fonksiyonla aynı işi yapan başka bir fonksiyonu daha üst sıraya koymuştur; bunlar tek doğru cevap varsayımından doğan değerlendirme hatalarıdır. Grup büyüklükleri testte farklı olduğundan "Tümü" sütunu bütün başarısızlıklar için bir oran tahmini değildir.

<!-- [P2.8.14] -->
"Prepare Safe creation" sorgusu (gnosis/gnosis-py) belirsiz ya da kısa sorgu olarak etiketlenmiştir: sorgu üç sözcükten oluşmakta ve "Safe" bir ürün adıdır; MiniLM'in ilk sonucu başka bir depodan, adında "safe" geçen bir fonksiyondur. "Turn a command-line argument into a list." sorgusunda (tnkteja/myhelp) MiniLM'in ilk sonucu aynı depodan, adı sorgudaki "command-line" ile eşleşen bir fonksiyondur; doğru fonksiyonun adı ise sorgu sözcüklerinin hiçbirini içermemektedir (yanıltıcı fonksiyon adı). "Collect data relevant for rendering ACMG classification form." sorgusunda (Clinical-Genomics/scout) iki yöntem de aynı depodan aynı fonksiyonu ilk sıraya koymuş ve örnek eşdeğer fonksiyon olarak etiketlenmiştir. Sorgular kişisel veri maskelemesinden geçirilmiş, kod gösterilmemiştir.

<!-- [P2.8.15] -->
Claude'un ön etiketi ile son etiketin aynı olduğu örnek sayısı {{num:ea.agree.count}}/{{num:ea.agree.n}} ({{num:ea.agree.rate}}) olmuştur. Bu sayı doğrulayıcılara göre {{num:ea.agree.yagmur.count}}/{{num:ea.agree.yagmur.n}} ve {{num:ea.agree.toprak.count}}/{{num:ea.agree.toprak.n}}, gruplara göre {{num:ea.agree.bm25_fail_minilm_ok.count}}/{{num:ea.agree.bm25_fail_minilm_ok.n}}, {{num:ea.agree.minilm_fail_bm25_ok.count}}/{{num:ea.agree.minilm_fail_bm25_ok.n}} ve {{num:ea.agree.both_fail.count}}/{{num:ea.agree.both_fail.n}} olarak gerçekleşmiştir. Cohen kappa katsayısı κ = {{num:ea.kappa}} olarak hesaplanmıştır. Bu değer bağımsız iki etiketçi arasındaki uyum değildir; doğrulayıcılar ön etiketi önceden gördüğü için çapalama yanlılığıyla şişmiş bir üst sınır olarak okunmalıdır. Örneklem grup başına {{num:ea.subset_per_group}} örnek olduğundan dağılım bir eğilimi göstermektedir. [§7 EKİP ONAYI BEKLİYOR: hata kategorilerinin ekip tarafından onaylanmış yorumu buraya eklenecek.]

| Kategori | BM25 başarısız, MiniLM başarılı | MiniLM başarısız, BM25 başarılı | İkisi de başarısız | Tümü |
|---|---|---|---|---|
| Belirsiz ya da kısa sorgu | {{num:ea.dist.bm25_fail_minilm_ok.1}} ({{num:ea.dist.bm25_fail_minilm_ok.1.share}}) | {{num:ea.dist.minilm_fail_bm25_ok.1}} ({{num:ea.dist.minilm_fail_bm25_ok.1.share}}) | {{num:ea.dist.both_fail.1}} ({{num:ea.dist.both_fail.1.share}}) | {{num:ea.dist.all.1}} ({{num:ea.dist.all.1.share}}) |
| Sözcük uyuşmazlığı | {{num:ea.dist.bm25_fail_minilm_ok.2}} ({{num:ea.dist.bm25_fail_minilm_ok.2.share}}) | {{num:ea.dist.minilm_fail_bm25_ok.2}} ({{num:ea.dist.minilm_fail_bm25_ok.2.share}}) | {{num:ea.dist.both_fail.2}} ({{num:ea.dist.both_fail.2.share}}) | {{num:ea.dist.all.2}} ({{num:ea.dist.all.2.share}}) |
| Eşdeğer fonksiyon döndürüldü | {{num:ea.dist.bm25_fail_minilm_ok.3}} ({{num:ea.dist.bm25_fail_minilm_ok.3.share}}) | {{num:ea.dist.minilm_fail_bm25_ok.3}} ({{num:ea.dist.minilm_fail_bm25_ok.3.share}}) | {{num:ea.dist.both_fail.3}} ({{num:ea.dist.both_fail.3.share}}) | {{num:ea.dist.all.3}} ({{num:ea.dist.all.3.share}}) |
| Docstring kodu tarif etmiyor | {{num:ea.dist.bm25_fail_minilm_ok.4}} ({{num:ea.dist.bm25_fail_minilm_ok.4.share}}) | {{num:ea.dist.minilm_fail_bm25_ok.4}} ({{num:ea.dist.minilm_fail_bm25_ok.4.share}}) | {{num:ea.dist.both_fail.4}} ({{num:ea.dist.both_fail.4.share}}) | {{num:ea.dist.all.4}} ({{num:ea.dist.all.4.share}}) |
| Kesilen uzun fonksiyon | {{num:ea.dist.bm25_fail_minilm_ok.5}} ({{num:ea.dist.bm25_fail_minilm_ok.5.share}}) | {{num:ea.dist.minilm_fail_bm25_ok.5}} ({{num:ea.dist.minilm_fail_bm25_ok.5.share}}) | {{num:ea.dist.both_fail.5}} ({{num:ea.dist.both_fail.5.share}}) | {{num:ea.dist.all.5}} ({{num:ea.dist.all.5.share}}) |
| Yanıltıcı fonksiyon adı | {{num:ea.dist.bm25_fail_minilm_ok.6}} ({{num:ea.dist.bm25_fail_minilm_ok.6.share}}) | {{num:ea.dist.minilm_fail_bm25_ok.6}} ({{num:ea.dist.minilm_fail_bm25_ok.6.share}}) | {{num:ea.dist.both_fail.6}} ({{num:ea.dist.both_fail.6.share}}) | {{num:ea.dist.all.6}} ({{num:ea.dist.all.6.share}}) |
| Diğer | {{num:ea.dist.bm25_fail_minilm_ok.7}} ({{num:ea.dist.bm25_fail_minilm_ok.7.share}}) | {{num:ea.dist.minilm_fail_bm25_ok.7}} ({{num:ea.dist.minilm_fail_bm25_ok.7.share}}) | {{num:ea.dist.both_fail.7}} ({{num:ea.dist.both_fail.7.share}}) | {{num:ea.dist.all.7}} ({{num:ea.dist.all.7.share}}) |

Tablo 10. Hata analizi: {{num:ea.subset_n}} başarısızlık örneğinin (grup başına {{num:ea.subset_per_group}}) son kategori dağılımı; etiketler yapay zekâ ön etiketli, insan doğrulamalıdır. Başarısızlık: doğru fonksiyon ilk {{num:param.top_k}} sonuçta değil. "Tümü" sütunu üç grubu eşit ağırlıklandırır ve bütün başarısızlıklar için oran tahmini değildir. Kaynak: {{num:file.20261210_141203_error_analysis_distribution_csv}}, {{num:file.error_labels_final_csv}}.

## 2.9 Tartışma ve Sınırlılıklar

<!-- [P2.9.1] -->
**Bulguların birlikte değerlendirilmesi.** Docstring sorgularında, eğitim yapılmadan kullanılan hazır gömmeler ayarlanmış BM25'in anlamlı biçimde üzerinde kalmış (AR1), BM25'teki iyileşmenin büyük bölümü tanımlayıcıların bölünmesinden gelmiştir (AR2). İki yöntem ailesi kısmen farklı sorgularda başarısız olmuş ve füzyon hem docstring hem gerçek sorgularda en yüksek değerleri vermiştir (AR4, AR5); ancak gerçek sorgularda hibrit − MiniLM nDCG@10 farkı anlamlı değildir ({{num:cmp.real.hybrid_vs_minilm.ndcg10}}, GA {{num:cmp.real.hybrid_vs_minilm.ndcg10_ci}}). Genel amaçlı ve koda özel yoğun model docstring sorgularında pratikte eşdeğer kalmış, gerçek sorgularda ayrışmıştır (AR1, AR5). Türkçe sorgulardaki belirgin düşüşün önemli bir bölümü yerel makine çevirisiyle geri kazanılmış, ancak bu kazanç iyimser bir üst sınır olarak kalmıştır (AR6).

<!-- [P2.9.2] -->
**Sızıntı.** MiniLM'in ince ayar verisi ve UniXcoder'ın ön eğitim verisi CodeSearchNet içermektedir (MiniLM için model kartı; UniXcoder için {{cite:guo2022}}, Ek B); hangi bölümlerin kullanıldığı belirtilmemiştir. BM25 ise yalnız değerlendirilen havuzdan istatistik çıkarır ve böyle bir maruziyet taşımaz. Bu nedenle BM25 değerleri sızıntıdan etkilenmez; yoğun modellerin ölçülen üstünlüğü ise bu ölçüt düzeninde geçerli olmakla birlikte şişmiş olabilir ve büyüklüğü yalnız bu düzen için yorumlanabilir. Buna karşılık yoğun modellerin daha önce görülmemiş kodda aynı düzeyde çalışacağı ya da MiniLM ile UniXcoder arasındaki farkların koda özel eğitimden kaynaklandığı sonucuna varılamaz. Gerçek sorgu deneyinde ilgili fonksiyonlardan {{num:real.relevant_train}}/{{num:real.relevant_total}} tanesinin train bölümünden gelmesi, sızıntının orada da dışlanamayacağını göstermektedir. Temiz bir sınama, eğitim verisinde CodeSearchNet bulunmadığı belgelenmiş bir model gerektirir.

<!-- [P2.9.3] -->
**Docstring ve gerçek sorgu.** Docstring sorguları gerçek sorgulardan uzundur (ortanca {{num:real.docstring_qlen_median}} ve {{num:real.qlen_median}} sözcük) ve çoğu zaman kodun tanımlayıcılarını tekrar eder. İki yoğun modelin sırasının gerçek sorgularda değişmesi, yöntemlerin yalnız docstring sorgularına göre sıralanmaması gerektiğine işaret etmektedir. Gerçek sorgu deneyinin de sınırları vardır. Etiketlerin eşleşme oranı {{num:real.match_rate}} ile sınırlı kalmıştır. Etiketlenmemiş sonuçlar ilgisiz sayıldığından değerler bir tür alt sınırdır ve bu varsayım yöntemleri eşit etkilememektedir. Birden fazla kez etiketlenen çiftlerde etiketçilerin notları {{num:real.judg.pairs_disagree}}/{{num:real.judg.pairs_multi}} çiftte farklıdır.

<!-- [P2.9.4] -->
**Tek doğru cevap varsayımı.** Hata analizindeki {{num:ea.dist.all.3}}/{{num:ea.subset_n}} örnekte başarısızlık, doğru fonksiyonla aynı işi yapan başka bir fonksiyonun daha üstte sıralanmasından kaynaklanmıştır. Birebir aynı kodlar filtrelenmiş olsa da neredeyse aynı fonksiyonlar havuzda kalmaktadır. Ana deneydeki ölçütler kullanıcıyı memnun edecek bu sonuçları da hata saydığından başarıyı düşük göstermektedir; bu etkinin yöntemler arasında eşit olduğu varsayılamaz.

<!-- [P2.9.5] -->
**Kesilme.** {{num:param.max_len}} token sınırında test belgelerinin yaklaşık yarısı kesilmektedir (Tablo 6). Bu sınır valid üzerinde seçilmiş, ancak uzun kodu parçalara bölme ya da uzun bağlamlı modeller denenmemiştir. UniXcoder'ın uzun kodda gerilemesi kesilmeyle tutarlı olsa da kod uzunluğundan ayrıştırılamamaktadır.

<!-- [P2.9.6] -->
**Küçük örneklemler.** Türkçe sorgu ({{num:tr.n_queries}}), gerçek sorgu ({{num:real.n_evaluated}}) ve hata analizi ({{num:ea.subset_n}}) deneyleri küçük örneklemlere dayanmaktadır. GA'lar geniştir ve çoklu karşılaştırma düzeltmesi yapılmamıştır; bu deneylerin sonuçları kesin oranlar olarak değil, eğilimler olarak sunulmuştur. Uzunluk dilimleri ve kesilme analizi betimseldir.

<!-- [P2.9.7] -->
**Yapay zekâ destekli adımlar.** Türkçe sorgular yapay zekâ taslağından insan tarafından düzeltilmiştir ve taslakla aynı kalan sorgu sayısı {{num:tr.postedit.identical}}/{{num:tr.n_queries}} olmuştur. Bu sorgular gerçek Türkçe kullanıcı sorgularından çok, docstring'in bir çevirisine yakın olabilir; ayrıca kod karışık oldukları için Türkçe sonuçlar saf Türkçe metnin bir sınaması değildir. Hata etiketleri yapay zekâ tarafından önceden atanmış ve her örnek yalnız bir kişi tarafından doğrulanmıştır. Ölçülen uyum ve kappa ({{num:ea.kappa}}) çapalama yanlılığı nedeniyle şişmiştir ve bağımsız etiketçiler arasındaki uyum yerine geçmez.

<!-- [P2.9.8] -->
**Çalışmanın göstermedikleri.** Çalışma ince ayarın, yaklaşık en yakın komşu aramasının, daha büyük havuzların ve Python dışındaki dillerin etkisini ölçmemiştir. Veride Latin alfabeli İngilizce dışı sorgular ve düzenli ifade yedeğiyle işlenmiş fonksiyonlar kalmıştır. Uzunluk ve kesilme bulguları nedensel değildir; TR→EN sonuçları gerçek Türkçe kullanıcılar için, hata kategorilerinin payları da başarısızlıkların bütünü için temsilî değildir.

# 3. PROJE YÖNETİMİ

## 3.1 Çalışma Takvimi

[Tablo öncesi açıklama.]

## 3.2 Risk Yönetimi

[Paragraf veya tablo.]

## 3.3 Araştırma Olanakları

[Paragraf veya tablo.]

# 4. ARAŞTIRMA ÖNERİSİNİN YAYGIN ETKİSİ

[Paragraf veya tablo.]

# 5. BELİRTMEK İSTEDİĞİNİZ DİĞER KONULAR

[Paragraf metni.]

## Görseller

[Görsel ve Small Note açıklaması.]

# 6. EKLER

[Paragraf metni.]

# KAYNAKLAR

{{ref:textbook}}

{{ref:cohen1960}}

{{ref:cormack2009}}

{{ref:efron1993}}

{{ref:guo2022}}

{{ref:husain2019}}

{{ref:jarvelin2002}}

{{ref:kamphuis2020}}

{{ref:lu2024}}

{{ref:mcnemar1947}}

{{ref:reimers2019}}

{{ref:reimers2020}}

{{ref:robertson2009}}

{{ref:smucker2007}}

{{ref:tiedemann2020}}

{{ref:wang2020}}

{{ref:wolf2020}}
