"""Retrieval metrics and paired statistics.

Conventions (CLAUDE.md §3, rules 5-6):

* Ranks are 1-based. A query whose correct document is not in the top k gets reciprocal rank 0
  and Recall@k hit 0, and it stays in the average (no query is ever dropped).
* "Per-query ranks" are the 1-based rank of the single correct document for each query.
  ``np.inf`` means "not retrieved at all" (e.g. a truncated candidate list).
* Two tie rules exist, for different purposes:

  - **Pessimistic (all real experiments):** :func:`rank_of_correct` and
    :func:`ranks_of_correct_batch`. The correct item's rank is 1 + the number of *other*
    candidates whose score is >= its score, so every tie counts against the system. A method
    cannot gain from lucky index order or from giving many candidates the same score
    (e.g. many BM25 scores of 0).
  - **Lower index first (textbook Ch. 16 example only):** :func:`rank_by_score` and
    :func:`rank_of_target` break ties in favor of the lower document index (stable order),
    because the book uses that rule for its worked example. The two functions always agree
    with each other. Do not use them for reported experiment ranks.

Graded-relevance helpers (:func:`recall_at_k_graded`, :func:`ndcg_at_k`) work on a full ranking
plus a ``{doc_id: grade}`` mapping; a document is relevant when its grade is >= 1.
nDCG uses gain ``2**g - 1`` and discount ``1 / log2(i + 1)`` for 1-based position ``i``.
"""

from __future__ import annotations

import json
from collections.abc import Callable, Hashable, Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import numpy as np
from scipy.stats import binom

# --------------------------------------------------------------------------------------------
# Ranking helpers
# --------------------------------------------------------------------------------------------


def rank_by_score(scores: np.ndarray) -> np.ndarray:
    """Return document indices sorted by descending score; ties go to the lower index.

    This is the textbook Ch. 16 tie rule. It is fine for producing a displayed ranking, but the
    rank of the correct item in experiments must come from :func:`rank_of_correct`.

    Args:
        scores: 1-D array of scores, one per document.

    Returns:
        Integer array of document indices, best first.
    """
    scores = np.asarray(scores)
    if scores.ndim != 1:
        raise ValueError("scores must be 1-D")
    # A stable sort on the negated scores keeps equal scores in index order.
    return np.argsort(-scores, kind="stable")


def rank_of_correct(scores: np.ndarray, correct_idx: int) -> int:
    """Return the 1-based rank of the correct candidate under the **pessimistic** tie rule.

    rank = 1 + #{j != correct_idx : scores[j] >= scores[correct_idx]}

    So the correct item is placed after every candidate that ties with it. This is the rule for
    all reported experiment ranks (CLAUDE.md Decisions log, 2026-11-05). O(n), no sorting.

    Examples: scores [0.9, 0.5, 0.1], correct 1 -> 2 (no ties); [0.9, 0.9, 0.9, 0.1], correct 0
    -> 3 (tie at top); all-zero scores over n candidates -> n.

    Raises:
        ValueError: if ``scores`` is not 1-D or contains NaN.
        IndexError: if ``correct_idx`` is out of range.
    """
    scores = np.asarray(scores)
    if scores.ndim != 1:
        raise ValueError("scores must be 1-D")
    if not 0 <= correct_idx < scores.shape[0]:
        raise IndexError("correct_idx out of range")
    if np.isnan(scores).any():
        raise ValueError("scores contain NaN")
    # count_nonzero(scores >= s) includes the correct item itself, which supplies the "1 +".
    return int(np.count_nonzero(scores >= scores[correct_idx]))


