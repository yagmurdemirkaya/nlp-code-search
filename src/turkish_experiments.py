"""Phase 8b: the 100 sampled test queries in English and in Turkish (FINAL TEST RUN only).

Rules pre-registered in the CLAUDE.md Decisions log (2026-11-28, Phase 8b) before any metric:

- Pool: the full test pool (19,647 documents). Queries: the 100 sampled ids of
  results/turkish_queries.csv, each run once with ``query_en`` and once with ``query_tr``
  (never ``query_tr_draft``). The correct answer is the query's own function; ranks are
  pessimistic (CLAUDE.md §3 rules 4–5).
- Methods (frozen, no tuning): BM25 c (robertson, k1 1.5, b 1.0), MiniLM len 128, UniXcoder
  len 128, and paraphrase-multilingual-MiniLM-L12-v2 len 128 (pool embedded with it too).
- Metrics: MRR@10, Recall@1, Recall@10. Statistics: paired bootstrap 95% CI (1,000 resamples
  over queries, seed 42) of TR − EN per method, plus multilingual-TR − MiniLM-EN. n = 100, so
  results are tendencies only.

Run:  .venv/bin/python -m src.turkish_experiments --final-test-run
"""

from __future__ import annotations

import argparse
import csv
import json
import time
from collections.abc import Sequence
from pathlib import Path

import numpy as np
import pandas as pd

from src.bm25_experiments import load_split
from src.bm25_search import BM25Index
from src.dense_experiments import BATCH_SIZE, environment
from src.dense_search import MODELS, dense_ranks_of_correct, embed_cached, load_encoder
from src.download_data import sha256_file
from src.evaluate import (
    RESULTS_DIR,
    hits_at_k,
    paired_bootstrap_ci,
    reciprocal_ranks,
    retrieval_metrics,
    write_result,
)
from src.evaluate import timestamp as make_timestamp
from src.final_experiments import FROZEN

QUERIES_CSV = RESULTS_DIR / "turkish_queries.csv"
SAMPLE_JSON = RESULTS_DIR / "20261128_230506_turkish_queries_sample.json"
N_QUERIES = 100
LANGS = ("en", "tr")
SEED = 42
N_RESAMPLES = 1000
TIE_RULE = "pessimistic (rank = 1 + #other candidates with score >= correct)"

CONFIGS: dict[str, dict] = {
    "bm25_c": FROZEN["bm25_c"],
    "minilm": FROZEN["minilm"],
    "unixcoder": FROZEN["unixcoder"],
    "multilingual_minilm": {"method": "dense", "model_key": "multilingual-minilm", "max_len": 128,
                            "label": "Multilingual MiniLM (len 128)"},
}  # fmt: skip
METHODS = tuple(CONFIGS)
BATCH = {**BATCH_SIZE, "multilingual-minilm": 64}

# Comparisons (A − B), pre-registered: TR − EN per method, plus multilingual-TR − MiniLM-EN.
COMPARISONS: tuple[tuple[tuple[str, str], tuple[str, str]], ...] = (
    *(((m, "tr"), (m, "en")) for m in METHODS),
    (("multilingual_minilm", "tr"), ("minilm", "en")),
)
# Phase 6 per-query ranks of the same frozen configurations (EN agreement check only).
PHASE6_FILES = {m: f"20261117_160327_final_test_full_{m}.json"
                for m in ("bm25_c", "minilm", "unixcoder")}  # fmt: skip


# --------------------------------------------------------------------------------------------
# Queries
# --------------------------------------------------------------------------------------------


def load_queries(path: Path, sample_ids: Sequence[str], processed: pd.DataFrame) -> pd.DataFrame:
    """Validated query table: sampled ids, no empty ``query_tr``, ``query_en`` as processed.

    ``processed`` is the processed test split (columns ``id``, ``query``).
    """
    df = pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8")
    need = {"id", "query_en", "query_tr_draft", "query_tr", "source"}
    if missing := need - set(df.columns):
        raise ValueError(f"{path.name}: missing columns {sorted(missing)}")
    if len(df) != len(sample_ids) or df["id"].tolist() != list(sample_ids):
        raise ValueError(f"{path.name}: ids differ from the Phase 8a sample (or their order)")
    empty = [i + 1 for i, t in enumerate(df["query_tr"]) if not t.strip()]
    if empty:
        raise ValueError(f"{path.name}: empty query_tr in rows {empty}")
    q = processed.set_index("id")["query"]
    bad = [r for r, (i, e) in enumerate(zip(df["id"], df["query_en"], strict=True), 1)
           if q.get(i) != e]  # fmt: skip
    if bad:
        raise ValueError(f"{path.name}: query_en differs from the processed query in rows {bad}")
    return df


# --------------------------------------------------------------------------------------------
# Ranks
# --------------------------------------------------------------------------------------------


