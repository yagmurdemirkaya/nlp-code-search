"""Phase 12: translate-then-search for the 100 Turkish queries (FINAL TEST RUN only).

Protocol pre-registered in docs/translate_then_search.md §1–§8 (commit 445ccdd, before any
evaluation). In short:

- Input: the 100 Phase 8b queries of results/turkish_queries.csv (``query_tr``, same ids/order).
- Translation: opus-mt-tr-en @ a01ed04b, greedy, ``max_new_tokens=128``, batch 1, CPU, text as-is
  (:mod:`src.translate`), saved to results/translations_tr_en.csv.
- Retrieval: frozen BM25 c, MiniLM 128, UniXcoder 128 and Hybrid RRF (c 2, depth 100) on the
  full test pool with ``en``, ``tr`` and ``tr2en`` queries; multilingual MiniLM on ``tr`` as
  reference. Pessimistic ties. Nothing is tuned.
- Metrics MRR@10 (primary), Recall@1/5/10; paired bootstrap 95% CI (1,000, seed 42) and exact
  McNemar on hit@10 for tr2en − tr, tr2en − en (per method) and best-tr2en − multilingual-tr;
  gap closed; descriptive diagnostics (term preservation, Jaccard, 5 + 5 MiniLM examples).

Run:  .venv/bin/python -m src.translate_then_search --final-test-run
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import time
from collections.abc import Sequence

import numpy as np
import pandas as pd

from src.evaluate import (
    RESULTS_DIR,
    hits_at_k,
    mcnemar_exact,
    paired_bootstrap_ci,
    reciprocal_ranks,
    retrieval_metrics,
    write_result,
)

QUERIES_CSV = RESULTS_DIR / "turkish_queries.csv"
QUERIES_CSV_SHA256 = "bb982a4a"  # prefix recorded in the Decisions log (Phase 8b)
SAMPLE_JSON = RESULTS_DIR / "20261128_230506_turkish_queries_sample.json"
TRANSLATIONS_CSV = RESULTS_DIR / "translations_tr_en.csv"
TRANSLATION_COLUMNS = ["id", "query_en_original", "query_tr", "query_tr2en"]

METHODS = ("bm25_c", "minilm", "unixcoder", "hybrid")  # order = tie order for "best"
CONDITIONS = ("en", "tr", "tr2en")
REFERENCE = ("multilingual_minilm", "tr")
LABELS = {"bm25_c": "BM25 c", "minilm": "MiniLM (len 128)", "unixcoder": "UniXcoder (len 128)",
          "hybrid": "Hybrid RRF (c 2)",
          "multilingual_minilm": "Multilingual MiniLM (len 128)"}  # fmt: skip
SEED = 42
N_RESAMPLES = 1000
N_EXAMPLES = 5
TIE_RULE = "pessimistic (rank = 1 + #other candidates with score >= correct)"
PHASE8_PREFIX = "20261209_214521_turkish_test_"
PHASE7_HYBRID = "20261128_223226_hybrid_test_full_rrf_c-2.json"
PREREG_COMMIT = "445ccdd2d72125ffa13b2d2f50c5cc8b231ffb26"


# --------------------------------------------------------------------------------------------
# Diagnostics (docs/translate_then_search.md §6) and gap closed (§5)
# --------------------------------------------------------------------------------------------

_APOSTROPHE_SUFFIX = re.compile(r"(?<=\w)['’]\w+")
_WORD = re.compile(r"\w+")


def diag_tokens(text: str) -> set[str]:
    """Distinct diagnostic tokens: ``İ`` → ``i``, casefold, drop apostrophe suffixes, ``\\w+``."""
    t = text.replace("İ", "i").casefold()
    t = _APOSTROPHE_SUFFIX.sub("", t)
    return set(_WORD.findall(t))


def jaccard(a: str, b: str) -> float:
    """Jaccard similarity of the diagnostic token sets (1.0 if both are empty)."""
    ta, tb = diag_tokens(a), diag_tokens(b)
    if not ta and not tb:
        return 1.0
    return len(ta & tb) / len(ta | tb)


def term_preservation(query_tr: str, query_en: str, query_tr2en: str) -> dict:
    """English/code terms kept in ``query_tr`` (tokens also in ``query_en``) and which survive.

    Returns ``kept`` and ``lost`` (sorted term lists) and ``share`` (surviving / kept; None if no
    term was kept).
    """
    kept = diag_tokens(query_tr) & diag_tokens(query_en)
    out = diag_tokens(query_tr2en)
    lost = sorted(kept - out)
    return {"kept": sorted(kept), "lost": lost,
            "share": (len(kept) - len(lost)) / len(kept) if kept else None}  # fmt: skip


def gap_closed(en: float, tr: float, tr2en: float) -> float | None:
    """(tr2en − tr) / (en − tr); None when en − tr <= 0 (no gap to close)."""
    gap = en - tr
    if gap <= 0:
        return None
    return (tr2en - tr) / gap


def best_method(tr2en_mrr: dict[str, float], order: Sequence[str] = METHODS) -> str:
    """Method with the highest tr2en MRR@10; exact ties go to the first in ``order``."""
    best = max(tr2en_mrr[m] for m in order)
    return next(m for m in order if tr2en_mrr[m] == best)


def select_examples(
    ids: Sequence[str], rank_tr: np.ndarray, rank_tr2en: np.ndarray, k: int = N_EXAMPLES
) -> tuple[list[int], list[int]]:
    """Row positions of the k largest improvements (Δ = tr − tr2en > 0) and k largest drops
    (Δ < 0); ties → lower id first."""
    delta = np.asarray(rank_tr, dtype=np.int64) - np.asarray(rank_tr2en, dtype=np.int64)
    rows = range(len(ids))
    up = sorted((r for r in rows if delta[r] > 0), key=lambda r: (-delta[r], ids[r]))[:k]
    down = sorted((r for r in rows if delta[r] < 0), key=lambda r: (delta[r], ids[r]))[:k]
    return up, down


def distribution(x: Sequence[float]) -> dict[str, float]:
    a = np.asarray(x, dtype=float)
    q1, med, q3 = np.quantile(a, [0.25, 0.5, 0.75])
    return {"n": int(a.size), "mean": float(a.mean()), "median": float(med), "q1": float(q1),
            "q3": float(q3), "min": float(a.min()), "max": float(a.max()),
            "n_equal_1": int((a == 1).sum()), "n_ge_0.5": int((a >= 0.5).sum())}  # fmt: skip


def diagnostics(qdf: pd.DataFrame) -> tuple[dict, pd.DataFrame]:
    """Summary and per-query table of term preservation and Jaccard (§6.1–6.2)."""
    rows = []
    cols = ("id", "query_tr", "query_en", "query_tr2en")
    for i, tr, en, tr2en in zip(*(qdf[c].astype(str).tolist() for c in cols), strict=True):
        tp = term_preservation(tr, en, tr2en)
        rows.append({"id": i, "n_kept_terms": len(tp["kept"]), "n_lost_terms": len(tp["lost"]),
                     "kept_terms": " ".join(tp["kept"]), "lost_terms": " ".join(tp["lost"]),
                     "term_share_surviving": tp["share"],
                     "jaccard_tr2en_en": jaccard(tr2en, en),
                     "jaccard_tr_en": jaccard(tr, en)})  # fmt: skip
    d = pd.DataFrame(rows)
    with_terms = d[d["n_kept_terms"] > 0]
    summary = {
        "term_preservation": {
            "n_queries_with_kept_terms": int(len(with_terms)),
            "mean_share_surviving": float(with_terms["term_share_surviving"].mean())
            if len(with_terms)
            else None,
            "n_terms_kept": int(d["n_kept_terms"].sum()),
            "n_terms_surviving": int(d["n_kept_terms"].sum() - d["n_lost_terms"].sum()),
            "n_queries_with_lost_or_altered_term": int((d["n_lost_terms"] > 0).sum()),
        },
        "jaccard_tr2en_vs_en": distribution(d["jaccard_tr2en_en"]),
        "jaccard_tr_vs_en": distribution(d["jaccard_tr_en"]),
    }
    return summary, d


# --------------------------------------------------------------------------------------------
# Comparisons (§5)
# --------------------------------------------------------------------------------------------


def compare(a: np.ndarray, b: np.ndarray) -> dict:
    """A − B: bootstrap CIs for MRR@10 and Recall@1/5/10, exact McNemar on hit@10."""
    per_query = {"MRR@10": lambda r: reciprocal_ranks(r, 10),
                 **{f"Recall@{k}": (lambda r, k=k: hits_at_k(r, k).astype(float))
                    for k in (1, 5, 10)}}  # fmt: skip
    out: dict = {}
    for metric, fn in per_query.items():
        res = paired_bootstrap_ci(fn(a), fn(b), n_resamples=N_RESAMPLES, seed=SEED)
        out[metric] = {"diff": res.observed_diff, "ci_low": res.ci_low, "ci_high": res.ci_high}
    mc = mcnemar_exact(hits_at_k(a, 10), hits_at_k(b, 10))
    out["mcnemar_hit@10"] = {"a_only": mc.b, "b_only": mc.c, "p_value": mc.p_value}
    return out


# --------------------------------------------------------------------------------------------
# Run
# --------------------------------------------------------------------------------------------


def load_inputs(final_test_run: bool) -> tuple[pd.DataFrame, str, pd.DataFrame]:
    from src.bm25_experiments import load_split
    from src.download_data import sha256_file
    from src.turkish_experiments import load_queries

    if not final_test_run:
        raise SystemExit("Phase 12 uses the test split: run with --final-test-run (FINAL TEST RUN)")
    if not sha256_file(QUERIES_CSV).startswith(QUERIES_CSV_SHA256):
        raise ValueError(f"{QUERIES_CSV.name} changed since Phase 8b")
    pool, data_sha = load_split("test", final_test_run=True)
    sample_ids = json.loads(SAMPLE_JSON.read_text(encoding="utf-8"))["ids"]
    return pool, data_sha, load_queries(QUERIES_CSV, sample_ids, pool)


def translate_queries(qdf: pd.DataFrame) -> tuple[list[str], dict]:
    """Translate ``query_tr`` (pre-registered settings) and write results/translations_tr_en.csv."""
    import sentencepiece
    import transformers

    from src.translate import DECODING, DEVICE, TRANSLATOR, Translator

    if TRANSLATIONS_CSV.exists():
        raise FileExistsError(f"{TRANSLATIONS_CSV} exists; it is written once, never overwritten")
    transformers.logging.set_verbosity_error()
    t0 = time.perf_counter()
    tr = Translator()
    t1 = time.perf_counter()
    src = qdf["query_tr"].tolist()
    lengths = tr.input_lengths(src)
    out = tr.translate(src)
    t2 = time.perf_counter()
    if tr.translate(src[:3]) != out[:3]:
        raise RuntimeError("translation is not deterministic")
    with TRANSLATIONS_CSV.open("x", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(TRANSLATION_COLUMNS)
        for i, e, t, x in zip(qdf["id"], qdf["query_en"], src, out, strict=True):
            w.writerow([i, e, t, x])
    info = {"model": TRANSLATOR.repo_id, "revision": TRANSLATOR.revision,
            "weights_sha256": TRANSLATOR.weights_sha256, "decoding": DECODING, "device": DEVICE,
            "batch_size": 1, "preprocessing": "none (query_tr as stored)",
            "generation_config_other": "from the pinned generation_config.json",
            "sentencepiece": sentencepiece.__version__,
            "input_tokens_max": max(lengths), "input_tokens_mean": float(np.mean(lengths)),
            "seconds_load": t1 - t0, "seconds_translate": t2 - t1,
            "file": f"results/{TRANSLATIONS_CSV.name}"}  # fmt: skip
    return out, info


def compute_ranks(
    pool: pd.DataFrame, data_sha: str, ids: list[str], texts: dict[str, list[str]]
) -> tuple[dict[tuple[str, str], np.ndarray], dict]:
    """Ranks of every (method, condition) plus the multilingual tr reference."""
    from src.dense_search import check_normalized, embed_cached, load_encoder
    from src.hybrid_experiments import CHOSEN_C, DEPTH, bm25_index, hybrid_ranks, input_lists
    from src.turkish_experiments import BATCH, CONFIGS

    codes, pool_ids = pool["code"].tolist(), pool["id"].tolist()
    pos = {i: k for k, i in enumerate(pool_ids)}
    correct = np.array([pos[i] for i in ids], dtype=np.int64)
    n = len(ids)
    ranks: dict[tuple[str, str], np.ndarray] = {}
    info: dict[str, dict] = {}

    t0 = time.perf_counter()
    index = bm25_index(codes)
    bm_lists = {}
    for c in CONDITIONS:
        scores = index.score_matrix(index.query_matrix(texts[c]))
        cand, rank, full = input_lists(lambda s, e, sc=scores: sc[s:e], n, correct)
        ranks["bm25_c", c], bm_lists[c] = full, (cand, rank)
        if not np.array_equal(full, index.ranks_of_correct(texts[c], correct)):
            raise RuntimeError("BM25 ranks differ between the two code paths")
    info["bm25_c"] = {"seconds": time.perf_counter() - t0,
                      "queries_without_bm25_terms": {c: sum(1 for q in texts[c]
                                                            if not index.query_term_ids(q))
                                                     for c in CONDITIONS}}  # fmt: skip

    dense_lists = {}
    for key, conds in (("minilm", CONDITIONS), ("unixcoder", CONDITIONS),
                       ("multilingual_minilm", ("tr",))):  # fmt: skip
        cfg = CONFIGS[key]
        t0 = time.perf_counter()
        enc = load_encoder(cfg["model_key"], cfg["max_len"])
        bs = BATCH[cfg["model_key"]]
        docs, meta = embed_cached(enc, codes, pool_ids, "test", "code", data_sha, bs, print)
        check_normalized(docs)
        for c in conds:
            qs = enc.encode(texts[c], batch_size=bs)
            check_normalized(qs)
            cand, rank, full = input_lists(lambda s, e, q=qs, d=docs: q[s:e] @ d.T, n, correct)
            ranks[key, c] = full
            if key == "minilm":
                dense_lists[c] = (cand, rank)
        info[key] = {"device": enc.device, "docs_from_cache": meta["from_cache"],
                     "seconds": time.perf_counter() - t0}  # fmt: skip

    t0 = time.perf_counter()
    if CHOSEN_C is None:
        raise RuntimeError("hybrid c is not chosen")
    for c in CONDITIONS:
        lists = {"bm25_c": bm_lists[c], "minilm": dense_lists[c]}
        ranks["hybrid", c] = hybrid_ranks(lists, correct, len(pool_ids), CHOSEN_C, DEPTH)
    info["hybrid"] = {"c": CHOSEN_C, "depth": DEPTH, "seconds": time.perf_counter() - t0}
    return ranks, info


def agreement(ids: list[str], ranks: dict[tuple[str, str], np.ndarray]) -> dict:
    """Compare recomputed en/tr ranks with the stored Phase 8b and Phase 7 per-query ranks."""
    refs = {(m, c): f"{PHASE8_PREFIX}{m}_{c}.json" for m in ("bm25_c", "minilm", "unixcoder")
            for c in ("en", "tr")}  # fmt: skip
    refs[REFERENCE] = f"{PHASE8_PREFIX}multilingual_minilm_tr.json"
    refs["hybrid", "en"] = PHASE7_HYBRID
    out = {}
    for key, name in refs.items():
        ref = json.loads((RESULTS_DIR / name).read_text(encoding="utf-8"))["per_query"]
        m = dict(zip(ref["ids"], ref["ranks"], strict=True))
        r = np.array([m[i] for i in ids])
        diff = np.abs(r - ranks[key])
        out[f"{key[0]}_{key[1]}"] = {"file": name, "n_identical": int((diff == 0).sum()),
                                     "n_queries": len(ids),
                                     "max_abs_rank_diff": int(diff.max())}  # fmt: skip
    return out


def markdown_table(metrics: dict[str, dict]) -> str:
    lines = ["| Method | Query | MRR@10 | Recall@1 | Recall@5 | Recall@10 |",
             "|---|---|---|---|---|---|"]  # fmt: skip
    for key, x in metrics.items():
        m, c = key.rsplit("_", 1)
        lines.append(f"| {LABELS[m]} | {c} | {x['MRR@10']:.4f} | {x['Recall@1']:.2f} | "
                     f"{x['Recall@5']:.2f} | {x['Recall@10']:.2f} |")  # fmt: skip
    return "\n".join(lines) + "\n"


def examples(qdf: pd.DataFrame, ranks: dict) -> dict[str, list[dict]]:
    """The 5 + 5 MiniLM examples (§6.3); query texts through mask_pii, no code."""
    from src.privacy import mask_pii

    ids = qdf["id"].tolist()
    up, down = select_examples(ids, ranks["minilm", "tr"], ranks["minilm", "tr2en"])

    def row(r: int) -> dict:
        q = qdf.iloc[r]
        return {"row": r + 1, "id": q["id"], "source": q["source"],
                "query_en": mask_pii(q["query_en"]), "query_tr": mask_pii(q["query_tr"]),
                "query_tr2en": mask_pii(q["query_tr2en"]),
                **{f"minilm_rank_{c}": int(ranks["minilm", c][r]) for c in CONDITIONS}}  # fmt: skip

    return {"improved": [row(r) for r in up], "dropped": [row(r) for r in down]}


def run(final_test_run: bool) -> dict:
    from src.dense_experiments import environment
    from src.evaluate import timestamp as make_timestamp
    from src.final_experiments import FROZEN
    from src.turkish_experiments import CONFIGS

    pool, data_sha, qdf = load_inputs(final_test_run)
    ts = make_timestamp()
    t_start = time.perf_counter()
    tr2en, tinfo = translate_queries(qdf)
    qdf = qdf.assign(query_tr2en=tr2en)
    ids = qdf["id"].tolist()
    texts = {"en": qdf["query_en"].tolist(), "tr": qdf["query_tr"].tolist(), "tr2en": tr2en}
    ranks, info = compute_ranks(pool, data_sha, ids, texts)

    env = {**environment(), "sentencepiece": tinfo["sentencepiece"]}
    metrics = {f"{m}_{c}": retrieval_metrics(ranks[m, c]) for m in METHODS for c in CONDITIONS}
    metrics["multilingual_minilm_tr"] = retrieval_metrics(ranks[REFERENCE])
    best = best_method({m: metrics[f"{m}_tr2en"]["MRR@10"] for m in METHODS})
    pairs = [*(((m, "tr2en"), (m, "tr")) for m in METHODS),
             *(((m, "tr2en"), (m, "en")) for m in METHODS),
             ((best, "tr2en"), REFERENCE)]  # fmt: skip
    comps = [{"a": f"{a[0]}_{a[1]}", "b": f"{b[0]}_{b[1]}", **compare(ranks[a], ranks[b])}
             for a, b in pairs]  # fmt: skip
    gaps = {m: {k: gap_closed(metrics[f"{m}_en"][k], metrics[f"{m}_tr"][k],
                              metrics[f"{m}_tr2en"][k]) for k in ("MRR@10", "Recall@10")}
            for m in METHODS}  # fmt: skip
    diag, diag_rows = diagnostics(qdf)
    ex = examples(qdf, ranks)
    agree = agreement(ids, ranks)

    files = {}
    configs = {
        **{m: FROZEN[m] for m in ("bm25_c", "minilm", "unixcoder")},
        "multilingual_minilm": CONFIGS["multilingual_minilm"],
    }
    for (m, c), r in [
        *(((m, c), ranks[m, c]) for m in METHODS for c in CONDITIONS),
        (REFERENCE, ranks[REFERENCE]),
    ]:
        name = f"translate_then_search_test_{m}_{c}"
        cfg = configs.get(
            m,
            {
                "method": "hybrid",
                "inputs": ["bm25_c", "minilm"],
                "c": info["hybrid"]["c"],
                "depth": info["hybrid"]["depth"],
            },
        )
        files[f"{m}_{c}"] = write_result(name, {
            "name": name, "split": "test", "pool_size": "full", "n_candidates": len(pool),
            "n_queries": len(ids), "method": cfg.get("method"), "query_condition": c,
            "params": {**{k: v for k, v in cfg.items() if k != "label"}, "tie_rule": TIE_RULE},
            "translation": tinfo if c == "tr2en" else None,
            "data": {"file": "data/processed/test.parquet", "sha256": data_sha,
                     "queries": f"results/{QUERIES_CSV.name}"},
            "metrics": metrics[f"{m}_{c}"], "environment": env, "timestamp": ts,
            "note": "FINAL TEST RUN (Phase 12): pre-registered protocol, no tuning.",
            "per_query": {"ids": ids, "ranks": r.tolist()},
        }, ts=ts).name  # fmt: skip

    pq = pd.DataFrame({"row": np.arange(1, len(ids) + 1), "id": ids,
                       **{f"rank_{m}_{c}": ranks[m, c] for m in METHODS for c in CONDITIONS},
                       "rank_multilingual_minilm_tr": ranks[REFERENCE]})  # fmt: skip
    pq = pq.merge(diag_rows, on="id", how="left", validate="one_to_one")
    pq_path = RESULTS_DIR / f"{ts}_translate_then_search_per_query.csv"
    pq.to_csv(pq_path, index=False, encoding="utf-8")
    md_path = RESULTS_DIR / f"{ts}_translate_then_search_table.md"
    with md_path.open("x", encoding="utf-8") as fh:
        fh.write(markdown_table(metrics))

    summary = {
        "name": "translate_then_search_summary", "split": "test", "pool_size": "full",
        "n_candidates": len(pool), "n_queries": len(ids),
        "note": "FINAL TEST RUN (Phase 12): protocol pre-registered in "
                "docs/translate_then_search.md; n = 100, results are tendencies only.",
        "preregistration_commit": PREREG_COMMIT,
        "queries": {"file": f"results/{QUERIES_CSV.name}", "column_tr": "query_tr",
                    "column_en": "query_en", "sample": SAMPLE_JSON.name},
        "translation": tinfo, "metrics": metrics, "best_tr2en_method": best,
        "comparisons": {"orientation": "A - B", "bootstrap": "percentile 95% CI of the mean "
                        "per-query difference", "n_resamples": N_RESAMPLES, "seed": SEED,
                        "mcnemar": "exact binomial on hit@10 discordant pairs (a_only, b_only)",
                        "results": comps},
        "gap_closed": {"formula": "(tr2en - tr) / (en - tr); null if en - tr <= 0",
                       "results": gaps},
        "diagnostics": diag, "examples": ex, "agreement_with_stored_ranks": agree,
        "timing": {**info, "total_seconds": time.perf_counter() - t_start},
        "environment": env, "files": files, "per_query_csv": pq_path.name,
        "table_md": md_path.name, "timestamp": ts,
    }  # fmt: skip
    write_result("translate_then_search_summary", summary, ts=ts)
    _print_summary(metrics, comps, gaps, agree, ts)
    return summary


def _print_summary(metrics: dict, comps: list[dict], gaps: dict, agree: dict, ts: str) -> None:
    for key, x in metrics.items():
        print(f"{key:<24} MRR@10 {x['MRR@10']:.4f}  R@10 {x['Recall@10']:.2f}")
    for c in comps:
        d = c["MRR@10"]
        print(f"{c['a']} - {c['b']}: dMRR@10 {d['diff']:+.4f} [{d['ci_low']:+.4f}, "
              f"{d['ci_high']:+.4f}]  McNemar p {c['mcnemar_hit@10']['p_value']:.3g}")  # fmt: skip
    for m, g in gaps.items():
        print(f"gap closed {m}: MRR@10 {g['MRR@10']}  R@10 {g['Recall@10']}")
    for k, a in agree.items():
        print(f"stored ranks {k}: {a['n_identical']}/{a['n_queries']} identical")
    print(f"summary -> results/{ts}_translate_then_search_summary.json")


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--final-test-run", action="store_true",
                        help="run Phase 12 once on the test split (FINAL TEST RUN)")  # fmt: skip
    run(parser.parse_args(argv).final_test_run)


if __name__ == "__main__":
    main()
