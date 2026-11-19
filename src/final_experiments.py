"""Phase 6: FINAL TEST RUN of the frozen configurations (pool-size experiment, statistics, figures).

Run: ``.venv/bin/python -m src.final_experiments --final-test-run`` (test split, pools full, 5k,
1k). The test split is refused without ``--final-test-run`` (CLAUDE.md §2). ``--quick`` runs the
same pipeline on the valid 1k pool and writes into ``results/quick/`` (gitignored); it is a smoke
test only and never touches test.

Methods are exactly the "Frozen configuration for the FINAL TEST RUN" block of the CLAUDE.md
Decisions log (:data:`FROZEN`); nothing is tuned here.

Steps:

1. For every pool (nested, CLAUDE.md §3 rule 7) and method: rank each pool query's own function
   among the pool's candidates. BM25 is indexed on the pool's documents only (IDF and average
   document length come from the pool, as for any collection); dense documents are embedded once
   for the largest pool (cached in data/embeddings/) and sliced for the smaller pools.
2. Paired comparisons on the full pool (:data:`COMPARISONS`, orientation A - B): bootstrap CI on
   RR@10 and exact McNemar on Recall@10 hits (src/bm25_experiments.py ``compare``).
3. Descriptive breakdowns on the full pool: MRR@10 / Recall@10 by query-length bucket (words)
   and code-length bucket (lines of the docstring-stripped code), quartile edges of that pool;
   truncation at the dense max length (tokens incl. special tokens > 128) vs. success.
4. Outputs: one results JSON per run, a summary JSON, CSV tables and 300-dpi PNG figures, all with
   one timestamp prefix; the final run also writes ``results/final_table.csv`` and
   ``results/final_table.md`` (never overwritten).
"""

from __future__ import annotations

import argparse
import csv
import json
import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from src.bm25_experiments import compare, load_split
from src.bm25_search import BM25Index
from src.dense_experiments import BATCH_SIZE, environment
from src.dense_search import MODELS, dense_ranks_of_correct, embed_cached, load_encoder
from src.evaluate import RESULTS_DIR, dumps_result, hits_at_k, reciprocal_ranks, retrieval_metrics
from src.evaluate import timestamp as make_timestamp
from src.prepare_data import POOL_SIZES, load_pools

# Frozen configuration (CLAUDE.md Decisions log, 2026-11-06). Do not edit after the final run.
FROZEN: dict[str, dict] = {
    "bm25_a": {"method": "bm25", "tokenizer": "a", "idf_variant": "robertson", "k1": 1.2,
               "b": 0.75, "label": "BM25 (a, k1=1.2, b=0.75)"},
    "bm25_c": {"method": "bm25", "tokenizer": "c", "idf_variant": "robertson", "k1": 1.5,
               "b": 1.0, "label": "BM25 (c, k1=1.5, b=1.0)"},
    "minilm": {"method": "dense", "model_key": "minilm", "max_len": 128,
               "label": "MiniLM (len 128)"},
    "unixcoder": {"method": "dense", "model_key": "unixcoder", "max_len": 128,
                  "label": "UniXcoder (len 128)"},
}  # fmt: skip
METHODS = tuple(FROZEN)
BEST_BM25 = "bm25_c"
DENSE = ("minilm", "unixcoder")
# (A, B): differences are A - B, as in Phases 4-5 (dense - BM25, UniXcoder - MiniLM).
COMPARISONS = (("minilm", "bm25_c"), ("unixcoder", "bm25_c"), ("unixcoder", "minilm"))
POOL_ORDER = ("1k", "5k", "full")
N_BUCKETS = 4
METRICS = ("MRR@10", "Recall@1", "Recall@5", "Recall@10")
# Categorical slots 1-4 of the dataviz reference palette (validated, light surface); fixed order.
COLORS = {"bm25_a": "#2a78d6", "bm25_c": "#eb6834", "minilm": "#1baf7a", "unixcoder": "#eda100"}
MARKERS = {"bm25_a": "o", "bm25_c": "s", "minilm": "^", "unixcoder": "D"}
TEXT, MUTED, GRID = "#0b0b0b", "#52514e", "#e4e3df"
DPI = 300
QUICK_DIR = RESULTS_DIR / "quick"


