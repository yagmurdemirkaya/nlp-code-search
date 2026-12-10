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

Phase 9b (labels): design B, AI pre-labels + human verification
---------------------------------------------------------------
Only a labeling subset is labeled: the first :data:`LABEL_N_PER_GROUP` ids of each group in the
seeded draw order (60 rows; ``results/<ts>_error_analysis_label_subset.json``; Decisions log
2026-12-09). Design B (Decisions log 2026-12-10, before any human label existed) replaces the two
blind human labelers:

1. Claude labels all 60 rows in ``results/error_labels_claude.csv`` (:data:`CLAUDE_COLUMNS`: one
   code 1–7 and a one-sentence reason per row, from docs/error_labeling_guide.md and the cases
   file).
2. ``python -m src.error_analysis make-verify`` splits the rows between the two verifiers, 10 per
   group each, alternating within each group in the seeded draw order (:func:`split_for_verifiers`),
   and writes ``results/error_verify_<name>.csv`` (:data:`VERIFY_COLUMNS`) and
   ``results/<ts>_error_analysis_verify_split.json``. It never overwrites.
3. Each verifier fills ``verdict`` (agree / change), ``final_label`` and, for a change, ``notes``.
   ``python -m src.error_analysis check-verify --verifier <name>`` validates a sheet and reports
   progress; it writes nothing.
4. ``python -m src.error_analysis merge-verify`` (both sheets complete) writes the final label table
   ``results/error_labels_final.csv`` and ``results/<ts>_error_analysis_verification.json`` with
   the agreement rate (overall, per verifier, per group) and Cohen's kappa between Claude's labels
   and the final labels (:func:`verification_agreement`). Verifiers saw Claude's label first, so
   agreement is biased upwards (anchoring).

5. ``python -m src.error_analysis analyze`` (Phase 9b) writes the final category distribution per
   group (``results/<ts>_error_analysis_distribution.{csv,md}``), a 300-dpi grouped bar figure
   and ``results/<ts>_error_analysis_9b.json`` with the illustrative cases chosen by
   :data:`CASE_RULE` (query masked with ``mask_pii``, function names, repositories, ranks; no
   code). Only this step reads the gitignored export (checksum-verified), for the case details.

Steps 1–4 do not need the gitignored export files. :func:`category_distribution`,
:func:`cohens_kappa` and :func:`confusion_matrix` analyse the labels. The earlier blind-labeling
sheets (``results/error_labels_<name>.csv``) and their check/merge/subset commands were
retired unused; :func:`export` and :func:`make_label_subset` (already run, kept as a record)
document how the sample and the subset were produced.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import textwrap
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
# Blind-labeling design (retired 2026-12-10, never used): kept because the export CSV (checksummed)
# has these columns and `export`/`subset` wrote these sheets.
LABELERS = ("yagmur", "toprak")
LABEL_COLUMNS: tuple[str, str] = ("label_yagmur", "label_toprak")
NOTES_COLUMN = "notes"
SHEET_COLUMNS = ("row", "id", "group", "label", "notes")

# Design B: Claude pre-labels, two humans verify (Decisions log 2026-12-10).
CLAUDE_SHEET_NAME = "error_labels_claude.csv"
CLAUDE_COLUMNS = ("row", "id", "group", "claude_label", "claude_reason")
VERIFIERS = ("yagmur", "toprak")
VERIFY_COLUMNS = (*CLAUDE_COLUMNS, "verdict", "final_label", "notes")
VERDICTS = ("agree", "change")
VERIFY_SPLIT_LOG_GLOB = "*_error_analysis_verify_split.json"
FINAL_LABELS_NAME = "error_labels_final.csv"
FINAL_COLUMNS = (*CLAUDE_COLUMNS, "verifier", "verdict", "final_label", "notes")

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

# Phase 9b analysis
VERIFICATION_LOG_GLOB = "*_error_analysis_verification.json"
DPI = 300
GROUP_LABELS = {"bm25_fail_minilm_ok": "BM25 fails", "minilm_fail_bm25_ok": "MiniLM fails",
                "both_fail": "Both fail", GROUP_ALL: "All"}  # fmt: skip
