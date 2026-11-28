"""Phase 7 (2): the 99 real CodeSearchNet queries and their human relevance annotations.

Source: the archived github/CodeSearchNet repository (MIT), pinned to commit :data:`GH_COMMIT`.
Only ``resources/queries.csv`` and ``resources/annotationStore.csv`` are downloaded, over HTTPS,
into ``data/raw/codesearchnet_github/``. Each file is checked against its pinned git blob SHA-1
(from the GitHub tree at that commit) and its SHA-256 is recorded in / verified against
data/MANIFEST.json. The CSV contents are untrusted data: they are parsed with :mod:`csv` only and
nothing in them is executed or followed (CLAUDE.md §5 rules 1, 3).

Matching: an annotation matches one of our functions when its ``GitHubUrl`` equals the
``url`` of a row in data/interim/{valid,test}.parquet (exact string). The annotated functions
must also survive our filters (data/processed) to be documents in the same form as the pool.

Usage:
    .venv/bin/python -m src.real_queries --download        # fetch + checksum only
    .venv/bin/python -m src.real_queries --match           # match rate (results JSON)
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import tempfile
import urllib.request
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from src.download_data import (
    INTERIM_DIR,
    RAW_DIR,
    SOURCE_COLUMNS,
    ChecksumError,
    RemoteFile,
    download_file,
    load_interim,
    manifest_key,
    read_manifest,
    record_local_file,
    sha256_file,
    to_internal_schema,
    verify_file,
    write_manifest,
)
from src.prepare_data import (
    is_unusable,
    load_processed,
    normalize_code,
    processed_path,
    strip_docstring,
)

GH_REPO = "github/CodeSearchNet"
GH_COMMIT = "106e827405c968597da938f6b373d30183918869"  # master HEAD of the archived repo
GH_RAW_DIR = RAW_DIR / "codesearchnet_github"
SPLITS = ("valid", "test")


@dataclass(frozen=True)
class GitHubFile:
    """One file of the pinned GitHub commit."""

    path: str  # path inside the repository
    blob_sha1: str  # git blob id at GH_COMMIT (from the GitHub contents API)

    @property
    def url(self) -> str:
        return f"https://raw.githubusercontent.com/{GH_REPO}/{GH_COMMIT}/{self.path}"

    @property
    def local(self) -> Path:
        return GH_RAW_DIR / Path(self.path).name


QUERIES_FILE = GitHubFile("resources/queries.csv", "b1330553ecb14c849854485d2ae37f9e8caec398")
ANNOTATIONS_FILE = GitHubFile(
    "resources/annotationStore.csv", "98beff4e3dca397ca4f7084e584874de4e6c7bcf"
)
FILES = (QUERIES_FILE, ANNOTATIONS_FILE)
MAX_BYTES = 5 << 20  # both files are < 1 MB; refuse anything much larger


def git_blob_sha1(data: bytes) -> str:
    """Git object id of a blob: SHA-1 of ``b"blob <len>\\0" + data``."""
    return hashlib.sha1(b"blob %d\x00" % len(data) + data).hexdigest()


def download(remote: GitHubFile) -> Path:
    """Fetch one pinned file over HTTPS, check its blob id, record its SHA-256 in the manifest."""
    if not remote.url.startswith("https://"):
        raise ValueError("HTTPS only")
    with urllib.request.urlopen(remote.url, timeout=60) as resp:  # noqa: S310 (fixed https URL)
        data = resp.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError(f"{remote.path}: larger than {MAX_BYTES} bytes")
    blob = git_blob_sha1(data)
    if blob != remote.blob_sha1:
        raise ChecksumError(f"{remote.path}: git blob {blob} != pinned {remote.blob_sha1}")
    GH_RAW_DIR.mkdir(parents=True, exist_ok=True)
    remote.local.write_bytes(data)
    digest = sha256_file(remote.local)
    manifest = read_manifest()
    key = manifest_key(remote.local)
    old = manifest["files"].get(key)
    if old is not None and old["sha256"] != digest:
        raise ChecksumError(f"{key} changed since it was recorded")
    manifest["files"][key] = {
        "sha256": digest, "bytes": len(data), "source": remote.url, "repo": GH_REPO,
        "commit": GH_COMMIT, "git_blob_sha1": blob, "license": "MIT",
    }  # fmt: skip
    write_manifest(manifest)
    return remote.local


def ensure_downloaded() -> None:
    """Download missing files; verify every file against the manifest."""
    for f in FILES:
        if not f.local.exists():
            download(f)
        verify_file(f.local)
        if git_blob_sha1(f.local.read_bytes()) != f.blob_sha1:
            raise ChecksumError(f"{f.local.name}: git blob id does not match the pinned commit")


# --------------------------------------------------------------------------------------------
# Parsing (untrusted CSV: text only, never evaluated)
# --------------------------------------------------------------------------------------------


def read_csv_rows(path: Path) -> list[dict[str, str]]:
    """Rows of a CSV file as dicts of strings (stdlib csv; nothing is interpreted)."""
    text = path.read_text(encoding="utf-8")
    return list(csv.DictReader(io.StringIO(text)))


def load_queries(path: Path | None = None) -> list[str]:
    """The real queries, in file order (single column ``query``)."""
    rows = read_csv_rows(path or QUERIES_FILE.local)
    return [r["query"].strip() for r in rows]


def load_annotations(path: Path | None = None) -> pd.DataFrame:
    """annotationStore.csv as a frame: language, query, url, relevance (int 0-3), notes."""
    rows = read_csv_rows(path or ANNOTATIONS_FILE.local)
    df = pd.DataFrame(rows).rename(columns={
        "Language": "language", "Query": "query", "GitHubUrl": "url", "Relevance": "relevance",
        "Notes": "notes",
    })  # fmt: skip
    df["query"] = df["query"].str.strip()
    df["url"] = df["url"].str.strip()
    df["relevance"] = pd.to_numeric(df["relevance"], errors="raise").astype(int)
    if not df["relevance"].between(0, 3).all():
        raise ValueError("relevance outside 0..3")
    return df


# --------------------------------------------------------------------------------------------
# Matching
# --------------------------------------------------------------------------------------------


def our_rows(include_train: bool = True) -> pd.DataFrame:
    """Interim valid/test rows (and the train lookup rows) with url and a filter flag.

    ``in_processed`` is True for valid/test rows that survived our filters; train rows are
    never in data/processed (they are not queries).
    """
    frames = []
    for split in SPLITS:
        interim = load_interim(split)[["id", "split", "url", "repo"]]
        kept = set(load_processed(split)["id"])
        interim = interim.assign(in_processed=interim["id"].isin(kept))
        frames.append(interim)
    if include_train:
        train = load_train_matches()[["id", "split", "url", "repo"]]
        frames.append(train.assign(in_processed=False))
    return pd.concat(frames, ignore_index=True)


# --------------------------------------------------------------------------------------------
# Train-split lookup (deliberate, logged exception to CLAUDE.md §2; Decisions log 2026-11-28)
# --------------------------------------------------------------------------------------------

TRAIN_FILE = RemoteFile(
    "python/train-00000-of-00001.parquet",
    "ad9e3a4ab10c2c1d8926d2b26ca2bfcc3aadda1477ba29a933391f93806b9fed",  # Hub LFS SHA-256
)
TRAIN_LOOKUP_PATH = INTERIM_DIR / "train_annotated.parquet"


def extract_train_matches(urls: set[str]) -> pd.DataFrame:
    """Rows of the pinned train parquet whose url is in ``urls``, in the internal schema.

    The train file is downloaded into a temporary directory under data/raw/, verified against
    its pinned SHA-256 (recorded in MANIFEST.json as a transient file), filtered, and deleted
    with the directory; only the matched rows are written to :data:`TRAIN_LOOKUP_PATH`.
    Ids are ``train-<6-digit raw row index>`` as for valid/test. Nothing is trained or tuned on
    these rows; they are only extra documents for the real-query pool.
    """
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=RAW_DIR, prefix="train_tmp_") as tmp:
        local = download_file(TRAIN_FILE, raw_dir=Path(tmp))  # checks the pinned SHA-256
        manifest = read_manifest()
        key = manifest_key(local)
        entry = manifest["files"].pop(key)
        entry["note"] = ("transient: downloaded to a temporary directory, only url-matched rows "
                         "kept in interim/train_annotated.parquet, file deleted")  # fmt: skip
        manifest["files"][f"raw/code_search_net/{TRAIN_FILE.filename}"] = entry
        write_manifest(manifest)
        url_col = pq.read_table(local, columns=["func_code_url"]).column(0).to_pylist()
        rows = [i for i, u in enumerate(url_col) if u in urls]
        table = pq.read_table(local, columns=list(SOURCE_COLUMNS))
        raw = table.take(rows).to_pandas()
        n_train = len(url_col)
    df = to_internal_schema(raw, "train")
    df["id"] = [f"train-{i:06d}" for i in rows]
    df.attrs["n_train_rows"] = n_train
    TRAIN_LOOKUP_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(TRAIN_LOOKUP_PATH, engine="pyarrow", index=False)
    record_local_file(TRAIN_LOOKUP_PATH, f"url-matched rows of {TRAIN_FILE.filename} "
                      f"(of {n_train:,} train rows), written by src/real_queries.py")  # fmt: skip
    return df


def load_train_matches() -> pd.DataFrame:
    """Verify and read data/interim/train_annotated.parquet."""
    verify_file(TRAIN_LOOKUP_PATH)
    return pd.read_parquet(TRAIN_LOOKUP_PATH, engine="pyarrow")


def match_annotations(ann: pd.DataFrame, ours: pd.DataFrame) -> pd.DataFrame:
    """Python annotations with the matched id/split (None if no exact URL match).

    If one URL occurs in several of our rows (possible across splits), all are listed in
    ``n_url_rows`` and the first processed one (else the first one) is used.
    """
    py = ann[ann["language"].str.casefold() == "python"].copy()
    ours = ours.sort_values(["in_processed", "split", "id"], ascending=[False, False, True])
    counts = ours["url"].value_counts()
    first = ours.drop_duplicates("url").set_index("url")
    py["id"] = py["url"].map(first["id"])
    py["split"] = py["url"].map(first["split"])
    py["in_processed"] = py["url"].map(first["in_processed"]).fillna(False).astype(bool)
    py["n_url_rows"] = py["url"].map(counts).fillna(0).astype(int)
    return py


def match_summary(py: pd.DataFrame) -> dict:
    """Counts behind the match rate (annotation rows and distinct URLs)."""
    matched = py["id"].notna()
    urls = py.drop_duplicates("url")
    url_matched = urls["id"].notna()
    return {
        "n_python_annotations": len(py),
        "n_python_queries": int(py["query"].nunique()),
        "n_python_distinct_urls": len(urls),
        "n_annotations_matched_url": int(matched.sum()),
        "annotation_match_rate": float(matched.mean()) if len(py) else 0.0,
        "n_annotations_matched_processed": int((matched & py["in_processed"]).sum()),
        "annotation_match_rate_processed": float((matched & py["in_processed"]).mean())
        if len(py) else 0.0,
        "n_distinct_urls_matched": int(url_matched.sum()),
        "distinct_url_match_rate": float(url_matched.mean()) if len(urls) else 0.0,
        "matched_by_split": {k: int(v) for k, v in Counter(py.loc[matched, "split"]).items()},
        "n_urls_in_several_rows": int((urls["n_url_rows"] > 1).sum()),
        "relevance_counts_all": {int(k): int(v) for k, v in py["relevance"].value_counts().items()},
        "relevance_counts_matched": {
            int(k): int(v) for k, v in py.loc[matched, "relevance"].value_counts().items()
        },
    }


# --------------------------------------------------------------------------------------------
# Evaluation on the test pool (FINAL TEST RUN of Phase 7; rules in the Decisions log 2026-11-28)
# --------------------------------------------------------------------------------------------

K = 10
RELEVANT_MIN_GRADE = 2.0  # Recall@10: relevant if mean grade >= 2
JUDGED_MIN_GRADE = 1.0  # a query is evaluated only if some matched function has grade >= 1
METHODS = ("bm25_c", "minilm", "unixcoder", "hybrid")
REAL_COMPARISONS = (("minilm", "bm25_c"), ("unixcoder", "bm25_c"), ("unixcoder", "minilm"),
                    ("hybrid", "bm25_c"), ("hybrid", "minilm"))  # fmt: skip


def pair_grades(py_matched: pd.DataFrame) -> pd.DataFrame:
    """One row per matched (query, id): mean grade, number of judgments, origin split."""
    g = py_matched.groupby(["query", "id"], sort=True)
    return g.agg(grade=("relevance", "mean"), n_judgments=("relevance", "size"),
                 split=("split", "first"), url=("url", "first")).reset_index()  # fmt: skip


def build_pool(grades: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Full test pool + matched annotated functions not in it (docstring stripped as ours)."""
    test = load_processed("test")[["id", "split", "repo", "url", "code", "query"]]
    extra_ids = sorted(set(grades["id"]) - set(test["id"]))
    src = pd.concat([load_interim("valid"), load_interim("test"), load_train_matches()],
                    ignore_index=True)  # fmt: skip
    src = src[src["id"].isin(extra_ids)].sort_values("id")
    stripped = [strip_docstring(c) for c in src["code"]]
    extra = src[["id", "split", "repo", "url"]].copy()
    extra["code"] = [r.code for r in stripped]
    extra["strip_method"] = [r.method for r in stripped]
    pool_norm = set(test["code"].map(normalize_code))
    info = {
        "n_test_pool": len(test), "n_extra": len(extra),
        "extra_by_split": {k: int(v) for k, v in extra["split"].value_counts().items()},
        "extra_strip_methods": {k: int(v) for k, v in extra["strip_method"].value_counts().items()},
        "extra_unusable_kept": int(sum(is_unusable("x", c, m) for c, m in
                                       zip(extra["code"], extra["strip_method"], strict=True))),
        "extra_code_duplicates_test_pool": int(extra["code"].map(normalize_code)
                                               .isin(pool_norm).sum()),
    }  # fmt: skip
    pool = pd.concat([test.drop(columns="query").assign(strip_method="pool"), extra],
                     ignore_index=True)  # fmt: skip
    if pool["id"].duplicated().any():
        raise ValueError("duplicate ids in the real-query pool")
    return pool, info