# --------------------------------------------------------------------------------------------
# Pools and features
# --------------------------------------------------------------------------------------------


def pool_positions(df_ids: Sequence[str], pool_ids: Sequence[str]) -> np.ndarray:
    """Row positions of a pool's ids in the split frame, in frame order."""
    where = {i: n for n, i in enumerate(df_ids)}
    missing = [i for i in pool_ids if i not in where]
    if missing:
        raise ValueError(f"{len(missing)} pool ids not in the split (e.g. {missing[0]})")
    return np.sort(np.fromiter((where[i] for i in pool_ids), dtype=np.int64, count=len(pool_ids)))


def query_words(queries: Sequence[str]) -> np.ndarray:
    """Whitespace-separated words per query (the unit of the 3-word filter)."""
    return np.array([len(q.split()) for q in queries])


def code_lines(codes: Sequence[str]) -> np.ndarray:
    """Non-empty lines of the docstring-stripped code."""
    return np.array([sum(1 for ln in c.splitlines() if ln.strip()) for c in codes])


def quantile_buckets(values: np.ndarray, n: int = N_BUCKETS) -> tuple[np.ndarray, list[str]]:
    """Bucket integer values by quantile edges; returns bucket index per value and range labels.

    Edges are the 0, 1/n, ..., 1 quantiles rounded down to integers; duplicate edges are merged,
    so there can be fewer than ``n`` buckets. Bucket j holds values in (edge_j, edge_j+1], the
    first one also includes the minimum.
    """
    edges = np.unique(np.floor(np.quantile(values, np.linspace(0, 1, n + 1))).astype(int))
    if len(edges) < 2:
        return np.zeros(len(values), dtype=int), [f"{edges[0]}"]
    idx = np.searchsorted(edges, values, side="left") - 1
    idx = np.clip(idx, 0, len(edges) - 2)
    labels = []
    for j in range(len(edges) - 1):
        lo = edges[j] if j == 0 else edges[j] + 1
        hi = edges[j + 1]
        labels.append(f"{lo}" if lo == hi else f"{lo}-{hi}")
    return idx, labels


# --------------------------------------------------------------------------------------------
# Runs
# --------------------------------------------------------------------------------------------


class Run:
    """Data, output location and fixed inputs of one invocation (final or quick)."""

    def __init__(self, split: str, pools: Sequence[str], out_dir: Path, final: bool) -> None:
        self.split, self.pools, self.out_dir, self.final = split, list(pools), out_dir, final
        self.df, self.sha = load_split(split, final_test_run=final)
        self.ids = self.df["id"].tolist()
        self.queries = self.df["query"].tolist()
        self.codes = self.df["code"].tolist()
        all_pools = load_pools(split)
        self.positions = {p: pool_positions(self.ids, all_pools[p]) for p in self.pools}
        self.largest = max(self.pools, key=lambda p: len(self.positions[p]))
        self.ts = make_timestamp()
        self.prefix = f"final_{split}" if final else f"quick_{split}"
        self.env = environment()
        self.out_dir.mkdir(parents=True, exist_ok=True)

    def path(self, name: str, ext: str) -> Path:
        return self.out_dir / f"{self.ts}_{self.prefix}_{name}.{ext}"

    def write_json(self, name: str, payload: dict) -> Path:
        path = self.path(name, "json")
        with path.open("x", encoding="utf-8") as fh:
            fh.write(dumps_result(payload))
        return path


