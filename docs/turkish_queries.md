# Turkish queries (Phase 8b): the same 100 test queries in English and Turkish

All numbers come from `results/20261209_214521_turkish_test_*`, written by
`.venv/bin/python -m src.turkish_experiments --final-test-run`. The Phase 8b prompt authorized
this FINAL TEST RUN. The evaluation rules were pre-registered in the CLAUDE.md Decisions log
(2026-11-28, "Phase 8b evaluation rules") before any metric was computed, and nothing was tuned.
**n = 100, so every result below is a tendency, not a precise estimate.**

## 1. Question

Our methods were chosen for English queries. What happens when a developer types the same
request in Turkish? We compare each method on the same 100 queries in both languages. We also
compare a multilingual sentence encoder on Turkish queries with the best English setup.

## 2. Queries

| Item | Value |
|---|---|
| Sample | 100 test queries from Phase 8a (`results/20261128_230506_turkish_queries_sample.json`): full test pool, code-shaped queries excluded, ≤ 30 words, `default_rng(42)` permutation |
| File used | `results/turkish_queries.csv` (byte copy of the validated `results/turkish_queries_todo.csv`, SHA-256 `bb982a4a…88f266a0dd`) |
| English query | `query_en` = the processed test query, identical for all 100 rows (checked by the runner) |
| Turkish query | `query_tr` (never `query_tr_draft`) |

**Method: AI-drafted, human post-edited, by two people.** Claude drafted all 100 Turkish
queries (`query_tr_draft`). Two native speakers then post-edited them in
`results/turkish_postedit.md` without looking at the code:

| Rows | Post-editor | Changed | Left identical to the draft |
|---|---|---|---|
| 1–50 | Yağmur Demirkaya | 0 (read in full, no change needed) | 50 |
| 51–100 | Toprak Tahir Omaç | 6 (rows 52, 57, 67, 71, 84, 99) | 44 |
| **Total** | | **6** | **94** |

`python -m src.check_translations`: 100/100 `query_tr` filled, 0 empty, 94 identical to the
draft. The CSV's `translator` column still says "Yağmur" for all rows. It was written when there
was a single post-editor; the table above is authoritative (Decisions log 2026-12-09). The
row-range assignment is also recorded in machine-readable form in
[turkish_postedit_assignment.csv](turkish_postedit_assignment.csv) (Phase 13b; the pinned
results CSVs are not edited, because their SHA-256 is checked by src/translate_then_search.py
and recorded in the Phase 8b/12 result files).

**Post-editing bias.** 94 of the 100 queries are the unchanged AI draft. So this experiment
mostly measures Turkish that a language model wrote and a native speaker found acceptable. It
does not measure queries that Turkish developers wrote independently. Their wording may differ.

**The queries are code-mixed.** They are Turkish sentences that keep English technical terms and
identifiers (dict, key, backend, URL, alert, id, image, flush, datetime, …), as Turkish
developers usually write them. The report must say so, because these English words let BM25
match even on Turkish queries:

| BM25 (tokenization c) on the 100 queries | Value |
|---|---|
| Mean distinct in-vocabulary terms per query, EN / TR | 5.52 / 2.09 |
| … of the TR terms, also in the EN query (mean) | 1.37 |
| TR queries sharing ≥ 1 term with their EN query | 77 |
| TR queries with no in-vocabulary term (no BM25 signal; rank = 19,647) | 14 |
| BM25 TR hits in the top 10 that share ≥ 1 term with the EN query | **26 of 27** |

So the BM25 result on Turkish mostly measures the English words left in the Turkish query. It
does not show that BM25 handles Turkish. Turkish suffixes attach to those English words through
an apostrophe (`key'in`, `dict'ini`), and tokenizer c splits at the apostrophe, so `key` and
`dict` still match.

## 3. Setup (pre-registered, frozen)

