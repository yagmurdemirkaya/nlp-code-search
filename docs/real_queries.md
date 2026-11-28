# Real queries: the 99 CodeSearchNet queries with human relevance judgments

Phase 7 (2). All numbers come from `results/20261128_223614_real_queries_test.json`, written by
`.venv/bin/python -m src.real_queries --final-test-run`. The run belongs to the Phase 7 FINAL
TEST RUN that the Phase 7 prompt authorized. No setting was chosen on these results. The hybrid's
c = 2 was chosen on valid only (`results/20261128_223152_hybrid_valid_summary.json`).

## 1. What this check is

Our main experiments use the first docstring paragraph as the query and the function itself as
its only correct answer. That is a convenient proxy, but nobody types a docstring into a search
box. CodeSearchNet (Husain et al., 2019) also published 99 real search queries (taken from Bing
query logs). Annotators graded candidate functions for those queries from 0 (irrelevant) to 3
(exact match). This check runs our four frozen methods on those queries and asks:

- does the ranking of the methods on docstring queries still hold for short, real queries?
- what can it tell us about leakage (models that may have seen the data in training)?

## 2. Data and matching

| Item | Value |
|---|---|
| Source | github/CodeSearchNet (archived, MIT) @ `106e827405c968597da938f6b373d30183918869`: `resources/queries.csv`, `resources/annotationStore.csv` (git blob ids checked, SHA-256 in data/MANIFEST.json, parsed as plain text) |
| Python annotation rows | 2,079 (99 queries, 974 distinct function URLs, 989 query–function pairs) |
| Matched by exact URL in our valid + test | 119 rows (5.7%): too few, so the train split was used for lookup only (see below) |
| Matched in valid + test + train lookup | **1,109 rows (53.3%)**; 515 of 974 URLs; 521 query–function pairs |
| Matched rows by origin split | train 990, test 74, valid 45 |

**Train split = lookup only.** This is a deliberate, logged exception to CLAUDE.md §2 (Decisions
log 2026-11-28):

- the pinned train parquet (SHA-256 `ad9e3a4a…b9fed`) was downloaded to a temporary directory,
  checked against that hash, and deleted;
- only the 461 rows whose URL appears in the annotations were kept;
- nothing is trained or tuned on these rows. They are only extra documents in the pool.

**Where the other 47% are.** They match no row in any of the three splits, not even by file. The
most likely reason is that the original annotation corpus also contained functions *without*
docstrings, and those are not part of the train/valid/test files. We did not verify this.

## 3. Rules (fixed before any metric was computed)

- **Pool.** The full test pool (19,647 functions) plus the 486 matched annotated functions that
  are not already in it (461 train, 21 valid, 4 test rows that our filters had removed).
  - Docstrings are stripped with the same `strip_docstring` as our data (479 via `ast`, 7 via the
    regex fallback).
  - None of the 486 was unusable, and none duplicates a pool function's code.
  - Pool size 20,133.
- **Grade of a pair.** Each (query, function) pair has the **mean** of its annotators' grades. This
  is the rule of the official `src/relevanceeval.py` at the same commit
  (`pivot_table(aggfunc=np.mean)`). 878 of 989 pairs were judged more than once, and 573 of those
  878 got different grades from different annotators.
- **nDCG@10.** Gain 2^g − 1, discount 1/log2(i + 1). The ideal DCG comes from the matched judged
  functions of the query. Every **unannotated pool function counts as grade 0**.
- **Recall@10.** A function is relevant if g ≥ 2.
- **Queries.**
  - Excluded entirely when no matched function has g ≥ 1. That is 4 queries, so **95 are
    evaluated**.
  - Excluded from Recall@10 only when they have g ≥ 1 but no g ≥ 2. That is 7 more, so Recall@10
    averages over 88 queries.
- **Ties.** Pessimistic: among equal scores the lower grade is ranked first.
- **Methods.** The frozen configurations, unchanged:
  - BM25 c (robertson, k1 1.5, b 1.0);
  - MiniLM (len 128);
  - UniXcoder (len 128);
  - hybrid RRF of BM25 c + MiniLM (c = 2, depth 100).
- **Comparisons.** Paired bootstrap over queries (1,000 resamples, seed 42). No McNemar test,
  because the outcomes are graded, not hit/miss.

## 4. Results (95 queries; Recall@10 over 88)

| Method | nDCG@10 | Recall@10 (g ≥ 2) | judged functions in top 10 (mean) | nDCG@10, judged-only list (supplementary) |
|---|---|---|---|---|
| BM25 c | 0.558 | 0.670 | 3.33 | 0.617 |
| MiniLM | 0.680 | 0.838 | 3.72 | 0.761 |
| UniXcoder | 0.558 | 0.701 | 2.97 | 0.641 |
| Hybrid (RRF c = 2) | **0.704** | **0.890** | 4.26 | **0.776** |

Paired differences (A − B), with bootstrap 95% CIs:

