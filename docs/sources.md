# Sources and Licenses

Every dataset, pretrained model, code source and paper used in this project is listed here
(CLAUDE.md §5.13). Revisions/commits are filled in when the resource is first downloaded.

## Papers and books

| # | Reference | Used for |
|---|-----------|----------|
| 1 | Husain, H., Wu, H.-H., Gazit, T., Allamanis, M., & Brockschmidt, M. (2019). *CodeSearchNet Challenge: Evaluating the State of Semantic Code Search.* arXiv:1909.09436. | Dataset, task definition, 99 real queries |
| 2 | Robertson, S., & Zaragoza, H. (2009). *The Probabilistic Relevance Framework: BM25 and Beyond.* Foundations and Trends in Information Retrieval, 3(4), 333–389. | BM25 baseline |
| 3 | Reimers, N., & Gurevych, I. (2019). *Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks.* EMNLP-IJCNLP 2019. | sentence-transformers, general-purpose embeddings |
| 4 | Guo, D., Lu, S., Duan, N., Wang, Y., Zhou, M., & Yin, J. (2022). *UniXcoder: Unified Cross-Modal Pre-training for Code Representation.* ACL 2022. arXiv:2203.03850. | Code-specific embeddings; pre-training data (Appendix B "Pre-training Setting": C4 + CodeSearchNet) |
| 5 | Cormack, G. V., Clarke, C. L. A., & Büttcher, S. (2009). *Reciprocal Rank Fusion Outperforms Condorcet and Individual Rank Learning Methods.* SIGIR 2009. | Hybrid retrieval (RRF) |
| 6 | *Doğal Dil İşleme: Temeller, Modeller ve Yöntemler* (2026). Course textbook. | Ch. 3, 4, 5, 8, §11.6, Ch. 16 |
| 7 | Lù, X. H. (2024). *BM25S: Orders of magnitude faster lexical search via eager sparse scoring.* arXiv:2407.03618. | BM25 cross-check library |
| 8 | Kamphuis, C., de Vries, A. P., Boytsov, L., & Lin, J. (2020). *Which BM25 Do You Mean? A Large-Scale Reproducibility Study of Scoring Variants.* ECIR 2020. | BM25 IDF variants (robertson, lucene, atire) |
| 9 | Tiedemann, J., & Thottingal, S. (2020). OPUS-MT – Building open translation services for the World. In Proceedings of the 22nd Annual Conference of the European Association for Machine Translation (pp. 479–480). Lisboa, Portugal: European Association for Machine Translation. https://aclanthology.org/2020.eamt-1.61 | opus-mt-tr-en (Phase 12). The model card cites no paper; this is the OPUS-MT project's own citation. No DOI exists. **Human-verified against ACL Anthology on 2026-12-13.** |

## Datasets

| Resource | Source | Revision / commit | License | Notes |
|----------|--------|-------------------|---------|-------|
| CodeSearchNet (Python, valid + test) | Hugging Face Hub `code-search-net/code_search_net`, files `python/validation-00000-of-00001.parquet`, `python/test-00000-of-00001.parquet` (+ `README.md` card) | `bd0cf261e357a3eb5c8fba490d23ec1a1cd59555` (main, 2026-02-23) | `other` — see terms below | Train split not used or downloaded; data not redistributed; SHA-256 in data/MANIFEST.json |
| CodeSearchNet (Python, train — lookup only) | Hugging Face Hub `code-search-net/code_search_net`, `python/train-00000-of-00001.parquet` (SHA-256 `ad9e3a4a…b9fed`) | `bd0cf261e357a3eb5c8fba490d23ec1a1cd59555` | `other` — same terms as above | Phase 7 only, deliberate logged exception to CLAUDE.md §2: downloaded to a temporary directory and deleted; only the 461 rows whose URL is annotated in the 99 real queries are kept (data/interim/train_annotated.parquet). Nothing is trained or tuned on it |
| CodeSearchNet 99 queries + relevance annotations | github/CodeSearchNet (archived), `resources/queries.csv`, `resources/annotationStore.csv` | `106e827405c968597da938f6b373d30183918869` (master HEAD, 2022-01-31) | MIT (repository LICENSE) | Phase 7; git blob ids checked, SHA-256 in data/MANIFEST.json; CSVs parsed as plain text only; not redistributed. Grade aggregation (mean) follows `src/relevanceeval.py` of the same commit (read, not executed or copied) |

### CodeSearchNet license and terms

- Hugging Face dataset card (`README.md` @ `bd0cf26`): license field `other`. Licensing section: each
  example is extracted from a GitHub repository with its own license, and per-example license
  information is not included; users must determine the license of the code themselves.
- Consequences for this project: the data is used for non-commercial academic research only, is not
  committed or redistributed (scripts download it from the pinned revision), and only short,
  `mask_pii`-filtered excerpts are quoted in docs and the report, always with repository and path.
  The Phase 9a error-analysis cases (results/error_analysis.csv, results/error_analysis_cases.md:
  full functions) are gitignored and shared only between the two team members (Decisions log
  2026-12-09).
