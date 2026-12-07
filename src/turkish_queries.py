"""Phase 8a: export a sample of test queries for hand translation into Turkish.

No metric is computed here; the test split is only read to sample queries.

Sampling (team decisions, fixed before export):
1. Start from the full final test pool (data/processed/test_pools.json, pool ``full``).
2. Drop queries whose meaning depends on code identifiers (:func:`identifier_reasons`), i.e.
   that contain a code-shaped token: backticks or a reST role, snake_case / dunder names,
   camelCase / PascalCase humps, dotted names (``os.path``, ``config.json``), call syntax
   (``foo(``) or code symbols (``= [ ] { } ->``). Plain words such as library names (``numpy``,
   ``json``) or ``True``/``None`` are not code-shaped and stay; translators keep them as-is.
3. Drop queries that :func:`src.privacy.mask_pii` would change (nothing masked gets translated).
4. Drop queries longer than :data:`MAX_QUERY_WORDS` whitespace-separated words.
5. Sort the eligible ids, permute them with ``numpy.random.default_rng(42)`` and take the first
   100, in permutation order. Rows 1-50 go to translator "Yağmur", rows 51-100 to "Toprak".

The resulting sample is biased toward plain-language queries; this is acceptable because Phase 8b
compares the same queries in English and Turkish.

The CSV is filled in by hand by the team, so the script never overwrites it, except with
``--overwrite-unfilled``, which replaces it only while every ``query_tr`` and ``notes`` is empty.

Usage:
    .venv/bin/python -m src.turkish_queries [--overwrite-unfilled]
"""

from __future__ import annotations

import argparse
import csv
import re
from pathlib import Path

import numpy as np
import pandas as pd

from src.evaluate import RESULTS_DIR, timestamp, write_result
from src.prepare_data import load_pools, load_processed
from src.privacy import mask_pii

SEED = 42
N_SAMPLE = 100
MAX_QUERY_WORDS = 30
SPLIT = "test"
POOL = "full"
TRANSLATORS = (("Yağmur", 50), ("Toprak", 50))
TODO_PATH = RESULTS_DIR / "turkish_queries_todo.csv"
CSV_COLUMNS = ["id", "query_en", "query_tr", "translator", "notes", "source"]
# Cells that block --overwrite-unfilled when non-empty. ``query_tr_draft`` (AI drafts, added
# after the export when the method changed to post-editing) is guarded too, so a re-export can
# never wipe them.
HAND_FILLED_COLUMNS = ("query_tr", "notes", "query_tr_draft")

IDENTIFIER_PATTERNS: dict[str, re.Pattern[str]] = {
    "backtick_or_role": re.compile(r"`|:[a-z]+:`"),
    "snake_or_dunder": re.compile(r"[A-Za-z0-9]_[A-Za-z0-9]|\b__\w|\w__\b"),
    "camel_case": re.compile(r"[a-z][A-Z]"),
    "dotted_name": re.compile(r"\b[A-Za-z_]\w+\.[A-Za-z_]\w+"),
    "call_syntax": re.compile(r"\w\("),
    "code_symbol": re.compile(r"[=\[\]{}]|->"),
}


def identifier_reasons(query: str) -> list[str]:
    """Names of the identifier patterns found in ``query`` (empty = translatable)."""
    return [name for name, pat in IDENTIFIER_PATTERNS.items() if pat.search(query)]


def n_words(query: str) -> int:
    """Number of whitespace-separated words."""
    return len(query.split())


def eligibility(df: pd.DataFrame, max_words: int = MAX_QUERY_WORDS) -> pd.DataFrame:
    """Per-row flags: ``identifier`` (code-shaped token), ``pii`` (mask_pii changes the query),
    ``too_long`` (more than ``max_words`` words) and ``eligible`` (none of them)."""
    out = pd.DataFrame({"id": df["id"].to_numpy()})
    out["identifier"] = [bool(identifier_reasons(q)) for q in df["query"]]
    out["pii"] = [mask_pii(q) != q for q in df["query"]]
    out["too_long"] = [n_words(q) > max_words for q in df["query"]]
    out["eligible"] = ~(out["identifier"] | out["pii"] | out["too_long"])
    return out


def sample_ids(eligible_ids: list[str], n: int, seed: int = SEED) -> list[str]:
    """First ``n`` of a ``default_rng(seed)`` permutation of the sorted ids."""
    ids = sorted(eligible_ids)
    if len(ids) < n:
        raise ValueError(f"only {len(ids)} eligible ids, need {n}")
    order = np.random.default_rng(seed).permutation(len(ids))
    return [ids[i] for i in order[:n]]


