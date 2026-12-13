# Kaynakça adayları (Faz 13a)

Biçim: şablondaki kaynak biçimi — `Soyad, A., Soyad, B. Yıl. "Başlık", Yayın, cilt(sayı), sayfa. DOI: …`. Rapordaki KAYNAKLAR bölümüne yalnız metinde atıf yapılan girdiler alınır; liste yazar soyadına göre alfabetik sıralanır.

**Durum sütunu**

- `verified`: `docs/sources.md`'de insan tarafından doğrulandığı açıkça yazılı (şu an yalnız OPUS-MT; 13 Aralık 2026).
- `TO VERIFY`: yazar / başlık / yayın bilgisi depodaki belgelerden ya da yaygın bilinen künyeden alındı, ama hiçbir ekip üyesi yayıncı sayfasıyla karşılaştırmadı. DOI ve sayfa numaraları "aday" olarak verildiyse yine doğrulanmalıdır. Emin olunmayan DOI / sayfa yerine `TO VERIFY` yazıldı.
- Kaynak sütunu: girdinin depoda geçtiği yer (`docs/sources.md` = S, `docs/report_pack/references.md` = P, `docs/model_notes.md` = M) ya da "yeni" (rapor planı için eklendi).

Not: `docs/report_pack/references.md` (Faz 11) APA 7 biçimindedir ve DOI / sayfa bilgileri orada da doğrulanmamış olarak işaretlidir. Bu dosya onun yerine geçer; çelişki varsa bu dosya ve doğrulama sonrası durum esas alınır.

## A. Makaleler ve kitaplar

