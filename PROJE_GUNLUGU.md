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