def ranked_top(scores: np.ndarray, grades: np.ndarray, k: int = K) -> np.ndarray:
    """Top-k pool indices: descending score; ties pessimistic (lower grade first), then index."""
    n = scores.shape[0]
    kk = min(k, n)
    kth = np.partition(scores, n - kk)[n - kk]
    cand = np.flatnonzero(scores >= kth)
    order = np.lexsort((cand, grades[cand], -scores[cand]))
    return cand[order][:kk]


def query_metrics(top: np.ndarray, grade_vec: np.ndarray, judged: dict[int, float]) -> dict:
    """nDCG@10 (gain 2^g - 1, unjudged = 0), Recall@10 (g >= 2) and judged share of the top 10."""
    gains = grade_vec[top]
    disc = 1.0 / np.log2(np.arange(2, top.size + 2))
    ideal = np.sort(np.fromiter(judged.values(), float))[::-1][:K]
    idcg = float(((2.0 ** ideal - 1.0) * disc[: ideal.size]).sum())
    dcg = float(((2.0 ** gains - 1.0) * disc).sum())
    relevant = {i for i, g in judged.items() if g >= RELEVANT_MIN_GRADE}
    top_set = set(top.tolist())
    judged_top = [i for i in top.tolist() if i in judged]
    cond = np.array([judged[i] for i in judged_top])  # judged-only list (official default)
    cdcg = float(((2.0 ** cond - 1.0) * disc[: cond.size]).sum()) if cond.size else 0.0
    return {
        "nDCG@10": dcg / idcg if idcg > 0 else 0.0,
        "Recall@10": len(relevant & top_set) / len(relevant) if relevant else None,
        "n_judged_in_top10": len(judged_top),
        "nDCG@10_judged_only": cdcg / idcg if idcg > 0 else 0.0,
        "relevant_found_by_split": None,
    }


