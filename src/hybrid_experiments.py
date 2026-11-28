"""Phase 7 (1): hybrid retrieval by RRF of the best BM25 and the best dense model.

Inputs (frozen, CLAUDE.md Decisions log): BM25 (c, robertson, k1 = 1.5, b = 1.0) and MiniLM
(len 128; "best dense model" = highest valid MRR@10). Nothing about the inputs is tuned.

Rules fixed before running (Decisions log 2026-11-28): each input list is cut at depth
:data:`DEPTH` = 100 by pessimistic rank; a document missing from a list contributes 0 from it;
fused ties are pessimistic (see :mod:`src.hybrid`). The RRF constant c is chosen from
:data:`C_GRID` on VALID (full pool, highest MRR@10) and then frozen in :data:`CHOSEN_C`.

Run:
    .venv/bin/python -m src.hybrid_experiments                  # valid: c selection
    .venv/bin/python -m src.hybrid_experiments --final-test-run # test, once, c = CHOSEN_C

The test split is refused without ``--final-test-run`` and while :data:`CHOSEN_C` is unset.
"""

from __future__ import annotations

import argparse
import json
import time
from collections.abc import Sequence
from pathlib import Path

import numpy as np

from src.bm25_experiments import compare, load_split
from src.bm25_search import BM25Index
from src.dense_experiments import BATCH_SIZE, environment
from src.dense_search import CHUNK_SIZE, MODELS, check_normalized, embed_cached, load_encoder
from src.evaluate import RESULTS_DIR, ranks_of_correct_batch, retrieval_metrics, write_result
from src.evaluate import timestamp as make_timestamp
from src.final_experiments import FROZEN
from src.hybrid import depth_lists, fuse_query, fused_rank_of

INPUTS = ("bm25_c", "minilm")
DEPTH = 100
C_GRID = (2, 10, 60)
CHOSEN_C: int | None = 2  # chosen on valid: results/20261128_223152_hybrid_valid_summary.json
PRIMARY = "MRR@10"
TIE_RULE = "pessimistic (rank = 1 + #other candidates with score >= correct)"
# Per-query ranks of the same frozen configurations from earlier phases (agreement check only).
REFERENCE_FILES = {
    "valid": {"bm25_c": "20261106_001725_bm25_valid_full_grid_tok-c_robertson_k1-1.5_b-1.0.json",
              "minilm": "20261106_124240_dense_valid_full_minilm_len-128.json"},
    "test": {"bm25_c": "20261117_160327_final_test_full_bm25_c.json",
             "minilm": "20261117_160327_final_test_full_minilm.json"},
}  # fmt: skip


# --------------------------------------------------------------------------------------------
# Input lists
# --------------------------------------------------------------------------------------------


def bm25_index(codes: Sequence[str]) -> BM25Index:
    cfg = FROZEN["bm25_c"]
    return BM25Index.from_texts(codes, tokenizer=cfg["tokenizer"], k1=cfg["k1"], b=cfg["b"],
                                idf_variant=cfg["idf_variant"])  # fmt: skip


def dense_embeddings(key: str, split_label: str, ids: Sequence[str], codes: Sequence[str],
                     queries: Sequence[str], data_sha: str) -> tuple[np.ndarray, np.ndarray, dict]:
    """Cached (or freshly computed) document and query embeddings of a frozen dense model."""
    cfg = FROZEN[key]
    enc = load_encoder(cfg["model_key"], cfg["max_len"])
    bs = BATCH_SIZE[cfg["model_key"]]
    docs, dmeta = embed_cached(enc, codes, ids, split_label, "code", data_sha, bs, print)
    qs, qmeta = embed_cached(enc, queries, ids, split_label, "query", data_sha, bs, print)
    check_normalized(docs)
    check_normalized(qs)
    return docs, qs, {"device": enc.device, "from_cache": dmeta["from_cache"] and
                      qmeta["from_cache"]}  # fmt: skip


def input_lists(score_chunk_fn, n_queries: int, correct: np.ndarray, depth: int = DEPTH
                ) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Depth-cut lists (cand, rank) for all queries plus the exact full-pool correct ranks."""
    cands, ranks, full = [], [], np.empty(n_queries, dtype=np.int64)
    for s in range(0, n_queries, CHUNK_SIZE):
        e = min(s + CHUNK_SIZE, n_queries)
        scores = score_chunk_fn(s, e)
        full[s:e] = ranks_of_correct_batch(scores, correct[s:e])
        c, r = depth_lists(scores, depth)
        cands.append(c)
        ranks.append(r)
    return np.concatenate(cands), np.concatenate(ranks), full


def list_rank_of_correct(cand: np.ndarray, rank: np.ndarray, correct: np.ndarray,
                         depth: int = DEPTH) -> np.ndarray:
    """Rank of the correct doc inside each depth-cut list (0 = not in the list)."""
    hit = (cand == correct[:, None]) & (rank <= depth)
    return np.where(hit.any(axis=1), (rank * hit).sum(axis=1), 0)


def hybrid_ranks(lists: dict, correct: np.ndarray, n_docs: int, c: float,
                 depth: int = DEPTH) -> np.ndarray:
    """Pessimistic fused rank of each query's correct document."""
    out = np.empty(correct.shape[0], dtype=np.int64)
    for q in range(correct.shape[0]):
        docs, fused = fuse_query([(lists[m][0][q], lists[m][1][q]) for m in INPUTS], c, depth)
        out[q] = fused_rank_of(docs, fused, int(correct[q]), n_docs)
    return out