# Same hues as the Phase 6 figures (BM25 c orange, MiniLM green); palette validated (CVD/normal).
GROUP_COLORS = {"bm25_fail_minilm_ok": "#eb6834", "minilm_fail_bm25_ok": "#1baf7a",
                "both_fail": "#2a78d6"}  # fmt: skip
FAILING_METHODS = {"bm25_fail_minilm_ok": ("bm25_c",), "minilm_fail_bm25_ok": ("minilm",),
                   "both_fail": ("bm25_c", "minilm")}  # fmt: skip
N_CASE_CATEGORIES = 2
CASE_RULE = (
    "Fixed in the Phase 9b prompt, before the final distribution was computed: for each group, "
    "the 2 most frequent final categories; for each of them, the case with that final label that "
    "came first in the seeded draw order (lowest draw_position in the labeling subset log). "
    "6 cases. Tie-break added after count ties appeared (mechanical; affects only which examples "
    "are shown, no number): equal counts -> lower category code first."
)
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
# Phase 9b: Claude labels and human verification (design B)
# --------------------------------------------------------------------------------------------


def parse_label(value: object) -> int | None:
    """Category code of one cell: "" -> None; "1".."7" -> int; anything else -> ValueError."""
    text = "" if value is None else str(value).strip()
    if not text:
        return None
    if not re.fullmatch(r"[1-7]", text):
        raise ValueError(f"invalid label {value!r}: use one category code 1-7")
    return int(text)


def verify_sheet_path(verifier: str, results_dir: Path = RESULTS_DIR) -> Path:
    """``results/error_verify_<verifier>.csv``."""
    if verifier not in VERIFIERS:
        raise ValueError(f"unknown verifier {verifier!r}; expected one of {VERIFIERS}")
    return results_dir / f"error_verify_{verifier}.csv"


def _same_rows(sheet: pd.DataFrame, ref: pd.DataFrame, cols: Sequence[str], what: str) -> None:
    if len(sheet) != len(ref):
        raise ValueError(f"{what} has {len(sheet)} rows, expected {len(ref)}")
    for col in cols:
        if sheet[col].astype(str).tolist() != ref[col].astype(str).tolist():
            raise ValueError(f"{what}: column {col!r} differs from the reference (rows or order)")


def check_claude_sheet(sheet: pd.DataFrame, rows: pd.DataFrame) -> list[int]:
    """Validate Claude's sheet against ``rows`` (``row, id, group`` of the labeling subset, in
    export order); return its labels.

    Every row needs a code 1–7 and a non-empty one-line reason.
    """
    if list(sheet.columns) != list(CLAUDE_COLUMNS):
        raise ValueError(f"Claude sheet columns must be {list(CLAUDE_COLUMNS)}, "
                         f"got {list(sheet.columns)}")  # fmt: skip
    _same_rows(sheet, rows, ("row", "id", "group"), "Claude sheet")
    labels, errors = [], []
    for row, lab, reason in zip(sheet["row"], sheet["claude_label"], sheet["claude_reason"],
                                strict=True):  # fmt: skip
        try:
            code = parse_label(lab)
        except ValueError as exc:
            errors.append(f"row {row}: {exc}")
            continue
        if code is None:
            errors.append(f"row {row}: empty claude_label")
        text = str(reason).strip()
        if not text or "\n" in text:
            errors.append(f"row {row}: claude_reason must be one non-empty line")
        labels.append(code)
    if errors:
        raise ValueError("; ".join(errors))
    return labels


def split_for_verifiers(
    ids: Sequence[str], groups: Sequence[str], draw_position: Sequence[int]
) -> dict[str, list[str]]:
    """Assign each id to a verifier: within each group, in draw order, alternately
    :data:`VERIFIERS` [0], [1], [0], ... Returns verifier -> ids (sorted)."""
    if not len(ids) == len(groups) == len(draw_position):
        raise ValueError("ids, groups and draw_position differ in length")
    out: dict[str, list[str]] = {v: [] for v in VERIFIERS}
    for g in GROUPS:
        members = sorted((p, i) for i, gg, p in zip(ids, groups, draw_position, strict=True)
                         if gg == g)  # fmt: skip
        for k, (_, qid) in enumerate(members):
            out[VERIFIERS[k % len(VERIFIERS)]].append(qid)
    return {v: sorted(x) for v, x in out.items()}


