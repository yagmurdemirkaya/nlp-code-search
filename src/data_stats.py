"""Descriptive statistics of the interim CodeSearchNet Python splits (Phase 2 inspection).

Reads data/interim/{valid,test}.parquet (checksum-verified), changes nothing, and writes
docs/data_stats.md plus results/<timestamp>_data_stats.json. Code is only parsed with `ast`,
never executed. Examples shown are drawn from the valid split (seed 42) and passed through
`mask_pii()`.

Usage: .venv/bin/python -m src.data_stats
"""

from __future__ import annotations

import ast
import json
import re
import textwrap
import warnings
from datetime import datetime

import numpy as np
import pandas as pd

from src.download_data import HF_REPO_ID, HF_REVISION, REPO_ROOT, load_interim
from src.privacy import count_pii, mask_pii

SPLITS = ("valid", "test")
EXPECTED_ROWS = {"valid": 23_107, "test": 22_176}  # dataset card (python config) and paper
SEED = 42
PERCENTILES = (5, 25, 50, 75, 95, 99)

# Lines that typically appear only in Python 2 source.
_PY2_MARKERS = re.compile(
    r"""(?mx)
    ^\s*print\s+[^(\s=]           # print statement
  | ^\s*print\s*$                 # bare print
  | ^\s*exec\s+["'\w]             # exec statement
  | except\s+[\w.]+\s*,\s*\w+\s*:  # except X, e:
  | \bur["']                      # ur'' literal
  | (?<![\w.])0[0-7]+\b(?![.\w])   # old octal literal, e.g. 0777
  | \braise\s+\w+\s*,             # raise E, "msg"
  | \.has_key\(                   # dict.has_key
  | \b\d+L\b                      # long literal
    """
)
# Small closed-class English word list for the rough language heuristic.
_EN_WORDS = frozenset(
    "the a an of to in for and or is are be by with from on at this that it if as not "
    "returns return get set given into which when all each new use used using no can "
    "will should must its an object list file data value values name".split()
)
_WORD = re.compile(r"[A-Za-z]+")
# Upstream quirk: some `docstring` fields keep the literal's prefix and quotes, e.g. 'r"""Text'.
_STRING_PREFIX = r"""^[rRuUbB]{1,2}(?:\"\"\"|'''|"|')"""


# --------------------------------------------------------------------------------------------
# Per-record measures
# --------------------------------------------------------------------------------------------