def agreement(ranks: np.ndarray, split: str, key: str, ids: Sequence[str]) -> dict:
    """Compare recomputed full-pool ranks with the earlier phase's results file."""
    path = RESULTS_DIR / REFERENCE_FILES[split][key]
    ref = json.loads(path.read_text(encoding="utf-8"))["per_query"]
    if ref["ids"] != list(ids):
        raise ValueError(f"{path.name}: query ids differ from this run")
    ref_ranks = np.asarray(ref["ranks"])
    m_now, m_ref = retrieval_metrics(ranks), retrieval_metrics(ref_ranks)
    return {"file": path.name, "n_identical_ranks": int((ref_ranks == ranks).sum()),
            "n_queries": len(ranks), "MRR@10_now": m_now["MRR@10"],
            "MRR@10_reference": m_ref["MRR@10"]}  # fmt: skip


# --------------------------------------------------------------------------------------------
# Run
# --------------------------------------------------------------------------------------------


def build_lists(split: str, final: bool) -> dict:
    df, sha = load_split(split, final_test_run=final)
    ids, codes, queries = df["id"].tolist(), df["code"].tolist(), df["query"].tolist()
    n = len(ids)
    correct = np.arange(n)
    t0 = time.perf_counter()
    index = bm25_index(codes)
    bm = input_lists(lambda s, e: index.score_matrix(index.query_matrix(queries[s:e])), n, correct)
    t1 = time.perf_counter()
    docs, qs, dinfo = dense_embeddings("minilm", split, ids, codes, queries, sha)
    t2 = time.perf_counter()
    dn = input_lists(lambda s, e: qs[s:e] @ docs.T, n, correct)
    t3 = time.perf_counter()
    lists = {"bm25_c": bm[:2], "minilm": dn[:2]}
    full = {"bm25_c": bm[2], "minilm": dn[2]}
    for m in INPUTS:  # the cut lists must agree with the exact ranks wherever rank <= DEPTH
        in_list = list_rank_of_correct(*lists[m], correct)
        expect = np.where(full[m] <= DEPTH, full[m], 0)
        if not np.array_equal(in_list, expect):
            raise AssertionError(f"{m}: depth-cut list disagrees with the exact ranks")
    return {"split": split, "sha": sha, "ids": ids, "n": n, "correct": correct, "lists": lists,
            "full": full, "device": dinfo["device"], "embed_from_cache": dinfo["from_cache"],
            "timing": {"bm25_s": t1 - t0, "embed_s": t2 - t1,
                       "dense_lists_s": t3 - t2}}  # fmt: skip


def payload(ctx: dict, name: str, method: str, ranks: np.ndarray, params: dict, ts: str,
            extra: dict | None = None) -> dict:
    model = MODELS["minilm"] if method != "bm25" else None
    return {
        "name": name, "split": ctx["split"], "pool_size": "full", "n_candidates": ctx["n"],
        "n_queries": ctx["n"], "method": method,
        "model": model.repo_id if model else None,
        "model_revision": model.revision if model else None,
        "params": {**params, "tie_rule": TIE_RULE},
        "data": {"file": f"data/processed/{ctx['split']}.parquet", "sha256": ctx["sha"]},
        "metrics": retrieval_metrics(ranks), "environment": environment(), "timestamp": ts,
        **(extra or {}),
        "per_query": {"ids": ctx["ids"], "ranks": ranks.tolist()},
    }  # fmt: skip


def hybrid_params(c: float) -> dict:
    return {"fusion": "RRF", "c": c, "depth": DEPTH, "inputs": {m: FROZEN[m] for m in INPUTS},
            "missing_document_contribution": 0,
            "input_rank": "pessimistic rank within each input system (ties share worst rank)",
            "count_query_duplicates": False, "oov_query_terms": "dropped"}  # fmt: skip


