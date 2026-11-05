"""Unit tests for metrics, paired bootstrap, McNemar, RRF edge cases and BM25 IDF variants."""

import math

import numpy as np
import pytest
import scipy.sparse as sp

from src.bm25_search import BM25Scorer, compute_idf
from src.evaluate import (
    hits_at_k,
    mcnemar_exact,
    ndcg_at_k_from_ranks,
    paired_bootstrap_ci,
    rank_by_score,
    rank_of_correct,
    rank_of_target,
    ranks_of_correct_batch,
    recall_at_k,
    reciprocal_ranks,
    retrieval_metrics,
)
from src.hybrid import rrf_fuse, rrf_scores

# --- rank-based metrics ------------------------------------------------------------------------


def test_misses_stay_in_average() -> None:
    ranks = [1, 2, 11, 50]
    assert reciprocal_ranks(ranks, 10).tolist() == [1.0, 0.5, 0.0, 0.0]
    m = retrieval_metrics(ranks, recall_ks=(1, 5, 10), mrr_k=10)
    assert m == {"MRR@10": 0.375, "Recall@1": 0.25, "Recall@5": 0.5, "Recall@10": 0.5}


def test_rank_k_boundary_is_inclusive() -> None:
    assert hits_at_k([10], 10).tolist() == [True]
    assert hits_at_k([11], 10).tolist() == [False]


@pytest.mark.parametrize("bad", [[0], [-1], [1.5], [np.nan], []])
def test_invalid_ranks_rejected(bad) -> None:
    with pytest.raises(ValueError):
        recall_at_k(bad, 5)


def test_single_answer_ndcg() -> None:
    assert ndcg_at_k_from_ranks([1, 3, 20], 10) == pytest.approx([1.0, 0.5, 0.0])


def test_rank_of_target_matches_sort_with_ties() -> None:
    rng = np.random.default_rng(42)
    scores = rng.integers(0, 4, size=50).astype(float)  # many ties
    order = rank_by_score(scores)
    for target in range(scores.size):
        assert rank_of_target(scores, target) == int(np.where(order == target)[0][0]) + 1


# --- pessimistic rank of the correct item ------------------------------------------------------


def test_rank_of_correct_no_ties() -> None:
    scores = np.array([0.9, 0.5, 0.1, 0.7])
    assert [rank_of_correct(scores, i) for i in range(4)] == [1, 3, 4, 2]


def test_rank_of_correct_ties_at_top() -> None:
    scores = np.array([0.9, 0.9, 0.9, 0.1])
    # Every tied item is placed after the other two, whatever its index.
    assert [rank_of_correct(scores, i) for i in range(3)] == [3, 3, 3]
    assert rank_of_correct(scores, 3) == 4
    # The textbook rule would instead give index 0 rank 1.
    assert rank_of_target(scores, 0) == 1


def test_rank_of_correct_all_zero_scores() -> None:
    scores = np.zeros(1000)
    assert rank_of_correct(scores, 0) == 1000
    assert rank_of_correct(scores, 999) == 1000
    # A query with no signal (all scores equal) counts as a miss.
    assert recall_at_k([rank_of_correct(scores, 0)], 10) == 0.0


def test_rank_of_correct_single_candidate_and_errors() -> None:
    assert rank_of_correct(np.array([0.0]), 0) == 1
    with pytest.raises(IndexError):
        rank_of_correct(np.array([1.0, 2.0]), 2)
    with pytest.raises(ValueError):
        rank_of_correct(np.array([1.0, np.nan]), 0)


def test_ranks_of_correct_batch_matches_single() -> None:
    rng = np.random.default_rng(42)
    scores = rng.integers(0, 3, size=(20, 30)).astype(float)  # many ties
    correct = rng.integers(0, 30, size=20)
    expected = [rank_of_correct(row, int(c)) for row, c in zip(scores, correct, strict=True)]
    assert ranks_of_correct_batch(scores, correct).tolist() == expected
    with pytest.raises(ValueError):
        ranks_of_correct_batch(scores, correct[:5])


# --- paired bootstrap --------------------------------------------------------------------------


def test_bootstrap_deterministic_with_seed() -> None:
    rng = np.random.default_rng(0)
    a = rng.random(200)
    b = rng.random(200)
    r1 = paired_bootstrap_ci(a, b, n_resamples=1000, seed=42)
    r2 = paired_bootstrap_ci(a, b, n_resamples=1000, seed=42)
    assert r1 == r2
    assert r1.ci_low < r1.observed_diff < r1.ci_high
    assert r1.observed_diff == pytest.approx(a.mean() - b.mean())
    r3 = paired_bootstrap_ci(a, b, n_resamples=1000, seed=7)
    assert (r3.ci_low, r3.ci_high) != (r1.ci_low, r1.ci_high)


def test_bootstrap_independent_of_chunk_size() -> None:
    rng = np.random.default_rng(1)
    a, b = rng.random(50), rng.random(50)
    r1 = paired_bootstrap_ci(a, b, n_resamples=300, chunk_size=7)
    r2 = paired_bootstrap_ci(a, b, n_resamples=300, chunk_size=300)
    assert (r1.ci_low, r1.ci_high) == (r2.ci_low, r2.ci_high)


