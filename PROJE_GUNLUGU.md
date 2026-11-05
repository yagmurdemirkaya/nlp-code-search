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
