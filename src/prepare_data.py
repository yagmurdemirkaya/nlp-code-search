"""Build queries, indexed documents and candidate pools from the interim CodeSearchNet files.

CLAUDE.md §3 rules 1-4 and 7:
- Query = first docstring paragraph, upstream string prefix/quotes stripped, cut at the first
  parameter/return/raise/example section line, whitespace collapsed (`extract_query`).
- Document = function code with its docstring removed via `ast` (parse only, never executed);
  a documented regex fallback handles code that does not parse (`strip_docstring`).
- Filters in order, each with removed/remaining counts (`apply_filters`).
- Nested pools 1k ⊂ 5k ⊂ full per split, seed 42, stored as id lists (`make_pools`).

Outputs: data/processed/{valid,test}.parquet, data/processed/{valid,test}_pools.json (both
checksummed in data/MANIFEST.json), results/<ts>_prepare_data.json, docs/data_prep.md and
docs/leakage_check.md. Examples in docs come from the valid split and pass through `mask_pii`.

Usage: .venv/bin/python -m src.prepare_data
"""

from __future__ import annotations

import ast
import json
import re
import unicodedata
import warnings
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

from src.download_data import (
    DATA_DIR,
    HF_REPO_ID,
    HF_REVISION,
    REPO_ROOT,
    load_interim,
    manifest_key,
    record_local_file,
    verify_file,
)
from src.privacy import mask_pii

SPLITS = ("valid", "test")
SEED = 42
POOL_SIZES: dict[str, int | None] = {"1k": 1_000, "5k": 5_000, "full": None}
MIN_QUERY_WORDS = 3
MAX_NON_LATIN_SHARE = 0.30
PROCESSED_DIR = DATA_DIR / "processed"
PROCESSED_COLUMNS = [
    "id",
    "split",
    "repo",
    "path",
    "func_name",
    "url",
    "query",
    "code",
    "strip_method",
]

# --------------------------------------------------------------------------------------------
# Rule 1: query extraction
# --------------------------------------------------------------------------------------------

# Upstream quirk: some `docstring` fields keep the literal's prefix and opening quotes.
_STRING_PREFIX = re.compile(r"""\A\s*[rRuUbB]{0,2}(?:\"\"\"|'''|"|')""")
# Doxygen style used by some repos: '"""!' marker line and a leading '@brief' tag.
_DOXYGEN_BRIEF = re.compile(r"\A\s*!?\s*(?:[@\\]brief\b[ \t]*)?")
_PARAGRAPH_BREAK = re.compile(r"\n[ \t]*\n")
# A line that starts a parameter/return/raise/example section (checked line by line).
_SECTION_LINE = re.compile(
    r"""(?ix)
    ^\s*(?:
        :(?!(?:[\w.-]+:)+`)[a-z_]\w*                # reST field (:param x:), not a role (:func:`f`)
      | @[a-z_]\w*                                  # epydoc: @param, @return
      | >>>                                         # doctest
      | [-=~]{3,}\s*$                               # numpy/reST underline
      | (?:args|arguments|kwargs|keyword\ args|keyword\ arguments|params?|parameters
        |returns?|return\ type|yields?|raises?|exceptions?|examples?|example\ usage
        |notes?|attributes|see\ also|references?|warnings?|todo|usage|other\ parameters)
        \s*:{1,2}\s*                                # Google style "Args:", "Returns::"
        (?:$|\S)
    )
    """
)
_SECTION_WORD = re.compile(
    r"(?i)^\s*(?:parameters|params|returns?|yields?|raises?|examples?|notes?|attributes"
    r"|see also|references|warnings?|other parameters)\s*$"
)
_UNDERLINE = re.compile(r"^\s*[-=~]{3,}\s*$")


def strip_string_prefix(docstring: str) -> str:
    """Remove a leading string-literal prefix and quotes (`r\"\"\"`, `u'`), if present."""
    return _STRING_PREFIX.sub("", docstring, count=1)


