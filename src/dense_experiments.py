"""Phase 5: dense retrieval on the valid split (MiniLM and UniXcoder; full pool).

Run: ``.venv/bin/python -m src.dense_experiments`` (default ``--split valid``). The test split is
refused unless ``--final-test-run`` is given (CLAUDE.md §2).

Steps:

1. Token lengths: how many documents and queries exceed 128/256/512/1024 tokens for each
   model's tokenizer (special tokens included), i.e. are truncated at a given max length.
2. For each model and max length in :data:`MAX_LENS`: embed documents and queries (cached in
   data/embeddings/), exact brute-force cosine search on the full pool, write a results file.
3. Selection rule, fixed before running: per model, the max length with the highest valid
   MRR@10. Paired comparisons (bootstrap CI on RR@10, exact McNemar on Recall@10 hits):
   512 vs 256 per model, UniXcoder vs MiniLM, and each selected model vs the selected BM25 run.
4. Timing: embedding time (documents, queries) and per-query search time, both as batch
   evaluation and as single queries (encode one query + dot products + top-10).

Report numbers come only from the results files written here.
"""

from __future__ import annotations

import argparse
import csv
import json
import platform
import time
from collections.abc import Sequence

import numpy as np

from src.bm25_experiments import compare, load_split
from src.dense_search import (
    CHUNK_SIZE,
    MODELS,
    Encoder,
    dense_ranks_of_correct,
    embed_cached,
    load_encoder,
    top_k,
)
from src.evaluate import RESULTS_DIR, retrieval_metrics, timestamp, write_result
from src.prepare_data import SEED

MODEL_KEYS = ("minilm", "unixcoder")
MAX_LENS = (256, 512)
BATCH_SIZE = {"minilm": 64, "unixcoder": 32}
LENGTH_THRESHOLDS = (128, 256, 512, 1024)
TIMING_QUERIES = 1000
WARMUP_QUERIES = 20
PRIMARY = "MRR@10"
BM25_SELECTED = "20261106_001725_bm25_valid_full_grid_tok-c_robertson_k1-1.5_b-1.0.json"


def length_stats(lengths: np.ndarray) -> dict:
    """Percentiles and the number/share of inputs longer than each threshold."""
    n = len(lengths)
    return {
        "n": n,
        "mean": float(lengths.mean()),
        "median": float(np.median(lengths)),
        "p90": float(np.percentile(lengths, 90)),
        "p99": float(np.percentile(lengths, 99)),
        "max": int(lengths.max()),
        "exceeding": {
            str(t): {"count": int((lengths > t).sum()), "share": float((lengths > t).mean())}
            for t in LENGTH_THRESHOLDS
        },
    }


def time_single_queries(encoder: Encoder, queries: Sequence[str], docs: np.ndarray) -> dict:
    """Per-query latency: encode one query, score all documents, take the top 10."""
    for q in queries[:WARMUP_QUERIES]:  # first MPS calls compile kernels; not timed
        top_k(encoder.encode([q], batch_size=1)[0], docs, 10)
    enc = np.empty(len(queries))
    search = np.empty(len(queries))
    for i, q in enumerate(queries):
        t0 = time.perf_counter()
        v = encoder.encode([q], batch_size=1)[0]
        t1 = time.perf_counter()
        top_k(v, docs, 10)
        t2 = time.perf_counter()
        enc[i], search[i] = t1 - t0, t2 - t1

    def summary(x: np.ndarray) -> dict:
        ms = 1e3 * x
        return {"mean_ms": float(ms.mean()), "median_ms": float(np.median(ms)),
                "p95_ms": float(np.percentile(ms, 95))}  # fmt: skip

    return {
        "n_queries": len(queries),
        "warmup_queries": WARMUP_QUERIES,
        "k": 10,
        "encode": summary(enc),
        "search": summary(search),
        "total": summary(enc + search),
    }


