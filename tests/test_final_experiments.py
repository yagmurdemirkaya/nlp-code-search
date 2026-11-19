"""Tests for src/final_experiments.py and src/run_all.py (synthetic inputs; no data needed)."""

from __future__ import annotations

import json

import numpy as np
import pytest

import src.final_experiments as fe
from src import run_all


def test_frozen_configuration_matches_decisions_log() -> None:
    a = fe.FROZEN["bm25_a"]
    assert (a["tokenizer"], a["idf_variant"], a["k1"], a["b"]) == ("a", "robertson", 1.2, 0.75)
    c = fe.FROZEN["bm25_c"]
    assert (c["tokenizer"], c["idf_variant"], c["k1"], c["b"]) == ("c", "robertson", 1.5, 1.0)
    assert fe.FROZEN["minilm"]["max_len"] == 128
    assert fe.FROZEN["unixcoder"]["max_len"] == 128
    assert fe.BEST_BM25 == "bm25_c"
    assert set(fe.COMPARISONS) == {
        ("minilm", "bm25_c"), ("unixcoder", "bm25_c"), ("unixcoder", "minilm")
    }  # fmt: skip


def test_pinned_revisions_match_decisions_log() -> None:
    from src.dense_search import MODELS

    assert MODELS["minilm"].revision == "1110a243fdf4706b3f48f1d95db1a4f5529b4d41"
    assert MODELS["unixcoder"].revision == "558aa506226b13a7e83f66cb38c53e61b9603eac"


def test_pool_positions_in_frame_order() -> None:
    ids = ["t-0", "t-1", "t-2", "t-3", "t-4"]
    np.testing.assert_array_equal(fe.pool_positions(ids, ["t-3", "t-0", "t-4"]), [0, 3, 4])
    with pytest.raises(ValueError):
        fe.pool_positions(ids, ["t-9"])


def test_query_words_and_code_lines() -> None:
    np.testing.assert_array_equal(fe.query_words(["read a file", " one  two "]), [3, 2])
    code = "def f(x):\n\n    return x\n   \n"
    np.testing.assert_array_equal(fe.code_lines([code, "pass"]), [2, 1])


def test_quantile_buckets_cover_all_values_with_range_labels() -> None:
    values = np.array([3, 3, 4, 5, 6, 7, 8, 9, 10, 20])
    idx, labels = fe.quantile_buckets(values, 4)
    assert len(labels) == idx.max() + 1
    assert idx.min() == 0
    # Every value falls inside its bucket's label range.
    for v, j in zip(values, idx, strict=True):
        lo, _, hi = labels[j].partition("-")
        assert int(lo) <= v <= int(hi or lo)
    # Buckets are ordered: larger values never get a smaller bucket.
    assert np.all(np.diff(idx[np.argsort(values, kind="stable")]) >= 0)


def test_quantile_buckets_merge_duplicate_edges() -> None:
    # Quantile edges 5, 5, 5, 5, 6 collapse to [5, 6]: one bucket that includes the minimum.
    idx, labels = fe.quantile_buckets(np.array([5, 5, 5, 5, 6]), 4)
    assert labels == ["5-6"]
    np.testing.assert_array_equal(idx, [0, 0, 0, 0, 0])
    # Edges 1, 1, 1, 2, 9 -> [1, 2, 9]: buckets [1, 2] and (2, 9].
    idx, labels = fe.quantile_buckets(np.array([1, 1, 1, 1, 1, 1, 2, 3, 9]), 4)
    assert labels == ["1-2", "3-9"]
    np.testing.assert_array_equal(idx, [0, 0, 0, 0, 0, 0, 0, 1, 1])


def test_constant_values_give_one_bucket() -> None:
    idx, labels = fe.quantile_buckets(np.array([4, 4, 4]))
    assert labels == ["4"]
    np.testing.assert_array_equal(idx, [0, 0, 0])


def test_markdown_table_formats_floats() -> None:
    md = fe.markdown_table([{"m": "x", "v": 0.123456}], ["m", "v"])
    assert md.splitlines() == ["| m | v |", "|---|---|", "| x | 0.1235 |"]


def test_run_final_requires_exactly_one_mode() -> None:
    with pytest.raises(SystemExit):
        fe.run_final()
    with pytest.raises(SystemExit):
        fe.run_final(final_test_run=True, quick=True)


def test_run_all_rejects_quick_with_only() -> None:
    with pytest.raises(SystemExit):
        run_all.main(["--quick", "--only", "bm25"])


def test_new_file_finds_exactly_one(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(run_all, "RESULTS_DIR", tmp_path)
    (tmp_path / "1_a_summary.json").write_text("{}")
    before = run_all._snapshot("*_summary.json")
    (tmp_path / "2_a_summary.json").write_text("{}")
    assert run_all._new_file("*_summary.json", before) == "2_a_summary.json"
    (tmp_path / "3_a_summary.json").write_text("{}")
    with pytest.raises(RuntimeError):
        run_all._new_file("*_summary.json", before)


def test_redraw_figures_from_csvs(tmp_path) -> None:
    """Figures are rebuilt from a run's CSV tables alone (synthetic numbers)."""
    stem = "20990101_000000_final_test"
    sizes = {"1k": 1000, "5k": 5000, "full": 20000}
    table = [{"method": m, "label": fe.FROZEN[m]["label"], "pool": p, "n_queries": n,
              "MRR@10": 0.5, "Recall@1": 0.4, "Recall@5": 0.6, "Recall@10": 0.7, "file": "x"}
             for p, n in sizes.items() for m in fe.METHODS]  # fmt: skip
    buckets = [{"feature": f, "bucket": j, "range": r, "n_queries": 10, "method": m,
                "MRR@10": 0.5, "Recall@10": 0.7}
               for f in ("query_words", "code_lines") for j, r in enumerate(["3-6", "7-9"])
               for m in fe.METHODS]  # fmt: skip
    trunc = [{"truncation_by": d, "max_len": 128, "truncated": t, "n_queries": 10,
              "share_of_pool": 0.5, "method": m, "MRR@10": 0.5, "Recall@10": 0.7}
             for d in fe.DENSE for t in (False, True) for m in (d, fe.BEST_BM25)]  # fmt: skip
    files = {}
    for name, rows, cols in (("table", table, fe.TABLE_COLUMNS),
                             ("buckets", buckets, fe.BUCKET_COLUMNS),
                             ("truncation", trunc, fe.TRUNC_COLUMNS)):  # fmt: skip
        files[name] = f"{stem}_{name}.csv"
        fe.write_csv(tmp_path / files[name], rows, cols)
    summary = {"split": "test", "pool_sizes": sizes, "files": files}
    (tmp_path / f"{stem}_summary.json").write_text(json.dumps(summary), encoding="utf-8")
    paths = fe.redraw_figures(f"{stem}_summary.json", results_dir=tmp_path)
    assert [p.name for p in paths] == [
        f"{stem}_fig_metrics_by_method.png", f"{stem}_fig_mrr_vs_pool_size.png",
        f"{stem}_fig_mrr_by_length_bucket.png", f"{stem}_fig_truncation_vs_success.png",
    ]  # fmt: skip
    assert all(p.stat().st_size > 10_000 for p in paths)
