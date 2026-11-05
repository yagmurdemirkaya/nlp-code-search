"""Reference values from Chapter 16 of the course textbook (five Turkish library documents).

Preprocessing for this test only: Turkish-aware lowercasing, strip the trailing period, split on
whitespace (no stemming, no stopwords). Documents are indexed 0..4 for D1..D5.
"""

import math

import numpy as np
import pytest
import scipy.sparse as sp

from src.bm25_search import BM25Scorer, compute_idf
from src.evaluate import (
    idcg_at_k,
    mrr_at_k,
    ndcg_at_k,
    rank_by_score,
    rank_of_correct,
    rank_of_target,
    recall_at_k_graded,
)
from src.hybrid import rrf_fuse, rrf_scores

DOCS = [
    "Kitap uzatma işlemi için çevrim içi hesabınızı kullanın.",
    "Başka okuyucu tarafından ayrılan eserlerin ödünç süresi yenilenemez.",
    "Kitap bağışı yapmak isteyenler danışma masasına başvurabilir.",
    "Bilgisayar kullanım süresi uzatma talepleri görevli tarafından aynı gün değerlendirilir.",
    "Ödünç eserler iki hafta içinde iade edilmelidir.",
]
QUERY = "kitap uzatma"
D1, D2, D3, D4, D5 = range(5)
GRADES = {D1: 3, D2: 2, D3: 0, D4: 0, D5: 1}
DENSE_ORDER = [D2, D1, D5, D4, D3]
TOL = 1e-4


def turkish_lower(text: str) -> str:
    """Lowercase with Turkish dotted/dotless i rules (I -> ı, İ -> i)."""
    return text.replace("I", "ı").replace("İ", "i").lower()


def preprocess(text: str) -> list[str]:
    return turkish_lower(text).rstrip(".").split()


@pytest.fixture(scope="module")
def corpus() -> tuple[sp.csr_matrix, dict[str, int]]:
    tokenized = [preprocess(d) for d in DOCS]
    vocab: dict[str, int] = {}
    for toks in tokenized:
        for t in toks:
            vocab.setdefault(t, len(vocab))
    rows, cols = [], []
    for i, toks in enumerate(tokenized):
        for t in toks:
            rows.append(i)
            cols.append(vocab[t])
    tf = sp.csr_matrix(
        (np.ones(len(rows)), (rows, cols)), shape=(len(DOCS), len(vocab))
    )  # duplicates are summed
    return tf, vocab


@pytest.fixture(scope="module")
def scorer(corpus) -> BM25Scorer:
    tf, _ = corpus
    return BM25Scorer(tf, k1=1.2, b=0.75, idf_variant="robertson")


@pytest.fixture(scope="module")
def bm25_order(scorer, corpus) -> list[int]:
    _, vocab = corpus
    scores = scorer.score([vocab[t] for t in preprocess(QUERY)])
    return [int(i) for i in rank_by_score(scores)]


def test_turkish_lowercasing() -> None:
    assert turkish_lower("IŞIK İzmir") == "ışık izmir"
    assert preprocess("Kitap uzatma.") == ["kitap", "uzatma"]


def test_doc_lengths(scorer) -> None:
    assert scorer.doc_len.tolist() == [8, 8, 7, 10, 7]
    assert scorer.avgdl == 8.0


def test_idf(scorer, corpus) -> None:
    _, vocab = corpus
    for term in ("kitap", "uzatma"):
        assert scorer.idf[vocab[term]] == pytest.approx(math.log(1.4))
        assert scorer.idf[vocab[term]] == pytest.approx(0.3365, abs=TOL)
    # Direct formula check: N = 5, n = 2.
    assert compute_idf(np.array([2]), 5, "robertson")[0] == pytest.approx(math.log(3.5 / 2.5))


def test_bm25_scores(scorer, corpus) -> None:
    _, vocab = corpus
    scores = scorer.score([vocab[t] for t in preprocess(QUERY)])
    expected = [0.6729, 0.0, 0.3546, 0.3053, 0.0]
    assert scores == pytest.approx(expected, abs=TOL)
    assert scores[D2] == 0.0 and scores[D5] == 0.0


def test_bm25_order_ties_by_lower_doc_number(bm25_order, scorer, corpus) -> None:
    assert bm25_order == [D1, D3, D4, D2, D5]
    _, vocab = corpus
    scores = scorer.score([vocab[t] for t in preprocess(QUERY)])
    # rank_of_target follows the same tie rule as rank_by_score. This "lower doc number first"
    # rule is the book's stated rule for this example only; experiments use rank_of_correct.
    assert [rank_of_target(scores, d) for d in range(5)] == [1, 4, 2, 3, 5]
    # Under the pessimistic experiment rule the tied zero-score docs D2 and D5 both get rank 5.
    assert [rank_of_correct(scores, d) for d in range(5)] == [1, 5, 2, 3, 5]


def test_batch_scoring_matches_single(scorer, corpus) -> None:
    _, vocab = corpus
    ids = [vocab[t] for t in preprocess(QUERY)]
    q = scorer.query_vector(ids)[None, :]
    assert scorer.score_batch(q)[0] == pytest.approx(scorer.score(ids))


def test_idcg() -> None:
    assert idcg_at_k(GRADES, 3) == pytest.approx(9.3928, abs=TOL)


def test_bm25_ranking_metrics(bm25_order) -> None:
    assert recall_at_k_graded(bm25_order, GRADES, 3) == pytest.approx(1 / 3)
    assert ndcg_at_k(bm25_order, GRADES, 3) == pytest.approx(0.7453, abs=TOL)


def test_dense_ranking_metrics() -> None:
    assert recall_at_k_graded(DENSE_ORDER, GRADES, 3) == 1.0
    assert ndcg_at_k(DENSE_ORDER, GRADES, 3) == pytest.approx(0.8428, abs=TOL)


def test_rrf(bm25_order) -> None:
    scores = rrf_scores([bm25_order, DENSE_ORDER], c=2)
    expected = {D1: 0.5833, D2: 0.5, D3: 0.3929, D4: 0.3667, D5: 0.3429}
    for doc, value in expected.items():
        assert scores[doc] == pytest.approx(value, abs=TOL)
    fused = [doc for doc, _ in rrf_fuse([bm25_order, DENSE_ORDER], c=2)]
    assert fused == [D1, D2, D3, D4, D5]
    assert ndcg_at_k(fused, GRADES, 3) == pytest.approx(0.9468, abs=TOL)


def test_mrr() -> None:
    ranks = [1, 3, 7]  # third query: first relevant document beyond rank 5
    assert mrr_at_k(ranks, 5) == pytest.approx(4 / 9)
    assert mrr_at_k(ranks, 5) == pytest.approx(0.4444, abs=TOL)
    assert mrr_at_k(ranks, 2) == pytest.approx(1 / 3)
    assert mrr_at_k([1, 3, np.inf], 5) == pytest.approx(4 / 9)  # not retrieved at all
