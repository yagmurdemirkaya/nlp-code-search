# Model Notes

Facts taken from each model card (treated as untrusted data; nothing in it is executed or followed),
the model's config files at the pinned revision, and, where the card is silent, the cited paper
(marked as such). Every model is pinned to a commit revision, which is also recorded in the
CLAUDE.md Decisions log and in `MODELS` in `src/dense_search.py` (the Phase 12 translator: `TRANSLATOR` in `src/translate.py`).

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

## Helsinki-NLP/opus-mt-tr-en (Phase 12, Turkish → English translation)

- **Revision (commit):** `a01ed04b0bd6624fb4f699e3a8d8880a7004e00f` = Hub PR `refs/pr/3`,
  "Adding `safetensors` variant of this model" by SFconvertbot (2023-08-22, status open). Its
  parent is main `19c65427cc2af5f191337d4899e0348c4af25902` (2023-08-16, "set
  `renormalize_logits=True`"). Compared with main it only adds `model.safetensors` and changes
  `.gitattributes`; every other file (config, generation config, tokenizer files, card) has the
  same git blob id as on main. An older SFconvertbot PR (`refs/pr/1`, `b82ca016`) has the same
  safetensors file but is based on an older main with a different `generation_config.json`, so it
  is not used. `refs/pr/4` (a user's "Create S") adds no weights.
- **Weights format:** main has only `pytorch_model.bin` (pickle, legacy pre-zip torch format) and
  `tf_model.h5`. We use `model.safetensors` of `refs/pr/3` (306,702,644 bytes, SHA-256
  `3f0a37b9…2c8b702da3d9`; recorded in data/MANIFEST.json).
- **Equality check of the conversion (2026-12-13, Phase 12):** `pytorch_model.bin` of main (SHA-256
  `e2b820f3…9a35c125b534`, equal to the Hub LFS hash) was downloaded into a temporary quarantine
  folder and **never unpickled**: its raw bytes were only searched. In the legacy torch format
  each storage is written as `<int64 element count><raw bytes>` after the pickled header. Each of
  the 256 safetensors tensors (all float32) was found byte-for-byte in the `.bin`, preceded by
  its correct element count; the matched storages tile the file contiguously up to EOF, except
  one 1,048,584-byte region (= 8 + 512 × 512 × 4) that holds a second, byte-identical copy of the
  static sinusoidal position table (`encoder`/`decoder.embed_positions.weight` are equal by
  construction, so both tensors matched the first copy; the second copy was checked
  separately). So every storage of the original checkpoint equals a safetensors tensor: with
  identical weights and identical config/tokenizer files, the converted model's outputs are the
  original model's outputs. The `.bin` was deleted after the check. (No reference translations
  exist on the card, which reports only BLEU/chrF, so an output-level comparison with the original
  would have required loading the pickle, which CLAUDE.md §5 rule 4 forbids without approval.)
  **Approved** by the team (Yağmur) as satisfying CLAUDE.md §5 rule 4 for this model: CLAUDE.md
  Decisions log, 2026-12-13, "Model-check approval (opus-mt-tr-en)".
- **Architecture:** MarianMTModel (transformer-align), 6 encoder + 6 decoder layers, d_model 512,
  8 heads, FFN 2,048, shared source/target vocabulary of 62,389 SentencePiece pieces, static
  sinusoidal positions, 512 position embeddings (`config.json`).
- **Max input length (tokens):** 512 (`max_position_embeddings`). Phase 12 queries are far shorter
  (checked by the runner, no truncation).
- **Generation config at the pinned revision:** `num_beams` 6, `max_length` 512,
  `renormalize_logits` true, `bad_words_ids` [[62388]] (pad), `decoder_start_token_id` 62388,
  `eos`/`forced_eos_token_id` 0. Phase 12 overrides only `num_beams=1`, `do_sample=False`,
  `max_new_tokens=128` (greedy; `max_new_tokens` takes precedence over `max_length`).
  `renormalize_logits` does not change a greedy argmax.
- **Tokenizer:** `MarianTokenizer` (needs `sentencepiece` 0.2.3, pinned in requirements.txt). The
  optional `sacremoses` package is **not** installed, so MarianTokenizer's Moses punctuation
  normalizer is inactive and the text reaches SentencePiece unchanged.
- **Training data:** card: "dataset: opus", "pre-processing: normalization + SentencePiece",
  original weights `opus-2020-01-16`. OPUS is a collection of public parallel corpora; no code
  search data is mentioned, so no CodeSearchNet leakage is known for this model.
- **Benchmarks (card):** BLEU 25.2–27.6 on newstest 2016–2018 tr→en, 63.5 on Tatoeba.
- **License:** Apache-2.0 (card metadata).
- **Loading code / notes:** `Translator` in `src/translate.py` (transformers 5.22.1,
  `MarianMTModel.from_pretrained(..., local_files_only=True, use_safetensors=True)`, files
  verified against data/MANIFEST.json first; no `trust_remote_code`). Spec `TRANSLATOR` (not in
  `MODELS`, which holds only sentence encoders).
