"""Streamlit demo: natural-language code search (CLAUDE.md §5 rule 12).

Run from the repository root (localhost only):

    .venv/bin/streamlit run app/demo.py --server.address localhost

The repository's .streamlit/config.toml also binds the server to localhost and turns off usage
statistics; the app itself refuses to serve if the configured address is not a loopback address.

Security rules: code and all corpus text are rendered as plain text (``st.code``/``st.text``),
never as HTML or markdown; ``unsafe_allow_html`` is never used; code is masked with ``mask_pii``;
the query is capped at 200 characters. Search logic: :mod:`src.demo_search`.

Query language (Phase 12): "Türkçe (çeviriyle)" translates the query locally with the pinned
opus-mt-tr-en model (loaded lazily on first use and cached), shows the translation with
``st.text`` and searches with it; the English path is unchanged.
"""

from __future__ import annotations

import sys
from collections.abc import Callable
from pathlib import Path

import streamlit as st

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:  # make `import src.<module>` work under `streamlit run`
    sys.path.insert(0, str(REPO_ROOT))

from src.demo_search import (  # noqa: E402
    DEMO_SPLIT,
    LANGUAGES,
    MAX_QUERY_CHARS,
    METHOD_LABELS,
    DemoSearcher,
    Hit,
    QueryError,
    load_demo_searcher,
    load_translator,
    resolve_query,
)

LOOPBACK = {"localhost", "127.0.0.1", "::1"}


@st.cache_resource(show_spinner="Loading the pool, BM25 index and MiniLM (first run only)...")
def get_searcher() -> DemoSearcher:
    return load_demo_searcher()


@st.cache_resource(show_spinner="Loading the translation model (first Turkish query only)...")
def get_translator() -> Callable[[str], str]:
    return load_translator()


def show_hit(hit: Hit) -> None:
    st.text(f"#{hit.rank}  {hit.func_name}   score {hit.score:.4f}")
    st.text(f"source: {hit.repo} | {hit.path}")
    if hit.note:
        st.text(f"input ranks: {hit.note}")
    st.code(hit.code, language="python")
    st.text(hit.url)


def main() -> None:
    st.set_page_config(page_title="NL code search demo", layout="wide")
    address = str(st.get_option("server.address") or "")
    if address not in LOOPBACK:
        st.error("This demo runs on localhost only. Start it with --server.address localhost.")
        st.stop()

    st.title("Natural-language code search")
    st.text(
        f"Pool: CodeSearchNet Python {DEMO_SPLIT} split (docstrings removed). Each column shows "
        "the top 10 of one frozen method. Code is shown as plain text with emails and token-like "
        "strings masked; every result names its source repository (each keeps its own license)."
    )
    language = st.radio("Query language", list(LANGUAGES), format_func=LANGUAGES.__getitem__,
                        horizontal=True)  # fmt: skip
    raw = st.text_input("Query (max 200 characters)", max_chars=MAX_QUERY_CHARS,
                        placeholder="read a json file into a dict")  # fmt: skip
    if not raw:
        return
    try:
        translate = get_translator() if language == "tr" else None
        query, translated = resolve_query(raw, language, translate)
    except QueryError as err:
        st.warning(str(err))
        return
    except Exception as err:  # translator weights missing: show the cause, not a traceback
        st.error(f"Could not translate the query: {type(err).__name__}: {err}")
        st.text("Download the translator first: .venv/bin/python -m src.translate")
        return
    if translated is not None:
        st.text(f"Aranan çeviri: {translated}")

    try:
        searcher = get_searcher()
    except Exception as err:  # data or weights missing: show the cause, not a traceback
        st.error(f"Could not load the demo data: {type(err).__name__}: {err}")
        st.text("Prepare data and weights first: .venv/bin/python -m src.run_all --quick")
        return

    results = searcher.search(query)
    columns = st.columns(3)
    for col, key in zip(columns, ("bm25", "minilm", "hybrid"), strict=True):
        with col:
            st.subheader(METHOD_LABELS[key])
            if not results[key]:
                st.text("No query term is in the BM25 vocabulary.")
            for hit in results[key]:
                show_hit(hit)


main()
