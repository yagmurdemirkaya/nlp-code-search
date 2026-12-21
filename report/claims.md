# İddia defteri — rapor (Faz 13c: bölüm 2; Faz 13d: Özet, giriş, eski 3–6; Faz 15: Sonuç Raporu biçimi)

Bölüm 2'deki her önemli iddia için bir satır vardır. Paragraf kimlikleri `report/rapor.md` içindeki `<!-- [P…] -->` yorumlarıdır; bu yorumlar derlenmiş belgede görünmez. "Kanıt" sütunu `report/numbers.yaml` kimliklerini (`id`), depo yollarını ya da commit'leri gösterir. Sayılar `python -m report.check_numbers` ile kaynaklarından yeniden türetilir. Sayı içermeyen yorum cümleleri de bir kanıta bağlanmıştır.

Kısaltmalar: DL = CLAUDE.md §10 Kararlar günlüğü (tarih); EA = `docs/error_analysis.md`; RQ = `docs/real_queries.md`; TTS = `docs/translate_then_search.md`; MN = `docs/model_notes.md`.

## 2 (giriş) ve 2.2 Problem tanımı ve kapsam

| Paragraf | İddia | Kanıt |
|---|---|---|
| P2.2.1 | Görev: İngilizce sorgu → aday havuzundan ilk 10 Python fonksiyonu | `param.top_k` (CLAUDE.md §1) |
| P2.2.1 | Sorgu docstring'den, tek doğru cevap kendi fonksiyonu; her fonksiyon hem aday hem sorgu | CLAUDE.md §3 kural 1, 4 |
| P2.2.1 | Havuz: valid 19.791, test 19.647 | `data.valid.final`, `data.test.final` |
| P2.2.1 | İlk 10 dışında karşılıklı sıra 0, sorgu ortalamada kalır | CLAUDE.md §3 kural 5; `src/evaluate.py` |
| P2.2.2 | Yalnız Python, fonksiyon düzeyi, İngilizce; Türkçe ek deney | CLAUDE.md §1; `report/outline.md` 2.1 |
| P2.2.2 | Hiçbir model eğitilmedi / ince ayar yapılmadı | CLAUDE.md §1 ("No model is trained or fine-tuned") |
| P2.2.2 | Dondurulmuş öznitelik çıkarıcı: ders materyali §11.6 | textbook (Aslan, 2026); doğrulanmış birincil kaynak yok, yalnız ders materyali (Faz 14) |
| P2.2.2 | AR1–AR7: Faz 13d'de 1.1'in sonuna taşındı (P1.5); 2.1'de yalnız gönderme kaldı | `report/outline.md` 1.2; Faz 13d istemi karar (b) |

## 2.3 Veri ve önişleme

| Paragraf | İddia | Kanıt |
|---|---|---|
| P2.3.1 | CodeSearchNet Python, sabit revizyon, yalnız valid/test parquet, SHA-256 her yüklemede doğrulandı | `data.revision`; DL 2026-11-05; `src/download_data.py`; `data/MANIFEST.json` |
| P2.3.1 | Train kullanılmadı; tek istisna gerçek sorgu araması | CLAUDE.md §2; DL 2026-11-28 (train lookup) |
| P2.3.1 | Ham boyut ve depo sayısı | `data.valid.raw`, `data.valid.n_repos`, `data.test.raw`, `data.test.n_repos` |
| P2.3.1 | valid = bütün seçimler, test = yalnız son değerlendirme | CLAUDE.md §2; DL 2026-10-30 |
| P2.3.2 | İlk paragraf, parametre/dönüş/hata bölümleri ve doctest kesildi; önek temizliği payları | CLAUDE.md §3 kural 1; DL 2026-11-05; `data.valid.docstring_prefix_share`, `data.test.docstring_prefix_share` |
| P2.3.2 | AST ile docstring silme, kod çalıştırılmadı; ad ve imza korundu | CLAUDE.md §3 kural 2, §5 kural 1; `src/prepare_data.py` |
| P2.3.2 | Ayrıştırılamayan pay, çoğu eski Python sözdizimi; filtre sonrası düzenli ifade yedeği sayıları | `data.valid.parse_fail_share`, `data.test.parse_fail_share`, `data.valid.regex_fallback_after_filters`, `data.test.regex_fallback_after_filters`; CLAUDE.md §3 kural 2 ("mostly Python 2") |
| P2.3.3 | Filtre sırası ve eşikler | CLAUDE.md §3 kural 3; `data.min_query_words`, `data.lang_threshold`; Tablo 2 |
| P2.3.3 | Kalan pay valid/test | `data.valid.final_share`, `data.test.final_share` |
| P2.3.3 | Dil filtresi Latin alfabeli İngilizce dışı sorguları ayıklamaz | CLAUDE.md §3 kural 3 (documented limitation) |
| P2.3.4 | Örtüşme oranı önce (1,000 = tam örtüşme) / sonra | `data.test.overlap_before`, `data.valid.overlap_after`, `data.test.overlap_after`; `docs/leakage_check.md` |
| P2.3.4 | Kalan örtüşme ad/argüman/yorumdan | `docs/leakage_check.md` ("function names, argument names and comments") |
| P2.3.4 | Sorgunun kodda kaldığı kayıtlar yazar tekrarı, tutuldu | `data.valid.query_in_code_after`, `data.test.query_in_code_after`; DL 2026-11-05; `docs/leakage_check.md` |
| P2.3.4 | 20 rastgele çift elle incelendi | `data.leakage_sample_n`; `docs/leakage_check.md` |
| P2.3.5 | İç içe havuzlar, tek permütasyon, tohum 42; havuz sorguları havuz içinden | `data.pool.1k`, `data.pool.5k`, `stat.seed`; CLAUDE.md §3 kural 7; DL 2026-11-05 |

## 2.4 Erişim yöntemleri