- Citation: Husain et al. (2019), reference 1 above. Original data: https://github.com/github/CodeSearchNet
  (archived) and https://doi.org/10.5281/zenodo.7908468 (links from the card; not downloaded).
- The github/CodeSearchNet repository (code + 99 queries + annotations) is MIT-licensed (checked
  at commit `106e8274`, Phase 7). The annotated functions themselves keep their source repositories'
  licenses.

## Pretrained models

| Model | Revision | License | Notes |
|-------|----------|---------|-------|
| sentence-transformers/all-MiniLM-L6-v2 | `1110a243fdf4706b3f48f1d95db1a4f5529b4d41` (main) | Apache-2.0 (card) | Training data includes CodeSearchNet (1,151,414 pairs per card; splits not stated, may have seen evaluation data); safetensors on main |
| microsoft/unixcoder-base | `558aa506226b13a7e83f66cb38c53e61b9603eac` (`refs/pr/8`, SFconvertbot safetensors conversion of main `5604afdc`) | Apache-2.0 (card) | Pre-trained on C4 + CodeSearchNet (2.3M functions with comments, 4.1M unimodal code; Guo et al., 2022, Appendix B) — splits not stated, so it may have seen evaluation data; main has only pickle `.bin` |
| sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 | `e8f8c211226b894fcb81acc59f3b34ba3efd5f42` (main) | Apache-2.0 (card) | Turkish queries (Phase 8b); safetensors weights downloaded 2026-12-09, SHA-256 verified; training data not stated on the card |
| Helsinki-NLP/opus-mt-tr-en (MarianMT; Tiedemann & Thottingal, 2020) | `a01ed04b0bd6624fb4f699e3a8d8880a7004e00f` (`refs/pr/3`, SFconvertbot safetensors conversion of main `19c65427`) | Apache-2.0 (card) | Phase 12 translate-then-search (Turkish → English). Trained on OPUS parallel data (card: "dataset: opus"); main has only pickle `.bin` / `tf_model.h5`; converted tensors checked byte-identical to main's `.bin` storages (docs/model_notes.md) |

Details (architecture, max length, pooling, training data) are in `docs/model_notes.md`.

## Software and reused code

| Package / code | Version | License | Used for |
|----------------|---------|---------|----------|
| numpy | 2.4.6 | BSD-3-Clause (bundled parts: 0BSD, MIT, Zlib, CC0-1.0) | Arrays, dense search |
| scipy | 1.17.1 | BSD-3-Clause | Sparse BM25 matrices |
| pandas | 3.1.1 | BSD-3-Clause | Tables |
| pyarrow | 26.0.1 | Apache-2.0 | Parquet I/O |
| huggingface_hub | 2.4.0 | Apache-2.0 | Pinned downloads of data and model files |
| torch | 2.15.0 | Package metadata: Apache-2.0 AND BSD-2/3-Clause AND MIT AND others (bundled components) | Model inference |
| transformers | 5.22.1 | Apache-2.0 | UniXcoder (RobertaModel), tokenizers |
| safetensors | 0.8.0 | Apache-2.0 | Weight loading (no pickle) |
| sentencepiece | 0.2.3 | Apache-2.0 | MarianTokenizer of opus-mt-tr-en (Phase 12) |
| matplotlib | 3.11.2 | Matplotlib license (PSF-based) | Figures |
| tqdm | 4.70.1 | MPL-2.0 AND MIT | Progress bars |
| streamlit | 1.66.1 | Apache-2.0 | Demo app (app/demo.py) |
| pytest / ruff / pip-audit (dev) | 9.2.0 / 0.17.4 / 2.10.1 | MIT / MIT / Apache-2.0 | Tests, lint, dependency audit |

Licenses above are read from each installed package's metadata (`License-Expression`, `License` or
classifiers) in Phase 10; transitive packages are pinned in `requirements-lock.txt` and not listed.
| UniXcoder official usage: microsoft/CodeBERT `UniXcoder/unixcoder.py`, `UniXcoder/downstream-tasks/code-search/model.py` (https://github.com/microsoft/CodeBERT) | commit `c0de43d3aaf38e89290f1efb771f8de845e7a489` | MIT | Encoder-only input format and mean pooling, re-implemented (not copied) in `src/dense_search.py` `UniXcoderEncoder` |
| sentence-transformers (Reimers & Gurevych, 2019; https://github.com/UKPLab/sentence-transformers) | 6.2.0 | Apache-2.0 | Loading and encoding all-MiniLM-L6-v2 |
| bm25s (Lù, 2024; https://github.com/xhluca/bm25s) | 0.3.16 | MIT | Cross-check of our BM25 scores only (Phase 4); not used for reported runs |
| Apache Lucene `EnglishAnalyzer.ENGLISH_STOP_WORDS_SET` (33 English stopwords) | list unchanged across Lucene versions; checked equal to `bm25s.stopwords.STOPWORDS_EN` 0.3.16 | Apache-2.0 | Stopword list copied into `src/tokenize_code.py` (variant c) |
| Python standard library `keyword.kwlist` | Python 3.11 | PSF-2.0 | Python keyword list (variant c) |
