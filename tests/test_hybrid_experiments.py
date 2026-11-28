"""Tests for the vectorized RRF (src/hybrid.py) and the Phase 7 hybrid runner."""

from __future__ import annotations

import numpy as np
import pytest

from src import hybrid_experiments as he
from src.hybrid import depth_lists, fuse_query, fused_rank_of


def brute_force_fused_ranks(score_rows: list[np.ndarray], depth: int, c: float) -> np.ndarray:
    """Reference: pessimistic input ranks, cut at depth, RRF, pessimistic fused rank."""
    n = score_rows[0].shape[0]
    fused = np.zeros(n)
    for s in score_rows:
        for j in range(n):
            r = int(np.count_nonzero(s >= s[j]))
            if r <= depth:
                fused[j] += 1.0 / (c + r)
    return np.array([int(np.count_nonzero(fused >= fused[t])) for t in range(n)])


@pytest.mark.parametrize("seed", range(40))
def test_fusion_matches_brute_force_with_many_ties(seed: int) -> None:
    rng = np.random.default_rng(seed)
    n = int(rng.integers(3, 30))
    depth = int(rng.integers(1, 10))
    c = float(rng.choice([0, 2, 10, 60]))
    rows = [rng.integers(0, 4, size=n).astype(float) for _ in range(2)]
    lists = [depth_lists(r[None, :], depth) for r in rows]
    docs, fused = fuse_query([(cand[0], rank[0]) for cand, rank in lists], c, depth)
    got = np.array([fused_rank_of(docs, fused, t, n) for t in range(n)])
    np.testing.assert_array_equal(got, brute_force_fused_ranks(rows, depth, c))


def test_depth_lists_shares_worst_rank_and_drops_straddling_ties() -> None:
    scores = np.array([[0.9, 0.5, 0.5, 0.5, 0.1]])
    cand, rank = depth_lists(scores, depth=2)
    kept = {int(d): int(r) for d, r in zip(cand[0], rank[0], strict=True) if r <= 2}
    assert kept == {0: 1}  # the three-way tie has pessimistic rank 4 > depth: left out


def test_unlisted_correct_document_gets_pool_size() -> None:
    docs, fused = np.array([0, 1]), np.array([0.5, 0.3])
    assert fused_rank_of(docs, fused, target=7, n_docs=10) == 10
    assert fused_rank_of(docs, fused, target=1, n_docs=10) == 2


def test_list_rank_of_correct() -> None:
    cand = np.array([[3, 1, 2], [0, 2, 1]])
    rank = np.array([[1, 2, 5], [1, 1, 3]])
    got = he.list_rank_of_correct(cand, rank, np.array([2, 2]), depth=4)
    np.testing.assert_array_equal(got, [0, 1])  # rank 5 > depth -> not in the list


def test_frozen_inputs_and_rules() -> None:
    assert he.INPUTS == ("bm25_c", "minilm")
    assert he.DEPTH == 100
    assert he.C_GRID == (2, 10, 60)
    assert he.CHOSEN_C == 2  # Decisions log 2026-11-28 (valid only)


def test_test_split_requires_flag(monkeypatch: pytest.MonkeyPatch) -> None:
    called = []
    monkeypatch.setattr(he, "run_valid", lambda: called.append("valid"))
    monkeypatch.setattr(he, "run_test", lambda: called.append("test"))
    he.main([])
    he.main(["--final-test-run"])
    assert called == ["valid", "test"]


def test_run_test_refuses_without_chosen_c(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(he, "CHOSEN_C", None)
    with pytest.raises(SystemExit):
        he.run_test()