| Item | Value |
|---|---|
| Pool | full test pool, 19,647 documents (docstring-stripped functions) |
| Correct answer | the query's own function; pessimistic ties (CLAUDE.md §3 rules 4–5) |
| BM25 c | tokenization c, robertson IDF, k1 1.5, b 1.0 (English stopwords and Python keywords only) |
| MiniLM | sentence-transformers/all-MiniLM-L6-v2 @ `1110a243`, max length 128 |
| UniXcoder | microsoft/unixcoder-base @ `558aa506`, max length 128, encoder-only, mean pooling |
| Multilingual MiniLM | sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 @ `e8f8c211`, max length 128 for documents and queries, mean pooling + L2; pool embedded with it (MPS, 47 s) |
| Metrics | MRR@10, Recall@1, Recall@10 |
| Statistics | paired bootstrap 95% percentile CI of the mean per-query difference, 1,000 resamples over the 100 queries, seed 42 |

**Check:** the English ranks of BM25 c, MiniLM and UniXcoder equal the Phase 6 FINAL TEST RUN
per-query ranks for all 100 ids (100/100 each, `phase6_agreement_en` in the summary JSON).

## 4. Results

`results/20261209_214521_turkish_test_table.csv`

| Method | Language | MRR@10 | Recall@1 | Recall@10 |
|---|---|---|---|---|
| BM25 c | EN | 0.3408 | 0.23 | 0.57 |
| BM25 c | TR | 0.1657 | **0.13** | 0.27 |
| MiniLM | EN | **0.5353** | **0.45** | 0.72 |
| MiniLM | TR | 0.1525 | 0.09 | **0.32** |
| UniXcoder | EN | 0.5070 | 0.38 | **0.75** |
| UniXcoder | TR | 0.0841 | 0.06 | 0.13 |
| Multilingual MiniLM | EN | 0.2477 | 0.18 | 0.41 |
| Multilingual MiniLM | TR | **0.1746** | 0.12 | 0.30 |

(Bold = best value per metric within each language; the Turkish differences between methods were not tested.)

For reference, BM25 c reaches 0.4404 MRR@10 on the whole test pool, against 0.3408 on this
sample. Phase 8a excluded code-shaped queries, so this sample has less word overlap with the
code than an average docstring query.

## 5. Paired comparisons (A − B, bootstrap 95% CI)

`comparisons` in `results/20261209_214521_turkish_test_summary.json`

| A − B | ΔMRR@10 [95% CI] | ΔRecall@1 [95% CI] | ΔRecall@10 [95% CI] |
|---|---|---|---|
| BM25 c: TR − EN | −0.175 [−0.246, −0.100] | −0.10 [−0.18, −0.02] | −0.30 [−0.39, −0.20] |
| MiniLM: TR − EN | −0.383 [−0.472, −0.286] | −0.36 [−0.46, −0.26] | −0.40 [−0.51, −0.29] |
| UniXcoder: TR − EN | −0.423 [−0.505, −0.346] | −0.32 [−0.42, −0.23] | −0.62 [−0.71, −0.52] |
| Multilingual MiniLM: TR − EN | −0.073 [−0.124, −0.024] | −0.06 [−0.12, −0.01] | −0.11 [−0.19, −0.03] |
| Multilingual-TR − MiniLM-EN | −0.361 [−0.457, −0.264] | −0.33 [−0.43, −0.22] | −0.42 [−0.53, −0.32] |

No other comparison was pre-registered. In particular, the differences among the Turkish rows
were not tested and are not reported as differences.

## 6. Reading (tendencies, n = 100)

1. **Every method is worse on Turkish.** All five CIs lie below zero.
2. **The English-trained dense models lose the most.** UniXcoder drops from 0.51 to 0.08 MRR@10
   (Recall@10 0.75 → 0.13), and MiniLM from 0.54 to 0.15. Neither model was trained for Turkish.
   What signal remains probably comes from the English terms in the code-mixed queries.
