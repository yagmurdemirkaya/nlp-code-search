"""Agreement of a fresh ``run_all --quick`` run with earlier quick runs (Phase 13b).

Compares, per method, the per-query ranks and the metrics of the newest quick run in
results/quick/ (gitignored) with every earlier quick run there, and writes the counts to a
committed, timestamped results JSON. The quick runs themselves stay gitignored; their SHA-256
values are recorded so the comparison is traceable.

    .venv/bin/python -m report.quick_agreement            # newest run vs all earlier runs
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from src.download_data import sha256_file
from src.evaluate import write_result

REPO = Path(__file__).resolve().parent.parent
QUICK_DIR = REPO / "results" / "quick"
METHODS = ("bm25_a", "bm25_c", "minilm", "unixcoder")


def run_prefixes(quick_dir: Path = QUICK_DIR) -> list[str]:
    """Timestamps of the quick runs that have a summary file, oldest first."""
    return sorted(p.name.split("_quick_")[0] for p in quick_dir.glob("*_quick_valid_summary.json"))


def load_run(prefix: str, method: str, quick_dir: Path = QUICK_DIR) -> tuple[dict, Path]:
    path = quick_dir / f"{prefix}_quick_valid_1k_{method}.json"
    return json.loads(path.read_text(encoding="utf-8")), path


def compare(new: str, refs: list[str], quick_dir: Path = QUICK_DIR) -> dict:
    """Per reference run and method: queries with a different rank, max metric difference."""
    out: dict[str, dict] = {}
    files: dict[str, str] = {}
    for ref in refs:
        per_method = {}
        for m in METHODS:
            a, pa = load_run(new, m, quick_dir)
            b, pb = load_run(ref, m, quick_dir)
            files[pa.name] = sha256_file(pa)
            files[pb.name] = sha256_file(pb)
            if a["per_query"]["ids"] != b["per_query"]["ids"]:
                raise ValueError(f"{m}: query ids differ between {new} and {ref}")
            ra, rb = a["per_query"]["ranks"], b["per_query"]["ranks"]
            per_method[m] = {
                "n_queries": len(ra),
                "ranks_differ": sum(x != y for x, y in zip(ra, rb, strict=True)),
                "max_abs_metric_diff": max(
                    abs(a["metrics"][k] - b["metrics"][k]) for k in a["metrics"]
                ),
            }
        out[ref] = per_method
    return {"by_reference_run": out, "files_sha256": files}


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else None)
    parser.add_argument("--new", help="timestamp prefix of the new run (default: newest)")
    args = parser.parse_args(argv)
    prefixes = run_prefixes()
    new = args.new or prefixes[-1]
    refs = [p for p in prefixes if p < new]
    if not refs:
        raise SystemExit("no earlier quick run to compare with")
    result = compare(new, refs)
    payload = {
        "name": "quick_run_agreement",
        "split": "valid",
        "pool_size": 1000,
        "n_queries": 1000,
        "method": (
            "run_all --quick (frozen BM25 a, BM25 c, MiniLM 128, UniXcoder 128)"
            " vs earlier quick runs"
        ),
        "params": {
            "new_run": new,
            "reference_runs": refs,
            "dense_embeddings": (
                "read from the checksum-verified cache in data/embeddings/ (not re-encoded)"
            ),
            "note": (
                "quick-run files are gitignored (results/quick/); their SHA-256 is recorded here"
            ),
        },
        "metrics": result["by_reference_run"],
        "files_sha256": result["files_sha256"],
    }
    path = write_result("quick_run_agreement", payload)
    print(f"wrote {path.relative_to(REPO)}")
    for ref, per in result["by_reference_run"].items():
        print(ref, {m: v["ranks_differ"] for m, v in per.items()})


if __name__ == "__main__":
    main()
