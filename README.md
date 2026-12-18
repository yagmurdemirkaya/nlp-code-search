# Natural-Language Code Search

NLP term project, Afyon Kocatepe University, Fall 2026 (Doğal Dil İşleme, instructor Özkan Aslan;
course topic 01, "Doğal dille kod arama"). Team: Yağmur Demirkaya, Toprak Tahir Omaç.

**Purpose.** Given a short English description of what a function does, find that Python function
in a pool of about 20,000 functions. The project compares a lexical baseline (BM25) with
ready-made pretrained dense embeddings (a general-purpose sentence model and a code model). It
also tests an RRF hybrid of the two. No model is trained or fine-tuned.

## Problem, input, output, limits

- **Input:** a short English natural-language query, e.g. `read a json file into a dict`.
- **Output:** the top 10 Python functions from a candidate pool, ranked by relevance.
- **Data:** CodeSearchNet (Husain et al., 2019), Python, valid and test splits, pinned to a
  Hugging Face commit. Query = first paragraph of a function's docstring, with parameter/return
  sections removed. Document = the function's code with its docstring removed (via `ast`). After
  filtering (empty or short queries, non-Latin-script queries, duplicate code, shared queries):
  valid 19,791 and test 19,647 functions (docs/data_prep.md).
- **Evaluation:** each function is both a query and a candidate, and the only correct answer to
  a query is its own function. Metrics are MRR@10 (primary) and Recall@1/5/10. Paired bootstrap
  95% CIs and exact McNemar tests are used for comparisons. All tuning was done on valid. Test
  was used only in FINAL TEST RUNs, with settings frozen beforehand (CLAUDE.md Decisions log).
- **Limits:** Python only; English queries (plus a 100-query Turkish check); single-answer
  evaluation; pools of at most ~20k functions; exact brute-force search; no fine-tuning.

The full specification and every decision are in [CLAUDE.md](CLAUDE.md). The work log is
[PROJE_GUNLUGU.md](PROJE_GUNLUGU.md).

## Setup

Python 3.11, macOS (Apple Silicon, MPS) or any CPU machine. Install into a local virtualenv only:

```bash
python3.11 -m venv .venv
.venv/bin/pip install -r requirements-lock.txt   # full pinned tree (runtime + dev tools)
.venv/bin/python -m pytest                        # tests
```

`requirements.txt` (runtime) and `requirements-dev.txt` (pytest, ruff, pip-audit) list the
direct dependencies. `requirements-lock.txt` (`pip freeze` of `.venv`) pins every transitive
package.

## Data (not included)

This repository contains no data. The scripts download CodeSearchNet (valid and test parquet) from
the Hugging Face Hub at a pinned commit over HTTPS. They check every file's SHA-256 against
`data/MANIFEST.json` and regenerate all processed files and embeddings under `data/` (gitignored).
Model weights are downloaded the same way, safetensors only, at pinned revisions.

- **License note:** the CodeSearchNet card gives the license as `other`. Each function comes from
  a GitHub repository with its own license, and per-example license information is not included.
  We use the data for non-commercial academic research only and do not redistribute it. Code
  excerpts in docs and the demo are short, passed through `mask_pii`, and always name their
  source repository. Details: [docs/sources.md](docs/sources.md).
- Logged exceptions: `results/turkish_queries*.csv`, `results/turkish_postedit.md` and
  `results/translations_tr_en.csv` (Phase 12) contain the 100 English docstring queries used for
  the Turkish check (the first two with their source URLs).
- Real-query check only: the 99 CodeSearchNet queries and relevance annotations come from
  github/CodeSearchNet (MIT) at a pinned commit. The 461 annotated train functions are looked up
  in the train split; nothing is trained on them (Decisions log 2026-11-28).

## Reproduce

```bash
.venv/bin/python -m src.run_all            # Phases 2-6: data, BM25 and dense on valid, FINAL TEST RUN
.venv/bin/python -m src.run_all --quick    # smoke test: valid 1k pool only, never the test split
```

- `run_all` downloads and prepares the data, runs the BM25 and dense experiments on valid, and
  then re-runs the Phase 6 test evaluation of the frozen configuration. This is a reproduction,
  not a new selection. Results go to timestamped files in `results/`.
- `--quick` only fetches the data and the two models if they are missing, then runs the four
  frozen methods on the valid 1k pool into `results/quick/` (gitignored). It takes about 15 s
  with cached embeddings and a few minutes without.