def bm25_ranks(run: Run, cfg: dict, pos: np.ndarray) -> tuple[np.ndarray, dict]:
    """BM25 indexed on the pool's documents; each pool query against its own pool."""
    t0 = time.perf_counter()
    index = BM25Index.from_texts(
        [run.codes[i] for i in pos], tokenizer=cfg["tokenizer"], k1=cfg["k1"], b=cfg["b"],
        idf_variant=cfg["idf_variant"],
    )  # fmt: skip
    t1 = time.perf_counter()
    ranks = index.ranks_of_correct([run.queries[i] for i in pos], np.arange(len(pos)))
    t2 = time.perf_counter()
    params = {**index.params(), "count_query_duplicates": False, "oov_query_terms": "dropped",
              "index_built_on": "pool documents only"}  # fmt: skip
    return ranks, {"params": params, "timing": {"index_s": t1 - t0, "eval_s": t2 - t1}}


class DenseCache:
    """Per model: embeddings of the largest pool's documents and queries, plus token lengths."""

    def __init__(self, run: Run, key: str, max_len: int) -> None:
        self.key, self.max_len = key, max_len
        pos = run.positions[run.largest]
        self.base = pos  # row positions covered, in frame order
        encoder = load_encoder(key, max_len)
        self.device = encoder.device
        ids = [run.ids[i] for i in pos]
        codes = [run.codes[i] for i in pos]
        queries = [run.queries[i] for i in pos]
        label = run.split if run.largest == "full" else f"{run.split}-{run.largest}"
        bs = BATCH_SIZE[key]
        self.docs, self.doc_meta = embed_cached(encoder, codes, ids, label, "code", run.sha, bs,
                                                print)  # fmt: skip
        self.qs, self.q_meta = embed_cached(encoder, queries, ids, label, "query", run.sha, bs,
                                            print)  # fmt: skip
        self.code_tokens = encoder.token_lengths(codes)
        self.query_tokens = encoder.token_lengths(queries)

    def rows(self, pos: np.ndarray) -> np.ndarray:
        """Indices into the cached arrays for frame positions ``pos``."""
        return np.searchsorted(self.base, pos)


def dense_ranks(cache: DenseCache, pos: np.ndarray) -> tuple[np.ndarray, dict]:
    rows = cache.rows(pos)
    t0 = time.perf_counter()
    ranks = dense_ranks_of_correct(cache.qs[rows], cache.docs[rows], np.arange(len(pos)))
    params = {
        "model_key": cache.key, "max_len": cache.max_len,
        "max_len_applies_to": "documents and queries", "pooling": "mean over non-padding tokens",
        "normalization": "L2", "similarity": "dot product of L2-normalized vectors (cosine)",
        "search": "exact brute force, numpy float32", "device": cache.device,
    }  # fmt: skip
    timing = {"eval_s": time.perf_counter() - t0,
              "embed_code_s": cache.doc_meta["embed_seconds"],
              "embed_query_s": cache.q_meta["embed_seconds"],
              "embed_from_cache": cache.doc_meta["from_cache"] or cache.q_meta["from_cache"]}
    return ranks, {"params": params, "timing": timing}


def evaluate_all(run: Run) -> tuple[dict, dict]:
    """Ranks per (pool, method) and the dense caches; writes one results JSON per run."""
    caches = {k: DenseCache(run, FROZEN[k]["model_key"], FROZEN[k]["max_len"]) for k in DENSE}
    ranks: dict[tuple[str, str], np.ndarray] = {}
    rows = []
    for pool in run.pools:
        pos = run.positions[pool]
        for m in METHODS:
            cfg = FROZEN[m]
            if cfg["method"] == "bm25":
                r, info = bm25_ranks(run, cfg, pos)
                model = revision = None
            else:
                r, info = dense_ranks(caches[m], pos)
                model, revision = MODELS[m].repo_id, MODELS[m].revision
            metrics = retrieval_metrics(r)
            name = f"{pool}_{m}"
            payload = {
                "name": f"{run.prefix}_{name}", "split": run.split, "pool_size": pool,
                "n_candidates": len(pos), "n_queries": len(pos), "method": cfg["method"],
                "method_key": m, "label": cfg["label"], "model": model,
                "model_revision": revision,
                "params": {**info["params"], "tie_rule":
                           "pessimistic (rank = 1 + #other candidates with score >= correct)"},
                "data": {"file": f"data/processed/{run.split}.parquet", "sha256": run.sha},
                "metrics": metrics, "timing": info["timing"], "environment": run.env,
                "per_query": {"ids": [run.ids[i] for i in pos], "ranks": r.tolist()},
            }  # fmt: skip
            path = run.write_json(name, payload)
            ranks[(pool, m)] = r
            rows.append({"method": m, "label": cfg["label"], "pool": pool, "n_queries": len(pos),
                         **metrics, "file": path.name})  # fmt: skip
            print(f"{pool:>4} {cfg['label']:<26} MRR@10 {metrics['MRR@10']:.4f}  "
                  f"R@10 {metrics['Recall@10']:.4f}")  # fmt: skip
    return {"ranks": ranks, "rows": rows}, caches


