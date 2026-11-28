"""Tests for src/turkish_queries.py (identifier exclusion, sampling, export format)."""

from __future__ import annotations

import csv
from pathlib import Path

import pandas as pd
import pytest

from src import turkish_queries as tq


@pytest.mark.parametrize(
    ("query", "reason"),
    [
        ("Return the value of `foo` as a string", "backtick_or_role"),
        ("Wrapper around :func:`load` for files", "backtick_or_role"),
        ("Set the max_retries option of the client", "snake_or_dunder"),
        ("Called by __init__ to set up state", "snake_or_dunder"),
        ("Convert the result into a DataFrame object", "camel_case"),
        ("Call getValue on every child node", "camel_case"),
        ("Thin wrapper over os.path for joining", "dotted_name"),
        ("Read settings from config.json on disk", "dotted_name"),
        ("Same as run() but returns the exit code", "call_syntax"),
        ("Return x[0] if the list is not empty", "code_symbol"),
        ("Map type -> handler for the given event", "code_symbol"),
        ("Return NaN for empty input", "camel_case"),
    ],
)
def test_identifier_reasons_detects(query: str, reason: str) -> None:
    assert reason in tq.identifier_reasons(query)


@pytest.mark.parametrize(
    "query",
    [
        "Read a JSON file into a dictionary.",
        "Return True if the user is logged in, else None.",
        "Compute the mean of a numpy array (ignoring missing values).",
        "Download the file, e.g. an image, and save it to disk.",
        "Parse the HTTP response headers",
    ],
)
def test_identifier_reasons_keeps_plain_text(query: str) -> None:
    assert tq.identifier_reasons(query) == []


def test_eligibility_flags_pii_identifiers_and_length() -> None:
    df = pd.DataFrame(
        {
            "id": ["t-1", "t-2", "t-3", "t-4", "t-5"],
            "query": [
                "Send a mail to someone@example.com about it",
                "Return the max_value of the list",
                "Sort the list of users by name",
                " ".join(["word"] * 30),
                " ".join(["word"] * 31),
            ],
        }
    )
    flags = tq.eligibility(df)
    assert flags["pii"].tolist() == [True, False, False, False, False]
    assert flags["identifier"].tolist()[1:] == [True, False, False, False]
    assert flags["too_long"].tolist() == [False, False, False, False, True]
    assert flags["eligible"].tolist() == [False, False, True, True, False]


def test_n_words_counts_whitespace_words() -> None:
    assert tq.n_words("  Read a\tJSON file\n into dict ") == 6


def test_sample_ids_is_deterministic_and_order_independent() -> None:
    ids = [f"test-{i:06d}" for i in range(500)]
    a = tq.sample_ids(ids, 100)
    b = tq.sample_ids(list(reversed(ids)), 100)
    assert a == b
    assert len(set(a)) == 100
    assert tq.sample_ids(ids, 100, seed=7) != a


def test_sample_ids_too_few() -> None:
    with pytest.raises(ValueError):
        tq.sample_ids(["a", "b"], 3)


def _toy_df() -> pd.DataFrame:
    ids = [f"test-{i:06d}" for i in range(100)]
    return pd.DataFrame(
        {
            "id": ids,
            "query": [f'q, "{i}"' for i in range(100)],
            "url": [f"https://github.com/owner/repo/blob/abc/f.py#L{i}" for i in range(100)],
        }
    )


def _read(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def test_build_and_write_todo(tmp_path: Path) -> None:
    df = _toy_df()
    ids = list(reversed(df["id"].tolist()))
    todo = tq.build_todo(df, ids)
    path = tmp_path / "todo.csv"
    tq.write_todo(todo, path)
    rows = _read(path)
    assert list(rows[0]) == tq.CSV_COLUMNS
    assert [r["id"] for r in rows] == ids
    assert rows[0]["query_en"] == 'q, "99"'
    assert rows[0]["source"] == "https://github.com/owner/repo/blob/abc/f.py#L99"
    assert all(r["query_tr"] == "" and r["notes"] == "" for r in rows)
    assert {r["translator"] for r in rows[:50]} == {"Yağmur"}
    assert {r["translator"] for r in rows[50:]} == {"Toprak"}
    with pytest.raises(FileExistsError):
        tq.write_todo(todo, path)


def test_overwrite_unfilled_only_when_empty(tmp_path: Path) -> None:
    df = _toy_df()
    path = tmp_path / "todo.csv"
    tq.write_todo(tq.build_todo(df, df["id"].tolist()), path)
    reordered = tq.build_todo(df, list(reversed(df["id"].tolist())))
    assert tq.is_unfilled(path)
    tq.write_todo(reordered, path, overwrite_unfilled=True)
    assert _read(path)[0]["id"] == "test-000099"

    filled = reordered.copy()
    filled.loc[3, "notes"] = "typo in English"
    path.unlink()
    tq.write_todo(filled, path)
    assert not tq.is_unfilled(path)
    with pytest.raises(FileExistsError):
        tq.write_todo(reordered, path, overwrite_unfilled=True)
    assert _read(path)[3]["notes"] == "typo in English"