def assign_translators(n: int) -> list[str]:
    """Translator name per row, in the fixed blocks of :data:`TRANSLATORS`."""
    names = [name for name, count in TRANSLATORS for _ in range(count)]
    if len(names) != n:
        raise ValueError(f"translator blocks cover {len(names)} rows, not {n}")
    return names


def build_todo(df: pd.DataFrame, ids: list[str]) -> pd.DataFrame:
    """The to-do table: one row per sampled id, ``query_tr`` and ``notes`` left empty,
    ``source`` = the function's GitHub URL (repository attribution)."""
    by_id = df.set_index("id")
    return pd.DataFrame(
        {
            "id": ids,
            "query_en": [by_id.at[i, "query"] for i in ids],
            "query_tr": "",
            "translator": assign_translators(len(ids)),
            "notes": "",
            "source": [by_id.at[i, "url"] for i in ids],
        },
        columns=CSV_COLUMNS,
    )


def is_unfilled(path: Path) -> bool:
    """True if every guarded cell (:data:`HAND_FILLED_COLUMNS`) of the CSV at ``path`` is empty."""
    with path.open(encoding="utf-8", newline="") as fh:
        return all(
            not (row.get(col) or "").strip()
            for row in csv.DictReader(fh)
            for col in HAND_FILLED_COLUMNS
        )


def write_todo(
    todo: pd.DataFrame, path: Path = TODO_PATH, overwrite_unfilled: bool = False
) -> None:
    """Write the CSV (UTF-8, all fields quoted). An existing file is never overwritten, unless
    ``overwrite_unfilled`` is set and the file holds no hand-filled content yet."""
    mode = "x"
    if overwrite_unfilled and path.exists():
        if not is_unfilled(path):
            raise FileExistsError(f"{path} already holds translations or notes; not overwriting")
        mode = "w"
    with path.open(mode, encoding="utf-8", newline="") as fh:
        todo.to_csv(fh, index=False, quoting=csv.QUOTE_ALL)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Export test queries for Turkish translation.")
    parser.add_argument(
        "--overwrite-unfilled",
        action="store_true",
        help="replace an existing CSV only if all query_tr and notes cells are empty",
    )
    args = parser.parse_args(argv)
    if TODO_PATH.exists() and not args.overwrite_unfilled:
        raise SystemExit(f"{TODO_PATH} exists (it may hold translations); not overwriting")
    df = load_processed(SPLIT)
    pool_ids = set(load_pools(SPLIT)[POOL])
    df = df[df["id"].isin(pool_ids)].reset_index(drop=True)
    flags = eligibility(df)
    reason_counts = {
        name: int(sum(bool(pat.search(q)) for q in df["query"]))
        for name, pat in IDENTIFIER_PATTERNS.items()
    }
    ids = sample_ids(flags.loc[flags["eligible"], "id"].tolist(), N_SAMPLE)
    todo = build_todo(df, ids)
    ts = timestamp()
    write_todo(todo, overwrite_unfilled=args.overwrite_unfilled)
    ident, pii, long_ = flags["identifier"], flags["pii"], flags["too_long"]
    path = write_result(
        "turkish_queries_sample",
        {
            "split": SPLIT,
            "pool": POOL,
            "pool_size": len(df),
            "seed": SEED,
            "n_sample": N_SAMPLE,
            "max_query_words": MAX_QUERY_WORDS,
            "excluded_identifier": int(ident.sum()),
            "excluded_pii": int((pii & ~ident).sum()),
            "excluded_too_long": int((long_ & ~ident & ~pii).sum()),
            "n_eligible": int(flags["eligible"].sum()),
            "identifier_pattern_counts": reason_counts,
            "identifier_patterns": {k: p.pattern for k, p in IDENTIFIER_PATTERNS.items()},
            "translators": dict(TRANSLATORS),
            "todo_csv": TODO_PATH.name,
            "csv_columns": CSV_COLUMNS,
            "ids": ids,
            "metrics": None,
        },
        ts=ts,
    )
    print(f"pool {len(df)}, eligible {int(flags['eligible'].sum())}, sampled {len(ids)}")
    print(f"wrote {TODO_PATH.relative_to(RESULTS_DIR.parent)} and {path.name}")


if __name__ == "__main__":
    main()
