"""Phase 9: error analysis of the final test results (9a export, 9b label analysis).

Phase 9a (export, ``python -m src.error_analysis export``)
----------------------------------------------------------
Reads the stored per-query ranks of the Phase 6 FINAL TEST RUN (full test pool) and the Phase 7
hybrid run. **No metric is computed on test.** The user's Phase 9a prompt allows reading the final
test results to sample failures.

- Methods compared: best BM25 (tokenization c, robertson, k1 1.5, b 1.0) and the best dense model,
  MiniLM len 128 (Decisions log 2026-11-17). "Fails" = rank > 10; "succeeds" = rank <= 10.
- Groups (:data:`GROUPS`): BM25 fails and MiniLM succeeds; MiniLM fails and BM25 succeeds; both
  fail. :data:`N_PER_GROUP` queries per group are sampled without replacement with one
  ``numpy.random.default_rng(42)`` in the fixed group order, from each group's ids sorted.
- The result files hold ranks only, so the top-3 returned functions of BM25 c, MiniLM and
  UniXcoder are recomputed with the frozen configurations for the sampled queries only (document
  embeddings from the checksummed cache). Displayed top-3 lists break ties by the lower document
  index; the rank columns are the stored, pessimistic ranks. The recomputed rank of the correct
  function is compared with the stored one and the agreement is logged.
- Outputs (never overwritten): ``results/error_analysis.csv`` (one row per sampled query, empty
  ``label_yagmur``, ``label_toprak``, ``notes``), ``results/error_analysis_cases.md`` (read-only
  view of the same rows, with MiniLM's 128-token cut marked), one blank label sheet per labeler
  (``results/error_labels_<name>.csv``) and ``results/<ts>_error_analysis_export.json`` (ids,
  groups, stored ranks, SHA-256 of every output). Every text cell passes through
  :func:`src.privacy.mask_pii`.
- ``error_analysis.csv`` and ``error_analysis_cases.md`` contain third-party code, so they are
  gitignored (Decisions log 2026-12-09): generated once on one machine and sent to the other
  labeler outside the repo; ``python -m src.error_analysis verify`` checks a copy against the
  SHA-256 in the export log.

Phase 9b (labels)
-----------------
Only a labeling subset is labeled: the first :data:`LABEL_N_PER_GROUP` ids of each group in the
seeded draw order (60 rows; ``python -m src.error_analysis subset`` writes the blank sheets and
``results/<ts>_error_analysis_label_subset.json``; Decisions log 2026-12-09). Each labeler fills
only their own sheet (one category code 1–7 per row, see docs/error_labeling_guide.md) without
looking at the other's. ``python -m src.error_analysis
check --labeler <name>`` validates one sheet; ``python -m src.error_analysis merge`` validates both
complete sheets and writes them into the label columns of ``results/error_analysis.csv`` (every
other cell must be unchanged). :func:`category_distribution`, :func:`cohens_kappa` and
:func:`confusion_matrix` analyse the merged labels.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import re
from collections.abc import Mapping, Sequence
from pathlib import Path

import numpy as np
import pandas as pd

from src.download_data import sha256_file
from src.evaluate import RESULTS_DIR, dumps_result, rank_of_correct, write_result
from src.evaluate import timestamp as make_timestamp
from src.privacy import mask_pii

# --------------------------------------------------------------------------------------------
# Constants
# --------------------------------------------------------------------------------------------

SEED = 42
K = 10
N_PER_GROUP = 40
LABEL_N_PER_GROUP = 20  # labeling subset (Decisions log 2026-12-09): first 20 drawn per group
TOP_N = 3
BM25_KEY, DENSE_KEY = "bm25_c", "minilm"
TOP_METHODS = ("bm25_c", "minilm", "unixcoder")
RANK_METHODS = ("bm25_a", "bm25_c", "minilm", "unixcoder", "hybrid")
MINILM_MAX_LEN = 128
UNIXCODER_MAX_LEN = 128

GROUPS = ("bm25_fail_minilm_ok", "minilm_fail_bm25_ok", "both_fail")
GROUP_ALL = "all"

FINAL_TS = "20261117_160327"
RANK_FILES = {
    **{m: f"{FINAL_TS}_final_test_full_{m}.json" for m in RANK_METHODS if m != "hybrid"},
    "hybrid": "20261128_223226_hybrid_test_full_rrf_c-2.json",
}
FEATURES_CSV = f"{FINAL_TS}_final_test_per_query.csv"

EXPORT_CSV_NAME = "error_analysis.csv"
CASES_MD_NAME = "error_analysis_cases.md"
EXPORT_CSV = RESULTS_DIR / EXPORT_CSV_NAME
CASES_MD = RESULTS_DIR / CASES_MD_NAME
EXPORT_LOG_GLOB = "*_error_analysis_export.json"
SUBSET_LOG_GLOB = "*_error_analysis_label_subset.json"
LABELERS = ("yagmur", "toprak")
LABEL_COLUMNS: tuple[str, str] = ("label_yagmur", "label_toprak")
NOTES_COLUMN = "notes"
SHEET_COLUMNS = ("row", "id", "group", "label", "notes")

CATEGORIES: dict[int, str] = {
    1: "ambiguous_or_short_query",
    2: "vocabulary_mismatch",
    3: "equivalent_function_returned",
    4: "docstring_not_describing_code",
    5: "truncated_long_function",
    6: "misleading_function_name",
    7: "other",
}
CATEGORY_CODES = tuple(CATEGORIES)
CUT_MARKER = "\n# ======== MiniLM 128-token cut: MiniLM does not see the code below ========\n"


def sheet_path(labeler: str, results_dir: Path = RESULTS_DIR) -> Path:
    """``results/error_labels_<labeler>.csv``."""
    if labeler not in LABELERS:
        raise ValueError(f"unknown labeler {labeler!r}; expected one of {LABELERS}")
    return results_dir / f"error_labels_{labeler}.csv"


# --------------------------------------------------------------------------------------------
# Groups and sampling
# --------------------------------------------------------------------------------------------


def assign_groups(rank_bm25: np.ndarray, rank_dense: np.ndarray, k: int = K) -> np.ndarray:
    """Group name per query ("" if both methods succeed): fail = rank > k."""
    b_fail = np.asarray(rank_bm25) > k
    d_fail = np.asarray(rank_dense) > k
    if b_fail.shape != d_fail.shape:
        raise ValueError("rank arrays differ in shape")
    out = np.full(b_fail.shape, "", dtype=object)
    out[b_fail & ~d_fail] = GROUPS[0]
    out[~b_fail & d_fail] = GROUPS[1]
    out[b_fail & d_fail] = GROUPS[2]
    return out


def draw_groups(
    ids: Sequence[str], groups: Sequence[str], n_per_group: int = N_PER_GROUP, seed: int = SEED
) -> dict[str, list[str]]:
    """Seeded draw of ``n_per_group`` ids per group, in **draw order** (not sorted).

    One ``default_rng(seed)`` is used for all groups, in the order of :data:`GROUPS`; each group's
    eligible ids are sorted before sampling, so the result does not depend on the input order.
    """
    if len(ids) != len(groups):
        raise ValueError("ids and groups differ in length")
    rng = np.random.default_rng(seed)
    out: dict[str, list[str]] = {}
    for g in GROUPS:
        eligible = sorted(i for i, gg in zip(ids, groups, strict=True) if gg == g)
        if len(eligible) < n_per_group:
            raise ValueError(f"group {g}: only {len(eligible)} queries, need {n_per_group}")
        pick = rng.choice(len(eligible), size=n_per_group, replace=False)
        out[g] = [eligible[i] for i in pick]
    return out


def sample_groups(
    ids: Sequence[str], groups: Sequence[str], n_per_group: int = N_PER_GROUP, seed: int = SEED
) -> dict[str, list[str]]:
    """The export sample: :func:`draw_groups` with the ids of each group sorted."""
    return {g: sorted(d) for g, d in draw_groups(ids, groups, n_per_group, seed).items()}


def label_subset(
    draw: Mapping[str, Sequence[str]], n_per_group: int = LABEL_N_PER_GROUP
) -> dict[str, list[str]]:
    """Labeling subset: the first ``n_per_group`` ids of each group **in draw order**, sorted.

    Draw order (not the id-sorted export order) keeps the subset a uniform random sample of the
    group: ids follow the raw file order, which is grouped by repository.
    """
    out = {}
    for g in GROUPS:
        if len(draw[g]) < n_per_group:
            raise ValueError(f"group {g}: only {len(draw[g])} drawn ids, need {n_per_group}")
        out[g] = sorted(draw[g][:n_per_group])
    return out


def top_n(scores: np.ndarray, n: int = TOP_N) -> np.ndarray:
    """Indices of the ``n`` best scores, best first; ties go to the lower index (display only)."""
    scores = np.asarray(scores)
    order = np.lexsort((np.arange(scores.shape[0]), -scores))
    return order[:n]


# --------------------------------------------------------------------------------------------
# Stored final ranks (read only)
# --------------------------------------------------------------------------------------------


def load_final_ranks(results_dir: Path = RESULTS_DIR) -> pd.DataFrame:
    """Per-query stored ranks and features of the final test runs (full pool), one row per id.

    Columns: ``id``, ``rank_<method>`` for :data:`RANK_METHODS`, plus ``query_words``,
    ``code_lines``, ``minilm_code_tokens``, ``unixcoder_code_tokens`` from the Phase 6 per-query
    CSV. Raises if the files disagree on ids or ranks.
    """
    feats = pd.read_csv(results_dir / FEATURES_CSV, dtype={"id": str})
    out = feats[["id", "query_words", "code_lines", "minilm_code_tokens",
                 "unixcoder_code_tokens"]].copy()  # fmt: skip
    for m in RANK_METHODS:
        payload = json.loads((results_dir / RANK_FILES[m]).read_text(encoding="utf-8"))
        if payload.get("split") != "test" or payload.get("pool_size") != "full":
            raise ValueError(f"{RANK_FILES[m]}: not a full test-pool result")
        pq = payload["per_query"]
        ranks = pd.Series(pq["ranks"], index=pq["ids"], dtype="int64")
        if sorted(ranks.index) != sorted(out["id"]):
            raise ValueError(f"{RANK_FILES[m]}: ids differ from {FEATURES_CSV}")
        out[f"rank_{m}"] = ranks.loc[out["id"]].to_numpy()
        if f"rank_{m}" in feats and not (feats[f"rank_{m}"].to_numpy() == out[f"rank_{m}"]).all():
            raise ValueError(f"{RANK_FILES[m]}: ranks differ from {FEATURES_CSV}")
    return out


# --------------------------------------------------------------------------------------------
# Export table
# --------------------------------------------------------------------------------------------


def top_columns(method: str, j: int) -> tuple[str, str, str, str]:
    """Column names (id, source, score, code) of the ``j``-th returned function of ``method``."""
    p = f"{method}_top{j}"
    return f"{p}_id", f"{p}_source", f"{p}_score", f"{p}_code"


def export_columns() -> list[str]:
    cols = ["row", "id", "group", "query", "func_name", "code"]
    cols += [f"rank_{m}" for m in RANK_METHODS]
    for m in TOP_METHODS:
        for j in range(1, TOP_N + 1):
            cols += top_columns(m, j)
    cols += ["query_words", "code_lines", "minilm_code_tokens", "unixcoder_code_tokens",
             "truncated_minilm", "truncated_unixcoder", "minilm_visible_chars", "source",
             *LABEL_COLUMNS, NOTES_COLUMN]  # fmt: skip
    return cols


def build_export_frame(
    sample: Mapping[str, Sequence[str]],
    pool: pd.DataFrame,
    final: pd.DataFrame,
    tops: Mapping[str, Mapping[str, Sequence[tuple[int, float]]]],
    visible_chars: Mapping[str, int],
    mask: bool = True,
) -> pd.DataFrame:
    """One row per sampled id (group order, then id); with ``mask``, every text cell passed
    through mask_pii.

    Args:
        sample: group -> sampled ids.
        pool: processed test split (``id``, ``query``, ``func_name``, ``code``, ``url``); its row
            positions are the document indices used in ``tops``.
        final: output of :func:`load_final_ranks`.
        tops: method -> id -> [(document index, score), ...] best first.
        visible_chars: id -> number of code characters inside MiniLM's 128-token window.
    """
    p = pool.reset_index(drop=True)
    by_id = p.set_index("id")
    feats = final.set_index("id")
    rows = []
    for g in GROUPS:
        for qid in sample[g]:
            rec, f = by_id.loc[qid], feats.loc[qid]
            row: dict[str, object] = {"row": len(rows) + 1, "id": qid, "group": g,
                                      "query": rec["query"], "func_name": rec["func_name"],
                                      "code": rec["code"]}  # fmt: skip
            for m in RANK_METHODS:
                row[f"rank_{m}"] = int(f[f"rank_{m}"])
            for m in TOP_METHODS:
                for j, (doc, score) in enumerate(tops[m][qid], 1):
                    c_id, c_src, c_score, c_code = top_columns(m, j)
                    row[c_id], row[c_src] = p.at[doc, "id"], p.at[doc, "url"]
                    row[c_score], row[c_code] = f"{score:.4f}", p.at[doc, "code"]
            row.update({
                "query_words": int(f["query_words"]), "code_lines": int(f["code_lines"]),
                "minilm_code_tokens": int(f["minilm_code_tokens"]),
                "unixcoder_code_tokens": int(f["unixcoder_code_tokens"]),
                "truncated_minilm": bool(f["minilm_code_tokens"] > MINILM_MAX_LEN),
                "truncated_unixcoder": bool(f["unixcoder_code_tokens"] > UNIXCODER_MAX_LEN),
                "minilm_visible_chars": int(visible_chars[qid]), "source": rec["url"],
                **dict.fromkeys(LABEL_COLUMNS, ""), NOTES_COLUMN: "",
            })  # fmt: skip
            rows.append(row)
    df = pd.DataFrame(rows, columns=export_columns())
    return mask_frame(df) if mask else df


def mask_frame(df: pd.DataFrame) -> pd.DataFrame:
    """Copy of ``df`` with :func:`mask_pii` applied to every string cell."""
    return df.map(lambda v: mask_pii(v) if isinstance(v, str) else v)


def count_masked_cells(df: pd.DataFrame) -> int:
    """Number of string cells that :func:`mask_pii` would change."""
    return int(sum(isinstance(v, str) and mask_pii(v) != v for v in df.to_numpy().ravel()))


def write_csv_new(df: pd.DataFrame, path: Path) -> None:
    """Write ``df`` as UTF-8 CSV, all fields quoted; fail if ``path`` exists."""
    with path.open("x", newline="", encoding="utf-8") as fh:
        df.to_csv(fh, index=False, quoting=csv.QUOTE_ALL, lineterminator="\n")


def read_csv_text(path: Path) -> pd.DataFrame:
    """Read a CSV with every cell as a string (empty cells stay "")."""
    return pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8")


def labeling_rows(export: pd.DataFrame, ids: Sequence[str] | None = None) -> pd.DataFrame:
    """``row, id, group`` of the export rows to label (all rows, or those in ``ids``), as text,
    in export order."""
    rows = export[["row", "id", "group"]].astype(str)
    if ids is not None:
        wanted = set(ids)
        if missing := wanted - set(rows["id"]):
            raise ValueError(f"ids not in the export: {sorted(missing)}")
        rows = rows[rows["id"].isin(wanted)]
    return rows.reset_index(drop=True)


def blank_sheet(export: pd.DataFrame, ids: Sequence[str] | None = None) -> pd.DataFrame:
    """Empty label sheet (``row, id, group, label, notes``) for one labeler; only ``ids`` if
    given (export row numbers kept, export order)."""
    return labeling_rows(export, ids).assign(label="", notes="")


# --------------------------------------------------------------------------------------------
# Markdown reading view
# --------------------------------------------------------------------------------------------


def fence(text: str, lang: str = "python") -> str:
    """Fenced code block whose fence is longer than any backtick run inside ``text``."""
    longest = max((len(m) for m in re.findall(r"`+", text)), default=0)
    ticks = "`" * max(3, longest + 1)
    return f"{ticks}{lang}\n{text.rstrip()}\n{ticks}"


def with_cut_marker(code: str, visible: int) -> str:
    """Raw ``code`` with :data:`CUT_MARKER` inserted after the first ``visible`` characters,
    then masked. If masking does not preserve the prefix, the code is returned masked without a
    marker (never unmasked)."""
    if visible >= len(code):
        return mask_pii(code)
    head, full = mask_pii(code[:visible]), mask_pii(code)
    if not full.startswith(head):
        return full
    return head + CUT_MARKER + full[len(head) :].lstrip("\n")


def cases_markdown(df: pd.DataFrame, raw_codes: Mapping[str, str]) -> str:
    """Read-only view of the export rows. ``raw_codes``: id -> unmasked code (for the cut)."""
    lines = [
        "# Error analysis cases (Phase 9a)",
        "",
        "Read-only view of `results/error_analysis.csv` (same rows, same order). Do **not** label "
        "here: labels go into your own sheet `results/error_labels_<name>.csv` (see "
        "docs/error_labeling_guide.md). Text passed through `mask_pii`. Each function keeps the "
        "license of its source repository (linked).",
        "",
        "Ranks are the stored, pessimistic final test ranks (full pool, 19,647 functions); "
        '"> 10" means a failure. Top-3 lists were recomputed with the frozen configurations '
        "(ties: lower document index).",
        "",
    ]
    for _, r in df.iterrows():
        ranks = ", ".join(f"{m} {r[f'rank_{m}']}" for m in RANK_METHODS)
        lines += [
            f"## {r['row']}. {r['id']} — {r['group']}",
            "",
            f"**Query:** {r['query']}",
            "",
            f"**Ranks:** {ranks}  ",
            f"**Code:** {r['code_lines']} lines, MiniLM {r['minilm_code_tokens']} tokens "
            f"(truncated: {r['truncated_minilm']}), UniXcoder {r['unixcoder_code_tokens']} tokens "
            f"(truncated: {r['truncated_unixcoder']})  ",
            f"**Source:** {r['source']}",
            "",
            f"### Correct function `{r['func_name']}`",
            "",
            fence(with_cut_marker(raw_codes[r["id"]], int(r["minilm_visible_chars"]))),
            "",
        ]
        for m in TOP_METHODS:
            lines += [f"### {m}: top {TOP_N}", ""]
            for j in range(1, TOP_N + 1):
                c_id, c_src, c_score, c_code = top_columns(m, j)
                mark = " **(correct)**" if r[c_id] == r["id"] else ""
                lines += [f"{j}. `{r[c_id]}` score {r[c_score]}{mark} — {r[c_src]}", "",
                          fence(r[c_code]), ""]  # fmt: skip
    return "\n".join(lines).rstrip() + "\n"


# --------------------------------------------------------------------------------------------
# Phase 9a export (reads the test split; computes no metric)
# --------------------------------------------------------------------------------------------


def minilm_visible_chars(tokenizer, codes: Sequence[str], max_len: int = MINILM_MAX_LEN) -> list:
    """Characters of each code string inside the MiniLM window (max_len incl. [CLS] and [SEP])."""
    out = []
    for code in codes:
        enc = tokenizer(code, add_special_tokens=False, return_offsets_mapping=True)
        offsets = enc["offset_mapping"]
        keep = max_len - 2
        out.append(len(code) if len(offsets) <= keep else int(offsets[keep - 1][1]))
    return out


def export(results_dir: Path = RESULTS_DIR) -> dict:
    """Phase 9a: sample, recompute top-3 lists, write the export files. Returns the log."""
    from src.bm25_experiments import load_split
    from src.bm25_search import BM25Index
    from src.dense_experiments import BATCH_SIZE
    from src.dense_search import embed_cached, load_encoder
    from src.final_experiments import FROZEN

    csv_path, md_path = results_dir / EXPORT_CSV_NAME, results_dir / CASES_MD_NAME
    targets = [csv_path, md_path, *(sheet_path(w, results_dir) for w in LABELERS)]
    if existing := [p.name for p in targets if p.exists()]:
        raise SystemExit(f"refusing to overwrite existing export files: {existing}")

    final = load_final_ranks(results_dir)
    groups = assign_groups(final[f"rank_{BM25_KEY}"], final[f"rank_{DENSE_KEY}"])
    sample = sample_groups(final["id"].tolist(), list(groups))
    sample_ids = [i for g in GROUPS for i in sample[g]]

    # Reading the test split is allowed in Phase 9a (final results only; no metric computed).
    pool, data_sha = load_split("test", final_test_run=True)
    pool_ids, codes = pool["id"].tolist(), pool["code"].tolist()
    pos = {i: k for k, i in enumerate(pool_ids)}
    qtexts = pool.set_index("id").loc[sample_ids, "query"].tolist()
    correct = [pos[i] for i in sample_ids]
    stored = final.set_index("id").loc[sample_ids]

    tops: dict[str, dict[str, list[tuple[int, float]]]] = {}
    agreement: dict[str, dict] = {}

    def record(method: str, scores: np.ndarray) -> None:
        tops[method] = {}
        diffs = []
        for row, qid in enumerate(sample_ids):
            s = scores[row]
            tops[method][qid] = [(int(d), float(s[d])) for d in top_n(s)]
            r = rank_of_correct(s, correct[row])
            if r != int(stored.at[qid, f"rank_{method}"]):
                diffs.append({"id": qid, "stored": int(stored.at[qid, f"rank_{method}"]),
                              "recomputed": r})  # fmt: skip
        agreement[method] = {"n_queries": len(sample_ids),
                             "n_identical_ranks": len(sample_ids) - len(diffs),
                             "differences": diffs}  # fmt: skip

    cfg = FROZEN[BM25_KEY]
    index = BM25Index.from_texts(codes, tokenizer=cfg["tokenizer"], k1=cfg["k1"], b=cfg["b"],
                                 idf_variant=cfg["idf_variant"])  # fmt: skip
    record(BM25_KEY, index.score_matrix(index.query_matrix(qtexts)))

    visible: dict[str, int] = {}
    devices = {}
    for m in TOP_METHODS[1:]:
        cfg = FROZEN[m]
        enc = load_encoder(cfg["model_key"], cfg["max_len"])
        devices[m] = enc.device
        docs, meta = embed_cached(enc, codes, pool_ids, "test", "code", data_sha,
                                  BATCH_SIZE[cfg["model_key"]], print)  # fmt: skip
        qs = enc.encode(qtexts, batch_size=BATCH_SIZE[cfg["model_key"]])
        record(m, qs @ docs.T)
        agreement[m]["docs_from_cache"] = meta["from_cache"]
        if m == "minilm":
            vis = minilm_visible_chars(enc.model.tokenizer, [codes[c] for c in correct])
            visible = dict(zip(sample_ids, vis, strict=True))

    raw = pool.set_index("id")
    unmasked = build_export_frame(sample, pool, final, tops, visible, mask=False)
    n_masked = count_masked_cells(unmasked)
    df = mask_frame(unmasked)
    write_csv_new(df, csv_path)
    for who in LABELERS:
        write_csv_new(blank_sheet(df), sheet_path(who, results_dir))
    raw_codes = {i: raw.at[i, "code"] for i in sample_ids}
    with md_path.open("x", encoding="utf-8") as fh:
        fh.write(cases_markdown(read_csv_text(csv_path), raw_codes))
    file_sha = {p.name: sha256_file(p) for p in targets}

    ts = make_timestamp()
    eligible = {g: int((groups == g).sum()) for g in GROUPS}
    log = {
        "name": "error_analysis_export", "split": "test", "pool_size": "full",
        "n_candidates": len(pool_ids), "n_queries": len(sample_ids),
        "note": "Phase 9a export: sampled from stored final test ranks; no metric computed.",
        "methods_compared": {"bm25": FROZEN[BM25_KEY], "dense": FROZEN[DENSE_KEY]},
        "fail_rule": f"rank > {K} (stored pessimistic rank, full test pool)",
        "sampling": {"seed": SEED, "n_per_group": N_PER_GROUP, "group_order": list(GROUPS),
                     "rule": "one default_rng(seed) for all groups in group order; eligible ids "
                             "sorted; rng.choice without replacement; sampled ids sorted"},
        "eligible_per_group": eligible,
        "source_files": {m: f"results/{f}" for m, f in RANK_FILES.items()}
                        | {"features": f"results/{FEATURES_CSV}"},
        "data": {"file": "data/processed/test.parquet", "sha256": data_sha},
        "top_n": TOP_N, "top_methods": list(TOP_METHODS),
        "top_tie_rule": "lower document index (display only)",
        "rank_agreement_recomputed_vs_stored": agreement, "devices": devices,
        "mask_pii_cells_changed": n_masked,
        "outputs_sha256": file_sha,
        "distribution": f"{EXPORT_CSV_NAME} and {CASES_MD_NAME} hold third-party code: "
                        "gitignored, generated once, shared outside the repo; verify copies "
                        "with `python -m src.error_analysis verify`",
        "timestamp": ts,
        "per_query": {"ids": sample_ids, "groups": [g for g in GROUPS for _ in sample[g]],
                      **{f"rank_{m}": [int(stored.at[i, f"rank_{m}"]) for i in sample_ids]
                         for m in RANK_METHODS}},
    }  # fmt: skip
    write_result("error_analysis_export", log, ts=ts)
    print("eligible per group:", eligible)
    for m, a in agreement.items():
        print(f"{m}: recomputed rank == stored for {a['n_identical_ranks']}/{a['n_queries']}")
    print(f"wrote {', '.join(p.name for p in targets)}, {ts}_error_analysis_export.json")
    return log


def latest_export_log(results_dir: Path = RESULTS_DIR) -> Path:
    """Newest ``results/<ts>_error_analysis_export.json`` (timestamps sort as text)."""
    logs = sorted(results_dir.glob(EXPORT_LOG_GLOB))
    if not logs:
        raise FileNotFoundError(f"no {EXPORT_LOG_GLOB} in {results_dir}")
    return logs[-1]


def verify_export_files(
    results_dir: Path = RESULTS_DIR, names: Sequence[str] = (EXPORT_CSV_NAME, CASES_MD_NAME)
) -> dict[str, str]:
    """Check ``names`` against the SHA-256 in the newest export log; return name -> sha256.

    Raises FileNotFoundError if a file is missing and ValueError if a checksum differs (e.g. a
    copy that was edited, re-saved by a spreadsheet app, or already merged).
    """
    log = json.loads(latest_export_log(results_dir).read_text(encoding="utf-8"))
    expected = log["outputs_sha256"]
    out = {}
    for name in names:
        path = results_dir / name
        if not path.exists():
            raise FileNotFoundError(f"{name} is missing (it is not in git; ask for the file)")
        got = sha256_file(path)
        if got != expected[name]:
            raise ValueError(f"{name}: SHA-256 {got[:12]}... differs from the export log "
                             f"({expected[name][:12]}...)")  # fmt: skip
        out[name] = got
    return out


def export_rows_from_log(log: Mapping) -> pd.DataFrame:
    """``row, id, group`` of the export (as text) from its log, without the gitignored CSV."""
    pq = log["per_query"]
    n = len(pq["ids"])
    return pd.DataFrame({"row": [str(i) for i in range(1, n + 1)], "id": pq["ids"],
                         "group": pq["groups"]})  # fmt: skip


def latest_subset_ids(results_dir: Path = RESULTS_DIR) -> list[str] | None:
    """Ids of the labeling subset from the newest subset log, or None if there is none."""
    logs = sorted(results_dir.glob(SUBSET_LOG_GLOB))
    if not logs:
        return None
    return list(json.loads(logs[-1].read_text(encoding="utf-8"))["per_query"]["ids"])


def make_label_subset(
    results_dir: Path = RESULTS_DIR,
    n_per_group: int = N_PER_GROUP,
    n_label: int = LABEL_N_PER_GROUP,
) -> dict:
    """Rewrite both (still blank) label sheets with the labeling subset only and log it.

    The subset (:func:`label_subset`) is taken from the seeded draw, recomputed from the stored
    final ranks and checked against the export log's ids. The export files are not touched.
    Refuses if any sheet already holds a label or note.
    """
    export_log_path = latest_export_log(results_dir)
    log = json.loads(export_log_path.read_text(encoding="utf-8"))
    rows = export_rows_from_log(log)
    final = load_final_ranks(results_dir)
    groups = assign_groups(final[f"rank_{BM25_KEY}"], final[f"rank_{DENSE_KEY}"])
    draw = draw_groups(final["id"].tolist(), list(groups), n_per_group)
    for g in GROUPS:
        if sorted(draw[g]) != rows.loc[rows["group"] == g, "id"].tolist():
            raise ValueError(f"group {g}: the seeded draw does not reproduce the export sample")
    subset = label_subset(draw, n_label)
    ids = [i for g in GROUPS for i in subset[g]]
    paths = [sheet_path(w, results_dir) for w in LABELERS]
    for path in paths:
        if path.exists():
            old = read_csv_text(path)
            if (old[["label", "notes"]].map(str.strip) != "").any().any():
                raise SystemExit(f"{path.name} already holds labels or notes; refusing")
            path.unlink()
    sheet = blank_sheet(rows, ids)
    for path in paths:
        write_csv_new(sheet, path)
    ts = make_timestamp()
    out = {
        "name": "error_analysis_label_subset", "split": "test", "pool_size": "full",
        "n_queries": len(ids), "n_per_group": n_label,
        "note": "Labeling subset, chosen before any labeling to fit the time budget; "
                "9b results are tendencies. No metric computed. Export files unchanged.",
        "rule": f"first {n_label} ids of each group in the seeded draw order "
                f"(default_rng({SEED}), groups in order {list(GROUPS)}), sorted by id; the "
                "export lists ids sorted, which would favour low ids (file order = repository "
                "order), so the draw order is used",
        "export_log": export_log_path.name,
        "sheets_sha256": {p.name: sha256_file(p) for p in paths},
        "supersedes": "the 120-row sheet checksums in the export log",
        "timestamp": ts,
        "per_query": {"ids": ids, "groups": [g for g in GROUPS for _ in subset[g]],
                      "rows": [int(r) for r in sheet["row"]],
                      "draw_position": [draw[g].index(i) + 1 for g in GROUPS
                                        for i in subset[g]]},
    }  # fmt: skip
    path = results_dir / f"{ts}_error_analysis_label_subset.json"
    with path.open("x", encoding="utf-8") as fh:
        fh.write(dumps_result(out))
    print(f"label sheets: {len(ids)} rows ({n_label} per group) -> {path.name}")
    return out


# --------------------------------------------------------------------------------------------
# Phase 9b: label sheets
# --------------------------------------------------------------------------------------------


def parse_label(value: object) -> int | None:
    """Category code of one cell: "" -> None; "1".."7" -> int; anything else -> ValueError."""
    text = "" if value is None else str(value).strip()
    if not text:
        return None
    if not re.fullmatch(r"[1-7]", text):
        raise ValueError(f"invalid label {value!r}: use one category code 1-7")
    return int(text)


def check_sheet(
    sheet: pd.DataFrame, export: pd.DataFrame, complete: bool, ids: Sequence[str] | None = None
) -> list[int | None]:
    """Validate a label sheet against the export; return its labels (None = empty).

    Checks: columns :data:`SHEET_COLUMNS`; the same ``row``, ``id``, ``group`` in the same order
    as the export rows to label (:func:`labeling_rows`: all rows, or only ``ids``); every label
    empty or a code 1–7; with ``complete``, no empty label.
    """
    if list(sheet.columns) != list(SHEET_COLUMNS):
        raise ValueError(f"sheet columns must be {list(SHEET_COLUMNS)}, got {list(sheet.columns)}")
    ref = labeling_rows(export, ids)
    if len(sheet) != len(ref):
        raise ValueError(f"sheet has {len(sheet)} rows, expected {len(ref)}")
    for col in ("row", "id", "group"):
        if sheet[col].astype(str).tolist() != ref[col].tolist():
            raise ValueError(f"sheet column {col!r} differs from the export (rows or order)")
    labels, errors = [], []
    for i, v in enumerate(sheet["label"], 1):
        try:
            labels.append(parse_label(v))
        except ValueError as exc:
            errors.append(f"row {i}: {exc}")
    if errors:
        raise ValueError("; ".join(errors))
    if complete and (empty := [i for i, x in enumerate(labels, 1) if x is None]):
        raise ValueError(f"empty label in rows {empty}")
    return labels


def merge_labels(
    export: pd.DataFrame, sheets: Mapping[str, pd.DataFrame], ids: Sequence[str] | None = None
) -> pd.DataFrame:
    """Export with ``label_<name>`` filled from each complete sheet and ``notes`` combined.

    With ``ids``, sheets hold only those rows; the other export rows keep empty labels. The
    export's label and notes columns must still be empty. Notes become
    ``"<name>: <note> | <name>: <note>"`` (labelers without a note are left out).
    """
    if set(sheets) != set(LABELERS):
        raise ValueError(f"need one sheet per labeler {LABELERS}")
    for col in (*LABEL_COLUMNS, NOTES_COLUMN):
        if export[col].astype(str).str.strip().ne("").any():
            raise ValueError(f"export column {col!r} is already filled; refusing to merge")
    out = export.copy()
    pos = {i: k for k, i in enumerate(export["id"].astype(str))}
    notes: list[list[str]] = [[] for _ in range(len(out))]
    for who in LABELERS:
        sheet = sheets[who]
        labels = check_sheet(sheet, export, complete=True, ids=ids)
        col = [""] * len(out)
        for qid, lab, note in zip(sheet["id"].astype(str), labels, sheet["notes"], strict=True):
            col[pos[qid]] = str(lab)
            if str(note).strip():
                notes[pos[qid]].append(f"{who}: {str(note).strip()}")
        out[f"label_{who}"] = col
    out[NOTES_COLUMN] = [" | ".join(n) for n in notes]
    return out


def labeled_rows(merged: pd.DataFrame) -> pd.DataFrame:
    """Rows of a merged export that carry labels from both labelers (the labeling subset)."""
    a, b = (merged[c].astype(str).str.strip() for c in LABEL_COLUMNS)
    both, one = (a != "") & (b != ""), (a != "") ^ (b != "")
    if one.any():
        raise ValueError(f"rows labeled by only one labeler: {merged.loc[one, 'row'].tolist()}")
    return merged[both].reset_index(drop=True)


def label_pairs(sheets: Mapping[str, pd.DataFrame]) -> pd.DataFrame:
    """``row, id, group, label_yagmur, label_toprak`` from two complete sheets of the same rows
    (for 9b without the gitignored export)."""
    a, b = (sheets[w] for w in LABELERS)
    for col in ("row", "id", "group"):
        if a[col].astype(str).tolist() != b[col].astype(str).tolist():
            raise ValueError(f"the two sheets differ in column {col!r}")
    out = a[["row", "id", "group"]].astype(str).reset_index(drop=True)
    for who, sheet in zip(LABELERS, (a, b), strict=True):
        labels = [parse_label(x) for x in sheet["label"]]
        if any(x is None for x in labels):
            raise ValueError(f"{who}: sheet has empty labels")
        out[f"label_{who}"] = [str(x) for x in labels]
    return out


def write_merged(merged: pd.DataFrame, original: pd.DataFrame, path: Path) -> None:
    """Replace ``path`` with ``merged`` after checking that only label/notes cells changed."""
    keep = [c for c in original.columns if c not in (*LABEL_COLUMNS, NOTES_COLUMN)]
    if list(merged.columns) != list(original.columns) or not merged[keep].equals(original[keep]):
        raise ValueError("merge would change cells other than the label/notes columns")
    tmp = path.with_suffix(".csv.tmp")
    write_csv_new(merged, tmp)
    if not read_csv_text(tmp)[keep].equals(read_csv_text(path)[keep]):
        tmp.unlink()
        raise ValueError("re-read check failed; nothing written")
    os.replace(tmp, path)


# --------------------------------------------------------------------------------------------
# Phase 9b: analysis
# --------------------------------------------------------------------------------------------


def _codes(labels: Sequence[object], categories: Sequence[int]) -> np.ndarray:
    arr = np.array([parse_label(x) for x in labels], dtype=object)
    if any(x is None for x in arr):
        raise ValueError("labels contain empty values")
    if bad := sorted({int(x) for x in arr} - set(categories)):
        raise ValueError(f"labels outside the category set: {bad}")
    return arr.astype(np.int64)


def category_distribution(
    df: pd.DataFrame,
    label_column: str,
    group_column: str = "group",
    groups: Sequence[str] = GROUPS,
    categories: Sequence[int] = CATEGORY_CODES,
) -> pd.DataFrame:
    """Counts and shares of each category per group, plus an ``all`` group.

    Returns a long table with columns ``group, category, name, count, share`` (share within the
    group; every category listed, zero counts included). Empty labels raise ValueError.
    """
    codes = _codes(df[label_column].tolist(), categories)
    grp = df[group_column].astype(str).to_numpy()
    rows = []
    for g in (*groups, GROUP_ALL):
        sel = np.ones(len(codes), bool) if g == GROUP_ALL else grp == g
        n = int(sel.sum())
        for c in categories:
            k = int((codes[sel] == c).sum())
            rows.append({"group": g, "category": c, "name": CATEGORIES.get(c, str(c)),
                         "count": k, "share": k / n if n else 0.0})  # fmt: skip
    return pd.DataFrame(rows, columns=["group", "category", "name", "count", "share"])


def confusion_matrix(
    labels_a: Sequence[object],
    labels_b: Sequence[object],
    categories: Sequence[int] = CATEGORY_CODES,
    names: tuple[str, str] = LABEL_COLUMNS,
) -> pd.DataFrame:
    """Counts of (A label, B label) pairs: rows = A (``names[0]``), columns = B, all categories."""
    a, b = _codes(labels_a, categories), _codes(labels_b, categories)
    if a.shape != b.shape:
        raise ValueError("label sequences differ in length")
    idx = {c: i for i, c in enumerate(categories)}
    m = np.zeros((len(categories), len(categories)), dtype=np.int64)
    for x, y in zip(a, b, strict=True):
        m[idx[int(x)], idx[int(y)]] += 1
    return pd.DataFrame(
        m,
        index=pd.Index(list(categories), name=names[0]),
        columns=pd.Index(list(categories), name=names[1]),
    )


def cohens_kappa(
    labels_a: Sequence[object],
    labels_b: Sequence[object],
    categories: Sequence[int] = CATEGORY_CODES,
) -> float:
    """Cohen's kappa = (p_o − p_e) / (1 − p_e) (textbook §3.9).

    p_o = observed agreement; p_e = sum over categories of the product of the two labelers'
    marginal proportions. Returns NaN when p_e = 1 (both labelers used one and the same single
    category for every item: kappa is undefined). Raises on empty input or empty labels.
    """
    cm = confusion_matrix(labels_a, labels_b, categories).to_numpy().astype(float)
    n = cm.sum()
    if n == 0:
        raise ValueError("no labels")
    p_o = np.trace(cm) / n
    p_e = float((cm.sum(axis=1) / n) @ (cm.sum(axis=0) / n))
    if np.isclose(p_e, 1.0):
        return float("nan")
    return float((p_o - p_e) / (1.0 - p_e))


# --------------------------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------------------------


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("export", help="Phase 9a: write the error analysis export (never overwrites)")
    chk = sub.add_parser("check", help="validate one labeler's sheet (writes nothing)")
    chk.add_argument("--labeler", required=True, choices=LABELERS)
    sub.add_parser("verify", help="check the two gitignored export files against the export log")
    sub.add_parser("subset", help="rewrite the blank label sheets with the 60-row labeling subset")
    sub.add_parser("merge", help="write both complete sheets into results/error_analysis.csv")
    args = parser.parse_args(argv)

    if args.cmd == "export":
        export()
        return
    if args.cmd == "subset":
        make_label_subset()
        return
    if args.cmd == "verify":
        for name, sha in verify_export_files().items():
            print(f"{name}: OK (SHA-256 {sha})")
        return
    base = read_csv_text(EXPORT_CSV)
    ids = latest_subset_ids()  # None: label all export rows
    if args.cmd == "check":
        labels = check_sheet(read_csv_text(sheet_path(args.labeler)), base, False, ids)
        filled = sum(x is not None for x in labels)
        print(f"{args.labeler}: sheet valid, {filled}/{len(labels)} rows labeled")
        return
    verify_export_files(names=(EXPORT_CSV_NAME,))  # merge only into the unmodified export
    merged = merge_labels(base, {w: read_csv_text(sheet_path(w)) for w in LABELERS}, ids)
    write_merged(merged, base, EXPORT_CSV)
    print(f"merged {len(labeled_rows(merged))} labeled rows into {EXPORT_CSV.name}")


if __name__ == "__main__":
    main()
