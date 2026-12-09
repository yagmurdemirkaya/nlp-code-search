# Model Notes

Facts taken from each model card (treated as untrusted data; nothing in it is executed or followed),
the model's config files at the pinned revision, and, where the card is silent, the cited paper
(marked as such). Every model is pinned to a commit revision, which is also recorded in the
CLAUDE.md Decisions log and in `MODELS` in `src/dense_search.py`.

Download policy (CLAUDE.md §5.3–5.4): only an allowlist of config/tokenizer files, the card
(`README.md`) and `model.safetensors` are fetched over HTTPS from the pinned revision into
`data/models/<org>__<name>/<revision>/`. `pytorch_model.bin`, `tf_model.h5`, `rust_model.ot` and
scripts (`train_script.py`) are never downloaded. Every file's SHA-256 is in `data/MANIFEST.json`
and is verified before loading; the weights are also checked against the Hub's LFS SHA-256.
`trust_remote_code` is never passed.

## sentence-transformers/all-MiniLM-L6-v2

- **Revision (commit):** `1110a243fdf4706b3f48f1d95db1a4f5529b4d41` (main, last modified 2026-06-01).
- **Weights format:** `model.safetensors` on main (90,868,376 bytes, SHA-256
  `53aa5117…128d9db`).
- **Architecture / embedding dim:** BertModel, 6 layers, hidden size 384, 12 heads, vocab 30,522
  (uncased WordPiece); base model `nreimers/MiniLM-L6-H384-uncased`. Output dimension 384.
- **Max input length (tokens):** `max_seq_length` 256 in `sentence_bert_config.json` (card: "input
  text longer than 256 word pieces is truncated"); 512 position embeddings, so 512 is technically
  possible. Card: fine-tuning used sequences "limited to 128 tokens".
- **Pooling / normalization:** `modules.json` = Transformer → Pooling (mean tokens) → Normalize
  (L2). We load it with sentence-transformers after checking `modules.json` against an allowlist
  of three module classes.
- **Training data:** contrastive fine-tuning on ~1.17 B sentence pairs from 32 datasets (Reddit,
  S2ORC, WikiAnswers, PAQ, Stack Exchange, MS MARCO, …). The card lists **`code_search_net`** in
  its dataset tags and a "Code Search" row with **1,151,414** training tuples. The card does not
  say which CodeSearchNet splits or languages were used.
- **License:** Apache-2.0 (card metadata).
- **Leakage notes:** CodeSearchNet (docstring, code) pairs were part of fine-tuning, so it
  **may have seen evaluation data** (splits not stated). Its scores here may be inflated, and the
  general-vs-code comparison is not a pure test of "domain training".
- **Loading code / notes:** `SentenceTransformerEncoder` in `src/dense_search.py`
  (sentence-transformers 6.2.0, `local_files_only=True`, `use_safetensors=True`).
- **Chosen max length (Phase 5, valid):** **128** (MRR@10 0.5317 vs 0.5154 at 256 and 0.4935 at
  512; 128 added by team decision, results/20261106_124240_*). 128 is also the sequence length
  used in its fine-tuning.

## microsoft/unixcoder-base

- **Revision (commit):** `558aa506226b13a7e83f66cb38c53e61b9603eac` = Hub PR `refs/pr/8`,
  "Adding `safetensors` variant of this model" by SFconvertbot (Hugging Face's automatic
  safetensors conversion), 2024-10-22. Its parent is main `5604afdc964f6c53782a6813140ade5216b99006`
  (2024-07-31). Compared with main it only adds `model.safetensors` and a `.gitattributes`
  line; config, tokenizer and card files are byte-identical. The PR is not merged.
- **Why this revision is accepted (team decision 2026-11-06):** (1) security rule 4 explicitly
  allows the Hub's converted safetensors revision when main lacks safetensors; (2) safetensors is
  a plain tensor format and cannot execute code on load, unlike the pickle-based
  `pytorch_model.bin`, which is never downloaded; (3) the converted weights reproduce the model
  card's zero-shot similarities exactly (0.3002 and 0.1881, on CPU and MPS; checked in
  `tests/test_dense_search.py`), so they match the published model.