def ranks_of_correct_batch(scores: np.ndarray, correct_idx: np.ndarray) -> np.ndarray:
    """Pessimistic ranks for a chunk of queries (row-wise :func:`rank_of_correct`).

    Args:
        scores: shape (n_queries, n_candidates), one score row per query.
        correct_idx: shape (n_queries,), column of the correct candidate in each row.

    Returns:
        Integer array of shape (n_queries,) with 1-based ranks.
    """
    scores = np.asarray(scores)
    idx = np.asarray(correct_idx, dtype=np.int64)
    if scores.ndim != 2 or idx.shape != (scores.shape[0],):
        raise ValueError("scores must be 2-D and correct_idx must have one entry per row")
    if (idx < 0).any() or (idx >= scores.shape[1]).any():
        raise IndexError("correct_idx out of range")
    if np.isnan(scores).any():
        raise ValueError("scores contain NaN")
    correct = scores[np.arange(scores.shape[0]), idx][:, None]
    return np.count_nonzero(scores >= correct, axis=1).astype(np.int64)


def rank_of_target(scores: np.ndarray, target: int) -> int:
    """Return the 1-based rank of ``target`` under the :func:`rank_by_score` tie rule.

    **Textbook example only**: ties go to the lower document index. For experiment ranks use
    :func:`rank_of_correct` (pessimistic). Computed in O(n) without sorting:
    1 + (#docs scoring higher) + (#docs with an equal score and a lower index).
    """
    scores = np.asarray(scores)
    if not 0 <= target < scores.shape[0]:
        raise IndexError("target out of range")
    s = scores[target]
    higher = int(np.count_nonzero(scores > s))
    tied_before = int(np.count_nonzero(scores[:target] == s))
    return 1 + higher + tied_before


# --------------------------------------------------------------------------------------------
# Single-answer metrics from per-query ranks
# --------------------------------------------------------------------------------------------


def _validate_ranks(ranks: Sequence[float] | np.ndarray) -> np.ndarray:
    arr = np.asarray(ranks, dtype=float)
    if arr.ndim != 1 or arr.size == 0:
        raise ValueError("ranks must be a non-empty 1-D sequence")
    if np.isnan(arr).any() or (arr < 1).any():
        raise ValueError("ranks must be 1-based (>= 1); use np.inf for 'not retrieved'")
    finite = arr[np.isfinite(arr)]
    if not np.all(finite == np.floor(finite)):
        raise ValueError("ranks must be integers (or np.inf)")
    return arr


def _validate_k(k: int) -> None:
    if k < 1:
        raise ValueError("k must be >= 1")


def reciprocal_ranks(ranks: Sequence[float] | np.ndarray, k: int) -> np.ndarray:
    """Per-query reciprocal rank cut off at k: ``1/rank`` if ``rank <= k`` else 0."""
    _validate_k(k)
    arr = _validate_ranks(ranks)
    return np.where(arr <= k, 1.0 / arr, 0.0)


def hits_at_k(ranks: Sequence[float] | np.ndarray, k: int) -> np.ndarray:
    """Per-query boolean hit: True if the correct document is in the top k."""
    _validate_k(k)
    return _validate_ranks(ranks) <= k


def mrr_at_k(ranks: Sequence[float] | np.ndarray, k: int) -> float:
    """Mean reciprocal rank at k over all queries (misses count as 0)."""
    return float(reciprocal_ranks(ranks, k).mean())


def recall_at_k(ranks: Sequence[float] | np.ndarray, k: int) -> float:
    """Recall@k with one correct document per query = fraction of queries with rank <= k."""
    return float(hits_at_k(ranks, k).mean())


def ndcg_at_k_from_ranks(ranks: Sequence[float] | np.ndarray, k: int) -> np.ndarray:
    """Per-query nDCG@k for a single relevant document of binary grade 1.

    With one relevant document IDCG = 1, so nDCG = ``1 / log2(rank + 1)`` if rank <= k else 0.
    """
    _validate_k(k)
    arr = _validate_ranks(ranks)
    out = np.zeros_like(arr)
    mask = arr <= k
    out[mask] = 1.0 / np.log2(arr[mask] + 1.0)
    return out


def retrieval_metrics(
    ranks: Sequence[float] | np.ndarray,
    recall_ks: Sequence[int] = (1, 5, 10),
    mrr_k: int = 10,
) -> dict[str, float]:
    """Standard project metric set: ``MRR@mrr_k`` and ``Recall@k`` for each k in recall_ks."""
    out = {f"MRR@{mrr_k}": mrr_at_k(ranks, mrr_k)}
    for k in recall_ks:
        out[f"Recall@{k}"] = recall_at_k(ranks, k)
    return out