def first_paragraph(text: str) -> str:
    """Text before the first blank line (after stripping surrounding whitespace)."""
    return _PARAGRAPH_BREAK.split(text.strip(), maxsplit=1)[0]


def cut_sections(paragraph: str) -> str:
    """Keep the lines before the first section line (`:param`, `Args:`, numpy header, `>>>`).

    A numpy-style header is a section word ("Parameters", "Returns", ...) alone on its line, or
    any line directly followed by a `----` underline.
    """
    lines = paragraph.split("\n")
    for i, line in enumerate(lines):
        nxt = lines[i + 1] if i + 1 < len(lines) else ""
        if _SECTION_LINE.match(line) or _SECTION_WORD.match(line) or _UNDERLINE.match(nxt):
            return "\n".join(lines[:i])
    return paragraph


def normalize_ws(text: str) -> str:
    """Collapse all whitespace runs to single spaces and strip."""
    return " ".join(text.split())


def extract_query(docstring: str | None) -> str:
    """CLAUDE.md §3 rule 1: the query text derived from a raw `docstring` field."""
    if not docstring:
        return ""
    text = strip_string_prefix(docstring.replace("\r\n", "\n").replace("\r", "\n"))
    text = _DOXYGEN_BRIEF.sub("", text, count=1)
    text = cut_sections(first_paragraph(text))
    # Closing quotes can survive when the whole docstring is one line (`r"Text"`).
    return normalize_ws(text).rstrip("'\"").strip()


# --------------------------------------------------------------------------------------------
# Rule 2: docstring removal
# --------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class StripResult:
    """Stripped code and how it was obtained.

    method: 'ast' (docstring node removed), 'ast_none' (parses, no docstring node),
    'regex' (fallback removed a leading string literal), 'regex_none' (fallback found none).
    """

    code: str
    method: str
    n_removed: int


def _split_lines(code: str) -> list[str]:
    """Split like the tokenizer does (\\r\\n, \\r, \\n only), keeping line endings."""
    return re.findall(r"[^\r\n]*(?:\r\n|\r|\n)|[^\r\n]+$", code)


def _abs_offset(lines: list[str], lineno: int, col_bytes: int) -> int:
    """Character offset in the joined source of an ast (1-based line, UTF-8 byte col) position."""
    line = lines[lineno - 1]
    col = len(line.encode("utf-8")[:col_bytes].decode("utf-8", errors="ignore"))
    return sum(len(s) for s in lines[: lineno - 1]) + col


def _parse(code: str) -> ast.Module | None:
    """`ast.parse` with warnings silenced; None on failure. Code is never executed."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            return ast.parse(code)
        except (SyntaxError, ValueError):
            return None


def target_function(tree: ast.Module) -> ast.FunctionDef | ast.AsyncFunctionDef | None:
    """The record's function: the first top-level def, else the first def anywhere."""
    for node in tree.body:
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
            return node
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
            return node
    return None


def _docstring_node(fn: ast.FunctionDef | ast.AsyncFunctionDef) -> ast.Expr | None:
    """The function's docstring statement (first body statement that is a str constant)."""
    first = fn.body[0] if fn.body else None
    if (
        isinstance(first, ast.Expr)
        and isinstance(first.value, ast.Constant)
        and isinstance(first.value.value, str)
    ):
        return first
    return None


def _remove_span(code: str, start: int, end: int, only_stmt: bool) -> str:
    """Remove code[start:end] (a statement); whole lines if nothing else is on them.

    If the statement is the only one in the body, it is replaced by `pass` so the result stays
    valid Python.
    """
    line_start = code.rfind("\n", 0, start) + 1
    nl = code.find("\n", end)
    line_end = len(code) if nl == -1 else nl + 1
    prefix, suffix = code[line_start:start], code[end:line_end]
    if only_stmt:
        return code[:start] + "pass" + code[end:]
    if not prefix.strip() and not suffix.strip():
        return code[:line_start] + code[line_end:]
    m = re.match(r"[ \t]*;[ \t]*", code[end:])  # `"""doc"""; x = 1`
    return code[:start] + code[end + (m.end() if m else 0) :]


