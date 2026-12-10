# Security and reproducibility audit (Phase 10, 2026-12-10)

Branch `phase-10-readme-demo-audit`, on top of main `c80d36f`. Scope: the git-tracked tree
(170 files including this phase's new files), the dependency set in `.venv` /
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

**Status: open, needs a team decision.** The fix is to pin `filelock==4.3.0` in
`requirements-lock.txt`. That is a dependency change, so under CLAUDE.md §5 rule 9 the team must
approve it first. If approved: upgrade it in `.venv`, regenerate the lock file, re-run pytest and
pip-audit, and record the result here.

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
| docs/data_prep.md | 7 | 0 | One-line queries in the language-filter tables, identified by row id only (no repository column) |
| tests/test_data_stats.py | 1 | 0 | One docstring sentence as a language-detection fixture |

  No full third-party function is tracked. The full error-analysis cases
  (results/error_analysis.csv, results/error_analysis_cases.md) stay gitignored. For the team:
  docs/data_prep.md quotes short queries by id but without the repository name. These are
  one-line docstring fragments, not code examples (§5 rule 11 requires attribution for code
  examples). They can be traced through the pinned dataset, but a repository column could be
  added if the team wants explicit attribution there too.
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

_Filled in after the run below._