| # | Girdi (şablon biçimi) | Durum | Kaynak | Raporda nerede |
|---|---|---|---|---|
| 1 | Cohen, J. 1960. "A coefficient of agreement for nominal scales", Educational and Psychological Measurement, 20(1), 37–46. DOI: 10.1177/001316446002000104 (aday) | TO VERIFY | yeni | 2.6, 2.8 (kappa) |
| 2 | Cormack, G. V., Clarke, C. L. A., Büttcher, S. 2009. "Reciprocal rank fusion outperforms Condorcet and individual rank learning methods", Proceedings of the 32nd International ACM SIGIR Conference on Research and Development in Information Retrieval, 758–759. DOI: 10.1145/1571941.1572114 (aday) | TO VERIFY | S, P | 2.3 (RRF) |
| 3 | [Ders kitabı] *Doğal Dil İşleme: Temeller, Modeller ve Yöntemler*. 2026. [KÜNYE HOCAYA SORULACAK] | TO VERIFY | S, P | 1.1, 2.2–2.4, 2.8 |
| 4 | Efron, B., Tibshirani, R. J. 1993. "An Introduction to the Bootstrap", Chapman & Hall/CRC, New York. DOI: TO VERIFY | TO VERIFY | yeni | 2.4 (bootstrap GA) |
| 5 | Feng, Z., Guo, D., Tang, D., Duan, N., Feng, X., Gong, M., Shou, L., Qin, B., Liu, T., Jiang, D., Zhou, M. 2020. "CodeBERT: A pre-trained model for programming and natural languages", Findings of the Association for Computational Linguistics: EMNLP 2020, 1536–1547. DOI: 10.18653/v1/2020.findings-emnlp.139 (aday) | TO VERIFY | yeni (UniXcoder'ın resmî kodu CodeBERT deposunda; S'de depo olarak var) | 1.1 (ilgili çalışmalar) |
| 6 | Guo, D., Lu, S., Duan, N., Wang, Y., Zhou, M., Yin, J. 2022. "UniXcoder: Unified cross-modal pre-training for code representation", Proceedings of the 60th Annual Meeting of the Association for Computational Linguistics (Volume 1: Long Papers), 7212–7225. DOI: 10.18653/v1/2022.acl-long.499 (aday) | TO VERIFY | S, P, M | 2.3, 2.9 (Ek B: ön eğitim verisi C4 + CodeSearchNet) |
| 7 | Husain, H., Wu, H.-H., Gazit, T., Allamanis, M., Brockschmidt, M. 2019. "CodeSearchNet challenge: Evaluating the state of semantic code search", arXiv:1909.09436. DOI: 10.48550/arXiv.1909.09436 (aday) | TO VERIFY | S, P | 1.1, 2.2, 2.6 |
| 8 | Järvelin, K., Kekäläinen, J. 2002. "Cumulated gain-based evaluation of IR techniques", ACM Transactions on Information Systems, 20(4), 422–446. DOI: 10.1145/582415.582418 (aday) | TO VERIFY | yeni | 2.4 (nDCG@10, gerçek sorgular) |
| 9 | Kamphuis, C., de Vries, A. P., Boytsov, L., Lin, J. 2020. "Which BM25 do you mean? A large-scale reproducibility study of scoring variants", Advances in Information Retrieval (ECIR 2020), Lecture Notes in Computer Science, 12036, 28–34. DOI: 10.1007/978-3-030-45442-5_4 (aday) | TO VERIFY | S, P | 2.3, 2.5 (IDF türleri) |
| 10 | Lù, X. H. 2024. "BM25S: Orders of magnitude faster lexical search via eager sparse scoring", arXiv:2407.03618. DOI: TO VERIFY | TO VERIFY | S, P | 2.3 (çapraz kontrol) |
| 11 | McNemar, Q. 1947. "Note on the sampling error of the difference between correlated proportions or percentages", Psychometrika, 12(2), 153–157. DOI: 10.1007/BF02295996 (aday) | TO VERIFY | yeni | 2.4 |
| 12 | Reimers, N., Gurevych, I. 2019. "Sentence-BERT: Sentence embeddings using Siamese BERT-networks", Proceedings of EMNLP-IJCNLP 2019, 3982–3992. DOI: 10.18653/v1/D19-1410 (aday) | TO VERIFY | S, P | 2.3 |
| 13 | Reimers, N., Gurevych, I. 2020. "Making monolingual sentence embeddings multilingual using knowledge distillation", Proceedings of EMNLP 2020, 4512–4525. DOI: 10.18653/v1/2020.emnlp-main.365 (aday) | TO VERIFY — ayrıca çok dilli modelle bağı kontrol edilmeli (`docs/model_notes.md` notu; model kartı yalnız 2019 makalesini gösteriyor) | P, M | 2.6 (çok dilli MiniLM) |
| 14 | Robertson, S., Zaragoza, H. 2009. "The probabilistic relevance framework: BM25 and beyond", Foundations and Trends in Information Retrieval, 3(4), 333–389. DOI: 10.1561/1500000019 (aday) | TO VERIFY | S, P | 1.1, 2.3 |
| 15 | Smucker, M. D., Allan, J., Carterette, B. 2007. "A comparison of statistical significance tests for information retrieval evaluation", Proceedings of the 16th ACM Conference on Information and Knowledge Management (CIKM 2007), 623–632. DOI: 10.1145/1321440.1321528 (aday) | TO VERIFY | yeni | 2.4 (bilgi erişiminde bootstrap / eşleştirilmiş test) |
| 16 | Tiedemann, J., Thottingal, S. 2020. "OPUS-MT – Building open translation services for the World", Proceedings of the 22nd Annual Conference of the European Association for Machine Translation, 479–480. DOI yok; https://aclanthology.org/2020.eamt-1.61 | verified (ACL Anthology, 13 Aralık 2026) | S, P | 2.6 (çeviri-sonra-arama) |
| 17 | Wang, W., Wei, F., Dong, L., Bao, H., Yang, N., Zhou, M. 2020. "MiniLM: Deep self-attention distillation for task-agnostic compression of pre-trained transformers", Advances in Neural Information Processing Systems 33 (NeurIPS 2020), 5776–5788. DOI: TO VERIFY | TO VERIFY | P (öneri) | 2.3 (MiniLM mimarisi anılırsa) |
| 18 | Wolf, T. ve ark. 2020. "Transformers: State-of-the-art natural language processing", Proceedings of EMNLP 2020: System Demonstrations, 38–45. DOI: 10.18653/v1/2020.emnlp-demos.6 (aday) | TO VERIFY | yeni | 2.3 / 2.7 (yazılım) — isteğe bağlı |
| 19 | Lu, S. ve ark. 2021. "CodeXGLUE: A machine learning benchmark dataset for code understanding and generation", arXiv:2102.04664. DOI: TO VERIFY | TO VERIFY — **projede kullanılmadı**; yalnız ilgili çalışma olarak anılırsa eklenmeli | yeni | 1.1 (isteğe bağlı) |

## B. Veri kümeleri

