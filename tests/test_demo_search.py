"""Tests for the demo backend (src/demo_search.py) and static checks of app/demo.py."""

from __future__ import annotations

import ast
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.bm25_search import BM25Index
from src.demo_search import (
    LANGUAGES,
    MAX_QUERY_CHARS,
    DemoSearcher,
    QueryError,
    clean_query,
    resolve_query,
    shorten_code,
)
from src.hybrid import depth_lists, fuse_query

APP = Path(__file__).resolve().parent.parent / "app" / "demo.py"
CODES = [
    "def read_json(path):\n    with open(path) as f:\n        return json.load(f)",
    "def write_csv(rows, path):\n    writer = csv.writer(open(path, 'w'))",
    "def send_mail():\n    to = 'alice@example.com'\n    return smtp.send(to)",
    "def parse_args(argv):\n    return argparse.ArgumentParser().parse_args(argv)",
    "def load_yaml(path):\n    return yaml.safe_load(open(path))",
]


def make_searcher(depth: int = 100) -> DemoSearcher:
    df = pd.DataFrame({
        "id": [f"valid-{i:06d}" for i in range(len(CODES))],
        "repo": [f"owner{i}/repo{i}" for i in range(len(CODES))],
        "path": [f"pkg/mod{i}.py" for i in range(len(CODES))],
        "func_name": [c.split("(")[0][4:] for c in CODES],
        "url": [f"https://github.com/owner{i}/repo{i}/blob/x/pkg/mod{i}.py#L1" for i in
                range(len(CODES))],
        "code": CODES,
    })  # fmt: skip
    bm25 = BM25Index.from_texts(CODES, tokenizer="c", k1=1.5, b=1.0)
    rng = np.random.default_rng(42)
    emb = rng.normal(size=(len(CODES), 8)).astype(np.float32)
    emb /= np.linalg.norm(emb, axis=1, keepdims=True)

    def encode(q: str) -> np.ndarray:  # deterministic fake: the embedding of document 0 or 3
        return emb[0] if "json" in q else emb[3]

    return DemoSearcher(df, bm25, emb, encode, c=2, depth=depth)


def test_clean_query_limits() -> None:
    assert clean_query("  read   a json\nfile ") == "read a json file"
    with pytest.raises(QueryError):
        clean_query("   ")
    with pytest.raises(QueryError):
        clean_query(None)
    assert clean_query("x" * MAX_QUERY_CHARS) == "x" * MAX_QUERY_CHARS
    with pytest.raises(QueryError):
        clean_query("x" * (MAX_QUERY_CHARS + 1))


def test_shorten_code() -> None:
    code = "\n".join(f"line{i}" for i in range(50))
    out = shorten_code(code, max_lines=10)
    assert out.splitlines()[:10] == [f"line{i}" for i in range(10)]
    assert out.splitlines()[-1] == "# ... (40 more lines)"
    assert shorten_code("a\nb", max_lines=10) == "a\nb"


def test_search_returns_three_methods_with_attribution() -> None:
    res = make_searcher().search("read a json file")
    assert set(res) == {"bm25", "minilm", "hybrid"}
    assert res["bm25"][0].func_name == "read_json"
    assert res["minilm"][0].doc == 0  # fake encoder returns document 0's embedding
    for hits in res.values():
        assert [h.rank for h in hits] == list(range(1, len(hits) + 1))
        assert all(h.repo and h.path and h.url.startswith("https://github.com/") for h in hits)
        scores = [h.score for h in hits]
        assert scores == sorted(scores, reverse=True)


def test_code_is_masked() -> None:
    res = make_searcher().search("send mail smtp")
    codes = [h.code for hits in res.values() for h in hits]
    assert any("[EMAIL]" in c for c in codes)
    assert not any("alice@example.com" in c for c in codes)