# --------------------------------------------------------------------------------------------
# Tables
# --------------------------------------------------------------------------------------------

TABLE_COLUMNS = ["method", "label", "pool", "n_queries", *METRICS, "file"]


def write_csv(path: Path, rows: Sequence[dict], columns: Sequence[str]) -> None:
    with path.open("x", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(columns))
        w.writeheader()
        w.writerows({c: r[c] for c in columns} for r in rows)


def markdown_table(rows: Sequence[dict], columns: Sequence[str]) -> str:
    def fmt(v: object) -> str:
        return f"{v:.4f}" if isinstance(v, float) else str(v)

    lines = ["| " + " | ".join(columns) + " |", "|" + "---|" * len(columns)]
    lines += ["| " + " | ".join(fmt(r[c]) for c in columns) + " |" for r in rows]
    return "\n".join(lines)


def comparison_rows(ranks: dict, pool: str = "full") -> list[dict]:
    out = []
    for a, b in COMPARISONS:
        c = compare({"name": a, "ranks": ranks[(pool, a)]}, {"name": b, "ranks": ranks[(pool, b)]})
        boot, mc = c["mrr10_diff_bootstrap"], c["recall10_mcnemar"]
        out.append({
            "a": a, "b": b, "pool": pool, "dMRR@10 (A-B)": boot["observed_diff"],
            "ci_low": boot["ci_low"], "ci_high": boot["ci_high"],
            "mcnemar_b (A hit, B miss)": mc["b"], "mcnemar_c (A miss, B hit)": mc["c"],
            "mcnemar_p": mc["p_value"], "detail": c,
        })  # fmt: skip
    return out


COMPARISON_COLUMNS = ["a", "b", "pool", "dMRR@10 (A-B)", "ci_low", "ci_high",
                      "mcnemar_b (A hit, B miss)", "mcnemar_c (A miss, B hit)", "mcnemar_p"]


def breakdown_rows(run: Run, ranks: dict, caches: dict) -> tuple[list[dict], list[dict], dict]:
    """Bucket and truncation tables on the largest pool, plus per-query features."""
    pool = run.largest
    pos = run.positions[pool]
    qw = query_words([run.queries[i] for i in pos])
    cl = code_lines([run.codes[i] for i in pos])
    buckets = []
    for feature, values in (("query_words", qw), ("code_lines", cl)):
        idx, labels = quantile_buckets(values)
        for j, lab in enumerate(labels):
            sel = idx == j
            for m in METHODS:
                r = ranks[(pool, m)][sel]
                buckets.append({"feature": feature, "bucket": j, "range": lab,
                                "n_queries": int(sel.sum()), "method": m,
                                "MRR@10": float(reciprocal_ranks(r, 10).mean()),
                                "Recall@10": float(hits_at_k(r, 10).mean())})  # fmt: skip
    trunc = []
    for d in DENSE:
        cache = caches[d]
        flag = cache.code_tokens[cache.rows(pos)] > cache.max_len
        for truncated in (False, True):
            sel = flag == truncated
            for m in (d, BEST_BM25):
                r = ranks[(pool, m)][sel]
                trunc.append({"truncation_by": d, "max_len": cache.max_len,
                              "truncated": truncated, "n_queries": int(sel.sum()),
                              "share_of_pool": float(sel.mean()), "method": m,
                              "MRR@10": float(reciprocal_ranks(r, 10).mean()) if len(r) else 0.0,
                              "Recall@10": float(hits_at_k(r, 10).mean()) if len(r) else 0.0})
    features = {"query_words": qw, "code_lines": cl}
    for d in DENSE:
        rows = caches[d].rows(pos)
        features[f"{d}_code_tokens"] = caches[d].code_tokens[rows]
        features[f"{d}_query_tokens"] = caches[d].query_tokens[rows]
    return buckets, trunc, features