3. **BM25 loses less (−0.18), but only thanks to the English terms** (§2: 26 of its 27 Turkish
   hits share a term with the English query).
4. **The multilingual model is the most stable (−0.07), but it is weak overall.** It is a general
   paraphrase model, not trained on code: on English it scores 0.25, far below MiniLM (0.54).
   Its Turkish MRR@10 (0.17) is close to BM25 c and MiniLM on Turkish (0.17 / 0.15; not tested).
   It stays far below the English setup it would replace (Multilingual-TR − MiniLM-EN = −0.36).
5. **Practical consequence.** In this setup, a Turkish developer gets much better results by
   typing the query in English. None of the frozen methods works well on Turkish queries. A
   code-search model trained on Turkish (or multilingual) query–code pairs would be needed; that
   is outside this project (no training).

**Leakage caveat.** MiniLM and UniXcoder may have seen CodeSearchNet in training (Decisions log
2026-11-06), which can inflate their English scores. The multilingual model's training data is
not stated on its card. So the EN−TR gaps are not a clean measure of language effects alone.

**Other limitations.** n = 100 (wide CIs); one sample of plain-language queries (Phase 8a bias);
AI-drafted queries with 94/100 left unedited; one Turkish wording per query; tokenizer c
lowercases with Python's `str.lower`, which is not Turkish-aware (`I` → `i`, not `ı`).

## 7. Examples

Five rows chosen by fixed patterns, the **first row in CSV order** for each pattern (the patterns
are illustrative and say nothing about how often each case occurs):

- A: every method finds the function in the top 10 in both languages;
- B: BM25 finds it on TR through a term shared with the EN query, while MiniLM and UniXcoder miss on TR;
- C: the multilingual model finds it on TR, MiniLM and UniXcoder miss on TR, and MiniLM finds it on EN;
- D: every method misses on TR although BM25, MiniLM and UniXcoder all find it on EN;
- E: the first row a post-editor changed.

Query texts were passed through `src/privacy.py` `mask_pii()` (no change was needed). Ranks are
1-based and pessimistic; 19,647 = the last place. Each function keeps its source repository's
license; the link gives the repository and commit.

