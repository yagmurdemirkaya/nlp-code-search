"""Transparent BM25 implementation with numpy/scipy.sparse, cross-checked against `bm25s`.

Every result states its IDF variant and k1/b. Textbook reference: IDF = ln((N - n + 0.5)/(n + 0.5)),
k1 = 1.2, b = 0.75.

This module currently holds only the scoring core. Input is a sparse term-frequency matrix
``tf`` of shape (n_docs, n_terms) where ``tf[d, t]`` is the count of term t in document d;
building it from text (tokenization variants a/b/c) is done elsewhere.

Scoring:

    score(q, d) = sum over distinct query terms t of
                  IDF(t) * tf(t, d) * (k1 + 1) / (tf(t, d) + k1 * (1 - b + b * |d| / avgdl))

``|d|`` is the document length in tokens (row sum of ``tf``), ``avgdl`` its mean over the
collection.

Query terms: each **distinct** query term is counted once, so a repeated query term adds no extra
weight. This is the textbook form (Ch. 16, §16.4.1: the sum runs over the terms of the query)
and the project decision for all experiments (CLAUDE.md Decisions log, 2026-11-05).
``count_query_duplicates=True`` (multiply by the query term count) exists only for comparison
with libraries and is not used for reported results.

IDF variants (N = number of documents, n = document frequency of the term):

* ``"robertson"`` (textbook reference): ln((N - n + 0.5) / (n + 0.5)). Can be negative for terms
  in more than half of the documents; no clipping is applied.
* ``"lucene"``: ln(1 + (N - n + 0.5) / (n + 0.5)); always positive.
* ``"atire"``: ln(N / n).

Terms with n = 0 never match a document, so their IDF is set to 0 in every variant.

Cross-check (tests/test_bm25_crosscheck.py): bm25s 0.3.16 "robertson" and "lucene" omit the
(k1 + 1) numerator factor, so their scores are ours / (k1 + 1) (same ranking); "atire" matches
exactly.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field

import numpy as np
import scipy.sparse as sp

IDF_VARIANTS = ("robertson", "lucene", "atire")


def compute_idf(doc_freq: np.ndarray, n_docs: int, variant: str = "robertson") -> np.ndarray:
    """Return the IDF of each term for the given variant (see module docstring)."""
    df = np.asarray(doc_freq, dtype=float)
    if n_docs < 1:
        raise ValueError("n_docs must be >= 1")
    if (df < 0).any() or (df > n_docs).any():
        raise ValueError("document frequencies must lie in [0, n_docs]")
    idf = np.zeros_like(df)
    seen = df > 0
    n = df[seen]
    if variant == "robertson":
        idf[seen] = np.log((n_docs - n + 0.5) / (n + 0.5))
    elif variant == "lucene":
        idf[seen] = np.log1p((n_docs - n + 0.5) / (n + 0.5))
    elif variant == "atire":
        idf[seen] = np.log(n_docs / n)
    else:
        raise ValueError(f"unknown IDF variant {variant!r}; choose from {IDF_VARIANTS}")
    return idf


@dataclass
class BM25Scorer:
    """BM25 scoring core over a precomputed sparse term-frequency matrix.

    On construction the full per-(document, term) BM25 weight matrix is precomputed, so scoring a
    query is a sparse matrix-vector product.

    Attributes:
        tf: term-frequency matrix, shape (n_docs, n_terms).
        k1: term-frequency saturation parameter (>= 0).
        b: length-normalization parameter in [0, 1].
        idf_variant: one of :data:`IDF_VARIANTS`.
    """

    tf: sp.spmatrix | sp.sparray
    k1: float = 1.2
    b: float = 0.75
    idf_variant: str = "robertson"
    doc_len: np.ndarray = field(init=False, repr=False)
    avgdl: float = field(init=False)
    doc_freq: np.ndarray = field(init=False, repr=False)
    idf: np.ndarray = field(init=False, repr=False)
    weights: sp.csr_matrix = field(init=False, repr=False)

    def __post_init__(self) -> None:
        if self.k1 < 0:
            raise ValueError("k1 must be >= 0")
        if not 0.0 <= self.b <= 1.0:
            raise ValueError("b must be in [0, 1]")
        tf = sp.csr_matrix(self.tf, dtype=np.float64)
        tf.eliminate_zeros()
        if tf.nnz and tf.data.min() < 0:
            raise ValueError("term frequencies must be non-negative")
        n_docs = tf.shape[0]
        if n_docs == 0:
            raise ValueError("tf must contain at least one document")
        self.tf = tf
        self.doc_len = np.asarray(tf.sum(axis=1)).ravel()
        self.avgdl = float(self.doc_len.mean())
        if self.avgdl == 0.0:
            raise ValueError("all documents are empty")
        self.doc_freq = np.diff(tf.tocsc().indptr).astype(float)
        self.idf = compute_idf(self.doc_freq, n_docs, self.idf_variant)

        # Per-document length normalizer K_d = k1 * (1 - b + b * |d| / avgdl), broadcast to the
        # non-zeros of each row.
        norm = self.k1 * (1.0 - self.b + self.b * self.doc_len / self.avgdl)
        row_of_nnz = np.repeat(np.arange(n_docs), np.diff(tf.indptr))
        f = tf.data
        data = self.idf[tf.indices] * f * (self.k1 + 1.0) / (f + norm[row_of_nnz])
        self.weights = sp.csr_matrix((data, tf.indices.copy(), tf.indptr.copy()), shape=tf.shape)

    @property
    def n_docs(self) -> int:
        return self.weights.shape[0]

    @property
    def n_terms(self) -> int:
        return self.weights.shape[1]

    def query_vector(
        self, query_term_ids: Sequence[int], count_query_duplicates: bool = False
    ) -> np.ndarray:
        """Turn a list of query term ids into a dense query-weight vector of length n_terms.

        Out-of-vocabulary terms must be dropped by the caller (ids must be in [0, n_terms)).
        """
        ids = np.asarray(query_term_ids, dtype=np.int64)
        if ids.size and (ids.min() < 0 or ids.max() >= self.n_terms):
            raise IndexError("query term id out of range")
        q = np.zeros(self.n_terms, dtype=np.float64)
        if count_query_duplicates:
            np.add.at(q, ids, 1.0)
        else:
            q[np.unique(ids)] = 1.0
        return q

    def score(
        self, query_term_ids: Sequence[int], count_query_duplicates: bool = False
    ) -> np.ndarray:
        """BM25 score of every document for one query; returns an array of length n_docs."""
        q = self.query_vector(query_term_ids, count_query_duplicates)
        return np.asarray(self.weights @ q).ravel()

    def score_batch(self, query_matrix: sp.spmatrix | sp.sparray | np.ndarray) -> np.ndarray:
        """Score many queries at once.

        Args:
            query_matrix: shape (n_queries, n_terms), query term weights (e.g. 0/1 per term).

        Returns:
            Dense array of shape (n_queries, n_docs). Callers should pass query chunks to bound
            memory (CLAUDE.md §3 rule 8).
        """
        qm = sp.csr_matrix(query_matrix, dtype=np.float64)
        if qm.shape[1] != self.n_terms:
            raise ValueError("query_matrix has the wrong number of columns")
        return np.asarray((qm @ self.weights.T).toarray())

    def params(self) -> dict[str, object]:
        """Parameters to record in result files (CLAUDE.md §3 rule 9)."""
        return {"idf_variant": self.idf_variant, "k1": self.k1, "b": self.b}
