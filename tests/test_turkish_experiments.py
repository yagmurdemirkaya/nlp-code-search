"""Tests for the Phase 8b runner (src/turkish_experiments.py); synthetic data only."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src import turkish_experiments as te
from src.bm25_search import BM25Index

COLUMNS = ["id", "query_en", "query_tr_draft", "query_tr", "translator", "notes", "source"]


def write_csv(path: Path, rows: list[dict]) -> Path:
    pd.DataFrame(rows, columns=COLUMNS).to_csv(path, index=False, encoding="utf-8")
    return path


def rows() -> list[dict]:
    return [
        {"id": "test-000001", "query_en": "read a json file", "query_tr_draft": "json oku",
         "query_tr": "json dosyası oku", "translator": "x", "notes": "", "source": "u1"},
        {"id": "test-000002", "query_en": "sort a list", "query_tr_draft": "listeyi sırala",
         "query_tr": "listeyi sırala", "translator": "x", "notes": "", "source": "u2"},
    ]  # fmt: skip


PROCESSED = pd.DataFrame({"id": ["test-000002", "test-000001", "test-000003"],
                          "query": ["sort a list", "read a json file", "other"]})  # fmt: skip


def test_load_queries_accepts_valid_file(tmp_path: Path) -> None:
    df = te.load_queries(write_csv(tmp_path / "q.csv", rows()), ["test-000001", "test-000002"],
                         PROCESSED)  # fmt: skip
    assert df["query_tr"].tolist() == ["json dosyası oku", "listeyi sırala"]


def test_load_queries_refuses_empty_translation(tmp_path: Path) -> None:
    r = rows()
    r[1]["query_tr"] = "  "
    with pytest.raises(ValueError, match="empty query_tr in rows \\[2\\]"):
        te.load_queries(write_csv(tmp_path / "q.csv", r), ["test-000001", "test-000002"],
                        PROCESSED)  # fmt: skip


def test_load_queries_refuses_changed_english_query(tmp_path: Path) -> None:
    r = rows()
    r[0]["query_en"] = "read json"
    with pytest.raises(ValueError, match="query_en differs"):
        te.load_queries(write_csv(tmp_path / "q.csv", r), ["test-000001", "test-000002"],
                        PROCESSED)  # fmt: skip


def test_load_queries_refuses_other_ids_or_order(tmp_path: Path) -> None:
    path = write_csv(tmp_path / "q.csv", rows())
    with pytest.raises(ValueError, match="ids differ"):
        te.load_queries(path, ["test-000002", "test-000001"], PROCESSED)


def test_run_refuses_without_final_flag() -> None:
    with pytest.raises(SystemExit):
        te.run(final_test_run=False)


def test_bm25_term_counts_shared_terms() -> None:
    index = BM25Index.from_texts(
        ["def read_json(path): return json.load(path)", "def sort_list(xs): return sorted(xs)"],
        tokenizer="c",
    )
    out = te.bm25_term_counts(index, ["read a json file"], ["json dosyası oku"])
    assert out["terms_en"] == [2]  # read, json (a/file absent or stopword)
    assert out["terms_tr"] == [1]  # json
    assert out["terms_tr_shared_with_en"] == [1]


def test_comparison_signs_and_identical_runs() -> None:
    a = np.array([1, 1, 2, 20])
    b = np.array([2, 11, 2, 20])
    c = te.comparison(a, b)
    assert c["MRR@10"]["diff"] == pytest.approx(((1 - 0.5) + 1) / 4)
    assert c["Recall@1"]["diff"] == pytest.approx(0.5)
    assert c["Recall@10"]["diff"] == pytest.approx(0.25)
    same = te.comparison(a, a)
    assert all(v["diff"] == v["ci_low"] == v["ci_high"] == 0 for v in same.values())


def test_preregistered_comparisons_and_methods() -> None:
    assert te.METHODS == ("bm25_c", "minilm", "unixcoder", "multilingual_minilm")
    assert all(te.CONFIGS[m].get("max_len", 128) == 128 for m in te.METHODS)
    assert te.CONFIGS["bm25_c"] | {} == {
        **te.CONFIGS["bm25_c"],
        "k1": 1.5,
        "b": 1.0,
        "tokenizer": "c",
        "idf_variant": "robertson",
    }
    assert len(te.COMPARISONS) == 5
    assert (("multilingual_minilm", "tr"), ("minilm", "en")) in te.COMPARISONS
