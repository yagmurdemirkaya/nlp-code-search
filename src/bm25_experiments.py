"""Phase 4: BM25 tokenization ablation and k1/b grid (valid split only).

Run: ``.venv/bin/python -m src.bm25_experiments`` (default ``--split valid``). The test split is
refused unless ``--final-test-run`` is given (CLAUDE.md §2: test metrics only in the final phase).

Steps:

1. Variants a, b, c with the textbook setting (robertson IDF, k1 = 1.2, b = 0.75), full pool.
2. Grid k1 x b for the variant with the best MRR@10 in step 1 (the textbook point is reused from
   step 1, not run twice). Selection rule, fixed before running: highest MRR@10 on valid.
3. Supplementary, not used for selection: lucene and atire IDF at the selected k1/b.
4. Paired comparisons (bootstrap CI on RR@10, exact McNemar on Recall@10 hits).
5. Cross-check against ``bm25s`` on a seeded sample of documents and queries.
6. Timing: index build (tokenization and weight matrix separately) and per-query search time.

Follow-up stage ``--stage b-extension --previous-summary <file>`` (team decision 2026-11-06):
runs b = 1.0 for every k1 of the grid (tokenization c, robertson) and selects the best of the
original grid (read from the earlier summary file) plus the new points, by the same rule.

Every run writes ``results/<ts>_bm25_<split>_...json`` with per-query ranks; a summary JSON and a
CSV table collect the comparison. Report numbers come only from these files.
"""

from __future__ import annotations

import argparse
import csv
import json
import platform
import time
from collections.abc import Sequence
from dataclasses import asdict

import numpy as np
import pandas as pd
import scipy
import scipy.sparse as sp

from src.bm25_search import BM25Index, BM25Scorer, build_term_matrix, compute_idf
from src.download_data import verify_file
from src.evaluate import (
    RESULTS_DIR,
    hits_at_k,
    mcnemar_exact,
    paired_bootstrap_ci,
    reciprocal_ranks,
    retrieval_metrics,
    timestamp,
    write_result,
)
from src.prepare_data import SEED, load_pools, load_processed, processed_path
from src.tokenize_code import get_tokenizer

VARIANTS = ("a", "b", "c")
TEXTBOOK = {"k1": 1.2, "b": 0.75, "idf_variant": "robertson"}
K1_GRID = (0.9, 1.2, 1.5, 2.0)
B_GRID = (0.5, 0.75, 0.9)
B_EXTENSION = (1.0,)
SUPPLEMENTARY_IDF = ("lucene", "atire")
CHUNK_SIZE = 1000
TIMING_QUERIES = 1000
CROSSCHECK_DOCS = 2000
CROSSCHECK_QUERIES = 200
PRIMARY = "MRR@10"


# --------------------------------------------------------------------------------------------
# Data
# --------------------------------------------------------------------------------------------


def load_split(split: str, final_test_run: bool = False) -> tuple[pd.DataFrame, str]:
    """Checksum-verified processed split (full pool) and its SHA-256."""
    if split == "test" and not final_test_run:
        raise SystemExit("test split is only allowed in the FINAL TEST RUN (--final-test-run)")
    df = load_processed(split)
    full = load_pools(split)["full"]
    if sorted(full) != sorted(df["id"]):
        raise ValueError("full pool does not match the processed split")
    return df.reset_index(drop=True), verify_file(processed_path(split))


# --------------------------------------------------------------------------------------------
# Runs
# --------------------------------------------------------------------------------------------


def corpus_stats(index: BM25Index, queries: Sequence[str]) -> dict[str, float | int]:
    """Vocabulary and length statistics that help interpret a run."""
    s = index.scorer
    qm = index.query_matrix(queries)
    q_terms = np.diff(qm.indptr)
    return {
        "vocab_size": s.n_terms,
        "avg_doc_len": s.avgdl,
        "median_doc_len": float(np.median(s.doc_len)),
        "n_negative_idf_terms": int((s.idf < 0).sum()),
        "avg_query_terms_in_vocab": float(q_terms.mean()),
        "n_queries_no_term_in_vocab": int((q_terms == 0).sum()),
    }