# --------------------------------------------------------------------------------------------
# Graded-relevance metrics for a single ranking
# --------------------------------------------------------------------------------------------


def recall_at_k_graded(
    ranking: Sequence[Hashable], grades: Mapping[Hashable, float], k: int
) -> float:
    """Fraction of relevant documents (grade >= 1) that appear in the top k of ``ranking``.

    Returns 0.0 if there are no relevant documents.
    """
    _validate_k(k)
    relevant = {d for d, g in grades.items() if g >= 1}
    if not relevant:
        return 0.0
    found = sum(1 for d in list(ranking)[:k] if d in relevant)
    return found / len(relevant)


def dcg(gains_in_rank_order: Sequence[float], k: int) -> float:
    """DCG@k for grades listed in rank order: sum of ``(2**g - 1) / log2(i + 1)``, i 1-based."""
    _validate_k(k)
    g = np.asarray(list(gains_in_rank_order)[:k], dtype=float)
    if g.size == 0:
        return 0.0
    positions = np.arange(1, g.size + 1, dtype=float)
    return float(np.sum((2.0**g - 1.0) / np.log2(positions + 1.0)))


def idcg_at_k(grades: Mapping[Hashable, float], k: int) -> float:
    """Ideal DCG@k: DCG of all grades sorted in descending order."""
    return dcg(sorted(grades.values(), reverse=True), k)


def ndcg_at_k(ranking: Sequence[Hashable], grades: Mapping[Hashable, float], k: int) -> float:
    """nDCG@k = DCG@k / IDCG@k. Documents missing from ``grades`` have grade 0.

    Returns 0.0 when IDCG is 0 (no document has a positive grade).
    """
    ideal = idcg_at_k(grades, k)
    if ideal == 0.0:
        return 0.0
    return dcg([grades.get(d, 0.0) for d in list(ranking)[:k]], k) / ideal


# --------------------------------------------------------------------------------------------
# Paired statistics
# --------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class BootstrapResult:
    """Paired bootstrap result for ``mean(a) - mean(b)``."""

    observed_diff: float
    ci_low: float
    ci_high: float
    n_queries: int
    n_resamples: int
    seed: int
    confidence: float


def paired_bootstrap_ci(
    a: Sequence[float] | np.ndarray,
    b: Sequence[float] | np.ndarray,
    n_resamples: int = 1000,
    seed: int = 42,
    confidence: float = 0.95,
    statistic: Callable[[np.ndarray], np.ndarray] | None = None,
    chunk_size: int = 100,
) -> BootstrapResult:
    """Paired bootstrap percentile CI for the difference of a per-query metric (a - b).

    Queries are resampled with replacement (the same resampled indices are applied to both
    systems, which is what makes it paired). The CI is the percentile interval of the resampled
    differences. Resamples are drawn in chunks to bound memory; the drawn indices do not depend
    on ``chunk_size`` because each chunk draws consecutive values from the same generator.

    Args:
        a, b: per-query metric values for systems A and B (same queries, same order).
        n_resamples: number of bootstrap resamples (project default 1,000).
        seed: seed for ``numpy.random.default_rng`` (project default 42).
        confidence: two-sided confidence level.
        statistic: maps a 2-D array (resamples x queries) to one value per row; default mean.
        chunk_size: resamples drawn per chunk.
    """
    a_arr = np.asarray(a, dtype=float)
    b_arr = np.asarray(b, dtype=float)
    if a_arr.shape != b_arr.shape or a_arr.ndim != 1 or a_arr.size == 0:
        raise ValueError("a and b must be non-empty 1-D arrays of the same length")
    if not 0 < confidence < 1:
        raise ValueError("confidence must be in (0, 1)")
    if n_resamples < 1 or chunk_size < 1:
        raise ValueError("n_resamples and chunk_size must be >= 1")
    stat = statistic if statistic is not None else (lambda x: x.mean(axis=1))

    diff = a_arr - b_arr
    n = diff.size
    rng = np.random.default_rng(seed)
    boot = np.empty(n_resamples, dtype=float)
    for start in range(0, n_resamples, chunk_size):
        stop = min(start + chunk_size, n_resamples)
        idx = rng.integers(0, n, size=(stop - start, n))
        boot[start:stop] = stat(diff[idx])

    alpha = 1.0 - confidence
    low, high = np.quantile(boot, [alpha / 2, 1 - alpha / 2])
    return BootstrapResult(
        observed_diff=float(stat(diff[None, :])[0]),
        ci_low=float(low),
        ci_high=float(high),
        n_queries=n,
        n_resamples=n_resamples,
        seed=seed,
        confidence=confidence,
    )


