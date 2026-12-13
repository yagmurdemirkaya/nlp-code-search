# results/

Every experiment writes `results/<timestamp>_<name>.json` (CLAUDE.md §3 rule 12); CSV tables and PNG figures sit next to them. Result files are never edited or deleted; when a later run replaces an earlier one, both are kept and the earlier one is listed below. `results/quick/` (smoke tests) is gitignored.

## Superseded files

| Superseded file | Replaced by | Why |
|---|---|---|
| `20261105_234634_prepare_data.json` | `20261105_235821_prepare_data.json` | First Phase 3 run with the first language filter (> 30% non-Latin letters). The refined filter (URLs removed first, > 15% of counted letters; Decisions log 2026-11-05) removed 25 more valid and 4 more test functions: final sizes valid 19,816 → 19,791, test 19,651 → 19,647; valid regex-fallback functions after filtering 246 → 245. The report uses the replacement. |
| `20261128_230058_turkish_queries_sample.json` | `20261128_230506_turkish_queries_sample.json` | Phase 8a re-sample with the extra rule "query length ≤ 30 words", made before any translation (Decisions log 2026-11-28). The two samples share no id. |
| `20261209_220622_error_analysis_export.json` (only its checksums of the 120-row label sheets) | `20261209_222836_error_analysis_label_subset.json` | Labeling sample reduced from 120 to 60 cases before any labeling (Decisions log 2026-12-09). The ids, groups and ranks of the export file stay valid; the blind-labeling design of the subset file was itself replaced by design B (`20261210_105746_error_analysis_verify_split.json`, Decisions log 2026-12-10). |

## Not superseded (for clarity)

- `20261117_150242_prepare_data.json`: the Phase 6 re-run of data preparation on the second machine (Windows), a reproducibility record next to `20261105_235821_prepare_data.json`, not a replacement.
- Phase 4/5 selection runs (e.g. BM25 b = 0.9, dense max length 256): the selections were later replaced by grid extensions (b = 1.0, length 128; Decisions log 2026-11-06), but the files are complete records of those runs and are cited for the valid tuning tables.
- Phase 13b files derived from stored results, without any new search: `20261213_162740_ndcg_from_ranks.json` (nDCG@10 from the stored test ranks), `20261213_162741_real_query_judgments.json` (annotation counts), `20261213_162741_quick_run_agreement.json` (quick run vs earlier quick runs).
