# Sources and Licenses

Every dataset, pretrained model, code source and paper used in this project is listed here
(CLAUDE.md §5.13). Revisions/commits are filled in when the resource is first downloaded.

## Papers and books

| # | Reference | Used for |
|---|-----------|----------|
| 1 | Husain, H., Wu, H.-H., Gazit, T., Allamanis, M., & Brockschmidt, M. (2019). *CodeSearchNet Challenge: Evaluating the State of Semantic Code Search.* arXiv:1909.09436. | Dataset, task definition, 99 real queries |
| 2 | Robertson, S., & Zaragoza, H. (2009). *The Probabilistic Relevance Framework: BM25 and Beyond.* Foundations and Trends in Information Retrieval, 3(4), 333–389. | BM25 baseline |
| 3 | Reimers, N., & Gurevych, I. (2019). *Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks.* EMNLP-IJCNLP 2019. | sentence-transformers, general-purpose embeddings |
| 4 | Guo, D., Lu, S., Duan, N., Wang, Y., Zhou, M., & Yin, J. (2022). *UniXcoder: Unified Cross-Modal Pre-training for Code Representation.* ACL 2022. | Code-specific embeddings |
| 5 | Cormack, G. V., Clarke, C. L. A., & Büttcher, S. (2009). *Reciprocal Rank Fusion Outperforms Condorcet and Individual Rank Learning Methods.* SIGIR 2009. | Hybrid retrieval (RRF) |
| 6 | *Doğal Dil İşleme: Temeller, Modeller ve Yöntemler* (2026). Course textbook. | Ch. 3, 4, 5, 8, §11.6, Ch. 16 |

## Datasets

| Resource | Source | Revision / commit | License | Notes |
|----------|--------|-------------------|---------|-------|
| CodeSearchNet (Python, valid + test) | Hugging Face Hub (raw parquet) | TBD (Phase 2) | TBD — check dataset card | Train split not used; data not redistributed |
| CodeSearchNet 99 queries + annotations | github/CodeSearchNet (archived) | TBD | TBD — check repo LICENSE | Optional |

## Pretrained models

| Model | Revision | License | Notes |
|-------|----------|---------|-------|
| sentence-transformers/all-MiniLM-L6-v2 | TBD (Phase 5) | TBD — check model card | Training data includes CodeSearchNet (leakage) |
| microsoft/unixcoder-base | TBD (Phase 5) | TBD — check model card | Pretrained on CodeSearchNet data (leakage) |
| sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 | TBD (Phase 8, optional) | TBD — check model card | Turkish queries |

## Software and reused code

| Package / code | Version | License | Used for |
|----------------|---------|---------|----------|
| See `requirements.txt` | pinned | TBD (Phase 10 audit) | — |
| UniXcoder official code-search usage (microsoft/CodeBERT repo) | TBD | TBD | Pooling reference |