BUCKET_COLUMNS = ["feature", "bucket", "range", "n_queries", "method", "MRR@10", "Recall@10"]
TRUNC_COLUMNS = ["truncation_by", "max_len", "truncated", "n_queries", "share_of_pool", "method",
                 "MRR@10", "Recall@10"]  # fmt: skip


# --------------------------------------------------------------------------------------------
# Figures
# --------------------------------------------------------------------------------------------


def _style(ax) -> None:
    ax.set_facecolor("white")
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelcolor=TEXT, labelsize=8)
    ax.yaxis.grid(True, color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)


def _bars(ax, groups: Sequence[str], series: Sequence[str], values: dict, labels: dict,
          fmt: str = "{:.2f}") -> None:  # fmt: skip
    """Grouped bars (series within groups) with a 2-pt gap and a value label on every bar."""
    n = len(series)
    width = 0.8 / n
    x = np.arange(len(groups))
    for k, s in enumerate(series):
        xs = x - 0.4 + width * (k + 0.5)
        ys = [values[(g, s)] for g in groups]
        bars = ax.bar(xs, ys, width * 0.92, color=COLORS[s], label=labels[s], edgecolor="white",
                      linewidth=0.8)  # fmt: skip
        for b, v in zip(bars, ys, strict=True):
            ax.annotate(fmt.format(v), (b.get_x() + b.get_width() / 2, v), xytext=(0, 2),
                        textcoords="offset points", ha="center", va="bottom", fontsize=6,
                        color=TEXT)  # fmt: skip
    ax.set_xticks(x, groups)


@dataclass(frozen=True)
class FigureContext:
    """What the figures need from a run: split, pool sizes, largest pool, output path builder."""

    split: str
    pool_sizes: dict[str, int]
    largest: str
    path: Callable[[str, str], Path]