**A — row 3 (`test-006606`).** Source: domainaware/parsedmarc,
[parsedmarc/elastic.py#L197-L219](https://github.com/domainaware/parsedmarc/blob/ecc9fd434c23d896ccd1f35795ccc047f946ed05/parsedmarc/elastic.py#L197-L219)

- EN: Create Elasticsearch indexes
- Draft: Elasticsearch index oluştur
- TR (final, unchanged): Elasticsearch index oluştur

| Rank | BM25 c | MiniLM | UniXcoder | Multilingual |
|---|---|---|---|---|
| EN | 1 | 1 | 1 | 1 |
| TR | 1 | 1 | 1 | 1 |

A short, code-mixed query: "Elasticsearch" and "index" carry the whole meaning in both languages.

**B — row 7 (`test-021262`).** Source: cloud9ers/gurumate,
[…/IPython/parallel/client/client.py#L797-L810](https://github.com/cloud9ers/gurumate/blob/075dc74d1ee62a8c6b7a8bf2b271364f01629d1e/environment/lib/python2.7/site-packages/IPython/parallel/client/client.py#L797-L810)

- EN: Flush notifications of engine registrations waiting in ZMQ queue.
- Draft: ZMQ kuyruğunda bekleyen engine kayıt bildirimlerini flush et
- TR (final, unchanged): ZMQ kuyruğunda bekleyen engine kayıt bildirimlerini flush et

| Rank | BM25 c | MiniLM | UniXcoder | Multilingual |
|---|---|---|---|---|
| EN | 1 | 1 | 8 | 2,012 |
| TR | 7 | 303 | 519 | 3,378 |

Three of the four BM25 terms in the Turkish query (zmq, engine, flush) are also in the English query,
so BM25 still ranks the function 7th. The English-trained dense models lose it.

**C — row 8 (`test-011391`).** Source: wreckage/django-happenings,
[happenings/managers.py#L25-L35](https://github.com/wreckage/django-happenings/blob/7bca5576efa6cd4c4e87356bf9e5b8cd538ae91d/happenings/managers.py#L25-L35)

- EN: Returns two datetimes: first day and last day of given year&month
- Draft: verilen yıl ve ayın ilk ve son gününü iki datetime olarak döndür
- TR (final, unchanged): verilen yıl ve ayın ilk ve son gününü iki datetime olarak döndür

| Rank | BM25 c | MiniLM | UniXcoder | Multilingual |
|---|---|---|---|---|
| EN | 5 | 1 | 28 | 12 |
| TR | 32 | 385 | 2,066 | 10 |

The meaning is in Turkish words (yıl "year", ay "month", gün "day"). Only the multilingual model
keeps the function in the top 10, just barely (rank 10). No BM25 term is shared with the English
query (EN has "datetimes", TR has "datetime"), and BM25 drops to rank 32.

**D — row 18 (`test-010249`).** Source: mcs07/MolVS,
[molvs/standardize.py#L192-L213](https://github.com/mcs07/MolVS/blob/d815fe52d160abcecbcbf117e6437bf727dbd8ad/molvs/standardize.py#L192-L213)

- EN: Return the super parent of a given molecule.
- Draft: verilen molekülün en üst parent'ını döndür
- TR (final, unchanged): verilen molekülün en üst parent'ını döndür

| Rank | BM25 c | MiniLM | UniXcoder | Multilingual |
|---|---|---|---|---|
| EN | 2 | 1 | 1 | 10 |
| TR | 70 | 731 | 3,485 | 138 |

"super parent" became "en üst parent" ("topmost parent") and "molecule" became "molekül". Only
"parent" is shared, and it is too common in code to find this function.

**E — row 52 (`test-015340`, changed by Toprak Tahir Omaç).** Source: jaraco/jaraco.itertools,
[jaraco/itertools.py#L1218-L1252](https://github.com/jaraco/jaraco.itertools/blob/0dc47c8924fa3d9ab676c3a6e195f03f728b72c6/jaraco/itertools.py#L1218-L1252)

- EN: Given an ordered dictionary of items and a key in that dict, return an ordered dict of items before, the keyed item, and an ordered dict of items after.
- Draft: sıralı dictionary ve içindeki bir key verildiğinde, öncesindeki öğelerin sıralı dict'ini, key'in öğesini ve sonrasındaki öğelerin sıralı dict'ini döndür
- TR (final): sıralı dict ve bir key verildiğinde, key'den önceki öğeleri, key'in öğesini ve sonraki öğeleri ayrı ayrı döndür

| Rank | BM25 c | MiniLM | UniXcoder | Multilingual |
|---|---|---|---|---|
| EN | 1 | 8 | 1 | 14 |
| TR | 41 | 1,815 | 1,432 | 38 |

The post-editor made the draft shorter and more natural. The final query keeps only "dict" and
"key" from the English and loses "ordered"/"items", so every method misses on TR.

## 8. Files

| File | Content |
|---|---|
| `results/turkish_queries.csv` | the 100 validated query pairs (EN, draft, final TR, source URL) |
| `results/20261209_214521_turkish_test_<method>_<en\|tr>.json` | 8 runs: parameters, metrics, per-query ranks |
| `results/20261209_214521_turkish_test_summary.json` | metrics, comparisons, BM25 term counts, Phase 6 agreement, timing |
| `results/20261209_214521_turkish_test_table.csv` | the table in §4 |
| `results/20261209_214521_turkish_test_per_query.csv` | per-query ranks for all 8 runs and BM25 term counts |
| `src/turkish_experiments.py` | the runner (refuses to run without `--final-test-run`) |
