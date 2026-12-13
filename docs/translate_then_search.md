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

---

*Everything below §8 was written after the run.*

## 9. Deviations and clarifications

The protocol in §1–§8 was not changed. Points to note:

1. **Test-split authorization.** CLAUDE.md §2 allows the test split only in a phase whose prompt
   contains "FINAL TEST RUN"; the Phase 12 prompt did not contain that phrase. After the
   pre-registration commit and before running, Claude asked, and Yağmur authorized one FINAL
   TEST RUN for Phase 12 (Decisions log 2026-12-13). The runner was then run exactly once.
2. **Hybrid and Recall@5 are new for these 100 queries.** Phase 8b had no hybrid and reported
   Recall@1/10 only. As pre-registered (§4–§5), the hybrid `en`/`tr` ranks and Recall@5 were
   computed in this run. The hybrid `en` ranks equal the Phase 7 per-query ranks (100/100).
3. **Model check by weight equality, not by output.** The prompt asked whether the safetensors
   conversion reproduces the original model's output. Running the original needs the pickle
   `.bin`, which CLAUDE.md §5 rule 4 forbids without approval, and the model card gives no
   reference translations. Instead, every storage of the original `.bin` was shown to be
   byte-identical to a safetensors tensor without unpickling it (docs/model_notes.md), which
   implies identical outputs.
4. **No `run_all` hook.** `src/run_all.py` covers Phases 2–6 only (Phases 7 and 8b are not
   hooked either); a test-split run inside `run_all` would also bypass the one-run rule. The
   command is in §8.

## 10. Results

`results/20261213_130130_translate_then_search_table.md` (all files: `results/20261213_130130_translate_then_search_*`).
Full test pool (19,647 documents), 100 queries, pessimistic ties. **n = 100: tendencies only.**

| Method | Query | MRR@10 | Recall@1 | Recall@5 | Recall@10 |
|---|---|---|---|---|---|
| BM25 c | en | 0.3408 | 0.23 | 0.50 | 0.57 |
| BM25 c | tr | 0.1657 | 0.13 | 0.19 | 0.27 |
| BM25 c | tr2en | 0.2608 | 0.19 | 0.36 | 0.46 |
| MiniLM (len 128) | en | 0.5353 | 0.45 | 0.67 | 0.72 |
| MiniLM (len 128) | tr | 0.1525 | 0.09 | 0.23 | 0.32 |
| MiniLM (len 128) | tr2en | **0.4475** | **0.35** | **0.57** | 0.66 |
| UniXcoder (len 128) | en | 0.5070 | 0.38 | 0.69 | 0.75 |
| UniXcoder (len 128) | tr | 0.0841 | 0.06 | 0.11 | 0.13 |
| UniXcoder (len 128) | tr2en | 0.3766 | 0.30 | 0.50 | 0.56 |
| Hybrid RRF (c 2) | en | 0.5070 | 0.36 | 0.70 | 0.76 |
| Hybrid RRF (c 2) | tr | 0.1929 | 0.15 | 0.24 | 0.33 |
| Hybrid RRF (c 2) | tr2en | 0.3835 | 0.25 | **0.57** | **0.69** |
| Multilingual MiniLM (len 128) | tr | 0.1746 | 0.12 | 0.23 | 0.30 |

(Bold = best `tr2en` value per metric; differences among the `tr2en` rows were not tested.)

**Agreement with stored ranks:** `en` and `tr` ranks of BM25 c, MiniLM, UniXcoder, the
multilingual `tr` ranks (Phase 8b) and the hybrid `en` ranks (Phase 7) are identical for 100/100
queries each.

**Translation run:** CPU, 4.7 s for the 100 queries (model load 1.8 s); source length 13.3 tokens
on average, at most 43 (no truncation). Total run 10.9 s (document embeddings from the verified
caches; dense queries on MPS). Environment: Python 3.11.18, torch 2.15.0, transformers 5.22.1,
sentence-transformers 6.2.0, sentencepiece 0.2.3 (`environment` in the summary JSON).

## 11. Paired comparisons (A − B, bootstrap 95% CI, exact McNemar on hit@10)

`comparisons` in `results/20261213_130130_translate_then_search_summary.json`. McNemar: "A only /
B only" = queries with a top-10 hit under A only / under B only.