def strip_docstring_ast(code: str) -> StripResult | None:
    """Remove the target function's docstring via `ast` positions; None if the code doesn't parse.

    Repeats while the new first body statement is again a bare string (string "comments"
    directly after the docstring), so the result never exposes a docstring node.
    """
    tree = _parse(code)
    if tree is None:
        return None
    n_removed = 0
    for _ in range(10):
        fn = target_function(tree) if tree is not None else None
        node = _docstring_node(fn) if fn is not None else None
        if node is None:
            break
        lines = _split_lines(code)
        start = _abs_offset(lines, node.lineno, node.col_offset)
        end = _abs_offset(lines, node.end_lineno or node.lineno, node.end_col_offset or 0)
        code = _remove_span(code, start, end, only_stmt=len(fn.body) == 1)
        n_removed += 1
        tree = _parse(code)
        if tree is None:  # should not happen; fall back to the regex path
            return None
    return StripResult(code, "ast" if n_removed else "ast_none", n_removed)


_DEF = re.compile(r"(?m)^[ \t]*(?:async[ \t]+)?def[ \t]+\w+[ \t]*\(")
_STR_LIT = re.compile(
    r"""[rRuUbB]{0,2}(?:\"\"\"[\s\S]*?\"\"\"|'''[\s\S]*?'''|"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*')"""
)


def _header_end(code: str) -> int | None:
    """Index just after the `:` that ends the first `def` header, or None.

    Scans from the opening parenthesis, tracking bracket depth and skipping string literals.
    """
    m = _DEF.search(code)
    if m is None:
        return None
    i, depth = m.end() - 1, 0
    while i < len(code):
        ch = code[i]
        if ch in "\"'":
            lit = _STR_LIT.match(code, i)
            i = lit.end() if lit else i + 1
            continue
        if ch == "#":
            nl = code.find("\n", i)
            i = len(code) if nl == -1 else nl
            continue
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth -= 1
        elif ch == ":" and depth == 0:
            return i + 1
        i += 1
    return None


def strip_docstring_regex(code: str) -> StripResult:
    """Fallback for code `ast` cannot parse (mostly Python 2).

    After the first `def ...:` header, skip whitespace and comment lines; if the next token is a
    string literal (optional r/u/b prefix, triple or single quotes), remove it, and its whole
    line(s) when nothing else is on them.
    """
    end = _header_end(code)
    if end is None:
        return StripResult(code, "regex_none", 0)
    m = re.compile(r"(?:[ \t]*(?:#[^\n]*)?\\?\r?\n)*[ \t]*").match(code, end)
    start = m.end() if m else end
    lit = _STR_LIT.match(code, start)
    if lit is None:
        return StripResult(code, "regex_none", 0)
    return StripResult(_remove_span(code, lit.start(), lit.end(), only_stmt=False), "regex", 1)


def strip_docstring(code: str) -> StripResult:
    """CLAUDE.md §3 rule 2: code without the function's docstring (ast first, regex fallback)."""
    res = strip_docstring_ast(code)
    return res if res is not None else strip_docstring_regex(code)


def has_docstring_node(code: str) -> bool | None:
    """True/False whether the target function has a docstring per `ast`; None if unparsable."""
    tree = _parse(code)
    if tree is None:
        return None
    fn = target_function(tree)
    return fn is not None and _docstring_node(fn) is not None


# --------------------------------------------------------------------------------------------
# Rule 3: filters
# --------------------------------------------------------------------------------------------


def is_latin_letter(ch: str) -> bool:
    """True if `ch` is a letter of the Latin script (ASCII or accented, e.g. é, ß, ğ)."""
    return unicodedata.name(ch, "").startswith("LATIN")


def non_latin_share(text: str) -> float:
    """Share of alphabetic characters that are not Latin script; 0.0 if there are no letters."""
    letters = [c for c in text if c.isalpha()]
    if not letters:
        return 0.0
    return sum(not is_latin_letter(c) for c in letters) / len(letters)


