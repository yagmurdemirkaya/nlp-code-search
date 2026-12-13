# Translate-then-search for Turkish queries (Phase 12)

**Status: pre-registered protocol.** This section was committed alone ("Phase 12: pre-register
translate-then-search protocol") **before any evaluation**: no translation of the 100 queries had
been produced and no metric computed. Nothing in §1–§7 changes after results are seen; any
deviation is recorded in §9 with its reason. Results are added below §8 after the run.

## 1. Question

Phase 8b showed a large loss for Turkish queries: the best Turkish MRR@10 was 0.175
(multilingual MiniLM) against 0.535 for MiniLM on the same queries in English
(docs/turkish_queries.md). This add-on experiment measures one simple fix: translate the Turkish
query to English with a local machine-translation model, then search with the existing frozen
English pipelines. It answers an open question from Phase 8; it changes no earlier result, data
file or decision.

## 2. Input

- The same 100 Turkish queries as Phase 8b: column `query_tr` of `results/turkish_queries.csv`
  (SHA-256 `bb982a4a…88f266a0dd`; AI-drafted, human post-edited, code-mixed), the same 100 ids in
  the same order (`results/20261128_230506_turkish_queries_sample.json`). No edits.
- `query_en` of the same file = the original English query (the processed docstring summary).
- The runner checks the CSV SHA-256, the ids and their order, and that `query_en` equals the
  processed test query (as Phase 8b did).

## 3. Translation (fixed)

| Item | Value |
|---|---|
| Model | Helsinki-NLP/opus-mt-tr-en @ `a01ed04b0bd6624fb4f699e3a8d8880a7004e00f` (`refs/pr/3`, safetensors; docs/model_notes.md) |
| Loading | `MarianTokenizer` + `MarianMTModel` from the verified local files, `use_safetensors=True`, no `trust_remote_code` |
| Decoding | greedy: `num_beams=1`, `do_sample=False`, `max_new_tokens=128`; all other generation settings from the pinned `generation_config.json` |
| Batching / device | one query per call (no padding), CPU |
| Input text | `query_tr` exactly as stored: no preprocessing, no protection of code terms (`sacremoses` is not installed, so MarianTokenizer's optional punctuation normalizer is inactive) |
| Output | `skip_special_tokens=True` decode, used as-is as the English query (`query_tr2en`) |
| File | `results/translations_tr_en.csv` with columns `id, query_en_original, query_tr, query_tr2en` (the same 100 docstring excerpts as `results/turkish_queries.csv`, a documented exception to §2 of CLAUDE.md) |

The runner records the input token lengths (to show that nothing is truncated), the model
revision, decoding settings, package versions and runtime.

## 4. Retrieval (fixed; exactly the frozen setups, nothing re-tuned)

- **Pool:** the full test pool (19,647 docstring-stripped functions), as in Phase 8b. The correct
  answer is the query's own function; pessimistic ties (rank = 1 + number of other candidates
  with score ≥ the correct one; CLAUDE.md §3 rules 4–5).
- **Methods:**
  1. BM25 c: tokenization c, robertson IDF, k1 1.5, b 1.0;
  2. MiniLM: all-MiniLM-L6-v2 @ `1110a243`, max length 128;
  3. UniXcoder: unixcoder-base @ `558aa506`, max length 128, encoder-only, mean pooling;
  4. Hybrid: RRF of BM25 c and MiniLM, c = 2, each input list cut at depth 100 by pessimistic
     rank, missing documents contribute 0, fused ties pessimistic (Phase 7 rules, `src/hybrid.py`).
     If a query has no BM25 in-vocabulary term, every BM25 score is 0, the whole pool is one tie
     group straddling the cut, so the BM25 list is empty and the hybrid uses only MiniLM's list
     (a direct consequence of the Phase 7 rules, not a new rule).
  5. Reference only: multilingual MiniLM (paraphrase-multilingual-MiniLM-L12-v2 @ `e8f8c211`,
     max length 128) on direct TR, Phase 8b's best Turkish result.
- **Conditions:** each of methods 1–4 is run with three query texts: `en` (`query_en`), `tr`
  (direct `query_tr`) and `tr2en` (`query_tr2en`). Method 5 is run on `tr` only.
- Document embeddings come from the existing verified test-pool caches (128 tokens); dense
  queries are encoded with the same encoders and settings as Phase 8b (dense device: MPS if
  available, else CPU).
- **Agreement checks (not part of the question):** the recomputed `en` and `tr` ranks of BM25 c,
  MiniLM, UniXcoder and the multilingual `tr` ranks are compared with the Phase 8b per-query
  ranks (`results/20261209_214521_turkish_test_*`); the hybrid `en` ranks with the Phase 7
  per-query ranks (`results/20261128_223226_hybrid_test_full_rrf_c-2.json`). Phase 8b had no hybrid, so
  the hybrid `en`/`tr` ranks are new. All comparisons use the ranks computed in this run; any
  disagreement with the stored ranks is reported, not hidden.

## 5. Metrics and comparisons (fixed)

- **Metrics:** MRR@10 (primary), Recall@1, Recall@5, Recall@10.
- **Comparisons** (A − B, per method 1–4):
  - (a) `tr2en − tr`: does translation help?
  - (b) `tr2en − en`: how far is translated Turkish from the original English?
  - (c) **best translated-TR method − multilingual MiniLM on `tr`**. "Best" = the method among 1–4
    with the highest `tr2en` MRR@10; on an exact tie, the first in the order BM25 c, MiniLM,
    UniXcoder, Hybrid. This picks a comparison, not a parameter; because the winner is chosen on
    the same 100 queries, its CI is somewhat optimistic, and the doc says so.
- **Statistics:** paired bootstrap 95% percentile CI of the mean per-query difference
  (`src.evaluate.paired_bootstrap_ci`, 1,000 resamples over the 100 queries, seed 42) for MRR@10,
  Recall@1, Recall@5 and Recall@10 (same seed for each); exact McNemar (`src.evaluate.mcnemar_exact`)
  on hit@10. 9 comparisons, no multiple-comparison correction: with n = 100 the results are
  reported as tendencies.
- **Gap closed** (descriptive, per method 1–4): (M(`tr2en`) − M(`tr`)) / (M(`en`) − M(`tr`)) for
  M = MRR@10 (primary) and Recall@10. Undefined (reported as "n/a") when M(`en`) − M(`tr`) ≤ 0.
  1 = translation reaches the English score; > 1 = beyond it; < 0 = translation hurts.
- **No parameter is selected on these 100 queries.**

## 6. Diagnostics (descriptive only, fixed before any translation was seen)

Tokens for the diagnostics (`diag_tokens`): replace `İ` with `i`, casefold, delete an apostrophe
(`'` or `’`) between word characters together with the word characters after it (Turkish suffix:
`key'in` → `key`; also English `file's` → `file`), then take runs of Unicode word characters
(`\w+`). The set of distinct tokens is used.

1. **Code/English-term preservation.** The kept English/code terms of a query are the distinct
   tokens of `query_tr` that also occur in `query_en` (e.g. `json`, `url`, `dict`, identifiers,
   numbers). A term *survives* if it is a token of `query_tr2en`; otherwise it was lost or
   altered. Per query with ≥ 1 kept term: share surviving. Reported: number of queries with ≥ 1
   kept term, mean share over them, total terms / surviving terms, and the number of queries
   with at least one term lost or altered. (Limitation: a Turkish word spelled like an English
   word in `query_en` would also count; the 100 queries are short, so this is rare.)
2. **Surface similarity.** Jaccard of the token sets of `query_tr2en` and `query_en`; as a
   reference, also Jaccard of `query_tr` and `query_en`. Reported as a distribution: mean, median,
   quartiles, min, max, number of queries with Jaccard = 1 and with Jaccard ≥ 0.5. Higher overlap
   = more round-trip advantage (see §7).
3. **Examples (rule fixed now):** MiniLM rank change Δ = rank(`tr`) − rank(`tr2en`) on the full,
   uncapped pessimistic ranks. The 5 queries with the largest Δ > 0 (improvements) and the 5 with
   the most negative Δ < 0 (drops); ties → lower id first; if fewer than 5 queries improve (or
   drop), fewer are shown. Shown: id, source repository URL (attribution), `query_en`,
   `query_tr`, `query_tr2en` (all passed through `mask_pii`), and the MiniLM ranks for `en`, `tr`,
   `tr2en`. No code is shown (if code were ever shown, it would go through `mask_pii`).

## 7. Limitations (known before the run)

- **Round-trip advantage.** The Turkish queries were themselves translated (AI-drafted, human
  post-edited) from the English docstrings. Translating them back may land unusually close to
  the original wording, which the English pipelines (and the dense models, which may have seen
  CodeSearchNet) reward. Translated-TR results are therefore an **optimistic upper bound** for
  real Turkish user queries; the Jaccard numbers of §6.2 are the evidence for how close the
  round trip lands.
- **n = 100:** results are trends with wide CIs; 9 comparisons without correction.
- **Leakage:** MiniLM and UniXcoder may have seen CodeSearchNet in training (Decisions log
  2026-11-06), which can inflate every English-query score, including `tr2en`.
- One MT model, one decoding setting, one Turkish wording per query; the queries are a
  plain-language sample (Phase 8a excluded code-shaped queries) and code-mixed.

## 8. Authorization and run

The evaluation reads the test split. Per CLAUDE.md §2 it runs only as a FINAL TEST RUN, once,
with `--final-test-run` (the runner refuses otherwise):

    .venv/bin/python -m src.translate_then_search --final-test-run

Outputs: `results/translations_tr_en.csv`, `results/<ts>_translate_then_search_*.json`
(per-condition results with per-query ranks, summary), a per-query CSV and a markdown table.
