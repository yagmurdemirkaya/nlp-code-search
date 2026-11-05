"""BM25Index (index build + top-k search), chunked ranks, and the results-file writer."""

import json

import numpy as np
import pytest

from src.bm25_search import BM25Index, BM25Scorer, build_term_matrix, top_k
from src.evaluate import dumps_result, rank_by_score, rank_of_correct, write_result

DOCS = [
    "def read_json_file(path):\n    with open(path) as f:\n        return json.load(f)",
    "def writeJsonFile(path, obj):\n    json.dump(obj, open(path, 'w'))",
    "def parse_config_dict(cfg):\n    return dict(cfg)",
    "class HTTPServer:\n    def __init__(self, port):\n        self.port = port",
    "def add(a, b):\n    return a + b",
]


def test_build_term_matrix_counts() -> None:
    vocab, tf = build_term_matrix([["x", "y", "x"], [], ["y", "z"]])
    assert vocab == {"x": 0, "y": 1, "z": 2}
    assert tf.toarray().tolist() == [[2, 1, 0], [0, 0, 0], [0, 1, 1]]


def test_index_matches_scorer() -> None:
    idx = BM25Index.from_texts(DOCS, tokenizer="b")
    q = "read the json file"
    ids = idx.query_term_ids(q)
    assert [t for t, i in idx.vocab.items() if i in ids] == ["read", "json", "file"]
    expected = idx.scorer.score(ids)
    got = idx.score_matrix(idx.query_matrix([q]))[0]
    np.testing.assert_allclose(got, expected)


def test_search_top_hit_and_oov() -> None:
    idx = BM25Index.from_texts(DOCS, tokenizer="b")
    top, scores = idx.search("read json file", k=3)
    assert top[0] == 0 and len(top) == 3
    assert np.all(np.diff(scores) <= 0)
    top, scores = idx.search("quantum entanglement", k=2)
    assert top.tolist() == [0, 1] and scores.tolist() == [0.0, 0.0]  # all tied: lower index


def test_tokenizer_variant_changes_vocab() -> None:
    a = BM25Index.from_texts(DOCS, tokenizer="a")
    b = BM25Index.from_texts(DOCS, tokenizer="b")
    assert "read_json_file" in a.vocab and "read_json_file" not in b.vocab
    assert a.query_term_ids("read json file") == [a.vocab["json"]]  # only "json" occurs alone


def test_query_terms_distinct() -> None:
    idx = BM25Index.from_texts(DOCS, tokenizer="b")
    qm = idx.query_matrix(["json json json", "", "nothing here"])
    assert qm.toarray().sum(axis=1).tolist() == [1.0, 0.0, 0.0]


def test_with_params_reuses_vocab() -> None:
    idx = BM25Index.from_texts(DOCS, tokenizer="c")
    other = idx.with_params(2.0, 0.5, "atire")
    assert other.vocab is idx.vocab
    assert other.params() == {"tokenizer": "c", "idf_variant": "atire", "k1": 2.0, "b": 0.5}
    ref = BM25Scorer(idx.scorer.tf, k1=2.0, b=0.5, idf_variant="atire")
    np.testing.assert_allclose(other.scorer.weights.toarray(), ref.weights.toarray())


@pytest.mark.parametrize("seed", range(5))
def test_top_k_equals_full_sort(seed: int) -> None:
    rng = np.random.default_rng(seed)
    scores = rng.integers(0, 4, size=50).astype(float)  # many ties
    for k in (1, 5, 10, 50, 80):
        assert top_k(scores, k).tolist() == rank_by_score(scores)[:k].tolist()
    assert top_k(scores, 0).size == 0


def test_ranks_of_correct_chunked() -> None:
    queries = ["read json file", "write json", "parse config", "http server port", "add"]
    idx = BM25Index.from_texts(DOCS, tokenizer="b")
    correct = np.arange(len(DOCS))
    ranks = idx.ranks_of_correct(queries, correct, chunk_size=2)
    expected = [
        rank_of_correct(idx.score_matrix(idx.query_matrix([q]))[0], i)
        for i, q in enumerate(queries)
    ]
    assert ranks.tolist() == expected
    assert ranks[0] == 1


def test_ranks_of_correct_shape_check() -> None:
    idx = BM25Index.from_texts(DOCS)
    with pytest.raises(ValueError):
        idx.ranks_of_correct(["a", "b"], [0])


def test_dumps_result_roundtrip() -> None:
    payload = {"name": "x", "metrics": {"MRR@10": 0.5}, "per_query": {"ids": ["a", "b"],
               "ranks": [1, 3]}}  # fmt: skip
    text = dumps_result(payload)
    assert json.loads(text) == payload
    assert '"ranks": [1,3]' in text  # one line per array
    assert json.loads(dumps_result({"name": "y"})) == {"name": "y"}


def test_write_result_never_overwrites(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr("src.evaluate.RESULTS_DIR", tmp_path)
    p = write_result("demo", {"name": "demo"}, ts="20260101_000000")
    assert p.name == "20260101_000000_demo.json"
    with pytest.raises(FileExistsError):
        write_result("demo", {"name": "demo"}, ts="20260101_000000")


def test_test_split_refused_without_flag() -> None:
    from src.bm25_experiments import load_split

    with pytest.raises(SystemExit):
        load_split("test")


def test_b_extension_requires_previous_summary() -> None:
    from src.bm25_experiments import B_EXTENSION, main

    assert B_EXTENSION == (1.0,)  # b = 1.0 is the upper end of the valid range [0, 1]
    with pytest.raises(SystemExit):
        main(["--stage", "b-extension"])