| # | Girdi | Durum | Kaynak |
|---|---|---|---|
| 20 | Husain, H., Wu, H.-H., Gazit, T., Allamanis, M., Brockschmidt, M. 2019. "CodeSearchNet" (Python; valid ve test dosyaları; Faz 7'de train yalnız arama için) [Veri kümesi], Hugging Face Hub `code-search-net/code_search_net`, revizyon {{num:data.revision_full}}. Lisans alanı "other" (her örnek kendi deposunun lisansını taşır). Erişim: 5 Kasım 2026. | TO VERIFY (künye; revizyon numbers.yaml ile denetleniyor) | S, P |
| 21 | GitHub. 2019. "CodeSearchNet: 99 doğal dil sorgusu ve ilgililik etiketleri" (`resources/queries.csv`, `resources/annotationStore.csv`) [Veri kümesi], github/CodeSearchNet, commit {{num:real.commit_full}}, MIT. Erişim: 28 Kasım 2026. | TO VERIFY | S, P |

## C. Önceden eğitilmiş modeller

| # | Girdi | Durum | Kaynak |
|---|---|---|---|
| 22 | sentence-transformers. [Yıl TO VERIFY]. "all-MiniLM-L6-v2" [Model], Hugging Face Hub, revizyon {{num:model.minilm.revision_full}}, Apache-2.0. Model kartına göre eğitim verisinde CodeSearchNet var. | TO VERIFY (yıl) | S, P, M |
| 23 | Microsoft. [Yıl TO VERIFY]. "unixcoder-base" [Model], Hugging Face Hub, revizyon {{num:model.unixcoder.revision_full}} (`refs/pr/8`, main {{num:model.unixcoder.main_parent}}'in safetensors dönüşümü), Apache-2.0. | TO VERIFY (yıl) | S, P, M |
| 24 | sentence-transformers. [Yıl TO VERIFY]. "paraphrase-multilingual-MiniLM-L12-v2" [Model], Hugging Face Hub, revizyon {{num:model.multilingual.revision_full}}, Apache-2.0. | TO VERIFY (yıl) | S, P, M |
| 25 | Helsinki-NLP. [Yıl TO VERIFY]. "opus-mt-tr-en" [Model], Hugging Face Hub, revizyon {{num:tts.model_revision_full}} (`refs/pr/3`, safetensors dönüşümü), Apache-2.0. | TO VERIFY (yıl) | S, P, M |

## D. Yazılım ve yeniden kullanılan kod

| # | Girdi | Durum | Kaynak |
|---|---|---|---|
| 26 | Microsoft. [Yıl TO VERIFY]. "CodeBERT deposu: UniXcoder `unixcoder.py` ve `downstream-tasks/code-search/model.py`" [Kaynak kod], commit {{num:model.codebert.commit}}, MIT. Yalnız girdi biçimi ve ortalama havuzlama yeniden yazıldı (kopyalanmadı). | TO VERIFY (yıl) | S, P |
| 27 | Apache Software Foundation. t.y. "Apache Lucene `EnglishAnalyzer.ENGLISH_STOP_WORDS_SET`" [Yazılım], Apache-2.0. Durak sözcük listesi `src/tokenize_code.py`'ye kopyalandı. | TO VERIFY | S, P |
| 28 | Lù, X. H. 2024. "bm25s" (sürüm {{num:repro.version.bm25s}}) [Yazılım], MIT. Yalnız çapraz kontrol. | TO VERIFY | S, P |
| 29 | Reimers, N., Gurevych, I. 2019. "sentence-transformers" (sürüm {{num:repro.version.sentence-transformers}}) [Yazılım], Apache-2.0. | TO VERIFY | S, P |
| 30 | Diğer paketler (sürümler `requirements-lock.txt`, lisanslar `docs/sources.md`): torch {{num:repro.version.torch}}, transformers {{num:repro.version.transformers}}, numpy {{num:repro.version.numpy}}, scipy {{num:repro.version.scipy}}, sentencepiece {{num:repro.version.sentencepiece}}, streamlit {{num:repro.version.streamlit}} — kaynakça yerine Ek'teki yazılım tablosunda verilmesi önerilir. | — | S |

## E. Açık noktalar (ekip)

1. Ders kitabının künyesi: [KÜNYE HOCAYA SORULACAK].
2. Her `TO VERIFY` girdisinde DOI, cilt, sayı ve sayfa yayıncı sayfasından kontrol edilmeli; kontrol eden kişi ve tarih `docs/sources.md`'ye OPUS-MT satırındaki gibi yazılmalı (bu dosyadaki durum ancak o zaman `verified` yapılır).
3. Reimers & Gurevych (2020) ile çok dilli modelin bağı (girdi 13).
4. Model girdilerinin yılı (Hub sayfaları yayın yılı vermiyor).
5. CodeXGLUE (19), Transformers (18) ve MiniLM (17) yalnız metinde anılırsa eklenmeli.
6. Bu dosyadaki `{{num:…}}` değerleri rapora taşındığında `report/numbers.yaml` üzerinden denetlenir (bu dosyanın kendisi denetlenmez).