def normalize_code(code: str) -> str:
    """Whitespace-normalized code for exact-duplicate detection."""
    return normalize_ws(code)


def normalize_query(query: str) -> str:
    """Case- and whitespace-normalized query for duplicate and leakage checks."""
    return normalize_ws(query).casefold()


def is_unusable(query: str, code: str, method: str) -> bool:
    """Empty/unusable after stripping.

    True if the query has no letters, the stripped code is empty, or the docstring could not be
    located as the function's docstring (`ast_none`: upstream text is a bare string elsewhere
    in the body; `regex_none`: fallback found no leading literal), so it may still leak.
    """
    return (
        not any(c.isalpha() for c in query)
        or not code.strip()
        or method in ("ast_none", "regex_none")
    )


def build_records(df: pd.DataFrame) -> pd.DataFrame:
    """Add `query`, stripped `code`, `strip_method`, `n_removed` and keep the original code."""
    stripped = [strip_docstring(c) for c in df["code"]]
    out = df[["id", "split", "repo", "path", "func_name", "url"]].copy()
    out["query"] = [extract_query(d) for d in df["docstring"]]
    out["code_original"] = df["code"].to_numpy()
    out["code"] = [s.code for s in stripped]
    out["strip_method"] = [s.method for s in stripped]
    out["n_removed"] = [s.n_removed for s in stripped]
    return out


def apply_filters(df: pd.DataFrame) -> tuple[pd.DataFrame, list[dict], dict[str, pd.DataFrame]]:
    """Apply the §3 rule 3 filters in order.

    Returns the surviving rows, a log of {step, removed, remaining}, and the removed rows per
    step (for inspection).
    """
    log = [{"step": "input", "removed": 0, "remaining": len(df)}]
    removed: dict[str, pd.DataFrame] = {}

    def step(name: str, drop: pd.Series) -> None:
        nonlocal df
        removed[name] = df[drop]
        df = df[~drop]
        log.append({"step": name, "removed": int(drop.sum()), "remaining": len(df)})

    step(
        "empty_or_unusable",
        pd.Series(
            [
                is_unusable(q, c, m)
                for q, c, m in zip(df["query"], df["code"], df["strip_method"], strict=True)
            ],
            index=df.index,
        ),
    )
    step("query_under_3_words", df["query"].map(lambda q: len(q.split()) < MIN_QUERY_WORDS))
    step("non_latin_query", df["query"].map(non_latin_share) > MAX_NON_LATIN_SHARE)
    step("duplicate_code", df["code"].map(normalize_code).duplicated(keep="first"))
    step("shared_query", df["query"].map(normalize_query).duplicated(keep=False))
    return df.reset_index(drop=True), log, removed


# --------------------------------------------------------------------------------------------
# Rule 7: nested pools
# --------------------------------------------------------------------------------------------


def make_pools(
    ids: list[str], seed: int = SEED, sizes: dict[str, int | None] | None = None
) -> dict[str, list[str]]:
    """Nested pools 1k ⊂ 5k ⊂ full: prefixes of one seeded permutation, each sorted by id.

    `sizes` maps pool name -> size (None = all ids); a size above len(ids) gives all ids.
    """
    sizes = POOL_SIZES if sizes is None else sizes
    order = np.random.default_rng(seed).permutation(len(ids))
    shuffled = [ids[i] for i in order]
    return {
        name: sorted(shuffled if size is None else shuffled[:size]) for name, size in sizes.items()
    }


# --------------------------------------------------------------------------------------------
# Leakage measure
# --------------------------------------------------------------------------------------------

_TOKEN = re.compile(r"[a-z0-9]+")


def overlap_tokens(text: str) -> set[str]:
    """Token types for the overlap measure: lowercase, split on non-alphanumerics (variant a)."""
    return set(_TOKEN.findall(text.lower()))


