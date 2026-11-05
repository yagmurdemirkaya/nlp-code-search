"""Leakage checks on the real processed files (CLAUDE.md §3 rules 1-2, 4, 7).

Skipped when data/processed/ has not been generated (`python -m src.prepare_data`). Files are
checksum-verified against data/MANIFEST.json on load.
"""

import pytest

from src import prepare_data as pd_
from src.download_data import load_interim

SPLITS = pd_.SPLITS

pytestmark = pytest.mark.skipif(
    not all(pd_.processed_path(s).exists() and pd_.pools_path(s).exists() for s in SPLITS),
    reason="processed data not generated",
)


@pytest.fixture(scope="module", params=SPLITS)
def split_data(request: pytest.FixtureRequest):
    split = request.param
    proc = pd_.load_processed(split)
    orig = load_interim(split).set_index("id").loc[proc["id"], "code"].tolist()
    return split, proc, orig


def test_no_docstring_node_left(split_data) -> None:
    """Every parseable processed document has no docstring node in its function."""
    _, proc, _ = split_data
    status = [pd_.has_docstring_node(c) for c in proc["code"]]
    assert not any(s is True for s in status)
    # Unparsable documents are exactly those handled by the regex fallback.
    unparsable = {i for i, s in zip(proc["id"], status, strict=True) if s is None}
    assert unparsable == set(proc.loc[proc["strip_method"] == "regex", "id"])


def test_no_document_contains_its_own_query(split_data) -> None:
    """The normalized query never survives in the document because of the docstring.

    A remaining occurrence is accepted only if the original function contained the query text
    at least once more outside the docstring (a comment or message repeating it); in that case
    stripping must still have removed one occurrence.
    """
    _, proc, orig = split_data
    leaks = []
    for qid, query, code, original in zip(
        proc["id"], proc["query"], proc["code"], orig, strict=True
    ):
        q = pd_.normalize_query(query)
        after = pd_.normalize_query(code).count(q)
        if after == 0:
            continue
        before = pd_.normalize_query(original).count(q)
        if not (before >= 2 and after <= before - 1):
            leaks.append(qid)
    assert leaks == []


def test_filters_hold(split_data) -> None:
    """Rule 3 invariants on the final data; rule 4: ids unique (one correct answer each)."""
    _, proc, _ = split_data
    assert proc["id"].is_unique
    assert (proc["query"].str.split().str.len() >= pd_.MIN_QUERY_WORDS).all()
    assert (proc["query"].map(pd_.non_latin_share) <= pd_.MAX_NON_LATIN_SHARE).all()
    assert proc["code"].map(pd_.normalize_code).is_unique
    assert proc["query"].map(pd_.normalize_query).is_unique
    assert set(proc["strip_method"]) <= {"ast", "regex"}


def test_pools_nested(split_data) -> None:
    split, proc, _ = split_data
    pools = pd_.load_pools(split)
    assert pools["full"] == sorted(proc["id"])
    assert len(pools["1k"]) == 1_000 and len(pools["5k"]) == 5_000
    assert set(pools["1k"]) < set(pools["5k"]) < set(pools["full"])
    assert pools == pd_.make_pools(proc["id"].tolist())