def blank_verify_sheet(claude: pd.DataFrame, ids: Sequence[str]) -> pd.DataFrame:
    """Verification sheet: Claude's rows for ``ids`` (Claude order) plus empty ``verdict``,
    ``final_label``, ``notes``."""
    wanted = set(ids)
    if missing := wanted - set(claude["id"].astype(str)):
        raise ValueError(f"ids not in the Claude sheet: {sorted(missing)}")
    part = claude[claude["id"].astype(str).isin(wanted)].astype(str).reset_index(drop=True)
    return part.assign(verdict="", final_label="", notes="")[list(VERIFY_COLUMNS)]


def latest_log(results_dir: Path, pattern: str) -> Path:
    """Newest ``results/<ts>_<name>.json`` matching ``pattern`` (timestamps sort as text)."""
    logs = sorted(results_dir.glob(pattern))
    if not logs:
        raise FileNotFoundError(f"no {pattern} in {results_dir}")
    return logs[-1]


def make_verify_sheets(results_dir: Path = RESULTS_DIR) -> dict:
    """Write both blank verification sheets from Claude's sheet and log the split.

    The rows are the newest labeling subset; Claude's sheet must be complete. Never overwrites.
    """
    targets = [verify_sheet_path(v, results_dir) for v in VERIFIERS]
    if existing := [p.name for p in targets if p.exists()]:
        raise SystemExit(f"refusing to overwrite existing verification sheets: {existing}")
    subset_path = latest_log(results_dir, SUBSET_LOG_GLOB)
    pq = json.loads(subset_path.read_text(encoding="utf-8"))["per_query"]
    rows = pd.DataFrame({"row": [str(r) for r in pq["rows"]], "id": pq["ids"],
                         "group": pq["groups"]})  # fmt: skip
    claude_path = results_dir / CLAUDE_SHEET_NAME
    claude = read_csv_text(claude_path)
    labels = check_claude_sheet(claude, rows)
    split = split_for_verifiers(pq["ids"], pq["groups"], pq["draw_position"])
    for v, path in zip(VERIFIERS, targets, strict=True):
        write_csv_new(blank_verify_sheet(claude, split[v]), path)
    ts = make_timestamp()
    by_id = dict(zip(claude["id"], claude["row"], strict=True))
    out = {
        "name": "error_analysis_verify_split", "split": "test", "pool_size": "full",
        "n_queries": len(rows),
        "note": "Labeling design B: Claude pre-labels, humans verify. No metric computed.",
        "rule": "within each group, in the seeded draw order of the labeling subset, rows go "
                f"alternately to {list(VERIFIERS)} (10 per group each)",
        "subset_log": subset_path.name,
        "claude_sheet_sha256": sha256_file(claude_path),
        "claude_label_counts": {str(c): labels.count(c) for c in CATEGORY_CODES},
        "sheets_sha256": {p.name: sha256_file(p) for p in targets},
        "assignment": {v: {"ids": split[v], "rows": [int(by_id[i]) for i in split[v]]}
                       for v in VERIFIERS},
        "timestamp": ts,
    }  # fmt: skip
    path = results_dir / f"{ts}_error_analysis_verify_split.json"
    with path.open("x", encoding="utf-8") as fh:
        fh.write(dumps_result(out))
    print(f"verification sheets: {', '.join(p.name for p in targets)} -> {path.name}")
    return out


