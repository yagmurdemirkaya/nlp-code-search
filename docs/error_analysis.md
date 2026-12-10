# Error analysis (Phase 9)

Why do the best BM25 (tokenization c, robertson IDF, k1 1.5, b 1.0) and the best dense model
(MiniLM, max length 128) miss the correct function? This document describes the labeled sample,
the labeling design and its agreement, the category distribution per failure group, and six
illustrative cases. **n = 60 (20 per group): every result here is a tendency, not a measured
rate.**

All numbers come from:

- results/error_labels_final.csv: final label table (60 rows).
- results/20261210_140950_error_analysis_verification.json: agreement, Cohen's kappa and confusion matrix.
- results/20261210_141203_error_analysis_9b.json: distribution (final and Claude labels), case rule, the six cases.
- results/20261210_141203_error_analysis_distribution.{csv,md}: the distribution table.
- results/20261210_141203_error_analysis_fig_categories_by_group.png: the figure (300 dpi).

Reproduce with `python -m src.error_analysis merge-verify` and then
`python -m src.error_analysis analyze`. Neither command overwrites existing files.

## 1. Sample

- Source: the stored per-query ranks of the Phase 6 FINAL TEST RUN (test split, full pool, 19,647
  functions). No metric was computed in Phase 9.
- "Fail" means the correct function is not in the top 10 (rank > 10). Groups:
  `bm25_fail_minilm_ok` (BM25 fails, MiniLM succeeds; 3,461 eligible queries),
  `minilm_fail_bm25_ok` (1,599) and `both_fail` (3,479).
- Phase 9a exported 40 cases per group (`default_rng(42)`). Before any labeling, the labeling
  subset was reduced to the first 20 per group in that seeded draw order, giving 60 cases
  (results/20261209_222836_error_analysis_label_subset.json).
- Categories and the decision order (4 → 3 → 1 → 5 → 6 → 2 → 7) are defined in
  [error_labeling_guide.md](error_labeling_guide.md). Each case gets one code, for its main cause.

## 2. Labeling design: AI pre-labeled, human-verified

- **Pre-labels.** Claude labeled all 60 cases (results/error_labels_claude.csv). It used only the
  labeling guide and the case view, and wrote one code and a one-sentence reason per case.
- **Verification.** Each team member verified 30 cases, 10 per group, alternating within each group
  in the seeded draw order (results/20261210_105746_error_analysis_verify_split.json):
  Yağmur Demirkaya (results/error_verify_yagmur.csv) and Toprak Tahir Omaç
  (results/error_verify_toprak.csv). For each case the verifier chose `agree`, which keeps Claude's
  label as the final label, or `change`, which requires a different final label and a note.
- **Anchoring bias.** Verifiers saw Claude's label and reason before deciding. Agreement is
  therefore an upper bound on what two independent labelers would reach. It is **not**
  inter-annotator agreement between independent humans. This design replaced the planned blind
  two-labeler design for time reasons, and the decision was made before any human label existed
  (Decisions log 2026-12-10).
- Each case was verified by one person only. There is no human–human agreement figure.

## 3. Agreement between Claude's labels and the final labels

| | n | agree | change | agreement rate |
|---|---|---|---|---|
| **Overall** | 60 | 55 | 5 | 91.7% |
| Yağmur | 30 | 27 | 3 | 90.0% |
| Toprak | 30 | 28 | 2 | 93.3% |
| BM25 fails | 20 | 20 | 0 | 100% |
| MiniLM fails | 20 | 19 | 1 | 95.0% |
| Both fail | 20 | 16 | 4 | 80.0% |

**Cohen's kappa (Claude vs final labels) = 0.895.** The observed agreement is p_o = 55/60 = 0.917.
The chance agreement from the two label sets' marginals is p_e = 756/3600 = 0.210. Then
κ = (p_o − p_e)/(1 − p_e) (textbook §3.9). Because of anchoring, this kappa is not comparable to a
kappa between independent labelers.

