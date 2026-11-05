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


CODE_DOCS = [
    "def read_json(self, path):\n    return json.load(open(path))",
    "def write_json(self, path, obj):\n    json.dump(obj, open(path, 'w'))",
    "def size(self):\n    return len(self.items)",
    "def clear(self):\n    self.items = []",
    "def load_yaml(path):\n    return yaml.safe_load(open(path))",
]
CODE_QUERIES = ["read json from a path", "return the size of self", "self self items", "xyz"]


def test_crosscheck_code_corpus_with_negative_idf() -> None:
    """Real-data style check: 'self', 'return', 'path' occur in > half the documents.

    atire matches exactly; lucene matches ours / (k1 + 1); robertson matches ours / (k1 + 1)
    only after clipping negative IDF to 0, which bm25s does by default (allow_negative=False).
    """
    from src.bm25_experiments import crosscheck_bm25s

    out = crosscheck_bm25s(CODE_DOCS, CODE_QUERIES, tokenizer="b")
    assert out["n_negative_robertson_idf_terms"] > 0
    v = out["variants"]
    for variant in ("robertson", "lucene", "atire"):
        assert v[variant]["max_abs_diff_vs_expected"] < 1e-5
    assert v["atire"]["max_abs_diff_vs_scaled_ours"] < 1e-5
    assert v["lucene"]["max_abs_diff_vs_scaled_ours"] < 1e-5
    assert v["robertson"]["n_queries_differing_vs_scaled_ours"] > 0  # clipping shows up
    assert out["n_queries_with_repeated_tokens"] == 1