def make_figures(ctx: FigureContext, table: list[dict], buckets: list[dict],
                 trunc: list[dict]) -> list[Path]:  # fmt: skip
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({"font.size": 8, "axes.titlesize": 9, "axes.labelsize": 8,
                         "legend.fontsize": 7, "axes.titlecolor": TEXT,
                         "axes.labelcolor": TEXT})  # fmt: skip
    labels = {m: FROZEN[m]["label"] for m in METHODS}
    paths = []
    pool = ctx.largest
    n_pool = ctx.pool_sizes[pool]

    # 1. Metrics by method (largest pool).
    fig, ax = plt.subplots(figsize=(7.0, 3.4))
    _style(ax)
    vals = {(met, r["method"]): r[met] for r in table if r["pool"] == pool for met in METRICS}
    _bars(ax, METRICS, METHODS, vals, labels)
    ax.set_ylim(0, 1)
    ax.set_ylabel("score")
    ax.set_title(f"Retrieval metrics by method ({ctx.split}, pool {pool}, n = {n_pool:,})")
    paths.append(_save(fig, ctx.path("fig_metrics_by_method", "png")))

    # 2. MRR@10 vs pool size.
    if len(ctx.pool_sizes) > 1:
        fig, ax = plt.subplots(figsize=(6.4, 3.6))
        _style(ax)
        sizes = ctx.pool_sizes
        order = sorted(sizes, key=sizes.get)
        ends = []
        for m in METHODS:
            ys = [next(r["MRR@10"] for r in table if r["pool"] == p and r["method"] == m)
                  for p in order]  # fmt: skip
            xs = [sizes[p] for p in order]
            ax.plot(xs, ys, color=COLORS[m], marker=MARKERS[m], markersize=5, linewidth=2,
                    label=labels[m])  # fmt: skip
            ends.append((ys[-1], xs[-1]))
        # End labels, nudged apart vertically so close values stay readable.
        placed: list[float] = []
        for y, x in sorted(ends, reverse=True):
            ty = min([y, *(p - 0.04 for p in placed)])
            placed.append(ty)
            ax.annotate(f"{y:.3f}", (x, y), xytext=(x * 1.12, ty), textcoords="data",
                        va="center", fontsize=6, color=TEXT)  # fmt: skip
        ax.set_xscale("log")
        ax.set_xticks([sizes[p] for p in order], [f"{sizes[p]:,}" for p in order])
        ax.minorticks_off()
        ax.set_xlim(min(sizes.values()) * 0.8, max(sizes.values()) * 1.8)
        ax.set_ylim(0, 1)
        ax.set_xlabel("candidate pool size (log scale)")
        ax.set_ylabel("MRR@10")
        ax.set_title(f"MRR@10 vs. pool size ({ctx.split}, nested pools)")
        paths.append(_save(fig, ctx.path("fig_mrr_vs_pool_size", "png")))

    # 3. MRR@10 by query-length and code-length bucket.
    fig, axes = plt.subplots(1, 2, figsize=(8.0, 3.4), sharey=True)
    titles = {"query_words": "Query length (words)", "code_lines": "Code length (non-empty lines)"}
    for ax, feature in zip(axes, ("query_words", "code_lines"), strict=True):
        _style(ax)
        rows = [r for r in buckets if r["feature"] == feature]
        groups = []
        for r in rows:
            g = f"{r['range']}\n(n={r['n_queries']:,})"
            if g not in groups:
                groups.append(g)
        vals = {(f"{r['range']}\n(n={r['n_queries']:,})", r["method"]): r["MRR@10"] for r in rows}
        _bars(ax, groups, METHODS, vals, labels)
        ax.set_title(titles[feature])
        ax.set_ylim(0, 1)
    axes[0].set_ylabel("MRR@10")
    fig.suptitle(f"MRR@10 by quartile bucket ({ctx.split}, pool {pool})", fontsize=9, color=TEXT)
    paths.append(_save(fig, ctx.path("fig_mrr_by_length_bucket", "png")))

    # 4. Truncation share vs. success.
    fig, axes = plt.subplots(1, 2, figsize=(8.0, 3.4), sharey=True)
    for ax, d in zip(axes, DENSE, strict=True):
        _style(ax)
        rows = [r for r in trunc if r["truncation_by"] == d]
        groups, vals = [], {}
        for truncated in (False, True):
            sub = [r for r in rows if r["truncated"] == truncated]
            g = (f"{'truncated' if truncated else 'not truncated'}\n"
                 f"({sub[0]['share_of_pool']:.0%} of pool)")  # fmt: skip
            groups.append(g)
            for r in sub:
                vals[(g, r["method"])] = r["Recall@10"]
        _bars(ax, groups, (d, BEST_BM25), vals, labels)
        ax.set_title(f"Documents > {FROZEN[d]['max_len']} {labels[d].split(' ')[0]} tokens")
        ax.set_ylim(0, 1)
    axes[0].set_ylabel("Recall@10")
    fig.suptitle(f"Truncated documents vs. success ({ctx.split}, pool {pool}; BM25 never "
                 "truncates and is shown as a control)", fontsize=9, color=TEXT)  # fmt: skip
    paths.append(_save(fig, ctx.path("fig_truncation_vs_success", "png")))
    return paths


