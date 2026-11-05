# Natural-Language Code Search

NLP term project (Afyon Kocatepe University, Fall 2026): ranking Python functions for short English
queries, comparing a BM25 baseline with ready-made pretrained dense embeddings. See `CLAUDE.md` for
the full project specification.

**Status:** setup only. Installation, reproduction steps and results will be added in Phase 10.

## Dependencies
- `requirements.txt` (runtime) and `requirements-dev.txt` (pytest, ruff, pip-audit) pin the direct
  dependencies. `requirements-lock.txt`, generated with `pip freeze` from `.venv`, pins the full
  dependency tree (including transitive packages) for reproducibility.

## Data and licenses
- No data is included in this repository. CodeSearchNet and all derived files and embeddings are
  downloaded and regenerated locally under `data/` (gitignored) by the scripts in `src/`.
- The MIT license in `LICENSE` covers our code only. Datasets, pretrained models and papers are
  credited, with their licenses, in `docs/sources.md`.