| Paragraf | İddia | Kanıt |
|---|---|---|
| P2.4.1 | Kendi BM25 (numpy/scipy.sparse), Robertson IDF, negatif IDF kırpılmadı, terim bir kez | `src/bm25_search.py`; DL 2026-11-05 (BM25 core), 2026-11-05 (distinct terms); Robertson IDF biçimi → robertson2009 + textbook (Bölüm 16) (Faz 14) |
| P2.4.1 | BM25S ile çapraz denetim, aynı sıralamalar | DL 2026-11-05 ("bm25s robertson/lucene … rank-equivalent; atire matches exactly"); `tests/test_bm25_crosscheck.py` |
| P2.4.1 | Sözcükleme (a), (b), (c) tanımları; OOV sorgu terimi atılır | DL 2026-11-06 (tokenization); `src/tokenize_code.py` |
| P2.4.1 | Temel BM25 (a) k1/b; seçilen BM25 (c) k1/b | `param.bm25_a.k1`, `param.bm25_a.b`, `param.bm25_c.k1`, `param.bm25_c.b`; DL 2026-11-06 (frozen configuration) |
| P2.4.2 | L2 normalleştirme, iç çarpım, tam kaba kuvvet arama | CLAUDE.md §3 kural 8; `src/dense_search.py` |
| P2.4.2 | all-MiniLM-L6-v2: MiniLM mimarisine dayanır, sentence-transformers ile ince ayarlanmış; sentence-transformers ile yüklendi | `docs/model_notes.md` (base model `nreimers/MiniLM-L6-H384-uncased`; contrastive fine-tuning; sentence-transformers ile yükleme); wang2020, reimers2019 (`report/references.md`) |
| P2.4.2 | UniXcoder yalnız kodlayıcı kipi + ortalama havuzlama, CodeBERT deposundan yeniden yazıldı, model kartı örneği birebir | `model.codebert.commit`; DL 2026-11-06 (UniXcoder encoding); MN; `tests/test_dense_search.py` |
| P2.4.2 | Azami girdi uzunluğu 128 token, uzun girdiler kesildi | `param.max_len`; DL 2026-11-06 (max length 128) |
| P2.4.3 | MiniLM ince ayar verisinde CodeSearchNet (model kartı) | MN (all-MiniLM-L6-v2: "Training data", "Leakage notes") |
| P2.4.3 | UniXcoder ön eğitimi C4 + CodeSearchNet (Guo vd. 2022, Ek B) | MN (unixcoder-base); DL 2026-11-06; `report/references.md` guo2022 |
| P2.4.3 | Bölümler belirtilmemiş → "görmüş olabilir" | MN; DL 2026-11-06 ("may have seen evaluation data") |
| P2.4.3 | BM25 eğitilmez, IDF/avgdl yalnız havuzdan | DL 2026-11-17 ("BM25 is indexed on the pool's documents only") |
| P2.4.3 | Sonuç: mutlak yoğun skorlar şişkin olabilir; BM25–yoğun farkının bir bölümü; genel–koda özel fark alan eğitimine bağlanamaz | CLAUDE.md §4; DL 2026-11-06 (report must state) |
| P2.4.4 | RRF tanımı, derinlik 100, eksik belge 0 katkı, c = 2 valid'de | `param.rrf.depth`, `param.rrf.c`; DL 2026-11-28 (Phase 7 hybrid rules); `src/hybrid.py` |
| P2.4.4 | Hibritte MiniLM = en yüksek valid MRR@10 kuralı | DL 2026-11-17 ("Best dense model … MiniLM") |
| P2.4.5 | Kötümser eşitlik kuralı | DL 2026-11-05 (pessimistic rule); `src/evaluate.py` `rank_of_correct` |
| Tablo 3 | Revizyonlar, girdi uzunlukları, havuzlama, lisans, CodeSearchNet durumu | `model.minilm.revision`, `model.unixcoder.revision`, `model.multilingual.revision`, `tts.model_revision`, `param.max_len`, `param.max_len.multilingual`; MN; `docs/sources.md` |

## 2.5 Deney düzeni

| Paragraf | İddia | Kanıt |
|---|---|---|
| P2.5.1 | MRR@10 birincil; Recall@1/5/10, nDCG@10 ikincil; nDCG@10 yalnız Tablo 7'de | CLAUDE.md §3 kural 6; `report/outline.md` 2.8 AR1 |
| P2.5.1 | Derecelendirilmiş notlarda nDCG@10 birincil → jarvelin2002; ölçüt tanımları ayrıca ders materyali Bölüm 16 (textbook) | `report/references.md` (Faz 14) |
| P2.5.2 | Bootstrap: yüzdelik, 1.000, tohum 42, %95; kesin McNemar uyumsuz çiftlerde | `stat.n_resamples`, `stat.seed`, `stat.confidence`; DL 2026-11-05 (bootstrap/McNemar) |
| P2.5.2 | Atıflar: bootstrap → Efron ve Tibshirani (1993); bilgi erişiminde eşleştirilmiş bootstrap / anlamlılık testi → Smucker vd. (2007); McNemar → McNemar (1947); eşleştirilmiş karşılaştırma için ayrıca ders materyali §4.7 ve §4.8 (Aslan, 2026) | `report/references.md` (efron1993, smucker2007, mcnemar1947); Smucker vd. yalnız bootstrap ve anlamlılık testleri için anılır (Faz 13c-2 inceleme kararı) |
| P2.5.2 | Anlamlılık = GA sıfırı içermez; çoklu karşılaştırma düzeltmesi yok | `report/outline.md` 2.9 ("Çoklu karşılaştırma düzeltmesi yapılmadı"); TTS §7 |
| P2.5.3 | Bütün seçimler valid'de; kural deneyden önce karar günlüğüne yazıldı | `valid.n_queries`; DL 2026-11-06, 2026-11-28; `report/outline.md` "Ön kayıt notu" |
| P2.5.3 | Test her deney için bir kez; betikler bayraksız test bölümünü reddeder | `src/bm25_experiments.py`, `src/dense_experiments.py`, `src/final_experiments.py` (`--final-test-run`); DL 2026-11-17 |
| P2.5.3 | Test sonuçları hiçbir ayarı değiştirmedi | DL 2026-11-17, 2026-11-28, 2026-12-09, 2026-12-13 ("No setting changes") |
| P2.5.3 | Faz 9 ve Faz 12'de dondurulmuş yapılandırmalar testte yalnız yeniden üretilebilirlik için yeniden hesaplandı; sıralar saklananlarla aynı (Faz 9: üç yöntemde 120/120; Faz 12: her koşulda 100/100); ayar değişmedi | `ea.rank_agreement_n`, `ea.export_n` (results/20261209_220622_error_analysis_export.json `rank_agreement_recomputed_vs_stored`: bm25_c, minilm, unixcoder 120/120); `tts.identical_ranks.*`, `tr.n_queries` (results/20261213_130130_translate_then_search_summary.json `agreement_with_stored_ranks`); DL 2026-12-09 (Phase 9a: "recomputed rank = stored for 120/120 per method"), DL 2026-12-13 (Phase 12: "Recomputed EN/TR ranks equal the stored … ranks (100/100 each)", "No setting changes") |
| P2.5.3 | Faz 8b / Faz 12 kayıt cümlesi (ekip kararı) | `git.commit.2136a3c`, `git.commit.445ccdd`; DL 2026-12-13 (Phase 13b-2 decision 2) |
| P2.5.4 | MacBook (MPS); Faz 6 Windows (CPU) | DL 2026-11-17 (FINAL TEST RUN, "Windows CPU, second machine") |

## 2.6 Valid seçimi

| Paragraf | İddia | Kanıt |
|---|---|---|
| P2.6.1 | Sözcükleme (a)/(b)/(c) MRR@10 | `valid.bm25.tok_a.mrr10`, `valid.bm25.tok_b.mrr10`, `valid.bm25.tok_c.mrr10` |
| P2.6.1 | (b) − (a), (c) − (b) farkları, GA, p | `cmp.valid.tok_b_vs_a.*`, `cmp.valid.tok_c_vs_b.*` |
| P2.6.1 | Sözlük boyutu ve terimsiz sorgu sayısı | `valid.bm25.tok_a.vocab`, `valid.bm25.tok_b.vocab`, `valid.bm25.tok_a.no_term_queries`, `valid.bm25.tok_b.no_term_queries` |
| P2.6.2 | k1 × b ızgarası, kenarda optimum, b = 1,0 uzatması (ekip kararı), seçim | `param.grid.*`, `valid.bm25.selected.mrr10`; DL 2026-11-06 (b grid extended) |
| P2.6.2 | b 1,0 − b 0,9 küçük fark, R@10'da anlamsız | `cmp.valid.b10_vs_b09.dmrr10`, `.ci`, `.p` |
| P2.6.2 | IDF türü önceden Robertson; lucene/atire anlamlı ama ihmal edilebilir | `cmp.valid.lucene_vs_robertson.*`, `cmp.valid.atire_vs_robertson.*`; DL 2026-11-06 (IDF stays robertson) |
| P2.6.3 | 512 < 256 her iki modelde | `cmp.valid.minilm_512_vs_256.*`, `cmp.valid.unixcoder_512_vs_256.*` |
| P2.6.3 | 128 uzatması (ekip kararı), 128 seçildi; MiniLM kazancı açık, UniXcoder küçük | `cmp.valid.minilm_128_vs_256.*`, `cmp.valid.unixcoder_128_vs_256.*`; DL 2026-11-06 (128) |
| P2.6.3 | 64 denenmedi; üç gerekçe | DL 2026-11-06 ("Max length 128 accepted … 64 is not tested"); MN ("limited to 128 tokens") |
| P2.6.3 | Belgelerin yaklaşık yarısı 128'de kesilir | `valid.minilm.docs_over_128_share`, `valid.unixcoder.docs_over_128_share` |
| P2.6.3 | 128'de berabere, 256'da sıra ters | `cmp.valid.unixcoder_vs_minilm_128.*`, `cmp.valid.unixcoder_vs_minilm_256.*` |
| P2.6.4 | RRF c ızgarası, c 2 ≈ c 10, c = 2 | `param.rrf.grid.*`, `valid.hybrid.c2.mrr10`, `valid.hybrid.c10.mrr10`; DL 2026-11-28 |
| P2.6.4 | Yapılandırma Faz 6'dan önce donduruldu | DL 2026-11-06 ("Frozen configuration for the FINAL TEST RUN") |
| Tablo 4 | Valid seçim tablosu | `valid.*` (tablodaki her hücre); `docs/report_pack/tables/tablo_02_valid_secim.*` |