@dataclass(frozen=True)
class McNemarResult:
    """Exact McNemar test on paired binary outcomes.

    ``b`` = queries where A hits and B misses; ``c`` = queries where A misses and B hits.
    """

    b: int
    c: int
    p_value: float


def mcnemar_exact(
    hits_a: Sequence[bool] | np.ndarray, hits_b: Sequence[bool] | np.ndarray
) -> McNemarResult:
    """Exact (binomial) two-sided McNemar test on paired hits.

    Under H0 the discordant pairs split 50/50, so ``min(b, c) ~ Binomial(b + c, 0.5)`` and
    ``p = min(1, 2 * P(X <= min(b, c)))``. If there are no discordant pairs, p = 1.
    """
    a_arr = np.asarray(hits_a, dtype=bool)
    b_arr = np.asarray(hits_b, dtype=bool)
    if a_arr.shape != b_arr.shape or a_arr.ndim != 1:
        raise ValueError("hits_a and hits_b must be 1-D arrays of the same length")
    b = int(np.count_nonzero(a_arr & ~b_arr))
    c = int(np.count_nonzero(~a_arr & b_arr))
    n = b + c
    if n == 0:
        return McNemarResult(b=b, c=c, p_value=1.0)
    p = min(1.0, 2.0 * float(binom.cdf(min(b, c), n, 0.5)))
    return McNemarResult(b=b, c=c, p_value=p)


# --------------------------------------------------------------------------------------------
# Result files (CLAUDE.md §3 rule 12)
# --------------------------------------------------------------------------------------------

RESULTS_DIR = Path(__file__).resolve().parent.parent / "results"


def timestamp() -> str:
    """Local time as ``YYYYmmdd_HHMMSS``, the prefix of every results file name."""
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def dumps_result(payload: Mapping[str, object]) -> str:
    """JSON text for a result: metadata indented, each ``per_query`` array on one line.

    Per-query arrays (ids, ranks) have one entry per query, so writing them one value per line
    would make files several times larger and hard to read.
    """
    head = {k: v for k, v in payload.items() if k != "per_query"}
    text = json.dumps(head, indent=2, ensure_ascii=False)
    per_query = payload.get("per_query")
    if per_query is None:
        return text + "\n"
    if not isinstance(per_query, Mapping):
        raise TypeError("per_query must be a mapping of name -> list")
    lines = [
        f"    {json.dumps(k)}: {json.dumps(v, separators=(',', ':'), ensure_ascii=False)}"
        for k, v in per_query.items()
    ]
    prefix = text[:-2] + ",\n" if head else "{\n"  # drop the closing "\n}" of the head object
    return prefix + '  "per_query": {\n' + ",\n".join(lines) + "\n  }\n}\n"


def write_result(name: str, payload: Mapping[str, object], ts: str | None = None) -> Path:
    """Write ``results/<ts>_<name>.json`` and return its path; never overwrites a file."""
    path = RESULTS_DIR / f"{ts or timestamp()}_{name}.json"
    path.parent.mkdir(exist_ok=True)
    with path.open("x", encoding="utf-8") as fh:  # "x": fail if the file already exists
        fh.write(dumps_result(payload))
    return path