def bm25_term_counts(index: BM25Index, en: Sequence[str], tr: Sequence[str]) -> dict[str, list]:
    """Per query: distinct in-vocabulary BM25 terms (EN, TR) and TR terms also in the EN query."""
    out: dict[str, list] = {"terms_en": [], "terms_tr": [], "terms_tr_shared_with_en": []}
    for e, t in zip(en, tr, strict=True):
        te, tt = set(index.query_term_ids(e)), index.query_term_ids(t)
        out["terms_en"].append(len(te))
        out["terms_tr"].append(len(tt))
        out["terms_tr_shared_with_en"].append(sum(1 for i in tt if i in te))
    return out


def comparison(a: np.ndarray, b: np.ndarray) -> dict[str, dict]:
    """Paired bootstrap CI of A − B for RR@10, hit@1 and hit@10 (same seed for each)."""
    per_query = {"MRR@10": lambda r: reciprocal_ranks(r, 10),
                 "Recall@1": lambda r: hits_at_k(r, 1).astype(float),
                 "Recall@10": lambda r: hits_at_k(r, 10).astype(float)}  # fmt: skip
    out = {}
    for metric, fn in per_query.items():
        res = paired_bootstrap_ci(fn(a), fn(b), n_resamples=N_RESAMPLES, seed=SEED)
        out[metric] = {"diff": res.observed_diff, "ci_low": res.ci_low, "ci_high": res.ci_high}
    return out


def phase6_agreement(method: str, ids: Sequence[str], ranks: np.ndarray) -> dict:
    """Compare EN ranks with the Phase 6 full-pool per-query ranks of the same ids."""
    path = RESULTS_DIR / PHASE6_FILES[method]
    ref = json.loads(path.read_text(encoding="utf-8"))["per_query"]
    pos = {i: r for i, r in zip(ref["ids"], ref["ranks"], strict=True)}
    ref_ranks = np.array([pos[i] for i in ids])
    return {"file": path.name, "n_identical_ranks": int((ref_ranks == ranks).sum()),
            "n_queries": len(ids), "max_abs_rank_diff": int(np.abs(ref_ranks - ranks).max()),
            "MRR@10_now": retrieval_metrics(ranks)["MRR@10"],
            "MRR@10_phase6": retrieval_metrics(ref_ranks)["MRR@10"]}  # fmt: skip


