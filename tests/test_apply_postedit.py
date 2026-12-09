"""Tests for src/apply_postedit.py; all on temporary files, never the real to-do CSV."""

import csv
from pathlib import Path

import pytest

from src import apply_postedit as ap
from src.check_translations import check_translations

COLUMNS = ["id", "query_en", "query_tr_draft", "query_tr", "translator", "notes", "source"]
N = ap.EXPECTED_ROWS


def _rows(n: int = N) -> list[dict[str, str]]:
    return [
        {"id": f"test-{i:06d}", "query_en": f"read file {i}", "query_tr_draft": f"dosya oku {i}",
         "query_tr": "", "translator": "Yağmur", "notes": "not" if i == 3 else "",
         "source": f"https://github.com/o/r/blob/x/f.py#L{i}"}
        for i in range(n)
    ]


def _write_csv(path: Path, rows: list[dict[str, str]], terminator: str = "\r\n") -> None:
    with path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS, quoting=csv.QUOTE_ALL, lineterminator=terminator)
        w.writeheader()
        w.writerows(rows)


@pytest.fixture
def files(tmp_path: Path) -> tuple[Path, Path]:
    csv_path, md_path = tmp_path / "todo.csv", tmp_path / "postedit.md"
    _write_csv(csv_path, _rows())
    ap.export_postedit(csv_path, md_path)
    return csv_path, md_path


def _edit_tr(md_path: Path, row: int, new_tr: str) -> None:
    lines = md_path.read_text(encoding="utf-8").split("\n")
    h = lines.index(next(x for x in lines if x.startswith(f"### {row} (")))
    assert lines[h + 2].startswith("TR: ")
    lines[h + 2] = f"TR: {new_tr}"
    md_path.write_text("\n".join(lines), encoding="utf-8")


def test_export_format_and_no_overwrite(files: tuple[Path, Path]) -> None:
    csv_path, md_path = files
    text = md_path.read_text(encoding="utf-8")
    assert "### 1 (test-000000)\nEN: read file 0\nTR: dosya oku 0\n" in text
    assert text.count("\n### ") == N
    with pytest.raises(FileExistsError):
        ap.export_postedit(csv_path, md_path)


def test_export_prefers_filled_query_tr() -> None:
    rows = _rows()
    rows[4]["query_tr"] = "dosyayı oku"
    text = ap.render_postedit(rows)
    assert "### 5 (test-000004)\nEN: read file 4\nTR: dosyayı oku\n" in text


def test_apply_writes_only_query_tr(files: tuple[Path, Path]) -> None:
    csv_path, md_path = files
    before_raw = csv_path.read_bytes()
    with csv_path.open(encoding="utf-8", newline="") as fh:
        before = list(csv.DictReader(fh))
    _edit_tr(md_path, 1, "dosyayı oku")
    _edit_tr(md_path, 50, "JSON dosyasını dict'e oku")

    assert ap.apply_postedit(csv_path, md_path) == N  # every query_tr was empty
    with csv_path.open(encoding="utf-8", newline="") as fh:
        after = list(csv.DictReader(fh))
    assert after[0]["query_tr"] == "dosyayı oku"
    assert after[49]["query_tr"] == "JSON dosyasını dict'e oku"
    assert after[1]["query_tr"] == "dosya oku 1"
    for b, a in zip(before, after, strict=True):
        assert {k: v for k, v in b.items() if k != "query_tr"} == {
            k: v for k, v in a.items() if k != "query_tr"}
    raw = csv_path.read_bytes()
    assert raw.count(b"\r\n") == before_raw.count(b"\r\n") == N + 1  # line endings kept
    assert raw.splitlines()[0] == before_raw.splitlines()[0]  # header and quoting kept

    status = check_translations(csv_path)
    assert status.empty == []
    assert len(status.identical) == N - 2
    assert ap.apply_postedit(csv_path, md_path) == 0  # idempotent


def test_apply_keeps_lf_files_lf(tmp_path: Path) -> None:
    csv_path, md_path = tmp_path / "todo.csv", tmp_path / "postedit.md"
    _write_csv(csv_path, _rows(), terminator="\n")
    ap.export_postedit(csv_path, md_path)
    ap.apply_postedit(csv_path, md_path)
    assert b"\r\n" not in csv_path.read_bytes()


@pytest.mark.parametrize(
    "mutate, message",
    [
        (lambda t: t.replace("TR: dosya oku 7\n", "TR:   \n"), "empty TR"),
        (lambda t: t.replace("TR: dosya oku 7\n", "TR: dosya\noku 7\n"), "one line"),
        (lambda t: t.replace("EN: read file 7\n", "EN: read files 7\n"), "EN line differs"),
        (lambda t: t.replace("### 8 (test-000007)", "### 8 (test-000099)"), "order"),
        (lambda t: t.replace("### 8 (test-000007)", "### 9 (test-000007)"), "order"),
        (lambda t: t.replace("EN: read file 7\n", "\n"), "must start with 'EN:'"),
        (lambda t: t[: t.index("### 100 (")], "found 99 blocks"),
        (lambda t: t + "\n### 101 (test-000100)\nEN: x\nTR: y\n", "found 101 blocks"),
    ],
)
def test_invalid_files_are_refused_and_csv_untouched(
    files: tuple[Path, Path], mutate, message: str
) -> None:
    csv_path, md_path = files
    before = csv_path.read_bytes()
    md_path.write_text(mutate(md_path.read_text(encoding="utf-8")), encoding="utf-8")
    with pytest.raises(ap.PosteditError, match=message):
        ap.apply_postedit(csv_path, md_path)
    assert csv_path.read_bytes() == before


def test_wrong_row_count_in_csv(tmp_path: Path) -> None:
    csv_path, md_path = tmp_path / "todo.csv", tmp_path / "postedit.md"
    _write_csv(csv_path, _rows(99))
    ap.export_postedit(csv_path, md_path)
    with pytest.raises(ap.PosteditError, match="CSV has 99 rows"):
        ap.apply_postedit(csv_path, md_path)


def test_real_postedit_file_matches_csv() -> None:
    """The committed .md is valid for the committed CSV (read-only check)."""
    _, rows, _ = ap._read_csv(ap.TODO_PATH)
    blocks = ap.parse_postedit(ap.POSTEDIT_PATH.read_text(encoding="utf-8"))
    ap.validate_blocks(blocks, rows)