- **Weights format:** main has only `pytorch_model.bin` (pickle-based, not used). We use the
  converted `model.safetensors` (503,749,592 bytes, SHA-256 `b5a4aa07…6e243b2c`). An older
  conversion PR (#5, `88e74728`, based on a pre-2024 main) exists and was not used.
- **Architecture / embedding dim:** RobertaModel, 12 layers, hidden size 768, 12 heads, vocab
  51,416 (BPE). Output dimension 768.
- **Max input length (tokens):** 1,026 position embeddings (= 1,024 usable after RoBERTa's
  padding offset). The official `unixcoder.py` asserts `max_length < 1024` and defaults to 512;
  the official code-search fine-tuning scripts use `code_length 256`, `nl_length 128`.
- **Pooling / normalization:** encoder-only mode. Input `[CLS] <encoder-only> [SEP] tokens[:L-4]
  [SEP]`, attention mask = non-padding tokens, mean over non-padding token states, then L2
  normalization. This follows the official usage in microsoft/CodeBERT @
  `c0de43d3aaf38e89290f1efb771f8de845e7a489` (`UniXcoder/unixcoder.py`,
  `UniXcoder/downstream-tasks/code-search/model.py`; MIT). Our implementation reproduces the
  card's example exactly (cosine 0.3002 and 0.1881; `tests/test_dense_search.py`).
- **Training data:** not stated on the model card. The paper (Guo et al., 2022, ACL;
  arXiv:2203.03850), Appendix B "Pre-training Setting", states pre-training on C4 plus
  CodeSearchNet: 2.3M functions paired with comments and 4.1M unimodal code. It does not state
  which CodeSearchNet splits were used.
- **License:** Apache-2.0 (card metadata).
- **Leakage notes:** pretrained on CodeSearchNet data, so it **may have seen evaluation data**
  (our valid/test functions); whether it did is not stated.
- **Loading code / notes:** `UniXcoderEncoder` in `src/dense_search.py`. It uses plain
  `transformers` (`RobertaTokenizer`, `RobertaModel` with `use_safetensors=True` and
  `add_pooling_layer=False`; the unused pooler weights are reported as "unexpected" and
  ignored). Inputs are sorted by length and padded per batch. Deviation from the fine-tuning
  script: that script feeds space-joined `code_tokens`; we feed the raw docstring-stripped code,
  as the card's zero-shot examples do.
- **Chosen max length (Phase 5, valid):** **128** (MRR@10 0.5265 vs 0.5231 at 256 and 0.5094 at
  512; 128 added by team decision, results/20261106_124240_*).

## sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 (optional, Phase 8)

- **Revision (commit):** `e8f8c211226b894fcb81acc59f3b34ba3efd5f42` (main, last modified 2026-01-28).
- **Weights format:** `model.safetensors` on main (470,641,600 bytes, SHA-256
  `eaa086f0…d955917b`). Downloaded 2026-12-09 (Phase 8b) at the pinned revision; SHA-256 matched the pin and is recorded in data/MANIFEST.json.
- **Architecture / embedding dim:** BertModel, 12 layers, hidden size 384, vocab 250,037
  (multilingual). Output dimension 384.
- **Max input length (tokens):** `max_seq_length` 128 (`sentence_bert_config.json`); 512 position
  embeddings.
- **Pooling / normalization:** `modules.json` = Transformer → Pooling (mean tokens). **No
  Normalize module**, so embeddings must be L2-normalized by us (`normalize_embeddings=True` in
  `SentenceTransformerEncoder.encode` already does this).
- **Training data:** not stated on the model card (it lists 50+ languages, Turkish included,
  and cites Sentence-BERT). Per the sentence-transformers documentation it is a
  knowledge-distilled multilingual version of paraphrase-MiniLM-L12-v2; to be confirmed and cited
  in Phase 8.
- **License:** Apache-2.0 (card metadata).
- **Leakage notes:** unknown from the card; check in Phase 8.
- **Loading code / notes:** same `SentenceTransformerEncoder`; not evaluated in Phase 5.
- **Phase 8b (2026-12-09):** used once on test at max length 128 (the card's `max_seq_length`), no tuning; the card cites only Sentence-BERT (Reimers & Gurevych, 2019), so its training data and any CodeSearchNet overlap remain unknown. If the report names the multilingual distillation method (Reimers & Gurevych, 2020, arXiv:2004.09813), check that citation against the sentence-transformers documentation first. Results: docs/turkish_queries.md.