def check_verify_sheet(
    sheet: pd.DataFrame, claude: pd.DataFrame, ids: Sequence[str], complete: bool
) -> dict[str, int]:
    """Validate one verification sheet; return progress counts. Writes nothing.

    Checks: columns :data:`VERIFY_COLUMNS`; ``row, id, group, claude_label, claude_reason`` equal
    to Claude's sheet for the verifier's ``ids`` (same order); ``verdict`` empty, ``agree`` or
    ``change``; ``final_label`` empty or a code 1–7; agree -> final_label = claude_label; change
    -> final_label != claude_label and a note. A row with only one of verdict/final_label filled
    counts as ``partial``. With ``complete``, every row must be done.

    Returns ``n_rows, done, agree, change, partial, empty``. Raises ValueError listing all errors.
    """
    if list(sheet.columns) != list(VERIFY_COLUMNS):
        raise ValueError(f"sheet columns must be {list(VERIFY_COLUMNS)}, got {list(sheet.columns)}")
    _same_rows(sheet, blank_verify_sheet(claude, ids), CLAUDE_COLUMNS, "verification sheet")
    counts = dict.fromkeys(("done", "agree", "change", "partial", "empty"), 0)
    errors, open_rows = [], []
    for r in sheet.astype(str).itertuples(index=False):
        verdict, note = r.verdict.strip(), r.notes.strip()
        try:
            final = parse_label(r.final_label)
        except ValueError as exc:
            errors.append(f"row {r.row}: final_label: {exc}")
            continue
        if verdict and verdict not in VERDICTS:
            errors.append(f"row {r.row}: verdict {r.verdict!r} must be one of {list(VERDICTS)}")
            continue
        if not verdict and final is None:
            counts["empty"] += 1
            open_rows.append(r.row)
            continue
        if not verdict or final is None:
            counts["partial"] += 1
            open_rows.append(r.row)
            continue
        claude_label = int(r.claude_label)
        if verdict == "agree" and final != claude_label:
            errors.append(f"row {r.row}: agree needs final_label = claude_label ({claude_label})")
        elif verdict == "change" and final == claude_label:
            errors.append(f"row {r.row}: change needs a final_label other than {claude_label}")
        elif verdict == "change" and not note:
            errors.append(f"row {r.row}: change needs a one-line reason in notes")
        else:
            counts["done"] += 1
            counts[verdict] += 1
    if errors:
        raise ValueError("; ".join(errors))
    if complete and open_rows:
        raise ValueError(f"unfinished rows (empty or partial): {open_rows}")
    return {"n_rows": len(sheet), **counts}


def read_assignment(results_dir: Path = RESULTS_DIR) -> dict[str, list[str]]:
    """Verifier -> ids from the newest verify-split log."""
    log = json.loads(latest_log(results_dir, VERIFY_SPLIT_LOG_GLOB).read_text(encoding="utf-8"))
    return {v: list(log["assignment"][v]["ids"]) for v in VERIFIERS}


def merge_verified(
    claude: pd.DataFrame,
    sheets: Mapping[str, pd.DataFrame],
    assignment: Mapping[str, Sequence[str]],
) -> pd.DataFrame:
    """Final label table (:data:`FINAL_COLUMNS`, Claude's row order) from both complete sheets.

    Every Claude row must be assigned to exactly one verifier.
    """
    if set(sheets) != set(VERIFIERS) or set(assignment) != set(VERIFIERS):
        raise ValueError(f"need one sheet and one assignment per verifier {VERIFIERS}")
    assigned = [i for v in VERIFIERS for i in assignment[v]]
    if sorted(assigned) != sorted(claude["id"].astype(str)) or len(set(assigned)) != len(assigned):
        raise ValueError("the assignment must cover every Claude row exactly once")
    parts = []
    for v in VERIFIERS:
        check_verify_sheet(sheets[v], claude, assignment[v], complete=True)
        part = sheets[v].astype(str).copy()
        part["verifier"] = v
        part["verdict"] = part["verdict"].str.strip()
        part["final_label"] = part["final_label"].str.strip()
        part["notes"] = part["notes"].str.strip()
        parts.append(part)
    merged = pd.concat(parts).set_index("id").loc[claude["id"].astype(str)].reset_index()
    return merged[list(FINAL_COLUMNS)]


def verification_agreement(final: pd.DataFrame) -> dict:
    """Agreement of the verifiers with Claude: agree count and rate overall, per verifier and
    per group; Cohen's kappa and confusion matrix (rows = Claude, columns = final)."""

    def rate(sel: pd.Series) -> dict:
        n = int(sel.sum())
        agree = int((final.loc[sel, "verdict"] == "agree").sum())
        return {"n": n, "agree": agree, "rate": agree / n if n else float("nan")}

    everything = pd.Series(True, index=final.index)
    cm = confusion_matrix(final["claude_label"], final["final_label"])
    return {
        "overall": rate(everything),
        "per_verifier": {v: rate(final["verifier"] == v) for v in VERIFIERS},
        "per_group": {g: rate(final["group"] == g) for g in GROUPS},
        "cohens_kappa_claude_vs_final": cohens_kappa(final["claude_label"], final["final_label"]),
        "confusion_matrix": {"rows": "claude_label", "columns": "final_label",
                             "categories": list(CATEGORY_CODES),
                             "counts": cm.to_numpy().tolist()},
    }  # fmt: skip


