"""Phase 8 post-editing via a markdown file instead of editing the CSV directly.

The Turkish queries are AI-drafted (``query_tr_draft``) and human post-edited (``query_tr``).
Editing the right cell of a 7-column CSV in a spreadsheet is error-prone, so the post-editor edits
``results/turkish_postedit.md`` instead: one block per CSV row, in CSV order::

    ### 1 (test-012345)
    EN: <query_en>
    TR: <query_tr if already filled, otherwise the AI draft>

Only the ``TR:`` lines are edited (one line each). ``--apply`` validates the file (exactly one
block per CSV row, row numbers / ids / order / EN text unchanged, every TR non-empty and on one
line), writes each TR line into ``query_tr`` without touching any other cell, re-checks that the
other columns are byte-for-byte unchanged, and runs :mod:`src.check_translations`, which reports
how many rows are still identical to the draft. Text before the first ``###`` is ignored.

Usage::

    python -m src.apply_postedit --export   # create the .md (refuses to overwrite)
    python -m src.apply_postedit --check    # validate the .md only, write nothing
    python -m src.apply_postedit --apply    # validate, then write query_tr
"""

from __future__ import annotations

import argparse
import csv
import os
import re
import tempfile
from dataclasses import dataclass
from pathlib import Path

from src.check_translations import check_translations, format_report
from src.turkish_queries import TODO_PATH

POSTEDIT_PATH = TODO_PATH.parent / "turkish_postedit.md"
EXPECTED_ROWS = 100
HEADER_RE = re.compile(r"^### (\d+) \(([^()\s]+)\)$")

PREAMBLE = """\
# Turkish post-editing (Phase 8)

Edit ONLY the `TR:` lines, one line each, never empty. Do not change the `###` or `EN:` lines,
the order, or add lines inside a block. Then run `python -m src.apply_postedit --check`, and
`python -m src.apply_postedit --apply` to write the TR lines into `query_tr` of
results/turkish_queries_todo.csv. Rules: docs/turkish_translation_guide.md.
"""


class PosteditError(ValueError):
    """The post-editing file or the CSV does not have the expected structure."""


@dataclass(frozen=True)
class Block:
    """One parsed block; ``row`` is the 1-based CSV data row."""

    row: int
    id: str
    en: str
    tr: str


