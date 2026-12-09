import csv
from pathlib import Path

import pytest

from src import turkish_queries as tq
from src.check_translations import check_translations, format_report

COLUMNS = ["id", "query_en", "query_tr_draft", "query_tr", "translator", "notes", "source"]


def _write(path: Path, rows: list[dict[str, str]], columns: list[str] = COLUMNS) -> None:
    with path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=columns, quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(rows)


def _row(i: str, draft: str, final: str) -> dict[str, str]:
    return {"id": i, "query_en": "q", "query_tr_draft": draft, "query_tr": final,
            "translator": "Yağmur", "notes": "", "source": "u"}


def test_reports_empty_and_identical(tmp_path: Path) -> None:
    path = tmp_path / "todo.csv"
    _write(path, [
        _row("a", "dosya oku", ""),            # empty
        _row("b", "dosya oku", "dosya oku "),  # identical up to whitespace
        _row("c", "dosya oku", "dosyayı oku"),  # edited
        _row("d", "Dosya", "dosya"),           # case change counts as an edit
        _row("e", "x", "   "),                 # whitespace only = empty
    ])
    s = check_translations(path)
    assert s.n_rows == 5
    assert s.empty == [(1, "a"), (5, "e")]
    assert s.identical == [(2, "b")]
    report = format_report(s)
    assert "query_tr filled: 3" in report
    assert "2:b" in report


def test_missing_column(tmp_path: Path) -> None:
    path = tmp_path / "todo.csv"
    cols = [c for c in COLUMNS if c != "query_tr_draft"]
    _write(path, [{c: "" for c in cols}], cols)
    with pytest.raises(ValueError, match="query_tr_draft"):
        check_translations(path)


def test_real_todo_has_drafts_for_all_rows() -> None:
    """The committed to-do file: 100 rows, every draft filled, single post-editor."""
    with tq.TODO_PATH.open(encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    assert len(rows) == 100
    assert list(rows[0]) == COLUMNS
    assert all(r["query_tr_draft"].strip() for r in rows)
    assert {r["translator"] for r in rows} == {"Yağmur"}
    assert check_translations().n_rows == 100


def test_drafts_block_overwrite_unfilled(tmp_path: Path) -> None:
    path = tmp_path / "todo.csv"
    _write(path, [_row("a", "dosya oku", "")])
    assert not tq.is_unfilled(path)
