"""Tests for src/report_pack.py (Phase 11 report pack; reads the committed results files)."""

from __future__ import annotations

import csv
from pathlib import Path

import pytest

from src import report_pack as rp
from src.report_pack_claims import CLAIMS, Claim

HAVE_RESULTS = all((rp.RESULTS_DIR / f).exists() for f in rp.SOURCES.values())
needs_results = pytest.mark.skipif(not HAVE_RESULTS, reason="committed results files missing")


# --------------------------------------------------------------------------------------------
# Formatting
# --------------------------------------------------------------------------------------------


def test_turkish_number_formats() -> None:
    assert rp.tr_dec(0.52766, 4) == "0,5277"
    assert rp.tr_dec(-0.1750873, 3) == "−0,175"
    assert rp.tr_dec(-0.00001, 3) == "0,000"  # no negative zero
    assert rp.tr_signed(0.0873, 4) == "+0,0873"
    assert rp.tr_signed(-0.383, 3) == "−0,383"
    assert rp.tr_int(19647) == "19.647"
    assert rp.tr_int(1000) == "1.000"
    assert rp.tr_int(60) == "60"
    assert rp.tr_pct(0.5334295) == "%53,3"
    assert rp.tr_pct(0.0125503, 2) == "%1,26"


def test_p_value_format() -> None:
    assert rp.tr_p(0.009233) == "0,0092"
    assert rp.tr_p(2.045e-154) == "2,0e−154"
    assert rp.tr_p(6.158e-78) == "6,2e−78"
    assert rp.tr_p(0.0).startswith("< 1e")


def test_english_formats_match_docs() -> None:
    assert rp.en_dec(0.5276555, 4) == "0.5277"
    assert rp.en_signed(-0.3607, 3) == "−0.361"
    assert rp.en_int(19791) == "19,791"


# --------------------------------------------------------------------------------------------
# Tables and claims (no results needed)
# --------------------------------------------------------------------------------------------


def test_csv_splits_confidence_interval_cells() -> None:
    t = rp.Table(99, "x", "cap", [("pair", "P"), ("ci", "GA")])
    t.rows.append({"pair": rp.Cell("a", None, "a"), "ci": rp.Cell("[..]", None, (0.1, 0.2))})
    rows = rp.table_csv_rows(t)
    assert rows[0] == ["pair", "ci_low", "ci_high"]
    assert rows[1] == ["a", "0.1", "0.2"]


def test_claim_check_flags_wrong_number_and_missing_quote(tmp_path: Path) -> None:
    (tmp_path / "doc.md").write_text("MRR@10 0,5277 here", encoding="utf-8")
    facts = rp.Facts(rp.Results(tmp_path))
    rp.SOURCES["_tmp"] = "x.json"
    try:
        facts.add("v", 0.52766, "_tmp", "metrics.MRR@10")
        claims = [
            Claim("doc.md", "MRR@10 0,5277 here", "0,5277", "v", "tr_dec", (4,)),
            Claim("doc.md", "MRR@10 0,5277 here", "0,5277", "v", "tr_dec", (3,)),
            Claim("doc.md", "not in the doc 0,5277", "0,5277", "v", "tr_dec", (4,)),
        ]
        out = rp.check_claims(facts, claims, root=tmp_path)
    finally:
        del rp.SOURCES["_tmp"]
    assert [c.ok for c in out] == [True, False, False]
    assert "quote not found" in out[2].note


def test_every_claim_number_occurs_in_its_quote() -> None:
    for cl in CLAIMS:
        assert cl.number in cl.quote, cl


# --------------------------------------------------------------------------------------------
# Real results (committed files)
# --------------------------------------------------------------------------------------------


@needs_results
def test_consistency_checks_all_pass() -> None:
    checks = rp.run_consistency_checks(rp.Results())
    assert len(checks) > 100
    bad = [c for c in checks if not c.ok]
    assert not bad, bad


@needs_results
def test_claims_in_documents_all_pass() -> None:
    facts = rp.build_facts(rp.Results())
    bad = [c for c in rp.check_claims(facts, CLAIMS) if not c.ok]
    assert not bad, bad


@needs_results
def test_tables_use_only_registered_facts() -> None:
    facts = rp.build_facts(rp.Results())
    tables = rp.build_tables(facts)
    assert [t.number for t in tables] == list(range(1, len(tables) + 1))
    for t in tables:
        assert t.sources, t.stem
        for row in t.rows:
            assert set(row) == {k for k, _ in t.columns}
            for cell in row.values():
                if cell.fact:
                    assert cell.fact in facts.used_by


@needs_results
def test_final_table_values() -> None:
    facts = rp.build_facts(rp.Results())
    t3 = {t.number: t for t in rp.build_tables(facts)}[3]
    mrr = [r["MRR@10"].text for r in t3.rows]
    assert mrr == ["0,2462", "0,4404", "0,5277", "0,5339", "0,5462"]


@needs_results
def test_write_pack_to_temp_dir(tmp_path: Path) -> None:
    summary = rp.write_pack(out_dir=tmp_path)
    assert summary["consistency_failed"] == 0
    tables = sorted((tmp_path / "tables").glob("*.csv"))
    figures = sorted((tmp_path / "figures").glob("*.png"))
    assert len(tables) == summary["tables"] == 18
    assert len(figures) == summary["figures"] == len(rp.FIGURES)
    for png in figures:
        assert png.stat().st_size < 5 * 1024 * 1024
        from PIL import Image

        with Image.open(png) as im:
            dpi = im.info.get("dpi")
        assert dpi is not None and round(dpi[0]) == rp.DPI
    with open(tables[0], encoding="utf-8", newline="") as fh:
        rows = list(csv.reader(fh))
    assert len(rows) > 1
    nc = (tmp_path / "numbers_check.md").read_text(encoding="utf-8")
    assert "**0 mismatch(es)**" in nc
    assert (tmp_path / "README.md").exists()
    # deterministic tables
    before = {p.name: p.read_bytes() for p in (tmp_path / "tables").iterdir()}
    rp.write_pack(out_dir=tmp_path)
    after = {p.name: p.read_bytes() for p in (tmp_path / "tables").iterdir()}
    assert before == after