def _save(fig, path: Path) -> Path:
    """One legend below the plot area (series of all panels, method order), then save."""
    import matplotlib.pyplot as plt

    found: dict[str, object] = {}
    for ax in fig.axes:
        for h, lab in zip(*ax.get_legend_handles_labels(), strict=True):
            found.setdefault(lab, h)
    order = [FROZEN[m]["label"] for m in METHODS if FROZEN[m]["label"] in found]
    ncols = len(order) if fig.get_figwidth() >= 7 else 2
    fig.legend([found[lab] for lab in order], order, loc="lower center", ncols=ncols,
               frameon=False, bbox_to_anchor=(0.5, 0.0))  # fmt: skip
    rows = -(-len(order) // ncols)
    fig.tight_layout(rect=(0, 0.04 + 0.045 * rows, 1, 1))
    fig.savefig(path, dpi=DPI, facecolor="white")
    plt.close(fig)
    return path


# --------------------------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------------------------


def run_final(final_test_run: bool = False, quick: bool = False) -> dict:
    """Run the whole phase; returns the summary dict. Exactly one of the two modes."""
    if quick == final_test_run:
        raise SystemExit("choose exactly one of --final-test-run (test) or --quick (valid 1k)")
    if quick:
        run = Run("valid", ["1k"], QUICK_DIR, final=False)
    else:
        run = Run("test", [p for p in POOL_ORDER if p in POOL_SIZES], RESULTS_DIR, final=True)
    print(f"{run.split}: pools {', '.join(f'{p}={len(run.positions[p]):,}' for p in run.pools)}"
          f" | prefix {run.ts}_{run.prefix}")  # fmt: skip
    evals, caches = evaluate_all(run)
    table = sorted(evals["rows"],
                   key=lambda r: (POOL_ORDER.index(r["pool"]), METHODS.index(r["method"])))
    comparisons = comparison_rows(evals["ranks"], run.largest)
    buckets, trunc, features = breakdown_rows(run, evals["ranks"], caches)

    write_csv(run.path("table", "csv"), table, TABLE_COLUMNS)
    write_csv(run.path("comparisons", "csv"), comparisons, COMPARISON_COLUMNS)
    write_csv(run.path("buckets", "csv"), buckets, BUCKET_COLUMNS)
    write_csv(run.path("truncation", "csv"), trunc, TRUNC_COLUMNS)
    pos = run.positions[run.largest]
    rank_cols = {f"rank_{m}": evals["ranks"][(run.largest, m)] for m in METHODS}
    per_query = pd.DataFrame({"id": [run.ids[i] for i in pos], **features, **rank_cols})
    per_query.to_csv(run.path("per_query", "csv"), index=False, mode="x")
    fig_ctx = FigureContext(run.split, {p: len(run.positions[p]) for p in run.pools},
                            run.largest, run.path)  # fmt: skip
    figures = make_figures(fig_ctx, table, buckets, trunc)

    summary = {
        "name": f"{run.prefix}_summary", "split": run.split, "pools": run.pools,
        "pool_sizes": {p: len(run.positions[p]) for p in run.pools},
        "data": {"file": f"data/processed/{run.split}.parquet", "sha256": run.sha},
        "frozen_configuration": FROZEN,
        "models": {k: {"repo_id": MODELS[k].repo_id, "revision": MODELS[k].revision}
                   for k in DENSE},
        "comparison_orientation": "A - B (dense - BM25, UniXcoder - MiniLM)",
        "table": table,
        "comparisons": [{k: v for k, v in c.items() if k != "detail"} | {"detail": c["detail"]}
                        for c in comparisons],
        "bucket_rule": f"{N_BUCKETS} quantile buckets of the {run.largest} pool (integer edges, "
                       "duplicates merged); query length = whitespace words, code length = "
                       "non-empty lines of the docstring-stripped code",
        "truncation_rule": "document token length incl. special tokens > max_len (128)",
        "files": {"table": run.path("table", "csv").name,
                  "comparisons": run.path("comparisons", "csv").name,
                  "buckets": run.path("buckets", "csv").name,
                  "truncation": run.path("truncation", "csv").name,
                  "per_query": run.path("per_query", "csv").name,
                  "figures": [p.name for p in figures]},
        "environment": run.env,
    }  # fmt: skip
    path = run.write_json("summary", summary)

    if run.final:
        _write_canonical(table, comparisons, run)
    for c in comparisons:
        print(f"{c['a']} - {c['b']}: dMRR@10 {c['dMRR@10 (A-B)']:+.4f} "
              f"[{c['ci_low']:+.4f}, {c['ci_high']:+.4f}]  McNemar p={c['mcnemar_p']:.3g}")
    print(f"wrote {path.relative_to(RESULTS_DIR.parent)} and {len(figures)} figures")
    return summary


def _write_canonical(table: list[dict], comparisons: list[dict], run: Run) -> None:
    """results/final_table.csv and .md; an existing copy (e.g. a reproduction) is kept."""
    csv_path, md_path = RESULTS_DIR / "final_table.csv", RESULTS_DIR / "final_table.md"
    if csv_path.exists() or md_path.exists():
        print("results/final_table.{csv,md} already exist; kept (timestamped copies written)")
        return
    write_csv(csv_path, table, TABLE_COLUMNS)
    md = [
        f"# Final results ({run.split} split, FINAL TEST RUN)",
        "",
        f"Generated by `src/final_experiments.py` (`{run.ts}_{run.prefix}_*`). Frozen "
        "configuration from the CLAUDE.md Decisions log; data "
        f"`data/processed/{run.split}.parquet` (SHA-256 `{run.sha[:12]}…`).",
        "",
        "## Metrics by pool and method",
        "",
        markdown_table(table, TABLE_COLUMNS),
        "",
        f"## Paired comparisons ({run.largest} pool; A - B)",
        "",
        "Bootstrap: 95% percentile CI of mean RR@10 difference, 1,000 resamples, seed 42. "
        "McNemar: exact, two-sided, on Recall@10 hits (b = A hit / B miss, c = A miss / B hit).",
        "",
        markdown_table(comparisons, COMPARISON_COLUMNS),
        "",
    ]
    md_path.write_text("\n".join(md), encoding="utf-8")


def redraw_figures(summary_file: str, results_dir: Path = RESULTS_DIR) -> list[Path]:
    """Redraw the figures of an earlier run from its CSV tables (no evaluation is repeated).

    The figures keep the run's file names (they are replaced); every number comes from the
    run's table, bucket and truncation CSVs.
    """
    summary = json.loads((results_dir / summary_file).read_text(encoding="utf-8"))
    stem = summary_file.removesuffix("_summary.json")
    files = summary["files"]
    table = pd.read_csv(results_dir / files["table"]).to_dict("records")
    buckets = pd.read_csv(results_dir / files["buckets"], dtype={"range": str}).to_dict("records")
    trunc = pd.read_csv(results_dir / files["truncation"]).to_dict("records")
    for r in trunc:
        r["truncated"] = bool(r["truncated"])
    sizes = {p: int(n) for p, n in summary["pool_sizes"].items()}
    ctx = FigureContext(summary["split"], sizes, max(sizes, key=sizes.get),
                        lambda name, ext: results_dir / f"{stem}_{name}.{ext}")  # fmt: skip
    return make_figures(ctx, table, buckets, trunc)


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--final-test-run", action="store_true", help="test split, all pools")
    parser.add_argument("--quick", action="store_true", help="valid 1k pool smoke test")
    parser.add_argument("--redraw", metavar="SUMMARY_JSON",
                        help="only redraw the figures of an earlier run from its CSVs")  # fmt: skip
    args = parser.parse_args(argv)
    if args.redraw:
        paths = redraw_figures(args.redraw)
        print(f"redrew {len(paths)} figures")
        return
    run_final(final_test_run=args.final_test_run, quick=args.quick)


if __name__ == "__main__":
    main()