def evaluate_real_queries(final_test_run: bool = False) -> dict:
    """FINAL TEST RUN (Phase 7): nDCG@10 / Recall@10 of the four methods on the real queries."""
    if not final_test_run:
        raise SystemExit("real-query evaluation uses the test pool: pass --final-test-run")
    import time

    from src.dense_experiments import BATCH_SIZE, environment
    from src.dense_search import MODELS, embed_cached, load_encoder
    from src.evaluate import paired_bootstrap_ci, write_result
    from src.evaluate import timestamp as make_timestamp
    from src.final_experiments import FROZEN
    from src.hybrid import depth_lists, fuse_query
    from src.hybrid_experiments import CHOSEN_C, DEPTH, bm25_index

    ensure_downloaded()
    ts = make_timestamp()
    ann = load_annotations()
    py = match_annotations(ann, our_rows())
    match = match_summary(py)
    grades = pair_grades(py[py["id"].notna()])
    pool, pool_info = build_pool(grades)
    n = len(pool)
    test_sha = verify_file(processed_path("test"))
    pos = {i: k for k, i in enumerate(pool["id"])}

    queries = load_queries()
    per_q_grades: dict[str, dict[int, float]] = {}
    for q, sub in grades.groupby("query"):
        per_q_grades[q] = {pos[i]: float(g) for i, g in zip(sub["id"], sub["grade"], strict=True)}
    evaluated = [q for q in queries if max(per_q_grades.get(q, {0: 0.0}).values()) >= 1.0]
    excluded = [q for q in queries if q not in evaluated]
    recall_qs = [q for q in evaluated
                 if max(per_q_grades[q].values()) >= RELEVANT_MIN_GRADE]  # fmt: skip

    # Scores of every method for every evaluated query over the whole pool.
    t0 = time.perf_counter()
    index = bm25_index(pool["code"].tolist())
    scores = {"bm25_c": index.score_matrix(index.query_matrix(evaluated))}
    extra = pool.iloc[pool_info["n_test_pool"]:]
    extra_sha = hashlib.sha256("\n".join(extra["code"]).encode("utf-8")).hexdigest()
    qids = [f"rq-{queries.index(q):02d}" for q in evaluated]
    devices = {}
    for key in ("minilm", "unixcoder"):
        cfg = FROZEN[key]
        enc = load_encoder(cfg["model_key"], cfg["max_len"])
        devices[key] = enc.device
        bs = BATCH_SIZE[cfg["model_key"]]
        test_part = pool.iloc[: pool_info["n_test_pool"]]
        d_test, _ = embed_cached(enc, test_part["code"].tolist(), test_part["id"].tolist(),
                                 "test", "code", test_sha, bs, print)  # fmt: skip
        d_extra, _ = embed_cached(enc, extra["code"].tolist(), extra["id"].tolist(),
                                  "realq-extra", "code", extra_sha, bs, print)  # fmt: skip
        q_emb, _ = embed_cached(enc, evaluated, qids, "realq", "query",
                                annotations_sha(), bs, print)  # fmt: skip
        scores[key] = q_emb @ np.vstack([d_test, d_extra]).T
    fused = np.zeros_like(scores["minilm"], dtype=np.float64)
    lists = {m: depth_lists(scores[m], DEPTH) for m in ("bm25_c", "minilm")}
    for r in range(len(evaluated)):
        docs, f = fuse_query([(lists[m][0][r], lists[m][1][r]) for m in ("bm25_c", "minilm")],
                             CHOSEN_C, DEPTH)  # fmt: skip
        fused[r, docs] = f
    scores["hybrid"] = fused
    seconds = time.perf_counter() - t0

    split_of = pool["split"].to_numpy()
    per_query: dict[str, list[dict]] = {m: [] for m in METHODS}
    for r, q in enumerate(evaluated):
        judged = per_q_grades[q]
        gvec = np.zeros(n)
        gvec[list(judged)] = list(judged.values())
        for m in METHODS:
            top = ranked_top(scores[m][r], gvec)
            row = query_metrics(top, gvec, judged)
            rel = [i for i, g in judged.items() if g >= RELEVANT_MIN_GRADE]
            row["relevant_found_by_split"] = {
                s: [int(sum(1 for i in rel if split_of[i] == s and i in set(top.tolist()))),
                    int(sum(1 for i in rel if split_of[i] == s))]
                for s in ("train", "valid", "test")}  # fmt: skip
            row["top10_ids"] = pool["id"].iloc[top].tolist()
            row["query"] = q
            per_query[m].append(row)

    def mean(m: str, key: str, qs: list[str] | None = None) -> float:
        vals = [r[key] for r in per_query[m] if qs is None or r["query"] in qs]
        return float(np.mean(vals))

    metrics = {m: {"nDCG@10": mean(m, "nDCG@10"),
                   "Recall@10": mean(m, "Recall@10", recall_qs),
                   "nDCG@10_judged_only (supplementary)": mean(m, "nDCG@10_judged_only"),
                   "mean_judged_in_top10": mean(m, "n_judged_in_top10")}
               for m in METHODS}  # fmt: skip
    by_split = {}
    for m in METHODS:
        agg = {s: [0, 0] for s in ("train", "valid", "test")}
        for r in per_query[m]:
            for s, (f, t) in r["relevant_found_by_split"].items():
                agg[s][0] += f
                agg[s][1] += t
        by_split[m] = {s: {"found": f, "relevant": t, "share": f / t if t else None}
                       for s, (f, t) in agg.items()}  # fmt: skip
    comparisons = []
    for a, b in REAL_COMPARISONS:
        row = {"a": a, "b": b}
        for key, qs in (("nDCG@10", None), ("Recall@10", recall_qs)):
            va = [r[key] for r in per_query[a] if qs is None or r["query"] in qs]
            vb = [r[key] for r in per_query[b] if qs is None or r["query"] in qs]
            boot = paired_bootstrap_ci(np.array(va, float), np.array(vb, float), seed=42)
            row[key] = {"diff": boot.observed_diff, "ci_low": boot.ci_low,
                        "ci_high": boot.ci_high}  # fmt: skip
        comparisons.append(row)

    real_words = np.array([len(q.split()) for q in evaluated])
    doc_words = load_processed("test")["query"].map(lambda q: len(q.split())).to_numpy()
    summary = {
        "name": "real_queries_test", "split": "test (pool) + matched annotated functions",
        "note": "FINAL TEST RUN (Phase 7): authorized in the Phase 7 prompt; hybrid c = "
                f"{CHOSEN_C} chosen on VALID only",
        "source": {"repo": GH_REPO, "commit": GH_COMMIT,
                   "files": [f.path for f in FILES]},
        "rules": {"grade": "mean of annotator grades per (query, function)",
                  "nDCG": "gain 2^g - 1, log2 discount, IDCG from matched judged functions, "
                          "unannotated = 0", "recall_relevant": "g >= 2",
                  "query_inclusion": "some matched g >= 1 (Recall@10: some matched g >= 2)",
                  "ties": "pessimistic: equal scores ordered lower grade first, then index",
                  "hybrid": {"c": CHOSEN_C, "depth": DEPTH, "inputs": ["bm25_c", "minilm"]}},
        "frozen_configuration": {m: FROZEN[m] for m in ("bm25_c", "minilm", "unixcoder")},
        "models": {k: {"repo_id": MODELS[k].repo_id, "revision": MODELS[k].revision,
                       "device": devices[k]} for k in ("minilm", "unixcoder")},
        "match": match, "pool": {**pool_info, "n_pool": n},
        "n_pairs_matched": len(grades),
        "n_queries": len(queries), "n_queries_evaluated": len(evaluated),
        "excluded_queries_no_grade_ge_1": excluded,
        "n_queries_recall": len(recall_qs),
        "excluded_from_recall_no_grade_ge_2": [q for q in evaluated if q not in recall_qs],
        "metrics": metrics, "relevant_found_by_origin_split": by_split,
        "comparisons (A - B, paired bootstrap 1,000 resamples, seed 42)": comparisons,
        "query_length_words": {"real_mean": float(real_words.mean()),
                               "real_median": float(np.median(real_words)),
                               "docstring_test_mean": float(doc_words.mean()),
                               "docstring_test_median": float(np.median(doc_words))},
        "timing_s": seconds, "environment": environment(),
        "per_query": per_query,
    }  # fmt: skip
    path = write_result("real_queries_test", summary, ts=ts)
    for m in METHODS:
        print(f"{m:<10} nDCG@10 {metrics[m]['nDCG@10']:.4f}  R@10 {metrics[m]['Recall@10']:.4f}"
              f"  judged/top10 {metrics[m]['mean_judged_in_top10']:.2f}")
    print(f"queries {len(evaluated)} (R@10: {len(recall_qs)}), pool {n:,} -> {path.name}")
    return summary


def annotations_sha() -> str:
    """SHA-256 of annotationStore.csv (identifies the query set in embedding sidecars)."""
    return sha256_file(ANNOTATIONS_FILE.local)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--download", action="store_true", help="fetch + verify only")
    parser.add_argument("--match", action="store_true", help="print the match summary")
    parser.add_argument("--train-lookup", action="store_true",
                        help="(re)create data/interim/train_annotated.parquet")
    parser.add_argument("--final-test-run", action="store_true",
                        help="evaluate the four methods on the real queries (test pool)")
    args = parser.parse_args(argv)
    ensure_downloaded()
    if args.train_lookup or (not TRAIN_LOOKUP_PATH.exists() and (args.match or
                                                                 args.final_test_run)):
        ann = load_annotations()
        extract_train_matches(set(ann.loc[ann["language"].str.casefold() == "python", "url"]))
    if args.match:
        s = match_summary(match_annotations(load_annotations(), our_rows()))
        for k, v in s.items():
            print(f"{k}: {v}")
    if args.final_test_run:
        evaluate_real_queries(final_test_run=True)


if __name__ == "__main__":
    main()