def test_bootstrap_constant_difference_gives_point_ci() -> None:
    # Every query differs by exactly 0.25, so every resample has mean difference 0.25.
    a = np.array([0.5, 1.0, 0.25, 0.75])
    r = paired_bootstrap_ci(a, a - 0.25)
    assert r.observed_diff == pytest.approx(0.25)
    assert r.ci_low == pytest.approx(0.25) and r.ci_high == pytest.approx(0.25)
    zero = paired_bootstrap_ci(a, a)
    assert (zero.observed_diff, zero.ci_low, zero.ci_high) == (0.0, 0.0, 0.0)


def test_bootstrap_rejects_mismatched_lengths() -> None:
    with pytest.raises(ValueError):
        paired_bootstrap_ci([1.0, 0.0], [1.0])


# --- McNemar -----------------------------------------------------------------------------------


def _pairs(n_both: int, n_a_only: int, n_b_only: int, n_neither: int):
    a = [True] * n_both + [True] * n_a_only + [False] * n_b_only + [False] * n_neither
    b = [True] * n_both + [False] * n_a_only + [True] * n_b_only + [False] * n_neither
    return a, b


def test_mcnemar_hand_checked() -> None:
    # b = 1, c = 5, n = 6: P(X <= 1) = (1 + 6) / 64, p = 2 * 7/64 = 14/64. Concordant pairs ignored.
    a, b = _pairs(n_both=10, n_a_only=1, n_b_only=5, n_neither=4)
    r = mcnemar_exact(a, b)
    assert (r.b, r.c) == (1, 5)
    assert r.p_value == pytest.approx(14 / 64)
    # Symmetric in the two systems.
    assert mcnemar_exact(b, a).p_value == pytest.approx(14 / 64)


def test_mcnemar_extreme_and_balanced() -> None:
    assert mcnemar_exact(*_pairs(0, 0, 6, 0)).p_value == pytest.approx(2 / 64)
    assert mcnemar_exact(*_pairs(0, 3, 3, 0)).p_value == 1.0  # 2 * 42/64 > 1 -> capped
    assert mcnemar_exact(*_pairs(5, 0, 0, 5)).p_value == 1.0  # no discordant pairs


# --- RRF ---------------------------------------------------------------------------------------


def test_rrf_missing_document_contributes_nothing() -> None:
    scores = rrf_scores([[10, 20], [20]], c=0)
    assert scores == {10: 1.0, 20: 0.5 + 1.0}


def test_rrf_ties_broken_by_doc_id_regardless_of_input_order() -> None:
    # Doc 3 is (rank 1, rank 2), doc 1 is (rank 2, rank 1): exactly equal fused scores.
    assert [d for d, _ in rrf_fuse([[3, 1], [1, 3]], c=60)] == [1, 3]
    assert [d for d, _ in rrf_fuse([[1, 3], [3, 1]], c=60)] == [1, 3]


def test_rrf_rejects_duplicates_and_negative_c() -> None:
    with pytest.raises(ValueError):
        rrf_scores([[1, 1]])
    with pytest.raises(ValueError):
        rrf_scores([[1]], c=-1)


def test_rrf_top_k() -> None:
    assert len(rrf_fuse([[1, 2, 3]], top_k=2)) == 2


# --- BM25 core ---------------------------------------------------------------------------------


def test_idf_variants() -> None:
    df = np.array([0, 1, 4])
    n = 4
    assert compute_idf(df, n, "robertson") == pytest.approx(
        [0.0, math.log(3.5 / 1.5), math.log(0.5 / 4.5)]
    )
    assert compute_idf(df, n, "lucene") == pytest.approx(
        [0.0, math.log(1 + 3.5 / 1.5), math.log(1 + 0.5 / 4.5)]
    )
    assert compute_idf(df, n, "atire") == pytest.approx([0.0, math.log(4.0), 0.0])
    with pytest.raises(ValueError):
        compute_idf(df, n, "unknown")


def test_bm25_b0_ignores_length_and_query_duplicates() -> None:
    # Doc 0: term 0 once (length 1). Doc 1: term 0 once + term 1 three times (length 4).
    tf = sp.csr_matrix(np.array([[1, 0], [1, 3]]))
    s = BM25Scorer(tf, k1=1.2, b=0.0, idf_variant="lucene")
    scores = s.score([0])
    assert scores[0] == pytest.approx(scores[1])  # b = 0: no length normalization
    assert s.score([0, 0]) == pytest.approx(scores)  # distinct query terms counted once
    assert s.score([0, 0], count_query_duplicates=True) == pytest.approx(2 * scores)
    assert s.params() == {"idf_variant": "lucene", "k1": 1.2, "b": 0.0}


def test_bm25_rejects_bad_params() -> None:
    tf = sp.csr_matrix(np.array([[1]]))
    with pytest.raises(ValueError):
        BM25Scorer(tf, b=1.5)
    with pytest.raises(ValueError):
        BM25Scorer(tf, k1=-1)