## 2.7 Ek deneyler

| Paragraf | İddia | Kanıt |
|---|---|---|
| P2.7.1 | 99 sorgu, sabit commit, insan notları | `real.n_queries`, `real.commit`; DL 2026-11-28 |
| P2.7.1 | Train olmadan eşleşme oranı; train yalnız arama için (ekip kararı); eşleşme oranı | `real.match_rate_without_train`, `real.match_rate`; DL 2026-11-28 |
| P2.7.1 | Havuz = test havuzu + eşleşen etiketli fonksiyonlar | `real.pool_extra`, `real.pool` |
| P2.7.1 | Not = ortalama; üstel kazanç; etiketsiz = 0; Recall ilgili = not ≥ 2 | `real.recall_min_grade`; DL 2026-11-28 (real-query rules); RQ §3; etiketsiz = ilgisiz varsayımı → yalnız ders materyali §16.9.1 (textbook; doğrulanmış birincil kaynak yok, Faz 14) |
| P2.7.1 | Dışlanan / değerlendirilen sorgular | `real.excluded_no_g1`, `real.n_evaluated`, `real.n_recall` |
| P2.7.1 | Kurallar ölçümden önce sabitlendi | DL 2026-11-28 ("fixed before computing any metric"); RQ §3 |
| P2.7.2 | Örneklem 100, tohum 42; kod biçimli ve uzun sorgular dışlandı | `tr.n_queries`, `stat.seed`, `tr.sample.excluded_code`, `tr.sample.max_words`, `tr.sample.excluded_long`, `tr.sample.eligible`; DL 2026-11-28 (Phase 8a) |
| P2.7.2 | Yapay zekâ taslağı + insan son düzeltmesi; iki son düzeltici, satır aralığına göre; 94 aynı, 6 değişti | `tr.postedit.identical`, `tr.postedit.changed`; DL 2026-12-07, 2026-12-09; `docs/turkish_postedit_assignment.csv` |
| P2.7.2 | Kod karışık sorgular | DL 2026-12-09 ("code-mixed") |
| P2.7.2 | Çok dilli MiniLM, ayar yok; TR − EN bootstrap | `model.multilingual.revision`, `param.max_len.multilingual`; DL 2026-11-28 (Phase 8b rules) |
| P2.7.3 | opus-mt-tr-en, açgözlü, ışın 1, en çok 128 yeni token | `tts.model_revision`, `tts.num_beams`, `tts.max_new_tokens`; TTS §3 |
| P2.7.3 | Üç koşul, kapanan açık tanımı, bootstrap + McNemar | TTS §5; DL 2026-12-13 (protocol pre-registered) |
| P2.7.3 | Protokol tek başına commit edildi; test bölümü bu deney için bir kez değerlendirildi | `git.commit.445ccdd`; DL 2026-12-13 (test-split authorization) |
| P2.7.4 | Üç grup ve uygun sorgu sayıları | `ea.eligible.*`; EA §1 |
| P2.7.4 | 120 dışa aktarıldı, etiketlemeden önce 60'a indirildi | `ea.export_n`, `ea.subset_n`, `ea.subset_per_group`; DL 2026-12-09 (reduced) |
| P2.7.4 | 7 kategori, sabit karar sırası | `ea.n_categories`; `docs/error_labeling_guide.md` |
| P2.7.4 | Claude ön etiketledi; her üye 30 doğruladı; çapalama yanlılığı | `ea.agree.yagmur.n`, `ea.agree.toprak.n`; DL 2026-12-10 (design B); EA §2 |
| P2.7.4 | Cohen kappa → cohen1960; ayrıca ders materyali §3.9 (textbook) | `report/references.md` (Faz 14) |

## 2.8 Tekrarlanabilirlik, güvenlik, etik

| Paragraf | İddia | Kanıt |
|---|---|---|
| P2.8.1 | Sabit revizyonlar, SHA-256 manifest, uzak kod yok, pickle yok, safetensors | CLAUDE.md §5 kural 1–5; `data/MANIFEST.json` (gitignored); `src/download_data.py` |
| P2.8.1 | UniXcoder ve opus-mt dönüşüm revizyonları ve doğrulama yolları | DL 2026-11-06 (UniXcoder weights accepted), DL 2026-12-13 (model-check approval); MN |
| P2.8.2 | İşlenmiş test SHA-256 iki makinede aynı | `repro.processed_test_sha`, `repro.windows.processed_test_sha` |
| P2.8.2 | Faz 6 Windows sıraları ile Mac yeniden hesaplaması: BM25 c tamamı, MiniLM 19.643/19.647 | `repro.test_bm25c_identical_ranks`, `repro.test_minilm_identical_ranks`, `repro.test_minilm_n` |
| P2.8.2 | Kalan farkların kayan nokta / donanım (MPS ve CPU) kaynaklı olduğu düşünülmektedir (kesin neden ölçülmedi) | DL 2026-11-17 ("due to MPS vs CPU floating point") |
| P2.8.2 | Hızlı koşu: iki önceki koşuyla her yöntemde 0/1.000 fark; gömmeler önbellekten | `repro.quick.n_queries`, `repro.quick.ref1.*.ranks_differ`, `repro.quick.ref2.*.ranks_differ` (8 kimliğin hepsi 0; metinde biri yazılı); DL 2026-12-13 (Phase 13b derived results) |
| P2.8.2 | Test sayısı, pip-audit | `repro.tests_collected`, `repro.pip_audit` |
| P2.8.2 | Her deney sonuç dosyası; rapor sayıları kayıttan | CLAUDE.md §3 kural 12; `report/numbers.yaml`, `report/check_numbers.py` |
| P2.8.3 | mask_pii, depo atfı | CLAUDE.md §5 kural 11; `src/privacy.py` |
| P2.8.3 | Veri yeniden dağıtılmadı; lisanslar | CLAUDE.md §2; `docs/sources.md` |
| P2.8.3 | Kayıtlı istisnalar (train araması, Faz 8 alıntıları, hata analizi dosyaları depoda değil) | DL 2026-11-28 (train; docstring excerpts), DL 2026-12-09 (error_analysis files gitignored) |

## 2.11 Bulgular