def write_inputs(ctx: dict, ts: str, prefix: str) -> dict[str, Path]:
    out = {}
    for m in INPUTS:
        cfg = FROZEN[m]
        method = "bm25" if cfg["method"] == "bm25" else "dense"
        params = {k: v for k, v in cfg.items() if k != "label"}
        if method == "dense":
            params["device"] = ctx["device"]
        ag = agreement(ctx["full"][m], ctx["split"], m, ctx["ids"])
        out[m] = write_result(f"{prefix}_input_{m}", payload(
            ctx, f"{prefix}_input_{m}", method, ctx["full"][m], params, ts,
            {"note": "recomputed input of the hybrid (frozen configuration)",
             "agreement_with_earlier_run": ag}), ts=ts)  # fmt: skip
        print(f"input {m}: MRR@10 {retrieval_metrics(ctx['full'][m])['MRR@10']:.4f} "
              f"({ag['n_identical_ranks']:,}/{ag['n_queries']:,} ranks identical to "
              f"{ag['file']})")
    return out


def run_valid() -> dict:
    ts = make_timestamp()
    ctx = build_lists("valid", final=False)
    write_inputs(ctx, ts, "hybrid_valid")
    rows = []
    for c in C_GRID:
        r = hybrid_ranks(ctx["lists"], ctx["correct"], ctx["n"], c)
        name = f"hybrid_valid_full_rrf_c-{c}"
        path = write_result(name, payload(ctx, name, "hybrid_rrf", r, hybrid_params(c), ts), ts=ts)
        m = retrieval_metrics(r)
        rows.append({"c": c, **m, "file": path.name, "ranks": r})
        print(f"c = {c:>2}: MRR@10 {m['MRR@10']:.4f}  R@1 {m['Recall@1']:.4f}  "
              f"R@10 {m['Recall@10']:.4f}")
    best = max(rows, key=lambda r: (r[PRIMARY], -C_GRID.index(r["c"])))
    comps = [compare({"name": f"rrf_c-{best['c']}", "ranks": best["ranks"]},
                     {"name": m, "ranks": ctx["full"][m]}) for m in INPUTS]  # fmt: skip
    summary = {
        "name": "hybrid_valid_summary", "split": "valid", "pool_size": "full",
        "n_queries": ctx["n"],
        "selection_rule": "highest valid MRR@10 over c in {2, 10, 60} (ties: earlier grid value)",
        "grid": [{k: v for k, v in r.items() if k != "ranks"} for r in rows],
        "chosen_c": best["c"], "depth": DEPTH,
        "comparisons_vs_inputs (valid, for information)": comps,
        "timing": ctx["timing"],
    }  # fmt: skip
    path = write_result("hybrid_valid_summary", summary, ts=ts)
    print(f"chosen c = {best['c']} -> {path.name}")
    return summary


def run_test() -> dict:
    if CHOSEN_C is None:
        raise SystemExit("CHOSEN_C is unset: choose c on valid first")
    ts = make_timestamp()
    ctx = build_lists("test", final=True)
    write_inputs(ctx, ts, "hybrid_test")
    r = hybrid_ranks(ctx["lists"], ctx["correct"], ctx["n"], CHOSEN_C)
    name = f"hybrid_test_full_rrf_c-{CHOSEN_C}"
    note = {"note": f"FINAL TEST RUN (Phase 7): c = {CHOSEN_C} was chosen on VALID only; this "
                    "is the single test evaluation of the hybrid."}  # fmt: skip
    path = write_result(name, payload(ctx, name, "hybrid_rrf", r, hybrid_params(CHOSEN_C), ts,
                                      note), ts=ts)  # fmt: skip
    comps = []
    for m in INPUTS:
        c = compare({"name": f"rrf_c-{CHOSEN_C}", "ranks": r}, {"name": m, "ranks": ctx["full"][m]})
        comps.append(c)
        boot, mc = c["mrr10_diff_bootstrap"], c["recall10_mcnemar"]
        print(f"hybrid - {m}: dMRR@10 {boot['observed_diff']:+.4f} [{boot['ci_low']:+.4f}, "
              f"{boot['ci_high']:+.4f}]  McNemar b={mc['b']} c={mc['c']} p={mc['p_value']:.3g}")
    m = retrieval_metrics(r)
    print(f"hybrid test: MRR@10 {m['MRR@10']:.4f}  R@1 {m['Recall@1']:.4f}  "
          f"R@10 {m['Recall@10']:.4f}")
    summary = {
        "name": "hybrid_test_summary", "split": "test", "pool_size": "full", "n_queries": ctx["n"],
        **note, "chosen_c": CHOSEN_C, "depth": DEPTH, "hybrid_file": path.name,
        "metrics": {"hybrid": m, **{k: retrieval_metrics(ctx["full"][k]) for k in INPUTS}},
        "comparison_orientation": "A - B with A = hybrid", "comparisons": comps,
        "timing": ctx["timing"],
    }  # fmt: skip
    write_result("hybrid_test_summary", summary, ts=ts)
    return summary


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--final-test-run", action="store_true",
                        help="evaluate the hybrid once on the test split (c = CHOSEN_C)")
    args = parser.parse_args(argv)
    run_test() if args.final_test_run else run_valid()


if __name__ == "__main__":
    main()
