"""nDCG@10 of the main test table, derived from the stored per-query ranks (Phase 13b).

No model is loaded, no search is run and the test split is not re-evaluated: the ranks are read
from the committed FINAL TEST RUN result files (Phase 6, Phase 7 hybrid). With one relevant
document per query (§3 rule 4) nDCG@10 = 1 / log2(rank + 1) if rank <= 10, else 0
(``src.evaluate.ndcg_at_k_from_ranks``). As a consistency check the stored MRR@10 and
Recall@1/5/10 are recomputed from the same ranks and must match.

    .venv/bin/python -m report.derive_ndcg
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from src.download_data import sha256_file
from src.evaluate import ndcg_at_k_from_ranks, retrieval_metrics, write_result

REPO = Path(__file__).resolve().parent.parent
SOURCES = {
    "bm25_a": "results/20261117_160327_final_test_full_bm25_a.json",
    "bm25_c": "results/20261117_160327_final_test_full_bm25_c.json",
    "minilm": "results/20261117_160327_final_test_full_minilm.json",
    "unixcoder": "results/20261117_160327_final_test_full_unixcoder.json",
    "hybrid": "results/20261128_223226_hybrid_test_full_rrf_c-2.json",
}
K = 10
TOL = 1e-12


def derive(sources: dict[str, str] = SOURCES, repo: Path = REPO) -> dict:
    """Payload with per-method nDCG@10 and the recomputed stored metrics."""
    methods: dict[str, dict] = {}
    ids_ref: list[str] | None = None
    for key, rel in sources.items():
        path = repo / rel
        run = json.loads(path.read_text(encoding="utf-8"))
        if run["split"] != "test":
            raise ValueError(f"{rel}: split {run['split']!r}, expected test")
        ids = run["per_query"]["ids"]
        ranks = np.asarray(run["per_query"]["ranks"], dtype=float)
        if ids_ref is None:
            ids_ref = ids
        elif ids != ids_ref:
            raise ValueError(f"{rel}: query ids differ from {next(iter(sources.values()))}")
        recomputed = retrieval_metrics(ranks)
        for name, value in recomputed.items():
            if abs(value - run["metrics"][name]) > TOL:
                raise ValueError(
                    f"{rel}: recomputed {name} {value} != stored {run['metrics'][name]}"
                )
        methods[key] = {
            "source": rel,
            "source_sha256": sha256_file(path),
            "n_queries": len(ids),
            "pool_size": run["pool_size"],
            "nDCG@10": float(ndcg_at_k_from_ranks(ranks, K).mean()),
            "stored_metrics_recomputed": recomputed,
        }
    return {
        "name": "ndcg_from_ranks",
        "split": "test",
        "pool_size": methods["bm25_a"]["pool_size"],
        "n_queries": methods["bm25_a"]["n_queries"],
        "method": "derived from stored per-query ranks (no search, no model, no test re-run)",
        "params": {
            "k": K,
            "formula": "1/log2(rank+1) if rank <= k else 0; one relevant document per query",
            "ranks": "pessimistic tie rule, as stored by the source runs",
        },
        "metrics": {key: m["nDCG@10"] for key, m in methods.items()},
        "methods": methods,
        "per_query_source": (
            "not repeated here: per-query ranks are in each source file (per_query.ranks)"
        ),
    }


def main() -> None:
    path = write_result("ndcg_from_ranks", derive())
    print(f"wrote {path.relative_to(REPO)}")


if __name__ == "__main__":
    main()