def merge_verify(results_dir: Path = RESULTS_DIR) -> dict:
    """Validate both complete sheets, write the final label table and the agreement log."""
    out_path = results_dir / FINAL_LABELS_NAME
    if out_path.exists():
        raise SystemExit(f"refusing to overwrite {out_path.name}")
    claude = read_csv_text(results_dir / CLAUDE_SHEET_NAME)
    assignment = read_assignment(results_dir)
    sheets = {v: read_csv_text(verify_sheet_path(v, results_dir)) for v in VERIFIERS}
    final = merge_verified(claude, sheets, assignment)
    write_csv_new(final, out_path)
    ts = make_timestamp()
    out = {
        "name": "error_analysis_verification", "split": "test", "pool_size": "full",
        "n_queries": len(final),
        "note": "Labeling design B (AI pre-labeled, human-verified). Agreement is biased upwards: "
                "verifiers saw Claude's label first (anchoring). No retrieval metric computed.",
        "inputs_sha256": {CLAUDE_SHEET_NAME: sha256_file(results_dir / CLAUDE_SHEET_NAME),
                          **{verify_sheet_path(v).name: sha256_file(verify_sheet_path(v,
                             results_dir)) for v in VERIFIERS}},
        "output": {FINAL_LABELS_NAME: sha256_file(out_path)},
        "agreement": verification_agreement(final),
        "timestamp": ts,
        "per_query": {"ids": final["id"].tolist(),
                      "claude_label": [int(x) for x in final["claude_label"]],
                      "final_label": [int(x) for x in final["final_label"]],
                      "verifier": final["verifier"].tolist()},
    }  # fmt: skip
    path = results_dir / f"{ts}_error_analysis_verification.json"
    with path.open("x", encoding="utf-8") as fh:
        fh.write(dumps_result(out))
    a = out["agreement"]
    print(
        f"wrote {out_path.name} and {path.name}: agree {a['overall']['agree']}/"
        f"{a['overall']['n']}, kappa {a['cohens_kappa_claude_vs_final']:.3f}"
    )
    return out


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
    names: tuple[str, str] = ("claude_label", "final_label"),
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

    Used for Claude's labels vs the verified final labels. p_o = observed agreement; p_e = sum
    over categories of the product of the two label sources'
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


def select_cases(
    final: pd.DataFrame,
    draw_position: Mapping[str, int],
    n_categories: int = N_CASE_CATEGORIES,
) -> list[dict]:
    """Illustrative cases by the rule :data:`CASE_RULE`.

    Per group (in :data:`GROUPS` order): the ``n_categories`` most frequent final categories
    (count ties -> lower category code); for each, the case with that final label that came first
    in the seeded draw order (lowest ``draw_position``). Returns one dict per case.
    """
    out = []
    for g in GROUPS:
        sub = final[final["group"].astype(str) == g]
        labels = _codes(sub["final_label"].tolist(), CATEGORY_CODES)
        ids = sub["id"].astype(str).tolist()
        counts = {int(c): int((labels == c).sum()) for c in np.unique(labels)}
        cats = sorted(counts, key=lambda c: (-counts[c], c))[:n_categories]
        for c in cats:
            cand = [i for i, lab in zip(ids, labels, strict=True) if lab == c]
            first = min(cand, key=lambda i: int(draw_position[i]))
            out.append({"group": g, "category": c, "name": CATEGORIES[c],
                        "count_in_group": counts[c], "id": first,
                        "draw_position": int(draw_position[first])})  # fmt: skip
    return out


def distribution_markdown(dist: pd.DataFrame, groups: Sequence[str] = GROUPS) -> str:
    """Markdown table of :func:`category_distribution`: one row per category, ``count (share)``
    per group and for all rows; a final ``n`` row."""
    cols = [*groups, GROUP_ALL]
    head = ["code", "category", *(GROUP_LABELS.get(g, g) for g in cols)]
    lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for c in CATEGORY_CODES:
        cells = [str(c), CATEGORIES[c]]
        for g in cols:
            r = dist[(dist["group"] == g) & (dist["category"] == c)].iloc[0]
            cells.append(f"{int(r['count'])} ({r['share']:.0%})")
        lines.append("| " + " | ".join(cells) + " |")
    n = [str(int(dist.loc[dist["group"] == g, "count"].sum())) for g in cols]
    lines.append("| | **n** | " + " | ".join(n) + " |")
    return "\n".join(lines) + "\n"


