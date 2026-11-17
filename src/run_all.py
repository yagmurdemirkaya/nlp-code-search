"""Reproduce every experiment with one command.

Writes results/<timestamp>_<name>.json files; report numbers come only from these files.

Full run (``.venv/bin/python -m src.run_all``), in order:

1. Phase 2: pinned CodeSearchNet download (``src.download_data``).
2. Phase 3: queries, docstring removal, filters, pools (``src.prepare_data``; rewrites
   docs/data_prep.md and docs/leakage_check.md).
3. Phase 4: BM25 tokenization ablation and k1/b grid on valid, then the b = 1.0 extension
   (``src.bm25_experiments``).
4. Phase 5: dense retrieval on valid at max length 256/512, then the 128 extension
   (``src.dense_experiments``; downloads the pinned model weights first).
5. Phase 6: the FINAL TEST RUN with the frozen configuration (``src.final_experiments``). This
   re-runs the test evaluation of a configuration that was frozen before the first test run; it
   is a reproduction, not a new selection.

Quick smoke test (``--quick``): makes sure the data and model weights exist (downloads and
prepares only if missing), then runs the Phase 6 pipeline on the valid 1k pool into
results/quick/ (gitignored). It never touches the test split. On CPU it takes a few minutes.
"""

from __future__ import annotations

import argparse
import time
from collections.abc import Callable, Sequence
from pathlib import Path

from src.evaluate import RESULTS_DIR

STEPS = ("data", "bm25", "dense", "final")


def _new_file(pattern: str, before: set[Path]) -> str:
    """Name of the single results file matching ``pattern`` created since ``before``."""
    new = sorted(set(RESULTS_DIR.glob(pattern)) - before)
    if len(new) != 1:
        raise RuntimeError(f"expected one new {pattern}, found {[p.name for p in new]}")
    return new[0].name


def _snapshot(pattern: str) -> set[Path]:
    return set(RESULTS_DIR.glob(pattern))


def ensure_models() -> None:
    """Download (or re-verify) the pinned weights of the two dense models."""
    from src.dense_search import MODELS, download_model

    for key in ("minilm", "unixcoder"):
        download_model(MODELS[key])


def ensure_data(force: bool = False) -> None:
    """Download and prepare the data; with ``force=False`` only if processed files are missing."""
    from src import download_data, prepare_data

    have = all(
        prepare_data.processed_path(s).exists() and prepare_data.pools_path(s).exists()
        for s in ("valid", "test")
    )
    if have and not force:
        print("data: processed files present (checksums are verified on load)")
        return
    download_data.main()
    prepare_data.main()


def run_bm25() -> None:
    from src import bm25_experiments

    pattern = "*_bm25_valid_phase4_summary.json"
    before = _snapshot(pattern)
    bm25_experiments.main(["--split", "valid"])
    summary = _new_file(pattern, before)
    bm25_experiments.main(["--split", "valid", "--stage", "b-extension",
                           "--previous-summary", summary])  # fmt: skip


def run_dense() -> None:
    from src import dense_experiments

    ensure_models()
    pattern = "*_dense_valid_phase5_summary.json"
    before = _snapshot(pattern)
    dense_experiments.main(["--split", "valid"])
    summary = _new_file(pattern, before)
    dense_experiments.main(["--split", "valid", "--stage", "len-extension",
                            "--previous-summary", summary])  # fmt: skip


def run_final_test() -> None:
    from src.final_experiments import run_final

    ensure_models()
    run_final(final_test_run=True)


def run_quick() -> None:
    from src.final_experiments import run_final

    ensure_data(force=False)
    ensure_models()
    run_final(quick=True)


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--quick", action="store_true", help="valid 1k smoke test (no test split)")
    parser.add_argument("--only", nargs="+", choices=STEPS, help="run only these steps, in order")
    args = parser.parse_args(argv)
    if args.quick:
        if args.only:
            parser.error("--quick cannot be combined with --only")
        steps: list[tuple[str, Callable[[], None]]] = [("quick", run_quick)]
    else:
        table = {"data": lambda: ensure_data(force=True), "bm25": run_bm25,
                 "dense": run_dense, "final": run_final_test}  # fmt: skip
        steps = [(s, table[s]) for s in STEPS if not args.only or s in args.only]
    for name, fn in steps:
        t0 = time.perf_counter()
        print(f"== {name} ==")
        fn()
        print(f"== {name} done in {time.perf_counter() - t0:.0f}s ==")


if __name__ == "__main__":
    main()
