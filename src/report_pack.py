"""Phase 11: report pack (tables, figures, number check) from the stored results files only.

``python -m src.report_pack`` reads the committed results files listed in :data:`SOURCES`, runs
no retrieval model and computes no new experiment, and writes into ``docs/report_pack/``:

- ``tables/tablo_NN_<slug>.csv`` (raw values, dot decimals) and ``.md`` (Turkish headers, Turkish
  number format: comma decimals, dot thousands, ``%`` before the number) with a draft Turkish
  caption and the source files;
- ``figures/sekil_NN_<slug>.png`` (300 dpi, Turkish labels), drawn only from table values;
- ``README.md``: index of the tables and figures with their draft captions;
- ``numbers_check.md``: every number in the tables mapped to its results file and field, internal
  consistency checks (summary vs per-run files vs values recomputed from the stored per-query
  ranks or labels), and a check of the numbers quoted in prose documents (:data:`CLAIMS`).

Recomputing a metric from the per-query ranks that a results file already stores only checks
that file; it is not a new run (no model is loaded and no split is searched). The hand-written
files of the pack (report_outline_tr.md, planned_vs_actual.md, references.md, ai_disclosure_tr.md)
are never written by this module. ``--check`` runs the checks only and writes nothing.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np

from src.error_analysis import CATEGORY_CODES, cohens_kappa
from src.evaluate import RESULTS_DIR, mcnemar_exact, mrr_at_k, recall_at_k
from src.report_pack_claims import CLAIMS, LOG_ONLY, NOTES, Claim

ROOT = Path(__file__).resolve().parent.parent
PACK_DIR = ROOT / "docs" / "report_pack"
DPI = 300

REPORT_TITLE = (
    "Doğal Dille Kod Arama: BM25 ve Hazır Vektör Modellerinin CodeSearchNet Python "
    "Verisinde Karşılaştırılması"
)

# --------------------------------------------------------------------------------------------
# Source files (all committed under results/)
# --------------------------------------------------------------------------------------------

P6 = "20261117_160327_final_test"
SOURCES: dict[str, str] = {
    "prep": "20261105_235821_prepare_data.json",
    "prep_v1": "20261105_234634_prepare_data.json",
    "p4_summary": "20261106_001239_bm25_valid_phase4_summary.json",
    "p4_a": "20261106_001239_bm25_valid_full_tok-a_robertson_k1-1.2_b-0.75.json",
    "p4_b": "20261106_001239_bm25_valid_full_tok-b_robertson_k1-1.2_b-0.75.json",
    "p4_c": "20261106_001239_bm25_valid_full_tok-c_robertson_k1-1.2_b-0.75.json",
    "p4_c_sel": "20261106_001725_bm25_valid_full_grid_tok-c_robertson_k1-1.5_b-1.0.json",
    "p5_minilm_128": "20261106_124240_dense_valid_full_minilm_len-128.json",
    "p5_minilm_256": "20261106_003235_dense_valid_full_minilm_len-256.json",
    "p5_minilm_512": "20261106_003235_dense_valid_full_minilm_len-512.json",
    "p5_unixcoder_128": "20261106_124240_dense_valid_full_unixcoder_len-128.json",
    "p5_unixcoder_256": "20261106_003235_dense_valid_full_unixcoder_len-256.json",
    "p5_unixcoder_512": "20261106_003235_dense_valid_full_unixcoder_len-512.json",
    "p7v_c2": "20261128_223152_hybrid_valid_full_rrf_c-2.json",
    "p7v_c10": "20261128_223152_hybrid_valid_full_rrf_c-10.json",
    "p7v_c60": "20261128_223152_hybrid_valid_full_rrf_c-60.json",
    "p6_summary": f"{P6}_summary.json",
    "p6_table": f"{P6}_table.csv",
    "p6_comparisons": f"{P6}_comparisons.csv",
    "p6_buckets": f"{P6}_buckets.csv",
    "p6_truncation": f"{P6}_truncation.csv",
    "p7_summary": "20261128_223226_hybrid_test_summary.json",
    "p7_hybrid": "20261128_223226_hybrid_test_full_rrf_c-2.json",
    "real": "20261128_223614_real_queries_test.json",
    "tr_summary": "20261209_214521_turkish_test_summary.json",
    "tr_table": "20261209_214521_turkish_test_table.csv",
    "tr_per_query": "20261209_214521_turkish_test_per_query.csv",
    "ea_export": "20261209_220622_error_analysis_export.json",
    "ea_verification": "20261210_140950_error_analysis_verification.json",
    "ea_9b": "20261210_141203_error_analysis_9b.json",
    "ea_distribution": "20261210_141203_error_analysis_distribution.csv",
    "ea_final": "error_labels_final.csv",
    "stats": "20261105_232739_data_stats.json",
    "tr_queries": "turkish_queries.csv",
}
for _pool in ("1k", "5k", "full"):
    for _m in ("bm25_a", "bm25_c", "minilm", "unixcoder"):
        SOURCES[f"p6_{_pool}_{_m}"] = f"{P6}_{_pool}_{_m}.json"
for _m in ("bm25_c", "minilm", "unixcoder", "multilingual_minilm"):
    for _lang in ("en", "tr"):
        SOURCES[f"tr_{_m}_{_lang}"] = f"20261209_214521_turkish_test_{_m}_{_lang}.json"
# Phase 12 translate-then-search (tables 17–18)
P12 = "20261213_130130_translate_then_search"
SOURCES["tts_summary"] = f"{P12}_summary.json"
SOURCES["tts_per_query"] = f"{P12}_per_query.csv"
TTS_METHODS = ("bm25_c", "minilm", "unixcoder", "hybrid")
TTS_CONDITIONS = ("en", "tr", "tr2en")
TTS_RUNS = (*((m, c) for m in TTS_METHODS for c in TTS_CONDITIONS), ("multilingual_minilm", "tr"))
for _m, _c in TTS_RUNS:
    SOURCES[f"tts_{_m}_{_c}"] = f"{P12}_test_{_m}_{_c}.json"
TTS_COND_TR = {"en": "EN (özgün)", "tr": "TR (doğrudan)", "tr2en": "TR→EN (çeviri)"}

METHODS_P6 = ("bm25_a", "bm25_c", "minilm", "unixcoder")
METHODS_TR = ("bm25_c", "minilm", "unixcoder", "multilingual_minilm")
METHODS_REAL = ("bm25_c", "minilm", "unixcoder", "hybrid")
POOLS = ("1k", "5k", "full")
METRICS = ("MRR@10", "Recall@1", "Recall@5", "Recall@10")
GROUPS = ("bm25_fail_minilm_ok", "minilm_fail_bm25_ok", "both_fail")

METHOD_TR: dict[str, str] = {
    "bm25_a": "BM25 (a; k1 = 1,2, b = 0,75)",
    "bm25_c": "BM25 (c; k1 = 1,5, b = 1,0)",
    "minilm": "MiniLM (uzunluk 128)",
    "unixcoder": "UniXcoder (uzunluk 128)",
    "hybrid": "Hibrit RRF (BM25 c + MiniLM, c = 2)",
    "multilingual_minilm": "Çok dilli MiniLM (uzunluk 128)",
}
METHOD_SHORT: dict[str, str] = {
    "bm25_a": "BM25 (a)",
    "bm25_c": "BM25 (c)",
    "minilm": "MiniLM",
    "unixcoder": "UniXcoder",
    "hybrid": "Hibrit (RRF)",
    "multilingual_minilm": "Çok dilli MiniLM",
}
GROUP_TR: dict[str, str] = {
    "bm25_fail_minilm_ok": "BM25 başarısız, MiniLM başarılı",
    "minilm_fail_bm25_ok": "MiniLM başarısız, BM25 başarılı",
    "both_fail": "İkisi de başarısız",
}
CATEGORY_TR: dict[int, str] = {
    1: "Belirsiz / kısa sorgu",
    2: "Sözcük uyuşmazlığı",
    3: "Eşdeğer fonksiyon döndü",
    4: "Docstring kodu tarif etmiyor",
    5: "Uzun fonksiyon (kesilme)",
    6: "Yanıltıcı fonksiyon adı",
    7: "Diğer",
}
METRIC_TR: dict[str, str] = {
    "MRR@10": "MRR@10",
    "Recall@1": "Recall@1",
    "Recall@5": "Recall@5",
    "Recall@10": "Recall@10",
}

# Entity colors: one fixed color per method in every figure (validated categorical palette,
# light mode: blue, orange, aqua, yellow, magenta, green; contrast relief = value labels).
COLORS: dict[str, str] = {
    "bm25_a": "#257de0",
    "bm25_c": "#f47230",
    "minilm": "#00b894",
    "unixcoder": "#f2a600",
    "hybrid": "#ee7fac",
    "multilingual_minilm": "#008a17",
}
TEXT = "#191919"
TEXT_2 = "#666666"
GRID = "#e5e5e5"

# --------------------------------------------------------------------------------------------
# Number formatting (Turkish: comma decimals, dot thousands, % before the number)
# --------------------------------------------------------------------------------------------

MINUS = "−"


def tr_dec(x: float, d: int) -> str:
    """Fixed decimals in Turkish format: ``0.5277`` → ``0,5277``; negatives use U+2212."""
    s = f"{x:.{d}f}"
    if s.startswith("-") and float(s) == 0.0:
        s = s[1:]
    return s.replace("-", MINUS).replace(".", ",")


def tr_signed(x: float, d: int) -> str:
    """Like :func:`tr_dec` with an explicit ``+`` for non-negative values."""
    s = tr_dec(x, d)
    return s if s.startswith(MINUS) else "+" + s


def tr_int(n: int) -> str:
    """Integer with Turkish thousands separator: ``19647`` → ``19.647``."""
    s = f"{abs(int(n)):,}".replace(",", ".")
    return (MINUS + s) if n < 0 else s


def tr_pct(x: float, d: int = 1) -> str:
    """Share as a Turkish percentage: ``0.533`` → ``%53,3``."""
    return "%" + tr_dec(100.0 * x, d)


def tr_p(p: float) -> str:
    """p-value: 4 decimals if >= 0.001, otherwise mantissa e exponent; exact 0 → ``< 1e-300``."""
    if p == 0.0:
        return "< 1e" + MINUS + "300"
    if p >= 0.001:
        return tr_dec(p, 4)
    m, e = f"{p:.1e}".split("e")
    return f"{m.replace('.', ',')}e{MINUS}{int(e[1:])}" if e.startswith("-") else f"{m}e{e}"


def en_dec(x: float, d: int) -> str:
    """English fixed decimals as used in the English docs (``0.5277``, ``−0.175`` with U+2212)."""
    s = f"{x:.{d}f}"
    if s.startswith("-") and float(s) == 0.0:
        s = s[1:]
    return s.replace("-", MINUS)


def en_signed(x: float, d: int) -> str:
    s = en_dec(x, d)
    return s if s.startswith(MINUS) else "+" + s


def en_int(n: int) -> str:
    return f"{int(n):,}"


FORMATTERS: dict[str, Callable[..., str]] = {
    "tr_dec": tr_dec,
    "tr_signed": tr_signed,
    "tr_int": tr_int,
    "tr_pct": tr_pct,
    "tr_p": tr_p,
    "en_dec": en_dec,
    "en_signed": en_signed,
    "en_int": en_int,
}

# --------------------------------------------------------------------------------------------
# Loading
# --------------------------------------------------------------------------------------------


class Results:
    """Read-only cache of the source files (JSON as dicts, CSV as lists of row dicts)."""

    def __init__(self, results_dir: Path = RESULTS_DIR) -> None:
        self.dir = Path(results_dir)
        self._cache: dict[str, object] = {}

    def path(self, key: str) -> Path:
        return self.dir / SOURCES[key]

    def json(self, key: str) -> dict:
        if key not in self._cache:
            with open(self.path(key), encoding="utf-8") as fh:
                self._cache[key] = json.load(fh)
        return self._cache[key]  # type: ignore[return-value]

    def csv(self, key: str) -> list[dict[str, str]]:
        if key not in self._cache:
            with open(self.path(key), encoding="utf-8", newline="") as fh:
                self._cache[key] = list(csv.DictReader(fh))
        return self._cache[key]  # type: ignore[return-value]

    def get(self, key: str, *path: object) -> object:
        """Value at a JSON path; list indices are ints, dict keys are strings."""
        node: object = self.json(key)
        for p in path:
            node = node[p]  # type: ignore[index]
        return node

    def csv_row(self, key: str, **match: str) -> dict[str, str]:
        rows = [r for r in self.csv(key) if all(r[k] == v for k, v in match.items())]
        if len(rows) != 1:
            raise KeyError(f"{SOURCES[key]}: {len(rows)} rows match {match}")
        return rows[0]


# --------------------------------------------------------------------------------------------
# Facts: every number the pack uses, with its source
# --------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Fact:
    """One number and where it comes from (results file + field)."""

    name: str
    value: float
    file: str
    field: str


class Facts:
    """Registry of :class:`Fact` objects; tables, figures and claims refer to them by name."""

    def __init__(self, res: Results) -> None:
        self.res = res
        self._facts: dict[str, Fact] = {}
        self.used_by: dict[str, list[str]] = {}

    def add(self, name: str, value: object, key: str, fld: str) -> Fact:
        if name in self._facts:
            raise KeyError(f"duplicate fact {name}")
        fact = Fact(name, float(value), SOURCES[key], fld)  # type: ignore[arg-type]
        self._facts[name] = fact
        return fact

    def json(self, name: str, key: str, *path: object) -> Fact:
        """Add a fact read from a JSON path."""
        fld = ".".join(f"[{p}]" if isinstance(p, int) else str(p) for p in path)
        return self.add(name, self.res.get(key, *path), key, fld)

    def csv(self, name: str, key: str, column: str, **match: str) -> Fact:
        """Add a fact read from one CSV cell (row selected by column values)."""
        row = self.res.csv_row(key, **match)
        where = ", ".join(f"{k}={v}" for k, v in match.items())
        return self.add(name, row[column], key, f"row [{where}], column {column}")

    def __getitem__(self, name: str) -> Fact:
        return self._facts[name]

    def __contains__(self, name: str) -> bool:
        return name in self._facts

    def use(self, name: str, where: str) -> Fact:
        """Return a fact and record where the pack uses it."""
        self.used_by.setdefault(name, [])
        if where not in self.used_by[name]:
            self.used_by[name].append(where)
        return self._facts[name]

    def all(self) -> list[Fact]:
        return list(self._facts.values())


def build_facts(res: Results) -> Facts:
    """Read every number the pack needs from the source files."""
    f = Facts(res)
    # Data preparation (filters) -------------------------------------------------------------
    for split in ("valid", "test"):
        f.json(f"prep.{split}.input", "prep", "splits", split, "n_input")
        for i, step in enumerate(res.get("prep", "splits", split, "filters")):  # type: ignore[arg-type]
            if step["step"] == "input":
                continue
            f.json(
                f"prep.{split}.{step['step']}.removed",
                "prep",
                "splits",
                split,
                "filters",
                i,
                "removed",
            )
            f.json(
                f"prep.{split}.{step['step']}.remaining",
                "prep",
                "splits",
                split,
                "filters",
                i,
                "remaining",
            )
        f.json(f"prep.{split}.regex", "prep", "splits", split, "strip_methods", "regex")
        f.json(
            f"prep.{split}.fallback_after_filters",
            "prep",
            "splits",
            split,
            "fallback_after_filters",
        )
        f.json(f"prep.{split}.overlap_after", "prep", "splits", split, "overlap", "coverage_after")
        f.json(
            f"prep.{split}.contains_query_after",
            "prep",
            "splits",
            split,
            "overlap",
            "contains_query_after",
        )
        f.json(
            f"prep_v1.{split}.fallback_after_filters",
            "prep_v1",
            "splits",
            split,
            "fallback_after_filters",
        )
    # Valid selection (Phases 4, 5, 7) -------------------------------------------------------
    valid_runs = {
        "bm25_a_textbook": "p4_a",
        "bm25_b_textbook": "p4_b",
        "bm25_c_textbook": "p4_c",
        "bm25_c_selected": "p4_c_sel",
        "minilm_128": "p5_minilm_128",
        "minilm_256": "p5_minilm_256",
        "minilm_512": "p5_minilm_512",
        "unixcoder_128": "p5_unixcoder_128",
        "unixcoder_256": "p5_unixcoder_256",
        "unixcoder_512": "p5_unixcoder_512",
        "hybrid_c2": "p7v_c2",
        "hybrid_c10": "p7v_c10",
        "hybrid_c60": "p7v_c60",
    }
    for run, key in valid_runs.items():
        f.json(f"valid.{run}.n", key, "n_queries")
        for m in METRICS:
            f.json(f"valid.{run}.{m}", key, "metrics", m)
    # Timing (valid, MacBook Air, Phases 4-5)
    for tok in ("a", "c"):
        f.json(f"timing.bm25_{tok}.index_s", "p4_summary", "timing_index_build", tok, "total_s")
        f.json(
            f"timing.bm25_{tok}.query_ms",
            "p4_summary",
            "timing_index_build",
            tok,
            "search_single_query",
            "mean_ms",
        )
    for m in ("minilm", "unixcoder"):
        f.json(f"timing.{m}.index_s", f"p5_{m}_128", "timing", "embed_code_s")
        f.json(f"timing.{m}.query_ms", f"p5_{m}_128", "timing", "single_query", "total", "mean_ms")
    # Phase 6 final test table ---------------------------------------------------------------
    for pool in POOLS:
        for m in METHODS_P6:
            f.csv(f"test.{pool}.{m}.n", "p6_table", "n_queries", method=m, pool=pool)
            for metric in METRICS:
                f.csv(f"test.{pool}.{m}.{metric}", "p6_table", metric, method=m, pool=pool)
    for metric in METRICS:
        f.json(f"test.full.hybrid.{metric}", "p7_hybrid", "metrics", metric)
    f.json("test.full.hybrid.n", "p7_hybrid", "n_queries")
    # Paired comparisons (test, full pool)
    for a, b in (("minilm", "bm25_c"), ("unixcoder", "bm25_c"), ("unixcoder", "minilm")):
        nm = f"cmp.{a}-{b}"
        f.csv(f"{nm}.diff", "p6_comparisons", "dMRR@10 (A-B)", a=a, b=b)
        f.csv(f"{nm}.ci_low", "p6_comparisons", "ci_low", a=a, b=b)
        f.csv(f"{nm}.ci_high", "p6_comparisons", "ci_high", a=a, b=b)
        f.csv(f"{nm}.mcnemar_b", "p6_comparisons", "mcnemar_b (A hit, B miss)", a=a, b=b)
        f.csv(f"{nm}.mcnemar_c", "p6_comparisons", "mcnemar_c (A miss, B hit)", a=a, b=b)
        f.csv(f"{nm}.p", "p6_comparisons", "mcnemar_p", a=a, b=b)
    for i, b in enumerate(("bm25_c", "minilm")):
        nm = f"cmp.hybrid-{b}"
        f.json(
            f"{nm}.diff", "p7_summary", "comparisons", i, "mrr10_diff_bootstrap", "observed_diff"
        )
        f.json(f"{nm}.ci_low", "p7_summary", "comparisons", i, "mrr10_diff_bootstrap", "ci_low")
        f.json(f"{nm}.ci_high", "p7_summary", "comparisons", i, "mrr10_diff_bootstrap", "ci_high")
        f.json(f"{nm}.mcnemar_b", "p7_summary", "comparisons", i, "recall10_mcnemar", "b")
        f.json(f"{nm}.mcnemar_c", "p7_summary", "comparisons", i, "recall10_mcnemar", "c")
        f.json(f"{nm}.p", "p7_summary", "comparisons", i, "recall10_mcnemar", "p_value")
    f.json("hybrid.c", "p7_summary", "chosen_c")
    f.json("hybrid.depth", "p7_summary", "depth")
    # Buckets and truncation
    for r in res.csv("p6_buckets"):
        base = f"bucket.{r['feature']}.{r['bucket']}"
        if f"{base}.n" not in f:
            f.csv(
                f"{base}.n",
                "p6_buckets",
                "n_queries",
                feature=r["feature"],
                bucket=r["bucket"],
                method=r["method"],
            )
        for metric in ("MRR@10", "Recall@10"):
            f.csv(
                f"{base}.{r['method']}.{metric}",
                "p6_buckets",
                metric,
                feature=r["feature"],
                bucket=r["bucket"],
                method=r["method"],
            )
    for r in res.csv("p6_truncation"):
        base = f"trunc.{r['truncation_by']}.{r['truncated']}"
        if f"{base}.n" not in f:
            f.csv(
                f"{base}.n",
                "p6_truncation",
                "n_queries",
                truncation_by=r["truncation_by"],
                truncated=r["truncated"],
                method=r["method"],
            )
            f.csv(
                f"{base}.share",
                "p6_truncation",
                "share_of_pool",
                truncation_by=r["truncation_by"],
                truncated=r["truncated"],
                method=r["method"],
            )
        for metric in ("MRR@10", "Recall@10"):
            f.csv(
                f"{base}.{r['method']}.{metric}",
                "p6_truncation",
                metric,
                truncation_by=r["truncation_by"],
                truncated=r["truncated"],
                method=r["method"],
            )
    # Real queries ---------------------------------------------------------------------------
    for k in (
        "n_python_annotations",
        "n_annotations_matched_url",
        "annotation_match_rate",
        "n_python_distinct_urls",
        "n_distinct_urls_matched",
        "distinct_url_match_rate",
        "n_annotations_matched_processed",
        "annotation_match_rate_processed",
    ):
        f.json(f"real.match.{k}", "real", "match", k)
    for k in ("n_queries", "n_queries_evaluated", "n_queries_recall", "n_pairs_matched"):
        f.json(f"real.{k}", "real", k)
    for k in ("n_test_pool", "n_extra", "n_pool"):
        f.json(f"real.pool.{k}", "real", "pool", k)
    f.json("real.pool.extra_train", "real", "pool", "extra_by_split", "train")
    for sp in ("train", "valid", "test"):
        f.json(f"real.match.by_split.{sp}", "real", "match", "matched_by_split", sp)
    for k in ("real_median", "docstring_test_median"):
        f.json(f"real.len.{k}", "real", "query_length_words", k)
    for m in METHODS_REAL:
        for k in (
            "nDCG@10",
            "Recall@10",
            "nDCG@10_judged_only (supplementary)",
            "mean_judged_in_top10",
        ):
            f.json(f"real.{m}.{k.split(' ')[0]}", "real", "metrics", m, k)
    f.json(
        "real.relevant_train",
        "real",
        "relevant_found_by_origin_split",
        "minilm",
        "train",
        "relevant",
    )
    cmp_key = "comparisons (A - B, paired bootstrap 1,000 resamples, seed 42)"
    for i, c in enumerate(res.get("real", cmp_key)):  # type: ignore[arg-type]
        for metric in ("nDCG@10", "Recall@10"):
            for k in ("diff", "ci_low", "ci_high"):
                f.json(f"real.cmp.{c['a']}-{c['b']}.{metric}.{k}", "real", cmp_key, i, metric, k)
    # Turkish queries ------------------------------------------------------------------------
    f.json("tr.n_queries", "tr_summary", "n_queries")
    f.json("tr.n_candidates", "tr_summary", "n_candidates")
    for m in METHODS_TR:
        for lang in ("en", "tr"):
            for metric in ("MRR@10", "Recall@1", "Recall@10"):
                f.json(f"tr.{m}.{lang}.{metric}", "tr_summary", "metrics", f"{m}_{lang}", metric)
    for i, c in enumerate(res.get("tr_summary", "comparisons", "results")):  # type: ignore[arg-type]
        for metric in ("MRR@10", "Recall@1", "Recall@10"):
            for k in ("diff", "ci_low", "ci_high"):
                f.json(
                    f"tr.cmp.{c['a']}-{c['b']}.{metric}.{k}",
                    "tr_summary",
                    "comparisons",
                    "results",
                    i,
                    metric,
                    k,
                )
    for k in (
        "tr_queries_with_0_terms",
        "mean_terms_en",
        "mean_terms_tr",
        "mean_terms_tr_shared_with_en",
        "tr_queries_with_shared_term",
    ):
        f.json(f"tr.terms.{k}", "tr_summary", "bm25_query_terms", k)
    # Phase 12 translate-then-search ------------------------------------------------------------
    f.json("tts.n_queries", "tts_summary", "n_queries")
    for m, c in TTS_RUNS:
        for metric in METRICS:
            f.json(f"tts.{m}.{c}.{metric}", "tts_summary", "metrics", f"{m}_{c}", metric)
    for i, c in enumerate(res.get("tts_summary", "comparisons", "results")):  # type: ignore[arg-type]
        base = f"tts.cmp.{c['a']}-{c['b']}"
        for metric in ("MRR@10", "Recall@10"):
            for k in ("diff", "ci_low", "ci_high"):
                f.json(f"{base}.{metric}.{k}", "tts_summary", "comparisons", "results", i,
                       metric, k)  # fmt: skip
        for k in ("a_only", "b_only", "p_value"):
            f.json(f"{base}.mcnemar.{k}", "tts_summary", "comparisons", "results", i,
                   "mcnemar_hit@10", k)  # fmt: skip
    for m in TTS_METHODS:
        for metric in ("MRR@10", "Recall@10"):
            f.json(f"tts.gap.{m}.{metric}", "tts_summary", "gap_closed", "results", m, metric)
    for k in ("n_queries_with_kept_terms", "mean_share_surviving", "n_terms_kept",
              "n_terms_surviving", "n_queries_with_lost_or_altered_term"):  # fmt: skip
        f.json(f"tts.terms.{k}", "tts_summary", "diagnostics", "term_preservation", k)
    for pair in ("tr2en_vs_en", "tr_vs_en"):
        for k in ("mean", "median", "n_equal_1", "n_ge_0.5"):
            f.json(f"tts.jaccard.{pair}.{k}", "tts_summary", "diagnostics", f"jaccard_{pair}", k)
    # Error analysis -------------------------------------------------------------------------
    for g in GROUPS:
        f.json(f"ea.eligible.{g}", "ea_export", "eligible_per_group", g)
    for r in res.csv("ea_distribution"):
        f.csv(
            f"ea.dist.{r['group']}.{r['category']}.count",
            "ea_distribution",
            "count",
            group=r["group"],
            category=r["category"],
        )
        f.csv(
            f"ea.dist.{r['group']}.{r['category']}.share",
            "ea_distribution",
            "share",
            group=r["group"],
            category=r["category"],
        )
    ag = ("agreement",)
    f.json("ea.agree.overall.n", "ea_verification", *ag, "overall", "n")
    f.json("ea.agree.overall.agree", "ea_verification", *ag, "overall", "agree")
    f.json("ea.agree.overall.rate", "ea_verification", *ag, "overall", "rate")
    for v in ("yagmur", "toprak"):
        for k in ("n", "agree", "rate"):
            f.json(f"ea.agree.{v}.{k}", "ea_verification", *ag, "per_verifier", v, k)
    for g in GROUPS:
        for k in ("n", "agree", "rate"):
            f.json(f"ea.agree.{g}.{k}", "ea_verification", *ag, "per_group", g, k)
    f.json("ea.kappa", "ea_verification", *ag, "cohens_kappa_claude_vs_final")
    for i, cl in enumerate(CATEGORY_CODES):
        for j, fi in enumerate(CATEGORY_CODES):
            f.json(f"ea.cm.{cl}.{fi}", "ea_verification", *ag, "confusion_matrix", "counts", i, j)
    # Extra facts quoted in the pack's prose documents -----------------------------------
    for split in ("valid", "test"):
        f.json(f"stats.{split}.parse_fail_share", "stats", "splits", split, "parse_fail_share")
        f.json(
            f"prep.{split}.overlap_before", "prep", "splits", split, "overlap", "coverage_before"
        )
        f.json(f"prep.{split}.ast_none", "prep", "splits", split, "strip_methods", "ast_none")
    f.json("ea.n_exported", "ea_export", "n_queries")
    f.json("ea.n_per_group_exported", "ea_export", "sampling", "n_per_group")
    vt = int(res.get("real", "match", "matched_by_split", "valid")) + int(  # type: ignore[arg-type]
        res.get("real", "match", "matched_by_split", "test")
    )  # type: ignore[arg-type]
    f.add(
        "real.match.valid_plus_test",
        vt,
        "real",
        "match.matched_by_split.valid + match.matched_by_split.test (derived)",
    )
    f.add(
        "real.match.valid_plus_test_rate",
        vt / float(res.get("real", "match", "n_python_annotations")),
        "real",  # type: ignore[arg-type]
        "(matched_by_split.valid + .test) / match.n_python_annotations (derived)",
    )
    rows = res.csv("tr_queries")
    same = [
        i
        for i, r in enumerate(rows, 1)
        if " ".join(r["query_tr"].split()) == " ".join(r["query_tr_draft"].split())
    ]
    f.add(
        "tr.unedited",
        len(same),
        "tr_queries",
        "rows with query_tr == query_tr_draft, whitespace-normalized (derived count)",
    )
    f.add(
        "tr.unedited_1_50",
        sum(i <= 50 for i in same),
        "tr_queries",
        "same count, rows 1-50 (derived)",
    )
    f.add(
        "tr.changed_51_100",
        sum(1 for i in range(51, len(rows) + 1) if i not in same),
        "tr_queries",
        "rows 51-100 with query_tr != query_tr_draft (derived)",
    )
    return f


# --------------------------------------------------------------------------------------------
# Tables
# --------------------------------------------------------------------------------------------


@dataclass
class Cell:
    """A table cell: a fact shown with a formatter, or plain text."""

    text: str
    fact: str | None = None
    raw: Any = None


@dataclass
class Table:
    number: int
    slug: str
    caption: str
    columns: list[tuple[str, str]]  # (csv key, Turkish header)
    rows: list[dict[str, Cell]] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    sources: list[str] = field(default_factory=list)

    @property
    def stem(self) -> str:
        return f"tablo_{self.number:02d}_{self.slug}"


class TableBuilder:
    """Builds tables from facts and records which table uses which fact."""

    def __init__(self, facts: Facts) -> None:
        self.facts = facts

    def num(self, table: Table, fact: str, fmt: str, *args: int) -> Cell:
        ft = self.facts.use(fact, f"Tablo {table.number}")
        value = ft.value
        if fmt in ("tr_int", "en_int"):
            value = int(round(value))
        text = FORMATTERS[fmt](value, *args)
        if SOURCES_REVERSE.get(ft.file) and ft.file not in table.sources:
            table.sources.append(ft.file)
        return Cell(text, fact, value)

    def ci(self, table: Table, base: str, d: int) -> tuple[Cell, Cell]:
        """Difference and its CI as two cells (``+0,0873`` and ``[+0,0812; +0,0934]``)."""
        diff = self.num(table, f"{base}.diff", "tr_signed", d)
        lo = self.num(table, f"{base}.ci_low", "tr_signed", d)
        hi = self.num(table, f"{base}.ci_high", "tr_signed", d)
        return diff, Cell(f"[{lo.text}; {hi.text}]", None, (lo.raw, hi.raw))


SOURCES_REVERSE = {v: k for k, v in SOURCES.items()}


def _t(text: str) -> Cell:
    return Cell(text, None, text)


def build_tables(facts: Facts) -> list[Table]:
    tb = TableBuilder(facts)
    tables: list[Table] = []

    # 1. Data filters
    t = Table(
        1,
        "veri_filtreleri",
        "CodeSearchNet Python doğrulama (valid) ve test bölümlerinde filtreleme adımları: "
        "her adımda çıkarılan ve kalan fonksiyon sayısı (filtre sırası CLAUDE.md §3 "
        "kural 3).",
        [
            ("step", "Adım"),
            ("valid_removed", "Valid: çıkarılan"),
            ("valid_remaining", "Valid: kalan"),
            ("test_removed", "Test: çıkarılan"),
            ("test_remaining", "Test: kalan"),
        ],
    )
    t.rows.append(
        {
            "step": _t("Ham veri"),
            "valid_removed": _t("–"),
            "valid_remaining": tb.num(t, "prep.valid.input", "tr_int"),
            "test_removed": _t("–"),
            "test_remaining": tb.num(t, "prep.test.input", "tr_int"),
        }
    )
    step_tr = {
        "empty_or_unusable": "Boş / kullanılamaz sorgu veya docstring",
        "query_under_3_words": "Sorgu 3 sözcükten kısa",
        "non_latin_query": "Latin dışı yazı (pay > %15)",
        "duplicate_code": "Birebir aynı kod",
        "shared_query": "Birden çok fonksiyonda aynı sorgu",
    }
    for step, label in step_tr.items():
        t.rows.append(
            {
                "step": _t(label),
                "valid_removed": tb.num(t, f"prep.valid.{step}.removed", "tr_int"),
                "valid_remaining": tb.num(t, f"prep.valid.{step}.remaining", "tr_int"),
                "test_removed": tb.num(t, f"prep.test.{step}.removed", "tr_int"),
                "test_remaining": tb.num(t, f"prep.test.{step}.remaining", "tr_int"),
            }
        )
    t.notes.append(
        "Docstring'i `ast` ile silinemeyen (ayrıştırılamayan) fonksiyonlarda düzenli "
        "ifade yedeği kullanıldı: valid "
        + tb.num(t, "prep.valid.regex", "tr_int").text
        + ", test "
        + tb.num(t, "prep.test.regex", "tr_int").text
        + " fonksiyon (filtrelerden önce)."
    )
    tables.append(t)

    # 2. Valid selection
    t = Table(
        2,
        "valid_secim",
        "Doğrulama (valid) bölümünde ayar seçimi, tam havuz (19.791 sorgu). Seçim kuralı "
        "her deneyden önce sabitlendi: en yüksek valid MRR@10. Test bölümü seçimde hiç "
        "kullanılmadı.",
        [
            ("config", "Yapılandırma"),
            ("selected", "Seçildi"),
            *[(m, METRIC_TR[m]) for m in METRICS],
        ],
    )
    rows = [
        ("bm25_a_textbook", "BM25, sözcükleme (a), k1 = 1,2, b = 0,75 (ders kitabı)", "temel"),
        ("bm25_b_textbook", "BM25, sözcükleme (b), k1 = 1,2, b = 0,75", ""),
        ("bm25_c_textbook", "BM25, sözcükleme (c), k1 = 1,2, b = 0,75", ""),
        ("bm25_c_selected", "BM25, sözcükleme (c), k1 = 1,5, b = 1,0", "evet"),
        ("minilm_128", "MiniLM, en çok 128 token", "evet"),
        ("minilm_256", "MiniLM, en çok 256 token", ""),
        ("minilm_512", "MiniLM, en çok 512 token", ""),
        ("unixcoder_128", "UniXcoder, en çok 128 token", "evet"),
        ("unixcoder_256", "UniXcoder, en çok 256 token", ""),
        ("unixcoder_512", "UniXcoder, en çok 512 token", ""),
        ("hybrid_c2", "Hibrit RRF (BM25 c + MiniLM), c = 2", "evet"),
        ("hybrid_c10", "Hibrit RRF (BM25 c + MiniLM), c = 10", ""),
        ("hybrid_c60", "Hibrit RRF (BM25 c + MiniLM), c = 60", ""),
    ]
    for run, label, sel in rows:
        row = {"config": _t(label), "selected": _t(sel)}
        for m in METRICS:
            row[m] = tb.num(t, f"valid.{run}.{m}", "tr_dec", 4)
        t.rows.append(row)
    t.notes.append(
        "BM25 ızgarası: sözcükleme (c), robertson IDF, k1 ∈ {0,9; 1,2; 1,5; 2,0}, "
        "b ∈ {0,5; 0,75; 0,9; 1,0}; ızgaranın tamamı results/"
        "20261106_001239_bm25_valid_phase4_table.csv ve "
        "results/20261106_001725_bm25_valid_b_extension_summary.json dosyalarındadır."
    )
    tables.append(t)

    # 3. Final test table
    t = Table(
        3,
        "final_test",
        "Test bölümü, tam havuz (19.647 sorgu ve aday): son yapılandırmaların sonuçları "
        "(FINAL TEST RUN). Hibrit c = 2 yalnız valid üzerinde seçildi.",
        [("method", "Yöntem"), ("n", "Sorgu sayısı"), *[(m, METRIC_TR[m]) for m in METRICS]],
    )
    for m in (*METHODS_P6, "hybrid"):
        row = {"method": _t(METHOD_TR[m]), "n": tb.num(t, f"test.full.{m}.n", "tr_int")}
        for metric in METRICS:
            row[metric] = tb.num(t, f"test.full.{m}.{metric}", "tr_dec", 4)
        t.rows.append(row)
    t.notes.append(
        "Doğru fonksiyon ilk 10'da değilse karşılıklı sıra 0 sayılır; eşit skorlarda "
        "kötümser kural (doğru öğenin sırası = 1 + skoru ≥ olan diğer aday sayısı)."
    )
    tables.append(t)

    # 4. Paired comparisons
    t = Table(
        4,
        "eslestirilmis_karsilastirmalar",
        "Test, tam havuz: yöntem çiftleri arasındaki eşleştirilmiş karşılaştırmalar (A − B). "
        "ΔMRR@10 için yüzdelik bootstrap %95 güven aralığı (1.000 yeniden örnekleme, tohum "
        "42); Recall@10 isabetleri için kesin McNemar testi.",
        [
            ("pair", "Karşılaştırma (A − B)"),
            ("diff", "ΔMRR@10"),
            ("ci", "%95 GA"),
            ("b", "b (A isabet, B kaçırdı)"),
            ("c", "c (A kaçırdı, B isabet)"),
            ("p", "McNemar p"),
        ],
    )
    for a, b in (
        ("minilm", "bm25_c"),
        ("unixcoder", "bm25_c"),
        ("unixcoder", "minilm"),
        ("hybrid", "bm25_c"),
        ("hybrid", "minilm"),
    ):
        base = f"cmp.{a}-{b}"
        diff, ci = tb.ci(t, base, 4)
        t.rows.append(
            {
                "pair": _t(f"{METHOD_SHORT[a]} − {METHOD_SHORT[b]}"),
                "diff": diff,
                "ci": ci,
                "b": tb.num(t, f"{base}.mcnemar_b", "tr_int"),
                "c": tb.num(t, f"{base}.mcnemar_c", "tr_int"),
                "p": tb.num(t, f"{base}.p", "tr_p"),
            }
        )
    t.notes.append(
        "p = 0 olarak kaydedilen değer kayan nokta alt sınırının altındadır "
        '("< 1e−300" olarak gösterildi).'
    )
    tables.append(t)

    # 5. Pool size
    t = Table(
        5,
        "havuz_buyuklugu",
        "Havuz büyüklüğü deneyi (test): iç içe havuzlar 1.000 ⊂ 5.000 ⊂ 19.647 "
        "(tohum 42). Bir havuzun sorguları yalnız o havuzdaki fonksiyonlardan gelir.",
        [
            ("method", "Yöntem"),
            *[
                (f"{p}_{m}", f"{lab} {METRIC_TR[m]}")
                for p, lab in (("1k", "1k"), ("5k", "5k"), ("full", "Tam"))
                for m in ("MRR@10", "Recall@10")
            ],
        ],
    )
    for m in METHODS_P6:
        row = {"method": _t(METHOD_TR[m])}
        for p in POOLS:
            for metric in ("MRR@10", "Recall@10"):
                row[f"{p}_{metric}"] = tb.num(t, f"test.{p}.{m}.{metric}", "tr_dec", 4)
        t.rows.append(row)
    t.notes.append(
        "Recall@1 ve Recall@5 değerleri tablo_05_havuz_buyuklugu.csv yerine "
        "results/20261117_160327_final_test_table.csv dosyasındadır."
    )
    tables.append(t)

    # 6. Length buckets
    t = Table(
        6,
        "uzunluk_dilimleri",
        "Test, tam havuz: sorgu uzunluğu (boşlukla ayrılmış sözcük) ve kod uzunluğu (boş "
        "olmayan satır, docstring'i silinmiş kod) dörde bölünmüş dilimlerine göre MRR@10. "
        "Betimleyici analiz; dilim kuralı test koşusundan önce sabitlendi.",
        [
            ("feature", "Özellik"),
            ("range", "Dilim"),
            ("n", "Sorgu sayısı"),
            *[(m, METHOD_SHORT[m]) for m in METHODS_P6],
        ],
    )
    feat_tr = {"query_words": "Sorgu (sözcük)", "code_lines": "Kod (satır)"}
    ranges = {}
    for r in facts.res.csv("p6_buckets"):
        ranges[(r["feature"], r["bucket"])] = r["range"]
    for feat in ("query_words", "code_lines"):
        for bucket in ("0", "1", "2", "3"):
            base = f"bucket.{feat}.{bucket}"
            row = {
                "feature": _t(feat_tr[feat]),
                "range": _t(ranges[(feat, bucket)].replace("-", "–")),
                "n": tb.num(t, f"{base}.n", "tr_int"),
            }
            for m in METHODS_P6:
                row[m] = tb.num(t, f"{base}.{m}.MRR@10", "tr_dec", 4)
            t.rows.append(row)
    t.notes.append(
        "Recall@10 değerleri results/20261117_160327_final_test_buckets.csv dosyasındadır."
    )
    tables.append(t)

    # 7. Truncation
    t = Table(
        7,
        "kesilme",
        "Test, tam havuz: 128 token sınırında kesilen ve kesilmeyen belgelerde başarı. "
        "BM25 (c) hiç kesilmez; aynı bölmede kontrol olarak verilmiştir.",
        [
            ("tokenizer", "Bölme (sözcükleyici)"),
            ("truncated", "Belge kesildi mi"),
            ("n", "Sorgu sayısı"),
            ("share", "Havuzdaki pay"),
            ("dense_mrr", "Vektör modeli MRR@10"),
            ("dense_r10", "Vektör modeli Recall@10"),
            ("bm25_mrr", "BM25 (c) MRR@10"),
            ("bm25_r10", "BM25 (c) Recall@10"),
        ],
    )
    for model in ("minilm", "unixcoder"):
        for trunc, lab in (("False", "hayır"), ("True", "evet")):
            base = f"trunc.{model}.{trunc}"
            t.rows.append(
                {
                    "tokenizer": _t(METHOD_SHORT[model]),
                    "truncated": _t(lab),
                    "n": tb.num(t, f"{base}.n", "tr_int"),
                    "share": tb.num(t, f"{base}.share", "tr_pct", 1),
                    "dense_mrr": tb.num(t, f"{base}.{model}.MRR@10", "tr_dec", 4),
                    "dense_r10": tb.num(t, f"{base}.{model}.Recall@10", "tr_dec", 4),
                    "bm25_mrr": tb.num(t, f"{base}.bm25_c.MRR@10", "tr_dec", 4),
                    "bm25_r10": tb.num(t, f"{base}.bm25_c.Recall@10", "tr_dec", 4),
                }
            )
    t.notes.append("Kesilme: özel tokenlar dahil belge token sayısı > 128.")
    tables.append(t)

    # 8. Real queries: setup
    t = Table(
        8,
        "gercek_sorgular_kurulum",
        "99 gerçek sorgu (CodeSearchNet insan etiketleri): eşleştirme ve değerlendirme kapsamı.",
        [("item", "Öğe"), ("value", "Değer")],
    )
    items = [
        ("Python etiket satırı", "real.match.n_python_annotations", "tr_int"),
        (
            "URL ile eşleşen etiket satırı (train araması dahil)",
            "real.match.n_annotations_matched_url",
            "tr_int",
        ),
        ("Eşleşme oranı (train araması dahil)", "real.match.annotation_match_rate", "tr_pct"),
        ("– bunlardan train bölümünde", "real.match.by_split.train", "tr_int"),
        ("– bunlardan valid bölümünde", "real.match.by_split.valid", "tr_int"),
        ("– bunlardan test bölümünde", "real.match.by_split.test", "tr_int"),
        (
            "Eşleşip filtrelerden geçmiş (işlenmiş valid + test verisinde) etiket satırı",
            "real.match.n_annotations_matched_processed",
            "tr_int",
        ),
        ("Sorgu sayısı", "real.n_queries", "tr_int"),
        ("Değerlendirilen sorgu (nDCG@10; en az bir g ≥ 1)", "real.n_queries_evaluated", "tr_int"),
        ("Recall@10 için sorgu (en az bir g ≥ 2)", "real.n_queries_recall", "tr_int"),
        ("Aday havuzu (test havuzu + etiketli fonksiyonlar)", "real.pool.n_pool", "tr_int"),
        ("Havuza eklenen etiketli fonksiyon", "real.pool.n_extra", "tr_int"),
        ("– bunların train bölümünden gelenleri", "real.pool.extra_train", "tr_int"),
        ("Gerçek sorgu uzunluğu, ortanca (sözcük)", "real.len.real_median", "tr_dec0"),
        (
            "Docstring sorgu uzunluğu (test), ortanca (sözcük)",
            "real.len.docstring_test_median",
            "tr_dec0",
        ),
    ]
    for label, fact, fmt in items:
        if fmt == "tr_dec0":
            cell = tb.num(t, fact, "tr_dec", 0)
        elif fmt == "tr_pct":
            cell = tb.num(t, fact, "tr_pct", 1)
        else:
            cell = tb.num(t, fact, fmt)
        t.rows.append({"item": _t(label), "value": cell})
    tables.append(t)

    # 9. Real queries: metrics
    t = Table(
        9,
        "gercek_sorgular",
        "99 gerçek sorgu: nDCG@10 (kazanç 2^g − 1, etiketsiz fonksiyon = 0) ve Recall@10 "
        "(ilgili = ortalama not g ≥ 2). Ek sütunlar: yalnız etiketli sonuçlarla nDCG@10 ve "
        "ilk 10'daki ortalama etiketli sonuç sayısı.",
        [
            ("method", "Yöntem"),
            ("ndcg", "nDCG@10"),
            ("r10", "Recall@10"),
            ("ndcg_judged", "nDCG@10 (yalnız etiketli)"),
            ("judged", "İlk 10'da etiketli sonuç (ort.)"),
        ],
    )
    for m in METHODS_REAL:
        t.rows.append(
            {
                "method": _t(METHOD_SHORT[m]),
                "ndcg": tb.num(t, f"real.{m}.nDCG@10", "tr_dec", 3),
                "r10": tb.num(t, f"real.{m}.Recall@10", "tr_dec", 3),
                "ndcg_judged": tb.num(t, f"real.{m}.nDCG@10_judged_only", "tr_dec", 3),
                "judged": tb.num(t, f"real.{m}.mean_judged_in_top10", "tr_dec", 2),
            }
        )
    tables.append(t)

    # 10. Real queries: comparisons
    t = Table(
        10,
        "gercek_sorgular_karsilastirma",
        "99 gerçek sorgu: eşleştirilmiş bootstrap karşılaştırmaları (A − B; %95 GA, 1.000 "
        "yeniden örnekleme, tohum 42). n = 95 (nDCG@10) ve 88 (Recall@10): eğilim olarak "
        "okunmalıdır.",
        [
            ("pair", "Karşılaştırma (A − B)"),
            ("ndcg", "ΔnDCG@10"),
            ("ndcg_ci", "%95 GA"),
            ("r10", "ΔRecall@10"),
            ("r10_ci", "%95 GA"),
        ],
    )
    for a, b in (
        ("minilm", "bm25_c"),
        ("unixcoder", "bm25_c"),
        ("unixcoder", "minilm"),
        ("hybrid", "bm25_c"),
        ("hybrid", "minilm"),
    ):
        d1, c1 = tb.ci(t, f"real.cmp.{a}-{b}.nDCG@10", 3)
        d2, c2 = tb.ci(t, f"real.cmp.{a}-{b}.Recall@10", 3)
        t.rows.append(
            {
                "pair": _t(f"{METHOD_SHORT[a]} − {METHOD_SHORT[b]}"),
                "ndcg": d1,
                "ndcg_ci": c1,
                "r10": d2,
                "r10_ci": c2,
            }
        )
    tables.append(t)

    # 11. Turkish: metrics
    t = Table(
        11,
        "turkce_sorgular",
        "Türkçe sorgular (test, tam havuz 19.647 aday; aynı 100 sorgu İngilizce (EN) ve "
        "Türkçe (TR)). Türkçe sorgular yapay zekâ taslağı + insan son düzeltmesi, kod "
        "karışık (İngilizce teknik terimler korundu). n = 100: eğilim olarak okunmalıdır.",
        [
            ("method", "Yöntem"),
            ("mrr_en", "MRR@10 EN"),
            ("mrr_tr", "MRR@10 TR"),
            ("r1_en", "Recall@1 EN"),
            ("r1_tr", "Recall@1 TR"),
            ("r10_en", "Recall@10 EN"),
            ("r10_tr", "Recall@10 TR"),
        ],
    )
    for m in METHODS_TR:
        t.rows.append(
            {
                "method": _t(METHOD_TR[m]),
                "mrr_en": tb.num(t, f"tr.{m}.en.MRR@10", "tr_dec", 3),
                "mrr_tr": tb.num(t, f"tr.{m}.tr.MRR@10", "tr_dec", 3),
                "r1_en": tb.num(t, f"tr.{m}.en.Recall@1", "tr_dec", 2),
                "r1_tr": tb.num(t, f"tr.{m}.tr.Recall@1", "tr_dec", 2),
                "r10_en": tb.num(t, f"tr.{m}.en.Recall@10", "tr_dec", 2),
                "r10_tr": tb.num(t, f"tr.{m}.tr.Recall@10", "tr_dec", 2),
            }
        )
    t.notes.append(
        "BM25 (c) sorgu terimleri (sözlükte bulunan): ortalama EN "
        + tb.num(t, "tr.terms.mean_terms_en", "tr_dec", 2).text
        + ", TR "
        + tb.num(t, "tr.terms.mean_terms_tr", "tr_dec", 2).text
        + " (bunların İngilizce sorguyla ortak olanları "
        + tb.num(t, "tr.terms.mean_terms_tr_shared_with_en", "tr_dec", 2).text
        + "); hiç terimi sözlükte olmayan TR sorgu: "
        + tb.num(t, "tr.terms.tr_queries_with_0_terms", "tr_int").text
        + "."
    )
    tables.append(t)

    # 12. Turkish: comparisons
    t = Table(
        12,
        "turkce_sorgular_karsilastirma",
        "Türkçe sorgular: önceden kaydedilmiş eşleştirilmiş bootstrap karşılaştırmaları "
        "(A − B; %95 GA, 1.000 yeniden örnekleme, tohum 42; n = 100).",
        [
            ("pair", "Karşılaştırma (A − B)"),
            ("mrr", "ΔMRR@10"),
            ("mrr_ci", "%95 GA"),
            ("r1", "ΔRecall@1"),
            ("r1_ci", "%95 GA"),
            ("r10", "ΔRecall@10"),
            ("r10_ci", "%95 GA"),
        ],
    )
    pairs = [(f"{m}_tr", f"{m}_en", f"{METHOD_SHORT[m]}: TR − EN") for m in METHODS_TR]
    pairs.append(("multilingual_minilm_tr", "minilm_en", "Çok dilli MiniLM TR − MiniLM EN"))
    for a, b, label in pairs:
        row = {"pair": _t(label)}
        for metric, key in (("MRR@10", "mrr"), ("Recall@1", "r1"), ("Recall@10", "r10")):
            d, c = tb.ci(t, f"tr.cmp.{a}-{b}.{metric}", 3 if metric == "MRR@10" else 2)
            row[key], row[f"{key}_ci"] = d, c
        t.rows.append(row)
    tables.append(t)

    # 13. Error analysis: distribution
    t = Table(
        13,
        "hata_kategorileri",
        "Hata analizi: 60 başarısızlık örneğinin (grup başına 20) son kategori dağılımı. "
        "Etiketler yapay zekâ ön etiketli, insan doğrulamalı. n = 60: eğilim olarak "
        'okunmalıdır; "Tümü" sütunu üç grubu eşit ağırlıklandırır.',
        [
            ("code", "Kod"),
            ("category", "Kategori"),
            *[(g, GROUP_TR[g]) for g in GROUPS],
            ("all", "Tümü"),
        ],
    )
    for code in CATEGORY_CODES:
        row = {"code": _t(str(code)), "category": _t(CATEGORY_TR[code])}
        for g in (*GROUPS, "all"):
            n = tb.num(t, f"ea.dist.{g}.{code}.count", "tr_int")
            s = tb.num(t, f"ea.dist.{g}.{code}.share", "tr_pct", 0)
            row[g] = Cell(f"{n.text} ({s.text})", n.fact, n.raw)
        t.rows.append(row)
    t.notes.append(
        "Uygun (eligible) sorgu sayıları (test, tam havuz): "
        + "; ".join(f"{GROUP_TR[g]} {tb.num(t, f'ea.eligible.{g}', 'tr_int').text}" for g in GROUPS)
        + "."
    )
    tables.append(t)

    # 14. Error analysis: agreement
    t = Table(
        14,
        "hata_etiket_uyumu",
        "Hata analizi: Claude ön etiketleri ile insan doğrulamasından sonraki son "
        "etiketlerin uyumu. Doğrulayıcılar yapay zekâ etiketini önce gördü (çapalama "
        "yanlılığı); bu oranlar bağımsız iki insan arasındaki uyumun üst sınırı gibi "
        "okunmalıdır.",
        [("scope", "Kapsam"), ("n", "n"), ("agree", "Uyum (değiştirilmeyen)"), ("rate", "Oran")],
    )
    scopes = [
        ("Tümü", "overall"),
        ("Doğrulayıcı: Yağmur Demirkaya", "yagmur"),
        ("Doğrulayıcı: Toprak Tahir Omaç", "toprak"),
        *[(f"Grup: {GROUP_TR[g]}", g) for g in GROUPS],
    ]
    for label, key in scopes:
        t.rows.append(
            {
                "scope": _t(label),
                "n": tb.num(t, f"ea.agree.{key}.n", "tr_int"),
                "agree": tb.num(t, f"ea.agree.{key}.agree", "tr_int"),
                "rate": tb.num(t, f"ea.agree.{key}.rate", "tr_pct", 1),
            }
        )
    t.notes.append(
        "Cohen's kappa (Claude ön etiketi – son etiket): "
        + tb.num(t, "ea.kappa", "tr_dec", 3).text
        + " (ders kitabı §3.9)."
    )
    tables.append(t)

    # 15. Error analysis: confusion matrix
    t = Table(
        15,
        "hata_karisiklik_matrisi",
        "Hata analizi: Claude ön etiketi (satır) ile son etiket (sütun) karışıklık "
        "matrisi, 60 örnek. Köşegen dışı 5 hücre doğrulayıcıların değiştirdiği etiketlerdir.",
        [("claude", "Claude ↓ / Son →"), *[(str(c), str(c)) for c in CATEGORY_CODES]],
    )
    for cl in CATEGORY_CODES:
        row = {"claude": _t(f"{cl} {CATEGORY_TR[cl]}")}
        for fi in CATEGORY_CODES:
            row[str(fi)] = tb.num(t, f"ea.cm.{cl}.{fi}", "tr_int")
        t.rows.append(row)
    tables.append(t)

    # 16. Timing
    t = Table(
        16,
        "sureler",
        "Süreler (valid, tam havuz 19.791 fonksiyon; MacBook Air, Apple Silicon; BM25 CPU, "
        "vektör modelleri torch MPS). Tek sorgu = 1.000 rastgele sorgunun ortalaması.",
        [
            ("method", "Yöntem"),
            ("index_s", "Dizin / gömme süresi (s)"),
            ("query_ms", "Tek sorgu (ms)"),
        ],
    )
    for key, label in (
        ("bm25_a", "BM25 (a): dizin oluşturma"),
        ("bm25_c", "BM25 (c): dizin oluşturma"),
        ("minilm", "MiniLM (128): kod gömme"),
        ("unixcoder", "UniXcoder (128): kod gömme"),
    ):
        t.rows.append(
            {
                "method": _t(label),
                "index_s": tb.num(t, f"timing.{key}.index_s", "tr_dec", 2),
                "query_ms": tb.num(t, f"timing.{key}.query_ms", "tr_dec", 2),
            }
        )
    t.notes.append(
        "BM25 tek sorgu = sözcükleme + skor + ilk 10; vektör tek sorgu = sorgu "
        "kodlama + arama. Test koşusu ikinci makinede (Windows, yalnız CPU) yapıldığı "
        "için test süreleri karşılaştırılabilir değildir."
    )
    tables.append(t)

    # 17. Phase 12: translate-then-search metrics
    t = Table(
        17,
        "ceviri_sonra_arama",
        "Çeviri-sonra-arama (Faz 12; test, tam havuz 19.647 aday; Faz 8'in aynı 100 sorgusu). "
        "TR→EN: Türkçe sorgu opus-mt-tr-en ile yerelde İngilizceye çevrildi (açgözlü "
        "kod çözme), sonra dondurulmuş İngilizce yöntemlerle arandı. Protokol önceden "
        "kaydedildi; n = 100: eğilim olarak okunmalıdır.",
        [
            ("method", "Yöntem"),
            ("query", "Sorgu"),
            ("mrr", "MRR@10"),
            ("r1", "Recall@1"),
            ("r5", "Recall@5"),
            ("r10", "Recall@10"),
        ],
    )
    for m, c in TTS_RUNS:
        t.rows.append(
            {
                "method": _t(METHOD_TR[m]),
                "query": _t(TTS_COND_TR[c]),
                "mrr": tb.num(t, f"tts.{m}.{c}.MRR@10", "tr_dec", 4),
                "r1": tb.num(t, f"tts.{m}.{c}.Recall@1", "tr_dec", 2),
                "r5": tb.num(t, f"tts.{m}.{c}.Recall@5", "tr_dec", 2),
                "r10": tb.num(t, f"tts.{m}.{c}.Recall@10", "tr_dec", 2),
            }
        )
    t.notes.append(
        "Çevirinin İngilizce özgün sorguya yüzeysel benzerliği (Jaccard, ortalama): TR→EN "
        + tb.num(t, "tts.jaccard.tr2en_vs_en.mean", "tr_dec", 2).text
        + ", doğrudan TR "
        + tb.num(t, "tts.jaccard.tr_vs_en.mean", "tr_dec", 2).text
        + "; özgün sözcük kümesini birebir veren çeviri: "
        + tb.num(t, "tts.jaccard.tr2en_vs_en.n_equal_1", "tr_int").text
        + ". Türkçe sorgular İngilizce docstring'lerden çevrildiği için geri çeviri özgün "
        "ifadeye yakın düşer: TR→EN sonuçları gerçek Türkçe kullanıcı sorguları için iyimser "
        "bir üst sınırdır. İngilizce teknik terim içeren "
        + tb.num(t, "tts.terms.n_queries_with_kept_terms", "tr_int").text
        + " sorgudan "
        + tb.num(t, "tts.terms.n_queries_with_lost_or_altered_term", "tr_int").text
        + " tanesinde en az bir terim çeviride kayboldu ya da değişti."
    )
    tables.append(t)

    # 18. Phase 12: comparisons and gap closed
    t = Table(
        18,
        "ceviri_sonra_arama_karsilastirma",
        "Çeviri-sonra-arama: önceden kaydedilmiş eşleştirilmiş karşılaştırmalar (A − B; "
        "bootstrap %95 GA, 1.000 yeniden örnekleme, tohum 42; McNemar tam testi, ilk 10 "
        "isabeti; n = 100) ve kapanan açık = (TR→EN − TR) / (EN − TR).",
        [
            ("pair", "Karşılaştırma (A − B)"),
            ("mrr", "ΔMRR@10"),
            ("mrr_ci", "%95 GA"),
            ("r10", "ΔRecall@10"),
            ("r10_ci", "%95 GA"),
            ("mc", "McNemar (yalnız A / yalnız B)"),
            ("p", "p"),
            ("gap", "Kapanan açık (MRR@10)"),
        ],
    )
    cmps = [(f"{m}_tr2en", f"{m}_tr", f"{METHOD_SHORT[m]}: TR→EN − TR", m) for m in TTS_METHODS]
    cmps += [(f"{m}_tr2en", f"{m}_en", f"{METHOD_SHORT[m]}: TR→EN − EN", None)
             for m in TTS_METHODS]  # fmt: skip
    best = str(facts.res.get("tts_summary", "best_tr2en_method"))
    cmps.append((f"{best}_tr2en", "multilingual_minilm_tr",
                 f"{METHOD_SHORT[best]} TR→EN − Çok dilli MiniLM TR", None))  # fmt: skip
    for a, b, label, gap_m in cmps:
        base = f"tts.cmp.{a}-{b}"
        d1, c1 = tb.ci(t, f"{base}.MRR@10", 3)
        d2, c2 = tb.ci(t, f"{base}.Recall@10", 2)
        a_only = tb.num(t, f"{base}.mcnemar.a_only", "tr_int").text
        b_only = tb.num(t, f"{base}.mcnemar.b_only", "tr_int").text
        t.rows.append(
            {
                "pair": _t(label),
                "mrr": d1,
                "mrr_ci": c1,
                "r10": d2,
                "r10_ci": c2,
                "mc": _t(f"{a_only} / {b_only}"),
                "p": tb.num(t, f"{base}.mcnemar.p_value", "tr_p"),
                "gap": tb.num(t, f"tts.gap.{gap_m}.MRR@10", "tr_dec", 2) if gap_m else _t("–"),
            }
        )
    t.notes.append(
        "En iyi TR→EN yöntemi önceden kaydedilen kurala göre (en yüksek TR→EN MRR@10) aynı 100 "
        "sorguda seçildi; son satırın GA'sı bu yüzden biraz iyimserdir. 9 karşılaştırma, çoklu "
        "karşılaştırma düzeltmesi yok."
    )
    tables.append(t)
    return tables


def table_markdown(t: Table) -> str:
    lines = [f"**Tablo {t.number}.** {t.caption}", ""]
    lines.append("| " + " | ".join(h for _, h in t.columns) + " |")
    lines.append("|" + "|".join("---" for _ in t.columns) + "|")
    for row in t.rows:
        lines.append("| " + " | ".join(row[k].text for k, _ in t.columns) + " |")
    lines.append("")
    for note in t.notes:
        lines.append(f"Not: {note}")
        lines.append("")
    lines.append("Kaynak: " + ", ".join(f"`results/{s}`" for s in t.sources) + ".")
    lines.append("")
    return "\n".join(lines)


def table_csv_rows(t: Table) -> list[list[str]]:
    """Raw values; a confidence-interval cell becomes two columns ``<key>_low``, ``<key>_high``."""
    split = {k for k, _ in t.columns if t.rows and isinstance(t.rows[0][k].raw, tuple)}
    header: list[str] = []
    for k, _ in t.columns:
        header += [f"{k}_low", f"{k}_high"] if k in split else [k]
    out = [header]
    for row in t.rows:
        vals: list[str] = []
        for k, _ in t.columns:
            raw = row[k].raw
            if k in split:
                vals += [repr(float(x)) for x in raw]
            elif isinstance(raw, float):
                vals.append(repr(raw))
            else:
                vals.append(str(raw))
        out.append(vals)
    return out


# --------------------------------------------------------------------------------------------
# Figures (drawn only from table cells)
# --------------------------------------------------------------------------------------------


@dataclass
class Figure:
    number: int
    slug: str
    caption: str
    tables: list[int]

    @property
    def stem(self) -> str:
        return f"sekil_{self.number:02d}_{self.slug}"


FIGURES: list[Figure] = [
    Figure(
        1,
        "test_yontemler",
        "Test bölümü, tam havuz (19.647 sorgu): beş yöntemin MRR@10, Recall@1, Recall@5 ve "
        "Recall@10 değerleri. Vektör modelleri ve hibrit, ayarlanmış BM25'ten (c) belirgin "
        "biçimde yüksektir; hibritin kazancı en çok Recall@5 ve Recall@10'dadır.",
        [3],
    ),
    Figure(
        2,
        "havuz_buyuklugu",
        "Havuz büyüklüğüne göre MRR@10 (test; 1.000, 5.000 ve 19.647 fonksiyonluk iç içe "
        "havuzlar, logaritmik x ekseni; y ekseni 0,2'den başlar). Havuz büyüdükçe tüm "
        "yöntemler düşer; yöntemlerin sırası her havuzda aynıdır.",
        [5],
    ),
    Figure(
        3,
        "uzunluk_dilimleri",
        "Sorgu uzunluğu (sol) ve kod uzunluğu (sağ) dörde bölünmüş dilimlerine göre MRR@10 "
        "(test, tam havuz). Betimleyici; dilimler test havuzunun çeyrekleridir.",
        [6],
    ),
    Figure(
        4,
        "kesilme",
        "128 token sınırında belgesi kesilen ve kesilmeyen sorgularda Recall@10 (test, tam "
        "havuz). Sol: MiniLM'in sözcükleyicisine göre bölme; sağ: UniXcoder'ınkine göre. "
        "BM25 (c) hiç kesilmediği için aynı bölmede kontrol olarak gösterilir.",
        [7],
    ),
    Figure(
        5,
        "gercek_sorgular",
        "99 gerçek sorgu (CodeSearchNet insan etiketleri): nDCG@10 (n = 95) ve Recall@10 "
        "(n = 88). Etiketsiz sonuçlar ilgisiz sayıldı; etiketlerin yalnız %53,3'ü bir "
        "fonksiyonla eşleşti. Ek kontrol olarak okunmalıdır.",
        [9],
    ),
    Figure(
        6,
        "turkce_sorgular",
        "Aynı 100 test sorgusunun İngilizce (EN) ve Türkçe (TR) sürümlerinde MRR@10 (tam "
        "havuz, 19.647 aday). Türkçe sorgular yapay zekâ taslağı + insan son düzeltmesi ve "
        "kod karışıktır. n = 100: eğilim olarak okunmalıdır.",
        [11],
    ),
    Figure(
        7,
        "hata_kategorileri",
        "Hata analizi: başarısızlık grubuna göre son hata kategorileri (grup başına 20 "
        "örnek; yapay zekâ ön etiketli, insan doğrulamalı). n = 60: eğilim olarak "
        "okunmalıdır.",
        [13],
    ),
]


def _style(plt) -> None:  # type: ignore[no-untyped-def]
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 8,
            "axes.titlesize": 9,
            "axes.labelsize": 8,
            "legend.fontsize": 7.5,
            "xtick.labelsize": 7.5,
            "ytick.labelsize": 7.5,
            "axes.edgecolor": TEXT_2,
            "axes.labelcolor": TEXT,
            "xtick.color": TEXT_2,
            "ytick.color": TEXT_2,
            "text.color": TEXT,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "svg.hashsalt": "report-pack",
        }
    )


def _tr_axis(ax, d: int = 1) -> None:  # type: ignore[no-untyped-def]
    from matplotlib.ticker import FuncFormatter

    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _p: tr_dec(v, d)))
    ax.yaxis.grid(True, color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)


def _bars(
    ax,
    groups: Sequence[str],
    series: Sequence[tuple[str, str, Sequence[float]]],  # type: ignore[no-untyped-def]
    label_fmt: Callable[[float], str],
    width: float = 0.8,
) -> None:
    """Grouped bars with a 2px-like white gap and a value label on every bar."""
    n = len(series)
    w = width / n
    x = np.arange(len(groups))
    for i, (name, color, vals) in enumerate(series):
        pos = x - width / 2 + w * (i + 0.5)
        ax.bar(pos, vals, w, color=color, label=name, edgecolor="white", linewidth=0.8)
        for p, v in zip(pos, vals, strict=True):
            ax.text(
                p,
                v + 0.01,
                label_fmt(v),
                ha="center",
                va="bottom",
                fontsize=5.6,
                color=TEXT,
                rotation=90 if n > 3 else 0,
            )
    ax.set_xticks(x)
    ax.set_xticklabels(groups)


def _cell_values(t: Table, key: str) -> list[float]:
    return [float(r[key].raw) for r in t.rows]  # type: ignore[arg-type]


def draw_figures(tables: dict[int, Table], out_dir: Path, facts: Facts) -> list[Path]:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    _style(plt)
    out_dir.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []
    meta = {"Software": None}

    def save(fig, fg: Figure) -> None:  # type: ignore[no-untyped-def]
        path = out_dir / f"{fg.stem}.png"
        fig.savefig(path, dpi=DPI, facecolor="white", metadata=meta)
        plt.close(fig)
        paths.append(path)
        for tn in fg.tables:
            for row in tables[tn].rows:
                for cell in row.values():
                    if cell.fact:
                        facts.use(cell.fact, f"Şekil {fg.number}")

    f2 = lambda v: tr_dec(v, 2)  # noqa: E731
    f3 = lambda v: tr_dec(v, 3)  # noqa: E731

    # 1. Final test, five methods
    fg, t = FIGURES[0], tables[3]
    methods = (*METHODS_P6, "hybrid")
    fig, ax = plt.subplots(figsize=(6.4, 3.2))
    series = [
        (METHOD_SHORT[m], COLORS[m], [float(t.rows[i][metric].raw) for metric in METRICS])
        for i, m in enumerate(methods)
    ]
    _bars(ax, list(METRICS), series, f3)
    ax.set_ylim(0, 1.0)
    ax.set_ylabel("Değer (0–1)")
    n_full = tr_int(int(facts.use("test.full.minilm.n", f"Şekil {fg.number}").value))
    ax.set_title(f"Test, tam havuz (n = {n_full}): yöntemlere göre ölçütler", loc="left")
    _tr_axis(ax)
    ax.legend(ncol=5, loc="upper center", bbox_to_anchor=(0.5, -0.1), frameon=False)
    fig.tight_layout()
    save(fig, fg)

    # 2. Pool size
    fg, t = FIGURES[1], tables[5]
    fig, ax = plt.subplots(figsize=(5.2, 4.2))
    sizes = [1000, 5000, 19647]
    for i, m in enumerate(METHODS_P6):
        vals = [float(t.rows[i][f"{p}_MRR@10"].raw) for p in POOLS]
        ax.plot(
            sizes,
            vals,
            color=COLORS[m],
            linewidth=2,
            marker="o",
            markersize=4.5,
            label=METHOD_SHORT[m],
        )
        for s, v in zip(sizes, vals, strict=True):
            ax.annotate(
                f3(v),
                (s, v),
                textcoords="offset points",
                xytext=(0, -12) if m == "minilm" else (0, 6),
                ha="center",
                fontsize=5.8,
                color=TEXT,
            )
    ax.set_xscale("log")
    ax.set_xticks(sizes)
    ax.set_xticklabels(["1.000", "5.000", "19.647"])
    ax.minorticks_off()
    ax.set_xlabel("Havuzdaki fonksiyon sayısı (log ölçek)")
    ax.set_ylabel("MRR@10")
    ax.set_ylim(0.2, 0.9)
    ax.set_title("Test: havuz büyüklüğüne göre MRR@10", loc="left")
    _tr_axis(ax)
    ax.legend(ncol=4, loc="upper center", bbox_to_anchor=(0.5, -0.18), frameon=False)
    fig.tight_layout()
    save(fig, fg)

    # 3. Length buckets
    fg, t = FIGURES[2], tables[6]
    fig, axes = plt.subplots(1, 2, figsize=(6.8, 3.0), sharey=True)
    for ax, feat, title in (
        (axes[0], "Sorgu (sözcük)", "Sorgu uzunluğu (sözcük)"),
        (axes[1], "Kod (satır)", "Kod uzunluğu (boş olmayan satır)"),
    ):
        rows = [r for r in t.rows if r["feature"].text == feat]
        labels = [r["range"].text for r in rows]
        series = [(METHOD_SHORT[m], COLORS[m], [float(r[m].raw) for r in rows]) for m in METHODS_P6]
        _bars(ax, labels, series, f2)
        ax.set_title(title, loc="left")
        ax.set_ylim(0, 0.8)
        _tr_axis(ax)
    axes[0].set_ylabel("MRR@10")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, ncol=4, loc="lower center", frameon=False)
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    save(fig, fg)

    # 4. Truncation
    fg, t = FIGURES[3], tables[7]
    fig, axes = plt.subplots(1, 2, figsize=(6.4, 3.0), sharey=True)
    for ax, model in ((axes[0], "minilm"), (axes[1], "unixcoder")):
        rows = [r for r in t.rows if r["tokenizer"].text == METHOD_SHORT[model]]
        labels = [f"kesilmedi\n(n = {rows[0]['n'].text})", f"kesildi\n(n = {rows[1]['n'].text})"]
        series = [
            (METHOD_SHORT[model], COLORS[model], [float(r["dense_r10"].raw) for r in rows]),
            ("BM25 (c) (kontrol)", COLORS["bm25_c"], [float(r["bm25_r10"].raw) for r in rows]),
        ]
        _bars(ax, labels, series, f3, width=0.6)
        ax.set_title(f"{METHOD_SHORT[model]} sözcükleyicisiyle 128 token", loc="left")
        ax.set_ylim(0, 1.0)
        _tr_axis(ax)
        ax.legend(loc="upper right", frameon=False)
    axes[0].set_ylabel("Recall@10")
    fig.tight_layout()
    save(fig, fg)

    # 5. Real queries
    fg, t = FIGURES[4], tables[9]
    fig, ax = plt.subplots(figsize=(5.2, 3.0))
    series = [
        (METHOD_SHORT[m], COLORS[m], [float(t.rows[i]["ndcg"].raw), float(t.rows[i]["r10"].raw)])
        for i, m in enumerate(METHODS_REAL)
    ]
    n_nd = tr_int(int(facts.use("real.n_queries_evaluated", f"Şekil {fg.number}").value))
    n_rc = tr_int(int(facts.use("real.n_queries_recall", f"Şekil {fg.number}").value))
    _bars(ax, [f"nDCG@10 (n = {n_nd})", f"Recall@10 (n = {n_rc})"], series, f3, width=0.7)
    ax.set_ylim(0, 1.0)
    ax.set_ylabel("Değer (0–1)")
    ax.set_title("99 gerçek sorgu (insan etiketli)", loc="left")
    _tr_axis(ax)
    ax.legend(ncol=4, loc="upper center", bbox_to_anchor=(0.5, -0.1), frameon=False)
    fig.tight_layout()
    save(fig, fg)

    # 6. Turkish
    fg, t = FIGURES[5], tables[11]
    fig, ax = plt.subplots(figsize=(5.6, 3.0))
    labels = [METHOD_SHORT[m] for m in METHODS_TR]
    series = [
        ("İngilizce sorgu (EN)", "#4d4d4d", _cell_values(t, "mrr_en")),
        ("Türkçe sorgu (TR)", "#6a4ce2", _cell_values(t, "mrr_tr")),
    ]
    _bars(ax, labels, series, f3, width=0.6)
    ax.set_ylim(0, 0.7)
    ax.set_ylabel("MRR@10")
    n_tr = tr_int(int(facts.use("tr.n_queries", f"Şekil {fg.number}").value))
    ax.set_title(f"Aynı {n_tr} sorgu, İngilizce ve Türkçe (n = {n_tr})", loc="left")
    _tr_axis(ax)
    ax.legend(loc="upper right", frameon=False)
    fig.tight_layout()
    save(fig, fg)

    # 7. Error categories
    fg, t = FIGURES[6], tables[13]
    fig, ax = plt.subplots(figsize=(6.8, 3.2))
    cats = [
        f"{r['code'].text}\n"
        + r["category"]
        .text.replace(" / ", "/\n")
        .replace(" (", "\n(")
        .replace("Docstring kodu", "Docstring\nkodu")
        .replace("Sözcük uyuşmazlığı", "Sözcük\nuyuşmazlığı")
        .replace("Eşdeğer fonksiyon döndü", "Eşdeğer\nfonksiyon")
        .replace("Yanıltıcı fonksiyon adı", "Yanıltıcı\nad")
        for r in t.rows
    ]
    gcol = {
        "bm25_fail_minilm_ok": COLORS["bm25_c"],
        "minilm_fail_bm25_ok": COLORS["minilm"],
        "both_fail": "#8c8c8c",
    }
    series = [(GROUP_TR[g], gcol[g], [float(r[g].raw) for r in t.rows]) for g in GROUPS]
    _bars(ax, cats, series, lambda v: str(int(v)), width=0.75)
    ax.set_ylim(0, 16)
    ax.set_ylabel("Örnek sayısı (grup başına 20)")
    n_ea = tr_int(int(facts.use("ea.agree.overall.n", f"Şekil {fg.number}").value))
    ax.set_title(f"Hata kategorileri, başarısızlık grubuna göre (n = {n_ea})", loc="left")
    ax.yaxis.grid(True, color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)
    ax.tick_params(axis="x", labelsize=6.3)
    ax.legend(ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.24), frameon=False)
    fig.tight_layout()
    save(fig, fg)
    return paths


# --------------------------------------------------------------------------------------------
# Consistency checks (stored results only)
# --------------------------------------------------------------------------------------------


@dataclass
class Check:
    group: str
    name: str
    expected: str
    found: str
    ok: bool
    note: str = ""


def _close(a: float, b: float, tol: float = 1e-9) -> bool:
    return math.isclose(float(a), float(b), rel_tol=0.0, abs_tol=tol)


def run_consistency_checks(res: Results) -> list[Check]:
    out: list[Check] = []

    def add(
        group: str, name: str, expected: object, found: object, ok: bool, note: str = ""
    ) -> None:
        out.append(Check(group, name, str(expected), str(found), ok, note))

    # Phase 6: table CSV vs summary vs per-run JSON vs recomputed from ranks
    summary = {(r["method"], r["pool"]): r for r in res.get("p6_summary", "table")}  # type: ignore[union-attr]
    ranks: dict[tuple[str, str], dict[str, int]] = {}
    for pool in POOLS:
        for m in METHODS_P6:
            run = res.json(f"p6_{pool}_{m}")
            pq = run["per_query"]
            r = np.asarray(pq["ranks"], dtype=float)
            ranks[(m, pool)] = dict(zip(pq["ids"], pq["ranks"], strict=True))
            recomputed = {
                "MRR@10": mrr_at_k(r, 10),
                "Recall@1": recall_at_k(r, 1),
                "Recall@5": recall_at_k(r, 5),
                "Recall@10": recall_at_k(r, 10),
            }
            row = res.csv_row("p6_table", method=m, pool=pool)
            for metric in METRICS:
                vals = (
                    float(row[metric]),
                    float(summary[(m, pool)][metric]),
                    float(run["metrics"][metric]),
                    recomputed[metric],
                )
                ok = all(_close(vals[0], v) for v in vals[1:])
                add(
                    "Phase 6 test",
                    f"{pool} {m} {metric}: table = summary = run = ranks",
                    f"{vals[0]:.6f}",
                    " / ".join(f"{v:.6f}" for v in vals[1:]),
                    ok,
                )
            add(
                "Phase 6 test",
                f"{pool} {m} n_queries",
                row["n_queries"],
                len(r),
                int(row["n_queries"]) == len(r) == run["n_queries"],
            )
    # Phase 6 paired comparisons: observed diff and McNemar b/c/p recomputed
    for a, b in (("minilm", "bm25_c"), ("unixcoder", "bm25_c"), ("unixcoder", "minilm")):
        ra, rb = ranks[(a, "full")], ranks[(b, "full")]
        ids = list(ra)
        xa = np.asarray([ra[i] for i in ids], float)
        xb = np.asarray([rb[i] for i in ids], float)
        diff = mrr_at_k(xa, 10) - mrr_at_k(xb, 10)
        mc = mcnemar_exact(xa <= 10, xb <= 10)
        row = res.csv_row("p6_comparisons", a=a, b=b)
        add(
            "Phase 6 test",
            f"{a} − {b} ΔMRR@10 recomputed",
            row["dMRR@10 (A-B)"],
            f"{diff:.6f}",
            _close(float(row["dMRR@10 (A-B)"]), diff),
        )
        ok = (
            int(row["mcnemar_b (A hit, B miss)"]) == mc.b
            and int(row["mcnemar_c (A miss, B hit)"]) == mc.c
            and math.isclose(float(row["mcnemar_p"]), mc.p_value, rel_tol=1e-6)
        )
        add(
            "Phase 6 test",
            f"{a} − {b} McNemar b, c, p recomputed",
            f"{row['mcnemar_b (A hit, B miss)']}, {row['mcnemar_c (A miss, B hit)']}, "
            f"{float(row['mcnemar_p']):.3e}",
            f"{mc.b}, {mc.c}, {mc.p_value:.3e}",
            ok,
        )
    # Buckets and truncation: query counts add up
    n_full = res.get("p6_summary", "pool_sizes", "full")
    for feat in ("query_words", "code_lines"):
        ns = {
            r["bucket"]: int(r["n_queries"]) for r in res.csv("p6_buckets") if r["feature"] == feat
        }
        add(
            "Phase 6 test",
            f"buckets {feat}: sum of n = full pool",
            n_full,
            sum(ns.values()),
            sum(ns.values()) == n_full,
        )
    for model in ("minilm", "unixcoder"):
        rows = {
            r["truncated"]: r
            for r in res.csv("p6_truncation")
            if r["truncation_by"] == model and r["method"] == model
        }
        tot = sum(int(r["n_queries"]) for r in rows.values())
        add(
            "Phase 6 test",
            f"truncation {model}: n truncated + n not = full pool",
            n_full,
            tot,
            tot == n_full,
        )
        share = int(rows["True"]["n_queries"]) / n_full  # type: ignore[operator]
        add(
            "Phase 6 test",
            f"truncation {model}: share = n / full pool",
            f"{float(rows['True']['share_of_pool']):.6f}",
            f"{share:.6f}",
            _close(float(rows["True"]["share_of_pool"]), share),
        )
    # Phase 7 hybrid
    hyb = res.json("p7_hybrid")
    hr = dict(zip(hyb["per_query"]["ids"], hyb["per_query"]["ranks"], strict=True))
    xh = np.asarray(list(hr.values()), float)
    rec = {
        "MRR@10": mrr_at_k(xh, 10),
        "Recall@1": recall_at_k(xh, 1),
        "Recall@5": recall_at_k(xh, 5),
        "Recall@10": recall_at_k(xh, 10),
    }
    for metric in METRICS:
        vals = (
            hyb["metrics"][metric],
            res.get("p7_summary", "metrics", "hybrid", metric),
            rec[metric],
        )
        add(
            "Phase 7 hybrid",
            f"hybrid {metric}: run = summary = ranks",
            f"{vals[0]:.6f}",
            " / ".join(f"{v:.6f}" for v in vals[1:]),
            all(_close(vals[0], v) for v in vals[1:]),
        )
        for m in ("bm25_c", "minilm"):
            s = res.get("p7_summary", "metrics", m, metric)
            p6 = res.get(f"p6_full_{m}", "metrics", metric)
            add(
                "Phase 7 hybrid",
                f"{m} {metric} in hybrid summary = Phase 6 run",
                f"{p6:.6f}",
                f"{s:.6f}",
                _close(s, p6),
            )  # type: ignore[arg-type]
    for i, b in enumerate(("bm25_c", "minilm")):
        rb = ranks[(b, "full")]
        ids = list(hr)
        xa = np.asarray([hr[k] for k in ids], float)
        xb = np.asarray([rb[k] for k in ids], float)
        c = res.get("p7_summary", "comparisons", i)
        diff = mrr_at_k(xa, 10) - mrr_at_k(xb, 10)
        mc = mcnemar_exact(xa <= 10, xb <= 10)
        exp_diff = c["mrr10_diff_bootstrap"]["observed_diff"]  # type: ignore[index]
        add(
            "Phase 7 hybrid",
            f"hybrid − {b} ΔMRR@10 recomputed (vs Phase 6 ranks)",
            f"{exp_diff:.6f}",
            f"{diff:.6f}",
            _close(exp_diff, diff),
        )
        exp = c["recall10_mcnemar"]  # type: ignore[index]
        add(
            "Phase 7 hybrid",
            f"hybrid − {b} McNemar b, c recomputed (vs Phase 6 ranks)",
            f"{exp['b']}, {exp['c']}",
            f"{mc.b}, {mc.c}",
            exp["b"] == mc.b and exp["c"] == mc.c,
            "the hybrid run recomputed its inputs; differences would come from MPS vs CPU",
        )
    # Real queries: means of per-query values, comparison diffs
    real = res.json("real")
    for m in METHODS_REAL:
        pq = real["per_query"][m]
        nd = float(np.mean([q["nDCG@10"] for q in pq]))
        rc = [q["Recall@10"] for q in pq if q["Recall@10"] is not None]
        add(
            "Phase 7 real queries",
            f"{m} nDCG@10 = mean of {len(pq)} per-query values",
            f"{real['metrics'][m]['nDCG@10']:.6f}",
            f"{nd:.6f}",
            _close(real["metrics"][m]["nDCG@10"], nd) and len(pq) == real["n_queries_evaluated"],
        )
        add(
            "Phase 7 real queries",
            f"{m} Recall@10 = mean of {len(rc)} per-query values",
            f"{real['metrics'][m]['Recall@10']:.6f}",
            f"{float(np.mean(rc)):.6f}",
            _close(real["metrics"][m]["Recall@10"], float(np.mean(rc)))
            and len(rc) == real["n_queries_recall"],
        )
    cmp_key = "comparisons (A - B, paired bootstrap 1,000 resamples, seed 42)"
    for c in real[cmp_key]:
        for metric in ("nDCG@10", "Recall@10"):
            d = real["metrics"][c["a"]][metric] - real["metrics"][c["b"]][metric]
            add(
                "Phase 7 real queries",
                f"{c['a']} − {c['b']} Δ{metric} = difference of means",
                f"{c[metric]['diff']:.6f}",
                f"{d:.6f}",
                _close(c[metric]["diff"], d),
            )
    # Turkish: run files = summary = table = per-query CSV; EN ranks = Phase 6
    trpq = res.csv("tr_per_query")
    for m in METHODS_TR:
        for lang in ("en", "tr"):
            run = res.json(f"tr_{m}_{lang}")
            r = np.asarray([float(x[f"rank_{m}_{lang}"]) for x in trpq])
            rec = {
                "MRR@10": mrr_at_k(r, 10),
                "Recall@1": recall_at_k(r, 1),
                "Recall@10": recall_at_k(r, 10),
            }
            label = res.get("tr_summary", "methods", m, "label")
            trow = res.csv_row("tr_table", method=str(label), language=lang.upper())
            for metric in ("MRR@10", "Recall@1", "Recall@10"):
                s = res.get("tr_summary", "metrics", f"{m}_{lang}", metric)
                vals = (run["metrics"][metric], s, rec[metric])
                ok = all(_close(vals[0], v) for v in vals[1:]) and _close(
                    float(trow[metric]), vals[0], 5e-5
                )
                add(
                    "Phase 8b Turkish",
                    f"{m} {lang.upper()} {metric}: run = summary = "
                    "per-query CSV ranks = table (4 dp)",
                    f"{vals[0]:.6f}",
                    " / ".join(f"{float(v):.6f}" for v in vals[1:]) + f" / {trow[metric]}",
                    ok,
                )
    for m in ("bm25_c", "minilm", "unixcoder"):
        p6 = ranks[(m, "full")]
        same = sum(int(float(x[f"rank_{m}_en"])) == p6[x["id"]] for x in trpq)
        add(
            "Phase 8b Turkish",
            f"{m} EN ranks = Phase 6 ranks (100 ids)",
            len(trpq),
            same,
            same == len(trpq),
        )
    hits = [x for x in trpq if int(x["rank_bm25_c_tr"]) <= 10]
    shared = sum(int(x["bm25_terms_tr_shared_with_en"]) > 0 for x in hits)
    add(
        "Phase 8b Turkish",
        "BM25 c TR top-10 hits sharing a term with the EN query",
        "26 of 27 (log, README)",
        f"{shared} of {len(hits)}",
        (shared, len(hits)) == (26, 27),
    )
    zero = sum(int(x["bm25_terms_tr"]) == 0 for x in trpq)
    add(
        "Phase 8b Turkish",
        "TR queries with no in-vocabulary BM25 term",
        res.get("tr_summary", "bm25_query_terms", "tr_queries_with_0_terms"),
        zero,
        zero == res.get("tr_summary", "bm25_query_terms", "tr_queries_with_0_terms"),
    )
    # Phase 12: run files = summary = per-query CSV ranks; comparisons, McNemar, gap recomputed
    tpq = res.csv("tts_per_query")
    tts_ranks = {}
    for m, c in TTS_RUNS:
        run = res.json(f"tts_{m}_{c}")
        r = np.asarray([float(x[f"rank_{m}_{c}"]) for x in tpq])
        tts_ranks[f"{m}_{c}"] = r
        same_ids = run["per_query"]["ids"] == [x["id"] for x in tpq]
        same_ranks = [float(v) for v in run["per_query"]["ranks"]] == r.tolist()
        rec = {"MRR@10": mrr_at_k(r, 10), **{f"Recall@{k}": recall_at_k(r, k) for k in (1, 5, 10)}}
        for metric in METRICS:
            vals = (run["metrics"][metric], res.get("tts_summary", "metrics", f"{m}_{c}", metric),
                    rec[metric])  # fmt: skip
            add("Phase 12 translate-then-search",
                f"{m} {c} {metric}: run = summary = per-query CSV ranks",
                f"{vals[0]:.6f}", " / ".join(f"{float(v):.6f}" for v in vals[1:]),
                same_ids and same_ranks and all(_close(vals[0], v) for v in vals[1:]))  # fmt: skip
    for c in res.get("tts_summary", "comparisons", "results"):  # type: ignore[union-attr]
        a, b = tts_ranks[c["a"]], tts_ranks[c["b"]]
        d = float(np.mean(np.where(a <= 10, 1 / a, 0) - np.where(b <= 10, 1 / b, 0)))
        mc = mcnemar_exact(a <= 10, b <= 10)
        stored = c["mcnemar_hit@10"]
        add("Phase 12 translate-then-search",
            f"{c['a']} − {c['b']}: ΔMRR@10 and McNemar recomputed from ranks",
            f"{c['MRR@10']['diff']:.6f}; {stored['a_only']}, {stored['b_only']}, "
            f"{stored['p_value']:.3e}",
            f"{d:.6f}; {mc.b}, {mc.c}, {mc.p_value:.3e}",
            _close(c["MRR@10"]["diff"], d) and (mc.b, mc.c) == (stored["a_only"], stored["b_only"])
            and math.isclose(mc.p_value, stored["p_value"], rel_tol=1e-9))  # fmt: skip
    for m in TTS_METHODS:
        for metric in ("MRR@10", "Recall@10"):
            e, t_, x = (res.get("tts_summary", "metrics", f"{m}_{c}", metric)
                        for c in TTS_CONDITIONS)  # fmt: skip
            g = (x - t_) / (e - t_)  # type: ignore[operator]
            s = res.get("tts_summary", "gap_closed", "results", m, metric)
            add("Phase 12 translate-then-search", f"{m} gap closed {metric} recomputed",
                f"{s:.6f}", f"{g:.6f}", _close(s, g))  # type: ignore[arg-type]  # fmt: skip
    for k, a in res.get("tts_summary", "agreement_with_stored_ranks").items():  # type: ignore[union-attr]
        add("Phase 12 translate-then-search", f"{k} ranks = stored earlier-phase ranks",
            a["n_queries"], a["n_identical"], a["n_identical"] == a["n_queries"])  # fmt: skip
    # Error analysis
    final = res.csv("ea_final")
    add("Phase 9b errors", "final label rows", 60, len(final), len(final) == 60)
    for g in (*GROUPS, "all"):
        rows = final if g == "all" else [x for x in final if x["group"] == g]
        for code in CATEGORY_CODES:
            n = sum(int(x["final_label"]) == code for x in rows)
            exp = int(res.csv_row("ea_distribution", group=g, category=str(code))["count"])
            add(
                "Phase 9b errors",
                f"{g} category {code}: distribution CSV = recount of final labels",
                exp,
                n,
                exp == n,
            )
    agree = sum(x["verdict"] == "agree" for x in final)
    consistent = all(
        (x["verdict"] == "agree") == (x["claude_label"] == x["final_label"]) for x in final
    )
    add(
        "Phase 9b errors",
        "agree count = recount of verdicts",
        res.get("ea_verification", "agreement", "overall", "agree"),
        agree,
        agree == res.get("ea_verification", "agreement", "overall", "agree") and consistent,
        "verdict 'agree' ⇔ final_label = claude_label in every row"
        if consistent
        else "verdict and labels disagree in some row",
    )
    for v in ("yagmur", "toprak"):
        n = sum(x["verdict"] == "agree" for x in final if x["verifier"] == v)
        exp = res.get("ea_verification", "agreement", "per_verifier", v, "agree")
        add("Phase 9b errors", f"agree count {v} = recount", exp, n, exp == n)
    for g in GROUPS:
        n = sum(x["verdict"] == "agree" for x in final if x["group"] == g)
        exp = res.get("ea_verification", "agreement", "per_group", g, "agree")
        add("Phase 9b errors", f"agree count {g} = recount", exp, n, exp == n)
    kappa = cohens_kappa(
        [int(x["claude_label"]) for x in final], [int(x["final_label"]) for x in final]
    )
    exp_k = res.get("ea_verification", "agreement", "cohens_kappa_claude_vs_final")
    add(
        "Phase 9b errors",
        "Cohen's kappa recomputed from final labels",
        f"{exp_k:.6f}",
        f"{kappa:.6f}",
        _close(exp_k, kappa),
    )  # type: ignore[arg-type]
    add(
        "Phase 9b errors",
        "9b summary agreement = verification log agreement",
        "equal",
        "equal"
        if res.get("ea_9b", "agreement") == res.get("ea_verification", "agreement")
        else "different",
        res.get("ea_9b", "agreement") == res.get("ea_verification", "agreement"),
    )
    rb, rm = ranks[("bm25_c", "full")], ranks[("minilm", "full")]
    elig = {
        "bm25_fail_minilm_ok": sum(rb[i] > 10 and rm[i] <= 10 for i in rb),
        "minilm_fail_bm25_ok": sum(rm[i] > 10 and rb[i] <= 10 for i in rb),
        "both_fail": sum(rb[i] > 10 and rm[i] > 10 for i in rb),
    }
    for g in GROUPS:
        exp = res.get("ea_export", "eligible_per_group", g)
        add(
            "Phase 9b errors",
            f"eligible {g} = recount from Phase 6 ranks",
            exp,
            elig[g],
            exp == elig[g],
        )
    # Data preparation: filter arithmetic and final sizes
    for split in ("valid", "test"):
        steps = res.get("prep", "splits", split, "filters")
        ok = all(
            steps[i]["remaining"] == steps[i - 1]["remaining"] - steps[i]["removed"]  # type: ignore[index]
            for i in range(1, len(steps))
        )  # type: ignore[arg-type]
        add("Phase 3 data", f"{split}: remaining = previous remaining − removed", "true", ok, ok)
        final_n = steps[-1]["remaining"]  # type: ignore[index]
        pool_full = res.get("prep", "splits", split, "pool_sizes", "full")
        add(
            "Phase 3 data",
            f"{split}: final size = full pool size",
            pool_full,
            final_n,
            final_n == pool_full,
        )
    add(
        "Phase 3 data",
        "test final size = Phase 6 full pool",
        res.get("prep", "splits", "test", "pool_sizes", "full"),
        n_full,
        res.get("prep", "splits", "test", "pool_sizes", "full") == n_full,
    )
    add(
        "Phase 3 data",
        "valid final size = Phase 4–5 n_queries",
        res.get("prep", "splits", "valid", "pool_sizes", "full"),
        res.get("p4_c_sel", "n_queries"),
        res.get("prep", "splits", "valid", "pool_sizes", "full")
        == res.get("p4_c_sel", "n_queries")
        == res.get("p5_minilm_128", "n_queries"),
    )
    return out


# --------------------------------------------------------------------------------------------
# Claims: numbers quoted in prose documents
# --------------------------------------------------------------------------------------------


def _format_claim(cl: Claim, value: float) -> str:
    if cl.fmt == "pct_en":
        return f"{100 * value:.1f}"
    if cl.fmt in ("en_int", "tr_int"):
        return FORMATTERS[cl.fmt](int(round(value)))
    return FORMATTERS[cl.fmt](value, *cl.args)


def check_claims(facts: Facts, claims: Sequence[Claim], root: Path = ROOT) -> list[Check]:
    out: list[Check] = []
    texts: dict[str, str] = {}
    for cl in claims:
        if cl.doc not in texts:
            p = root / cl.doc
            texts[cl.doc] = p.read_text(encoding="utf-8") if p.exists() else ""
        present = cl.quote in texts[cl.doc] and cl.number in cl.quote
        fact = facts.use(cl.fact, cl.doc)
        shown = _format_claim(cl, fact.value)
        number = cl.number.rstrip("%")
        ok = present and shown == number
        note = cl.note
        if not present:
            note = ("quote not found in the document; " + note).strip("; ")
        out.append(Check(cl.doc, cl.quote.replace("\n", " "), shown, cl.number, ok, note))
    return out


# --------------------------------------------------------------------------------------------
# Writing
# --------------------------------------------------------------------------------------------


def _md_escape(s: str) -> str:
    return s.replace("|", "\\|")


def numbers_check_markdown(
    facts: Facts, tables: Sequence[Table], consistency: Sequence[Check], claims: Sequence[Check]
) -> str:
    n_bad = sum(not c.ok for c in (*consistency, *claims))
    lines = [
        "# Numbers check (report pack)",
        "",
        "Generated by `python -m src.report_pack` from the committed results files only; no "
        "retrieval model was loaded and no split was searched. Values recomputed from stored "
        "per-query ranks or labels only check those files.",
        "",
        f"**Summary:** {len(facts.used_by)} numbers used in the pack, "
        f"{len(consistency)} consistency checks and {len(claims)} prose-claim checks; "
        f"**{n_bad} mismatch(es)** (marked ❌ below).",
        "",
        "Contents: 1. Where every pack number comes from · 2. Consistency checks · 3. Numbers "
        "quoted in prose documents · 4. Notes on flagged or borderline values · 5. Numbers "
        "from the log only.",
        "",
        "## 1. Where every pack number comes from",
        "",
        "Each fact is a raw value read from one results file and field. The tables and figures "
        "show it rounded (Turkish format in the pack: comma decimals, dot thousands). Figures "
        "are drawn only from table cells.",
        "",
        "| Fact | Raw value | Results file | Field | Used in |",
        "|---|---|---|---|---|",
    ]
    for fact in facts.all():
        if fact.name not in facts.used_by:
            continue
        v = fact.value
        raw = str(int(v)) if float(v).is_integer() else repr(v)
        lines.append(
            f"| `{fact.name}` | {raw} | `results/{fact.file}` | "
            f"{_md_escape(fact.field)} | {', '.join(facts.used_by[fact.name])} |"
        )
    lines += ["", "## 2. Consistency checks", ""]
    group = None
    for c in consistency:
        if c.group != group:
            group = c.group
            lines += [
                "",
                f"### {group}",
                "",
                "| | Check | Expected | Found | Note |",
                "|---|---|---|---|---|",
            ]
        lines.append(
            f"| {'✅' if c.ok else '❌'} | {_md_escape(c.name)} | "
            f"{_md_escape(c.expected)} | {_md_escape(c.found)} | {_md_escape(c.note)} |"
        )
    lines += [
        "",
        "## 3. Numbers quoted in prose documents",
        "",
        "Each row: the quoted passage must occur in the document, and the number printed "
        "there must equal the source value at the printed precision.",
        "",
    ]
    doc = None
    for c in claims:
        if c.group != doc:
            doc = c.group
            lines += [
                "",
                f"### {doc}",
                "",
                "| | Quoted passage | Printed | From results | Note |",
                "|---|---|---|---|---|",
            ]
        lines.append(
            f"| {'✅' if c.ok else '❌'} | {_md_escape(c.name)} | {_md_escape(c.found)} | "
            f"{_md_escape(c.expected)} | {_md_escape(c.note)} |"
        )
    lines += ["", "## 4. Notes on flagged or borderline values", ""]
    lines += NOTES
    lines += [
        "",
        "## 5. Numbers in the pack documents that come from the log, not a results file",
        "",
        "These describe failed attempts or configuration; no results file records them.",
        "",
        "| Document | Number | Source |",
        "|---|---|---|",
    ]
    lines += [f"| {d} | {_md_escape(n)} | {_md_escape(src)} |" for d, n, src in LOG_ONLY]
    return "\n".join(lines) + "\n"


def write_pack(
    out_dir: Path = PACK_DIR, results_dir: Path = RESULTS_DIR, root: Path = ROOT
) -> dict[str, object]:
    res = Results(results_dir)
    facts = build_facts(res)
    tables = build_tables(facts)
    tdir, fdir = out_dir / "tables", out_dir / "figures"
    tdir.mkdir(parents=True, exist_ok=True)
    for t in tables:
        with open(tdir / f"{t.stem}.csv", "w", encoding="utf-8", newline="") as fh:
            csv.writer(fh, lineterminator="\n").writerows(table_csv_rows(t))
        (tdir / f"{t.stem}.md").write_text(table_markdown(t), encoding="utf-8")
    figs = draw_figures({t.number: t for t in tables}, fdir, facts)
    (out_dir / "README.md").write_text(index_markdown(tables), encoding="utf-8")
    consistency = run_consistency_checks(res)
    claims = check_claims(facts, CLAIMS, root)
    (out_dir / "numbers_check.md").write_text(
        numbers_check_markdown(facts, tables, consistency, claims), encoding="utf-8"
    )
    return {
        "tables": len(tables),
        "figures": len(figs),
        "consistency_failed": sum(not c.ok for c in consistency),
        "claims_failed": sum(not c.ok for c in claims),
        "consistency": len(consistency),
        "claims": len(claims),
    }


def index_markdown(tables: Sequence[Table]) -> str:
    lines = [
        "# Rapor paketi (Faz 11; Faz 12 tabloları 17–18)",
        "",
        f"Rapor başlığı: **{REPORT_TITLE}**",
        "",
        "Bu klasör, TÜBİTAK 2209-A formatındaki Türkçe raporun hammaddesidir. Faz 11'de yeni "
        "deney yapılmadı; Tablo 17–18 Faz 12 (çeviri-sonra-arama) deneyinden gelir. Tüm "
        "sayılar `results/` altındaki kayıtlı sonuç dosyalarından okundu.",
        "",
        "## Dosyalar",
        "",
        "- `report_outline_tr.md`: rapor bölüm planı (madde işaretleri; metin sonra yazılacak).",
        "- `planned_vs_actual.md`: planlanan ve gerçekleşen işler (26 Ekim 2026 planına göre).",
        "- `references.md`: kaynakça (tek biçim).",
        "- `ai_disclosure_tr.md`: üretken yapay zekâ kullanım beyanı.",
        "- `numbers_check.md`: paketteki her sayının kaynağı ve tutarlılık denetimleri "
        "(İngilizce, otomatik üretilir).",
        "- `tables/`: tablolar (CSV: ham değerler, nokta ondalık; MD: Türkçe biçim ve taslak "
        "başlık).",
        "- `figures/`: şekiller (300 dpi PNG, Türkçe etiketler).",
        "",
        "Bu dosya, `tables/`, `figures/` ve `numbers_check.md`, `python -m src.report_pack` ile "
        "yeniden üretilir. Diğer dört dosya elle yazılmıştır ve betik onlara dokunmaz.",
        "",
        "Sayı biçimi: Markdown tablolarda ve şekillerde Türkçe biçim kullanıldı (0,5277; "
        "19.647; %53,3). CSV dosyaları ham değerleri (nokta ondalık) içerir.",
        "",
        "## Tablolar (taslak başlıklar)",
        "",
    ]
    for t in tables:
        lines.append(f"- **Tablo {t.number}** (`tables/{t.stem}.md`, `.csv`): {t.caption}")
    lines += ["", "## Şekiller (taslak başlıklar)", ""]
    for fg in FIGURES:
        lines.append(
            f"- **Şekil {fg.number}** (`figures/{fg.stem}.png`; veri: Tablo "
            f"{', '.join(map(str, fg.tables))}): {fg.caption}"
        )
    lines += [
        "",
        "Not: Faz 6 ve Faz 9b'nin özgün (İngilizce etiketli) şekilleri `results/` altında "
        "duruyor (`20261117_160327_final_test_fig_*.png`, "
        "`20261210_141203_error_analysis_fig_categories_by_group.png`). Bu paketteki şekiller "
        "aynı değerlerden Türkçe etiketlerle yeniden çizildi; hibrit yöntem, gerçek sorgular "
        "ve Türkçe sorgular için şekiller yenidir.",
        "",
    ]
    return "\n".join(lines)


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="run the checks only; write nothing")
    args = ap.parse_args(argv)
    if args.check:
        res = Results()
        facts = build_facts(res)
        build_tables(facts)
        cons = run_consistency_checks(res)
        claims = check_claims(facts, CLAIMS)
        bad = [c for c in (*cons, *claims) if not c.ok]
        print(
            f"consistency {len(cons) - sum(not c.ok for c in cons)}/{len(cons)} ok, "
            f"claims {len(claims) - sum(not c.ok for c in claims)}/{len(claims)} ok"
        )
        for c in bad:
            print(f"MISMATCH [{c.group}] {c.name}: expected {c.expected}, found {c.found}")
        return 0
    summary = write_pack()
    print(f"report pack: {summary}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