def plot_distribution(dist: pd.DataFrame, path: Path, groups: Sequence[str] = GROUPS) -> Path:
    """300-dpi grouped bar chart: categories on x, one bar per failure group (counts, labelled)."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({"font.size": 8, "axes.titlesize": 9, "legend.fontsize": 7})
    fig, ax = plt.subplots(figsize=(7.0, 3.6))
    x = np.arange(len(CATEGORY_CODES))
    width = 0.8 / len(groups)
    for j, g in enumerate(groups):
        sub = dist[dist["group"] == g].set_index("category").loc[list(CATEGORY_CODES)]
        n = int(sub["count"].sum())
        xs = x + (j - (len(groups) - 1) / 2) * width
        bars = ax.bar(xs, sub["count"], width * 0.92, color=GROUP_COLORS[g], edgecolor="white",
                      linewidth=1, label=f"{GROUP_LABELS[g]} (n = {n})")  # fmt: skip
        for b, k in zip(bars, sub["count"], strict=True):
            ax.annotate(str(int(k)), (b.get_x() + b.get_width() / 2, b.get_height()),
                        xytext=(0, 2), textcoords="offset points", ha="center", va="bottom",
                        fontsize=6.5, color="#0b0b0b")  # fmt: skip
    ticks = [f"{c}\n" + textwrap.fill(CATEGORIES[c].replace("_", " "), 14) for c in CATEGORY_CODES]
    ax.set_xticks(x, ticks, fontsize=6.5)
    ax.set_ylabel("cases (of 20 per group)")
    ax.set_ylim(0, float(dist.loc[dist["group"] != GROUP_ALL, "count"].max()) + 2)
    ax.set_title("Final error category by failure group (AI pre-labeled, human-verified)")
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.yaxis.grid(True, color="#e4e3df", linewidth=0.6)
    ax.set_axisbelow(True)
    fig.legend(loc="lower center", ncols=len(groups), frameon=False, bbox_to_anchor=(0.5, 0.0))
    fig.text(0.5, 0.07, "n = 60 (20 per group): tendencies only. Fail = correct function "
             "not in the top 10 (test, full pool).", ha="center", fontsize=6.5,
             color="#52514e")  # fmt: skip
    fig.tight_layout(rect=(0, 0.11, 1, 1))
    fig.savefig(path, dpi=DPI, facecolor="white")
    plt.close(fig)
    return path


def case_details(
    cases: Sequence[Mapping], export: pd.DataFrame, processed: pd.DataFrame
) -> list[dict]:
    """Add query, names, repositories and ranks to :func:`select_cases` output (no code).

    Query text passes through :func:`mask_pii`. The failing method's top-1 is the first entry of
    the export's recomputed top-3 list (display ties: lower document index).
    """
    ex = export.set_index("id")
    meta = processed.set_index("id")[["repo", "func_name"]]
    out = []
    for c in cases:
        e = ex.loc[c["id"]]
        tops = {}
        for m in FAILING_METHODS[c["group"]]:
            tid = str(e[top_columns(m, 1)[0]])
            tops[m] = {"id": tid, "func_name": str(meta.loc[tid, "func_name"]),
                       "repo": str(meta.loc[tid, "repo"])}  # fmt: skip
        out.append({**c, "query": mask_pii(str(e["query"])),
                    "func_name": str(meta.loc[c["id"], "func_name"]),
                    "repo": str(meta.loc[c["id"], "repo"]),
                    "rank_bm25_c": int(e["rank_bm25_c"]), "rank_minilm": int(e["rank_minilm"]),
                    "failing_top1": tops})  # fmt: skip
    return out


def analyze(results_dir: Path = RESULTS_DIR) -> dict:
    """Phase 9b: category distribution (table, CSV, figure) and the illustrative cases.

    Reads the final label table (checked against the newest verification log), the labeling
    subset log (draw order) and, for the case details only, the gitignored export (checked against
    its log) and the processed test split (names and repositories; no metric computed).
    """
    from src.prepare_data import load_processed

    final_path = results_dir / FINAL_LABELS_NAME
    vlog_path = latest_log(results_dir, VERIFICATION_LOG_GLOB)
    vlog = json.loads(vlog_path.read_text(encoding="utf-8"))
    if sha256_file(final_path) != vlog["output"][FINAL_LABELS_NAME]:
        raise ValueError(f"{FINAL_LABELS_NAME} does not match {vlog_path.name}")
    final = read_csv_text(final_path)
    subset_path = latest_log(results_dir, SUBSET_LOG_GLOB)
    pq = json.loads(subset_path.read_text(encoding="utf-8"))["per_query"]
    draw_position = dict(zip(pq["ids"], pq["draw_position"], strict=True))

    dist = category_distribution(final, "final_label")
    dist_claude = category_distribution(final, "claude_label")
    cases = select_cases(final, draw_position)
    verify_export_files(results_dir)
    export_df = read_csv_text(results_dir / EXPORT_CSV_NAME)
    cases = case_details(cases, export_df, load_processed("test"))

    ts = make_timestamp()
    csv_path = results_dir / f"{ts}_error_analysis_distribution.csv"
    md_path = results_dir / f"{ts}_error_analysis_distribution.md"
    fig_path = results_dir / f"{ts}_error_analysis_fig_categories_by_group.png"
    if existing := [p.name for p in (csv_path, md_path, fig_path) if p.exists()]:
        raise SystemExit(f"refusing to overwrite {existing}")
    write_csv_new(dist, csv_path)
    with md_path.open("x", encoding="utf-8") as fh:
        fh.write(distribution_markdown(dist))
    plot_distribution(dist, fig_path)

    payload = {
        "name": "error_analysis_9b", "split": "test", "pool_size": "full",
        "n_queries": len(final),
        "method": "error categories, AI pre-labeled (Claude) and human-verified",
        "note": "Descriptive label counts of 60 sampled failures; no retrieval metric computed. "
                "n = 60 (20 per group): tendencies only.",
        "inputs": {FINAL_LABELS_NAME: sha256_file(final_path), "verification_log": vlog_path.name,
                   "subset_log": subset_path.name},
        "agreement": vlog["agreement"],
        "distribution_final": dist.to_dict(orient="records"),
        "distribution_claude": dist_claude.to_dict(orient="records"),
        "case_rule": CASE_RULE,
        "cases": cases,
        "outputs": {p.name: sha256_file(p) for p in (csv_path, md_path, fig_path)},
        "timestamp": ts,
        "per_query": {"ids": final["id"].tolist(), "groups": final["group"].tolist(),
                      "final_label": [int(x) for x in final["final_label"]]},
    }  # fmt: skip
    path = write_result("error_analysis_9b", payload, ts=ts)
    print(f"wrote {path.name}, {csv_path.name}, {md_path.name}, {fig_path.name}")
    return payload


# --------------------------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------------------------


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("export", help="Phase 9a: write the error analysis export (never overwrites)")
    sub.add_parser("verify", help="check the two gitignored export files against the export log")
    sub.add_parser("make-verify", help="write both blank verification sheets from Claude's sheet")
    chk = sub.add_parser("check-verify", help="validate one verification sheet (writes nothing)")
    chk.add_argument("--verifier", required=True, choices=VERIFIERS)
    sub.add_parser("merge-verify", help="both sheets complete: write the final label table")
    sub.add_parser("analyze", help="Phase 9b: distribution table/figure and illustrative cases")
    args = parser.parse_args(argv)

    if args.cmd == "export":
        export()
    elif args.cmd == "verify":
        for name, sha in verify_export_files().items():
            print(f"{name}: OK (SHA-256 {sha})")
    elif args.cmd == "make-verify":
        make_verify_sheets()
    elif args.cmd == "check-verify":
        ids = read_assignment()[args.verifier]
        claude = read_csv_text(RESULTS_DIR / CLAUDE_SHEET_NAME)
        c = check_verify_sheet(read_csv_text(verify_sheet_path(args.verifier)), claude, ids, False)
        print(f"{args.verifier}: sheet valid, {c['done']}/{c['n_rows']} rows done "
              f"(agree {c['agree']}, change {c['change']}; partial {c['partial']}, "
              f"empty {c['empty']})")  # fmt: skip
    elif args.cmd == "merge-verify":
        merge_verify()
    else:
        analyze()


if __name__ == "__main__":
    main()
