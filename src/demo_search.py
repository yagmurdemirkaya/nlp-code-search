"""Search backend of the Streamlit demo (app/demo.py; CLAUDE.md §5 rule 12, Phase 10).

For one free-text query it returns the top-10 functions of three frozen methods side by side:

* BM25: tokenization (c), robertson IDF, k1 = 1.5, b = 1.0 (``FROZEN["bm25_c"]``);
* MiniLM: all-MiniLM-L6-v2 at the pinned revision, max length 128 (``FROZEN["minilm"]``);
* hybrid: RRF of the two, c = ``CHOSEN_C`` (2), each input list cut at depth ``DEPTH`` (100)
  by pessimistic rank, exactly as in Phase 7 (:mod:`src.hybrid`).

The candidate pool is the **valid** full pool (19,791 functions). The test split is reserved for
FINAL TEST RUNs (CLAUDE.md §2), so the demo never loads it. Nothing is evaluated here: the demo
computes no metric and writes no result file.

Display rules: ties in a displayed top-10 go to the lower document index (as in every other
top-k display in the project); code is the docstring-stripped code that was indexed, passed
through :func:`src.privacy.mask_pii` and shown as plain text; every hit carries its source
repository, path and URL as attribution. The query is stripped and capped at
:data:`MAX_QUERY_CHARS` characters.

Query language (Phase 12): "English" searches the query as typed. "Türkçe (çeviriyle)" first
translates the query to English locally with the pinned opus-mt-tr-en model and the Phase 12
settings (:mod:`src.translate`: greedy, ``max_new_tokens=128``, CPU), shows the translation,
and searches with it. The translator is loaded only when Turkish is first chosen.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass

import numpy as np
import pandas as pd

from src.bm25_search import BM25Index
from src.bm25_search import top_k as bm25_top_k
from src.hybrid import depth_lists, fuse_query
from src.privacy import mask_pii

MAX_QUERY_CHARS = 200
TOP_K = 10
MAX_CODE_LINES = 40
DEMO_SPLIT = "valid"
METHOD_LABELS = {
    "bm25": "BM25 (tok c, k1 1.5, b 1.0)",
    "minilm": "MiniLM (len 128)",
    "hybrid": "Hybrid RRF (c = 2)",
}


LANGUAGES = {"en": "English", "tr": "Türkçe (çeviriyle)"}


class QueryError(ValueError):
    """The query is empty or too long."""


def clean_query(text: str | None, max_chars: int = MAX_QUERY_CHARS) -> str:
    """Whitespace-normalized query; raises :class:`QueryError` if empty or too long."""
    query = " ".join((text or "").split())
    if not query:
        raise QueryError("Please enter a query.")
    if len(query) > max_chars:
        raise QueryError(f"Query too long ({len(query)} characters; the limit is {max_chars}).")
    return query


def resolve_query(
    raw: str | None, language: str, translate: Callable[[str], str] | None = None
) -> tuple[str, str | None]:
    """The query to search and, for Turkish, its English translation (else None).

    ``language`` is a key of :data:`LANGUAGES`. For ``"tr"`` the cleaned query is passed to
    ``translate`` exactly as typed, and its output is cleaned and capped like a typed query.
    ``translate`` is never called for ``"en"``.
    """
    query = clean_query(raw)
    if language == "en":
        return query, None
    if language != "tr":
        raise ValueError(f"unknown query language {language!r}")
    if translate is None:
        raise ValueError("a translate function is required for Turkish queries")
    translated = clean_query(translate(query))
    return translated, translated


def load_translator() -> Callable[[str], str]:
    """The pinned Phase 12 translator (verified local files only; nothing is downloaded)."""
    from src.translate import Translator

    return Translator().translate_one


def shorten_code(code: str, max_lines: int = MAX_CODE_LINES) -> str:
    """First ``max_lines`` lines of ``code`` plus a marker for the omitted rest."""
    lines = code.splitlines()
    if len(lines) <= max_lines:
        return code
    return "\n".join([*lines[:max_lines], f"# ... ({len(lines) - max_lines} more lines)"])


@dataclass(frozen=True)
class Hit:
    """One displayed result: rank, score, attribution and masked code."""

    rank: int
    doc: int
    score: float
    id: str
    repo: str
    path: str
    func_name: str
    url: str
    code: str  # masked with mask_pii and shortened
    note: str = ""  # hybrid only: the input-list ranks


def _list_rank_text(name: str, ranks: dict[int, int], doc: int) -> str:
    return f"{name} #{ranks[doc]}" if doc in ranks else f"{name} >depth"


class DemoSearcher:
    """BM25, MiniLM and hybrid top-k over one fixed pool.

    Args:
        df: pool rows with columns ``id, repo, path, func_name, url, code`` (row i = document i).
        bm25: a :class:`BM25Index` built on ``df["code"]`` in the same order.
        doc_emb: L2-normalized document embeddings, shape (len(df), dim), same order.
        encode_query: maps one query to its L2-normalized embedding of shape (dim,).
        c, depth: RRF constant and input-list depth (Phase 7 values by default).
    """

    def __init__(
        self,
        df: pd.DataFrame,
        bm25: BM25Index,
        doc_emb: np.ndarray,
        encode_query: Callable[[str], np.ndarray],
        c: float = 2,
        depth: int = 100,
    ) -> None:
        if not (len(df) == bm25.n_docs == doc_emb.shape[0]):
            raise ValueError("pool, BM25 index and embeddings must have the same documents")
        self.df = df.reset_index(drop=True)
        self.bm25, self.doc_emb, self.encode_query = bm25, doc_emb, encode_query
        self.c, self.depth = c, depth

    @property
    def n_docs(self) -> int:
        return len(self.df)

    def bm25_scores(self, query: str) -> np.ndarray:
        return self.bm25.score_matrix(self.bm25.query_matrix([query]))[0]

    def minilm_scores(self, query: str) -> np.ndarray:
        q = np.asarray(self.encode_query(query), dtype=np.float32).reshape(-1)
        return self.doc_emb @ q

    def _hit(self, rank: int, doc: int, score: float, note: str = "") -> Hit:
        row = self.df.iloc[doc]
        return Hit(rank=rank, doc=int(doc), score=float(score), id=str(row["id"]),
                   repo=str(row["repo"]), path=str(row["path"]), func_name=str(row["func_name"]),
                   url=str(row["url"]), code=shorten_code(mask_pii(str(row["code"]))),
                   note=note)  # fmt: skip

    def _top(self, scores: np.ndarray, k: int) -> list[Hit]:
        idx = bm25_top_k(scores, k)  # descending score, ties to the lower index
        return [self._hit(r, int(d), float(scores[d])) for r, d in enumerate(idx, start=1)]

    def search(self, query: str, k: int = TOP_K) -> dict[str, list[Hit]]:
        """Top-``k`` hits per method (``bm25``, ``minilm``, ``hybrid``) for a cleaned query.

        BM25 returns no hits when no query term is in its vocabulary (every score would be 0).
        """
        query = clean_query(query)
        bm = self.bm25_scores(query)
        dn = self.minilm_scores(query)
        has_terms = bool(self.bm25.query_term_ids(query))
        out = {"bm25": self._top(bm, k) if has_terms else [], "minilm": self._top(dn, k)}

        inputs = {"BM25": bm, "MiniLM": dn} if has_terms else {"MiniLM": dn}
        lists, list_ranks = [], {}
        for name, scores in inputs.items():
            cand, rank = depth_lists(scores[None, :], self.depth)
            lists.append((cand[0], rank[0]))
            keep = rank[0] <= self.depth
            list_ranks[name] = dict(zip(cand[0][keep].tolist(), rank[0][keep].tolist(),
                                        strict=True))  # fmt: skip
        docs, fused = fuse_query(lists, self.c, self.depth)
        order = docs[np.lexsort((docs, -fused))][:k]
        pos = {d: i for i, d in enumerate(docs.tolist())}
        out["hybrid"] = [
            self._hit(r, d, float(fused[pos[d]]),
                      ", ".join(_list_rank_text(n, list_ranks[n], d) for n in list_ranks))
            for r, d in enumerate(order.tolist(), start=1)
        ]  # fmt: skip
        return out


def load_demo_searcher(device: str | None = None) -> DemoSearcher:
    """Build the searcher from the verified processed valid split and the cached embeddings.

    Requires the data and the MiniLM weights (``python -m src.run_all --quick`` fetches both); the
    weights are verified against data/MANIFEST.json and nothing is downloaded here. Document
    embeddings are read from the Phase 5 cache when present (computed and cached otherwise, a
    few minutes on CPU).
    """
    from src.bm25_experiments import load_split
    from src.dense_experiments import BATCH_SIZE
    from src.dense_search import check_normalized, embed_cached, load_encoder
    from src.final_experiments import FROZEN
    from src.hybrid_experiments import CHOSEN_C, DEPTH

    df, sha = load_split(DEMO_SPLIT)
    bcfg, dcfg = FROZEN["bm25_c"], FROZEN["minilm"]
    bm25 = BM25Index.from_texts(df["code"].tolist(), tokenizer=bcfg["tokenizer"], k1=bcfg["k1"],
                                b=bcfg["b"], idf_variant=bcfg["idf_variant"])  # fmt: skip
    enc = load_encoder(dcfg["model_key"], dcfg["max_len"], device)
    docs, _ = embed_cached(enc, df["code"].tolist(), df["id"].tolist(), DEMO_SPLIT, "code", sha,
                           BATCH_SIZE[dcfg["model_key"]])  # fmt: skip
    check_normalized(docs)

    def encode_query(q: str) -> np.ndarray:
        return enc.encode([q])[0]

    if CHOSEN_C is None:
        raise RuntimeError("hybrid c is not chosen")
    return DemoSearcher(df, bm25, docs, encode_query, c=CHOSEN_C, depth=DEPTH)


def hit_table(hits: Sequence[Hit]) -> list[dict]:
    """Plain rows (no code) for logging or a quick look."""
    return [{"rank": h.rank, "id": h.id, "func_name": h.func_name, "repo": h.repo,
             "score": round(h.score, 4)} for h in hits]  # fmt: skip