| A − B | ΔnDCG@10 [95% CI] | ΔRecall@10 [95% CI] |
|---|---|---|
| MiniLM − BM25 c | +0.123 [+0.061, +0.179] | +0.168 [+0.081, +0.253] |
| UniXcoder − BM25 c | +0.000 [−0.064, +0.065] | +0.031 [−0.051, +0.117] |
| UniXcoder − MiniLM | −0.122 [−0.175, −0.072] | −0.137 [−0.209, −0.063] |
| Hybrid − BM25 c | +0.146 [+0.111, +0.183] | +0.220 [+0.158, +0.290] |
| Hybrid − MiniLM | +0.024 [−0.005, +0.059] | +0.052 [+0.003, +0.107] |

How long the queries are (whitespace words):

| Query type | mean words | median words |
|---|---|---|
| Real queries | 4.3 | 4 |
| Docstring queries of the test pool | 11.5 | 9 |

## 5. What this check can tell us

1. **Does the docstring benchmark rank the methods realistically?** Partly.
   - BM25 c is worse than MiniLM and the hybrid on real queries too, and the hybrid is again the
     best method.
   - The two dense models diverge sharply, though. On docstring queries they were close (valid: a
     tie; test: UniXcoder +0.006 MRR@10). On real queries **MiniLM is clearly ahead of UniXcoder**
     (−0.122 nDCG@10 for UniXcoder, CI excludes 0), and UniXcoder is no better than BM25 c.
   - So the docstring proxy can hide differences that real users would notice. A ranking of the
     methods should not rest on docstring queries alone.
2. **Docstring queries and real queries differ.** Real queries are short (median 4 words vs 9),
   keyword-like and phrased as tasks ("how to reverse a string", "read properties file").
   Docstrings are longer, describe one specific function, and often reuse its identifiers.
   - Two plausible reasons for UniXcoder's drop:
     - MiniLM was fine-tuned on many short question/answer and search-style pairs (model card;
       docs/model_notes.md), while UniXcoder was pretrained on comment–code pairs.
     - In Phase 6, UniXcoder also gained more than the other methods from longer queries.
   - We did not test these explanations. They are hypotheses for the error analysis (Phase 9).
3. **The fusion gain is not specific to docstrings.** RRF of a lexical and a dense list helps on
   real queries too. Against MiniLM the gain is small and only borderline significant (nDCG CI
   includes 0; Recall@10 CI just excludes 0).

## 6. What this check cannot tell us

1. **It cannot prove or rule out leakage.**
   - 222 of the 240 relevant (g ≥ 2) matched functions come from the **train** split. Both dense
     models were trained on CodeSearchNet data:
     - MiniLM's fine-tuning data lists `code_search_net` (docstring, code) pairs;
     - UniXcoder was pretrained on CodeSearchNet (Guo et al., 2022);
     - neither source says which splits were used.
   - So the dense models may have seen many of the relevant functions, with their docstrings,
     during training.
   - Real queries are *not* those docstrings, so memorizing exact (docstring, code) pairs helps
     less here than in the main benchmark. Seeing the code itself may still help.
   - Breaking the found relevant functions down by origin split does not settle it either:

     | Method | train | valid | test |
     |---|---|---|---|
     | MiniLM | 188/222 (0.85) | 7/8 | 9/10 |
     | BM25 c | 155/222 (0.70) | 5/8 | 7/10 |

     Only 18 relevant functions are not from train. That is far too few for a meaningful
     train-vs-test comparison. The table is descriptive only.
   - A clean leakage test would need a model whose training data provably excludes
     CodeSearchNet, which we do not have.
2. **"Unjudged" is not proven irrelevant** (textbook §16.9.1).
   - Only 3–4 of each method's top 10 functions are judged, on average. Every other function in
     the top 10 counts as grade 0, even when it is a correct answer that nobody annotated. The
     20,133-function pool surely contains many relevant functions that nobody judged.
   - So all nDCG and Recall values here are **lower bounds** of a sort, and the bias is not equal
     across methods:
     - the original judgments were collected for the results of the CodeSearchNet paper's own
       baseline systems (Husain et al., 2019);
     - a method that returns functions similar to theirs gets more of its top 10 judged (hybrid
       4.26, UniXcoder 2.97).
   - The judged-only nDCG (the official script's default, which skips unjudged functions)
     removes the penalty for unjudged results. It ranks the methods the same way, which is
     reassuring but not proof.
3. **The sample is small.** 95 queries (88 for Recall@10), about 5.5 matched judged functions per
   query, and only 53% of the annotations matched. The CIs are wide (about ±0.06 nDCG). Small
   differences, such as hybrid vs MiniLM, are not established.
4. **The judgments are noisy.** Annotators disagreed on 573 of the 878 multiply judged pairs. The
   mean grade smooths this, but a different aggregation rule (median, max) could change
   borderline Recall@10 decisions. That was not explored, by design: the rule was fixed in
   advance.
5. **The pool is not the original one.** The original evaluation searched a much larger corpus
   (all functions, with and without docstrings), so our absolute values are not comparable with
   the CodeSearchNet leaderboard.

## 7. Files

- `src/real_queries.py`: download (pinned, checksummed), train lookup, matching, evaluation
  (`--final-test-run` gate).
- `results/20261128_223614_real_queries_test.json`: all rules, match and pool counts, metrics,
  comparisons, and per query and method the nDCG@10, Recall@10, judged count and top-10 ids.
- Licenses: annotations and queries MIT (github/CodeSearchNet). The annotated functions keep their
  source repositories' licenses (docs/sources.md). No code is quoted in this document.