def run(final_test_run: bool) -> dict:
    if not final_test_run:
        raise SystemExit("Phase 8b uses the test split: run with --final-test-run")
    ts = make_timestamp()
    pool, data_sha = load_split("test", final_test_run=True)
    sample_ids = json.loads(SAMPLE_JSON.read_text(encoding="utf-8"))["ids"]
    qdf = load_queries(QUERIES_CSV, sample_ids, pool)
    ids, codes, pool_ids = qdf["id"].tolist(), pool["code"].tolist(), pool["id"].tolist()
    pos = {i: k for k, i in enumerate(pool_ids)}
    correct = np.array([pos[i] for i in ids], dtype=np.int64)
    texts = {"en": qdf["query_en"].tolist(), "tr": qdf["query_tr"].tolist()}

    ranks: dict[tuple[str, str], np.ndarray] = {}
    info: dict[str, dict] = {}
    t0 = time.perf_counter()
    cfg = CONFIGS["bm25_c"]
    index = BM25Index.from_texts(codes, tokenizer=cfg["tokenizer"], k1=cfg["k1"], b=cfg["b"],
                                 idf_variant=cfg["idf_variant"])  # fmt: skip
    for lang in LANGS:
        ranks["bm25_c", lang] = index.ranks_of_correct(texts[lang], correct)
    terms = bm25_term_counts(index, texts["en"], texts["tr"])
    info["bm25_c"] = {"seconds": time.perf_counter() - t0}
    for m in METHODS[1:]:
        cfg = CONFIGS[m]
        t0 = time.perf_counter()
        enc = load_encoder(cfg["model_key"], cfg["max_len"])
        docs, meta = embed_cached(enc, codes, pool_ids, "test", "code", data_sha,
                                  BATCH[cfg["model_key"]], print)  # fmt: skip
        for lang in LANGS:
            qs = enc.encode(texts[lang], batch_size=BATCH[cfg["model_key"]])
            ranks[m, lang] = dense_ranks_of_correct(qs, docs, correct)
        info[m] = {"device": enc.device, "docs_from_cache": meta["from_cache"],
                   "seconds": time.perf_counter() - t0}  # fmt: skip

    env, files = environment(), {}
    csv_sha = sha256_file(QUERIES_CSV)
    for (m, lang), r in ranks.items():
        cfg = CONFIGS[m]
        spec = MODELS[cfg["model_key"]] if cfg["method"] == "dense" else None
        name = f"turkish_test_{m}_{lang}"
        files[f"{m}_{lang}"] = write_result(name, {
            "name": name, "split": "test", "pool_size": "full", "n_candidates": len(pool_ids),
            "n_queries": len(ids), "method": cfg["method"], "query_language": lang,
            "query_column": f"query_{lang}",
            "model": spec.repo_id if spec else None,
            "model_revision": spec.revision if spec else None,
            "params": {**{k: v for k, v in cfg.items() if k != "label"}, "tie_rule": TIE_RULE,
                       **({"device": info[m]["device"]} if spec else
                          {"count_query_duplicates": False, "oov_query_terms": "dropped"})},
            "data": {"file": "data/processed/test.parquet", "sha256": data_sha,
                     "queries": f"results/{QUERIES_CSV.name}", "queries_sha256": csv_sha},
            "metrics": retrieval_metrics(r), "environment": env, "timestamp": ts,
            "note": "FINAL TEST RUN (Phase 8b): pre-registered rules, no tuning.",
            "per_query": {"ids": ids, "ranks": r.tolist()},
        }, ts=ts).name  # fmt: skip

    comps = [{"a": f"{a[0]}_{a[1]}", "b": f"{b[0]}_{b[1]}", **comparison(ranks[a], ranks[b])}
             for a, b in COMPARISONS]  # fmt: skip
    metrics = {f"{m}_{lang}": retrieval_metrics(ranks[m, lang], recall_ks=(1, 10))
               for m in METHODS for lang in LANGS}  # fmt: skip
    agree = {m: phase6_agreement(m, ids, ranks[m, "en"]) for m in PHASE6_FILES}

    per_query = pd.DataFrame({"row": np.arange(1, len(ids) + 1), "id": ids,
                              **{f"rank_{m}_{lang}": ranks[m, lang]
                                 for m in METHODS for lang in LANGS},
                              **{f"bm25_{k}": v for k, v in terms.items()}})  # fmt: skip
    pq_path = RESULTS_DIR / f"{ts}_turkish_test_per_query.csv"
    per_query.to_csv(pq_path, index=False, encoding="utf-8")
    table_path = RESULTS_DIR / f"{ts}_turkish_test_table.csv"
    with table_path.open("x", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["method", "language", "MRR@10", "Recall@1", "Recall@10"])
        for m in METHODS:
            for lang in LANGS:
                x = metrics[f"{m}_{lang}"]
                w.writerow([CONFIGS[m]["label"], lang.upper(), f"{x['MRR@10']:.4f}",
                            f"{x['Recall@1']:.2f}", f"{x['Recall@10']:.2f}"])  # fmt: skip

    t = np.asarray(terms["terms_tr"])
    summary = {
        "name": "turkish_test_summary", "split": "test", "pool_size": "full",
        "n_candidates": len(pool_ids), "n_queries": len(ids),
        "note": "FINAL TEST RUN (Phase 8b): pre-registered rules (Decisions log 2026-11-28); "
                "n = 100, results are tendencies only.",
        "queries": {"file": f"results/{QUERIES_CSV.name}", "sha256": csv_sha,
                    "sample": SAMPLE_JSON.name, "column_en": "query_en", "column_tr": "query_tr"},
        "methods": {m: {k: v for k, v in c.items()} for m, c in CONFIGS.items()},
        "metrics": metrics,
        "comparisons": {"orientation": "A - B", "statistic": "paired bootstrap percentile 95% CI "
                        "of the mean per-query difference", "n_resamples": N_RESAMPLES,
                        "seed": SEED, "results": comps},
        "bm25_query_terms": {
            "tr_queries_with_0_terms": int((t == 0).sum()),
            "mean_terms_en": float(np.mean(terms["terms_en"])),
            "mean_terms_tr": float(t.mean()),
            "mean_terms_tr_shared_with_en": float(np.mean(terms["terms_tr_shared_with_en"])),
            "tr_queries_with_shared_term": int((np.asarray(terms["terms_tr_shared_with_en"]) > 0)
                                               .sum())},  # fmt: skip
        "phase6_agreement_en": agree, "timing": info, "files": files,
        "per_query_csv": pq_path.name, "table_csv": table_path.name, "timestamp": ts,
    }  # fmt: skip
    write_result("turkish_test_summary", summary, ts=ts)
    for m in METHODS:
        e, r = metrics[f"{m}_en"], metrics[f"{m}_tr"]
        print(
            f"{m:<20} MRR@10 EN {e['MRR@10']:.4f} TR {r['MRR@10']:.4f}  "
            f"R@10 EN {e['Recall@10']:.2f} TR {r['Recall@10']:.2f}"
        )
    for c in comps:
        d = c["MRR@10"]
        print(
            f"{c['a']} - {c['b']}: dMRR@10 {d['diff']:+.4f} [{d['ci_low']:+.4f}, "
            f"{d['ci_high']:+.4f}]"
        )
    for m, a in agree.items():
        print(f"EN vs Phase 6 {m}: {a['n_identical_ranks']}/{a['n_queries']} identical ranks")
    print(f"summary -> results/{ts}_turkish_test_summary.json")
    return summary


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--final-test-run", action="store_true",
                        help="run Phase 8b once on the test split")  # fmt: skip
    run(parser.parse_args(argv).final_test_run)


if __name__ == "__main__":
    main()