| A − B | ΔMRR@10 [95% CI] | ΔR@1 | ΔR@5 | ΔR@10 | McNemar hit@10 (A only / B only), p |
|---|---|---|---|---|---|
| **(a) tr2en − tr** | | | | | |
| BM25 c | +0.095 [+0.030, +0.165] | +0.06 [−0.01, +0.14] | +0.17 [+0.08, +0.26] | +0.19 [+0.09, +0.28] | 23 / 4, p = 3.1e-4 |
| MiniLM | +0.295 [+0.211, +0.378] | +0.26 [+0.17, +0.35] | +0.34 [+0.22, +0.44] | +0.34 [+0.23, +0.45] | 38 / 4, p = 5.7e-8 |
| UniXcoder | +0.292 [+0.224, +0.370] | +0.24 [+0.16, +0.33] | +0.39 [+0.30, +0.49] | +0.43 [+0.34, +0.53] | 43 / 0, p = 2.3e-13 |
| Hybrid | +0.191 [+0.111, +0.263] | +0.10 [+0.02, +0.18] | +0.33 [+0.22, +0.43] | +0.36 [+0.25, +0.47] | 40 / 4, p = 1.7e-8 |
| **(b) tr2en − en** | | | | | |
| BM25 c | −0.080 [−0.139, −0.014] | −0.04 [−0.10, +0.03] | −0.14 [−0.22, −0.06] | −0.11 [−0.20, −0.02] | 6 / 17, p = 0.035 |
| MiniLM | −0.088 [−0.156, −0.019] | −0.10 [−0.19, −0.02] | −0.10 [−0.17, −0.03] | −0.06 [−0.13, 0.00] | 3 / 9, p = 0.15 |
| UniXcoder | −0.130 [−0.201, −0.061] | −0.08 [−0.17, 0.00] | −0.19 [−0.27, −0.12] | −0.19 [−0.27, −0.11] | 2 / 21, p = 6.6e-5 |
| Hybrid | −0.124 [−0.193, −0.054] | −0.11 [−0.19, −0.03] | −0.13 [−0.22, −0.05] | −0.07 [−0.14, 0.00] | 4 / 11, p = 0.12 |
| **(c) best tr2en − multilingual tr** | | | | | |
| MiniLM tr2en − Multilingual MiniLM tr | +0.273 [+0.187, +0.357] | +0.23 [+0.14, +0.32] | +0.34 [+0.23, +0.45] | +0.36 [+0.25, +0.47] | 39 / 3, p = 5.6e-9 |

(c): the best `tr2en` method by the pre-registered rule is **MiniLM** (MRR@10 0.4475). It was
picked on the same 100 queries, so this CI is somewhat optimistic. Upper CI ends shown as 0.00:
exactly 0 for MiniLM ΔR@10, +0.0002 for UniXcoder ΔR@1 and Hybrid ΔR@10 (these CIs touch or just
include zero). 9 comparisons, no multiple-comparison correction.

## 12. Gap closed (descriptive)

(M(`tr2en`) − M(`tr`)) / (M(`en`) − M(`tr`)); `gap_closed` in the summary JSON.

| Method | MRR@10 | Recall@10 |
|---|---|---|
| BM25 c | 0.54 | 0.63 |
| MiniLM | **0.77** | **0.85** |
| UniXcoder | 0.69 | 0.69 |
| Hybrid | 0.61 | 0.84 |

## 13. Diagnostics (descriptive)

**Code/English-term preservation (§6.1).** 79 of the 100 Turkish queries keep at least one term
of `query_en` (138 terms in total). 114 of the 138 survive the translation; mean share surviving
per query 0.82. **20 queries lose or alter at least one term.** Lost terms are often technical words
that the MT model translates or misspells: `authorization` → "autolysis", `dict` → "digt",
`SQL` → "SWL", `yield`, `tuple`, `flask`, `spotify`, `container`, `credential` (per query:
`kept_terms` / `lost_terms` in `results/20261213_130130_translate_then_search_per_query.csv`).

**Surface similarity (§6.2).** Jaccard of the token sets with `query_en`:

| Pair | Mean | Median | Q1–Q3 | Min–max | = 1 | ≥ 0.5 |
|---|---|---|---|---|---|---|
| `tr2en` vs `en` | 0.46 | 0.42 | 0.31–0.58 | 0.00–1.00 | 5 | 42 |
| `tr` vs `en` (reference) | 0.12 | 0.11 | 0.06–0.17 | 0.00–0.43 | 0 | 0 |

The round trip lands close to the original wording: 5 translations reproduce the English token
set exactly, and 42 share at least half of their tokens with it. Real Turkish user queries, not
translated from the docstring, have no such anchor (see §14).

**Examples (§6.3).** MiniLM rank on the full pool, Δ = rank(`tr`) − rank(`tr2en`). By this rule
80 queries improve, 12 drop, 8 stay the same. The rule ranks by the uncapped rank change, so an
"improvement" can still be outside the top 10 (rows 76, 92). Query texts passed through
`mask_pii` (no change); no code shown.

*Largest improvements*

| Row | Id (source repository) | query_en | query_tr | query_tr2en | MiniLM rank en / tr / tr2en |
|---|---|---|---|---|---|
| 13 | test-008426 (ibm-watson-iot/iot-python) | Update an existing device | mevcut cihazı güncelle | Update current device | 1 / 18,537 / 1 |
| 46 | test-002804 (Azure/azure-sdk-for-python) | Create message from response. | yanıttan mesaj oluştur | Create message from response | 4 / 14,824 / 2 |
| 53 | test-018512 (LionelAuroux/pyrser) | Attach a method to a class. | sınıfa metot ekle | Add method to class | 3 / 14,213 / 7 |
| 76 | test-007828 (Terrance/SkPy) | Retrieve any pending contact requests. | bekleyen kişi isteklerini getir | Bring in the request of the waiting person | 272 / 14,436 / 1,498 |
| 92 | test-004751 (mozilla-iot/webthing-python) | Get the event description. | olay açıklamasını al | Get incident statement | 3 / 10,904 / 644 |