def run_config(
    index: BM25Index,
    df: pd.DataFrame,
    split: str,
    data_sha256: str,
    name: str,
    ts: str,
    extra: dict | None = None,
) -> dict:
    """Evaluate one BM25 configuration on the full pool and write its results file."""
    queries = df["query"].tolist()
    t0 = time.perf_counter()
    ranks = index.ranks_of_correct(queries, np.arange(len(df)), chunk_size=CHUNK_SIZE)
    eval_s = time.perf_counter() - t0
    metrics = retrieval_metrics(ranks)
    payload = {
        "name": name,
        "split": split,
        "pool_size": "full",
        "n_candidates": index.n_docs,
        "n_queries": len(queries),
        "method": "bm25",
        "model": None,
        "model_revision": None,
        "params": {
            **index.params(),
            "count_query_duplicates": False,
            "oov_query_terms": "dropped",
            "tie_rule": "pessimistic (rank = 1 + #other candidates with score >= correct)",
            "chunk_size": CHUNK_SIZE,
        },
        "data": {"file": f"data/processed/{split}.parquet", "sha256": data_sha256},
        "metrics": metrics,
        "timing": {"batch_eval_s": eval_s, "batch_eval_ms_per_query": 1e3 * eval_s / len(df)},
        **(extra or {}),
        "per_query": {"ids": df["id"].tolist(), "ranks": ranks.tolist()},
    }
    path = write_result(name, payload, ts=ts)
    return {
        "name": name,
        "file": path.name,
        **index.params(),
        **metrics,
        "ranks": ranks,
    }


def time_single_queries(index: BM25Index, queries: Sequence[str], k: int = 10) -> dict:
    """Wall-clock time of ``index.search(q, k)`` one query at a time (tokenize + score + top-k)."""
    times = np.empty(len(queries))
    for i, q in enumerate(queries):
        t0 = time.perf_counter()
        index.search(q, k)
        times[i] = time.perf_counter() - t0
    ms = 1e3 * times
    return {
        "n_queries": len(queries),
        "k": k,
        "mean_ms": float(ms.mean()),
        "median_ms": float(np.median(ms)),
        "p95_ms": float(np.percentile(ms, 95)),
    }


def compare(a: dict, b: dict) -> dict:
    """Paired comparison of run a vs run b: bootstrap on RR@10, exact McNemar on R@10 hits."""
    boot = paired_bootstrap_ci(
        reciprocal_ranks(a["ranks"], 10), reciprocal_ranks(b["ranks"], 10), seed=SEED
    )
    mc = mcnemar_exact(hits_at_k(a["ranks"], 10), hits_at_k(b["ranks"], 10))
    return {
        "a": a["name"],
        "b": b["name"],
        "mrr10_diff_bootstrap": asdict(boot),
        "recall10_mcnemar": asdict(mc),
    }


# --------------------------------------------------------------------------------------------
# Cross-check against bm25s
# --------------------------------------------------------------------------------------------


def _clipped_reference(scorer: BM25Scorer, q: np.ndarray) -> np.ndarray:
    """Our robertson scores with negative IDF clipped to 0 (what bm25s does by default)."""
    tf = scorer.tf
    norm = scorer.k1 * (1.0 - scorer.b + scorer.b * scorer.doc_len / scorer.avgdl)
    rows = np.repeat(np.arange(tf.shape[0]), np.diff(tf.indptr))
    f = tf.data
    data = np.maximum(scorer.idf, 0)[tf.indices] * f * (scorer.k1 + 1) / (f + norm[rows])
    w = sp.csr_matrix((data, tf.indices, tf.indptr), shape=tf.shape)
    return np.asarray(w @ q).ravel()