def _read_csv(path: Path) -> tuple[list[str], list[dict[str, str]], str]:
    """Columns, rows and line terminator of the to-do CSV."""
    raw = path.read_bytes()
    terminator = "\r\n" if b"\r\n" in raw else "\n"
    with path.open(encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        columns = list(reader.fieldnames or [])
        rows = list(reader)
    missing = {"id", "query_en", "query_tr_draft", "query_tr"} - set(columns)
    if missing:
        raise PosteditError(f"{path} lacks column(s): {sorted(missing)}")
    if any(None in r or None in r.values() for r in rows):
        raise PosteditError(f"{path}: a row has more or fewer fields than the header")
    return columns, rows, terminator


def render_postedit(rows: list[dict[str, str]]) -> str:
    """Markdown text: preamble + one block per row (TR = query_tr if filled, else the draft)."""
    parts = [PREAMBLE]
    for n, r in enumerate(rows, start=1):
        tr = r["query_tr"].strip() or r["query_tr_draft"].strip()
        for text in (r["query_en"], tr):
            if "\n" in text or "\r" in text:
                raise PosteditError(f"row {n} ({r['id']}): multi-line cell, cannot export")
        parts.append(f"### {n} ({r['id']})\nEN: {r['query_en']}\nTR: {tr}\n")
    return "\n".join(parts)


def export_postedit(csv_path: Path = TODO_PATH, md_path: Path = POSTEDIT_PATH) -> int:
    """Write the post-editing file; never overwrites an existing one. Returns the block count."""
    if md_path.exists():
        raise FileExistsError(f"{md_path} exists; it may hold edits, so it is never overwritten")
    _, rows, _ = _read_csv(csv_path)
    md_path.write_text(render_postedit(rows), encoding="utf-8", newline="\n")
    return len(rows)


def parse_postedit(text: str) -> list[Block]:
    """Parse the blocks. Each block is exactly a header, an ``EN:`` line and a ``TR:`` line
    (blank lines between blocks are allowed). Raises :class:`PosteditError` on any deviation."""
    blocks: list[Block] = []
    lines = text.splitlines()
    i = 0
    while i < len(lines) and not lines[i].startswith("###"):
        i += 1  # preamble
    while i < len(lines):
        line = lines[i].rstrip()
        if not line.strip():
            i += 1
            continue
        m = HEADER_RE.match(line)
        if not m:
            where = f"after block {blocks[-1].row}" if blocks else "before the first block"
            raise PosteditError(
                f"line {i + 1} ({where}): expected '### <row> (<id>)', got {line[:60]!r} "
                "(a TR text must stay on one line)"
            )
        row, id_ = int(m.group(1)), m.group(2)
        en_line = lines[i + 1] if i + 1 < len(lines) else ""
        tr_line = lines[i + 2] if i + 2 < len(lines) else ""
        if not en_line.startswith("EN:"):
            raise PosteditError(f"block {row} ({id_}): line {i + 2} must start with 'EN:'")
        if not tr_line.startswith("TR:"):
            raise PosteditError(f"block {row} ({id_}): line {i + 3} must start with 'TR:'")
        tr = tr_line[3:].strip()
        if not tr:
            raise PosteditError(f"block {row} ({id_}): empty TR line")
        blocks.append(Block(row=row, id=id_, en=en_line[3:].strip(), tr=tr))
        i += 3
    return blocks


def _norm(text: str) -> str:
    return " ".join(text.split())


def validate_blocks(
    blocks: list[Block], rows: list[dict[str, str]], expected_rows: int = EXPECTED_ROWS
) -> None:
    """Blocks must match the CSV one-to-one: count, row numbers, ids, order and EN text."""
    if len(rows) != expected_rows:
        raise PosteditError(f"CSV has {len(rows)} rows, expected {expected_rows}")
    if len(blocks) != expected_rows:
        raise PosteditError(f"found {len(blocks)} blocks, expected {expected_rows}")
    for n, (b, r) in enumerate(zip(blocks, rows, strict=True), start=1):
        if b.row != n or b.id != r["id"]:
            raise PosteditError(
                f"block {n}: header says {b.row} ({b.id}), CSV row {n} is {r['id']} "
                "(order or header changed)"
            )
        if _norm(b.en) != _norm(r["query_en"]):
            raise PosteditError(f"block {n} ({b.id}): EN line differs from query_en; edit TR only")


def apply_postedit(csv_path: Path = TODO_PATH, md_path: Path = POSTEDIT_PATH) -> int:
    """Write every TR line into ``query_tr``; returns the number of cells changed.

    The CSV is rewritten with the same columns, quoting (all fields) and line terminator, via a
    temporary file that replaces the original only after the re-read check passes."""
    columns, rows, terminator = _read_csv(csv_path)
    blocks = parse_postedit(md_path.read_text(encoding="utf-8"))
    validate_blocks(blocks, rows)

    new_rows = [dict(r) for r in rows]
    changed = 0
    for b, r in zip(blocks, new_rows, strict=True):
        if r["query_tr"] != b.tr:
            r["query_tr"] = b.tr
            changed += 1

    fd, tmp_name = tempfile.mkstemp(dir=csv_path.parent, suffix=".csv.tmp")
    tmp = Path(tmp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(
                fh, fieldnames=columns, quoting=csv.QUOTE_ALL, lineterminator=terminator
            )
            w.writeheader()
            w.writerows(new_rows)
        check_cols, check_rows, _ = _read_csv(tmp)
        if check_cols != columns or len(check_rows) != len(rows):
            raise PosteditError("re-read check failed: columns or row count changed")
        for old, new, b in zip(rows, check_rows, blocks, strict=True):
            if any(old[c] != new[c] for c in columns if c != "query_tr") or new["query_tr"] != b.tr:
                raise PosteditError(f"re-read check failed at {old['id']}")
        tmp.replace(csv_path)
    finally:
        tmp.unlink(missing_ok=True)
    return changed


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Phase 8 post-editing via markdown")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--export", action="store_true", help="create the .md (never overwrites)")
    mode.add_argument("--check", action="store_true", help="validate the .md, write nothing")
    mode.add_argument("--apply", action="store_true", help="validate and write query_tr")
    parser.add_argument("--csv", type=Path, default=TODO_PATH)
    parser.add_argument("--md", type=Path, default=POSTEDIT_PATH)
    args = parser.parse_args(argv)

    if args.export:
        n = export_postedit(args.csv, args.md)
        print(f"wrote {args.md} ({n} blocks)")
        return
    if args.check:
        _, rows, _ = _read_csv(args.csv)
        blocks = parse_postedit(args.md.read_text(encoding="utf-8"))
        validate_blocks(blocks, rows)
        same = sum(
            _norm(b.tr) == _norm(r["query_tr_draft"]) for b, r in zip(blocks, rows, strict=True)
        )
        print(f"OK: {len(blocks)} blocks; TR identical to draft in {same}")
        return
    changed = apply_postedit(args.csv, args.md)
    print(f"query_tr cells changed: {changed}")
    print(format_report(check_translations(args.csv)))


if __name__ == "__main__":
    main()