def parse_status(code: str) -> str:
    """'ok' if ast.parse succeeds, 'ok_dedent' if it succeeds only after dedent, else 'fail'."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")  # SyntaxWarning for invalid escapes etc.
        try:
            ast.parse(code)
            return "ok"
        except (SyntaxError, ValueError):
            pass
        try:
            ast.parse(textwrap.dedent(code))
            return "ok_dedent"
        except (SyntaxError, ValueError):
            return "fail"


def has_py2_marker(code: str) -> bool:
    """True if the code contains a Python-2-only construct (heuristic regex)."""
    return _PY2_MARKERS.search(code) is not None


def first_paragraph(docstring: str) -> str:
    """Text up to the first blank line (rough; the exact query rule is fixed in Phase 3)."""
    return re.split(r"\n\s*\n", docstring.strip(), maxsplit=1)[0] if docstring else ""


def ascii_letter_ratio(text: str) -> float:
    """Share of letters that are ASCII; 1.0 if there are no letters."""
    letters = [c for c in text if c.isalpha()]
    if not letters:
        return 1.0
    return sum(c.isascii() for c in letters) / len(letters)


def language_flag(text: str) -> str:
    """Rough language heuristic: 'non_latin', 'latin_no_english_words', or 'likely_english'.

    'non_latin': under 80% of letters are ASCII (e.g. Chinese, Cyrillic).
    'latin_no_english_words': at least 5 words and none in a small English function-word list.
    """
    if ascii_letter_ratio(text) < 0.8:
        return "non_latin"
    words = [w.lower() for w in _WORD.findall(text)]
    if len(words) >= 5 and not any(w in _EN_WORDS for w in words):
        return "latin_no_english_words"
    return "likely_english"


def n_words(text: str) -> int:
    """Whitespace word count."""
    return len(text.split()) if text else 0


# --------------------------------------------------------------------------------------------
# Split-level statistics
# --------------------------------------------------------------------------------------------


def describe(values: pd.Series) -> dict[str, float]:
    """Mean, min, max and fixed percentiles of a numeric series."""
    arr = values.to_numpy(dtype=float)
    out = {"mean": float(arr.mean()), "min": float(arr.min()), "max": float(arr.max())}
    for p, v in zip(PERCENTILES, np.percentile(arr, PERCENTILES), strict=True):
        out[f"p{p}"] = float(v)
    return out


def split_stats(df: pd.DataFrame) -> tuple[dict, pd.DataFrame]:
    """Compute statistics for one split; also return the per-record measures."""
    m = pd.DataFrame(
        {
            "doc_words": df["docstring"].map(n_words),
            "doc_chars": df["docstring"].str.len(),
            "para_words": df["docstring"].map(lambda d: n_words(first_paragraph(d))),
            "code_lines": df["code"].str.count("\n") + 1,
            "code_chars": df["code"].str.len(),
            "parse": df["code"].map(parse_status),
            "py2": df["code"].map(has_py2_marker),
            "lang": df["docstring"].map(lambda d: language_flag(first_paragraph(d))),
            "doc_in_code": [
                d.strip()[:40] in c for d, c in zip(df["docstring"], df["code"], strict=True)
            ],
        }
    )
    n = len(df)
    fail = m["parse"] == "fail"
    pii = pd.DataFrame([count_pii(t) for t in (df["code"] + "\n" + df["docstring"])])
    stats = {
        "n_rows": n,
        "expected_rows": EXPECTED_ROWS[df["split"].iloc[0]],
        "n_unique_ids": int(df["id"].nunique()),
        "n_missing": {c: int(df[c].isna().sum()) for c in df.columns},
        "n_empty_docstring": int((df["docstring"].str.strip() == "").sum()),
        "n_docstring_with_string_prefix": int(df["docstring"].str.match(_STRING_PREFIX).sum()),
        "n_docstring_not_found_in_code": int((~m["doc_in_code"]).sum()),
        "n_exact_duplicate_code": int(df["code"].duplicated().sum()),
        "n_exact_duplicate_docstring": int(df["docstring"].duplicated().sum()),
        "n_repos": int(df["repo"].nunique()),
        "docstring_words": describe(m["doc_words"]),
        "docstring_chars": describe(m["doc_chars"]),
        "first_paragraph_words": describe(m["para_words"]),
        "code_lines": describe(m["code_lines"]),
        "code_chars": describe(m["code_chars"]),
        "parse": {k: int(v) for k, v in m["parse"].value_counts().items()},
        "parse_fail_share": float(fail.mean()),
        "parse_fail_with_py2_marker": int((fail & m["py2"]).sum()),
        "parse_ok_with_py2_marker": int((~fail & m["py2"]).sum()),
        "docstring_under_3_words": int((m["doc_words"] < 3).sum()),
        "first_paragraph_under_3_words": int((m["para_words"] < 3).sum()),
        "language_flag_first_paragraph": {k: int(v) for k, v in m["lang"].value_counts().items()},
        "pii_records_with_match": {c: int((pii[c] > 0).sum()) for c in pii.columns},
    }
    return stats, m


# --------------------------------------------------------------------------------------------
# Markdown rendering
# --------------------------------------------------------------------------------------------


def _pct(k: int, n: int) -> str:
    return f"{k:,} ({100 * k / n:.2f}%)"


def _dist_table(stats: dict[str, dict], key: str) -> list[str]:
    cols = ["mean", "min", *[f"p{p}" for p in PERCENTILES], "max"]
    rows = [f"| split | {' | '.join(cols)} |", "|---" * (len(cols) + 1) + "|"]
    for s, st in stats.items():
        d = st[key]
        rows.append(
            f"| {s} | "
            + " | ".join(f"{d[c]:,.1f}" if c == "mean" else f"{d[c]:,.0f}" for c in cols)
            + " |"
        )
    return rows


def _truncate(text: str, max_lines: int, max_chars: int = 100) -> str:
    lines = text.splitlines()
    out = [ln if len(ln) <= max_chars else ln[: max_chars - 3] + "..." for ln in lines[:max_lines]]
    if len(lines) > max_lines:
        out.append(f"# ... ({len(lines) - max_lines} more lines)")
    return "\n".join(out)


def render_markdown(stats: dict[str, dict], examples: pd.DataFrame, results_name: str) -> str:
    """Build docs/data_stats.md."""
    L: list[str] = []
    L += [
        "# Data statistics — CodeSearchNet Python (interim, unfiltered)",
        "",
        f"Generated by `src/data_stats.py` from `data/interim/{{valid,test}}.parquet`; numbers "
        f"also in `results/{results_name}`. Source: `{HF_REPO_ID}` @ `{HF_REVISION}`. "
        "Nothing is filtered or modified here (filters come in Phase 3).",
        "",
        "## Rows per split",
        "",
        "| split | rows | expected (card / paper) | unique ids | repos | empty docstring "
        "| exact-duplicate code | exact-duplicate docstring |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for s, st in stats.items():
        n = st["n_rows"]
        L.append(
            f"| {s} | {n:,} | {st['expected_rows']:,} | {st['n_unique_ids']:,} | "
            f"{st['n_repos']:,} | {st['n_empty_docstring']:,} | "
            f"{_pct(st['n_exact_duplicate_code'], n)} | "
            f"{_pct(st['n_exact_duplicate_docstring'], n)} |"
        )
    missing = {s: sum(st["n_missing"].values()) for s, st in stats.items()}
    L += [
        "",
        f"Missing values (all columns): {missing}. Docstring not found verbatim (first 40 chars) "
        f"in `code`: "
        + ", ".join(f"{s} {st['n_docstring_not_found_in_code']:,}" for s, st in stats.items())
        + ".",
        "",
        "Upstream quirk: some `docstring` fields still start with a string prefix and quotes "
        '(e.g. `r"""Flat-top ...`): '
        + ", ".join(
            f"{s} {_pct(st['n_docstring_with_string_prefix'], st['n_rows'])}"
            for s, st in stats.items()
        )
        + ". Phase 3 must strip these from queries.",
        "",
        "## Length distributions",
        "",
        "Words = whitespace tokens. First paragraph = text before the first blank line "
        "(approximation of the Phase 3 query rule).",
        "",
    ]
    for key, title in [
        ("docstring_words", "Docstring length (words)"),
        ("docstring_chars", "Docstring length (characters)"),
        ("first_paragraph_words", "Docstring first paragraph (words)"),
        ("code_lines", "Code length (lines, docstring included)"),
        ("code_chars", "Code length (characters, docstring included)"),
    ]:
        L += [f"### {title}", "", *_dist_table(stats, key), ""]
    L += [
        "## Parsability with `ast.parse` (Python 3.11)",
        "",
        "`ok_dedent` = parses only after `textwrap.dedent`. Python-2 markers: print/exec "
        "statements, `except X, e`, `ur''`, old octal (`0777`), `raise E, msg`, "
        "`.has_key(`, `123L` (regex heuristic, applied to the whole function including its "
        "docstring, so 'parse ok but Py2 marker' mostly counts `.has_key(` calls and "
        "`print x` lines inside docstring examples).",
        "",
        "| split | ok | ok after dedent | fail | fail share | fails with Py2 marker "
        "| parse ok but Py2 marker |",
        "|---|---|---|---|---|---|---|",
    ]
    for s, st in stats.items():
        p, n = st["parse"], st["n_rows"]
        fails = p.get("fail", 0)
        L.append(
            f"| {s} | {p.get('ok', 0):,} | {p.get('ok_dedent', 0):,} | {fails:,} | "
            f"{100 * st['parse_fail_share']:.2f}% | "
            f"{_pct(st['parse_fail_with_py2_marker'], fails) if fails else '0'} | "
            f"{st['parse_ok_with_py2_marker']:,} |"
        )
    L += [
        "",
        "## Short and probably non-English docstrings",
        "",
        "Language flag on the first paragraph: `non_latin` = under 80% of letters ASCII; "
        "`latin_no_english_words` = at least 5 words and none from a small English "
        "function-word list. This is a rough heuristic for sizing the problem; the Phase 3 "
        "filter method is not decided yet.",
        "",
        "| split | docstring < 3 words | first paragraph < 3 words | non_latin "
        "| latin_no_english_words |",
        "|---|---|---|---|---|",
    ]
    for s, st in stats.items():
        n, lf = st["n_rows"], st["language_flag_first_paragraph"]
        L.append(
            f"| {s} | {_pct(st['docstring_under_3_words'], n)} | "
            f"{_pct(st['first_paragraph_under_3_words'], n)} | "
            f"{_pct(lf.get('non_latin', 0), n)} | {_pct(lf.get('latin_no_english_words', 0), n)} |"
        )
    L += [
        "",
        "## Personal data / secrets (records with at least one `mask_pii` match)",
        "",
        "| split | " + " | ".join(next(iter(stats.values()))["pii_records_with_match"]) + " |",
        "|---" * 6 + "|",
    ]
    for s, st in stats.items():
        L.append(
            f"| {s} | " + " | ".join(f"{v:,}" for v in st["pii_records_with_match"].values()) + " |"
        )
    L += [
        "",
        "## Five example records (valid split, seed 42, passed through `mask_pii`)",
        "",
        "Code is shown truncated; it is third-party code under its repository's own license "
        "(see docs/sources.md) and is quoted only as a short example.",
        "",
    ]
    for _, r in examples.iterrows():
        L += [
            f"### `{mask_pii(r['func_name'])}` — {mask_pii(r['repo'])} / {mask_pii(r['path'])}",
            "",
            f"- id: `{r['id']}`",
            f"- docstring (first paragraph): {mask_pii(first_paragraph(r['docstring']))!r}",
            "",
            "```python",
            mask_pii(_truncate(r["code"], 15)),
            "```",
            "",
        ]
    return "\n".join(L)


def main() -> None:
    """Compute statistics for both splits and write the markdown and JSON outputs."""
    stats: dict[str, dict] = {}
    frames = {}
    for s in SPLITS:
        df = load_interim(s)
        frames[s] = df
        stats[s], _ = split_stats(df)
        print(f"{s}: {stats[s]['n_rows']:,} rows, parse fail {stats[s]['parse_fail_share']:.2%}")
    examples = frames["valid"].sample(n=5, random_state=SEED)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    results_name = f"{ts}_data_stats.json"
    out_json = REPO_ROOT / "results" / results_name
    out_json.parent.mkdir(exist_ok=True)
    payload = {
        "name": "data_stats",
        "source": {"repo_id": HF_REPO_ID, "revision": HF_REVISION},
        "seed": SEED,
        "example_ids": examples["id"].tolist(),
        "splits": stats,
    }
    out_json.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    md = render_markdown(stats, examples, results_name)
    (REPO_ROOT / "docs" / "data_stats.md").write_text(md + "\n", encoding="utf-8")
    print(f"wrote docs/data_stats.md and results/{results_name}")


if __name__ == "__main__":
    main()
