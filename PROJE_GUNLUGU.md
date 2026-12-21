# Project Log — Natural-Language Code Search

NLP term project (Afyon Kocatepe University). At the end of each phase, this file records what was done, results/decisions, and problems (including failed attempts and deviations from the plan).

## 2026-10-30 — Phase 0: Setup

**Author:** yagmurdemirkaya

**What was done**
- Created `CLAUDE.md`, `.gitignore`, `requirements.txt` and `README.md`.
- Set up the folder structure; the modules under `src/` were added as empty files containing only a docstring. No data processing, retrieval or evaluation code was written.
- Created a Python 3.11.16 virtual environment in `.venv` and installed the dependencies.
- Initialized the git repository and made the first commit.

**Results / decisions**
- Versions: numpy 2.4.6, scipy 1.17.1, pandas 3.1.0, datasets 5.1.0, huggingface_hub 2.4.0, torch 2.15.0, transformers 5.22.1, sentence-transformers 6.2.0, bm25s 0.3.16, matplotlib 3.11.2, tqdm 4.70.1, pytest 9.2.0.
- All 12 packages imported without problems; `uv pip check` found no incompatibilities.
- Torch MPS is available; a simple tensor operation on MPS gave the correct result.

**Problems / deviations from the plan**
- Python 3.11 was not installed on the machine (the system Python is 3.9.6). Python 3.11 was downloaded with `uv` and the virtual environment was created with `uv venv`; as a result `.venv` has no `pip`, and packages are installed with `uv pip`.
- `requirements.txt` pins only the direct dependencies; versions of indirect dependencies are not pinned.
- `pytest` was run, but no tests ran because none exist yet.
- Because `CLAUDE.md` was created with exactly the requested content, the Phase 0 box in the "Phase status" section was not ticked.
- No data was downloaded; whether CodeSearchNet loads with `datasets` 5.x will be tested in Phase 1.

## 2026-10-30 — Phase 0 follow-up: English log, GitHub setup

**Author:** yagmurdemirkaya

**What was done**
- Switched the project log to English and translated the Phase 0 entry; only the final report stays in Turkish.
- Added the "Collaboration" section and two Decisions log entries to `CLAUDE.md`.
- Added the remote `https://github.com/yagmurdemirkaya/nlp-code-search.git` and pushed `main`.

**Results / decisions**
- Workflow from Phase 1 on: one branch per phase, a pull request for each, and the other team member reviews and merges.
- `gh` 2.101.0 is installed and authenticated as `yagmurdemirkaya`.

**Problems / deviations from the plan**
- The remote already had one commit containing a one-line `README.md`. It was merged with `--allow-unrelated-histories`, keeping our `README.md`. No force-push was used.
- This setup work was committed directly to `main`, as requested; the branch rule applies from Phase 1.

## 2026-11-05 — Phase 0 (restart): Setup from scratch with explicit security rules

**Author:** Yağmur Demirkaya

**What was done**
- Restarted the project setup from an empty folder. The 2026-10-30 history was kept: the remote was cloned and the new setup was committed on top of it (no force-push, no history rewrite). The entries above are kept unchanged.
- Replaced `CLAUDE.md` with the new specification: fixed experimental rules (§3), models with known leakage risks (§4), 13 non-negotiable security rules (§5), working conventions and collaboration rules.
- Added `.claude/settings.json` (project-level, committed) with permission deny rules for reading `.env`/`.env.*`, force-push, `git reset --hard`, `rm -rf`, `sudo`, and piping `curl`/`wget` into a shell.
- Recreated the skeleton from CLAUDE.md §7: module-docstring-only stubs for all ten `src/` modules (new: `download_data.py`, `privacy.py`), plus `LICENSE` (MIT, code only), `.env.example` (comments only), a new `.gitignore`, `README.md`, `docs/sources.md` (references + licenses table) and `docs/model_notes.md` (per-model template).
- Created `.venv` with Python 3.11.18 (Homebrew `python@3.11`, standard `venv` with pip) and installed `requirements.txt` + `requirements-dev.txt`.
- Added `tests/test_repo_hygiene.py` (no tracked file > 5 MB, nothing under `data/`, no `.npy/.pt/.bin/.safetensors/.pkl`, no `.env`).

**Results / decisions**
- Runtime versions: numpy 2.4.6, scipy 1.17.1, pandas 3.1.1, pyarrow 26.0.1, huggingface_hub 2.4.0, torch 2.15.0, transformers 5.22.1, sentence-transformers 6.2.0, safetensors 0.8.0, bm25s 0.3.16, matplotlib 3.11.2, tqdm 4.70.1, streamlit 1.66.1. Dev: pytest 9.2.0, ruff 0.17.4, pip-audit 2.10.1.
- All 16 packages import; `pip check` reports no broken requirements. Torch MPS is available (test tensor op on MPS correct).
- `pip-audit`: no known vulnerabilities (requirements files and installed environment).

**Changes compared to the 2026-10-30 setup**
- `datasets` removed: data will be read from raw parquet files pinned to a commit, never via HF loading scripts (no remote code). Added `pyarrow`, `safetensors`, `streamlit`; `pytest` moved to `requirements-dev.txt` together with `ruff` and `pip-audit`.
- `.venv` is now a standard `venv` with pip instead of `uv venv`; Python 3.11 now comes from Homebrew.
- Explicit security rules, project permission deny rules, hygiene test, LICENSE, `.env.example` and `docs/sources.md` are new.
- `.gitignore` now also covers `.env*` (except `.env.example`), `*.pt`, `*.bin`, `*.safetensors`, `*.pkl`, `.ruff_cache/`, `.pytest_cache/`; the unused HF-cache entries were dropped.
- Code model decision: UniXcoder via plain `transformers`; jina-embeddings-v2-base-code dropped (requires `trust_remote_code`).
- Phase numbering changed (evaluation module is now Phase 1, data download Phase 2).

**Problems / deviations from the plan**
- The remote was not empty (5 commits from 2026-10-30), so instead of `git init` the repo was cloned and the restart was committed on top, as agreed.
- `.claude/settings.json`: the exception for `.env.example` cannot be expressed, because Claude Code applies deny rules before allow rules. An attempt with gitignore bracket patterns (e.g. `.env.[!e]*`) still blocked `.env.example`, so the broad `.env.*` deny was kept (safe side). Consequence: Claude Code cannot read or edit `.env.example` with its file tools; it was created from the shell.
- The Bash deny rules are pattern-based guardrails, not a sandbox: equivalent commands with other flag orders or wrappers may not be caught.
- Only direct dependencies are pinned; transitive dependencies are not locked.
- The installed Claude Code CLI version could not be read (running inside the VS Code extension); documented rule syntax was used.
- As before, the Phase 0 box in CLAUDE.md "Phase status" is left unticked because CLAUDE.md was created with exactly the provided content.
- Setup committed directly to `main` (the only allowed exception).

## 2026-11-05 — Phase 1: Evaluation module + textbook tests

**Author:** Yağmur Demirkaya

**What was done**
- Pre-phase housekeeping (on branch `phase-1-evaluation`): ticked "0 Setup" in CLAUDE.md Phase status; added `requirements-lock.txt` (`pip freeze` of `.venv`, 89 packages, runtime + dev, Python 3.11.18 on macOS/Apple Silicon) and documented it in README and CLAUDE.md §6 as the full-tree pin for reproducibility. This closes the "transitive dependencies are not locked" problem noted in Phase 0.
- `src/evaluate.py`: `rank_by_score`, `rank_of_target`; per-query `reciprocal_ranks`, `hits_at_k`, `ndcg_at_k_from_ranks`; `mrr_at_k`, `recall_at_k`, `retrieval_metrics`; graded `recall_at_k_graded`, `dcg`, `idcg_at_k`, `ndcg_at_k` (gain 2^g − 1, discount 1/log2(i+1)); `paired_bootstrap_ci` (percentile CI, chunked resampling); `mcnemar_exact`.
- `src/hybrid.py`: `rrf_scores`, `rrf_fuse` with constant c; missing documents and tie handling documented in the module docstring.
- `src/bm25_search.py`: `compute_idf` (robertson / lucene / atire) and `BM25Scorer` on a scipy.sparse term-frequency matrix (precomputed weight matrix; single and batch scoring; `params()` for result files).
- Tests: `tests/test_textbook.py` (Ch. 16 reference values), `tests/test_evaluate.py` (metrics edge cases, bootstrap, McNemar, RRF, BM25 variants), `tests/test_bm25_crosscheck.py` (bm25s on the textbook corpus).
- Added `pyproject.toml` (tool config only: pytest `pythonpath = ["."]`, ruff line length 100 / py311 / rules E,F,W,I,B,UP) and empty `src/__init__.py`, `tests/__init__.py` so tests can `import src.<module>`.

**Results / decisions**
- All textbook values reproduced (tolerance 1e-4): doc lengths 8,8,7,10,7, avgdl 8; IDF(kitap)=IDF(uzatma)=ln 1.4; BM25 D1..D5 = 0.6729, 0, 0.3546, 0.3053, 0; order D1,D3,D4,D2,D5; IDCG@3 = 9.3928; BM25 Recall@3 = 1/3, nDCG@3 = 0.7453; dense Recall@3 = 1, nDCG@3 = 0.8428; RRF (c=2) 0.5833/0.5/0.3929/0.3667/0.3429, fused order D1..D5, nDCG@3 = 0.9468; MRR@5 = 4/9, MRR@2 = 1/3.
- McNemar hand check: b=1, c=5 → p = 14/64 = 0.21875; b=0, c=6 → 2/64; b=c=3 → 1.
- Bootstrap: identical results with the same seed, different with another seed, independent of chunk size; a constant per-query difference gives a point CI.
- `pytest`: 40 passed. `ruff check` and `ruff format --check`: clean.
- Decisions (also in the CLAUDE.md Decisions log): tie rule = lower doc index first; RRF ties by ascending doc id, missing docs contribute 0; BM25 counts each distinct query term once by default.

**Problems / failed attempts**
- Cross-check finding: bm25s 0.3.16 `method="robertson"` gave 0.3059 for D1 instead of 0.6729. Cause: bm25s's robertson and lucene methods leave out the (k1 + 1) factor in the numerator, so their scores are ours / 2.2. This does not change rankings. Its atire method matches ours exactly. The test records this, so the Phase 4 cross-check must compare rankings or rescale.

**Deviations from the plan**
- The bm25s cross-check test was not requested for this phase; it was added because it needed no data.
- `pyproject.toml` and the two `__init__.py` files are new (not listed in CLAUDE.md §7); they hold tool configuration only.
- `pip-audit` was not re-run: no dependency was added or changed (the lock file only records the existing environment).

**Open points for the team**
- Tie rule for the real experiments: with "lower index wins", a correct function tied with others (e.g. many BM25 scores of 0) gets an optimistic rank if its index is low. Alternatives: pessimistic (rank after all ties) or average rank. To be decided before Phase 4.
- Whether BM25 queries should weight repeated query terms (currently no).

## 2026-11-05 — Phase 1 (follow-up): Tie rule and BM25 query-term decisions

**Author:** Yağmur Demirkaya