| Paragraf | İddia | Kanıt |
|---|---|---|
| P2.11.1 | Test MRR@10 BM25 (c), MiniLM, UniXcoder | `test.full.bm25_c.mrr10`, `test.full.minilm.mrr10`, `test.full.unixcoder.mrr10` |
| P2.11.1 | İki yoğun model BM25 (c)'nin anlamlı biçimde üzerinde | `cmp.test.minilm_vs_bm25c.*`, `cmp.test.unixcoder_vs_bm25c.*` |
| P2.11.1 | Üstünlük tek yönlü değil: 3.461 / 1.599 uyumsuz çift | `cmp.test.minilm_vs_bm25c.mcnemar_b`, `.mcnemar_c` |
| P2.11.2 | UniXcoder − MiniLM anlamlı ama çok küçük; alt sınır sıfıra yakın | `cmp.test.unixcoder_vs_minilm.dmrr10`, `.ci`, `.p` |
| P2.11.2 | Valid'de berabere → sıra kararlı değil, pratikte eşdeğer | `cmp.valid.unixcoder_vs_minilm_128.*`; DL 2026-11-06 ("tied on valid"), DL 2026-11-17 |
| P2.11.2 | nDCG@10 aynı sırayı verir | `test.full.*.ndcg10` |
| P2.11.2 | Üstünlüğün bir bölümü maruziyetten kaynaklanabilir | P2.4.3 kanıtları |
| Tablo 7 | Test tam havuz değerleri | `test.full.*.{mrr10,r1,r5,r10,ndcg10}`, `test.n_queries` |
| Tablo 8 | Test karşılaştırmaları | `cmp.test.*` |
| Şekil 1 | Test ölçütleri | `docs/report_pack/figures/sekil_01_test_yontemler.png` (pack, `src/report_pack.py`) |
| P2.11.3 | Test BM25 (a) → BM25 (c); testte eşleştirilmiş karşılaştırma yok | `test.full.bm25_a.mrr10`, `test.full.bm25_c.mrr10`; `results/20261117_160327_final_test_comparisons.csv` (bu çift yok) |
| P2.11.3 | Kazancın çoğu bölmeden, daha küçüğü durak sözcükten | `cmp.valid.tok_b_vs_a.dmrr10`, `cmp.valid.tok_c_vs_b.dmrr10` |
| P2.11.3 | Docstring ayrı sözcükler, kod birleşik tanımlayıcılar (yorum) | P2.6.1 sözlük boyutu; EA §4 (sözcük uyuşmazlığı BM25 grubunda baskın) |
| P2.11.3 | En kısa kod diliminde (a)–(c) farkı en büyük | `test.bucket.code_lines.{0..3}.bm25_a.mrr10`, `test.bucket.code_lines.{0..3}.bm25_c.mrr10` (fark dilim 0'da en büyük) |
| P2.11.3 | Kısa fonksiyonlar çoğunlukla ad ve imzadan (tanımlayıcılardan) oluşur, bölme orada en yararlı (yorum, test edilmedi) | Yorum; dayanak: CLAUDE.md §3 kural 2 (belge = imza ve ad korunmuş, docstring silinmiş kod); kod uzunluğu = boş olmayan satır (DL 2026-11-17) |
| P2.11.4 | Havuz büyüdükçe düşüş; değerler; sıra her havuzda aynı | `test.{1k,5k,full}.{bm25_c,minilm,unixcoder}.mrr10`, `test.{1k,5k,full}.bm25_a.mrr10` |
| P2.11.4 | Küçük havuzlarda eşleştirilmiş test yok | DL 2026-11-17 ("Paired comparisons … (full pool)") |
| Şekil 3 | Havuz büyüklüğü | `docs/report_pack/figures/sekil_02_havuz_buyuklugu.png` |
| P2.11.5 | Sorgu uzunluğu: BM25 (c) ve UniXcoder artar, MiniLM daha az | `test.bucket.query_words.{0,3}.{bm25_c,unixcoder,minilm}.mrr10` |
| P2.11.5 | Kod uzunluğu: UniXcoder belirgin düşer, MiniLM daha az | `test.bucket.code_lines.{0,3}.{unixcoder,minilm}.mrr10`, `.range` |
| P2.11.5 | Betimsel, GA yok | DL 2026-11-17 ("Descriptive breakdowns") |
| Şekil 4 | Uzunluk dilimleri | `docs/report_pack/figures/sekil_03_uzunluk_dilimleri.png` |
| P2.11.6 | Kesilen pay | `test.trunc.minilm.cut.share`, `test.trunc.unixcoder.cut.share` |
| P2.11.6 | UniXcoder kesilen/kesilmeyen farkı büyük, MiniLM küçük | `test.trunc.*.{kept,cut}.dense.mrr10` |
| P2.11.6 | BM25 (c) kontrolü düz → grup genel olarak daha zor değil | `test.trunc.unixcoder.{kept,cut}.bm25c.mrr10` |
| P2.11.6 | Uzunluk ve kesilme ayrıştırılamaz; nedensel değil | Tasarım: kesilme = belge uzunluğu > 128 (DL 2026-11-17) |
| Tablo 9 | Kesilme tablosu | `test.trunc.*` |
| P2.11.7 | Hibrit testte en yüksek MRR@10 | `test.full.hybrid.mrr10` ve Tablo 7 |
| P2.11.7 | Hibrit − BM25 (c), Hibrit − MiniLM | `cmp.test.hybrid_vs_bm25c.*`, `cmp.test.hybrid_vs_minilm.*` |
| P2.11.7 | Kazanç R@5/R@10'da, R@1'de yok (test edilmedi) | `test.full.hybrid.{r1,r5,r10}`, `test.full.minilm.{r1,r5,r10}` |
| P2.11.7 | Hibrit–UniXcoder önceden tanımlanmadı | DL 2026-11-28 (Phase 7: hybrid − BM25c, − MiniLM) |
| P2.11.7 | Füzyon kazanç sağlar; kazanç R@5/R@10'da, birinci sırada (R@1) değil (yorum) | `test.full.hybrid.r1`, `test.full.minilm.r1`, `test.full.{hybrid,minilm}.{r5,r10}`; Tablo 8 uyumsuz çiftler |
| P2.11.8 | Gerçek sorgu nDCG@10 değerleri | `real.*.ndcg10` |
| P2.11.8 | MiniLM, hibrit > BM25 (c); UniXcoder = BM25 (c) (fark yok); UniXcoder < MiniLM | `cmp.real.minilm_vs_bm25c.*`, `cmp.real.hybrid_vs_bm25c.*`, `cmp.real.unixcoder_vs_bm25c.*`, `cmp.real.unixcoder_vs_minilm.*` |
| P2.11.8 | Hibrit − MiniLM nDCG anlamsız, R@10 sınırda | `cmp.real.hybrid_vs_minilm.ndcg10`, `_ci`, `.r10`, `.r10_ci`; RQ §5 madde 3 |
| P2.11.9 | Yalnız etiketli nDCG aynı sıra; etiketli sonuç sayısı yöntemden yönteme değişir | `real.*.ndcg10_judged`, `real.unixcoder.judged_in_top10`, `real.hybrid.judged_in_top10`; RQ §6 madde 2 |
| P2.11.9 | Gerçek sorgular kısa (ortanca) | `real.qlen_median`, `real.docstring_qlen_median` |
| P2.11.9 | UniXcoder gerilemesi için iki test edilmemiş açıklama | RQ §5 madde 2 |
| P2.11.9 | 222/240 ilgili fonksiyon train'den | `real.relevant_train`, `real.relevant_total`; RQ §6 madde 1 |
| Tablo 10 | Gerçek sorgu tablosu | `real.*`, `param.top_k`, `real.recall_min_grade` |
| P2.11.10 | TR − EN farkları dört yöntem | `cmp.tr.{bm25c,minilm,unixcoder,multilingual}.tr_vs_en.mrr10`, `_ci` |
| P2.11.10 | Çok dilli en küçük düşüş ama EN'de düşük; çok dilli TR − MiniLM EN | `tr.multilingual_minilm.en.mrr10`, `cmp.tr.multilingual_tr_vs_minilm_en.*` |
| P2.11.10 | BM25 Türkçe isabetleri İngilizce terimlere dayanır; terimsiz sorgular | `tr.bm25.tr_hits10_shared`, `tr.bm25.tr_hits10`, `tr.bm25.zero_term_queries`; DL 2026-12-09 |
| P2.11.11 | TR→EN − TR dört yöntemde anlamlı | `cmp.tts.*.tr2en_vs_tr.mrr10`, `_ci`, `.p` |
| P2.11.11 | En iyi TR→EN (MiniLM) − çok dilli TR | `tts.best_method`, `cmp.tts.best_tr2en_vs_multilingual_tr.*` |
| P2.11.11 | Kapanan açık (MRR@10) | `tts.gap_closed.*.mrr10` |
| P2.11.12 | TR→EN − EN MRR@10 GA'ları dördünde de sıfırın altında | `cmp.tts.*.tr2en_vs_en.mrr10_ci` |
| P2.11.12 | R@10: BM25 (c), UniXcoder anlamlı; MiniLM ve hibritte üst sınır sıfıra dayanır, McNemar anlamsız → iddia yalnız MRR@10 | `cmp.tts.{bm25c,unixcoder,minilm,hybrid}.tr2en_vs_en.r10`, `.r10_ci`, `.p` |
| P2.11.12 | TR→EN iyimser üst sınır; Jaccard; birebir aynı sözcük kümeleri | `tts.jaccard.tr2en.mean`, `tts.jaccard.tr.mean`, `tts.jaccard.tr2en.n_equal_1`; TTS §7, §14 madde 5 |
| P2.11.12 | 20 sorguda terim kaybı (authorization → autolysis) | `tts.terms.queries_lost_or_altered`; TTS §13 |
| P2.11.12 | Hibrit < MiniLM bu örneklemde, test edilmedi; olası neden | `tts.hybrid.en.mrr10`, `tts.minilm.en.mrr10`; TTS §14 madde 6 |
| Tablo 11 | EN/TR/TR→EN değerleri | `tts.*`, `tr.multilingual_minilm.en.*` |
| Tablo 12 | Karşılaştırmalar ve kapanan açık | `cmp.tr.*`, `cmp.tts.*`, `tts.gap_closed.*.mrr10` |
| Tablo 12 (alt yazı) | Hibritin TR değeri Faz 12'de hesaplandı; hibrit TR − EN karşılaştırması önceden tanımlanmadığı için yapılmadı | TTS §5 (karşılaştırmalar: tr2en − tr, tr2en − en, en iyi tr2en − multilingual-tr); DL 2026-11-28 (Faz 8b kuralları; hibrit yok) |
| P2.11.13 | Grup dağılımları; baskın kategoriler | `ea.dist.*`; EA §4 |
| P2.11.13 | 11/60 eşdeğer fonksiyon = tek doğru cevap kaynaklı değerlendirme hatası | `ea.dist.all.3`, `ea.subset_n`; `docs/error_labeling_guide.md` kategori 3 tanımı |
| P2.11.13 | "Tümü" sütunu oran tahmini değil | EA §4 (son paragraf) |
| P2.11.14 | Üç örnek: Prepare Safe creation; command-line argument; ACMG | EA §5 vaka 3, 4, 5 (sorgu metni, depo, son etiket); EA §5 ("Queries passed through mask_pii … No code is shown") |
| P2.11.15 | Uyum 55/60 (%91,7), doğrulayıcı ve grup bazında; κ = 0,895 | `ea.agree.*`, `ea.kappa`; EA §3 |
| P2.11.15 | κ bağımsız uyum değil, çapalama nedeniyle şişmiş üst sınır | EA §2 ("Anchoring bias"), §3; DL 2026-12-10 |
| P2.11.15 | Yorum yeri | [§7 EKİP ONAYI BEKLİYOR] — EA §7 kullanılmadı |
| Tablo 13 | Hata kategorileri | `ea.dist.*`, `ea.subset_n`, `ea.subset_per_group` |

## 3.1 Tartışma ve sınırlılıklar

| Paragraf | İddia | Kanıt |
|---|---|---|
| P3.1.1 | Bulguların özeti (AR1, AR2, AR4, AR5, AR6) | P2.11.1–P2.11.12 satırları |
| P3.1.1 | Gerçek sorgularda hibrit − MiniLM nDCG@10 farkı anlamlı değil | `cmp.real.hybrid_vs_minilm.ndcg10`, `cmp.real.hybrid_vs_minilm.ndcg10_ci` (GA sıfırı içerir); P2.11.8 |
| P3.1.2 | Sızıntı: ne gösterir / ne göstermez; temiz test gerekliliği | P2.4.3 kanıtları; `real.relevant_train`, `real.relevant_total`; RQ §6 madde 1 |
| P3.1.3 | Docstring sorguları uzun, tanımlayıcıları tekrar eder; dense sıra değişti | `real.docstring_qlen_median`, `real.qlen_median`; RQ §5 madde 1–2 |
| P3.1.3 | Etiket eşleşmesi, etiketsiz = 0 alt sınır ve eşit olmayan etki, etiketçi tutarsızlığı | `real.match_rate`, `real.judg.pairs_disagree`, `real.judg.pairs_multi`; RQ §6 madde 2, 4 |
| P3.1.4 | 11/60 eşdeğer fonksiyon; yakın kopyalar havuzda; ölçütler başarıyı düşük gösterir | `ea.dist.all.3`, `ea.subset_n`; `docs/error_labeling_guide.md` kategori 3 ("Exact whitespace-normalized duplicates were removed … expect small differences") |
| P3.1.5 | Belgelerin yaklaşık yarısı kesilir; parçalama denenmedi; ayrıştırılamaz | `test.trunc.*.cut.share`; P2.11.6 |
| P3.1.6 | Küçük örneklemler, düzeltme yok, betimsel dilimler | `tr.n_queries`, `real.n_evaluated`, `ea.subset_n`; TTS §7 |
| P3.1.7 | Türkçe sorgular yapay zekâ taslağından; 94/100 aynı; kod karışık | `tr.postedit.identical`, `tr.n_queries`; DL 2026-12-07, 2026-12-09 |
| P3.1.7 | Etiketler yapay zekâ ön etiketli, tek doğrulayıcı, κ şişmiş | `ea.kappa`; EA §2, §6 |
| P3.1.8 | Çalışmanın göstermedikleri | CLAUDE.md §1, §3 kural 2–3; P2.11.5–P2.11.6, P2.11.12, P2.11.13 |

## Özet (Faz 13d)

| Paragraf | İddia | Kanıt |
|---|---|---|
| P0.1 | Görev, veri, valid/test boyutları | `param.top_k`, `data.valid.final`, `data.test.final`; P2.2.1, P2.3 |
| P0.1 | Koda duyarlı BM25, iki hazır yoğun model, RRF; valid'de önceden sabitlenmiş kurallar, test bir kez | P2.4.1–P2.4.4, P2.5.3 |
| P0.1 | Test MRR@10 (BM25 (c), MiniLM, UniXcoder, hibrit) ve farklar/GA (MiniLM − BM25 (c), hibrit − MiniLM, UniXcoder − MiniLM) | `test.full.*.mrr10`, `cmp.test.minilm_vs_bm25c.*`, `cmp.test.hybrid_vs_minilm.*`, `cmp.test.unixcoder_vs_minilm.*`; P2.11.1, P2.11.2, P2.11.7 |
| P0.1 | Gerçek sorgularda UniXcoder MiniLM'in gerisinde; docstring değerlendirmesi farkları gizleyebilir | `real.n_evaluated`, `cmp.real.unixcoder_vs_minilm.ndcg10(_ci)`; P2.11.8, P3.1.3 |
| P0.1 | Türkçe: MiniLM TR − EN düşüşü (mutlak değer), çeviriyle kapanan açık (yüzde), iyimser üst sınır | `tr.n_queries`, `cmp.tr.minilm.tr_vs_en.mrr10_drop` (= −`cmp.tr.minilm.tr_vs_en.mrr10`), `tts.gap_closed.minilm.mrr10_pct`; P2.11.10–P2.11.12 |
| P0.1 | Hata analizi: BM25 başarısız grupta sözcük uyuşmazlığı, ikisi de başarısız grupta eşdeğer fonksiyon en sık | `ea.subset_n`, `ea.dist.bm25_fail_minilm_ok.2`, `ea.dist.both_fail.3`; P2.11.13 |
| P0.1 | Sızıntı uyarısı | P2.4.3, P3.1.2 |
| P0.1 | Kelime sayısı 25–450 | `python -m report.check_numbers` (e) |

## 1 Giriş: problem, literatür, katkı, AR (Faz 13d; Faz 15'te eski 1.1)

| Paragraf | İddia | Kanıt |
|---|---|---|
| P1.1 | Sözcük uyuşmazlığı görevin temel güçlüğü (sorgu ayrı sözcükler, kod birleşik tanımlayıcılar) | Kendi bulgular: AR2'de tanımlayıcı bölmenin kazancı (`cmp.valid.tok_b_vs_a.dmrr10`, P2.6.1, P2.11.3); BM25 başarısız grubunda sözcük uyuşmazlığı `ea.dist.bm25_fail_minilm_ok.2`/`ea.subset_per_group` (P2.11.13); alan düzeyinde: digrazia2023 (P1.2) |
| P1.1 | Görev ve kapsam | P2.2.1, P2.2.2; CLAUDE.md §1 |
| P1.2 | Kod arama derlemesi sözcük uyuşmazlığını temel güçlüklerden biri olarak ele alır | digrazia2023 (verified 2026-12-18) |
| P1.2 | BM25 olasılıksal ilgililik çerçevesinden | robertson2009 (verified) |
| P1.2 | BM25 türleri farklı uygulanır, sonuç farkı doğurabilir | kamphuis2020 (verified); kendi ölçüm: `cmp.valid.lucene_vs_robertson.*` (P2.6.2) |
| P1.2 | CodeSearchNet: fonksiyon–docstring çiftleri ve insan etiketli gerçek sorgular | husain2019 (verified); P2.7.1 |
| P1.2 | Açık alan soru yanıtlamada soru–pasaj çiftleriyle eğitilen yoğun erişim BM25'ten iyi | karpukhin2020 (verified 2026-12-18) |
| P1.2 | Erken sinirsel kod arama: açıklama ve kod ortak vektör uzayında | gu2018 (verified 2026-12-18) |
| P1.2 | Cümle gömmeleri siyam ağla ince ayarlanmış dönüştürücüler; damıtılmış küçük modeller | reimers2019, wang2020 (verified; başlıklar: "Siamese BERT-networks", "Deep self-attention distillation … compression") |
| P1.2 | CodeBERT; UniXcoder kod, yorum ve AST ile çok kipli ön eğitim, kod aramada sonuç bildiriyor | feng2020, guo2022 (verified; guo2022 başlığı "cross-modal pre-training") |
| P1.2 | RRF yalnız sıraları kullanır | cormack2009 (verified); `src/hybrid.py` |
| P1.2 | Boşluk tanımı (aynı protokol, sızıntı hesabı, docstring dışı sorgular) | Projenin tasarımı: CLAUDE.md §1, §3, §4; P2.4.3, P2.7. "Literatürde yoktur" iddiası yapılmadı |
| P1.2 | Ders materyalinin bölümleri | textbook (Aslan, 2026; verified, Faz 14); CLAUDE.md §1 |
| P1.3 | Katkı (1): aynı protokol, valid'de seçim, test bir kez, eşleştirilmiş istatistik | P2.5.2, P2.5.3, P2.6 |
| P1.3 | Katkı (2): docstring'de eşdeğer, gerçek sorguda ayrışma | `cmp.test.unixcoder_vs_minilm.*` (P2.11.2), `cmp.real.unixcoder_vs_minilm.*` (P2.11.8) |
| P1.3 | Katkı (3): kod karışık Türkçe sorgular, yerel çeviri-sonra-arama, önceden commit edilmiş protokol, iyimser üst sınır | `git.commit.445ccdd`; P2.7.3, P2.11.11, P2.11.12 |
| P1.3 | Katkı (4): sonuç dosyaları sorgu başına sıra içerir; sayılar kayıttan, makine denetimli | CLAUDE.md §3 kural 12; `report/check_numbers.py`; P2.8.2 |
| P1.5 | AR1–AR7 (Faz 13c ifadesi aynen) | `report/outline.md` 1.2; Faz 13c bölüm 2.2 |

## 1 Amaç ve hedefler; 2.1 hedeflerin durumu (Faz 13d; Faz 15'te eski 1.2)

| Paragraf | İddia | Kanıt |
|---|---|---|
| P1.4 | Amaç | CLAUDE.md §1 (araştırma sorusu) |
| P2.1.2 (Hedef 1) | Hedef 1 gerçekleşti: havuz boyutları; SHA-256 iki makinede aynı | `data.valid.final`, `data.test.final`, `repro.processed_test_sha`; Tablo 2, Tablo 18; P2.8.2 |
| P2.1.2 (Hedef 2) | Hedef 2 gerçekleşti; BM25S çapraz denetimi; iki ızgara genişletmesi | Tablo 4, Tablo 16; P2.4.1, P2.6.2, P2.6.3 |
| P2.1.2 (Hedef 3) | Hedef 3 gerçekleşti; test ayar değiştirmedi | Tablo 7, Tablo 8, Tablo 17, Şekil 3; P2.5.3 |
| P2.1.2 (Hedef 4) | Hedef 4 gerçekleşti; train araması ile eşleşme; yapay zekâ taslağı | `real.match_rate`; P2.7.1–P2.7.3; Tablo 10–9 |
| P2.1.2 (Hedef 5) | Hedef 5 değişiklikle: örneklem küçültme, tasarım B; onaylanan yorum 2.8'de | `ea.export_n`, `ea.subset_n`; DL 2026-12-09, 2026-12-10, 2026-12-18 (§7 onayı); P2.11.15 |
| P2.1.2 (Hedef 6) | Hedef 6 gerçekleşti (Faz 13d-2 ekip kararı): test sayısı, hızlı yeniden üretimde 0 fark, demo; depo herkese açıktır (Faz 15) | `repro.tests_collected`, `repro.quick.ref1.*.ranks_differ`; `app/demo.py`; CLAUDE.md §9; DL 2026-12-13 (run_all Faz 2–6) |

## 2.9, 2.10, 6.1 ve Ek Tablo 21 (Faz 13d'de 3. Proje yönetimi)

| Paragraf | İddia | Kanıt |
|---|---|---|
| P2.10.1 | Başlangıç ve yeniden başlangıç tarihleri | `git.first_commit_date`, `git.restart_date` |
| P2.10.1 | Faz başına dal + PR; kurulum istisnası | CLAUDE.md §8, §9; `git.phase.0.prs` ("—") |
| P2.10.1 | "Yazılı planda" yalnız iki faz listesi; tarih yok | `git show c612f47:CLAUDE.md`, `git show f3d0599:CLAUDE.md` (Phase status); DL 2026-12-13 ("No written project plan") |
| P2.10.1 | Faz 12 sonradan eklendi | `git.commit.8e21368(.date)` |
| Tablo 6 | Plan sütunu: Faz 0–7, 9, 10 iki listede; Faz 8 ve 11 yalnız `f3d0599`; Faz 12–13 yok | Aynı iki liste (ilk liste: 0 kurulum, veri, hazırlık, değerlendirme, BM25, yoğun, test, isteğe bağlı hibrit + gerçek sorgu, hata analizi, README/demo) |
| Tablo 6 | Tarihler, PR'lar, commit sayıları; "… tarihli … commit'i itibarıyla" | `git.phase.*`, `git.pr.*.merged_date` (13: PR #17, #18), `git.head.date`, `git.head.hash`; `python -m report.check_numbers --refresh-git` |
| Tablo 15 | Commit sayıları, Toprak'ın üç commit'i, birleştirilen PR sayıları | `git.commits.*`, `git.commit.94c73a7`, `git.commit.c430001`, `git.commit.bb99861` (yazar: Toprak Tahir Omaç), `git.prs_merged_by.*` |
| Tablo 15 | PR incelemesi GitHub dışında | DL 2026-12-13 (PR review record) |
| Tablo 15 | Commit dışı işler | DL 2026-12-09 (post-edit), 2026-12-10 (verifiers), 2026-11-17 (Faz 6 Windows), 2026-12-13 (yetki, model onayı); `ea.agree.*.n`, `tr.postedit.changed` |
| P6.1.1 / Tablo 14 | İş bölümü: proje adımları ve yürüten (Faz 15 isteminde ekip tarafından verildi) | Faz 15 istemi (ekip); `docs/turkish_postedit_assignment.csv` (`tr.postedit.*.row_from/row_to`); `ea.agree.yagmur.n`, `ea.agree.toprak.n`; DL 2026-12-09, 2026-12-10 |
| Tablo 14 | Türkçe son düzeltme satır aralıkları, doğrulama 30/30 | `tr.postedit.yagmur.row_from`, `tr.postedit.yagmur.row_to`, `tr.postedit.toprak.row_from`, `tr.postedit.toprak.row_to`; `ea.agree.yagmur.n`, `ea.agree.toprak.n` |
| Tablo 5 | jina uzak kod → çıkarıldı | DL 2026-11-05 |
| Tablo 5 | Pickle → safetensors dönüşümleri, doğrulama, onay | `model.unixcoder.revision`, `tts.model_revision`; DL 2026-11-06, 2026-12-13; MN |
| Tablo 5 | Sızıntı önlenemedi | P2.4.3, P3.1.2 |
| Tablo 5 | Ayrıştırılamayan kod, düzenli ifade yedeği | `data.*.parse_fail_share`, `data.*.regex_fallback_after_filters` |
| Tablo 5 | Izgara kenarı → tek genişletme | DL 2026-11-06 (b = 1.0; 128; 64 denenmedi) |
| Tablo 5 | Eşleşme → train araması | `real.match_rate_without_train`, `real.match_rate`; DL 2026-11-28 |
| Tablo 5 | Faz 12 test yetkisi | DL 2026-12-13 (test-split authorization); `git.commit.445ccdd` |
| Tablo 5 | CRLF, MPS/CPU | DL 2026-12-13 (pools.json wording); README; `repro.test_minilm_identical_ranks` |
| Tablo 5 | Çeviri yöntemi değişikliği ölçümden önce; neden: 100 sorgunun elle çevrilmesi süreye sığmadı | DL 2026-12-07 (değişiklik), DL 2026-12-18 (neden, ekip beyanı); `tr.n_queries`, `tr.postedit.identical` |
| Tablo 5 | Hata analizinde süre | DL 2026-12-09 ("to fit the time budget"), 2026-12-10 ("for time reasons") |
| Tablo 5 | ff423a4 | DL 2026-12-07; `git.commit.ff423a4` |
| Tablo 5 | filelock | DL 2026-12-10; `docs/audit.md`; `repro.pip_audit` |
| Tablo 5 | Tam kod içeren dosyalar depoda değil | DL 2026-12-09 (gitignored) |
| P2.8.5 / Tablo 21 | Donanım, Colab kullanılmadı, sürümler, veri/model kaynakları, GitHub, Claude Code | `docs/report_pack/planned_vs_actual.md` satır 19; `repro.version.*`, `repro.python_minor`, `data.revision`, `real.commit`; Tablo 3 |

## 4. Çıktılar (Faz 13d'de 4. Yaygın etki)

| Paragraf | İddia | Kanıt |
|---|---|---|
| P4.1 | Yayın yok, gerçek kullanıcıyla denenmedi | Depoda yayın ya da kullanıcı çalışması kaydı yok |
| P4.1 | Depo içeriği: test sayısı, sonuç dosyaları, sayı kaydı, run_all (Faz 2–6) | `repro.tests_collected`; CLAUDE.md §3 kural 12, §7; DL 2026-12-13 (run_all Phases 2–6) |
| P4.1 | Veri depoda değil | CLAUDE.md §2; `docs/sources.md` |
| P4.1 | Demo: valid havuzu, BM25/MiniLM/hibrit, Türkçe çeviri seçeneği | DL 2026-12-10 (Phase 10 demo), 2026-12-13 (demo language option); `app/demo.py` |

## 2.8, 4 ve 6.2 (Faz 13d'de 5. Diğer konular)

| Paragraf | İddia | Kanıt |
|---|---|---|
| P4.1 | Depo adresi; depo herkese açıktır | CLAUDE.md §9 |
| P2.8.4 | Lisanslar (CodeSearchNet "other", gerçek sorgular MIT, modeller Apache-2.0, CodeBERT MIT yeniden yazıldı, Lucene durak sözcükleri Apache-2.0, proje MIT) | `docs/sources.md`; `LICENSE` |
| P6.2.1 | Claude (sohbet arayüzü) planlama, çıktı inceleme, bölüm denetimi, kaynak doğrulama için kullanıldı; künyeler yayıncı/dizin kayıtlarından doğrulandı; tasarım seçenekleri yapay zekâ ile tartışıldı, kararlar ekibin | Faz 13d-2 istemi (ekip beyanı, 2026-12-18); `report/references.md` doğrulama notları |
| P6.2.1 | Yapay zekâ beyanı; commit oranı (`git.head.*` itibarıyla) | `git.n_commits`, `git.n_commits_claude_coauthor`; CLAUDE.md §8; DL 2026-12-10 (disclosure wording); `docs/report_pack/ai_disclosure_tr.md`; `tr.postedit.identical`, `ea.agree.count` |
| P2.11.d1 / Şekil 2 | Demo, "remove duplicates from a list" (Faz 15-2: kırpılmış ekran görüntüsü, yalnız BM25 (c) ve MiniLM, ilk iki sonuç): iki yöntem de ilk sırada find_duplicates; MiniLM'in ikinci sonucu unique (adı sorgu sözcüklerini içermez), BM25 (c)'nin ikincisi fill_dups_arr | `report/figures/sekil_demo_1.png` (valid havuzu, demo; değerlendirme sonucu değildir) |
| P2.11.d2 / Şekil 5 | Demo, "read a json file into a dict": hibritin ilk sonucu ve girdi listelerindeki sıraları | `report/figures/sekil_demo_2.png` |
| P2.11.d3 / Şekil 6, Şekil 7 | Demo, Türkçe sorgular ve yerel çeviri; "authorization" → "autolysis" bozulması | `report/figures/sekil_demo_3.png`, `report/figures/sekil_demo_4.png`; `app/demo.py`; DL 2026-12-13 (demo language option) |

## Ekler (Faz 13d)

| Tablo | İçerik | Kanıt |
|---|---|---|
| Tablo 16 | k1 × b ızgarası | `valid.bm25.grid.*`, `param.grid.*` |
| Tablo 17 | Havuz büyüklüğü (BM25 (a), BM25 (c), MiniLM, UniXcoder) | `test.{1k,5k,full}.*` |
| Tablo 18 | Önişleme ayrıntıları | `data.valid.*`, `data.test.*`, `data.lang_threshold(_v1)` |
| Tablo 19 | Hata kategorileri (karar sırasıyla) | `docs/error_labeling_guide.md` "Decision order", "Categories" (özetlenerek çevrildi) |
| Tablo 20 | Süreler | `valid.bm25.timing.*`, `valid.*.embed_code_s`, `valid.*.single_query_ms`, `tts.translate_s` |

## 2.11 eki (Faz 13d-2)

| Paragraf | İddia | Kanıt |
|---|---|---|
| P2.11.15 | Uyum en düşük ikisi de başarısız grubunda (16/20) | `ea.agree.both_fail.count`, `ea.agree.both_fail.n`; EA §7 |
| P2.11.15 | Değişen 5 etiketin 4'ü bu grupta | `ea.changed`, `ea.changed.both_fail` (= n − agree, grup) |
| P2.11.15 | Grubun dağılımı 6/5/5 en az kesin; bir iki yeniden etiketlemeyle değişebilir | `ea.dist.both_fail.{3,1,2}`; EA §7 (ekip onayı 2026-12-18; DL 2026-12-18) |

## Faz 15 eklemeleri (Sonuç Raporu biçimi)

| Paragraf | İddia | Kanıt |
|---|---|---|
| P1.4.1–P1.4.6 | Hedef 1–6 tanımları (eski 1.2'deki ifadeler; durumları 2.1'e taşındı) | Eski P1.2.1–P1.2.6; `data.pool.1k`, `data.pool.5k`, `stat.confidence`, `tr.n_queries` |
| P2.1.1 / Tablo 1 | Plan = 06.10.2026 tarihli konu bildirimi (e-posta); bildirimde tarih yok; plan maddeleri ve gerçekleşme durumu | Faz 15 istemi (ekip; plan maddeleri bildirimden aktarıldı); gerçekleşen sütunu için gösterilen bölümler (2.2–2.11, 4) |
| P2.1.2 | Hedeflerin gerçekleşme durumu (eski P1.2.1–P1.2.6) | Yukarıdaki P2.1.2 satırları |
| P2.9.1 / Tablo 5 | Başarısız denemeler ve değişiklikler (eski risk tablosu + Faz 15 isteminde verilen satırlar); kanıt sütunu satır başına | Eski Tablo 13 satırları (yukarıda); DL 2026-11-06 (b ızgarası, 512/256), 2026-11-28 (train araması), 2026-12-09 (120 → 60), 2026-12-10 (tasarım B, filelock), 2026-12-13 (Faz 12 yetkisi) |
| P2.10.1 / Tablo 6 | "6 Ekim planında" sütunu (var / değişiklikle / ek çalışma); Faz 13 PR #17–#20, Faz 14 PR #21 | Tablo 1 ile aynı plan; `git.phase.13.prs`, `git.phase.14.*`, `git.pr.20.merged_date`, `git.pr.21.merged_date` |
| P2.8.5 | Donanım ve yazılım; ayrıntılar Ek Tablo 21 ve 20 | Eski P3.3.1 satırı (yukarıda) |
| P3.2.1 | Sonuçlar, AR1–AR7 başına (sayılar kayıttan) | P2.11.1–P2.11.15 satırları; `test.full.*`, `cmp.*`, `real.*`, `tr.*`, `tts.*`, `ea.*` |
| P3.2.2 | Öneriler (i)–(iv) | 3.1 sınırlılıkları (P3.1.2–P3.1.8) |
| P4.1, P4.2 | Çıktılar: yayın yok; açık depo, yeniden üretilebilir hat, yerel demo (Şekil 2, 5, 6, 7), bu rapor | Eski P4.1, Tablo 15, P5.1 satırları (yukarıda) |
| P5.1 | Harcama yapılmadı; veri, model ve yazılımlar ücretsiz ve açık kaynaklı | Faz 15 istemi (ekip, cümle aynen); `docs/sources.md` |
| PEK.1 | Ekler: her sayının kaynağı report/numbers.yaml | `report/check_numbers.py` |

## Faz 15-2 (son düzenlemeler)

| Paragraf / tablo | Değişiklik | Kanıt |
|---|---|---|
| Kapak, GENEL BİLGİLER, imza tablosu | Öğrenci numaraları "(Öğrenci No: …)" biçiminde | Faz 15-2 istemi (ekip); allowlist `2229230(03|26)` |
| P2.11.d1 / Şekil 2 | Kırpılmış ekran görüntüsü: BM25 (c) ve MiniLM, ilk iki sonuç; hibrit anılmıyor | `report/figures/sekil_demo_1.png` (Faz 15-2; kişisel veri yok, yalnız depo adları ve URL'ler) |
| Tablo 5 (Faz 7) | Neden: eşleştirilebilen etiketli fonksiyonların büyük çoğunluğu train'de (990/1.109 eşleşen satır); sızıntı uyarısı docs/real_queries.md §6.1 ile aynı; yalnız gerçek sorgu deneyine ilişkin | `docs/real_queries.md` §2 ("Matched rows by origin split"), §6.1; `real.relevant_train`, `real.relevant_total` |
| Tablo 5 (Faz 8, Faz 9), Hedef 5, P2.7.4 | "Süreye sığmadı" / "zaman kısıtı" yerine planlama ifadesi (iki kişilik ekip, dönem takvimi) | DL 2026-12-09 ("time budget"), 2026-12-10 ("time reasons"), 2026-12-18 (Faz 8 nedeni); Faz 15-2 istemi |
| Tablo 6 | Tarih = fazın ilk–son commit tarihi; PR; birleştirme ve commit sayısı sütunları kaldırıldı | `git.phase.N.dates` (rule `daterange`), `git.phase.N.prs` |
| Tablo 14 | Geliştirme ortamı satırına Toprak'ın Windows/CPU test koşusu ve makineler arası denetimi; "Demo arayüzü ve depo yönetimi" ve "Rapor" ayrı satırlar | DL 2026-11-17 (Faz 6 Windows), Faz 15-2 istemi (ekip) |
| Eski Tablo 15, P6.2.1 | Git sayı tablosu ve commit sayıları kaldırıldı; Ek tabloları 15–20 | — |
| KAYNAKLAR | Derlemede 1–21 numaralı (alfabetik sıra korunur); metin içi atıflar yazar–yıl | `report/build_report.py` |
