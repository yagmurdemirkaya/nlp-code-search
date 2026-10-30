# Natural-Language Code Search — NLP Term Project

## Context
- NLP course term project, Afyon Kocatepe University (instructor: Özkan Aslan). Team: Toprak Tahir Omaç, Yağmur Demirkaya.
- Deadline: 22 Dec 2026. Deliverables: PDF report in Turkish (TÜBİTAK 2209-A format) + GitHub repo link.
- Task: the user types a short English natural-language query; the system ranks Python functions from a candidate pool and returns the top 10.
- Research question: how does lexical search (BM25, the baseline) compare with ready-made pretrained dense embeddings for this task? NO training and NO fine-tuning of any model.
- Course rules that shape the work: compare against a simple baseline; evaluate with appropriate metrics; inspect concrete error examples; cite every dataset, model, library and paper; respect data licenses and personal data; document planned vs. actual work and failures honestly.

## Data
- CodeSearchNet (Husain et al., 2019), Python subset only. Primary source: Hugging Face. The original GitHub repo is archived; if the HF loading script does not work with the installed `datasets` version, download the raw data files from the HF dataset repo instead.
- Splits: train is NOT used. valid = all tuning and model selection. test = final run only, executed once, and only when a prompt explicitly says "final test run".
- Raw and processed data live in data/ and are never committed. The repo contains only scripts that download and prepare the data.

## Fixed experimental rules
1. Query = first paragraph of the docstring, with parameter/return sections removed (`:param`, `Args:`, `Returns:`, `Raises:`, `Parameters`, etc.).
2. The docstring is removed from the code with the `ast` module (regex fallback only if parsing fails; count fallbacks). The indexed document = full function code WITHOUT the docstring (signature and name kept).
3. Filters, applied in this order with counts logged: unparseable/empty code after stripping; query shorter than 3 words; non-English query; exact-duplicate code (whitespace-normalized; keep one); query text shared by more than one function (drop all of them, ambiguous answer).
4. Within a split, every surviving function is both a candidate and a query. Each query has exactly one correct answer: its own function.
5. Ranks are 1-based. If the correct function is not in the top k, reciprocal rank = 0 and the query STAYS in the average.
6. Metrics: MRR@10 (primary), Recall@1, Recall@5, Recall@10. Method differences reported with paired bootstrap 95% CIs (1000 resamples over queries, seed 42).
7. Pool-size experiment: nested pools 1k ⊂ 5k ⊂ full split (sampled with seed 42). For each pool, queries come only from functions inside that pool.
8. Dense retrieval: L2-normalize embeddings, cosine = dot product, exact brute-force search with numpy. Compute similarities in query chunks (e.g. 1000 at a time) to bound memory. Cache embeddings in data/embeddings/ as .npy, filename includes model name and split.
9. BM25: own transparent implementation (numpy/scipy sparse), cross-checked against `bm25s`. Every result file states the exact IDF variant and k1/b. Book reference variant: IDF = ln((N - n + 0.5) / (n + 0.5)), k1 = 1.2, b = 0.75.
10. Tokenization variants are evaluated separately (ablation), not bundled: (a) simple: lowercase + split on non-alphanumerics; (b) (a) + snake_case/camelCase identifier splitting; (c) (b) + Python keyword and English stopword removal.
11. Seed 42 everywhere randomness exists.
12. Every experiment writes a JSON file to results/ containing: timestamp, split, pool size, n_queries, method, model name + revision (if any), all parameters, metrics, and per-query ranks (for bootstrap and error analysis). Numbers in the report come ONLY from these files.

## Models
- General-purpose: sentence-transformers/all-MiniLM-L6-v2.
- Code-specific candidates: microsoft/unixcoder-base (not native sentence-transformers; needs manual mean pooling) or jinaai/jina-embeddings-v2-base-code (needs trust_remote_code). Final choice made on valid.
- Known leakage risk: all-MiniLM-L6-v2's training data includes CodeSearchNet; many code models were pretrained on it. Record findings from each model card in docs/model_notes.md. Never claim the general-vs-code gap is caused only by domain training.

