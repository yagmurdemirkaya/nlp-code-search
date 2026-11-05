"""Cross-check of our BM25 core against `bm25s` on the textbook corpus.

Finding (bm25s 0.3.16): its "robertson" and "lucene" methods omit the (k1 + 1) factor in the
term-frequency numerator, so their scores equal ours divided by (k1 + 1). This is a constant
positive scale factor and does not change rankings. Its "atire" method includes the factor and
matches ours exactly.
"""

import numpy as np
import pytest
import scipy.sparse as sp

bm25s = pytest.importorskip("bm25s")

from src.bm25_search import BM25Scorer  # noqa: E402
from tests.test_textbook import DOCS, QUERY, preprocess  # noqa: E402

K1, B = 1.2, 0.75


def _our_scores(variant: str) -> np.ndarray:
    toks = [preprocess(d) for d in DOCS]
    vocab: dict[str, int] = {}
    for doc in toks:
        for t in doc:
            vocab.setdefault(t, len(vocab))
    rows = [i for i, doc in enumerate(toks) for _ in doc]
    cols = [vocab[t] for doc in toks for t in doc]
    tf = sp.csr_matrix((np.ones(len(rows)), (rows, cols)), shape=(len(DOCS), len(vocab)))
    scorer = BM25Scorer(tf, k1=K1, b=B, idf_variant=variant)
    return scorer.score([vocab[t] for t in preprocess(QUERY)])


def _bm25s_scores(method: str) -> np.ndarray:
    retriever = bm25s.BM25(method=method, k1=K1, b=B)
    retriever.index([preprocess(d) for d in DOCS], show_progress=False)
    return np.asarray(retriever.get_scores(preprocess(QUERY)), dtype=float)


@pytest.mark.parametrize(
    ("variant", "scale"), [("robertson", 1 / (K1 + 1)), ("lucene", 1 / (K1 + 1)), ("atire", 1.0)]
)
def test_matches_bm25s_up_to_constant(variant: str, scale: float) -> None:
    ours = _our_scores(variant)
    theirs = _bm25s_scores(variant)
    assert theirs == pytest.approx(ours * scale, abs=1e-5)  # bm25s computes in float32
