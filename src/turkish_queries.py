"""Phase 8a: export a sample of test queries for hand translation into Turkish.

No metric is computed here; the test split is only read to sample queries.

Sampling (fixed before export):
1. Start from the full final test pool (data/processed/test_pools.json, pool ``full``).
2. Drop queries whose meaning depends on code identifiers (:func:`identifier_reasons`), i.e.
   that contain a code-shaped token: backticks or a reST role, snake_case / dunder names,
   camelCase / PascalCase humps, dotted names (``os.path``, ``config.json``), call syntax
   (``foo(``) or code symbols (``= [ ] { } ->``). Plain words such as library names (``numpy``,
   ``json``) or ``True``/``None`` are not code-shaped and stay; translators keep them as-is.
3. Drop queries that :func:`src.privacy.mask_pii` would change (nothing masked gets translated).
4. Sort the eligible ids, permute them with ``numpy.random.default_rng(42)`` and take the first
   100, in permutation order. Rows 1-50 go to translator "Yağmur", rows 51-100 to "Toprak".

The CSV is filled in by hand by the team, so the script never overwrites it.

Usage:
    .venv/bin/python -m src.turkish_queries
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
SPLIT = "test"
POOL = "full"
TRANSLATORS = (("Yağmur", 50), ("Toprak", 50))
TODO_PATH = RESULTS_DIR / "turkish_queries_todo.csv"
CSV_COLUMNS = ["id", "query_en", "query_tr", "translator", "notes"]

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


def eligibility(df: pd.DataFrame) -> pd.DataFrame:
    """Per-row flags: ``identifier`` (code-shaped token), ``pii`` (mask_pii changes the query)."""
    out = pd.DataFrame({"id": df["id"].to_numpy()})
    out["identifier"] = [bool(identifier_reasons(q)) for q in df["query"]]
    out["pii"] = [mask_pii(q) != q for q in df["query"]]
    out["eligible"] = ~(out["identifier"] | out["pii"])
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
    """The to-do table: one row per sampled id, ``query_tr`` and ``notes`` left empty."""
    by_id = df.set_index("id")["query"]
    return pd.DataFrame(
        {
            "id": ids,
            "query_en": [by_id[i] for i in ids],
            "query_tr": "",
            "translator": assign_translators(len(ids)),
            "notes": "",
        },
        columns=CSV_COLUMNS,
    )


def write_todo(todo: pd.DataFrame, path: Path = TODO_PATH) -> None:
    """Write the CSV (UTF-8, all fields quoted); refuse to overwrite a (possibly filled) file."""
    with path.open("x", encoding="utf-8", newline="") as fh:
        todo.to_csv(fh, index=False, quoting=csv.QUOTE_ALL)


def main(argv: list[str] | None = None) -> None:
    argparse.ArgumentParser(description="Export test queries for Turkish translation.").parse_args(
        argv
    )
    if TODO_PATH.exists():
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
    write_todo(todo)
    path = write_result(
        "turkish_queries_sample",
        {
            "split": SPLIT,
            "pool": POOL,
            "pool_size": len(df),
            "seed": SEED,
            "n_sample": N_SAMPLE,
            "excluded_identifier": int(flags["identifier"].sum()),
            "excluded_pii": int((flags["pii"] & ~flags["identifier"]).sum()),
            "n_eligible": int(flags["eligible"].sum()),
            "identifier_pattern_counts": reason_counts,
            "identifier_patterns": {k: p.pattern for k, p in IDENTIFIER_PATTERNS.items()},
            "translators": dict(TRANSLATORS),
            "todo_csv": TODO_PATH.name,
            "ids": ids,
            "metrics": None,
        },
        ts=ts,
    )
    print(f"pool {len(df)}, eligible {int(flags['eligible'].sum())}, sampled {len(ids)}")
    print(f"wrote {TODO_PATH.relative_to(RESULTS_DIR.parent)} and {path.name}")


if __name__ == "__main__":
    main()