**What was done**
- Implemented the team's decisions on the two open points of the Phase 1 entry, on the same branch (`phase-1-evaluation`, PR #1).
- `src/evaluate.py`: new `rank_of_correct(scores, correct_idx)` (pessimistic rule: rank = 1 + number of other candidates with score >= the correct item's score) and the chunk version `ranks_of_correct_batch(scores, correct_idx)` for Phases 4–5. The module docstring now describes both tie rules and when each one applies. `rank_by_score` / `rank_of_target` keep the "lower doc number first" rule and are marked as textbook-example only.
- `src/bm25_search.py`: the docstring now states that each distinct query term is counted once (textbook form, §16.4.1) as the project decision; `count_query_duplicates=True` is only for library comparisons.
- Tests: no ties, ties at the top, all-zero scores (rank = n, so a Recall@10 miss), single candidate and input errors, batch = single. The textbook test also checks that the pessimistic rule ranks the tied zero-score docs D2 and D5 both at 5, while the book's order D1,D3,D4,D2,D5 is unchanged.
- CLAUDE.md §7 layout now lists `requirements-lock.txt`, `pyproject.toml`, `src/__init__.py` and `tests/__init__.py`. Two Decisions log entries added (2026-11-05).

**Results / decisions**
- `pytest`: 45 passed. `ruff check` and `ruff format --check`: clean.
- Ties in real experiments: pessimistic. A method cannot gain from index order or from giving many candidates equal scores (e.g. BM25 score 0 when no query term matches).
- BM25 query terms: distinct terms counted once.

**Problems / deviations from the plan**
- `ranks_of_correct_batch` was not explicitly requested. It was added because Phases 4–5 compute similarities in query chunks, and it is tested against the single-query helper.
- The earlier tie-rule Decisions log entry was left unchanged (append-only); the new entry states that it supersedes it for experiment ranks.

## 2026-11-05 — Phase 2: Data download & inspection

**Author:** Yağmur Demirkaya

**What was done**
- Looked up the dataset on the Hub without downloading anything (metadata only). The official repo is `code-search-net/code_search_net`, not gated. `main` @ `bd0cf261e357a3eb5c8fba490d23ec1a1cd59555` (2026-02-23, "Convert dataset to Parquet (#15)") has native parquet files. `refs/convert/parquet` @ `7e3332b8…` has the same files, byte-identical according to their LFS SHA-256. The old `script` branch with the loading script was not used. The file list and the revision were shown to the team and approved before any download.
- `src/download_data.py`: the pinned revision is a constant. It downloads over HTTPS with `hf_hub_download` (no loading script, no remote code) only `python/validation-00000-of-00001.parquet` (30.7 MB), `python/test-00000-of-00001.parquet` (28.7 MB) and the dataset card `README.md`. Train and other languages were not downloaded. Each file is checked against the Hub's LFS SHA-256 and then recorded in `data/MANIFEST.json` (sha256, bytes, source URL, revision). `verify_file` re-checks the hash on every load. It also maps the data to the internal schema (`id, split, repo, path, func_name, url, code, docstring`) and writes `data/interim/{valid,test}.parquet`, which are also checksummed. `safe_extract` (zip/tar) rejects absolute paths, `..`, links and devices, and extracts only under `data/raw/`. No archive was needed this phase.
- `src/privacy.py`: `mask_pii()` masks PEM private keys, credentials in URLs, prefixed tokens (AWS, GitHub, Slack, Google, Stripe, `sk-`, `hf_`, JWT), quoted values of at least 8 chars assigned to secret-like names, and emails. `count_pii()` counts matches for statistics.
- `src/data_stats.py` → `docs/data_stats.md` and `results/20261105_232739_data_stats.json`. `docs/sources.md` now records the dataset revision, license and terms.
- Tests: `tests/test_download_data.py`, `tests/test_privacy.py`, `tests/test_data_stats.py` (synthetic data, no network).

**Results**
- Rows: valid 23,107 and test 22,176, the same as the dataset card's `python` config. No missing values, no exact-duplicate code. Duplicate docstrings: 3.28% (valid) and 3.03% (test).
- `ast.parse` (Python 3.11) fails for only 1.26% (valid, 290) and 1.03% (test, 228); 83–89% of these failures contain a Python-2 marker. This is far fewer than expected in CLAUDE.md §3.2 ("many functions are Python 2"), so the regex fallback will only matter for about 1% of functions.
- Docstrings under 3 words: 2.01% / 1.53%; first paragraph under 3 words: 3.28% / 2.24%. Rough language heuristic on the first paragraph: non-Latin script 0.68% / 0.24%; Latin script with no English function words 2.33% / 1.35%. This second group mixes real non-English text (French) with code or grammar fragments.
- `mask_pii` matches (records per category, may overlap): valid 24 email + 12 assigned secret; test 27 email + 22 assigned secret + 7 URL credentials + 1 token (mostly emails and sample OAuth/password values in docstrings).
- Upstream quirk: 680 valid (2.94%) and 183 test (0.83%) `docstring` fields still begin with the literal's prefix and quotes (e.g. `r"""Flat-top …`).

**Problems / failed attempts**
- The first Python-2 marker regex flagged 5,359 parseable valid functions. The causes were reST ``` ``code`` ``` backticks in docstrings and decimals or URLs (`0.02`, `1607.06450`) matching the octal pattern. The backtick marker was dropped and the octal pattern tightened (401 remain, mostly `.has_key(` and `print x` lines inside docstring examples). A first generated stats file from the faulty run was deleted before committing.

**Deviations from the plan**
- `src/data_stats.py` is a new module (not in the §7 layout); it is in src/ so the statistics can be regenerated with one command. `pyproject.toml` excludes `docs/data_stats.md` from ruff so the quoted third-party code is never reformatted.
- `textwrap.dedent` was tested as a parse aid; it rescued 0 functions (the upstream code is already dedented).
- No dependency added, so `pip-audit` was not re-run.

**Open points for Phase 3**
- Language filter method: the heuristic here only sizes the problem. A proper detector would need a new dependency (to be asked) or a documented rule.
- Strip the string prefix and quotes from the `docstring` field (or take the docstring from `ast`) when building queries.
- GitHub usernames appear in `repo`/`url`; `mask_pii` does not mask them (public handles, not emails/keys). Decide whether examples in the report should show them.

## 2026-11-05 — Phase 2 (follow-up): Decisions on the open points

**Author:** Yağmur Demirkaya

**What was done**
- Recorded the team's decisions on the Phase 2 open points on the same branch (`phase-2-data-download`, PR #2). There are no code changes; CLAUDE.md and this log were updated, and the decisions are also in the Decisions log.

**Decisions**
- Language filter: no new dependency. A query is dropped if more than 30% of its letters are non-Latin-script, which catches Cyrillic, CJK and similar scripts. Latin-script non-English queries (e.g. French) may remain; the report documents this limitation. It will be implemented in Phase 3, not now. CLAUDE.md §3 rule 3 was updated to match.
- GitHub usernames: repo names and URLs are not masked. Every code example shown in docs, the report or the demo shows its source repository as attribution, and each example keeps its source repo's license. Emails and token-like strings are still masked with `mask_pii`. CLAUDE.md §5 rule 11 was updated. The examples in `docs/data_stats.md` already show `repo / path`.
- CLAUDE.md §3 rule 2 was corrected: only about 1% of functions fail `ast.parse` (valid 1.26%, test 1.03%), not "many". The regex fallback is kept.
- CLAUDE.md §3 rule 1 was extended: query extraction must strip the upstream string-prefix quirk (`r"""…`, `u"""…`).

**Notes**
- The Phase 2 heuristic in `src/data_stats.py` uses an 80%-ASCII threshold to size the problem; it is not the Phase 3 filter rule. The Phase 3 rule (more than 30% non-Latin letters) will be implemented separately with its own tests.

## 2026-11-05 — Phase 3: Data preparation & leakage checks

**Author:** Yağmur Demirkaya

**What was done**
- `src/prepare_data.py` implements CLAUDE.md §3 rules 1–4 and 7. It reads the checksum-verified interim parquet and writes `data/processed/{valid,test}.parquet` (columns `id, split, repo, path, func_name, url, query, code, strip_method`) and `data/processed/{valid,test}_pools.json`. All four files are recorded in `data/MANIFEST.json`. It also writes `docs/data_prep.md`, `docs/leakage_check.md` and `results/20261105_234634_prepare_data.json`.
- Query (rule 1): strip the upstream string prefix and quotes, and a Doxygen `!` marker / leading `@brief` tag. Then take the first paragraph and cut it at the first section line (reST fields, epydoc `@param`, Google headers, numpy headers or `----` underlines, doctest `>>>`). Finally collapse whitespace.
- Document (rule 2): the docstring node of the record's function is removed using `ast` line/column positions (UTF-8 byte columns converted to characters). If the docstring is the only statement, it is replaced by `pass` so the code still parses. If a second bare string follows the docstring directly, it is also removed (9 valid, 19 test rows); otherwise it would become the new docstring node. Docstrings of nested functions are kept. Fallback for unparsable code: find the end of the `def` header by bracket-depth scanning, then remove a leading string literal.
- Filters (rule 3), in order, with removed/remaining counts. Language rule as decided: more than 30% of letters are not Latin script (Unicode name does not start with `LATIN`), so accented Latin letters and Turkish letters count as Latin. No new dependency.
- Pools (rule 7): prefixes of one `default_rng(42)` permutation, each stored sorted by id.
- Tests: `tests/test_prepare_data.py` (36 synthetic cases) and `tests/test_processed_data.py` (real files; skipped if not generated). The second checks that no docstring node is left, that no query survives in its document because of the docstring, the filter invariants, and that the pools are nested.

**Results**
- Filters (valid / test): input 23,107 / 22,176; empty_or_unusable −462 / −349; query < 3 words −777 / −462; non-Latin −58 / −33; duplicate code −0 / −0; shared query −1,994 / −1,681; **final 19,816 / 19,651**.
- Regex fallback: used for 290 valid (1.26%) and 225 test (1.03%) functions, i.e. exactly the unparsable ones. 246 / 205 remain after filtering. In all fallback cases the docstring's opening text no longer appears in the code.
- Token overlap (query token types found in code, variant a): 1.000 before stripping, 0.368 (valid) and 0.378 (test) after.
- The normalized query text still occurs verbatim in 7 valid and 13 test documents. Each case was inspected: the function repeats its summary in a comment or a log/error string. The test allows this only when the text occurred at least twice in the original code.

**Problems / failed attempts**
- First dry run: 950 valid rows were "unusable". About 480 came from Doxygen-style docstrings (`"""!\n @brief Text`, one repository), where `@brief` was cut as an epydoc section. Others were reST roles (``:func:`x` ...``) at the start of a line, which were mistaken for fields. Both fixed; unusable rows went down to 462.
- 21 valid / 22 test rows parse, but their function has no docstring node: the upstream `docstring` is a bare string in the middle of the body (e.g. "This loop was unrolled to gain about 10% in speed"). This text would leak and does not describe the function, so these rows go to `empty_or_unusable` (method `ast_none`; also `regex_none`, 3 test rows).
- A first results file from a run before the doc-text fix was deleted (same numbers; superseded).

**Deviations from the plan / open points**
- `empty_or_unusable` now also covers "docstring not located" (`ast_none`, `regex_none`). This is recorded in the Decisions log.
- `shared_query` removes about 8.5% of each split. This is a large share, but it is the rule as written. Typical shared queries: "see the function description in base.py" (23 functions).
- Language rule: Chinese queries that contain URLs or identifiers can stay just under 30% (e.g. `获取关注者列表 详情请参考 http://…`, share 0.27), because Latin letters in the URL count. Ignoring URLs would remove 14 more valid queries (0 test). This was not changed; it is open for the team to decide.
- The 20 rows whose query also appears in a comment or message were kept. Adding a filter for them would be a change to §3 rule 3; open for the team to decide.
- New files not in the §7 layout: `docs/data_prep.md`, `tests/test_processed_data.py`. `pyproject.toml` excludes the two generated docs from ruff.

## 2026-11-05 — Phase 3 (follow-up): Language filter refinement and repeated-query decision

**Author:** Yağmur Demirkaya

**What was done**
- Implemented the team's decisions on the two Phase 3 open points on the same branch (`phase-3-data-prep`, PR #3).
- Language filter (`src/prepare_data.py`): URLs (`scheme://…`, `www.…`) are removed before counting. `script_class()` sorts each letter into one of three groups: Latin (Unicode name starts with `LATIN` / `FULLWIDTH LATIN`), non-Latin (name starts with a listed writing system in `NON_LATIN_SCRIPTS`: CJK, Hangul, Kana, Cyrillic, Arabic, Hebrew, Thai, Devanagari and other Indic scripts, …), or ignored (Greek, mathematical alphanumeric symbols such as 𝐲, modifier letters such as ᵀ, other notation). Share = non-Latin / (Latin + non-Latin); a query is dropped if the share is above 15% (was 30% of all letters). The first rule is kept as `non_latin_share_v1`, used only to report which queries change status.
- Checked which non-ASCII letters actually occur in the extracted queries (both splits): CJK, Cyrillic, Hangul, Arabic, accented Latin, a few modifier/math/Greek characters. All are classified as intended.
- `docs/data_prep.md` now has a language filter section (rule, status-change table, all newly removed and newly kept queries, and the 10 removed / 10 kept queries nearest the threshold, masked), plus a section explaining that the 20 queries repeated in their own code are author-written repetition and are kept.
- New tests: share cases (URL, Greek, math symbols), `script_class` for 17 characters, the threshold boundary, and the v1 function.
- Regenerated `data/processed/*` and the pools; `data/MANIFEST.json` updated and verified. New results file `results/20261105_235821_prepare_data.json`. The earlier `results/20261105_234634_prepare_data.json` stays in the repo as the record of the first rule.

**Results**
- Status change against the first rule (rows reaching the language filter): valid 58 → 83 removed (+25 newly removed, 0 newly kept); test 33 → 37 (+4, 0).
- Final sizes: **valid 19,791, test 19,647** (were 19,816 / 19,651). Pools 1k/5k are unchanged in size.
- The newly removed queries include the WeChat API queries whose Latin URL letters had kept them below the old threshold (share 0.18–0.26 under v1, 0.82–1.00 now), and mixed Korean/Chinese–English queries with shares of 0.16–0.30. The highest kept share is 0.14 (`kwarg 바인딩된 함수 return. ex) …`).
- `pytest`: 181 passed. `ruff check` and `ruff format --check`: clean.

**Notes**
- The 20 random (query, code) pairs in `docs/leakage_check.md` are a new sample, because removing rows shifts the seeded sample. They need to be reviewed again.
- Some mixed-language queries still remain below 15% (e.g. Chinese comments mixed with English in valid-021924); this is accepted under the rule.

## 2026-11-06 — Phase 4: BM25 + tokenization ablation (valid)

**Author:** Yağmur Demirkaya

**What was done**
- `src/tokenize_code.py`: variants a/b/c (CLAUDE.md §3 rule 10). Before implementing, the team decided that `_` stays inside tokens in (a), so that (a) keeps identifiers whole and the a → b step measures identifier splitting. (b) splits on `_` and at camelCase boundaries (`readJsonFile` → read json file, `HTTPServer` → http server, `__init__` → init). (c) also removes Python keywords (`keyword.kwlist`, lowercased; soft keywords such as `match`/`type` are kept) and the 33-word Lucene English stop set. A larger list (scikit-learn, 318 words) was rejected because it contains code-relevant words ("name", "get", "find", "empty").
- `src/bm25_search.py`: `build_term_matrix`, `top_k` (O(n), ties to the lower index), `BM25Index` (index from texts, distinct in-vocabulary query terms, top-k search, chunked pessimistic ranks, `with_params` reusing the tf matrix for the grid).
- `src/evaluate.py`: `timestamp()`, `dumps_result()`, `write_result()` (never overwrites an existing file; per-query arrays on one line).
- `src/bm25_experiments.py` (new runner): ablation → grid → supplementary IDF → paired comparisons → bm25s cross-check → timing. It refuses the test split unless `--final-test-run` is given.
- Tests: `tests/test_tokenize_code.py`, `tests/test_bm25_index.py`, a code-corpus cross-check with negative IDF in `tests/test_bm25_crosscheck.py`. 232 passed.
- `docs/sources.md`: bm25s (MIT), the Lucene stop list (Apache-2.0), `keyword.kwlist`, and the BM25S and Kamphuis et al. (2020) papers.

**Results** (valid, full pool, 19,791 queries/candidates, results/20261106_001239_*; summary `…_bm25_valid_phase4_summary.json`, table `…_bm25_valid_phase4_table.csv`)

| tokenization | IDF | k1 | b | MRR@10 | R@1 | R@5 | R@10 |
|---|---|---|---|---|---|---|---|
| a | robertson | 1.2 | 0.75 | 0.2585 | 0.1953 | 0.3413 | 0.4007 |
| b | robertson | 1.2 | 0.75 | 0.4011 | 0.3013 | 0.5340 | 0.6061 |
| c | robertson | 1.2 | 0.75 | 0.4339 | 0.3311 | 0.5717 | 0.6481 |
| **c (selected)** | robertson | **1.5** | **0.9** | **0.4435** | 0.3430 | 0.5785 | 0.6543 |

- Paired comparisons (ΔMRR@10, bootstrap 95% CI; McNemar on R@10): b − a +0.1426 [+0.1378, +0.1476], 4,630 vs 566 discordant, p ≈ 0; c − b +0.0328 [+0.0306, +0.0350], 1,059 vs 227, p = 1.1e-128; selected − textbook (c) +0.0096 [+0.0079, +0.0114], 344 vs 222, p = 3.3e-7.
- Grid (variant c, robertson): MRR@10 rises with b for every k1 (b = 0.5: 0.399–0.407; 0.75: 0.431–0.434; 0.9: 0.441–0.444). k1 matters much less: at b = 0.9 the range is 0.4405 (k1 0.9) to 0.4435 (k1 1.5).
- Supplementary IDF at k1 = 1.5, b = 0.9 (not used for selection): lucene 0.4442, atire 0.4446 (+0.0007 [+0.0002, +0.0011] and +0.0012 [+0.0007, +0.0016] vs robertson).
- Negative robertson IDF on valid: a/b have 4 such terms: `def` (in all 19,791 documents, IDF −10.59), `return` (−1.08), `if` (−0.70), `self` (−0.13). c has only `self`. Many queries start with "Return …", so under a/b a document scores lower because it contains `return`. This is one reason why (c) helps.
- Vocabulary: a 89,554 terms, b 31,179, c 31,120. Queries with no in-vocabulary term: a 22, b 1, c 2 (they get rank = pool size under the pessimistic tie rule).
- Timing (MacBook Air, Apple Silicon, CPU, single process): index build a 0.41 s, b 0.59 s, c 0.60 s (tokenization 0.28–0.49 s, matrix + weights 0.12–0.15 s). Single-query search (tokenize + score + top-10, 1,000 seeded queries): median 0.17 / 0.19 / 0.11 ms (a/b/c), p95 ≤ 0.32 ms. Batch evaluation of all 19,791 queries in chunks of 1,000: 0.7–1.9 s.
- bm25s cross-check (2,000 seeded documents, 200 queries from them, k1 1.2, b 0.75, each variant a/b/c): after the known differences are applied, scores agree within float32 precision (max abs diff ≤ 8.2e-6) for robertson, lucene and atire. The differences: (1) lucene/robertson omit the (k1 + 1) factor, so a constant scale; (2) bm25s robertson clips negative IDF to 0 by default (`allow_negative=False`), so raw robertson scores differ in 62/200 queries for a and b (only 1 for c), and the top-10 order differs in 46–48 queries; (3) bm25s adds a repeated query token once per occurrence (88/93/63 of the 200 queries have repeats), so the check passes distinct tokens. atire matches exactly.

**Decisions**
- (a) keeps `_` inside tokens (team decision); §3 rule 10 wording updated.
- BM25 setting for all later phases: tokenization (c), robertson IDF, k1 = 1.5, b = 0.9, chosen by the pre-fixed rule "highest valid MRR@10".

**Problems / failed attempts**
- One new unit test failed at first: its expected query terms forgot that `a` occurs as a variable in the test corpus. The test was wrong, not the code; the query was changed.

**Deviations from the plan / open points**
- The optimum lies on the edge of the planned grid (b = 0.9). A larger b (e.g. 1.0) was not tried because the grid was fixed in the phase plan. The team may decide to extend it (valid only).
- lucene/atire IDF are slightly but significantly better than robertson. The IDF variant was kept at the textbook robertson, since only k1/b were to be tuned. Open for the team.
- New file not in the §7 layout: `src/bm25_experiments.py`. The results folder grows by about 0.35 MB per run file (5.4 MB in total now). Each file stays well below the 5 MB limit.

## 2026-11-06 — Phase 4 (follow-up): b = 1.0 extension, IDF decision, overlap-tokenization note

**Author:** Yağmur Demirkaya

**What was done**
- The team decided on the open points of Phase 4 on the same branch (`phase-4-bm25`, PR #4).
- `src/bm25_experiments.py`: new stage `--stage b-extension --previous-summary <file>`. It runs b = 1.0 for every k1 of the grid (tokenization c, robertson). Then it re-selects over the original grid, read from the earlier summary file, plus the new points, using the same rule (highest valid MRR@10). It checks that the processed data checksum and the query order are unchanged.
- `docs/leakage_check.md` and its generator `render_leakage_md` in `src/prepare_data.py` now say that the overlap statistic splits on `[^a-z0-9]` (so `_` is a separator) and is not BM25 variant (a). The generator output was checked to be identical to the edited file; no data was regenerated.

**Results** (valid, full pool, 19,791 queries; results/20261106_001725_*)

| tok | IDF | k1 | b | MRR@10 | R@1 | R@5 | R@10 |
|---|---|---|---|---|---|---|---|
| c | robertson | 0.9 | 1.0 | 0.4445 | 0.3416 | 0.5840 | 0.6573 |
| c | robertson | 1.2 | 1.0 | 0.4471 | 0.3454 | 0.5845 | 0.6585 |
| **c (selected)** | robertson | **1.5** | **1.0** | **0.4472** | 0.3471 | 0.5814 | 0.6556 |
| c | robertson | 2.0 | 1.0 | 0.4447 | 0.3469 | 0.5770 | 0.6497 |
| c (previous choice) | robertson | 1.5 | 0.9 | 0.4435 | 0.3430 | 0.5785 | 0.6543 |

- vs the previous choice (k1 1.5, b 0.9): ΔMRR@10 +0.0037 [+0.0024, +0.0050]. The Recall@10 change is not significant (McNemar 176 vs 151 discordant, p = 0.18).
- b = 1.0 means full length normalization. It is the upper end of b's range, so the grid cannot be extended further. The best k1 is practically tied: k1 1.2 is only 0.00013 MRR@10 below k1 1.5 at b = 1.0.

**Decisions**
- New BM25 setting for all later phases: tokenization (c), robertson IDF, k1 = 1.5, b = 1.0 (supersedes b = 0.9).
- IDF stays robertson, as pre-registered (only k1/b are tuned; robertson is the textbook formula).
- Side note: lucene (+0.0007) and atire (+0.0012 MRR@10) were measured at k1 1.5, b 0.9 in the first Phase 4 run. Both differences are statistically significant but practically negligible at n ≈ 19.8k. They were not rerun at b = 1.0.
- The Phase 3 overlap statistic is kept as computed; the tokenization difference is documented.

**Problems / failed attempts**
- None.

## 2026-11-06 — Phase 5: Dense retrieval (valid)

**Author:** Yağmur Demirkaya

**What was done**
- Read the model cards of all-MiniLM-L6-v2, microsoft/unixcoder-base and paraphrase-multilingual-MiniLM-L12-v2 as untrusted data. Filled `docs/model_notes.md` (revision, weight format, architecture, max length, pooling, training data, license, leakage) and the model/code license rows in `docs/sources.md`.
- Weights (security rule 4): MiniLM and the multilingual model have `model.safetensors` on main. UniXcoder's main has only `pytorch_model.bin`. Hub PR #8 (`558aa506`, SFconvertbot, "Adding `safetensors` variant of this model") is based on the current main `5604afdc` and only adds `model.safetensors`, so it was pinned. An older conversion (PR #5) was based on an older main and was not used.
- `src/dense_search.py`: pinned `MODELS` registry; allowlisted per-file download (no `.bin`/`.h5`/scripts) with SHA-256 in `data/MANIFEST.json`; verification before every load; `modules.json` allowlist for sentence-transformers; MPS if available; MiniLM via sentence-transformers; UniXcoder via plain transformers in encoder-only mode with mean pooling as in the official microsoft/CodeBERT code (@ `c0de43d3`); length-sorted batching; `.npy` cache (`allow_pickle=False`) with a checksum sidecar; chunked exact brute-force search (1,000 queries per chunk) with the pessimistic tie rule.
- `src/dense_experiments.py`: token-length statistics, 2 models × max length {256, 512} on the valid full pool, selection, paired comparisons, timing. `tests/test_dense_search.py`: 16 new tests, including a check that UniXcoder reproduces the model card's example similarities (0.3002 / 0.1881).

**Results** (valid, full pool, 19,791 queries; results/20261106_003235_*)

Documents longer than the max length (tokens incl. special tokens; these are truncated):

| tokenizer | > 128 | > 256 | > 512 | > 1024 | median | p99 |
|---|---|---|---|---|---|---|
| MiniLM (WordPiece) | 9,524 (48.1%) | 4,551 (23.0%) | 1,721 (8.7%) | 479 (2.4%) | 123 | 1,548 |
| UniXcoder (BPE) | 9,499 (48.0%) | 4,532 (22.9%) | 1,704 (8.6%) | 463 (2.3%) | 123 | 1,514 |

Queries: only 10 (MiniLM) / 7 (UniXcoder) exceed 256 tokens, none exceeds 512.

| model | max len | MRR@10 | R@1 | R@5 | R@10 | embed docs | embed queries | single query (encode + search) |
|---|---|---|---|---|---|---|---|---|
| MiniLM | **256** | **0.5154** | 0.4107 | 0.6565 | 0.7335 | 40 s | 10 s | 5.3 ms (4.8 + 0.5) |
| MiniLM | 512 | 0.4935 | 0.3915 | 0.6306 | 0.7094 | 59 s | 10 s | 4.0 ms (3.5 + 0.5) |
| UniXcoder | **256** | **0.5231** | 0.4188 | 0.6625 | 0.7392 | 261 s | 43 s | 10.7 ms (9.7 + 1.0) |
| UniXcoder | 512 | 0.5094 | 0.4065 | 0.6476 | 0.7258 | 358 s | 42 s | 10.3 ms (9.3 + 1.0) |
| BM25 (Phase 4 setting) | – | 0.4472 | 0.3471 | 0.5814 | 0.6556 | – | – | – |

- Timing: MacBook Air (Apple Silicon), torch MPS, float32, batch size 64 (MiniLM) / 32 (UniXcoder). Single-query time = mean over 1,000 seeded random queries after 20 warm-up queries. Batch evaluation (all queries, chunked matrix product + ranks) takes 0.02 ms per query. Search over 19.8k documents is about 0.5 ms (384-d) / 1 ms (768-d); query encoding dominates.
- Paired comparisons (bootstrap 95% CI on ΔMRR@10; exact McNemar on R@10):
  - MiniLM 512 vs 256: −0.0219 [−0.0241, −0.0197], p = 1.2e-58.
  - UniXcoder 512 vs 256: −0.0138 [−0.0158, −0.0117], p = 3.9e-20.
  - UniXcoder 256 vs MiniLM 256: +0.0077 [+0.0017, +0.0132]. The R@10 difference is not significant (2,105 vs 1,993 discordant, p = 0.083).
  - MiniLM 256 vs BM25: +0.0682 [+0.0620, +0.0746], p = 1.6e-109.
  - UniXcoder 256 vs BM25: +0.0759 [+0.0699, +0.0816], p = 4.4e-126.

**Decisions**
- Max length (documents and queries): MiniLM 256, UniXcoder 256 (selection rule fixed before running: highest valid MRR@10 per model).
- Pinned revisions recorded in the Decisions log and in `MODELS` (src/dense_search.py).

**Problems / failed attempts**
- None in the runs. Small fixes while writing: a result-field name in the console summary, and line length / formatting.

**Deviations from the plan / open points**
- New file not in the §7 layout: `src/dense_experiments.py`. Model files live in `data/models/` (gitignored), which §2/§7 do not list.
- Longer input (512) is worse for both models. A plausible reason is that mean pooling over long function bodies dilutes the signature/name tokens; MiniLM was also fine-tuned on 128-token inputs. This was not tested further (e.g., 128) because the planned comparison was 256 vs 512. Open for the team.
- Both models were trained on CodeSearchNet data (leakage, see `docs/model_notes.md`). The small UniXcoder–MiniLM gap must not be read as an effect of code-specific training alone.
- UniXcoder's training data is not on its model card; the statement comes from the paper and needs a check of the exact section before the report.
- MPS results can differ from CPU in the last float digits; the card example matched to 4 decimals on both.
- The multilingual model was not evaluated (Phase 8); only its card/config were downloaded.

## 2026-11-06 — Phase 5 (follow-up): weight revision, UniXcoder training data, max length 128

**Author:** Yağmur Demirkaya

**What was done**
- The team decided on the open points of Phase 5 on the same branch (`phase-5-dense`, PR #5).
- UniXcoder weights from the SFconvertbot safetensors revision `558aa506` are accepted. The reasoning (security rule 4, safetensors cannot execute code, card similarities reproduced exactly) is in `docs/model_notes.md` and the Decisions log.
- UniXcoder training data is now cited from the paper: Guo et al. (2022, ACL; arXiv:2203.03850), Appendix B "Pre-training Setting", C4 + CodeSearchNet (2.3M functions paired with comments, 4.1M unimodal code). The splits are not stated, so the docs say "may have seen evaluation data" (`docs/model_notes.md`, `docs/sources.md`).
- `src/dense_experiments.py` was refactored (one function per config run) and got a new stage: `--stage len-extension --previous-summary <file>`. It runs max length 128 for both models, reloads the 256/512 runs from their result files (checking the data checksum and query order), and re-selects per model by the same rule (highest valid MRR@10).

**Results** (valid, full pool, 19,791 queries; results/20261106_124240_*; 256/512 rows from results/20261106_003235_*)

| model | max len | MRR@10 | R@1 | R@5 | R@10 | embed docs | embed queries | single query (encode + search) |
|---|---|---|---|---|---|---|---|---|
| MiniLM | **128** | **0.5317** | 0.4276 | 0.6728 | 0.7452 | 25 s | 9 s | 3.9 ms (3.4 + 0.5) |
| MiniLM | 256 | 0.5154 | 0.4107 | 0.6565 | 0.7335 | 40 s | 10 s | 5.3 ms |
| MiniLM | 512 | 0.4935 | 0.3915 | 0.6306 | 0.7094 | 59 s | 10 s | 4.0 ms |
| UniXcoder | **128** | **0.5265** | 0.4231 | 0.6654 | 0.7424 | 147 s | 34 s | 8.6 ms (7.7 + 0.9) |
| UniXcoder | 256 | 0.5231 | 0.4188 | 0.6625 | 0.7392 | 261 s | 43 s | 10.7 ms |
| UniXcoder | 512 | 0.5094 | 0.4065 | 0.6476 | 0.7258 | 358 s | 42 s | 10.3 ms |
| BM25 (Phase 4 setting) | – | 0.4472 | 0.3471 | 0.5814 | 0.6556 | – | – | – |

- At 128, 48% of the documents are truncated (MiniLM 9,524; UniXcoder 9,499) and 0.4% / 0.3% of the queries (88 / 53).
- Paired comparisons (bootstrap 95% CI on ΔMRR@10; exact McNemar on R@10, b/c = discordant pairs):
  - MiniLM 128 vs 256: +0.0163 [+0.0132, +0.0191]; b = 721, c = 490, p = 3.4e-11.
  - UniXcoder 128 vs 256: +0.0033 [+0.0002, +0.0065]; b = 829, c = 765, p = 0.12 (R@10 not significant).
  - UniXcoder 128 vs MiniLM 128: −0.0053 [−0.0111, +0.0006]; b = 1,972, c = 2,027, p = 0.39 (not significant).
  - MiniLM 128 vs BM25: +0.0845 [+0.0776, +0.0905]; p = 3.1e-141.
  - UniXcoder 128 vs BM25: +0.0793 [+0.0727, +0.0851]; p = 5.2e-134.

**Decisions**
- New dense settings for all later phases: MiniLM max length 128, UniXcoder max length 128 (supersedes 256 for both).
- Decisions-log rule for the report: both dense models' training data includes CodeSearchNet (possible leakage), so (a) absolute dense scores may be inflated and (b) the small UniXcoder–MiniLM gap cannot be credited to code-specific training.

**Problems / failed attempts**
- None.

**Deviations from the plan / open points**
- With 128, the order of the two dense models is reversed: in the first Phase 5 run (256) UniXcoder was ahead (+0.0077, CI excluding 0); at 128 MiniLM is ahead by 0.0053, CI including 0. On valid, the two models are practically tied.
- 128 is the lower edge of the tested grid (as b = 0.9 was for BM25). Shorter inputs (e.g. 64) were not tried. Open for the team.
- For UniXcoder the 128-vs-256 gain is small and its CI lower bound is just above 0 (+0.0002).

## 2026-11-06 — Phase 5 (follow-up 2): max length 128 accepted, configuration frozen

**Author:** Yağmur Demirkaya

**What was done**
- Documentation only; no new runs. The Decisions log in CLAUDE.md got two entries: the max-length decision and the frozen configuration for the FINAL TEST RUN.

**Decisions**
- Max length 128 is accepted for both dense models, and 64 is not tested. Reasons:
  - (a) MiniLM's model card says it was fine-tuned with a 128-token limit, so 128 matches its training.
  - (b) UniXcoder's gain from 256 to 128 is marginal (+0.0033 MRR@10, CI [+0.0002, +0.0065]), so it has plateaued.
  - (c) Unlike b (bounded at 1.0), length has no natural lower bound. Extending the grid again and again on valid risks overfitting to valid.
- The report must call MiniLM and UniXcoder tied on valid: at 128, ΔMRR@10 = −0.0053 [−0.0111, +0.0006] and the R@10 McNemar p = 0.39. Their order also differed at 256.
- Frozen configuration for the FINAL TEST RUN (Phase 6 runs exactly these):
  1. BM25 baseline: tokenization (a), robertson IDF, k1 = 1.2, b = 0.75.
  2. BM25 best: tokenization (c), robertson IDF, k1 = 1.5, b = 1.0.
  3. MiniLM: all-MiniLM-L6-v2 @ `1110a243`, max length 128.
  4. UniXcoder: unixcoder-base @ `558aa506`, max length 128, encoder-only mode, mean pooling.

**Problems / failed attempts**
- None.

**Deviations from the plan / open points**
- None. The length grid was closed by a team decision before any test-split run.

## 2026-11-17 — Phase 6: FINAL TEST RUN, pool-size experiment, statistics, figures

**Author:** Toprak Tahir Omaç

**Setup on a second machine (before any test-split run)**
- Machine: Windows 11, Intel i7-13650HX, 16 GB RAM, CPU only (`pick_device()` uses MPS or CPU; CUDA is not used by the project code). Python 3.11.9 (python.org installer via winget), fresh `.venv`, `pip install -r requirements-lock.txt -r requirements-dev.txt` (torch 2.15.0+cpu).
- `src.download_data` and `src.prepare_data` reproduced the data exactly: raw parquet SHA-256 as pinned; processed `valid.parquet` d6e13bcd…, `test.parquet` 56ed21f4…, `test_pools.json` 0616d517… are byte-identical to the Phase 3 files (results/20261117_150242_prepare_data.json vs results/20261105_235821_prepare_data.json); sizes valid 19,791, test 19,647.
- The regenerated docs/data_prep.md and docs/leakage_check.md differed only in the order of equal-valued rows in one table and in the results file name; they were restored to the committed version.
- Model weights downloaded at the pinned revisions; pytest 249 passed (incl. the two weight-dependent tests that reproduce the UniXcoder model card similarities), ruff clean.
- Cross-machine check on VALID (frozen configurations, no results files written): BM25 a 0.2585 and BM25 c 0.4472 MRR@10 with identical per-query ranks (19,791/19,791); MiniLM-128 0.5317 (19,783/19,791 identical ranks), UniXcoder-128 0.5265 (19,775/19,791). The few rank differences come from floating-point differences between Apple MPS and x86 CPU; all metrics agree to 4 decimals.

**What was done**
- New module `src/final_experiments.py` (not in the original layout; the Phase 6 runner). It runs exactly the four methods of the "Frozen configuration for the FINAL TEST RUN" block, refuses the test split without `--final-test-run`, and has `--quick` (valid 1k pool, outputs in the gitignored `results/quick/`) and `--redraw <summary>` (figures only, from the run's CSVs; no evaluation).
- Pools 1k ⊂ 5k ⊂ full (19,647). BM25 is indexed on the pool's documents only (IDF and average document length from the pool). Dense documents and queries are embedded once for the full pool (cached in data/embeddings/) and sliced for 5k/1k.
- `src/run_all.py` implemented: full reproduction (data → Phase 4 BM25 + b-extension → Phase 5 dense + 128 extension → Phase 6) and `--quick` (ensures data/models, then the Phase 6 pipeline on valid 1k; ~20 s with cached embeddings, ~2.5 min without, on this CPU).
- Tests: `tests/test_final_experiments.py` (frozen configuration and pinned revisions match the Decisions log, pool positions, bucket rule, table formatting, mode checks, run_all step discovery, figure redraw from CSVs). pytest 261 passed, ruff clean.
- FINAL TEST RUN executed once: results/20261117_160327_final_test_* (12 run JSONs with per-query ranks, summary JSON, table/comparison/bucket/truncation/per-query CSVs, 4 figures at 300 dpi) plus results/final_table.csv and results/final_table.md.

**Results (test, full pool, n = 19,647; MRR@10 / R@1 / R@10)**
- BM25 (a, textbook): 0.2462 / 0.1853 / 0.3836
- BM25 (c, k1 1.5, b 1.0): 0.4404 / 0.3420 / 0.6468
- MiniLM (len 128): 0.5277 / 0.4247 / 0.7415
- UniXcoder (len 128): 0.5339 / 0.4308 / 0.7500
- Paired (A − B, bootstrap 95% CI on ΔMRR@10, exact McNemar on R@10): MiniLM − BM25c +0.0873 [+0.0812, +0.0934], p ≈ 2e-154; UniXcoder − BM25c +0.0936 [+0.0875, +0.0999], p ≈ 4e-184; UniXcoder − MiniLM +0.0063 [+0.0004, +0.0123], p = 0.0092.
- Pool size: every method drops monotonically 1k → 5k → full (e.g. MiniLM 0.799 → 0.671 → 0.528; BM25c 0.706 → 0.580 → 0.440). The ranking of methods is the same in every pool.
- Valid vs test (full pool MRR@10): BM25a 0.2585 / 0.2462, BM25c 0.4472 / 0.4404, MiniLM 0.5317 / 0.5277, UniXcoder 0.5265 / 0.5339. Same order of magnitude; no sign of a broken run.
- Buckets (quartiles of the test pool): longer queries help every method (MiniLM 0.49 → 0.54, UniXcoder 0.46 → 0.59 from the shortest to the longest quartile). For code length, UniXcoder is best on short functions (2–6 lines: 0.63 vs MiniLM 0.54) and worst of the dense models on long ones (20+ lines: 0.41 vs 0.49).
- Truncation at 128 tokens (about half of the documents for both tokenizers: MiniLM 49.0%, UniXcoder 48.5%): UniXcoder R@10 0.815 untruncated vs 0.682 truncated; MiniLM 0.754 vs 0.729; BM25c (control, never truncated) 0.638 vs 0.656 on the same split. So the drop on long functions is specific to UniXcoder and not just "long functions are harder".
- Timing on this CPU: embedding MiniLM 170 s (code) + 43 s (queries); UniXcoder 1,128 s + 184 s; BM25 index ≈ 1 s, evaluation of all 19,647 queries 2.5–4 s.

**Decisions**
- Comparison orientation A − B as in Phases 4–5 (dense − BM25, UniXcoder − MiniLM).
- Bucket rule (descriptive, fixed in code before the test run): 4 quantile buckets of the evaluated pool, integer edges, duplicate edges merged; query length = whitespace words, code length = non-empty lines of the docstring-stripped code. Truncation = document token length including special tokens > 128.
- `results/final_table.{csv,md}` are written once and never overwritten; a later reproduction only writes timestamped copies.

**Problems / failed attempts**
- First figure versions had legends overlapping bars and two overlapping end labels in the pool-size plot. Fixed by a shared legend below the plot and nudged end labels; the four test figures were redrawn from the run's CSVs with `--redraw` (no second evaluation of the test split).
- A shell helper accidentally called the Windows Store `python` stub and hung; it was stopped before changing anything.

**Deviations from the plan / open points**
- On valid the two dense models were tied (MiniLM ahead by 0.0053, CI including 0). On test UniXcoder is ahead by 0.0063 with a CI just excluding 0 (p = 0.0092 on R@10). The difference is small in absolute terms and its sign differed between valid runs at 256 and 128, so the report should describe the two dense models as close, with a small test-set edge for UniXcoder, and must not use this test result to change any choice. The "best dense model" for later phases stays MiniLM (team rule: highest valid MRR@10), see Decisions log.
- The report must keep the leakage caveat: both dense models' training data includes CodeSearchNet.
- The final run used CPU on Windows instead of MPS on the MacBook; this changes timings only (metrics agree on valid, see setup section).

> **Correction (2026-12-13, Phase 13b):** "byte-identical" above holds for the processed parquet files only. The processed parquet files are byte-identical. pools.json is identical in content and differs only in line endings (CRLF on Windows): its SHA-256 equals that of the Mac file after LF→CRLF conversion (Windows SHA-256: valid_pools.json b19c752f…, test_pools.json 0616d517…; Mac: 72aa5d1a…, 689a1b9a…; `Path.write_text` in text mode on Windows).

## 2026-11-28 — Phase 7: hybrid RRF + 99 real queries (FINAL TEST RUN for Phase 7)

**Author:** Yağmur Demirkaya (code written with Claude Code assistance; decisions by the team)

**Authorization.** The Phase 7 prompt explicitly authorized a FINAL TEST RUN for Phase 7 only: one test evaluation of the hybrid (c chosen on valid first and logged) and the real-query evaluation on the test pool. Both runners refuse the test split without `--final-test-run`.

**What was done**
- `src/hybrid.py`: vectorized RRF for experiments (`depth_lists`, `fuse_query`, `fused_rank_of`). Rules fixed before running: input lists cut at depth 100 by pessimistic rank (ties share the worst rank of their group; a tie group straddling the cut is left out), a document missing from a list contributes 0, fused ties pessimistic. Checked against a brute-force reference on random tie-heavy inputs (tests/test_hybrid_experiments.py).
- `src/hybrid_experiments.py` (new runner): the inputs BM25 c (robertson, k1 1.5, b 1.0) and MiniLM (len 128) are recomputed with the frozen configurations (cached embeddings), because earlier result files store only the correct item's rank. The recomputed ranks reproduce the earlier files: valid 19,791/19,791 identical for both inputs; test BM25c 19,647/19,647 and MiniLM 19,643/19,647 identical (MiniLM test embeddings were recomputed on MPS here, the Phase 6 run used Windows CPU; MRR@10 identical to 4 decimals).
- `src/real_queries.py` (new): pinned download of `resources/queries.csv` and `resources/annotationStore.csv` from github/CodeSearchNet @ `106e8274…` (MIT; git blob ids checked; SHA-256 in MANIFEST.json; parsed as plain text with `csv`), URL matching, train lookup, evaluation.
- docs/real_queries.md (new), docs/sources.md updated (real-query files, MIT license, train lookup).
- Tests: tests/test_hybrid_experiments.py, tests/test_real_queries.py. pytest 316 passed, ruff clean.

**Results — hybrid**
- Valid (full pool, n = 19,791), selection rule "highest MRR@10": c 2 → 0.5521, c 10 → 0.5520, c 60 → 0.5398. **c = 2 chosen** and logged in the Decisions log before the test run (results/20261128_223152_hybrid_valid_*). c 2 and c 10 are practically tied (c 10 has the higher R@10, 0.7932 vs 0.7883).
- Test (full pool, n = 19,647; c = 2 chosen on valid only): hybrid MRR@10 0.5462, R@1 0.4226, R@5 0.7080, R@10 0.7829 (BM25c 0.4404 / 0.3420 / 0.5733 / 0.6468; MiniLM 0.5277 / 0.4247 / 0.6653 / 0.7415). Hybrid − BM25c +0.1058 [+0.1018, +0.1096], McNemar b 2,908 / c 234, p ≈ 0; hybrid − MiniLM +0.0185 [+0.0148, +0.0225], b 1,377 / c 565, p = 6e-78 (results/20261128_223226_hybrid_test_*). The gain is in R@5/R@10; R@1 is not higher than MiniLM's (0.4226 vs 0.4247).

**Results — real queries** (results/20261128_223614_real_queries_test.json; details in docs/real_queries.md)
- Match by exact URL: valid + test only 119/2,079 Python annotation rows (5.7%) → stopped and reported as instructed. Team decision: use the train split for lookup only. With it: 1,109/2,079 (53.3%), 515/974 URLs.
- 95 queries evaluated (4 without any matched g ≥ 1), 88 for Recall@10 (7 without g ≥ 2); pool 20,133 = test 19,647 + 486 annotated functions.
- nDCG@10 / Recall@10: BM25c 0.558 / 0.670, MiniLM 0.680 / 0.838, UniXcoder 0.558 / 0.701, hybrid 0.704 / 0.890. UniXcoder − MiniLM −0.122 nDCG@10 [−0.175, −0.072]; hybrid − MiniLM +0.024 [−0.005, +0.059].
- Real queries are much shorter than docstring queries (median 4 vs 9 words). Only 3–4.3 of each top 10 are judged.

**Decisions** (all in the Decisions log)
- Hybrid rules, c = 2 from valid; Phase 7 FINAL TEST RUN authorization.
- Train split used only to look up annotated functions (deliberate exception to §2): downloaded to a temporary directory, verified against the pinned SHA-256, deleted; only the 461 matched rows kept in data/interim/train_annotated.parquet.
- Real-query rules (team): mean grade per pair (as the official `relevanceeval.py`), gain 2^g − 1, Recall relevant = g ≥ 2, unannotated = 0, exclusion rules above, pessimistic ties (lower grade first among equal scores).

**Problems / failed attempts**
- First match attempt gave 5.7%, below the 30% threshold set in the prompt; the phase was stopped and the numbers reported before anything else. A loose check (same commit + file ignoring line range: 80/974 URLs; same repository: 95/974) showed the low rate was real, not a URL-format bug.
- 878 of 989 Python query–function pairs have several judgments and 573 disagree; the prompt did not fix an aggregation rule, so the team was asked (answer: mean). The undefined Recall@10 for queries without any g ≥ 2 was also decided by the team (exclude and count).
- While writing the runner, `CHOSEN_C` was briefly typed as 60 as a placeholder; it was reset to `None` before anything ran and set to 2 only after the valid selection.

**Deviations from the plan / open points**
- Train split downloaded (lookup only), see above.
- On real queries UniXcoder falls far behind MiniLM, unlike on docstring queries; this is a hypothesis for Phase 9 (short, task-style queries), not a tested explanation. The leakage caveat stays: 222 of 240 relevant judged functions come from train, which both dense models may have seen.
- The real-query numbers are lower bounds of a sort (unjudged = 0) and biased towards systems similar to the original CodeSearchNet baselines; they are reported as a supplementary check, not as the main result.

## 2026-11-28 — Phase 8a (optional): Turkish queries, export only

**Author:** Yağmur Demirkaya (code written with Claude Code assistance; decisions by the team)

**Scope.** Export only. The test split was read only to sample queries; no metric of any kind was computed on test (or valid) in this phase. Nothing was translated by Claude Code; translations are done by hand by the team.

**What was done**
- `src/turkish_queries.py` (new; not in the original layout): samples 100 queries from the full final test pool (19,647) and writes `results/turkish_queries_todo.csv` (columns id, query_en, query_tr (empty), translator, notes (empty); UTF-8, all fields quoted). Rows 1–50 translator "Yağmur", rows 51–100 "Toprak". The script refuses to overwrite an existing CSV (it will hold the hand translations).
- Sampling rule: drop queries containing a code-shaped token (backticks / reST role, snake_case or dunder, camelCase/PascalCase hump `[a-z][A-Z]`, dotted name, call syntax `\w(`, code symbols `= [ ] { } ->`), drop queries changed by `mask_pii()`, sort the eligible ids, `default_rng(42)` permutation, first 100 in permutation order.
- Counts: 5,066 excluded by the identifier rule (pattern counts: snake 1,938, backtick/role 1,617, camel 1,562, dotted 1,066, call 544, code symbol 499; a query can match several), 0 by the privacy rule, 14,581 eligible. results/20261128_230058_turkish_queries_sample.json (counts, patterns, sampled ids; `metrics: null`).
- docs/turkish_translation_guide.md (new): natural search-box Turkish, keep identifiers and library names, no dictionary-literal translation, no MT/LLM tools, translate long queries in full, typos → notes, do not look at the code.
- tests/test_turkish_queries.py (21 tests). pytest 337 passed, ruff clean.

**Decisions**
- The identifier-exclusion rule above is a heuristic chosen in this phase (the prompt did not define "meaning depends on code identifiers"). It is deliberately broad (26% of the pool excluded) and still lets a few code-like tokens through (e.g. `*parent*`, `'n'`, `MIMEText`, `X-Object-Meta-xxx`); the guide says to keep such tokens as-is.
- Sample drawn from the full test pool (the "final test pool"), not the 1k/5k pools.

**Problems / open points**
- The sample keeps the natural length distribution: median 8 words, but some queries are long (max 121 words, several multi-sentence). These are translated in full (guide rule 6) so that 8b compares the same queries in both languages.
- The CSV contains 100 short docstring excerpts from public repositories (each under its own license); committed only so that the Turkish experiment is reproducible. The team should confirm this is acceptable.
- Phase 8b (running the models on the Turkish queries) needs its evaluation rules fixed by the team before any metric is computed.

## 2026-11-28 — Phase 8a revision: team decisions, re-sample, Phase 8b pre-registration

**Author:** Yağmur Demirkaya (code written with Claude Code assistance; decisions by the team)

**Decisions (team, before anyone translated)**
1. The code-shaped-query exclusion rule is accepted. The sample is biased toward plain-language queries; this is acceptable because the experiment compares the same queries in English and Turkish.
2. Extra rule: query length ≤ 30 whitespace words. Re-sampled with seed 42 and the 50/50 split; the CSV was overwritten this one time.
3. Committing the 100 docstring excerpts is accepted as a logged exception for reproducibility; a `source` column (function GitHub URL, naming the repository) was added for attribution.
4. Phase 8b evaluation rules pre-registered in the Decisions log (no metrics computed).

**What was done**
- `src/turkish_queries.py`: `MAX_QUERY_WORDS = 30` (`too_long` flag), `source` column, `--overwrite-unfilled` (replaces the CSV only while every `query_tr` and `notes` cell is empty; otherwise refuses). Tests: 23 in tests/test_turkish_queries.py, including the overwrite guard.
- Re-sample: 5,066 excluded by the identifier rule, 0 by privacy, 350 more by length → 14,231 eligible. New sample: results/20261128_230506_turkish_queries_sample.json; queries now 3–29 words (median 8). The earlier file results/20261128_230058_turkish_queries_sample.json is kept as a record and is superseded. The two samples have 0 ids in common: the seed is the same, but the permutation runs over a different eligible list.
- docs/turkish_translation_guide.md updated (columns, rules, counts, bias note, attribution).
- No metric was computed on any split.

## 2026-12-07 — Phase 8: translation method change (AI drafts for post-editing)

**Author:** Yağmur Demirkaya (code and drafts written with Claude Code assistance; decisions by the team)

**Decision (team, before any Phase 8 metric exists).** The Turkish queries are now **AI-drafted, human post-edited**, replacing the Phase 8a rule "translations by hand only, no MT/LLM tools". Single post-editor: Yağmur, for all 100 rows; Toprak does not translate. The report must describe the Turkish queries as "AI-drafted, human post-edited".

**What was done**
- Branch `phase-8-translations`. results/turkish_queries_todo.csv: new column `query_tr_draft` (after `query_en`) filled with Claude's draft for all 100 rows (short search-box Turkish, identifiers and library names unchanged); `translator` set to "Yağmur" for all rows; `query_tr` and `notes` left empty (no cell was filled before, so nothing was overwritten).
- docs/turkish_translation_guide.md: rule 5 is now the post-editing rule (read `query_en` and the draft, rewrite until it is how you would naturally search, never copy a draft unread, no other MT/LLM tool); rule 9 (do not look at the code) kept; rule 10 = single post-editor.
- src/check_translations.py (new; not in the original layout): `python -m src.check_translations` lists rows with empty `query_tr` and rows whose `query_tr` equals the draft (whitespace-normalized); identical rows are listed, never an error. Tests in tests/test_check_translations.py.
- src/turkish_queries.py: `query_tr_draft` added to the `--overwrite-unfilled` guard, so a re-export can never wipe the drafts.
- No metric was computed on any split; Phase 8b not started.

**Deviation from plan / caveats**
- The Phase 8a guide forbade MT/LLM tools; this is a deliberate method change, logged here and in the Decisions log. Phase 8b now measures the models on AI-drafted, human post-edited Turkish, not on independently human-written Turkish; post-edited text can stay closer to the draft's wording than a fresh human translation would (post-editing bias). The check script's count of unedited rows should be reported.
- The 50/50 translator split recorded in the Phase 8a sample JSON (results/20261128_230506_turkish_queries_sample.json, `translators`) no longer describes who translated; the CSV's `translator` column is authoritative.

## 2026-12-07 — Phase 8: diagnosis of commit ff423a4 and a markdown post-editing workflow

**Author:** Yağmur Demirkaya (code written with Claude Code assistance; diagnosis checked and decisions by the team)

**Diagnosis.** Commit ff423a4, "Phase 8: post-edited Turkish translations (100 rows)", did **not** contain any translations. Its message is inaccurate. `git diff 099530c ff423a4 -- results/turkish_queries_todo.csv` shows 3 changed lines and 3 changed cells, all in the right structure (101 lines incl. header, 7 quoted fields per row, CRLF line endings unchanged):
- row 46 (test-002804), `notes`: "" → "İngilizcesi belirsiz"
- row 97 (test-005314), `notes`: "" → "İngilizcesi belirsiz"
- row 84 (test-007513), `query_en`: "\*\*Description\*\* Update the alert with the given id" → "Description Update the alert with the given id" (an edit to the source query, which must never change; most likely meant for the draft "\*\*Açıklama\*\* …" in the next column)

`query_tr` was empty in all 100 rows and `query_tr_draft` was unchanged. The working tree was clean (no uncommitted changes), and no other copy of the CSV was in the repo. So the post-editing was either never saved to this file or done somewhere else (e.g. a spreadsheet app that never wrote back to the file). Nothing that git can see was lost. It was **not** a case of edits typed into `query_tr_draft`, and the CSV structure was not broken.

**Fix.**
- `query_en` of test-007513 restored to the 099530c text (one cell). Both `notes` kept (the post-editor's own notes, right column).
- Validation against 099530c: 100 rows, 7 columns in the same order, `id`, `query_en`, `query_tr_draft`, `query_tr` (empty), `translator`, `source` identical; only `notes` differs, in rows 46 and 97.

**New workflow (method unchanged: AI-drafted, human post-edited).**
- results/turkish_postedit.md: one block per CSV row, in CSV order (`### <row> (<id>)`, `EN: <query_en>`, `TR: <query_tr if filled, else the AI draft>`). All 100 TR lines currently hold the draft because no `query_tr` was filled. The post-editor edits only the TR lines.
- src/apply_postedit.py (new; not in the original layout): `--export` creates the .md and never overwrites it; `--check` validates only; `--apply` validates the file (exactly 100 blocks, row numbers, ids, order and EN text match the CSV, no empty TR, each TR on one line), writes the TR lines into `query_tr` only (same columns, all fields quoted, same line endings, atomic replace after a re-read check that every other cell is unchanged), then runs `src.check_translations` (rows identical to the draft are listed). 14 tests in tests/test_apply_postedit.py (pytest: 357 passed; ruff clean), on temporary files only. `--apply` was **not** run on the real files; `--export` and the read-only `--check` were.
- docs/turkish_translation_guide.md: the .md workflow is now the recommended way to post-edit.

**Problems / lessons.** Editing one column of a 7-column CSV is error-prone: one source cell was changed and no translation reached the file. Before committing translations, run `python -m src.check_translations` and read its "query_tr filled" count. No metric was computed; Phase 8b not started.

## 2026-12-09 — Phase 8: post-editing record (before Phase 8b)

**Author:** Yağmur Demirkaya (log written with Claude Code assistance; post-editing by the team)

**What was done (recorded before any Phase 8b metric was computed)**
- The 100 AI drafts were post-edited by **two people** in results/turkish_postedit.md and applied to `query_tr` with `src.apply_postedit --apply` (commit 7ecd201):
  - rows 1–50: Yağmur Demirkaya. She read every row in full and changed none (50/50 identical to the draft).
  - rows 51–100: Toprak Tahir Omaç. He changed 6 rows (commit c430001): 52 (shortened, "dictionary"/"dict" mix removed), 57 ("tekil" → "benzersiz"), 67 ("… isteğe bağlı olarak sorguyla filtrele"), 71 ("url'i" → "URL'yi"), 84 (leftover "Açıklama" from the `**Description**` markup removed), 99 ("model'in" → "modelin", "index'leri" → "indeksleri"). The other 44 rows are identical to the draft.
- Method is unchanged: **AI-drafted, human post-edited**. This supersedes the 2026-12-07 note "single post-editor Yağmur; Toprak does not translate".
- `python -m src.check_translations`: 100/100 `query_tr` filled, 0 empty, 94 identical to the draft (Yağmur 50, Toprak 44).

**Decisions / notes for the report**
- The Turkish queries are **code-mixed**: Turkish with English technical terms and identifiers kept (dict, key, backend, URL, alert, id, …), as Turkish developers write them. The report must say so, because these English terms let BM25 match even on Turkish queries.
- The CSV's `translator` column still reads "Yağmur" for all 100 rows (written when there was one post-editor). It was not changed; the row ranges above are authoritative.
- Post-editing bias: 94 of 100 rows are the unchanged AI draft, so Phase 8b mostly measures the models on AI-drafted Turkish that a native speaker found acceptable, not on independently written human queries.

## 2026-12-09 — Phase 8b: Turkish queries, FINAL TEST RUN

**Author:** Yağmur Demirkaya (code written with Claude Code assistance; rules, post-editing and decisions by the team)

**What was done**
- `python -m src.check_translations` (before running anything): 0 empty `query_tr`; 94 unedited rows (Yağmur 50/50, Toprak 44/50).
- results/turkish_queries.csv = byte copy of the validated results/turkish_queries_todo.csv (todo file kept unchanged).
- paraphrase-multilingual-MiniLM-L12-v2 safetensors weights downloaded at the pinned revision `e8f8c211`; SHA-256 matched the pin; `modules.json` = Transformer + Pooling only (allowlisted), and our encoder L2-normalizes.
- src/turkish_experiments.py (new): it validates the query file (same ids and order as the Phase 8a sample, no empty `query_tr`, `query_en` equal to the processed query) and runs the 4 frozen methods on the full test pool (19,647 documents) with `query_en` and `query_tr`. It then writes 8 result JSONs, a summary, a table CSV and a per-query CSV, and runs the pre-registered bootstrap comparisons. 8 tests in tests/test_turkish_experiments.py (synthetic data). pytest: 365 passed; ruff clean.
- docs/turkish_queries.md: method, code-mixed note, results, comparisons, limitations, 5 examples (fixed pattern rules, first row in CSV order; `mask_pii` applied, source repo linked). docs/model_notes.md, docs/sources.md: multilingual weights now downloaded.

**Results (test, n = 100, tendencies only; results/20261209_214521_turkish_test_*)**

| Method | MRR@10 EN | MRR@10 TR | Δ TR − EN [95% CI] |
|---|---|---|---|
| BM25 c | 0.341 | 0.166 | −0.175 [−0.246, −0.100] |
| MiniLM | 0.535 | 0.153 | −0.383 [−0.472, −0.286] |
| UniXcoder | 0.507 | 0.084 | −0.423 [−0.505, −0.346] |
| Multilingual MiniLM | 0.248 | 0.175 | −0.073 [−0.124, −0.024] |

Multilingual-TR − MiniLM-EN: −0.361 [−0.457, −0.264]. Every method is worse on Turkish. The English-trained dense models lose the most. The multilingual model is the most stable, but it is weak even on English. BM25 keeps some performance only through the English terms in the code-mixed queries: 26 of its 27 TR top-10 hits share a term with the EN query, and 14 TR queries have no in-vocabulary BM25 term at all.

**Checks.** The EN ranks of BM25c, MiniLM and UniXcoder equal the Phase 6 per-query ranks for all 100 ids. On this sample BM25c EN is 0.341, against 0.440 on the whole test pool; this is expected because Phase 8a excluded code-shaped queries.

**Deviations / notes**
- McNemar was not run: the 8b pre-registration lists only the bootstrap. The bootstrap is reported for all three metrics.
- Per-query BM25 term counts are an extra descriptive statistic, added to support the code-mixed note; they are not a pre-registered metric.
- The CSV `translator` column ("Yağmur" for all rows) was not corrected; the post-editor by row range is recorded in docs/turkish_queries.md and the Decisions log.
- No failed attempts. Nothing was tuned, and no setting changes because of these results.

## 2026-12-09 — Phase 9a: error analysis export

**Author:** Yağmur Demirkaya (code written with Claude Code assistance; sampling rules, category scheme review and labeling by the team)

**What was done**
- src/error_analysis.py (was an empty stub): Phase 9a export plus the Phase 9b helpers.
  - Export (`python -m src.error_analysis export`): reads the stored per-query ranks of the Phase 6 FINAL TEST RUN (full pool) and the Phase 7 hybrid run. **No metric was computed on test.** Groups compare BM25 c (k1 1.5, b 1.0) with MiniLM len 128 (the "best dense model", Decisions log 2026-11-17); fail = rank > 10. Eligible queries: BM25 fails / MiniLM succeeds 3,461; MiniLM fails / BM25 succeeds 1,599; both fail 3,479. The first two equal Phase 6's McNemar discordant counts b and c. 40 per group were sampled with one `default_rng(42)` in fixed group order (eligible ids sorted; sampled ids sorted).
  - The result files hold ranks only, so the top-3 returned functions of BM25 c, MiniLM and UniXcoder were recomputed with the frozen configurations for the 120 sampled queries only (document embeddings from the checksummed cache). Recomputed rank of the correct function = stored rank for 120/120 queries per method. Displayed top-3 ties: lower document index; rank columns are the stored pessimistic ranks.
  - Outputs: results/error_analysis.csv (120 rows: id, group, query, function name, docstring-stripped code, ranks of BM25 a/c, MiniLM, UniXcoder, hybrid, top-3 per method (id, source URL, score, code), query words, code lines, token counts, truncation flags for MiniLM/UniXcoder at 128, characters inside MiniLM's window, source URL, empty `label_yagmur`, `label_toprak`, `notes`); results/error_analysis_cases.md (read-only view, MiniLM's 128-token cut marked); blank label sheets results/error_labels_{yagmur,toprak}.csv (`row, id, group, label, notes`); results/20261209_220622_error_analysis_export.json (sampling rule, eligible counts, ids, groups, stored ranks, rank agreement, SHA-256 of every output). All text cells passed through `mask_pii` (0 cells changed in this sample).
  - 9b helpers: `category_distribution` (count and share per group + all), `cohens_kappa` (textbook §3.9; NaN when p_e = 1), `confusion_matrix` (all 7 categories), `check_sheet`, `merge_labels` / `write_merged` (only label/notes cells may change; re-read check), `verify_export_files`. CLI: `check --labeler <name>`, `verify`, `merge`.
- docs/error_labeling_guide.md: 7 categories with definitions, "not this category if" rules, one illustrative example each (constructed, **not** taken from the sample, so the guide pre-labels no case), a fixed decision order (4 → 3 → 1 → 5 → 6 → 2 → 7; first "yes" wins), blind-labeling rules and the file workflow.
- tests/test_error_analysis.py: 27 tests on synthetic data (groups, sampling, rank loading, export frame and masking, markdown fences and cut marker, label parsing, sheet checks, merge, verify, distribution, confusion matrix, kappa incl. a hand-computed and a classic 2-category example). pytest: 392 passed; ruff clean.

**Decisions**
- error_analysis.csv and error_analysis_cases.md contain ~1,200 full third-party functions, so they are **gitignored** (team decision; the repo becomes public at submission). They were generated once on Yağmur's MacBook and are sent to Toprak outside the repo; `python -m src.error_analysis verify` checks the copies against the SHA-256 in the export log. Committed: code, guide, export log JSON (ids, groups, ranks; no third-party text) and the two blank label sheets.
- Labels go into a separate small sheet per labeler, not into the 58-column CSV, because editing one column of a large CSV went wrong in Phase 8 (commit ff423a4). `merge` writes both into the CSV only after both sheets are complete.

**Problems / failed attempts**
- The first export run (20261209_220259) wrote no checksums or ranks into its log. Before anything was shared or committed, its five untracked outputs were deleted and the export was rerun with the updated code (20261209_220622). The CSV, the cases file and the sheets were byte-identical to the first run (SHA-256 compared).

**Deviations from plan**
- Extra columns beyond the request: function name, hybrid and BM25 a ranks, UniXcoder top-3, token counts, `minilm_visible_chars`. Extra files: the cases markdown and the label sheets.
- Labels not filled (as instructed). Phase 9b not started.

## 2026-12-09 — Phase 9a: labeling subset (120 → 60), before any labeling

**Author:** Yağmur Demirkaya (code written with Claude Code assistance; decision by the team)

**Decision.** To fit the time budget, the labeling sample was reduced from 120 to **60 cases (20 per group)** before anyone labeled. Phase 9b results will be reported as tendencies.

**What was done**
- Subset rule: the first 20 ids of each group in the **seeded draw order** (`default_rng(42)`), sorted by id. The draw was recomputed from the stored final ranks and reproduces the logged 120-id export sample exactly. We used the draw order rather than the export's id-sorted order because ids follow the raw file order, which is grouped by repository. The first 20 by id would cover only the lower part of the id range (up to test-012295); the draw-order subset is a uniform random subsample of each group.
- results/error_analysis.csv and results/error_analysis_cases.md were not changed (still gitignored; `verify` OK, SHA-256 as in the export log).
- The two label sheets were regenerated with only the 60 rows (`row, id, group`; export row numbers kept, so they match the case numbers in the cases file). They were still blank; `subset` refuses to rewrite a sheet that already holds a label or note. Recorded in results/20261209_222836_error_analysis_label_subset.json (ids, rows, draw positions, sheet SHA-256; supersedes the 120-row sheet checksums in the export log).
- src/error_analysis.py: `draw_groups` (draw order; `sample_groups` = its sorted form, unchanged result), `label_subset`, `make_label_subset` (CLI `subset`), `latest_subset_ids`, `labeling_rows`. `check_sheet`/`merge_labels` take the subset ids: only those rows are labeled, and the other export rows keep empty labels. New 9b helpers: `labeled_rows` (rows with both labels in a merged export) and `label_pairs` (both sheets → one table, no export needed). `category_distribution`, `cohens_kappa` and `confusion_matrix` work unchanged on these 60-row tables.
- docs/error_labeling_guide.md: a new section lists the 60 rows/ids per group, so labelers skip the other 60 cases in the cases file. No separate 60-case view was generated.
- tests: 4 new tests (subset rule, check/merge/analysis on a subset, `make_label_subset` end to end and its refusal on a filled sheet). pytest: 396 passed; ruff clean.

**Notes.** PR #10 had already been merged when this change was requested, so it goes in a follow-up PR from branch `phase-9a-label-subset`.

## 2026-12-10 — Phase 9a: labeling-subset rule confirmed

**Author:** Yağmur Demirkaya

- The team (Yağmur) confirmed the **draw-order** rule for the 60-case labeling subset: the first 20 ids per group in the seeded `default_rng(42)` draw order, i.e. a random subset of each group. The alternative, the first 20 rows of the id-sorted export, was rejected because it covers only the lower id range.
- Nothing was regenerated: results/20261209_222836_error_analysis_label_subset.json and the two 60-row sheets stay as they are. The export files are unchanged. Confirmed before any labeling.

## 2026-12-10 — Phase 9a addendum: labeling design B (AI pre-labels, human verification)

**Author:** Yağmur Demirkaya (code and pre-labels by Claude Code; decision and verification by the team)

**Decision.** Before any human label existed, the labeling design was changed, for time reasons, from two blind human labelers (Yağmur and Toprak each labeling all 60 cases) to **AI pre-labeling + human verification**. Claude labels all 60 cases, and each verifier checks 30 of them (Yağmur 30, Toprak 30; 10 per group each). The report must describe the labels as **"AI pre-labeled, human-verified"**. It must report the agreement rate (agree / 60, per verifier and per group) and Cohen's kappa between Claude's labels and the final labels. It must also note **anchoring bias**: verifiers saw the AI label first, so agreement is an upper bound on independent agreement.

**What was done**
- Claude labeled the 60 cases of the labeling subset, reading only docs/error_labeling_guide.md and results/error_analysis_cases.md (the gitignored export view; checksums verified first). For each case Claude read the query, the correct function and the failing method's top 3, and applied the decision order 4 → 3 → 1 → 5 → 6 → 2 → 7. Output: results/error_labels_claude.csv (`row, id, group, claude_label, claude_reason`; one sentence per row, function names only, no third-party code). Claude's label counts (bm25_fail / minilm_fail / both_fail): 1 = 1/5/6, 2 = 14/2/5, 3 = 2/3/6, 4 = 1/1/1, 5 = 0/2/0, 6 = 1/4/1, 7 = 1/3/1. These are pre-labels, not results; the final labels come after verification.
- `python -m src.error_analysis make-verify` split the rows: within each group, in the seeded draw order of the labeling subset, rows alternate between Yağmur and Toprak, giving 10 per group each. It wrote results/error_verify_yagmur.csv and results/error_verify_toprak.csv (Claude's columns + empty `verdict`, `final_label`, `notes`) and results/20261210_105746_error_analysis_verify_split.json (rule, assignment ids/rows, SHA-256 of the Claude sheet and both sheets).
- New commands: `check-verify --verifier <name>` (validates columns, unchanged Claude cells, allowed values, the agree/change rule — agree ⇒ final_label = claude_label; change ⇒ a different label + a note; reports progress; writes nothing) and `merge-verify` (both sheets complete ⇒ results/error_labels_final.csv + results/<ts>_error_analysis_verification.json with agreement overall/per verifier/per group, Cohen's kappa Claude vs final, confusion matrix; never overwrites).
- Retired, unused: the blind-labeling sheets results/error_labels_{yagmur,toprak}.csv (removed from the repo; they were blank) and the `check`, `merge` and `subset` commands with `check_sheet`, `merge_labels`, `write_merged`, `labeled_rows`, `label_pairs`. `cohens_kappa` and `confusion_matrix` are kept, now for Claude vs final labels. `export` and `make_label_subset` are kept as a record of how the sample was made. The gitignored export files are unchanged (`verify` OK).
- docs/error_labeling_guide.md: the intro, files and rules now describe design B. New sections "Who verifies which rows" (the 30 rows per verifier) and "How to verify" (open the case, read the query, the correct function's name and first lines and the failing method's top result, decide yourself, then read Claude's reason; agree only if you would have chosen the same label; never agree without opening the case). The categories and the decision order are unchanged.
- tests/test_error_analysis.py: the retired-path tests were removed and 13 new tests added (Claude sheet checks, draw-order split incl. the 10-per-group shape, every verify rule, edited Claude cells, merge, agreement and kappa, end to end with refusal to overwrite). pytest: 406 passed; ruff clean.

**Deviations from plan / limitations**
- This replaces the human–human kappa planned on 2026-12-09. Agreement between Claude and the verifiers is not inter-annotator agreement between independent humans, and anchoring inflates it.
- Several cases fit more than one category. Claude picked the first category in the decision order and named the second cause in the reason ("also 5", "also 1", "also 2"). Borderline choices worth a close look: rows 3 and 42 (label 4 for a partly wrong or noisy query), 50 and 55 (label 5 although the name is visible), and the "wrapper/caller does the same job" cases labeled 3 (9, 47, 61, 102, 119).
- results/error_analysis_cases.md still tells readers to label in error_labels_<name>.csv. It is checksummed and gitignored, so it was not regenerated; the guide is authoritative.

## 2026-12-10 — Phase 9: Yağmur's verification of 30 AI pre-labels

**Author:** Yağmur Demirkaya (verifier); check, commit and log entry by Claude Code

- Yağmur verified her 30 rows (10 per group) in results/error_verify_yagmur.csv. `python -m src.error_analysis check-verify --verifier yagmur`: sheet valid, 30/30 done, **agree 27, change 3**.
- Changes (claude_label → final_label): row 44 (test-003591, minilm_fail_bm25_ok) 2 → 7; row 86 (test-003626, both_fail) 7 → 2; row 104 (test-011429, both_fail) 1 → 2. Reasons are in the sheet's `notes`.
- Toprak's 30 rows are still pending; `merge-verify` (final labels, agreement, kappa) has not been run.

## 2026-12-10 — Phase 9b: verification merged, category distribution, illustrative cases

**Author:** Yağmur Demirkaya (code, analysis files and docs by Claude Code; labels verified by the team; interpretation to be written by the team)

**What was done**
- Branch `phase-9b-analysis` from an up-to-date main, merging `phase-9-verify-yagmur` and `phase-9-verify-toprak` (no conflicts). Toprak's branch held only the verification sheet and no log entry, so this entry records it. Toprak verified 30 rows in results/error_verify_toprak.csv: **agree 28, change 2**, with row 88 (test-003936, both_fail) 2 → 6 and row 105 (test-011483, both_fail) 2 → 4. No verdict, label or note was changed while merging.
- `check-verify` passed for both sheets (yagmur 30/30, agree 27 / change 3; toprak 30/30, agree 28 / change 2).
- `merge-verify` wrote results/error_labels_final.csv and results/20261210_140950_error_analysis_verification.json. Agreement with Claude's pre-labels: **55/60 = 91.7%** overall; Yağmur 27/30, Toprak 28/30. By group: BM25 fails 20/20, MiniLM fails 19/20, both fail 16/20. **Cohen's kappa (Claude vs final) = 0.895** (p_o 0.917, p_e 0.210). Anchoring bias applies (verifiers saw the AI label first).
- New command `python -m src.error_analysis analyze`, with `select_cases`, `distribution_markdown`, `plot_distribution`, `case_details` and `analyze`. It writes results/20261210_141203_error_analysis_{9b.json, distribution.csv, distribution.md, fig_categories_by_group.png} (300 dpi; grouped bars with the categories on the x axis and one bar per failure group; the n = 60 caveat is in the figure and the caption). It reads the gitignored export only for the case details, after checking its SHA-256. It never overwrites.
- Final distribution (BM25 fails / MiniLM fails / both fail, n = 20 each): 1 ambiguous/short 1/5/5; 2 vocabulary mismatch 14/1/5; 3 equivalent function 2/3/6; 4 docstring ≠ code 1/1/2; 5 truncated 0/2/0; 6 misleading name 1/4/2; 7 other 1/4/0.
- Illustrative cases. Rule (from the Phase 9b prompt, fixed before the distribution was computed): per group, the 2 most frequent final categories, with count ties going to the lower code; for each, the first case in the seeded draw order. Two ties were resolved by the rule: MiniLM fails 6 vs 7 (4 each), and both fail 1 vs 2 (5 each). The cases are test-002049 (2), test-010163 (3), test-014925 (1), test-020364 (6), test-011292 (3) and test-007837 (1). They are shown with query (mask_pii applied, nothing masked), function names, repository attribution and ranks; no code is shown.
- docs/error_analysis.md: sample, design, agreement and kappa, confusion matrix, the 5 changed rows, distribution table and figure, the 6 cases, limitations, and an **empty "Interpretation (written by the team)" section**.
- tests: 3 new tests (case rule with ties and draw order, markdown table and PNG, case details with masking). pytest: 409 passed; ruff check clean.

**Deviations / problems**
- The first figure render had overlapping category labels on the x axis. Those four uncommitted output files (timestamp 20261210_141149) were deleted, the labels were wrapped, and `analyze` was re-run (20261210_141203). The numbers did not change.
- Claude's pre-label counts were already in the Phase 9a log before the case rule was fixed. The rule itself came from the user's prompt and does not depend on the counts beyond what it states.
- The "All" column weights the three groups equally (20 each), so it is not an estimate over all test failures.

## 2026-12-10 — Phase 9b: draft interpretation, tie-break record, AI disclosure wording

**Author:** Yağmur Demirkaya (interpretation text, docs and log drafted with Claude Code; to be reviewed by the team)

**What was done**
- docs/error_analysis.md §7, renamed to plain "Interpretation": two short paragraphs **drafted with Claude Code and to be reviewed by the team** (marked as such in the section). Facts only from results/error_labels_final.csv, results/20261210_140950_error_analysis_verification.json and the distribution table: (1) dominant category per failure group (BM25 fails: vocabulary mismatch 14/20; MiniLM fails: no dominant category, ambiguous/short 5/20; both fail: equivalent function 6/20) and what category 3 (11/60) means for single-answer evaluation; (2) limitations: n = 60, anchoring bias (55/60, kappa 0.895), lowest agreement in the both-fail group (16/20, 4 of the 5 changes).
- Illustrative-case tie-break recorded correctly: "equal counts → lower category code" was a mechanical rule added after the ties appeared; it affects only which examples are shown, no number. docs/error_analysis.md §5 and the `CASE_RULE` text in src/error_analysis.py now say so; Decisions log entry added.
  - Withdrawn — see the following entry.
- Generative-AI disclosure wording (CLAUDE.md §8, Decisions log) now covers documentation drafts as well as code, Turkish query drafts and error-analysis pre-labels.

**Deviations / problems**
- The previous Phase 9b entry and the first version of docs/error_analysis.md §5 said the tie-break was part of the rule fixed before the distribution; that was inaccurate and is corrected here (append-only: the earlier entry is not edited). results/20261210_141203_error_analysis_9b.json still contains the old `case_rule` text; result files are not edited, and no number changes.
- The earlier plan was an interpretation written entirely by the team; it is now a Claude Code draft for team review.

## 2026-12-10 — Phase 9b: tie-break correction withdrawn, §7 header

**Author:** Yağmur Demirkaya (check, edits and log entry by Claude Code)

- Git history check: the tie-break in `CASE_RULE`/`select_cases` and results/20261210_141203_error_analysis_9b.json were committed together (3c7a6da), and the result file's `case_rule` text already contains the tie-break. The history therefore cannot show that the tie-break was added after the ties appeared; the records written at the time say it was pre-fixed. The previous entry's correction was based on a misreading and is withdrawn (Decisions log). The original wording of docs/error_analysis.md §5 and `CASE_RULE` is restored (identical to 3c7a6da). The previous entry is not edited.
- docs/error_analysis.md §7: the "Drafted with Claude Code" line is removed, and the header stays the plain "Interpretation". The previous log entry and the AI disclosure in CLAUDE.md §8 record that the text was drafted with Claude Code for team review.


## 2026-12-10 — Phase 10: README, demo, security & reproducibility audit

**Author:** Yağmur Demirkaya (code, README, audit and log drafted with Claude Code; to be reviewed by the team)

**What was done**
- README.md rewritten: purpose; problem, input, output and limits; setup from requirements-lock.txt; data download (no data included, CodeSearchNet license note, logged exceptions); `python -m src.run_all` and `--quick`; demo command; results summary copied from the result files (final test table including the Phase 7 hybrid, pool-size table, 99 real queries, Turkish queries, error analysis); limitations (model leakage, docstrings vs real queries, truncation, single-answer evaluation, code-mixed Turkish queries, AI pre-labeled error analysis); sources and licenses; the generative-AI disclosure worded as in CLAUDE.md §8; team contributions from this log and the git history.
- Demo: app/demo.py (Streamlit) with backend src/demo_search.py (new, not in the original layout). One query box (max 200 characters) and three columns with the top 10 of BM25 c, MiniLM len 128 and the hybrid (RRF c = 2, depth 100). Pool = valid full pool (19,791), because the test split is reserved for FINAL TEST RUNs. Code is shown masked (`mask_pii`, max 40 lines) with `st.code`; function name, repository, path and URL appear as plain text. .streamlit/config.toml binds the server to localhost with usage statistics off, and the app refuses a non-loopback address. tests/test_demo_search.py: 9 tests (query limits, masking, attribution, hybrid = Phase 7 fusion, empty BM25 case, static checks that the app uses no markdown/HTML and no `unsafe_allow_html`).
- Demo checked by running it: the server listened on 127.0.0.1 only; Streamlit `AppTest` with the query "read a json file into a dict" rendered 3 columns × 10 code blocks; an empty query gives a warning; with `server.address = 0.0.0.0` only the refusal is shown. A browser check with Playwright was not possible (no Chrome installed; not installed for this).
- docs/sources.md: package licenses filled in from installed package metadata (was "TBD (Phase 10 audit)").
- docs/audit.md: pip-audit, secret/personal-data scan, hygiene and third-party content, unsafe-code grep, demo checks, clean-clone reproducibility.

**Results**
- pip-audit: only filelock 4.2.9 (transitive, via huggingface_hub/torch) has known advisories, 30 of them, fixed in 4.3.0. All concern multi-account shared lock directories or lock classes our dependencies do not use, so the risk is low here. The upgrade is a dependency change and waits for a team decision (§5 rule 9). No other package has advisories.
- Secret scan: no real secret; all email/token hits are synthetic test fixtures or regex definitions. No full third-party function is tracked; short excerpts are covered by the logged exceptions or the excerpt policy in docs/sources.md. No notebook is tracked. The grep for `trust_remote_code`, `pickle`, `eval(`, `exec(` and `allow_pickle=True` found nothing unsafe.
- Reproducibility: a clean clone of the pushed branch with a fresh venv from requirements-lock.txt gave pytest 408 passed + 10 skipped (no data), then 418 passed after `run_all --quick` (exit 0, 369 s including downloads). All 27 manifest checksums are identical, and the quick-run metrics and per-query ranks of all four methods are identical to ours (0/1,000 ranks differ).
- pytest 418 passed, ruff clean (main project).

**Problems / deviations**
- `python3.11` on PATH resolves to the project's .venv, so the fresh venv was created from the base interpreter (/opt/homebrew/opt/python@3.11).
- `.env.example` was not opened during the audit, because the project's permission rules block reading `.env*` files. A reviewer should confirm that it lists names only.
- docs/data_prep.md quotes one-line queries by id without a repository column (noted in docs/audit.md for the team).
- The temporary clone (outside the project) is kept until the team approves deleting it.

## 2026-12-10 — Phase 10 follow-up: filelock 4.3.0, data_prep attribution, README demo note

**Author:** Yağmur Demirkaya (approvals and decisions; changes, checks and log entry by Claude Code)

**What was done (team approval of the Phase 10 open points)**
- filelock 4.2.9 → 4.3.0 in `.venv` (`pip check`: no broken requirements); requirements-lock.txt regenerated, and only the filelock line changed. pip-audit on `.venv` and on the lock file: no known vulnerabilities. pytest 418 → 419 passed (one new test, see below); ruff clean. `run_all --quick` (results/quick/20261210_211710_*) vs the run before the upgrade (20261210_204621): identical metrics and per-query ranks for BM25 a, BM25 c, MiniLM and UniXcoder (0/1,000 differ). The dense embeddings came from the checksum-verified cache; filelock only affects download locking.
- docs/data_prep.md: the language-filter example tables now have a `source` column (function GitHub URL), for attribution consistent with the other docs. `language_comparison` keeps `url`, and `_lang_rows` renders it. The doc was re-rendered from the committed summary results/20261105_235821_prepare_data.json with `process_split`, without re-running `prepare_data.main()` (which would rewrite processed data, results and docs/leakage_check.md). Diff: 49 example rows gained only the URL cell, plus 3 table headers and the note line; no number changed. New test `test_language_tables_show_source_url`.
- README: the demo section states explicitly that the demo searches the valid pool (19,791 functions), so the test split stays untouched.
- docs/audit.md §1, §3 and §6 updated; CLAUDE.md Decisions log and phase status updated.

**Problems / deviations**
- Deleting the temporary clone (approved) was not done by Claude Code: `rm -rf` is blocked by the project's permission rules, and the rules forbid working around a block. The folder is outside the project and must be deleted by hand.

## 2026-12-10 — Phase 11: Report pack

**Author:** Yağmur Demirkaya (pack, generator, drafts and log entry by Claude Code; to be reviewed by the team)

**What was done**
- Branch `phase-11-report-pack`. No new experiment: no model was loaded and no split was searched. Every number comes from committed results files.
- `src/report_pack.py` (new; not in the original layout) with `src/report_pack_claims.py`: `python -m src.report_pack` reads the results files listed in `SOURCES`. It writes 16 tables to docs/report_pack/tables/ (CSV with raw values; Markdown in Turkish number format with a draft Turkish caption and the source files), 7 figures to docs/report_pack/figures/ (300 dpi PNG, Turkish labels, drawn only from the table values), an index (docs/report_pack/README.md) and docs/report_pack/numbers_check.md. `--check` runs the checks without writing.
- Tables: data filters, valid selection, final test table incl. the hybrid, paired comparisons, pool size, length buckets, truncation, real queries (setup, metrics, comparisons), Turkish queries (metrics, comparisons), error categories, label agreement, confusion matrix, timing. Figures: test metrics by method (5 methods), MRR@10 vs pool size, length buckets, truncation, real queries, Turkish EN vs TR, error categories. The original English figures in results/ are kept unchanged.
- numbers_check.md: 503 numbers mapped to file and field. 181 consistency checks: table CSV = summary = per-run JSON = values recomputed from the stored per-query ranks; McNemar b/c/p and ΔMRR@10 recomputed; hybrid inputs equal to Phase 6; Turkish EN ranks equal to Phase 6; error-label distribution, agreement and kappa recounted from results/error_labels_final.csv; eligible group sizes recounted from the Phase 6 ranks; filter arithmetic. 140 quoted numbers checked in README.md, CLAUDE.md, PROJE_GUNLUGU.md and the pack documents at their printed precision. Result: **0 mismatches**.
- Hand-written drafts (the generator never touches them): report_outline_tr.md (TÜBİTAK 2209-A sections; bullet points: content, source file / table / figure, textbook section), planned_vs_actual.md (plan of 26 Oct 2026 vs. what was done; timeline; failed attempts; logged exceptions), references.md (APA 7), ai_disclosure_tr.md (CLAUDE.md §8 in Turkish, with the Turkish-query and error-label details).
- tests/test_report_pack.py: 11 tests (number formats, CI columns in CSV, claim checker on a wrong number and a missing quote, all consistency checks and claims on the real files, table/fact wiring, final-table values, pack written to a temporary folder with 300-dpi PNGs under 5 MB and deterministic tables). pytest: 430 passed; ruff clean.

**Results / findings of the number check**
- No mismatch between results files, tables and the numbers quoted in the docs.
- Two values need care in the report (numbers_check.md §4): (1) the Phase 3 log's "246 / 205" regex-fallback functions after filtering comes from the first prepare_data run; the current run gives valid 245 (test 205 unchanged). (2) The real-query match rate without train, 119/2,079 = 5.7%, counts raw URL matches (74 test + 45 valid); the results file also stores 107 (5.1%) matches whose function survived the data filters. Table 8 shows both.
- The Turkish post-editing counts were recomputed from results/turkish_queries.csv: 94/100 rows identical to the draft; the 6 changed rows (52, 57, 67, 71, 84, 99) are all in Toprak's range.

**Problems / failed attempts**
- First figure versions: the pool-size labels of MiniLM and UniXcoder overlapped (the lines nearly coincide), and the error-category legend covered a bar label. Fixed by placing MiniLM's labels below its line, a taller pool-size figure with y from 0.2, and the legend below the plot. Each version was checked by looking at the PNG.
- A patch script with a quoting error did not apply; it was rewritten and re-run (nothing was written by the failed run).

**Deviations from plan / open points**
- The original plan (Proje_Plani, 26 Oct 2026) is not in the repo; planned_vs_actual.md was written from the team's copy.
- references.md: DOIs, page and volume numbers were added in this phase (docs/sources.md has none) and must be checked against the publishers' pages. The textbook's author/publisher is missing. The Reimers & Gurevych (2020) link to the multilingual model needs the check that docs/model_notes.md asks for. Model years are to be confirmed.
- New decisions taken in this phase and open for team review: Turkish number format in Markdown tables and figures; figures redrawn in Turkish; a color per method (validated categorical palette, value labels on every bar); timing table from the valid runs.

## 2026-12-13 — Phase 12: Translate-then-search for Turkish queries

**Author:** Yağmur Demirkaya (decisions and FINAL TEST RUN authorization; model check, code, run, docs and log entry by Claude Code; to be reviewed by the team)

**Why**
- Phase 8b left an open question: Turkish queries lose a lot (best Turkish MRR@10 0.1746, multilingual MiniLM, vs 0.5353 for English MiniLM on the same 100 queries). This add-on measures one simple fix: translate the Turkish query to English with a local MT model, then search with the frozen English pipelines. It is the last code change before code freeze. No earlier result, data file or decision was changed.

**What was done**
- Branch `phase-12-translate-then-search`.
- **Model check (Step 1).** Helsinki-NLP/opus-mt-tr-en (MarianMT, Apache-2.0): main (`19c65427`) has only `pytorch_model.bin` (pickle, legacy torch format) and `tf_model.h5`. Two SFconvertbot PRs add `model.safetensors` (same SHA-256). `refs/pr/3` (`a01ed04b`) has main as parent and changes only `.gitattributes` + adds the safetensors file; `refs/pr/1` is based on an older main, so `refs/pr/3` is pinned. Equality check without unpickling: main's `.bin` was downloaded into a temporary quarantine folder and only searched as raw bytes. All 256 safetensors tensors (float32) occur byte-for-byte in it with the correct element-count header, and the matched storages tile the file to EOF (the one gap is a second, identical copy of the sinusoidal position table, checked separately). Weights and config/tokenizer files are identical, so outputs are identical. The `.bin` was deleted. Details in docs/model_notes.md.
- New dependency `sentencepiece==0.2.3` (needed by MarianTokenizer; authorized in the Phase 12 prompt). requirements-lock.txt regenerated (only that line added). pip-audit: no known vulnerabilities. `sacremoses` is not installed.
- `src/translate.py` (new): pinned spec `TRANSLATOR`, allowlisted download with SHA-256 in data/MANIFEST.json, `Translator` (safetensors only, no `trust_remote_code`, greedy `num_beams=1`, `do_sample=False`, `max_new_tokens=128`, batch 1, CPU).
- **Pre-registration (Step 2):** docs/translate_then_search.md §1–§8 + Decisions log entry, committed alone as `445ccdd` ("Phase 12: pre-register translate-then-search protocol") and pushed before any translation of the 100 queries or any metric.
- `src/translate_then_search.py` (new): runner (refuses without `--final-test-run`), diagnostics (`diag_tokens`, `jaccard`, `term_preservation`, `gap_closed`, `select_examples`, `best_method`), paired bootstrap + exact McNemar. It reuses the Phase 7/8b code paths (`load_queries`, `bm25_index`, `input_lists`, `hybrid_ranks`, `embed_cached`, frozen configs).
- **FINAL TEST RUN** (after the authorization below): 100 queries translated in 4.7 s on CPU (input at most 43 tokens; nothing truncated). 13 rank sets computed in one run (4 methods × en/tr/tr2en + multilingual tr); total 10.9 s with cached document embeddings. Results: results/20261213_130130_translate_then_search_*, results/translations_tr_en.csv.
- Demo: query-language option "English" / "Türkçe (çeviriyle)" in app/demo.py (`resolve_query`, `load_translator` in src/demo_search.py); the translation is shown with `st.text` ("Aranan çeviri: …") and then searched; translator loaded lazily and cached; code still only via `st.code`; localhost only.
- Report pack: tables 17 (metrics) and 18 (comparisons + gap closed) generated from the results files; consistency checks 181 → 258 (run file = summary = per-query CSV ranks; ΔMRR@10, McNemar and gap closed recomputed; agreement counts), all ok; references.md and planned_vs_actual.md extended. README: demo option, Phase 12 results, reproduce command, license line. docs/sources.md, docs/model_notes.md updated.
- Tests: tests/test_translate.py, tests/test_translate_then_search.py (new), tests/test_demo_search.py (language branch with translation mocked), tests/test_report_pack.py (18 tables).

**Results** (full test pool, 100 queries; n = 100, tendencies only; docs/translate_then_search.md §10–§14)
- MRR@10 EN / TR / TR→EN: BM25 c 0.3408 / 0.1657 / 0.2608; MiniLM 0.5353 / 0.1525 / 0.4475; UniXcoder 0.5070 / 0.0841 / 0.3766; hybrid 0.5070 / 0.1929 / 0.3835. Multilingual MiniLM on TR: 0.1746.
- Translation helps every method (TR→EN − TR, ΔMRR@10: +0.095 [+0.030, +0.165], +0.295 [+0.211, +0.378], +0.292 [+0.224, +0.370], +0.191 [+0.111, +0.263]; McNemar on hit@10 all p < 0.001) but stays below English (TR→EN − EN: −0.080, −0.088, −0.130, −0.124; all MRR@10 CIs below 0). Gap closed (MRR@10): 0.54, 0.77, 0.69, 0.61.
- Best TR→EN method (pre-registered rule): MiniLM; − multilingual MiniLM TR: +0.273 [+0.187, +0.357], McNemar p = 5.6e-9.
- Round trip: mean Jaccard with `query_en` 0.46 after translation vs 0.12 for the Turkish text; 5 translations reproduce the English token set exactly. So TR→EN is an optimistic upper bound for real Turkish user queries.
- 79 queries keep English terms (138 terms); 114 survive; 20 queries lose or alter at least one (e.g. authorization → "autolysis", dict → "digt", SQL → "SWL"). Most of the largest MiniLM drops come from these MT errors on code-mixed input.
- Check: recomputed EN/TR ranks of BM25 c, MiniLM, UniXcoder, multilingual TR (Phase 8b) and hybrid EN (Phase 7) are identical for 100/100 queries each.

**Problems / failed attempts**
- The first byte-comparison script assumed the zip-based torch format and failed ("not a zip file"): the `.bin` uses the legacy format. It was rewritten as a raw byte search (still no unpickling).
- Three numbers in the first draft of docs/translate_then_search.md §11 were typed with a rounding slip (e.g. +0.166 instead of +0.165); they were regenerated from the summary JSON before commit. A note about CIs ending at "0.00" was also corrected (one upper end is exactly 0, two are +0.0002).

**Deviations from plan / open points**
- CLAUDE.md §2: the Phase 12 prompt did not contain "FINAL TEST RUN". Claude asked after the pre-registration commit and before running; Yağmur authorized one FINAL TEST RUN for Phase 12 (Decisions log).
- The prompt asked for an output-level reproduction check of the converted weights; that would need loading the pickle `.bin` (§5 rule 4). A byte-level weight-equality check was done instead (see above).
- Phase 8b had no hybrid and no Recall@5; both were computed here, as pre-registered.
- No `run_all` hook: run_all covers Phases 2–6 only, and a test-split run inside it would bypass the one-run rule.
- The OPUS-MT citation (Tiedemann & Thottingal, 2020) and its page numbers must be checked by the team; the model card cites no paper.

## 2026-12-13 — Phase 13a: Report setup (template, outline, numbers registry; no prose)

**Author:** Yağmur Demirkaya (phase request and decisions; tooling, registry, outline, reference candidates and this entry by Claude Code; to be reviewed by the team)

**What was done**
- Branch `phase-13-report` from main `416c50a`; the format template report/template_2209a.docx (no content) is committed as-is.
- Template inspection: body = `Normal` (Aptos 10 pt, justified), Heading 1 = `Balk1`, Heading 2 = `Balk2`, captions = `SmallNote` ("Small Note", 8.5 pt), tables = `TabloKlavuzu` (Table Grid) with 8 pt cells and a bold header row, bullets = `ListeMaddemi`, references = `Normal` + hanging indent 312 twips; header `stBilgi`, footer `AltBilgi` with a PAGE field; Letter page.
- report/build_report.py: standard-library DOCX builder (copies all template parts, generates word/document.xml from report/rapor.md; header "Doğal Dil İşleme Dersi • Dönem Projesi Raporu", footer "[Ad Soyad] | Doğal Dille Kod Arama | page"); `--pdf` exports through Pages. Chosen because pandoc / python-docx / LibreOffice are not installed (no new dependency) and copying the template keeps its look exactly.
- report/rapor.md: empty skeleton with every template heading, 2.1–2.9, one sample table and one figure to test the format. Skeleton built to report/build/rapor.docx and rapor.pdf (gitignored).
- report/numbers.yaml (1,150 entries) + report/check_numbers.py: values re-derived from results/, docs/, git history and pytest; unknown refs and bare digits in rapor.md fail. tests/test_report_numbers.py (29 tests).
- report/outline.md (Turkish section plan with registry ids, Tablo 1–19, Şekil 1–8, AR1–AR7, git timeline and contribution tables, list of places the contribution narrative must match); report/references.md (candidate list in template style; only OPUS-MT is `verified`, the rest `TO VERIFY`, textbook `[KÜNYE HOCAYA SORULACAK]`); report/README.md.

**Results**
- `python -m report.check_numbers`: 1,150 checked, 0 mismatches; rapor.md 21 refs, 0 unknown, 0 bare numbers. pytest 477 passed; ruff clean.
- Git (main): 46 commits (43 Yağmur, 3 Toprak; 42 with the Claude co-author trailer), PRs #1–#16 all merged by Yağmur; no PR has a GitHub review or comment.

**Decisions / open points (for the team)**
- Missing numbers (registry `missing`, scripts proposed, not run): nDCG@10 of the main test table; Phase 6 cross-machine valid agreement and `run_all --quick` agreement (log only); real-query judgment disagreement counts (log only); Windows timings/environment not fully registered.
- Repository-consistency list (stale or contradicting items) given to the team in the phase summary; nothing was deleted or rewritten.
- "Only Phase 12 was pre-registered" vs the Phase 8b rules logged before measurement (2136a3c): wording to be decided.
- PyYAML is imported directly but pinned only as a transitive package.

**Problems / failed attempts**
- A float-rounding test case (0.52765) rounded down in binary; replaced with 0.52766. The bare-number check first flagged the template heading "(25–450 kelime)"; allowlisted.

**Deviations from plan**
- Header/footer are filled in the build output, not in the template file (the template stays content-free and unchanged).

## 2026-12-13 — Phase 13b: consistency fixes, missing numbers, verified references

**Author:** Yağmur Demirkaya (decisions on the Phase 13a lists, verified references; scripts, edits and this entry by Claude Code; to be reviewed by the team)

**What was done**
- Branch `phase-13-report` (PR #17), on top of the Phase 13a commit. No search, model run or test-split evaluation; no change to src/.
- Missing numbers: `report/derive_ndcg.py` computed nDCG@10 of the main test table from the stored per-query ranks of the Phase 6/7 FINAL TEST RUN files (stored MRR@10 and Recall@1/5/10 recomputed from the same ranks and equal) → results/20261213_162740_ndcg_from_ranks.json: BM25 a 0.279, BM25 c 0.490, MiniLM 0.579, UniXcoder 0.586, hybrid 0.604. `report/derive_judgments.py` counted the pinned annotationStore.csv → results/20261213_162741_real_query_judgments.json (Python: 2,079 rows, 99 queries, 989 pairs, 878 judged more than once, 573 with different grades; equal to the Phase 7 log). `python -m src.run_all --quick` was run once (4 s; embeddings from the verified cache) and `report/quick_agreement.py` compared it with the two earlier quick runs → results/20261213_162741_quick_run_agreement.json: 0/1,000 ranks differ for every method against both. The Phase 6 cross-machine valid agreement is dropped from the report; Windows timings and versions are not quoted.
- Registry: 1,175 entries (new: `test.full.*.ndcg10`, `repro.quick.*`, `real.judg.*`, `git.commit.2136a3c`); precision rule changed to 3 decimals for MRR/Recall/nDCG/differences/CIs and `psci2` for p-values.
- References: report/references.md rewritten with the team-verified entries (key | in-text label | status); Wolf et al. (2020) authors from the ACL Anthology BibTeX; CodeXGLUE dropped. New citation check (d) in report/check_numbers.py and `{{cite:…}}` / `{{citet:…}}` / `{{ref:…}}` rendering in the build.
- Docs: planned_vs_actual.md (26 Ekim plan citation removed, note that no written plan is in the repo; row 23 review wording), report_outline_tr.md Ek A (review wording) and "superseded" headers on report_outline_tr.md and references.md in docs/report_pack/; results/README.md lists superseded results files; docs/audit.md got a dated note with the current test count; a "Withdrawn" cross-reference under the first tie-break entries (Decisions log and this log); PyYAML 6.0.3 pinned in requirements.txt (lock unchanged, pip-audit clean).

**Log notes requested by the team**
- §9 PR note: PRs #1–#16 were merged by Yağmur Demirkaya; 15 of them were Yağmur's own PRs (the exception is Toprak's #6). The outputs of every phase were reviewed by the team outside GitHub; GitHub's PR review feature was not used. No retroactive approval is added.
- Regex fallback 246 vs 245: the Phase 3 entry's "246 / 205 remain after filtering" comes from the first prepare_data run (results/20261105_234634_prepare_data.json, first language filter, valid 19,816). The current run (results/20261105_235821_prepare_data.json) gives valid 245 / test 205; the report uses 245.
- Commit ff423a4: its message "Phase 8: post-edited Turkish translations (100 rows)" is inaccurate. It filled no `query_tr` cell; it changed one `query_en` cell by accident (reverted) and added two `notes` (kept). See the 2026-12-07 diagnosis entry.

**Checks / findings**
- pools.json: the Windows run's `valid_pools.json` / `test_pools.json` SHA-256 (b19c752f…, 0616d517…) equal the SHA-256 of the Mac files with every LF replaced by CRLF; the content is identical and only the line endings differ (`Path.write_text` in text mode on Windows). Rewording of README and the Phase 6 entry waits for the team.
- `2136a3c` contains the Phase 8b evaluation rules together with the Phase 8a re-sampling (code, CSV, sample JSON, guide, tests) and no metric; report wording open.

**Problems / failed attempts**
- The first derive_ndcg run failed in `write_result` (a string instead of a mapping for `per_query`) after the empty result file had been created; the empty file was deleted and the run repeated.

**Open (waiting for the team)**
- Translator column (rows 51–100 → Toprak): not changed yet. results/turkish_queries.csv is pinned by SHA-256 (`bb982a4a`) in src/translate_then_search.py and recorded in the Phase 8b/12 result files, so editing it would break that check.
- README / Phase 6 wording for pools.json.

## 2026-12-13 — Phase 13b-2: decisions on the held items

**Author:** Yağmur Demirkaya (decisions); edits and this entry by Claude Code (to be reviewed by the team)

**What was done**
- pools.json: README reworded (parquet byte-identical; pools.json identical in content, line endings only); dated correction note appended under the Phase 6 entry.
- 2136a3c: the agreed sentence is in report/outline.md and report/rapor.md §2.4 (commit hashes as registry refs).
- Translator column: new docs/turkish_postedit_assignment.csv (rows 1–50 Yağmur, 51–100 Toprak), referenced from docs/turkish_queries.md. The pinned CSVs and src/ were not touched.
- Precision exceptions in the registry: rule `ci3z` (a CI bound that rounds to 0 at 3 decimals gets 4, e.g. [+0,0004; +0,012]; affected: 5 CIs) and `dec4` kept for the valid tuning metrics (`valid.*`).
- Commit e-mails: no history rewrite; both authors accept that their commit e-mails become visible when the repository is made public (Decisions log).

**Results**
- `python -m report.check_numbers`: 1,175 entries, 0 mismatches; rapor.md 23 refs, 0 unknown, 0 bare numbers; citations 1/1, 0 problems. pytest 496 passed; ruff clean.

**Problems**
- A new test case assumed 0.0006 rounds to 0 at 3 decimals (it rounds to 0.001); the expectation was corrected. The PDF could not be re-exported because Pages does not start from this session (error −600); the docx builds.

## 2026-12-13 — Phase 13c: report section 2 (Yöntem, Bulgular, Tartışma)

**Author:** Yağmur Demirkaya (phase owner); text drafted by Claude Code, to be reviewed by the team

**What was done**
- report/rapor.md section 2 written (2.1–2.7 Yöntem, 2.8 Bulgular by AR1–AR7, 2.9 Tartışma ve Sınırlılıklar): about 4,490 words of body text, 10 tables (Tablo 1–10) and 3 figures (Şekil 1–3, existing report-pack figures; no new plot, no re-run). Other sections unchanged except KAYNAKLAR, which must list exactly the cited works for check (d).
- report/glossary.md (Turkish ↔ English term pairs, first use per paragraph) and report/claims.md (one row per claim: paragraph id, claim, registry ids / files / Decisions-log entries). Paragraph ids are HTML comments in rapor.md (not rendered).
- Registry: 3 new entries (`param.top_k` = 10 from CLAUDE.md §1, `param.max_len.multilingual`, `real.recall_min_grade`); allowlist `Apache-2.0`, `C4`, `Δ<metric>@k`; 4 git values updated because PR #17 was merged after the registry was written (`git.n_prs_merged` 17, `git.n_commits` 49, `git.n_commits_claude_coauthor` 45, `git.commits.yagmur` 46).
- In-text citation labels changed from "ve ark." to "vd." (references.md; two comments in check_numbers.py).

**Results**
- `python -m report.check_numbers`: 1,178 entries, 0 mismatches; 0 unknown refs, 0 bare numbers; 17 cited / 17 listed, 0 problems, 1 warning (textbook PENDING). `python -m report.build_report`: docx built. pytest 496 passed; ruff clean.

**Deviations / open points**
- Table numbering in section 2 (Tablo 1–10) differs from report/outline.md; sections 3 and 6 will continue from Tablo 11.
- docs/error_analysis.md §7 is not used; one place is marked `[§7 EKİP ONAYI BEKLİYOR]` (2.8, AR7).
- RRF term written "karşılıklı sıra füzyonu" (the prompt's example "sıralı karşılıklı sıra füzyonu" was not used); see report/glossary.md.
- CLAUDE.md and README statements that mention "16 PRs" are now out of date (PR #17 merged); not changed in this phase.

## 2026-12-13 — Phase 13c-2: review fixes for report section 2
- Author: Yağmur Demirkaya (with Claude Code)
- What was done: applied the team's 15 review items for PR #18 to report/rapor.md section 2, report/claims.md and report/glossary.md. Smucker et al. (2007) now cited only for paired bootstrap / significance testing in IR; MiniLM described as MiniLM-based and fine-tuned with sentence-transformers; AR4 conclusion states that the hybrid gain appears at Recall@5/@10, not at rank 1; 2.9 notes the non-significant hybrid − MiniLM nDCG@10 on real queries; cross-machine explanation hedged; Phase 12 test sentence rewritten; Tablo 9 caption corrected; Phase 9 / Phase 12 reproducibility recomputations stated; AR2 interpretation sentence added; AR1 reworded; "sınırda", "sıralama ters yöndeydi", "azami girdi uzunluğu", "1,000 (tam örtüşme)".
- Registry: all `cmp.valid.*` ΔMRR@10 (`sdec4`) and CIs (`ci4`) at 4 decimals (34 entries); header comment and the precision test in tests/test_report_numbers.py updated accordingly.
- CLAUDE.md: Decisions-log entries on the Phase 8 post-editing arrangement (Toprak rows 51–100, c430001) and on not keeping a hand-written PR count; the only "16 PRs" is in a dated, append-only log entry and was not edited; README has no PR count.
- Checks: check_numbers OK (1,178 entries, 0 mismatches, 0 bare numbers, 17/17 citations, 1 expected PENDING warning); pytest 496 passed; ruff clean; docx rebuilt. No PDF exported.
- Deviations: the AR1 sentence keeps the English glosses at first use (lexical retrieval, embedding, dense retrieval); in P2.8.8 the second "sınırda" was replaced by "zayıf bir bulgu" to avoid repeating the word.

## 2026-12-18 — Phase 13d: remaining report sections (Özet, 1.1, 1.2, 3, 4, 5, 6)
- Author: Yağmur Demirkaya (phase owner); text drafted by Claude Code, to be reviewed by the team.
- What was done: report/rapor.md — title (team decision), ÖZET (288 words, written last), 1.1 (problem and scope, literature and gap, numbered contributions, relation to priority areas, research questions), 1.2 (purpose, Hedef 1–6 each with realisation status and evidence), 3.1 calendar (Tablo 11, git only; "planned" column from the two CLAUDE.md phase lists c612f47 / f3d0599) and contribution table (Tablo 12) with the narrative left as `[EKİP DOLDURACAK: iş bölümü]`, 3.2 risks that occurred (Tablo 13), 3.3 resources (Tablo 14), 4 broader impact (Tablo 15, only existing outputs), 5 repository, licences, generative-AI statement, demo figure slot (Şekil 4), 6 appendix tables (Tablo 16 k1 × b grid, 17 pool sizes, 18 preprocessing details, 19 error categories in decision order, 20 timings). Research questions AR1–AR7 moved verbatim from 2.1 to the end of 1.1; 2.1 now refers to them in one sentence (the only change to section 2). Feng et al. (2020, verified) cited in 1.1 and added to KAYNAKLAR.
- Tooling: report/check_numbers.py check (e) fails if the rendered ÖZET (without the keyword line) is outside 25–450 words; git key `prs_merged_by`. Registry: phase 13 = PRs #17, #18; new entries git.phase.13.*, git.pr.17/18.merged_date, git.prs_merged_by.*, valid.{minilm,unixcoder}.embed_code_s; allowlist for the numbered contribution list; stale values re-derived after PR #18 (git.n_prs_merged 18, git.n_commits 52, git.n_commits_claude_coauthor 48, git.commits.yagmur 49) and the test count (498, two new tests).
- New files: report/references_candidates.md (four unverified works for 1.1; not cited). glossary.md (first-use column moved to 1.1 where applicable, 10 new terms) and claims.md (rows for Özet, 1.1–6) extended.
- Checks: check_numbers OK (1,190 entries, 0 mismatches, 0 bare numbers, 18/18 citations, 1 expected PENDING warning, ÖZET 288 words); pytest 498 passed; ruff clean; docx built. No PDF exported.
- Deviations / open points: the AR list repeats English glosses already given in 1.1 prose (wording kept exactly as required); section 2 glosses also repeat (section 2 frozen). Tablo 11 "Faz 13" covers only the merged PRs #17 and #18; after this PR is merged, the git counts in the registry must be re-derived again. Placeholders left: `[EKİP DOLDURACAK: iş bölümü]`, `[ŞEKİL: demo ekran görüntüsü — ekip ekleyecek]`, `[§7 EKİP ONAYI BEKLİYOR …]`, textbook `[KÜNYE HOCAYA SORULACAK]`.

## 2026-12-18 — Phase 13d-2: review fixes for PR #19
- Author: Yağmur Demirkaya (with Claude Code)
- What was done: applied the team's 7 review items. (1) Özet: MiniLM TR drop written as an absolute value ("0,383 düşmüştür", new id `cmp.tr.minilm.tr_vs_en.mrr10_drop`) and gap closed as "%77'sini" (`tts.gap_closed.minilm.mrr10_pct`); Özet now 287 words. (2) Di Grazia & Pradel (2023), Gu et al. (2018) and Karpukhin et al. (2020), human-verified on 2026-12-18 against ACL Anthology, DBLP and Crossref, added to report/references.md as verified and cited once each in 1.1 "Literatür ve boşluk"; Lin et al. (2021) dropped; report/references_candidates.md removed. (3) AI statement: Claude (chat interface) use added; the closing sentence now says design options were discussed with AI and decisions were made by the team. (4) Hedef 6 = "Gerçekleşmiştir" (repository public at submission). (5) Tablo 13: reason for the translation-method change (100 queries by hand did not fit the time budget); Decisions-log entry added, 2026-12-07 entry unchanged. (6) Git counts in the Tablo 11 and 12 captions and the AI statement are quoted "as of" the tip of main (`git.head.date`, `git.head.hash`; currently a0b1899, 13.12.2026); new `python -m report.check_numbers --refresh-git` rewrites every git-derived value (documented in report/README.md: run once on main after the last content merge, before the final build). (7) docs/error_analysis.md §7 approved by the team; the 2.8 placeholder replaced by two sentences on the both-fail group (16/20 agreement, 4 of the 5 changed labels, 6/5/5 split least settled; new id `ea.changed.both_fail`); Hedef 5 updated; Phase 9 ticked.
- Checks: check_numbers OK (1,195 entries, 0 mismatches, 0 bare numbers, 21/21 citations, 1 expected PENDING warning, ÖZET 287 words); pytest 499 passed (new tests: `head` git key, refresh_git); ruff clean; docx rebuilt. No PDF exported.
- Open: placeholders `[EKİP DOLDURACAK: iş bölümü]`, `[ŞEKİL: demo ekran görüntüsü — ekip ekleyecek]`, textbook `[KÜNYE HOCAYA SORULACAK]`. After PR #19 is merged, run `--refresh-git` on main.
- Addendum (same day): PR #19 had already been merged when the fixes were pushed, so they go to main in a new PR. Local main fast-forwarded to 6afc482; `--refresh-git` updated 7 values (PRs 19, commits 54, Claude co-authored 50, Yağmur 51, merged by Yağmur 19, "as of" 6afc482 / 18.12.2026). PR #19 added to phase 13 in the registry (Tablo 11 Faz 13 row: PRs #17–#19, 8 commits); one more refresh is needed after this PR is merged.

## 2026-12-18 — Phase 14: final preparation (textbook reference, placeholder check, readiness scan)
- Author: Yağmur Demirkaya (with Claude Code)
- Textbook reference: the `textbook` entry in report/references.md is now `Aslan, Ö. 2026. Doğal Dil İşleme: Temeller, Modeller ve Yöntemler. Ders materyali (yayımlanmamış), Afyon Kocatepe Üniversitesi, Bilgisayar Mühendisliği Bölümü.`, label "Aslan, 2026", status `verified` (team, 2026-12-18). The title was read from the cover of the course PDF (text version 1.1.1, 29 Eylül 2026). It is unpublished course material prepared by the instructor with AI assistance, not a published book.
- report/rapor.md: "ders kitabı" → "ders materyali" everywhere (1.1, 2.1, 2.3, 2.4, 2.5 text and Tablo 3, 2.6, section 4 table). Chapter links kept as "ders materyalinin … bölümü". Primary sources added next to the textbook where it was the only support: Robertson IDF form → Robertson ve Zaragoza (2009) (2.3); nDCG for graded relevance → Järvelin ve Kekäläinen (2002) (2.4). McNemar (McNemar, 1947) and Cohen's kappa (Cohen, 1960) already had their primary citation; the textbook is now cited formally beside them. The textbook remains the only support for frozen feature extraction (§11.6, 2.1) and unjudged = irrelevant (§16.9.1, 2.6); no new source was added there. RRF (Cormack vd., 2009) did not rely on the textbook.
- report/check_numbers.py check (f): lists the two open team placeholders (`[EKİP DOLDURACAK: iş bölümü]`, `[ŞEKİL: demo ekran görüntüsü — ekip ekleyecek]`) and fails on any other `[EKİP`, `[ŞEKİL`, `[KÜNYE`, `[§7`, `[PDF`, `TO VERIFY`, `PENDING` in the rendered report (comments stripped, citations and reference entries rendered). Two tests added.
- claims.md, outline.md, glossary.md (new term "ders materyali"), report/README.md updated.
- `--refresh-git` (main at 8ea33ec): 6 values updated (PRs 20, commits 56, Claude co-authored 52, Yağmur commits 53, merged by Yağmur 20, head 8ea33ec). `repro.tests_collected` 499 → 501.
- Checks: check_numbers OK (1,196 entries, 0 mismatches, 0 unknown refs, 0 bare numbers, 21/21 citations, 0 warnings, ÖZET 287 words, 2 open team placeholders, 0 other); pytest 501 passed; ruff clean; report/build/rapor.docx built. No PDF exported.
- Readiness scan (report only, nothing deleted): no file over 5 MB, nothing under data/, no notebook, no model/pickle/array files; no real token (pattern hits only in src/privacy.py, docs/audit.md and synthetic test fixtures); no real e-mail address in files (test fixtures use example domains); no TODO/TBD. Short third-party examples in docs/data_stats.md and docs/leakage_check.md are attributed and masked, but several are complete functions (not truncated) — team decision. README has no section on the report source/build and check_numbers — not changed (report only).
- Open: the two team placeholders (3.1, Şekil 4); after this PR is merged, run `--refresh-git` once more on main before the final build.

## 2026-12-18 — Phase 14-2: fixes before merge (PR #21)
- Author: Yağmur Demirkaya (with Claude Code)
- Third-party code: every Python example in docs/data_stats.md (5) and docs/leakage_check.md (20) is now shortened to its signature plus at most the first 4 body lines, followed by "…  (kısaltıldı; tam kod kaynak depodadır)". 23 were shortened; leakage examples 12 and 18 already had at most 4 body lines and are unchanged. Attribution (repository/path) and `mask_pii` are kept. A dated note in each doc says the full code is in the source repository. No number or conclusion changed. docs/audit.md got a dated note appended (old text not edited). Final scan of all tracked Markdown files: 25 examples, 0 longer than signature + 4 lines. The generators src/data_stats.py and src/prepare_data.py are unchanged (code freeze). Re-running them (e.g. `src.run_all`) would bring back the 25-line examples, so the shortened files must then be restored with git.
- README: new section "Report (Rapor)" covering the source (report/rapor.md), the build (`report.build_report`), the number check (`report.check_numbers`) and the submitted PDF exported from that build.
- Textbook reference: the version was added ("sürüm 1.1.1, 29 Eylül 2026"); the citation stays (Aslan, 2026).
- Process: from now on Claude does not read files outside the repository (team instruction). The title and version taken in Phase 14 came from the course PDF outside the repository.
- Checks: `--refresh-git` 0 values changed; check_numbers OK (0 mismatches, 21/21 citations, 0 warnings, ÖZET 287 words, 2 open team placeholders, 0 other); report_pack --check 258/258 + 189/189; pytest 501 passed; ruff clean; docx rebuilt.

## 2026-12-21 — Phase 15: Sonuç Raporu format

Author: Yağmur Demirkaya (with Claude Code)

- What was done: report/rapor.md restructured into the TÜBİTAK 2209-A Sonuç Raporu format: cover page (course line, "SONUÇ RAPORU", title, students with numbers, advisor, university, date 22.12.2026; no 2209/A programme line), GENEL BİLGİLER table, ÖZET, 1 GİRİŞ, 2 YAPILAN ÇALIŞMALAR (new 2.1 plan vs. actual with Tablo 1 and the goal status lines; 2.9 failed attempts and changes, Tablo 5, built from the old risk table plus new rows; 2.10 timeline with a "6 Ekim planında" column and the phase-14 row), 3 SONUÇ (3.1 discussion, new 3.2 conclusions and recommendations), 4 ÇIKTILAR, 5 HARCAMA KALEMLERİ, 6 EKİP KATKILARI VE ÜRETKEN YAPAY ZEKÂ KULLANIMI (6.1 step table Tablo 14 + git table Tablo 15; 6.2 AI statement), signature table, EKLER (Tablo 16–21), KAYNAKLAR. Four demo screenshots added as Şekil 2, 5, 6, 7 (report/figures/). All sections, tables, figures and paragraph ids renumbered; claims.md, glossary.md converted; outline.md got the new contents and the old → new map.
- Layout: new template report/template_sonuc_raporu.docx generated by report/make_template.py from the unchanged template_2209a.docx (Times New Roman, 11 pt body, 1.15, justified, 6 pt after; bold headings kept with next; 9 pt tables with repeated bold header, full width, rows not split; 9 pt captions below; A4, 2.5 cm margins; footer text + page number, no header; cover without footer; numbering from 1 after the cover). build_report.py uses only the template's styles.
- Checks: new check (g) for cross-references and caption order; placeholder check (f) now fails on any placeholder. `--refresh-git` at 4196c29 (17 values changed); git phase map: phase 13 = PRs #17–#20, phase 14 = PR #21. Final: check_numbers OK (1209 entries, 0 mismatches; 1088 refs; 0 bare numbers; 21/21 citations; ÖZET 287 words; 0 placeholders; 0 cross-reference problems); pytest 506 passed; ruff check clean. `ruff format --check` lists 7 files in src/ and tests/ that predate this phase and were not touched (code freeze). src/ and results/ unchanged. PDF: 31 pages.
- Text fixes: the repository "herkese açıktır" (no future tense); duplicated Recall@1 clause in AR4 removed; "(uyum için bkz. Bölüm 2.8)"; one Tablo 5 cell and one 3.1 sentence lightly reworded for layout.
- Problems / failed attempts: Pages' PDF export clipped the last line of some table rows (Tablo 5, Tablo 14). Removing cantSplit, removing the repeated header, explicit cell margins, autofit layout, paragraph indents and disabling OpenType features did not help; a minimum row height computed from Times New Roman character widths (`trHeight atLeast`) fixed it. Mid-word breaks in narrow columns were fixed by sizing each column to its longest word. Captions are left-aligned because justified captions with long file paths were letter-spaced.
- Deviations: the planned column now follows the 06.10.2026 topic e-mail (team prompt), which supersedes the 2026-12-13 "no written plan" wording for the report; the plan items in Tablo 1 are the team's wording, to be checked against the e-mail. The demo text for Şekil 2 says the name of `unique` shares no word with the query (its code does contain "list").

## 2026-12-21 — Phase 15-2: final layout and content edits (PR #22)

Author: Yağmur Demirkaya (with Claude Code)

- Şekil 2: report/figures/sekil_demo_1.png replaced by a cropped screenshot (query box; BM25 (c) and MiniLM columns, first two results each; no hybrid column). Caption and paragraph now say "BM25 (c) ve MiniLM için ilk iki sonuç"; the find_duplicates / unique / fill_dups_arr statements are kept. Image checked: no e-mail, token, local path or account name; only repository names and URLs (attribution).
- Tables (report/build_report.py): column minimum widths are now measured with Times New Roman metrics (bold for the header), so no token such as MRR@10, ΔRecall@10 or a date breaks inside a cell; a line may still wrap after a hyphen (long model names); "McNemar p" is kept together with a no-break space. The header row is "keep with next", and every row of a table under half a page is too (Word honours this). New test: every token of every table in the rendered report fits its column.
- Pages (used for the PDF) ignores "keep with next" between table rows; a nested one-cell wrapper table was tried and rejected (Pages flattened the nested tables into plain text). The only short table that still split in the Pages export, the iş bölümü table (Tablo 14), is kept whole by starting section 6 on a new page (`\newpage`); blank space at the end of the previous page is accepted.
- KAYNAKLAR: numbered 1–21 by the build in the existing alphabetical order; in-text citations stay author–year; citation check unchanged and passing.
- Cover, GENEL BİLGİLER and the signature table: "Ad Soyad (Öğrenci No: …)".
- Tablo 14 (iş bölümü): the development row now also names Toprak Tahir Omaç (Windows/CPU test run and cross-machine check); "Demo arayüzü ve depo yönetimi" (Yağmur Demirkaya) and "Rapor" (Yağmur Demirkaya derleme; Toprak Tahir Omaç okuma ve düzeltme) are separate rows (team prompt).
- Removed the git-count table (old Tablo 15: commits and merged PRs per member, PR review, non-commit work) and the commit-count clause with the 4196c29 snapshot in the AI statement (the AI statement itself is kept). Appendix tables renumbered 16–21 → 15–20; Turkish case suffixes of the references corrected; check (g) passes.
- Tablo 6: columns Faz | İş | 6 Ekim planında | Tarih | PR; Tarih = first–last commit date of the phase from git (new git key `date_range`, rule `daterange`, entries `git.phase.N.dates`). The paragraph says the dates come from git and that no planned dates are given because the topic e-mail had none.
- Tablo 5: Faz 8 and Faz 9 reasons reworded as planning statements ("İki kişilik ekip ve dönem takvimiyle …"); Faz 7 row states the cause (most matchable labelled functions are in the train split, so valid + test alone gave %5,7), "Faz durdurularak ekip kararı alındı:", and the leakage warning as in docs/real_queries.md §6.1, limited to the real-query experiment. "Zaman kısıtı nedeniyle" in Hedef 5 and 2.7 reworded the same way.
- Registry: 91 git entries removed (those made unused by this change, plus every value that moves with later merges: head, per-member counts, total commits/PRs). All remaining git values refer to merged PRs #1–#21 or fixed commits, so `--refresh-git` reports 0 changes and the final refresh step can be skipped. `repro.tests_collected` 506 → 510.
- Checks: check_numbers OK (1,133 entries, 0 mismatches, 0 unknown refs, 0 bare numbers, 21/21 citations, ÖZET 287 words, 0 placeholders, 0 cross-reference problems); pytest 510 passed; ruff clean; docx rebuilt and a Pages PDF export inspected page by page (30 pages).