- Later phases have their own runners. Each refuses the test split without `--final-test-run`:
  `src.hybrid_experiments` (Phase 7 RRF), `src.real_queries` (99 real queries),
  `src.turkish_experiments` (Phase 8b), `src.error_analysis` (Phase 9) and
  `src.translate_then_search` (Phase 12; translator weights: `python -m src.translate`).

## Demo

```bash
.venv/bin/streamlit run app/demo.py --server.address localhost
```

The demo has one query box (at most 200 characters) and three result columns: the top 10 from
BM25 (tokenization c), MiniLM, and their hybrid (RRF, c = 2). A query-language option offers
"English" (search the query as typed) and "Türkçe (çeviriyle)": the query is translated to
English locally with the pinned opus-mt-tr-en model (Phase 12 settings), the translation is shown
("Aranan çeviri: …"), and the translation is searched. The translator is loaded only when Turkish
is first chosen; it needs its weights (`python -m src.translate`).

**The demo searches the valid pool (19,791 functions), so the test split stays untouched.** The
test split is used only in FINAL TEST RUNs, and the demo never loads it.

Code is shown as
plain text (`st.code`) after `mask_pii`, and each result names its source repository, path and
URL. HTML is never rendered. The server binds to localhost only (`.streamlit/config.toml`, and
the app refuses any other address), and usage statistics are off. It needs the data and the
MiniLM weights, which `run_all --quick` provides. The demo downloads nothing itself.

## Results

All numbers below are copied from the result files named next to them. Test split, full pool
(19,647 queries) unless stated otherwise.

### Final test table (Phase 6 + Phase 7 hybrid)

| Method | MRR@10 | Recall@1 | Recall@5 | Recall@10 |
|---|---|---|---|---|
| BM25 (a, textbook: k1 = 1.2, b = 0.75) | 0.2462 | 0.1853 | 0.3288 | 0.3836 |
| BM25 (c, tuned on valid: k1 = 1.5, b = 1.0) | 0.4404 | 0.3420 | 0.5733 | 0.6468 |
| MiniLM (all-MiniLM-L6-v2, len 128) | 0.5277 | 0.4247 | 0.6653 | 0.7415 |
| UniXcoder (unixcoder-base, len 128) | 0.5339 | 0.4308 | 0.6716 | 0.7500 |
| Hybrid RRF (BM25 c + MiniLM, c = 2, depth 100) | 0.5462 | 0.4226 | 0.7080 | 0.7829 |

Sources: [results/final_table.md](results/final_table.md) (`20261117_160327_final_test_*`) and
`results/20261128_223226_hybrid_test_summary.json`. Tokenization (c) = identifiers split at
snake_case/camelCase boundaries, then Python keywords and English stopwords removed.

Paired comparisons (ΔMRR@10, 95% bootstrap CI; McNemar on Recall@10):
- MiniLM − BM25c +0.0873 [+0.0812, +0.0934] (p ≈ 2e-154)
- UniXcoder − BM25c +0.0936 [+0.0875, +0.0999] (p ≈ 4e-184)
- UniXcoder − MiniLM +0.0063 [+0.0004, +0.0123] (p = 0.009). The two dense models were tied on
  valid, so this is a small test-set edge, not a basis for any choice.
- Hybrid − BM25c +0.1058 [+0.1018, +0.1096]
- Hybrid − MiniLM +0.0185 [+0.0148, +0.0225] (p ≈ 6e-78)

Tokenization alone accounts for most of the BM25 gain: (a) → (c) raises MRR@10 from 0.246 to
0.440.

### Pool size

All methods get worse as the pool grows (1k ⊂ 5k ⊂ full, nested, seed 42), but their order stays
the same in every pool (MRR@10):

| Method | 1k | 5k | full |
|---|---|---|---|
| BM25 (a) | 0.4327 | 0.3367 | 0.2462 |
| BM25 (c) | 0.7055 | 0.5804 | 0.4404 |
| MiniLM | 0.7993 | 0.6707 | 0.5277 |
| UniXcoder | 0.8063 | 0.6769 | 0.5339 |

Source: `results/20261117_160327_final_test_table.csv`. Scores from a 1k pool therefore greatly
overstate how the methods do on a realistic pool.

### Real-query check (99 CodeSearchNet queries)

These are real search queries with human relevance grades (0–3), not docstrings. Pool = test pool
plus the annotated functions (20,133). 95 queries are evaluated (88 for Recall@10, relevant =
grade ≥ 2).

