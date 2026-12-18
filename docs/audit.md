# Security and reproducibility audit (Phase 10, 2026-12-10)

Branch `phase-10-readme-demo-audit`, on top of main `c80d36f`. Scope: the git-tracked tree
(171 files including this phase's new files and this report), the dependency set in `.venv` /
`requirements-lock.txt`, and a clean-clone reproduction. Commands were run from the repository
root with `.venv/bin/python`.

## 1. Dependency audit (pip-audit 2.10.1)

`pip-audit` on `.venv` (91 packages; `.venv` equals `requirements-lock.txt` except for the lock
file's comment header) and `pip-audit -r requirements-lock.txt` give the same result:

| Package | Version | Pulled in by | Advisories | Fixed in |
|---|---|---|---|---|
| filelock | 4.2.9 | huggingface_hub, torch (transitive) | 30 (CVE-2026-144333 … CVE-2026-144405) | 4.3.0 (29), 4.2.12 (1) |

No other package has a known vulnerability.

**Assessment.** Every advisory concerns one of two things. Most need another local account that
can write to a shared lock directory or SQLite lock database (on Windows: read access to shared
lock files). The rest are bugs in the `ReadWriteLock`, `SoftReadWriteLock`, `StrictSoftFileLock`
and async-lock classes. Our code never imports filelock. huggingface_hub and torch use its plain
`FileLock`, in directories owned by the single user (`data/models/…/.cache`,
`~/.cache/huggingface`). The risk in this project's setting is therefore low.

**Status: fixed (team approval, 2026-12-10).** filelock was upgraded to 4.3.0 in `.venv`, and
`requirements-lock.txt` was regenerated (header kept, `pip freeze` below it). The lock file
changes only in the line `filelock==4.2.9` → `filelock==4.3.0`, and `pip check` reports no broken
requirements. After the upgrade:

- pip-audit on `.venv` and on `requirements-lock.txt`: **no known vulnerabilities**.
- pytest: 418 passed.
- `run_all --quick` (`results/quick/20261210_211710_quick_valid_*`, gitignored) vs the run before
  the upgrade (`20261210_204621`): identical metrics and identical per-query ranks for all four
  methods (0/1,000 differ). In this run the dense embeddings were read from the checksum-verified
  cache. filelock is used only for download locking, so it cannot affect embeddings or scores.

## 2. Secret and personal-data scan of the tracked tree

Method: every tracked text file was scanned with `src.privacy.count_pii` (private keys,
credentials in URLs, prefixed tokens, assigned secrets, emails). A broader regex also looked for
`BEGIN … PRIVATE KEY`, `ghp_`, `github_pat_`, `hf_…`, `sk-…`, `AKIA…`, `xox?-`, `AIza…` and
`api_key/token/secret/password = "…"`.

| Hit | Where | Verdict |
|---|---|---|
| 19 email addresses | tests/test_privacy.py, tests/test_error_analysis.py, tests/test_turkish_queries.py, tests/test_demo_search.py (all `example.com`-style fixtures for `mask_pii` tests); `a@b.shape` in the src/privacy.py docstring (documents a false positive) | Synthetic test data, kept. No real address is tracked, and neither team member's address appears in any tracked file. |
| Fake AWS/GitHub/Slack/Google keys, `api_key = "…"`, `password='…'`, an RSA private-key block | tests/test_privacy.py, tests/test_error_analysis.py | Synthetic inputs that test the masking. Not real secrets, kept. |
| `github_pat_`, `scheme://user:pw@` | src/privacy.py | Regex definitions and docs of `mask_pii`, kept. |
| `MODE_TOKEN = "<encoder-only>"` | src/dense_search.py | UniXcoder's mode token, not a secret. |

No real secret, token or private key was found. `.env` has never been tracked (git history
checked); `.env.example` is the only env file in the history. Its contents were not read in this
audit, because the project's permission rules block reading `.env*` files. Per CLAUDE.md §5.7 it
lists variable names only; a reviewer should confirm that by opening it.

## 3. Repository hygiene and third-party content

- `tests/test_repo_hygiene.py` passes: no tracked file over 5 MB, nothing under `data/`, no
  `.npy/.pt/.bin/.safetensors/.pkl`, no `.env`. Git history check: no file was ever added under
  `data/` or with a forbidden extension. The largest blob ever committed is 0.8 MB
  (results/20261117_160327_final_test_per_query.csv).
- **Third-party corpus text in tracked files.** Every tracked file was matched against all
  processed valid/test queries (≥ 40 characters, 29,374) and all code lines (≥ 45 characters,
  137,207):

| File | Queries | Code lines | Status |
|---|---|---|---|
| results/turkish_queries_todo.csv, results/turkish_queries.csv, results/turkish_postedit.md | 66 each (100 short queries in total) | 0 | Logged exception (Decisions log 2026-11-28); `source` URL column names the repository |
| docs/leakage_check.md | 16 | 29 | Short `mask_pii`-masked examples (≤ 25 lines), each headed by repository and path, as allowed by docs/sources.md |
| docs/data_stats.md | 1 | 6 | Five short masked example records with repository and path (Phase 2) |
| docs/error_analysis.md, results/20261210_141203_error_analysis_9b.json | 5 | 0 | Illustrative-case queries (one sentence each) with id, function name and repository |
| docs/turkish_queries.md | 4 | 0 | Example queries with source URLs |
| docs/data_prep.md | 7 | 0 | One-line queries in the language-filter tables; a `source` column (function GitHub URL) was added after the audit (see below) |
| tests/test_data_stats.py | 1 | 0 | One docstring sentence as a language-detection fixture |

  No full third-party function is tracked. The full error-analysis cases
  (results/error_analysis.csv, results/error_analysis_cases.md) stay gitignored.
- **Fixed after the audit (team decision):** docs/data_prep.md quoted its language-filter example
  queries by id only. `_lang_rows` in src/prepare_data.py now adds a `source` column (the
  function's GitHub URL), for attribution consistent with the other docs. The doc was re-rendered
  from the committed summary (results/20261105_235821_prepare_data.json) with the same
  `process_split` computation. Only the 49 example rows (+ the source column), the three table
  headers and the note line changed; no number changed. Test:
  `test_language_tables_show_source_url`.
- **Notebooks:** `notebooks/` holds only `.gitkeep`; no `.ipynb` file is tracked, so there are no
  outputs to clear.

## 4. Unsafe-code grep (tracked `.py`, `.toml`, `.txt`)

| Pattern | Hits | Verdict |
|---|---|---|
| `trust_remote_code` | 1, src/dense_search.py docstring ("is never passed") | OK |
| `pickle` | `np.load/np.save(..., allow_pickle=False)` in src/dense_search.py and its test; `cloudpickle` in requirements-lock.txt (transitive dependency, not imported by our code); test_repo_hygiene docstring | OK |
| `allow_pickle=True` | none | OK |
| `eval(` | only `self.model.eval()` (torch inference mode), src/dense_search.py | OK, not Python `eval` |
| `exec(` | none | OK |
| `unsafe_allow_html` | only the app/demo.py docstring ("never used"); tests/test_demo_search.py checks with `ast` that no call passes it | OK |
| also checked: `subprocess`, `shell=True`, `__import__`, `torch.load`, `yaml.load`, `read_pickle`, bare `np.load` | `subprocess.run(["git", "ls-files"])` in tests/test_repo_hygiene.py (fixed argv, no shell); `__import__` only as inert CSV text in a test that checks it is not evaluated; others none | OK |

## 5. Demo (CLAUDE.md §5 rule 12)

- Binds to localhost: `.streamlit/config.toml` sets `server.address = "localhost"`, and the app
  stops with an error if the address is not a loopback address. Checked by running it:
  `lsof` showed the server listening on `127.0.0.1` only; with `server.address = 0.0.0.0` the app
  shows only the refusal message (Streamlit `AppTest`).
- Plain text only: `st.code` for code, `st.text` for names, repositories and URLs. No
  `st.markdown`, `st.write`, `st.html` or `unsafe_allow_html` (static test in
  tests/test_demo_search.py).
- Code is passed through `mask_pii`; the query is capped at 200 characters, both by the input box
  (`max_chars`) and on the server side (`clean_query`).
- Usage statistics are off (`browser.gatherUsageStats = false`). The demo downloads nothing: it
  only verifies the local weights against data/MANIFEST.json.

## 6. Reproducibility (clean clone)

Procedure (same MacBook, Apple Silicon, MPS; 2026-12-10):

1. `git clone --branch phase-10-readme-demo-audit` of the pushed branch (commit `7771668`) into a
   temporary folder outside the project, with no data/ and no cached models or embeddings.
2. A fresh venv from the base interpreter (Homebrew Python 3.11.18, not the project's `.venv`),
   then `pip install -r requirements-lock.txt`. `pip freeze` of the new venv equals the lock
   file exactly.
3. `pytest` before any data: **408 passed, 10 skipped**. The skips are the tests that need the
   processed data or model weights.
4. `python -m src.run_all --quick`: downloaded CodeSearchNet valid/test and both models at the
   pinned revisions, prepared the data and ran the four frozen methods on the valid 1k pool.
   **Exit 0, 369 s** (most of it downloads and embedding without a cache).
5. `pytest` again with data and weights present: **418 passed, 0 skipped**.

**Data.** All 27 entries of the clone's data/MANIFEST.json (raw parquet, interim and processed
files, pools, model files) have the same SHA-256 as ours. The processed valid/test parquet and
the pool files are byte-identical. Filter counts are the same (valid 23,107 → 19,791, test
22,176 → 19,647; regex fallback 290 / 225).

**Metrics.** Quick run, valid 1k pool. Ours: `results/quick/20261210_204621_quick_valid_*`;
clone: its own `results/quick/20261210_205535_quick_valid_*`. Both folders are gitignored.

| Method | Ours MRR@10 / R@1 / R@10 | Clone MRR@10 / R@1 / R@10 | Per-query ranks differing |
|---|---|---|---|
| BM25 (a) | 0.4537 / 0.3920 / 0.5930 | 0.4537 / 0.3920 / 0.5930 | 0 / 1,000 |
| BM25 (c) | 0.7156 / 0.6440 / 0.8520 | 0.7156 / 0.6440 / 0.8520 | 0 / 1,000 |
| MiniLM (len 128) | 0.8268 / 0.7620 / 0.9350 | 0.8268 / 0.7620 / 0.9350 | 0 / 1,000 |
| UniXcoder (len 128) | 0.8015 / 0.7270 / 0.9270 | 0.8015 / 0.7270 / 0.9270 | 0 / 1,000 |

The reproduction is exact, including the dense models. The Phase 6 cross-machine check (Windows
CPU) is in PROJE_GUNLUGU.md.

**Side effect.** `prepare_data` regenerated docs/data_prep.md and docs/leakage_check.md in the
clone. They differ from the committed versions only in their header line, which names a new
timestamped results file. Nothing else changed.

The team approved deleting the temporary clone (with its venv, data and models). Claude did not
delete it, because `rm -rf` is blocked by the project's permission rules. It is deleted by hand
(see the Phase 10 follow-up entry in PROJE_GUNLUGU.md).

> Note (2026-12-13, Phase 13b): the test counts above are as of the audit date (2026-12-10). Current suite: 496 tests collected (report/numbers.yaml `repro.tests_collected`, re-derived by `python -m report.check_numbers`).

> Note (2026-12-18, Phase 14-2): the statement in §3 that "No full third-party function is tracked" was not accurate for docs/data_stats.md and docs/leakage_check.md. Several of their examples were complete functions, because they were shorter than the 25-line truncation (docs/data_stats.md also shows the docstring). On 2026-12-18 every code example in these two files was shortened to its signature plus at most the first 4 lines of the body, followed by "…  (kısaltıldı; tam kod kaynak depodadır)". The repository/path attribution and `mask_pii` masking are kept, and no number or conclusion changed. Two leakage examples (12 `HivePlot.add_edges`, 18 `Body.is_kinematic`) have at most 4 body lines and are shown whole. Final scan of all tracked Markdown files: 25 Python examples, 0 longer than signature + 4 body lines. The generators (`src/data_stats.py`, `src/prepare_data.py`, called by `src.run_all`) were not changed (code freeze). Re-running them rewrites these two docs with the earlier 25-line examples, so the shortened versions must be kept (restore them with git) after any re-run.