def query_coverage(query: str, code: str) -> float:
    """Share of the query's token types that also occur in the code (0.0 for an empty query)."""
    q = overlap_tokens(query)
    return len(q & overlap_tokens(code)) / len(q) if q else 0.0


def contains_query(code: str, query: str) -> bool:
    """True if the normalized query text occurs in the normalized code."""
    return normalize_query(query) in normalize_query(code)


# --------------------------------------------------------------------------------------------
# I/O
# --------------------------------------------------------------------------------------------


def processed_path(split: str) -> Path:
    """data/processed/<split>.parquet"""
    return PROCESSED_DIR / f"{split}.parquet"


def pools_path(split: str) -> Path:
    """data/processed/<split>_pools.json"""
    return PROCESSED_DIR / f"{split}_pools.json"


def load_processed(split: str) -> pd.DataFrame:
    """Verify and read data/processed/<split>.parquet."""
    path = processed_path(split)
    verify_file(path)
    return pd.read_parquet(path, engine="pyarrow")


def load_pools(split: str) -> dict[str, list[str]]:
    """Verify and read the nested pool id lists of a split."""
    path = pools_path(split)
    verify_file(path)
    return json.loads(path.read_text(encoding="utf-8"))["pools"]


def _truncate(text: str, max_lines: int, max_chars: int = 100) -> str:
    lines = text.splitlines()
    out = [ln if len(ln) <= max_chars else ln[: max_chars - 3] + "..." for ln in lines[:max_lines]]
    if len(lines) > max_lines:
        out.append(f"# ... ({len(lines) - max_lines} more lines)")
    return "\n".join(out)


def _fence(text: str) -> str:
    """A backtick fence longer than any backtick run inside `text`."""
    longest = max((len(m) for m in re.findall(r"`+", text)), default=0)
    return "`" * max(3, longest + 1)


def _md_cell(text: str) -> str:
    return text.replace("|", "\\|").replace("`", "'")