| Method | nDCG@10 | Recall@10 |
|---|---|---|
| BM25 (c) | 0.558 | 0.670 |
| MiniLM | 0.680 | 0.838 |
| UniXcoder | 0.558 | 0.701 |
| Hybrid (c = 2) | 0.704 | 0.890 |

Source: `results/20261128_223614_real_queries_test.json` and
[docs/real_queries.md](docs/real_queries.md). Unannotated functions count as irrelevant, and only
53% of the annotations could be matched to a function, so these numbers are a rough check. Still,
the code model's edge on docstrings disappears on real queries.

### Turkish-query check (100 test queries, Phase 8b)

Each query was run once in English and once in Turkish against the full test pool (MRR@10, EN → TR):

| Method | EN | TR | Δ TR − EN [95% CI] |
|---|---|---|---|
| BM25 (c) | 0.341 | 0.166 | −0.175 [−0.246, −0.100] |
| MiniLM | 0.535 | 0.153 | −0.383 [−0.472, −0.286] |
| UniXcoder | 0.507 | 0.084 | −0.423 [−0.505, −0.346] |
| Multilingual MiniLM (paraphrase-multilingual-MiniLM-L12-v2) | 0.248 | 0.175 | −0.073 [−0.124, −0.024] |

Source: `results/20261209_214521_turkish_test_summary.json`,
[docs/turkish_queries.md](docs/turkish_queries.md). All methods lose a lot on Turkish queries. The
multilingual model loses least, but its Turkish score is still far below English MiniLM (−0.361
[−0.457, −0.264]). 26 of BM25's 27 Turkish top-10 hits share a term with the English query,
because the Turkish queries keep English technical terms. With n = 100, these are tendencies only.

### Translate-then-search for the Turkish queries (Phase 12)

The same 100 Turkish queries, translated to English locally with opus-mt-tr-en (greedy decoding)
and then searched with the frozen English methods (pre-registered protocol, MRR@10):

| Method | EN | TR | TR→EN | Δ TR→EN − TR [95% CI] | Gap closed |
|---|---|---|---|---|---|
| BM25 (c) | 0.341 | 0.166 | 0.261 | +0.095 [+0.030, +0.165] | 0.54 |
| MiniLM | 0.535 | 0.153 | 0.448 | +0.295 [+0.211, +0.378] | 0.77 |
| UniXcoder | 0.507 | 0.084 | 0.377 | +0.292 [+0.224, +0.370] | 0.69 |
| Hybrid (RRF) | 0.507 | 0.193 | 0.383 | +0.191 [+0.111, +0.263] | 0.61 |

Source: `results/20261213_130130_translate_then_search_summary.json`,
[docs/translate_then_search.md](docs/translate_then_search.md). Translation helps every method,
but none reaches its English score. MiniLM on translated queries beats the multilingual model on
Turkish by +0.273 MRR@10 [+0.187, +0.357]. This is an optimistic upper bound: the Turkish queries
were translated from the English docstrings, so the round trip lands close to the original
wording (mean Jaccard with the English query 0.46, vs 0.12 for the Turkish text). n = 100.

### Error analysis (Phase 9, 60 test failures)

Failures (rank > 10) were sampled in three groups of 20: BM25 fails while MiniLM succeeds, MiniLM
fails while BM25 succeeds, and both fail. Each case got one main-cause category
([docs/error_analysis.md](docs/error_analysis.md),
`results/20261210_141203_error_analysis_distribution.md`):

- When BM25 fails, the main cause is **vocabulary mismatch** (14/20): the query and the code
  use different words.
- MiniLM failures are spread more widely: ambiguous or short query 5, misleading function name 4,
  other 4, equivalent function returned 3, truncation at 128 tokens 2.
- When both fail, the most common cause is that **an equivalent function was returned** (6/20).
  The single-answer evaluation counts this as a miss, although it may be a useful result.
- Overall: vocabulary mismatch 20/60, ambiguous/short query 11, equivalent function 11,
  misleading name 7, other 5, docstring not describing the code 4, truncation 2.
- The labels are **AI pre-labeled, human-verified**: the verifiers agreed with 55 of 60 Claude
  pre-labels (Yağmur 27/30, Toprak 28/30), Cohen's κ (Claude vs final) = 0.895. This agreement is
  biased upwards because the verifiers saw the AI label first (anchoring).

## Limitations

