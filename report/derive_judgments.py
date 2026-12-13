"""Judgment-disagreement counts of the 99 real queries (Phase 13b).

Reads the pinned, checksum-verified annotationStore.csv (github/CodeSearchNet, MIT) with the
stdlib-csv loader of ``src.real_queries`` (untrusted text, never executed) and counts, for the
Python rows: query-function pairs, pairs judged more than once, and pairs whose judgments
differ. No retrieval, no split is touched.

    .venv/bin/python -m report.derive_judgments
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.download_data import verify_file
from src.evaluate import write_result
from src.real_queries import ANNOTATIONS_FILE, GH_COMMIT, GH_REPO, load_annotations

REPO = Path(__file__).resolve().parent.parent


def judgment_counts(ann: pd.DataFrame, language: str = "Python") -> dict:
    """Counts over (query, url) pairs of one language."""
    py = ann[ann["language"] == language]
    agg = py.groupby(["query", "url"])["relevance"].agg(["size", "nunique"])
    multi = agg["size"] > 1
    differ = agg["nunique"] > 1
    return {
        "language": language,
        "rows": int(len(py)),
        "queries": int(py["query"].nunique()),
        "distinct_urls": int(py["url"].nunique()),
        "pairs": int(len(agg)),
        "pairs_judged_more_than_once": int(multi.sum()),
        "pairs_with_disagreement": int(differ.sum()),
        "pairs_with_disagreement_among_multi": int((differ & multi).sum()),
    }


def main() -> None:
    sha = verify_file(ANNOTATIONS_FILE.local)
    counts = judgment_counts(load_annotations())
    payload = {
        "name": "real_query_judgments",
        "split": "none (annotation file only)",
        "pool_size": None,
        "n_queries": counts["queries"],
        "method": "count annotationStore.csv judgments per (query, url) pair",
        "params": {
            "source": f"{GH_REPO}@{GH_COMMIT}/{ANNOTATIONS_FILE.path}",
            "source_sha256": sha,
            "pair": "(stripped query text, stripped GitHub URL)",
            "disagreement": "more than one distinct relevance grade for the pair",
        },
        "metrics": counts,
    }
    path = write_result("real_query_judgments", payload)
    print(f"wrote {path.relative_to(REPO)}: {counts}")


if __name__ == "__main__":
    main()
