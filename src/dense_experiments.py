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

Follow-up stage ``--stage len-extension --previous-summary <file>`` (team decision 2026-11-06):
runs max length 128 for both models and re-selects per model over the earlier runs (read from the
earlier summary) plus the new ones, by the same rule.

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
LEN_EXTENSION = (128,)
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


def environment() -> dict:
    """Library versions and platform recorded in every results file."""
    import sentence_transformers
    import torch
    import transformers

    return {"python": platform.python_version(), "platform": platform.platform(),
            "torch": torch.__version__, "transformers": transformers.__version__,
            "sentence_transformers": sentence_transformers.__version__,
            "numpy": np.__version__}  # fmt: skip


class Context:
    """Data and fixed inputs shared by all runs of one invocation."""

    def __init__(self, split: str, final_test_run: bool) -> None:
        self.split = split
        self.df, self.sha = load_split(split, final_test_run)
        self.ts = timestamp()
        self.ids = self.df["id"].tolist()
        self.queries = self.df["query"].tolist()
        self.codes = self.df["code"].tolist()
        rng = np.random.default_rng(SEED)
        self.timing_q = [self.queries[i] for i in rng.permutation(len(self.df))[:TIMING_QUERIES]]
        self.correct = np.arange(len(self.df))
        self.env = environment()
        self.lengths: dict[str, dict] = {}


def run_one(ctx: Context, key: str, max_len: int, extra: dict | None = None) -> dict:
    """Embed (cached), evaluate one model/max_len on the full pool, write its results file."""
    spec, split, n = MODELS[key], ctx.split, len(ctx.df)
    encoder = load_encoder(key, max_len)
    if key not in ctx.lengths:  # tokenizer lengths do not depend on max_len
        ctx.lengths[key] = {
            "code": length_stats(encoder.token_lengths(ctx.codes)),
            "query": length_stats(encoder.token_lengths(ctx.queries)),
        }
        ex = ctx.lengths[key]["code"]["exceeding"]
        print(f"{key}: code tokens > 128: {ex['128']['count']:,}, > 256: "
              f"{ex['256']['count']:,}, > 512: {ex['512']['count']:,}")  # fmt: skip
    bs = BATCH_SIZE[key]
    d_emb, d_meta = embed_cached(encoder, ctx.codes, ctx.ids, split, "code", ctx.sha, bs, print)
    q_emb, q_meta = embed_cached(encoder, ctx.queries, ctx.ids, split, "query", ctx.sha, bs, print)
    t0 = time.perf_counter()
    ranks = dense_ranks_of_correct(q_emb, d_emb, ctx.correct, CHUNK_SIZE)
    eval_s = time.perf_counter() - t0
    single = time_single_queries(encoder, ctx.timing_q, d_emb)
    metrics = retrieval_metrics(ranks)
    name = f"dense_{split}_full_{key}_len-{max_len}"
    payload = {
        "name": name,
        "split": split,
        "pool_size": "full",
        "n_candidates": n,
        "n_queries": n,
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
        "data": {"file": f"data/processed/{split}.parquet", "sha256": ctx.sha},
        "metrics": metrics,
        "embeddings": {"code": d_meta, "query": q_meta},
        "timing": {
            "embed_code_s": d_meta["embed_seconds"],
            "embed_query_s": q_meta["embed_seconds"],
            "embed_from_cache": d_meta["from_cache"] or q_meta["from_cache"],
            "batch_eval_s": eval_s,
            "batch_eval_ms_per_query": 1e3 * eval_s / n,
            "single_query": single,
        },
        "token_lengths": ctx.lengths[key],
        "environment": ctx.env,
        **(extra or {}),
        "per_query": {"ids": ctx.ids, "ranks": ranks.tolist()},
    }
    path = write_result(name, payload, ts=ctx.ts)
    row = {"name": name, "file": path.name, "model_key": key, "max_len": max_len, **metrics,
           "embed_code_s": d_meta["embed_seconds"], "embed_query_s": q_meta["embed_seconds"],
           "single_query_total_mean_ms": single["total"]["mean_ms"],
           "ranks": ranks}  # fmt: skip
    print(_fmt(row), f"| embed code {d_meta['embed_seconds']:.0f}s")
    return row


def load_run(file: str, ids: list[str]) -> dict:
    """A dense run written earlier, as a table row (query order must match)."""
    r = json.loads((RESULTS_DIR / file).read_text(encoding="utf-8"))
    if r["per_query"]["ids"] != ids:
        raise ValueError(f"{file}: query order differs")
    t = r["timing"]
    return {"name": r["name"], "file": file, "model_key": r["params"]["model_key"],
            "max_len": r["params"]["max_len"], **r["metrics"],
            "embed_code_s": t["embed_code_s"], "embed_query_s": t["embed_query_s"],
            "single_query_total_mean_ms": t["single_query"]["total"]["mean_ms"],
            "ranks": np.asarray(r["per_query"]["ranks"])}  # fmt: skip


COLUMNS = ["name", "model_key", "max_len", "MRR@10", "Recall@1", "Recall@5", "Recall@10",
           "embed_code_s", "embed_query_s", "single_query_total_mean_ms", "file"]  # fmt: skip


def select(runs: Sequence[dict]) -> dict[str, dict]:
    """Per model, the run with the highest primary metric."""
    return {
        key: max((r for r in runs if r["model_key"] == key), key=lambda r: r[PRIMARY])
        for key in MODEL_KEYS
    }