def crosscheck_bm25s(
    doc_texts: Sequence[str],
    query_texts: Sequence[str],
    tokenizer: str,
    k1: float = 1.2,
    b: float = 0.75,
) -> dict:
    """Compare our scores with bm25s 0.3.16 on the same token lists, per IDF variant.

    Queries are passed to bm25s as distinct in-vocabulary tokens, because bm25s adds a repeated
    query token once per occurrence while our default counts each distinct term once.
    Expected relation: atire equal; lucene = ours / (k1 + 1); robertson = ours / (k1 + 1) with
    negative IDF clipped to 0 (bm25s ``allow_negative=False``).
    """
    import bm25s

    tok = get_tokenizer(tokenizer)
    doc_tokens = [tok(t) for t in doc_texts]
    vocab, tf = build_term_matrix(doc_tokens)
    q_tokens = [tok(t) for t in query_texts]
    q_distinct = [list(dict.fromkeys(t for t in q if t in vocab)) for q in q_tokens]
    n_dup = sum(len(q) != len(set(q)) for q in q_tokens)
    idf = compute_idf(np.diff(tf.tocsc().indptr), tf.shape[0], "robertson")
    out: dict = {
        "tokenizer": tokenizer,
        "k1": k1,
        "b": b,
        "n_docs": len(doc_texts),
        "n_queries": len(query_texts),
        "n_queries_with_repeated_tokens": n_dup,
        "n_negative_robertson_idf_terms": int((idf < 0).sum()),
        "variants": {},
    }
    for variant in ("robertson", "lucene", "atire"):
        scorer = BM25Scorer(tf, k1=k1, b=b, idf_variant=variant)
        retriever = bm25s.BM25(method=variant, k1=k1, b=b)
        retriever.index(doc_tokens, show_progress=False)
        scale = 1.0 if variant == "atire" else 1.0 / (k1 + 1.0)
        max_abs_raw = max_abs_expected = 0.0
        n_queries_differ_raw = n_top10_same = 0
        for qt in q_distinct:
            q = np.zeros(scorer.n_terms)
            q[[vocab[t] for t in qt]] = 1.0
            ours = np.asarray(scorer.weights @ q).ravel()
            expected = (_clipped_reference(scorer, q) if variant == "robertson" else ours) * scale
            theirs = (
                np.asarray(retriever.get_scores(qt), dtype=float) if qt else np.zeros_like(ours)
            )
            diff_raw = np.abs(theirs - ours * scale)
            max_abs_raw = max(max_abs_raw, float(diff_raw.max()))
            n_queries_differ_raw += bool((diff_raw > 1e-4).any())
            max_abs_expected = max(max_abs_expected, float(np.abs(theirs - expected).max()))
            top_ours = np.argsort(-ours, kind="stable")[:10]
            top_theirs = np.argsort(-theirs, kind="stable")[:10]
            n_top10_same += bool(np.array_equal(top_ours, top_theirs))
        out["variants"][variant] = {
            "scale_applied_to_ours": scale,
            "max_abs_diff_vs_scaled_ours": max_abs_raw,
            "n_queries_differing_vs_scaled_ours": n_queries_differ_raw,
            "max_abs_diff_vs_expected": max_abs_expected,
            "n_queries_identical_top10_order": n_top10_same,
        }
    return out


# --------------------------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------------------------

TABLE_COLUMNS = ["name", "tokenizer", "idf_variant", "k1", "b", "MRR@10", "Recall@1",
                 "Recall@5", "Recall@10"]  # fmt: skip


def _fmt_row(r: dict) -> str:
    return (
        f"{r['name']:<34} {r['tokenizer']:>3} {r['idf_variant']:>9} {r['k1']:>4} {r['b']:>5}"
        f" {r['MRR@10']:.4f} {r['Recall@1']:.4f} {r['Recall@5']:.4f} {r['Recall@10']:.4f}"
    )