def _language_examples(
    before: pd.DataFrame, removed: pd.DataFrame, n: int = 10
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """10 removed queries (seeded sample) and the 10 kept queries closest to the threshold.

    Borderline kept = highest non-Latin share among the kept rows; if fewer than n have any
    non-Latin letter, the rest are kept queries with non-ASCII Latin letters (seeded sample).
    """
    rem = removed.sample(n=min(n, len(removed)), random_state=SEED)
    kept = before[~before["id"].isin(removed["id"])].copy()
    kept["share"] = kept["query"].map(non_latin_share)
    top = kept[kept["share"] > 0].sort_values(["share", "id"], ascending=[False, True]).head(n)
    if len(top) < n:
        accented = kept[(kept["share"] == 0) & ~kept["query"].map(str.isascii)]
        extra = accented.sample(n=min(n - len(top), len(accented)), random_state=SEED)
        top = pd.concat([top, extra])
    return rem, top


def render_prep_md(summary: dict, lang_removed: pd.DataFrame, lang_kept: pd.DataFrame) -> str:
    """docs/data_prep.md: filter table, stripping statistics and language-filter examples."""
    L = [
        "# Data preparation — CodeSearchNet Python (Phase 3)",
        "",
        f"Generated by `src/prepare_data.py` from `data/interim/{{valid,test}}.parquet` "
        f"(source `{HF_REPO_ID}` @ `{HF_REVISION}`); numbers also in "
        f"`results/{summary['results_file']}`.",
        "",
        "## Query extraction (CLAUDE.md §3 rule 1)",
        "",
        '1. Strip the upstream string prefix and opening quotes (`r"""`, `u\'`), and a '
        "Doxygen `!` marker and leading `@brief` tag (one valid-split repository writes "
        '`"""!\\n @brief Text`; without this, ~480 queries would be empty).',
        "2. Keep the first paragraph (text before the first blank line).",
        "3. Cut at the first section line: reST fields (`:param`, `:returns:`; reST roles such "
        "as ``:func:`x` `` at line start are text and are kept), epydoc `@param`, Google "
        "headers (`Args:`, `Returns:`, `Raises:`, `Example:`, ...), numpy headers (a section "
        "word alone on its line, or any line followed by a `----` underline), doctest `>>>`.",
        "4. Collapse whitespace; drop closing quotes of one-line literals.",
        "",
        "## Filters (CLAUDE.md §3 rule 3, applied in this order)",
        "",
        "| step | valid removed | valid remaining | test removed | test remaining |",
        "|---|---|---|---|---|",
    ]
    v, t = summary["splits"]["valid"]["filters"], summary["splits"]["test"]["filters"]
    for a, b in zip(v, t, strict=True):
        L.append(
            f"| {a['step']} | {a['removed']:,} | {a['remaining']:,} | {b['removed']:,} | "
            f"{b['remaining']:,} |"
        )
    L += [
        "",
        "- `empty_or_unusable`: query has no letters after extraction (empty, or the docstring "
        "starts with a section such as `Parameters`/`:param`), stripped code is empty, or the "
        "docstring could not be located (`ast_none`: the upstream `docstring` is a bare string "
        "in the middle of the body, e.g. a note before a loop, so it would leak and is not a "
        "function summary; `regex_none`: the fallback found no leading literal).",
        "- `query_under_3_words`: fewer than 3 whitespace-separated words.",
        f"- `non_latin_query`: more than {MAX_NON_LATIN_SHARE:.0%} of the query's letters are "
        "not Latin script (Unicode character name does not start with `LATIN`). Latin-script "
        "non-English queries remain (documented limitation).",
        "- `duplicate_code`: whitespace-normalized stripped code seen before (first by id kept).",
        "- `shared_query`: the case/whitespace-normalized query occurs for more than one "
        "remaining function; all of them are dropped.",
        "",
        "## Docstring removal (CLAUDE.md §3 rule 2), all rows before filtering",
        "",
        "`ast` = docstring node removed via `ast` positions; `ast_none` = parses, no docstring "
        "node; `regex` = fallback (code does not parse) removed a leading string literal; "
        "`regex_none` = fallback found no literal. `extra` = rows where a second bare string "
        "directly after the docstring was also removed (otherwise it would become the new "
        "docstring node). Docstring-only bodies get `pass` so the result still parses.",
        "",
        "| split | rows | ast | ast_none | regex (fallback) | regex_none | fallback share "
        "| extra strings removed | fallback after filters |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for s, st in summary["splits"].items():
        m = st["strip_methods"]
        fb = m.get("regex", 0) + m.get("regex_none", 0)
        L.append(
            f"| {s} | {st['n_input']:,} | {m.get('ast', 0):,} | {m.get('ast_none', 0):,} | "
            f"{m.get('regex', 0):,} | {m.get('regex_none', 0):,} | "
            f"{100 * fb / st['n_input']:.2f}% | {st['n_extra_strings_removed']:,} | "
            f"{st['fallback_after_filters']:,} |"
        )
    L += [
        "",
        "## Pools (CLAUDE.md §3 rule 7)",
        "",
        "Nested prefixes of one `numpy.random.default_rng(42)` permutation of the surviving ids; "
        "each list stored sorted by id in `data/processed/<split>_pools.json`.",
        "",
        "| split | 1k | 5k | full |",
        "|---|---|---|---|",
    ]
    for s, st in summary["splits"].items():
        p = st["pool_sizes"]
        L.append(f"| {s} | {p['1k']:,} | {p['5k']:,} | {p['full']:,} |")
    L += [
        "",
        "## Language filter examples (valid split, masked with `mask_pii`)",
        "",
        "### 10 removed queries (random sample, seed 42)",
        "",
        "| id | non-Latin share | query |",
        "|---|---|---|",
    ]
    for _, r in lang_removed.iterrows():
        L.append(
            f"| {r['id']} | {non_latin_share(r['query']):.2f} | "
            f"{_md_cell(mask_pii(r['query'])[:160])} |"
        )
    L += [
        "",
        "### 10 borderline kept queries",
        "",
        "Highest non-Latin share among kept queries; filled with queries containing accented "
        "Latin letters if fewer than 10 have any non-Latin letter.",
        "",
        "| id | non-Latin share | query |",
        "|---|---|---|",
    ]
    for _, r in lang_kept.iterrows():
        L.append(
            f"| {r['id']} | {non_latin_share(r['query']):.2f} | "
            f"{_md_cell(mask_pii(r['query'])[:160])} |"
        )
    return "\n".join(L) + "\n"


def render_leakage_md(summary: dict, pairs: pd.DataFrame) -> str:
    """docs/leakage_check.md: overlap before/after stripping and 20 pairs for manual review."""
    L = [
        "# Leakage check — query vs. indexed code (Phase 3)",
        "",
        f"Generated by `src/prepare_data.py`; numbers in `results/{summary['results_file']}`. "
        "Automated checks live in `tests/test_prepare_data.py` (synthetic cases) and "
        "`tests/test_processed_data.py` (runs on the real processed files when present).",
        "",
        "## Query–code token overlap",
        "",
        "Coverage = share of a query's token types (lowercase, split on non-alphanumerics; "
        "tokenization variant a) that also occur in the code. Averaged over the final filtered "
        "functions of each split. `before` = original code with docstring, `after` = indexed "
        "code. `contains query` = normalized query text found verbatim in the code.",
        "",
        "| split | n | mean coverage before | mean coverage after | contains query before "
        "| contains query after |",
        "|---|---|---|---|---|---|",
    ]
    for s, st in summary["splits"].items():
        o = st["overlap"]
        L.append(
            f"| {s} | {st['pool_sizes']['full']:,} | {o['coverage_before']:.3f} | "
            f"{o['coverage_after']:.3f} | {o['contains_query_before']:,} | "
            f"{o['contains_query_after']:,} |"
        )
    L += [
        "",
        "Some overlap after stripping is expected and legitimate: function names, argument "
        "names and comments share words with the docstring.",
        "",
        "The remaining `contains query after` cases were inspected: in every one the original "
        "function also repeats the summary outside the docstring, in a comment (`# Run the "
        "example coroutine.`) or a log/error message string. "
        "`test_no_document_contains_its_own_query` enforces exactly this: a query may survive "
        "only if it occurred at least twice in the original code and stripping removed one "
        "occurrence. These rows are kept (no filter for them in §3 rule 3); ids: "
        + "; ".join(
            f"{s} " + ", ".join(st["overlap"]["contains_query_after_ids"])
            for s, st in summary["splits"].items()
        )
        + ".",
        "",
        "## 20 random (query, indexed code) pairs — valid split, seed 42",
        "",
        "Masked with `mask_pii`; code truncated to 25 lines. Each example is third-party code "
        "under its source repository's license (repository shown as attribution).",
        "",
        "Reviewer: tick each pair if the docstring is gone and the query reads as a sensible "
        "natural-language description.",
        "",
    ]
    for k, (_, r) in enumerate(pairs.iterrows(), start=1):
        code = mask_pii(_truncate(r["code"], 25))
        fence = _fence(code)
        L += [
            f"### {k}. `{r['func_name']}` — {r['repo']} / {r['path']}",
            "",
            f"- id: `{r['id']}`, strip method: `{r['strip_method']}`",
            f"- query: {mask_pii(r['query'])!r}",
            "- [ ] docstring removed, query OK",
            "",
            f"{fence}python",
            code,
            fence,
            "",
        ]
    return "\n".join(L)


def process_split(split: str) -> tuple[pd.DataFrame, dict, dict[str, pd.DataFrame], pd.DataFrame]:
    """Build records, filter, and compute statistics for one split."""
    raw = load_interim(split)
    records = build_records(raw)
    final, log, removed = apply_filters(records)
    methods = records["strip_method"].value_counts()
    cov_before = [
        query_coverage(q, c) for q, c in zip(final["query"], final["code_original"], strict=True)
    ]
    cov_after = [query_coverage(q, c) for q, c in zip(final["query"], final["code"], strict=True)]
    stats = {
        "n_input": len(records),
        "filters": log,
        "strip_methods": {k: int(v) for k, v in methods.items()},
        "n_extra_strings_removed": int((records["n_removed"] > 1).sum()),
        "fallback_after_filters": int(final["strip_method"].str.startswith("regex").sum()),
        "overlap": {
            "tokenization": "lowercase, split on [^a-z0-9] (variant a)",
            "coverage_before": float(np.mean(cov_before)),
            "coverage_after": float(np.mean(cov_after)),
            "contains_query_before": int(
                sum(map(contains_query, final["code_original"], final["query"]))
            ),
            "contains_query_after": int(sum(map(contains_query, final["code"], final["query"]))),
            "contains_query_after_ids": [
                i
                for i, c, q in zip(final["id"], final["code"], final["query"], strict=True)
                if contains_query(c, q)
            ],
        },
    }
    return final, stats, removed, records


def main() -> None:
    """Prepare both splits and write processed data, pools, manifest entries, docs and results."""
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    results_name = f"{ts}_prepare_data.json"
    summary: dict = {
        "name": "prepare_data",
        "results_file": results_name,
        "source": {"repo_id": HF_REPO_ID, "revision": HF_REVISION},
        "seed": SEED,
        "params": {
            "min_query_words": MIN_QUERY_WORDS,
            "max_non_latin_share": MAX_NON_LATIN_SHARE,
            "pool_sizes": POOL_SIZES,
        },
        "splits": {},
        "files": {},
    }
    lang_examples = None
    leakage_pairs = None
    for split in SPLITS:
        final, stats, removed, records = process_split(split)
        pools = make_pools(final["id"].tolist())
        stats["pool_sizes"] = {k: len(v) for k, v in pools.items()}
        summary["splits"][split] = stats

        out = processed_path(split)
        final[PROCESSED_COLUMNS].to_parquet(out, engine="pyarrow", index=False)
        pools_file = pools_path(split)
        pools_file.write_text(
            json.dumps({"split": split, "seed": SEED, "pools": pools}, indent=1) + "\n",
            encoding="utf-8",
        )
        for path, note in [
            (out, f"generated by src/prepare_data.py from interim/{split}.parquet"),
            (pools_file, f"generated by src/prepare_data.py (nested pools, seed {SEED})"),
        ]:
            summary["files"][manifest_key(path)] = record_local_file(path, note)

        if split == "valid":
            before_lang = records[
                ~records["id"].isin(removed["empty_or_unusable"]["id"])
                & ~records["id"].isin(removed["query_under_3_words"]["id"])
            ]
            lang_examples = _language_examples(before_lang, removed["non_latin_query"])
            leakage_pairs = final.sample(n=20, random_state=SEED)
            summary["example_ids"] = {
                "language_removed": lang_examples[0]["id"].tolist(),
                "language_kept": lang_examples[1]["id"].tolist(),
                "leakage_pairs": leakage_pairs["id"].tolist(),
            }
        o = stats["overlap"]
        print(
            f"{split}: {stats['n_input']:,} -> {len(final):,} | fallback "
            f"{stats['strip_methods'].get('regex', 0)} | coverage {o['coverage_before']:.3f}"
            f" -> {o['coverage_after']:.3f} | contains query after {o['contains_query_after']}"
        )

    out_json = REPO_ROOT / "results" / results_name
    out_json.parent.mkdir(exist_ok=True)
    out_json.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    assert lang_examples is not None and leakage_pairs is not None
    docs = REPO_ROOT / "docs"
    (docs / "data_prep.md").write_text(render_prep_md(summary, *lang_examples), encoding="utf-8")
    (docs / "leakage_check.md").write_text(
        render_leakage_md(summary, leakage_pairs), encoding="utf-8"
    )
    print(f"wrote docs/data_prep.md, docs/leakage_check.md, results/{results_name}")


if __name__ == "__main__":
    main()