def test_hybrid_matches_phase7_fusion() -> None:
    s = make_searcher(depth=3)
    q = "parse command line args"
    bm, dn = s.bm25_scores(q), s.minilm_scores(q)
    lists = []
    for scores in (bm, dn):
        cand, rank = depth_lists(scores[None, :], 3)
        lists.append((cand[0], rank[0]))
    docs, fused = fuse_query(lists, 2, 3)
    expected = docs[np.lexsort((docs, -fused))][:10].tolist()
    hits = s.search(q)["hybrid"]
    assert [h.doc for h in hits] == expected
    assert all("BM25" in h.note and "MiniLM" in h.note for h in hits)


def test_no_bm25_terms_gives_empty_bm25_and_dense_only_hybrid() -> None:
    res = make_searcher().search("zzzz qqqq wwww")
    assert res["bm25"] == []
    assert [h.doc for h in res["hybrid"]] == [h.doc for h in res["minilm"]]


def test_mismatched_inputs_rejected() -> None:
    s = make_searcher()
    with pytest.raises(ValueError):
        DemoSearcher(s.df.iloc[:2], s.bm25, s.doc_emb, s.encode_query)


def _app_calls() -> list[str]:
    tree = ast.parse(APP.read_text(encoding="utf-8"))
    return [n.func.attr for n in ast.walk(tree)
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)]  # fmt: skip


def test_app_never_renders_html_or_markdown() -> None:
    text = APP.read_text(encoding="utf-8")
    tree = ast.parse(text)
    kwargs = [k.arg for n in ast.walk(tree) if isinstance(n, ast.Call) for k in n.keywords]
    assert "unsafe_allow_html" not in kwargs
    calls = set(_app_calls())
    assert "code" in calls
    assert not calls & {"markdown", "write", "html", "caption", "components"}


def test_app_caps_query_and_requires_localhost() -> None:
    text = APP.read_text(encoding="utf-8")
    assert "max_chars=MAX_QUERY_CHARS" in text
    assert MAX_QUERY_CHARS == 200
    config = (APP.parent.parent / ".streamlit" / "config.toml").read_text(encoding="utf-8")
    assert 'address = "localhost"' in config
    assert "gatherUsageStats = false" in config


# --------------------------------------------------------------------------------------------
# Phase 12: query language (translation mocked)
# --------------------------------------------------------------------------------------------


def test_english_path_never_translates() -> None:
    def boom(_: str) -> str:
        raise AssertionError("translate must not be called for English")

    assert resolve_query("  read a  json file ", "en", boom) == ("read a json file", None)
    assert resolve_query("read a json file", "en") == ("read a json file", None)


def test_turkish_path_translates_once_and_searches_the_translation() -> None:
    calls: list[str] = []

    def fake(q: str) -> str:
        calls.append(q)
        return "  Read a JSON file. "

    query, shown = resolve_query(" JSON dosyasını  oku ", "tr", fake)
    assert calls == ["JSON dosyasını oku"]  # cleaned query, otherwise unchanged
    assert query == shown == "Read a JSON file."


def test_turkish_path_errors() -> None:
    with pytest.raises(ValueError, match="translate function"):
        resolve_query("dosya oku", "tr", None)
    with pytest.raises(ValueError, match="unknown"):
        resolve_query("dosya oku", "de", lambda q: q)
    with pytest.raises(QueryError):
        resolve_query("dosya oku", "tr", lambda q: "x" * (MAX_QUERY_CHARS + 1))
    with pytest.raises(QueryError):
        resolve_query("   ", "tr", lambda q: q)


def test_app_offers_both_languages_and_loads_translator_lazily() -> None:
    assert LANGUAGES == {"en": "English", "tr": "Türkçe (çeviriyle)"}
    text = APP.read_text(encoding="utf-8")
    assert "get_translator() if language == \"tr\" else None" in text
    assert "Aranan çeviri" in text
    tree = ast.parse(text)
    cached = {n.name for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)
              and any("cache_resource" in ast.unparse(d) for d in n.decorator_list)}  # fmt: skip
    assert {"get_searcher", "get_translator"} <= cached