def run_b_extension(split: str, previous_summary: str, final_test_run: bool = False) -> None:
    """Extend the grid with b in :data:`B_EXTENSION` and re-select over the combined grid."""
    prev_path = RESULTS_DIR / previous_summary
    prev = json.loads(prev_path.read_text(encoding="utf-8"))
    if prev["split"] != split:
        raise ValueError("previous summary is for another split")
    df, sha = load_split(split, final_test_run)
    if prev["data"]["sha256"] != sha:
        raise ValueError("processed data changed since the previous summary")
    ts = timestamp()
    variant = prev["selected"]["tokenizer"]
    index = BM25Index.from_texts(df["code"].tolist(), tokenizer=variant, **TEXTBOOK)

    def load_run(file: str) -> dict:
        r = json.loads((RESULTS_DIR / file).read_text(encoding="utf-8"))
        if r["per_query"]["ids"] != df["id"].tolist():
            raise ValueError(f"{file}: query order differs")
        return {"name": r["name"], "file": file, **{k: r["params"][k] for k in
                ("tokenizer", "idf_variant", "k1", "b")}, **r["metrics"],
                "ranks": np.asarray(r["per_query"]["ranks"])}  # fmt: skip

    old_grid = [
        load_run(row["file"])
        for row in prev["table"]
        if row["tokenizer"] == variant and row["idf_variant"] == "robertson"
    ]
    new_rows = []
    for k1 in K1_GRID:
        for b in B_EXTENSION:
            name = f"bm25_{split}_full_grid_tok-{variant}_robertson_k1-{k1}_b-{b}"
            run = run_config(
                index.with_params(k1, b, "robertson"), df, split, sha, name, ts,
                {"stage": "k1_b_grid_extension", "previous_summary": previous_summary},
            )  # fmt: skip
            new_rows.append(run)
            print(_fmt_row(run))
    old_best = next(r for r in old_grid if r["file"] == prev["selected"]["file"])
    best = max([*old_grid, *new_rows], key=lambda r: r[PRIMARY])
    print(f"selected: tok-{variant} k1={best['k1']} b={best['b']} ({PRIMARY} {best[PRIMARY]:.4f})")
    comparisons = [compare(r, old_best) for r in new_rows]
    summary = {
        "name": f"bm25_{split}_b_extension_summary",
        "split": split,
        "pool_size": "full",
        "n_queries": len(df),
        "data": {"file": f"data/processed/{split}.parquet", "sha256": sha},
        "previous_summary": previous_summary,
        "selection_rule": f"highest {PRIMARY} on {split} over original grid + extension",
        "b_extension": list(B_EXTENSION),
        "previous_selected": prev["selected"],
        "selected": {k: best[k] for k in ("tokenizer", "idf_variant", "k1", "b", "file")},
        "selection_changed": best["file"] != old_best["file"],
        "table": [{k: r[k] for k in [*TABLE_COLUMNS, "file"]} for r in [*old_grid, *new_rows]],
        "comparisons_vs_previous_selected": comparisons,
    }
    path = write_result(f"bm25_{split}_b_extension_summary", summary, ts=ts)
    print(f"wrote {path.name}")


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--split", default="valid", choices=["valid", "test"])
    parser.add_argument("--final-test-run", action="store_true")
    parser.add_argument("--stage", default="phase4", choices=["phase4", "b-extension"])
    parser.add_argument("--previous-summary", help="results file name (b-extension stage)")
    args = parser.parse_args(argv)
    split = args.split
    if args.stage == "b-extension":
        if not args.previous_summary:
            parser.error("--previous-summary is required for --stage b-extension")
        run_b_extension(split, args.previous_summary, args.final_test_run)
        return

    df, sha = load_split(split, args.final_test_run)
    ts = timestamp()
    queries, codes = df["query"].tolist(), df["code"].tolist()
    rng = np.random.default_rng(SEED)
    timing_q = [queries[i] for i in rng.permutation(len(df))[:TIMING_QUERIES]]
    print(f"{split}: {len(df):,} functions (full pool) | results prefix {ts}")

    # 1. Tokenization ablation with the textbook setting.
    indexes: dict[str, BM25Index] = {}
    runs: dict[str, dict] = {}
    build: dict[str, dict] = {}
    for v in VARIANTS:
        tok = get_tokenizer(v)
        t0 = time.perf_counter()
        doc_tokens = [tok(c) for c in codes]
        t1 = time.perf_counter()
        vocab, tf = build_term_matrix(doc_tokens)
        index = BM25Index(v, vocab, BM25Scorer(tf, **TEXTBOOK))
        t2 = time.perf_counter()
        del doc_tokens
        build[v] = {
            "tokenize_s": t1 - t0,
            "matrix_and_weights_s": t2 - t1,
            "total_s": t2 - t0,
            "search_single_query": time_single_queries(index, timing_q),
        }
        stats = corpus_stats(index, queries)
        name = f"bm25_{split}_full_tok-{v}_robertson_k1-1.2_b-0.75"
        extra = {"stage": "tokenization_ablation", "corpus_stats": stats,
                 "timing_index_build": build[v]}  # fmt: skip
        runs[name] = run_config(index, df, split, sha, name, ts, extra)
        indexes[v] = index
        print(_fmt_row(runs[name]))

    ablation = [runs[f"bm25_{split}_full_tok-{v}_robertson_k1-1.2_b-0.75"] for v in VARIANTS]
    best_variant = max(ablation, key=lambda r: r[PRIMARY])["tokenizer"]
    print(f"best variant (textbook k1/b, {PRIMARY}): {best_variant}")

    # 2. k1 x b grid for the best variant (robertson IDF).
    grid: list[dict] = []
    for k1 in K1_GRID:
        for b in B_GRID:
            if (k1, b) == (TEXTBOOK["k1"], TEXTBOOK["b"]):
                grid.append(runs[f"bm25_{split}_full_tok-{best_variant}_robertson_k1-1.2_b-0.75"])
                continue
            name = f"bm25_{split}_full_grid_tok-{best_variant}_robertson_k1-{k1}_b-{b}"
            index = indexes[best_variant].with_params(k1, b, "robertson")
            runs[name] = run_config(index, df, split, sha, name, ts, {"stage": "k1_b_grid"})
            grid.append(runs[name])
            print(_fmt_row(runs[name]))
    best = max(grid, key=lambda r: r[PRIMARY])
    print(f"selected: tok-{best_variant} k1={best['k1']} b={best['b']}", end=" ")
    print(f"({PRIMARY} {best[PRIMARY]:.4f})")

    # 3. Supplementary IDF variants at the selected point (not used for selection).
    supplementary = []
    for idf in SUPPLEMENTARY_IDF:
        name = f"bm25_{split}_full_idf_tok-{best_variant}_{idf}_k1-{best['k1']}_b-{best['b']}"
        index = indexes[best_variant].with_params(best["k1"], best["b"], idf)
        runs[name] = run_config(
            index, df, split, sha, name, ts, {"stage": "supplementary_idf_not_for_selection"}
        )
        supplementary.append(runs[name])
        print(_fmt_row(runs[name]))

    # 4. Paired comparisons.
    by_v = {r["tokenizer"]: r for r in ablation}
    textbook_best = by_v[best_variant]
    comparisons = [compare(by_v["b"], by_v["a"]), compare(by_v["c"], by_v["b"]),
                   compare(by_v["c"], by_v["a"])]  # fmt: skip
    if best is not textbook_best:
        comparisons.append(compare(best, textbook_best))
    comparisons += [compare(r, best) for r in supplementary]

    # 5. Cross-check with bm25s on a seeded sample.
    rng = np.random.default_rng(SEED)
    sample = np.sort(rng.choice(len(df), size=CROSSCHECK_DOCS, replace=False))
    q_sample = sample[rng.choice(CROSSCHECK_DOCS, size=CROSSCHECK_QUERIES, replace=False)]
    crosscheck = [
        crosscheck_bm25s([codes[i] for i in sample], [queries[i] for i in q_sample], v)
        for v in VARIANTS
    ]

    # Summary + CSV table.
    all_rows = list(runs.values())
    summary = {
        "name": "bm25_phase4_summary",
        "split": split,
        "pool_size": "full",
        "n_queries": len(df),
        "data": {"file": f"data/processed/{split}.parquet", "sha256": sha},
        "selection_rule": f"highest {PRIMARY} on {split}",
        "best_tokenizer_at_textbook_params": best_variant,
        "selected": {k: best[k] for k in ("tokenizer", "idf_variant", "k1", "b", "file")},
        "table": [{k: r[k] for k in [*TABLE_COLUMNS, "file"]} for r in all_rows],
        "comparisons": comparisons,
        "timing_index_build": build,
        "crosscheck_bm25s": crosscheck,
        "environment": {
            "machine": platform.machine(),
            "python": platform.python_version(),
            "numpy": np.__version__,
            "scipy": scipy.__version__,
        },
    }
    path = write_result(f"bm25_{split}_phase4_summary", summary, ts=ts)
    csv_path = RESULTS_DIR / f"{ts}_bm25_{split}_phase4_table.csv"
    with csv_path.open("x", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=[*TABLE_COLUMNS, "file"], extrasaction="ignore")
        w.writeheader()
        w.writerows(all_rows)
    print(f"wrote {path.name}, {csv_path.name}")


if __name__ == "__main__":
    main()
