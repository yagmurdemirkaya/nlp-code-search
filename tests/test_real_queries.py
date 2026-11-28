"""Tests for src/real_queries.py (parsing, matching, grade aggregation, graded metrics)."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src import real_queries as rq
from src.evaluate import ndcg_at_k


def test_git_blob_sha1_known_values() -> None:
    assert rq.git_blob_sha1(b"") == "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391"
    assert rq.git_blob_sha1(b"hello\n") == "ce013625030ba8dba906f756967f9e9ca394464a"


def test_pinned_sources_are_https_and_commit_pinned() -> None:
    for f in rq.FILES:
        assert f.url.startswith("https://raw.githubusercontent.com/github/CodeSearchNet/")
        assert rq.GH_COMMIT in f.url
        assert len(f.blob_sha1) == 40
    assert len(rq.GH_COMMIT) == 40


def test_load_annotations_is_plain_text(tmp_path: Path) -> None:
    p = tmp_path / "a.csv"
    p.write_text(
        "Language,Query,GitHubUrl,Relevance,Notes\r\n"
        'Python, read json ,https://x/a#L1-L2,3,"__import__(\'os\'), ignore me"\r\n'
        "Go,sort,https://x/b#L1-L2,0,\r\n",
        encoding="utf-8",
    )
    df = rq.load_annotations(p)
    assert df["query"].tolist() == ["read json", "sort"]
    assert df["relevance"].tolist() == [3, 0]
    assert df["notes"].iloc[0].startswith("__import__")  # kept as text, never evaluated


def test_load_annotations_rejects_bad_grades(tmp_path: Path) -> None:
    p = tmp_path / "a.csv"
    p.write_text("Language,Query,GitHubUrl,Relevance,Notes\nPython,q,u,7,\n", encoding="utf-8")
    with pytest.raises(ValueError):
        rq.load_annotations(p)


def test_match_and_mean_grades() -> None:
    ann = pd.DataFrame({
        "language": ["Python", "Python", "Python", "Go"],
        "query": ["q1", "q1", "q2", "q1"],
        "url": ["u1", "u1", "u9", "u1"],
        "relevance": [3, 2, 1, 0],
        "notes": ["", "", "", ""],
    })  # fmt: skip
    ours = pd.DataFrame({"id": ["test-000001"], "split": ["test"], "url": ["u1"],
                         "repo": ["r"], "in_processed": [True]})  # fmt: skip
    py = rq.match_annotations(ann, ours)
    assert len(py) == 3  # Go row dropped
    s = rq.match_summary(py)
    assert s["n_annotations_matched_url"] == 2
    assert s["annotation_match_rate"] == pytest.approx(2 / 3)
    grades = rq.pair_grades(py[py["id"].notna()])
    assert grades["grade"].tolist() == [2.5]  # mean of 3 and 2
    assert grades["n_judgments"].tolist() == [2]


def test_ranked_top_is_pessimistic_on_ties() -> None:
    scores = np.array([1.0, 1.0, 0.5, 1.0])
    grades = np.array([3.0, 0.0, 0.0, 0.0])
    np.testing.assert_array_equal(rq.ranked_top(scores, grades, 3), [1, 3, 0])


def test_query_metrics_against_reference_ndcg() -> None:
    scores = np.array([0.9, 0.8, 0.7, 0.6, 0.5])
    judged = {1: 3.0, 3: 1.5, 4: 2.0}
    gvec = np.zeros(5)
    gvec[list(judged)] = list(judged.values())
    top = rq.ranked_top(scores, gvec)
    m = rq.query_metrics(top, gvec, judged)
    assert m["nDCG@10"] == pytest.approx(ndcg_at_k(top.tolist(), judged, 10))
    assert m["Recall@10"] == 1.0  # both g >= 2 documents are in the top 10
    assert m["n_judged_in_top10"] == 3


def test_query_metrics_recall_undefined_without_grade_two() -> None:
    gvec = np.array([1.0, 0.0])
    m = rq.query_metrics(np.array([1, 0]), gvec, {0: 1.0})
    assert m["Recall@10"] is None
    assert 0 < m["nDCG@10"] < 1


def test_evaluation_requires_final_test_run_flag() -> None:
    with pytest.raises(SystemExit):
        rq.evaluate_real_queries(final_test_run=False)
