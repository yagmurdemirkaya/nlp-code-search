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
