"""Phase 8 post-editing check for results/turkish_queries_todo.csv.

The Turkish queries are AI-drafted (``query_tr_draft``) and human post-edited (``query_tr``).
This check lists rows whose ``query_tr`` is still empty and rows whose ``query_tr`` is identical
to the draft (an unedited copy). Identical rows are reported, never treated as an error: a draft
can already be how the post-editor would search. The exit code is always 0.

Usage: ``python -m src.check_translations [path]``
"""

from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass, field
from pathlib import Path

from src.turkish_queries import TODO_PATH


@dataclass
class TranslationStatus:
    """Result of :func:`check_translations`; row numbers are 1-based data rows."""

    n_rows: int = 0
    empty: list[tuple[int, str]] = field(default_factory=list)
    identical: list[tuple[int, str]] = field(default_factory=list)


def _norm(text: str) -> str:
    """Whitespace-normalized text (so a stray space does not count as an edit)."""
    return " ".join(text.split())


def check_translations(path: Path = TODO_PATH) -> TranslationStatus:
    """Empty ``query_tr`` rows and rows where ``query_tr`` equals ``query_tr_draft``
    (whitespace-normalized, case-sensitive). Raises ``ValueError`` if a column is missing."""
    with path.open(encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        missing = {"id", "query_tr", "query_tr_draft"} - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"{path} lacks column(s): {sorted(missing)}")
        status = TranslationStatus()
        for n, row in enumerate(reader, start=1):
            status.n_rows += 1
            final = _norm(row["query_tr"] or "")
            if not final:
                status.empty.append((n, row["id"]))
            elif final == _norm(row["query_tr_draft"] or ""):
                status.identical.append((n, row["id"]))
    return status


def format_report(status: TranslationStatus) -> str:
    """Short plain-text report."""
    def ids(items: list[tuple[int, str]]) -> str:
        return ", ".join(f"{n}:{i}" for n, i in items) or "-"

    done = status.n_rows - len(status.empty)
    return "\n".join(
        [
            f"rows: {status.n_rows}, query_tr filled: {done}",
            f"empty query_tr ({len(status.empty)}): {ids(status.empty)}",
            f"query_tr identical to draft ({len(status.identical)}, listed only): "
            f"{ids(status.identical)}",
        ]
    )


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Phase 8 post-editing check")
    parser.add_argument("path", nargs="?", type=Path, default=TODO_PATH)
    args = parser.parse_args(argv)
    print(format_report(check_translations(args.path)))


if __name__ == "__main__":
    main()