def write_summary(ctx: Context, name: str, runs: list[dict], comparisons: list[dict],
                  selected: dict[str, dict], bm25: dict, extra: dict) -> None:  # fmt: skip
    """Summary JSON + CSV table of a stage, and a short console report."""
    summary = {
        "name": name,
        "split": ctx.split,
        "pool_size": "full",
        "n_queries": len(ctx.df),
        "data": {"file": f"data/processed/{ctx.split}.parquet", "sha256": ctx.sha},
        "models": {
            k: {"repo_id": MODELS[k].repo_id, "revision": MODELS[k].revision} for k in MODEL_KEYS
        },
        "selection_rule": f"per model, max_len with the highest {PRIMARY} on {ctx.split}",
        **extra,
        "selected": {k: {"max_len": r["max_len"], "file": r["file"]} for k, r in selected.items()},
        "table": [{c: r[c] for c in COLUMNS} for r in runs],
        "bm25_reference": {
            "file": BM25_SELECTED,
            **{m: bm25[m] for m in ("MRR@10", "Recall@1", "Recall@5", "Recall@10")},
        },
        "comparisons": comparisons,
        "environment": ctx.env,
    }
    path = write_result(name, summary, ts=ctx.ts)
    table = name.replace("_summary", "_table")
    with (RESULTS_DIR / f"{ctx.ts}_{table}.csv").open("x", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows({c: r[c] for c in COLUMNS} for r in runs)
    for key, r in selected.items():
        print(f"selected {key}: max_len {r['max_len']} ({PRIMARY} {r[PRIMARY]:.4f})")
    for c in comparisons:
        b, m = c["mrr10_diff_bootstrap"], c["recall10_mcnemar"]
        ci = f"[{b['ci_low']:+.4f}, {b['ci_high']:+.4f}]"
        print(f"{c['a']} vs {c['b']}: dMRR@10 {b['observed_diff']:+.4f} {ci} "
              f"McNemar b={m['b']} c={m['c']} p={m['p_value']:.3g}")  # fmt: skip
    print(f"wrote {path.name}")


def run_phase5(ctx: Context) -> None:
    """Original Phase 5 stage: max_len in :data:`MAX_LENS` for both models."""
    runs = [run_one(ctx, key, max_len) for key in MODEL_KEYS for max_len in MAX_LENS]
    selected = select(runs)
    by = {(r["model_key"], r["max_len"]): r for r in runs}
    bm25 = load_bm25_run(ctx.ids)
    comparisons = [compare(by[(k, 512)], by[(k, 256)]) for k in MODEL_KEYS]
    comparisons.append(compare(selected["unixcoder"], selected["minilm"]))
    comparisons += [compare(selected[k], bm25) for k in MODEL_KEYS]
    write_summary(ctx, f"dense_{ctx.split}_phase5_summary", runs, comparisons, selected, bm25,
                  {"token_lengths": ctx.lengths})  # fmt: skip


def run_len_extension(ctx: Context, previous_summary: str) -> None:
    """Team decision 2026-11-06: add max_len in :data:`LEN_EXTENSION` for both models and
    re-select per model over the earlier runs (read from ``previous_summary``) plus the new ones,
    by the same rule. Compares each new run with the previously selected run of its model, and
    the (re-)selected models with each other and with BM25."""
    prev = json.loads((RESULTS_DIR / previous_summary).read_text(encoding="utf-8"))
    if prev["split"] != ctx.split or prev["data"]["sha256"] != ctx.sha:
        raise ValueError("previous summary is for other data")
    old = [load_run(row["file"], ctx.ids) for row in prev["table"]]
    new = [run_one(ctx, key, max_len, {"stage": "max_len_extension",
                                       "previous_summary": previous_summary})
           for key in MODEL_KEYS for max_len in LEN_EXTENSION]  # fmt: skip
    old_sel = {k: next(r for r in old if r["file"] == v["file"])
               for k, v in prev["selected"].items()}  # fmt: skip
    selected = select([*old, *new])
    bm25 = load_bm25_run(ctx.ids)
    comparisons = [compare(r, old_sel[r["model_key"]]) for r in new]
    comparisons.append(compare(selected["unixcoder"], selected["minilm"]))
    comparisons += [compare(selected[k], bm25) for k in MODEL_KEYS]
    extra = {
        "previous_summary": previous_summary,
        "max_len_extension": list(LEN_EXTENSION),
        "previous_selected": prev["selected"],
        "selection_changed": {k: selected[k]["file"] != old_sel[k]["file"] for k in MODEL_KEYS},
        "token_lengths": ctx.lengths,
    }
    write_summary(ctx, f"dense_{ctx.split}_len_extension_summary", [*old, *new], comparisons,
                  selected, bm25, extra)  # fmt: skip


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--split", default="valid", choices=["valid", "test"])
    parser.add_argument("--final-test-run", action="store_true")
    parser.add_argument("--stage", default="phase5", choices=["phase5", "len-extension"])
    parser.add_argument("--previous-summary", help="results file name (len-extension stage)")
    args = parser.parse_args(argv)
    if args.stage == "len-extension" and not args.previous_summary:
        parser.error("--previous-summary is required for --stage len-extension")
    ctx = Context(args.split, args.final_test_run)
    print(f"{ctx.split}: {len(ctx.df):,} functions (full pool) | results prefix {ctx.ts}")
    if args.stage == "len-extension":
        run_len_extension(ctx, args.previous_summary)
    else:
        run_phase5(ctx)


if __name__ == "__main__":
    main()
