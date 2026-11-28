"""Hybrid retrieval by reciprocal rank fusion (RRF) of BM25 and dense rankings.

RRF (Cormack, Clarke & Büttcher, 2009) scores each document ``d`` as

    RRF(d) = sum over input rankings r that contain d of 1 / (c + rank_r(d))

with 1-based ranks and a constant ``c`` (60 in the original paper; the textbook example uses 2).

Missing documents
    A document that does not appear in a ranking contributes **nothing** (0) from that ranking.
    No rank is imputed for it. So with truncated lists (e.g. each system's top 100), a document
    found by only one system is scored from that system alone. Pass full rankings if every
    document should receive a contribution from every system.

Ties
    Fused scores are compared exactly as floats. Documents with equal fused scores are ordered by
    ascending document id (ids must therefore be mutually comparable, e.g. all ints), which makes
    the output deterministic and independent of input-list order. This matches the "lower doc
    number first" tie rule used for BM25 in :mod:`src.evaluate`.
"""

from __future__ import annotations

from collections.abc import Hashable, Sequence

import numpy as np


def rrf_scores(rankings: Sequence[Sequence[Hashable]], c: float = 60.0) -> dict[Hashable, float]:
    """Return the RRF score of every document that appears in at least one ranking.

    Args:
        rankings: each ranking is a sequence of document ids, best first (position 0 = rank 1).
            A ranking must not contain the same document twice.
        c: RRF constant, must be >= 0.

    Returns:
        Mapping from document id to fused score.
    """
    if c < 0:
        raise ValueError("c must be >= 0")
    scores: dict[Hashable, float] = {}
    for ranking in rankings:
        ranking = list(ranking)
        if len(set(ranking)) != len(ranking):
            raise ValueError("a ranking contains a duplicate document id")
        for position, doc in enumerate(ranking, start=1):
            scores[doc] = scores.get(doc, 0.0) + 1.0 / (c + position)
    return scores


def rrf_fuse(
    rankings: Sequence[Sequence[Hashable]], c: float = 60.0, top_k: int | None = None
) -> list[tuple[Hashable, float]]:
    """Fuse rankings with RRF and return ``(doc_id, score)`` pairs, best first.

    Sort key: descending fused score, then ascending document id (see module docstring).

    Args:
        rankings: input rankings, best first.
        c: RRF constant.
        top_k: if given, return only the first ``top_k`` fused results.
    """
    scores = rrf_scores(rankings, c=c)
    fused = sorted(scores.items(), key=lambda item: (-item[1], item[0]))
    return fused if top_k is None else fused[:top_k]


# --------------------------------------------------------------------------------------------
# Vectorized RRF for experiments (Phase 7): depth-cut input lists, pessimistic ties
# --------------------------------------------------------------------------------------------
#
# Experiment rule (fixed before running, CLAUDE.md Decisions log 2026-11-28):
#   * each input list holds the documents whose pessimistic rank in that system is <= depth
#     (rank = 1 + #other candidates with score >= the document's score), and each listed
#     document contributes 1 / (c + that rank); tied documents therefore share the worst rank
#     of their tie group, and a tie group straddling the cut is left out entirely;
#   * a document missing from a list contributes 0 from that list;
#   * the fused rank of the correct document is pessimistic as well: 1 + #other documents with
#     fused score >= its fused score (documents in no list have fused score 0).


def depth_lists(scores: np.ndarray, depth: int) -> tuple[np.ndarray, np.ndarray]:
    """Per row of ``scores`` (n_queries, n_docs): candidate columns and pessimistic ranks.

    Returns ``(cand, rank)`` of shape (n_queries, min(depth + 1, n_docs)). Entries with
    ``rank > depth`` are not part of the list (callers mask them). Correctness: every document
    outside the ``depth + 1`` best has a score <= the smallest kept score, so the counts are
    exact for every candidate whose rank is <= depth.
    """
    scores = np.asarray(scores)
    if scores.ndim != 2:
        raise ValueError("scores must be 2-D")
    if depth < 1:
        raise ValueError("depth must be >= 1")
    if np.isnan(scores).any():
        raise ValueError("scores contain NaN")
    n_docs = scores.shape[1]
    k = min(depth + 1, n_docs)
    if k == n_docs:
        cand = np.broadcast_to(np.arange(n_docs), scores.shape).copy()
    else:
        cand = np.argpartition(-scores, k - 1, axis=1)[:, :k]
    vals = np.take_along_axis(scores, cand, axis=1)
    rank = (vals[:, None, :] >= vals[:, :, None]).sum(axis=2)
    return cand, rank


def fuse_query(
    lists: Sequence[tuple[np.ndarray, np.ndarray]], c: float, depth: int
) -> tuple[np.ndarray, np.ndarray]:
    """RRF of one query's input lists ``[(cand, rank), ...]`` (rows of :func:`depth_lists`).

    Returns ``(docs, fused)``: the distinct listed documents (ascending) and their fused
    scores. Unlisted documents have fused score 0.
    """
    if c < 0:
        raise ValueError("c must be >= 0")
    docs_parts, contrib_parts = [], []
    for cand, rank in lists:
        keep = rank <= depth
        docs_parts.append(np.asarray(cand)[keep])
        contrib_parts.append(1.0 / (c + np.asarray(rank, dtype=np.float64)[keep]))
    docs_all = np.concatenate(docs_parts)
    contrib = np.concatenate(contrib_parts)
    docs, inverse = np.unique(docs_all, return_inverse=True)
    fused = np.zeros(docs.shape[0], dtype=np.float64)
    np.add.at(fused, inverse, contrib)
    return docs, fused


def fused_rank_of(docs: np.ndarray, fused: np.ndarray, target: int, n_docs: int) -> int:
    """Pessimistic 1-based fused rank of ``target`` among ``n_docs`` documents."""
    hit = np.flatnonzero(docs == target)
    if hit.size == 0:  # fused score 0: ties with every other unlisted document
        return int(n_docs)
    return int(np.count_nonzero(fused >= fused[hit[0]]))