*Largest drops*

| Row | Id (source repository) | query_en | query_tr | query_tr2en | MiniLM rank en / tr / tr2en |
|---|---|---|---|---|---|
| 83 | test-005915 (lepture/flask-oauthlib) | Handles authorization response smartly. | authorization yanıtını akıllıca işle | Do wisely with the answer to autolysis | 1 / 222 / 15,930 |
| 4 | test-020655 (cloud9ers/gurumate) | Split a command line's arguments in a shell-like manner. | komut satırı argümanlarını shell gibi ayır | Unmount command line arguments like shell | 85 / 150 / 2,967 |
| 72 | test-020698 (cloud9ers/gurumate) | Check for presence of mutually exclusive keys in a dict. | dict'te birbirini dışlayan key'ler var mı kontrol et | Check if the digt has keys that are exclusing each other. | 74 / 1,232 / 2,673 |
| 29 | test-002148 (h2oai/h2o-3) | Import SQL table to H2OFrame in memory. | SQL tablosunu bellekteki H2OFrame'e aktar | Export the SWL table to memory H2OFrame | 12 / 4 / 719 |
| 98 | test-009943 (datacamp/pythonwhat) | Return child state with name part as its ast tree | name kısmı ast ağacı olan child state'i döndür | Turn child state, which is the name part of the ast tree | 408 / 863 / 1,408 |

Full source URLs: column `source` of `results/turkish_queries.csv` and `examples` in the summary
JSON. The drops are mostly MT errors on code-mixed input: an English technical term kept in the
Turkish query is mistranslated (`authorization`, `dict`, `SQL`, `aktar` → "Export" instead of
"Import"), or a Turkish verb gets the wrong sense (`ayır` → "Unmount").

## 14. Reading and limitations (tendencies, n = 100)

1. **Translation helps every method.** All four `tr2en − tr` CIs lie above zero (MRR@10 +0.10 to
   +0.30). For the dense models the gain is large: MiniLM 0.15 → 0.45, UniXcoder 0.08 → 0.38.
2. **It does not reach English.** All four `tr2en − en` MRR@10 CIs lie below zero (−0.08 to
   −0.13). Translation closes 54–77% of the MRR@10 gap (63–85% of the Recall@10 gap).
3. **Translate-then-search beats the multilingual model** (best `tr2en`, MiniLM, vs multilingual
   on `tr`: +0.27 MRR@10 [+0.19, +0.36]), so on these queries a small local MT model in front of
   the English pipeline works better than the multilingual encoder of Phase 8b.
4. **MT errors on code terms** (20 queries lose or alter a term) cause most of the large drops;
   protecting code terms was deliberately not done (§3) and is a possible improvement.
5. **Round-trip advantage: an optimistic upper bound.** The Turkish queries were themselves
   translated (AI-drafted, human post-edited) from the English docstrings, and translating back
   lands close to the original wording (Jaccard with `query_en` 0.46 on average after the round
   trip vs 0.12 for the Turkish text; 5 exact token-set matches). The English pipelines, and
   dense models that may have seen CodeSearchNet, reward exactly that wording. Real Turkish user
   queries would likely gain less; treat the `tr2en` numbers as an upper bound.
6. **Hybrid below MiniLM on this sample.** On these 100 queries the hybrid is below MiniLM (MRR@10 en 0.5070 vs 0.5353, tr2en 0.3835 vs 0.4475; not tested), likely because code-shaped queries, where BM25 is strongest, were excluded when the sample was drawn (Phase 8a).
7. **Other limitations.** n = 100 (wide CIs; 9 comparisons, no correction); leakage of MiniLM and
   UniXcoder (Decisions log 2026-11-06) inflates every English-query score, `tr2en` included;
   one MT model, one decoding setting, one Turkish wording per query; plain-language,
   code-mixed sample (Phase 8a); the comparison (c) winner was picked on the same queries.

## 15. Files

| File | Content |
|---|---|
| `results/translations_tr_en.csv` | `id, query_en_original, query_tr, query_tr2en` (written once, never overwritten) |
| `results/20261213_130130_translate_then_search_summary.json` | metrics, comparisons, gap closed, diagnostics, examples, agreement, translation settings, timing, environment |
| `results/20261213_130130_translate_then_search_test_<method>_<condition>.json` | one file per method and condition, with per-query ranks |
| `results/20261213_130130_translate_then_search_per_query.csv` | per-query ranks, kept/lost terms, Jaccard |
| `results/20261213_130130_translate_then_search_table.md` | the §10 table |