- **Possible model leakage.** The training data of both dense models includes CodeSearchNet
  (all-MiniLM-L6-v2: 1.15M CodeSearchNet pairs; UniXcoder: pre-trained on C4 + CodeSearchNet).
  The splits are not stated, so the models may have seen evaluation data. Absolute dense scores
  may therefore be inflated. The small gap between the general and the code model cannot be
  credited to code-specific training.
- **Docstrings are not real queries.** Docstring summaries are longer and closer to the code's
  vocabulary than what people type into a search box. The 99-query check shows a different order
  for the dense models than the docstring benchmark does.
- **Truncation.** Both dense models read at most 128 tokens, and about half of the documents are
  longer. UniXcoder in particular does worse on truncated functions (Recall@10 0.815 untruncated
  vs 0.682 truncated, `results/20261117_160327_final_test_truncation.csv`).
- **Single-answer evaluation.** Only the query's own function counts as correct. Equivalent
  functions in the pool count as misses, so scores are a lower bound on usefulness. The error
  analysis shows this case is common.
- **Turkish queries are code-mixed.** The Turkish queries are AI-drafted and human post-edited.
  They keep English technical terms and identifiers (dict, URL, backend, …), as Turkish developers
  write them, so they are not a test of purely Turkish text. n = 100.
- **The error analysis is AI pre-labeled.** Claude labeled all 60 cases, and two team members
  verified 30 each. The agreement rate and κ are upper bounds because of anchoring, and the
  sample (60) supports tendencies only.
- Other limits: the 99-query check treats unjudged functions as irrelevant and matches only 53%
  of annotations; the language filter keeps Latin-script non-English queries; ~1% of functions
  needed the regex docstring fallback (Python 2).

## Report (Rapor)

The Turkish course report (TÜBİTAK 2209-A format) is written in [report/rapor.md](report/rapor.md); see [report/README.md](report/README.md) for all report files.

```bash
.venv/bin/python -m report.check_numbers   # re-derive every number in the report from results/, docs/, git and pytest
.venv/bin/python -m report.build_report    # checks + report/build/rapor.docx (gitignored)
```

- Every number in the report is written as a reference into [report/numbers.yaml](report/numbers.yaml). `report.check_numbers` re-derives each value from the committed result files (plus git history and the pytest count) and fails on any mismatch, unregistered number, unverified citation or open placeholder.
- The submitted PDF is exported from `report/build/rapor.docx`, which `report.build_report` builds from this source.

## Sources and licenses

Datasets, pretrained models (with pinned revisions), papers, the reused UniXcoder usage pattern and
package licenses are listed in [docs/sources.md](docs/sources.md). Model details are in
[docs/model_notes.md](docs/model_notes.md).

- Our code is under the MIT license ([LICENSE](LICENSE)). It does not cover the data, models or
  quoted third-party code.
- CodeSearchNet: card license `other`; each function keeps its source repository's license.
- github/CodeSearchNet queries and annotations: MIT.
- all-MiniLM-L6-v2, unixcoder-base, paraphrase-multilingual-MiniLM-L12-v2, opus-mt-tr-en:
  Apache-2.0.

## Generative-AI disclosure

Code **and documentation drafts** (docs/, the project log, the draft error-analysis
interpretation), the Turkish query drafts and the error-analysis pre-labels were produced with
Claude Code (Anthropic) assistance; design decisions, verification, post-editing and final review
of all text are done by the team.

## Team and contributions

From the project log ([PROJE_GUNLUGU.md](PROJE_GUNLUGU.md)) and the git history:

- **Yağmur Demirkaya:** setup and security baseline; evaluation module; data download,
  preparation and leakage checks; BM25 and dense experiments on valid; Phase 7 hybrid and
  real-query evaluation; Turkish-query export, post-editing review of rows 1–50 and the Phase 8b
  run; error-analysis export and verification of 30 cases; repository owner, PR merges.
- **Toprak Tahir Omaç:** Phase 6 FINAL TEST RUN on a second machine (Windows, CPU), including the
  cross-machine reproducibility check (processed parquet files byte-identical; pools.json
  identical in content, differing only in line endings — CRLF on Windows: its SHA-256 equals
  that of the Mac file after LF→CRLF conversion; valid metrics equal to 4 decimals), the pool-size experiment, statistics and figures; post-editing of Turkish rows
  51–100 (6 rows changed); verification of 30 error-analysis cases.
- Both: design decisions recorded in the CLAUDE.md Decisions log.