Confusion matrix (rows = Claude's label, columns = final label):

| Claude \ final | 1 | 2 | 3 | 4 | 5 | 6 | 7 | Σ |
|---|---|---|---|---|---|---|---|---|
| **1** ambiguous/short query | 11 | 1 | 0 | 0 | 0 | 0 | 0 | 12 |
| **2** vocabulary mismatch | 0 | 18 | 0 | 1 | 0 | 1 | 1 | 21 |
| **3** equivalent function returned | 0 | 0 | 11 | 0 | 0 | 0 | 0 | 11 |
| **4** docstring not describing code | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 3 |
| **5** truncated long function | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 2 |
| **6** misleading function name | 0 | 0 | 0 | 0 | 0 | 6 | 0 | 6 |
| **7** other | 0 | 1 | 0 | 0 | 0 | 0 | 4 | 5 |
| **Σ** | 11 | 20 | 11 | 4 | 2 | 7 | 5 | 60 |

The five changed cases are listed below. The verifiers' notes are in results/error_labels_final.csv.

| row | id | group | verifier | Claude → final |
|---|---|---|---|---|
| 44 | test-003591 | MiniLM fails | Yağmur | 2 → 7 |
| 86 | test-003626 | Both fail | Yağmur | 7 → 2 |
| 88 | test-003936 | Both fail | Toprak | 2 → 6 |
| 104 | test-011429 | Both fail | Yağmur | 1 → 2 |
| 105 | test-011483 | Both fail | Toprak | 2 → 4 |

## 4. Final category distribution per group

Each cell gives the count and, in parentheses, the share within the group (n = 20 per group, 60 in
total).

| code | category | BM25 fails | MiniLM fails | Both fail | All |
|---|---|---|---|---|---|
| 1 | ambiguous_or_short_query | 1 (5%) | 5 (25%) | 5 (25%) | 11 (18%) |
| 2 | vocabulary_mismatch | 14 (70%) | 1 (5%) | 5 (25%) | 20 (33%) |
| 3 | equivalent_function_returned | 2 (10%) | 3 (15%) | 6 (30%) | 11 (18%) |
| 4 | docstring_not_describing_code | 1 (5%) | 1 (5%) | 2 (10%) | 4 (7%) |
| 5 | truncated_long_function | 0 (0%) | 2 (10%) | 0 (0%) | 2 (3%) |
| 6 | misleading_function_name | 1 (5%) | 4 (20%) | 2 (10%) | 7 (12%) |
| 7 | other | 1 (5%) | 4 (20%) | 0 (0%) | 5 (8%) |
| | **n** | 20 | 20 | 20 | 60 |

![Final error category by failure group](../results/20261210_141203_error_analysis_fig_categories_by_group.png)

*Figure. Final error category (AI pre-labeled, human-verified) for 60 sampled failures of the
test split (full pool), 20 per group: BM25 c fails while MiniLM succeeds, MiniLM fails while
BM25 c succeeds, and both fail. "Fail" means the correct function is not in the top 10. Bars show
counts, with the count printed on each bar. With n = 60 (20 per group) these are tendencies only,
not estimates of the true category rates. Category 5 applies only to dense failures by
definition.*

The "All" column pools the three groups with equal weight (20 each). The groups differ in size in
the test set (3,461 / 1,599 / 3,479 eligible queries), so the "All" column is **not** an estimate
of the category shares among all failures.

## 5. Illustrative cases

**Selection rule, fixed in the Phase 9b prompt before the distribution was computed.** For each
group, take the two most frequent final categories. For each of these categories, show the case
with that final label that came first in the seeded draw order (lowest `draw_position` in the
labeling subset log).

**Tie-break, added after ties appeared.** Two groups had a count tie for second place: MiniLM fails,
categories 6 and 7 with 4 cases each; and Both fail, categories 1 and 2 with 5 cases each. The
mechanical rule "equal counts → lower category code first" was then added, so 6 and 1 were chosen.
The tie-break only decides which examples are shown; it changes no count, share or other number
(Decisions log 2026-12-10).

Queries passed through `src/privacy.py` `mask_pii()`; none of the six contained anything to mask.
No code is shown. Each function is attributed to its source repository, and each example keeps
that repository's license. "Top-1" is the failing method's first result in the recomputed top-3
list (display ties broken by lower document index). Ranks are the stored pessimistic ranks.

### BM25 fails, MiniLM succeeds

**Case 1: category 2, vocabulary mismatch** (test-002049, row 5)

- Query: "Retrieve an existing H2OFrame from the H2O cluster using the frame's id."
- Correct function: `H2OFrame.get_frame` ([h2oai/h2o-3](https://github.com/h2oai/h2o-3)). Rank: BM25 c 66, MiniLM 3.
- BM25 c top-1: `ModelBase.staged_predict_proba` ([h2oai/h2o-3](https://github.com/h2oai/h2o-3)).
- Final label: 2 (Claude 2, verified by Toprak: agree).
- The query words "retrieve", "existing" and "cluster" do not occur in the correct function's code,
  and BM25 c's top-1 is another function from the same repository.

**Case 2: category 3, equivalent function returned** (test-010163, row 13)

- Query: "read_json reads in a json file and returns the data structure as dict."
- Correct function: `read_json` ([singularityhub/sregistry-cli](https://github.com/singularityhub/sregistry-cli)). Rank: BM25 c 20, MiniLM 1.
- BM25 c top-1: `DirectoryStructure._get_structure` ([funilrys/PyFunceble](https://github.com/funilrys/PyFunceble)).
- Final label: 3 (Claude 3, verified by Yağmur: agree).
- The recorded reason points to BM25 c's third result, `Logs._get_content` (also from
  funilrys/PyFunceble), which also reads a JSON file and returns its content as a dict.

### MiniLM fails, BM25 succeeds

**Case 3: category 1, ambiguous or short query** (test-014925, row 67)

- Query: "Prepare Safe creation"
- Correct function: `SafeCreate2TxBuilder.build` ([gnosis/gnosis-py](https://github.com/gnosis/gnosis-py)). Rank: BM25 c 1, MiniLM 723.
- MiniLM top-1: `AirflowKubernetesScheduler._make_safe_pod_id` ([apache/airflow](https://github.com/apache/airflow)).
- Final label: 1 (Claude 1, verified by Yağmur: agree).
- The query has three words, and "Safe" in it is a product name. MiniLM's top-1 comes from another
  repository and uses "safe" in its name.

**Case 4: category 6, misleading function name** (test-020364, row 80)

- Query: "Turn a command-line argument into a list."
- Correct function: `unshell_list` ([tnkteja/myhelp](https://github.com/tnkteja/myhelp)). Rank: BM25 c 2, MiniLM 16.
- MiniLM top-1: `CoverageScript.command_line` ([tnkteja/myhelp](https://github.com/tnkteja/myhelp)).
- Final label: 6 (Claude 6, verified by Toprak: agree).
- MiniLM's top-1, from the same repository, has a name that matches "command-line". The correct
  function's name contains none of the query's words.

### Both fail

**Case 5: category 3, equivalent function returned** (test-011292, row 102)

- Query: "Collect data relevant for rendering ACMG classification form."
- Correct function: `variant_acmg` ([Clinical-Genomics/scout](https://github.com/Clinical-Genomics/scout)). Rank: BM25 c 14, MiniLM 91.
- BM25 c top-1 and MiniLM top-1: both `acmg` ([Clinical-Genomics/scout](https://github.com/Clinical-Genomics/scout)).
- Final label: 3 (Claude 3, verified by Toprak: agree).
- Both methods return the same function from the same repository as top-1. MiniLM's third result
  is a different function that is also named `variant_acmg`.

**Case 6: category 1, ambiguous or short query** (test-007837, row 94)

- Query: "Store details of the current connection in the named file."
- Correct function: `SkypeConnection.writeToken` ([Terrance/SkPy](https://github.com/Terrance/SkPy)). Rank: BM25 c 2,598, MiniLM 835.
- BM25 c top-1: `AzureDataLakeHook.check_for_file` ([apache/airflow](https://github.com/apache/airflow)). MiniLM top-1: `get_connection_info` ([cloud9ers/gurumate](https://github.com/cloud9ers/gurumate)).
- Final label: 1 (Claude 1, verified by Yağmur: agree).
- The correct function writes a Skype token, and its code does not contain the word "connection".
  The two top-1 results come from other repositories.

## 6. Limitations

- n = 60 (20 per group): tendencies only, with no confidence intervals. Single categories hold
  between 0 and 14 cases per group.
- Each case has one main cause, picked by the decision order. Several cases fit more than one
  category; Claude's reasons name the second cause ("also 5", "also 1").
- Labels are AI pre-labeled and human-verified, not independent human labels. Agreement and kappa
  are inflated by anchoring, and each case was checked by one verifier only.
- Only BM25 c and MiniLM define the groups. UniXcoder and the hybrid are not part of the group
  definition.
- The labels describe 60 cases from the test split. They were not used to change any setting.

## 7. Interpretation

*Drafted with Claude Code; to be reviewed by the team.*

When BM25 c fails and MiniLM succeeds, the final label is vocabulary mismatch (category 2) in 14
of 20 cases (70%), and no other category has more than 2. In these cases, the query and the
correct function's code share too few terms for lexical matching, while MiniLM still ranks the
function in its top 10. When MiniLM fails and BM25 c succeeds, no category dominates: ambiguous or
short query 5 (25%), misleading function name 4, other 4, equivalent function 3, truncated long
function 2, and vocabulary mismatch only 1 (5%). When both fail, the largest category is
equivalent function returned (category 3, 6 of 20, 30%), followed by categories 1 and 2 with 5
each. Over all 60 cases, category 3 is the final label of 11 (18%): the failing method ranked
above the correct function another function judged to do the same job (the labeling guide
calls this an evaluation false negative). The evaluation has a single correct answer per query,
the query's own function, so that result counts as a miss. For these cases, MRR@10 and Recall@k
count a plausibly useful answer as an error. The sample does not estimate how often this happens
in the whole test set.

These are tendencies from n = 60 (20 per group). A 25% share is 5 cases, no confidence intervals
are given, and the equal group sizes do not reflect the group sizes in the test set (3,461 /
1,599 / 3,479). The labels are AI pre-labeled and human-verified, and each case was checked by
one verifier. Verifiers saw Claude's label first, so the agreement of 55/60 (91.7%) and Cohen's
kappa of 0.895 are inflated by anchoring and are not agreement between independent labelers.
Agreement was lowest in the both-fail group (16/20, 80%, against 20/20 and 19/20). Four of the
five changed labels are in that group, and they moved cases between categories 1, 2, 4, 6 and 7.
The labels in this group are therefore the least settled, and its split between categories 3, 1
and 2 (6 / 5 / 5) could change with one or two relabeled cases.