def _fmt(r: dict) -> str:
    return (
        f"{r['model_key']:<10} len {r['max_len']:>4}  MRR@10 {r['MRR@10']:.4f}  R@1 "
        f"{r['Recall@1']:.4f}  R@5 {r['Recall@5']:.4f}  R@10 {r['Recall@10']:.4f}"
    )


def load_bm25_run(df_ids: list[str], file: str = BM25_SELECTED) -> dict:
    """The selected BM25 run (Phase 4) as a comparison row; query order must match."""
    r = json.loads((RESULTS_DIR / file).read_text(encoding="utf-8"))
    if r["per_query"]["ids"] != df_ids:
        raise ValueError(f"{file}: query order differs")
    return {"name": r["name"], "ranks": np.asarray(r["per_query"]["ranks"]), **r["metrics"]}


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--split", default="valid", choices=["valid", "test"])
    parser.add_argument("--final-test-run", action="store_true")
    args = parser.parse_args(argv)
    split = args.split
    df, sha = load_split(split, args.final_test_run)
    ts = timestamp()
    ids, queries, codes = df["id"].tolist(), df["query"].tolist(), df["code"].tolist()
    rng = np.random.default_rng(SEED)
    timing_q = [queries[i] for i in rng.permutation(len(df))[:TIMING_QUERIES]]
    correct = np.arange(len(df))
    import torch
    import transformers

    env = {"python": platform.python_version(), "platform": platform.platform(),
           "torch": torch.__version__, "transformers": transformers.__version__,
           "numpy": np.__version__}  # fmt: skip
    try:
        import sentence_transformers

        env["sentence_transformers"] = sentence_transformers.__version__
    except ImportError:  # pragma: no cover
        pass
    print(f"{split}: {len(df):,} functions (full pool) | results prefix {ts}")

    lengths: dict[str, dict] = {}
    runs: list[dict] = []
    for key in MODEL_KEYS:
        spec = MODELS[key]
        for max_len in MAX_LENS:
            encoder = load_encoder(key, max_len)
            if key not in lengths:  # tokenizer lengths do not depend on max_len
                lengths[key] = {
                    "code": length_stats(encoder.token_lengths(codes)),
                    "query": length_stats(encoder.token_lengths(queries)),
                }
                ex = lengths[key]["code"]["exceeding"]
                print(f"{key}: code tokens > 256: {ex['256']['count']:,}, "
                      f"> 512: {ex['512']['count']:,}")  # fmt: skip
            bs = BATCH_SIZE[key]
            d_emb, d_meta = embed_cached(encoder, codes, ids, split, "code", sha, bs, print)
            q_emb, q_meta = embed_cached(encoder, queries, ids, split, "query", sha, bs, print)
            t0 = time.perf_counter()
            ranks = dense_ranks_of_correct(q_emb, d_emb, correct, CHUNK_SIZE)
            eval_s = time.perf_counter() - t0
            single = time_single_queries(encoder, timing_q, d_emb)
            metrics = retrieval_metrics(ranks)
            name = f"dense_{split}_full_{key}_len-{max_len}"
            payload = {
                "name": name,
                "split": split,
                "pool_size": "full",
                "n_candidates": len(df),
                "n_queries": len(df),
                "method": "dense",
                "model": spec.repo_id,
                "model_revision": spec.revision,
                "params": {
                    "model_key": key,
                    "backend": spec.backend,
                    "max_len": max_len,
                    "max_len_applies_to": "documents and queries",
                    "pooling": "mean over non-padding tokens",
                    "normalization": "L2",
                    "similarity": "dot product of L2-normalized vectors (cosine)",
                    "search": "exact brute force, numpy float32",
                    "input_format": "[CLS] <encoder-only> [SEP] tokens [SEP]"
                    if key == "unixcoder"
                    else "tokenizer default ([CLS] tokens [SEP])",
                    "batch_size": bs,
                    "chunk_size": CHUNK_SIZE,
                    "device": encoder.device,
                    "tie_rule": "pessimistic (rank = 1 + #other candidates with score >= correct)",
                },
                "data": {"file": f"data/processed/{split}.parquet", "sha256": sha},
                "metrics": metrics,
                "embeddings": {"code": d_meta, "query": q_meta},
                "timing": {
                    "embed_code_s": d_meta["embed_seconds"],
                    "embed_query_s": q_meta["embed_seconds"],
                    "embed_from_cache": d_meta["from_cache"] or q_meta["from_cache"],
                    "batch_eval_s": eval_s,
                    "batch_eval_ms_per_query": 1e3 * eval_s / len(df),
                    "single_query": single,
                },
                "token_lengths": lengths[key],
                "environment": env,
                "per_query": {"ids": ids, "ranks": ranks.tolist()},
            }
            path = write_result(name, payload, ts=ts)
            row = {"name": name, "file": path.name, "model_key": key, "max_len": max_len,
                   **metrics, "embed_code_s": d_meta["embed_seconds"],
                   "embed_query_s": q_meta["embed_seconds"],
                   "single_query_total_mean_ms": single["total"]["mean_ms"],
                   "ranks": ranks}  # fmt: skip
            runs.append(row)
            print(_fmt(row), f"| embed code {d_meta['embed_seconds']:.0f}s")
            del encoder

    selected = {
        key: max((r for r in runs if r["model_key"] == key), key=lambda r: r[PRIMARY])
        for key in MODEL_KEYS
    }
    for key, r in selected.items():
        print(f"selected {key}: max_len {r['max_len']} ({PRIMARY} {r[PRIMARY]:.4f})")
    by = {(r["model_key"], r["max_len"]): r for r in runs}
    bm25 = load_bm25_run(ids)
    comparisons = [compare(by[(k, 512)], by[(k, 256)]) for k in MODEL_KEYS]
    comparisons.append(compare(selected["unixcoder"], selected["minilm"]))
    comparisons += [compare(selected[k], bm25) for k in MODEL_KEYS]

    columns = ["name", "model_key", "max_len", "MRR@10", "Recall@1", "Recall@5", "Recall@10",
               "embed_code_s", "embed_query_s", "single_query_total_mean_ms", "file"]  # fmt: skip
    summary = {
        "name": f"dense_{split}_phase5_summary",
        "split": split,
        "pool_size": "full",
        "n_queries": len(df),
        "data": {"file": f"data/processed/{split}.parquet", "sha256": sha},
        "models": {
            k: {"repo_id": MODELS[k].repo_id, "revision": MODELS[k].revision} for k in MODEL_KEYS
        },  # fmt: skip
        "selection_rule": f"per model, max_len with the highest {PRIMARY} on {split}",
        "selected": {k: {"max_len": r["max_len"], "file": r["file"]} for k, r in selected.items()},
        "token_lengths": lengths,
        "table": [{c: r[c] for c in columns} for r in runs],
        "bm25_reference": {
            "file": BM25_SELECTED,
            **{m: bm25[m] for m in ("MRR@10", "Recall@1", "Recall@5", "Recall@10")},
        },  # fmt: skip
        "comparisons": comparisons,
        "environment": env,
    }
    path = write_result(f"dense_{split}_phase5_summary", summary, ts=ts)
    with (RESULTS_DIR / f"{ts}_dense_{split}_phase5_table.csv").open("x", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=columns)
        w.writeheader()
        w.writerows({c: r[c] for c in columns} for r in runs)
    for c in comparisons:
        b, m = c["mrr10_diff_bootstrap"], c["recall10_mcnemar"]
        ci = f"[{b['ci_low']:+.4f}, {b['ci_high']:+.4f}]"
        print(f"{c['a']} vs {c['b']}: dMRR@10 {b['observed_diff']:+.4f} {ci} "
              f"McNemar p={m['p_value']:.3g}")  # fmt: skip
    print(f"wrote {path.name}")


if __name__ == "__main__":
    main()