## Environment
- Python 3.11, virtualenv in .venv. Primary machine: MacBook Air (Apple Silicon) — use torch MPS if available, else CPU. Google Colab is a backup only.
- All dependencies pinned in requirements.txt. Do not add a dependency without stating why.

## Repo layout
```
README.md
CLAUDE.md
PROJE_GUNLUGU.md        # project log, in English
requirements.txt
data/                   # gitignored
docs/model_notes.md     # model card findings, leakage notes
src/
  prepare_data.py       # download, query extraction, docstring removal, filters, pools
  tokenize_code.py      # tokenization variants a/b/c
  bm25_search.py
  dense_search.py       # embedding, caching, chunked search
  hybrid.py             # optional: reciprocal rank fusion
  evaluate.py           # MRR@k, Recall@k, paired bootstrap
  error_analysis.py     # export failed queries for manual labeling
  run_all.py            # reproduce all experiments with one command
tests/                  # pytest; includes textbook reference examples
notebooks/              # exploration only, no core logic
results/                # JSON metrics, CSV tables, PNG plots
app/                    # optional Streamlit demo
```

## Working conventions
- Work strictly phase by phase. At the end of each phase: run pytest, append an entry to PROJE_GUNLUGU.md (in English: date, author from `git config user.name`, what was done, results/decisions, problems — including failed attempts and deviations from the plan), commit, then STOP and summarize. Never start the next phase unprompted.
- Never touch the test split unless the prompt says "final test run".
- Core logic lives in src/ as small, typed, documented functions; notebooks are for exploration only.
- If something is not decided in this file, ask instead of guessing. When a new decision is made, add it to the Decisions log below.
- The report will state that code was written with Claude Code assistance (generative AI disclosure); design decisions, verification and error analysis are done by the team.

## Collaboration (two people, shared GitHub repo)
- Repo: https://github.com/yagmurdemirkaya/nlp-code-search (owner: Yağmur; collaborator: Toprak).
- Never commit directly to main. At the start of a phase: `git checkout main && git pull`, then create a branch named `phase-<n>-<short-name>`.
- At the end of a phase (after the usual end-of-phase steps): push the branch and open a pull request with `gh pr create` (if gh is not available, tell me the branch name so I can open the PR on GitHub). The PR description summarizes what changed, test status, and anything the reviewer should check.
- Do not merge your own PR; the other team member reviews and merges.
- Ownership: Toprak — phases 1, 2, 4 (data, BM25). Yağmur — phases 3, 5 (evaluation, dense retrieval). Phases 6–9 shared.
- PROJE_GUNLUGU.md and the Decisions log are append-only; on merge conflicts there, keep both entries in date order.
- Result files in results/ always include a timestamp in the filename so parallel work never overwrites them.
- Processed data and embeddings are regenerated locally by each person from the scripts; never commit them.

## Decisions log
- 2026-10-30: Valid split for all tuning/selection; test run once at the end.
- 2026-10-30: All filtered test functions are used as queries (no 1,000-query subsample); similarities computed in chunks.
- 2026-10-30: Project log (PROJE_GUNLUGU.md) is written in English; only the final report is in Turkish.
- 2026-10-30: Shared GitHub repo (yagmurdemirkaya/nlp-code-search); branch-per-phase + pull request workflow.

## Phase status
- [ ] 0 Setup
- [ ] 1 Data download & inspection
- [ ] 2 Data preparation & leakage checks
- [ ] 3 Evaluation module + textbook tests
- [ ] 4 BM25 + tokenization ablation (valid)
- [ ] 5 Dense retrieval (valid)
- [ ] 6 Final test run, pool-size experiment, statistics, plots
- [ ] 7 Optional: hybrid RRF + 99 real queries
- [ ] 8 Error analysis export
- [ ] 9 README, optional Streamlit demo, cleanup
