"""Tests for the Phase 13 report tooling: report/check_numbers.py and report/build_report.py."""

from __future__ import annotations

import json
import re
import subprocess
import zipfile
from pathlib import Path

import pytest

from report.build_report import TEMPLATE, build_docx, figure_extent, png_size, table_xml
from report.check_numbers import (
    REPO,
    Context,
    GitHistory,
    RegistryError,
    bare_numbers,
    check_citations,
    check_crossrefs,
    check_registry,
    cited_keys,
    count_words,
    csv_count,
    find_placeholders,
    format_value,
    listed_keys,
    load_references,
    load_registry,
    ozet_text,
    ozet_word_count,
    raw_value,
    refresh_git,
    refs_in,
    render_citations,
    render_refs,
    strip_comments,
    unknown_refs,
    walk,
)
from report.make_template import TEXT_WIDTH_TWIPS, build_template

MINUS = "−"


# ------------------------------------------------------------------------------- formatting


@pytest.mark.parametrize(
    ("raw", "rule", "expected"),
    [
        (0.52766, "dec4", "0,5277"),
        (-0.17508, "dec3", MINUS + "0,175"),
        (-0.00001, "dec3", "0,000"),
        (0.0063, "sdec4", "+0,0063"),
        (-0.0053, "sdec4", MINUS + "0,0053"),
        (19647, "int", "19.647"),
        (19647.0, "int", "19.647"),
        (0.5334, "pct1", "%53,3"),
        (0.95, "pct0", "%95"),
        (0.009233, "p", "0,0092"),
        (2.045e-154, "p", "2,0e" + MINUS + "154"),
        (0.0, "p", "< 1e" + MINUS + "300"),
        ((0.0812, 0.0934), "ci4", "[+0,0812; +0,0934]"),
        ((-0.0111, 0.0006), "ci4", f"[{MINUS}0,0111; +0,0006]"),
        ("445ccdd2d72125ffa13b2d2f50c5cc8b231ffb26", "short7", "445ccdd"),
        ("2026-12-13T12:46:27+03:00", "date", "13.12.2026"),
        ("2026-10-30T16:56:45+03:00", "date_long", "30 Ekim 2026"),
        ("minilm", "str", "minilm"),
        (0.39, "psci2", "3,9e" + MINUS + "1"),
        (5.6e-9, "psci2", "5,6e" + MINUS + "9"),
        (2.045e-154, "psci2", "2,0e" + MINUS + "154"),
        (0.0, "psci2", "< 1e" + MINUS + "300"),
        (1.0, "psci2", "1,0e0"),
        ((0.0003, 0.0118), "ci3", "[+0,000; +0,012]"),
        ((0.0004, 0.0118), "ci3z", "[+0,0004; +0,012]"),
        ((-0.1302, 0.0), "ci3z", f"[{MINUS}0,130; +0,0000]"),
        ((-0.0111, 0.0006), "ci3z", f"[{MINUS}0,011; +0,001]"),
        ((0.0812, 0.0934), "ci3z", "[+0,081; +0,093]"),
    ],
)
def test_format_value(raw, rule, expected):
    assert format_value(raw, rule) == expected


def test_format_value_rejects_bad_input():
    with pytest.raises(RegistryError):
        format_value(1.5, "int")
    with pytest.raises(RegistryError):
        format_value(1, "dec")
    with pytest.raises(RegistryError):
        format_value(1.5, "psci2")


# ------------------------------------------------------------------------------- data access


def test_walk_selectors_and_indices():
    data = {"rows": [{"a": "x", "b": 2, "v": 1}, {"a": "x", "b": 3, "v": 2}]}
    assert walk(data, ["rows", {"a": "x", "b": 3}, "v"]) == 2
    assert walk(data, ["rows", 0, "v"]) == 1
    with pytest.raises(RegistryError):
        walk(data, ["rows", {"a": "x"}, "v"])  # two matches
    with pytest.raises(RegistryError):
        walk(data, ["rows", {"a": "y"}, "v"])  # no match
    with pytest.raises(RegistryError):
        walk(data, ["missing"])


def test_csv_count_columns_rows_and_numbers():
    rows = [
        {"_row": "1", "x": "a  b", "y": "a b", "r": "3"},
        {"_row": "2", "x": "c", "y": "d", "r": "12"},
        {"_row": "3", "x": "e", "y": "e", "r": "10"},
    ]
    assert csv_count(rows, [["x", "==", "col:y"]]) == 2  # whitespace collapsed
    assert csv_count(rows, [["x", "!=", "col:y"]]) == 1
    assert csv_count(rows, [["r", "<=", 10]]) == 2
    assert csv_count(rows, [["x", "==", "col:y"], ["_row", ">", 1]]) == 1


@pytest.fixture()
def fake_repo(tmp_path: Path) -> Path:
    (tmp_path / "results").mkdir()
    (tmp_path / "results" / "s.json").write_text(
        json.dumps(
            {
                "table": [{"m": "bm25", "MRR@10": 0.44038}, {"m": "minilm", "MRR@10": 0.52766}],
                "cmp": {"lo": -0.0111, "hi": 0.0006},
                "split": {"test": 74, "valid": 45, "n": 2079},
                "ids": ["a", "b", "c"],
            }
        ),
        encoding="utf-8",
    )
    (tmp_path / "results" / "t.csv").write_text(
        "feature,bucket,MRR@10\nq,0,0.49288\nq,1,0.51\n", encoding="utf-8"
    )
    (tmp_path / "lock.txt").write_text("torch==2.15.0\nnumpy==2.4.6\n", encoding="utf-8")
    return tmp_path


def _entry(**kw):
    base = {"id": "x", "value": "?", "rule": "str"}
    base.update(kw)
    return base


def test_raw_value_ops(fake_repo: Path):
    ctx = Context(fake_repo, {"numbers": []})
    s, t = "results/s.json", "results/t.csv"
    assert raw_value(_entry(source=s, key=["table", {"m": "minilm"}, "MRR@10"]), ctx) == 0.52766
    assert (
        raw_value(_entry(source=t, key=[{"feature": "q", "bucket": 0}, "MRR@10"]), ctx) == 0.49288
    )
    e = _entry(source=s, op="sum", keys=[["split", "test"], ["split", "valid"]])
    assert raw_value(e, ctx) == 119
    e = _entry(
        source=s, op="ratio", num=[["split", "test"], ["split", "valid"]], den=[["split", "n"]]
    )
    assert format_value(raw_value(e, ctx), "pct1") == "%5,7"
    assert raw_value(_entry(source=s, op="len", key=["ids"]), ctx) == 3
    e = _entry(source=s, op="ci", keys=[["cmp", "lo"], ["cmp", "hi"]])
    assert format_value(raw_value(e, ctx), "ci4") == f"[{MINUS}0,0111; +0,0006]"
    e = _entry(source="lock.txt", op="regex", pattern=r"(?m)^torch==(\S+)$")
    assert raw_value(e, ctx) == "2.15.0"
    assert raw_value(_entry(source=t, op="exists"), ctx) == t
    with pytest.raises(RegistryError):
        raw_value(_entry(source="results/nope.json", key=["a"]), ctx)
    with pytest.raises(RegistryError):
        raw_value(_entry(source="../outside.json", key=["a"]), ctx)


def test_check_registry_reports_mismatch(fake_repo: Path):
    reg = {
        "numbers": [
            {"id": "ok", "value": "0,5277", "source": "results/s.json",
             "key": ["table", {"m": "minilm"}, "MRR@10"], "rule": "dec4"},
            {"id": "wrong", "value": "0,4405", "source": "results/s.json",
             "key": ["table", {"m": "bm25"}, "MRR@10"], "rule": "dec4"},
            {"id": "broken", "value": "1", "source": "results/s.json",
             "key": ["nope"], "rule": "int"},
            {"id": "slow", "value": "1", "source": "pytest", "key": ["collected"], "rule": "int"},
        ]
    }  # fmt: skip
    problems, checked, skipped = check_registry(reg, fake_repo, skip=["pytest"])
    assert (checked, skipped) == (3, 1)
    assert [p.id for p in problems] == ["wrong", "broken"]
    assert "0,4404" in problems[0].message


# ------------------------------------------------------------------------------- report text


def test_refs_and_unknown_refs_ignore_comments():
    reg = {"numbers": [{"id": "a.b", "value": "1"}]}
    text = "x {{num:a.b}} y {{num:c.d}}\n<!-- {{num:zz}} -->"
    assert refs_in(text) == ["a.b", "c.d"]
    assert unknown_refs(text, reg) == ["c.d"]
    with pytest.raises(RegistryError):
        render_refs(text, reg)
    assert render_refs("MRR@10 = {{num:a.b}}", reg) == "MRR@10 = 1"


def test_bare_numbers_rules():
    allow = [{"pattern": r"BM25", "why": "name"}, {"pattern": r"\bFaz \d+\b", "why": "phase"}]
    text = "\n".join(
        [
            "# 2.8 Bulgular",  # section number in a heading: allowed
            "## 3.1 Çalışma Takvimi",
            "Proje 2026 yılında yapıldı (bkz. 2.9, Bölüm 16).",  # year, section refs
            "Tablo 4 ve Şekil 1, MRR@10 ile Recall@1/5/10 değerlerini gösterir.",
            "BM25 Faz 6'da {{num:test.n_queries}} sorguda koşuldu.",
            "![Şekil 2. Başlık](docs/report_pack/figures/sekil_02_havuz_buyuklugu.png)",
            "<!-- 12345 yorum -->",
            "Havuz 19.647 fonksiyon içerir.",  # bare: flagged
            "Uyum 0,895 oldu.",  # bare: flagged twice (0 and 895)
            "# KAYNAKLAR",
            'Cohen, J. 1960. "Başlık", Dergi, 20(1), 37–46.',  # reference list: not scanned
        ]
    )
    found = bare_numbers(text, allow)
    assert [(ln, tok) for ln, tok, _ in found] == [(8, "19"), (8, "647"), (9, "0"), (9, "895")]


def test_real_registry_and_report_are_consistent():
    """The committed registry re-derives from its sources and the report uses only known ids."""
    reg = load_registry()
    problems, checked, _ = check_registry(reg, REPO, skip=["pytest"])
    assert checked > 1000
    assert problems == [], problems[:5]
    text = (REPO / "report" / "rapor.md").read_text(encoding="utf-8")
    assert unknown_refs(text, reg) == []
    assert bare_numbers(text, reg.get("allowlist", [])) == []
    problems, _ = check_citations(text, load_references())
    assert problems == []


def test_registry_precision_rules():
    """Phase 13b: metrics, differences and CIs at 3 decimals (CIs ci3z); p-values psci2;
    valid tuning metrics at 4 decimals (Phase 13b-2); valid comparisons (cmp.valid.*) at 4
    decimals: sdec4 / ci4 (Phase 13c-2)."""
    reg = load_registry()
    for e in reg["numbers"]:
        if e["id"].startswith("cmp.") and e["id"].endswith(".p"):
            assert e["rule"] == "psci2", e["id"]
        if e["id"].startswith("cmp.valid."):
            if e["id"].endswith(".dmrr10"):
                assert e["rule"] == "sdec4", e["id"]
            if e["id"].endswith(".ci"):
                assert e["rule"] == "ci4", e["id"]
        elif e["id"].startswith("cmp.") and e["rule"].startswith("ci"):
            assert e["rule"] == "ci3z", e["id"]
        if e["id"].startswith("valid.") and e["id"].split(".")[-1] in {"mrr10", "r1", "r5", "r10"}:
            assert e["rule"] == "dec4", e["id"]
        if e["rule"].startswith(("dec", "sdec", "ci")) and e["id"].split(".")[-1] in {
            "mrr10", "r1", "r5", "r10", "ndcg10", "dmrr10", "ci"
        } and not e["id"].startswith(("tts.gap_closed.", "valid.", "cmp.valid.")):  # fmt: skip
            assert e["rule"][-1] in "3z", e["id"]


# ------------------------------------------------------------------------------- citations

REFS_MD = """# Kaynakça
### husain2019 | Husain ve ark., 2019 | verified
Husain, H., Wu, H.-H. 2019. "CodeSearchNet". DOI: x.
- not satırı
### cohen1960 | Cohen, 1960 | verified
Cohen, J. 1960. "Kappa". DOI: y.
### textbook | [KÜNYE HOCAYA SORULACAK] | PENDING
[Ders kitabı] [KÜNYE HOCAYA SORULACAK]
"""


def _refs(tmp_path: Path):
    path = tmp_path / "references.md"
    path.write_text(REFS_MD, encoding="utf-8")
    return load_references(path)


def test_load_references_parses_entries(tmp_path: Path):
    refs = _refs(tmp_path)
    assert list(refs) == ["husain2019", "cohen1960", "textbook"]
    assert refs["husain2019"].text.startswith("Husain, H.")
    assert refs["textbook"].status == "PENDING"


def test_load_references_rejects_duplicates(tmp_path: Path):
    path = tmp_path / "r.md"
    path.write_text(
        "### a | A, 2000 | verified\nA.\n### a | A, 2000 | verified\nA.\n", encoding="utf-8"
    )
    with pytest.raises(RegistryError):
        load_references(path)


def test_check_citations_bijection_order_and_status(tmp_path: Path):
    refs = _refs(tmp_path)
    good = (
        "Metin {{cite:husain2019;cohen1960}}.\n# KAYNAKLAR\n"
        "{{ref:cohen1960}}\n\n{{ref:husain2019}}\n"
    )
    assert cited_keys(good) == ["husain2019", "cohen1960"]
    assert listed_keys(good) == ["cohen1960", "husain2019"]
    assert check_citations(good, refs) == ([], [])
    unordered = good.replace(
        "{{ref:cohen1960}}\n\n{{ref:husain2019}}", "{{ref:husain2019}}\n\n{{ref:cohen1960}}"
    )
    assert any("alphabetical" in p for p in check_citations(unordered, refs)[0])
    missing = "Metin {{cite:husain2019}} {{citet:cohen1960}}.\n# KAYNAKLAR\n{{ref:husain2019}}\n"
    assert check_citations(missing, refs)[0] == ["cited but not in KAYNAKLAR: cohen1960"]
    uncited = "Metin.\n# KAYNAKLAR\n{{ref:husain2019}}\n"
    assert check_citations(uncited, refs)[0] == ["in KAYNAKLAR but never cited: husain2019"]
    unknown = "Metin {{cite:nobody}}.\n# KAYNAKLAR\n{{ref:nobody}}\n"
    assert any("unknown reference key" in p for p in check_citations(unknown, refs)[0])
    pending = "Metin {{cite:textbook}}.\n# KAYNAKLAR\n{{ref:textbook}}\n"
    problems, warnings = check_citations(pending, refs)
    assert problems == [] and warnings == ["cited work not verified (PENDING): textbook"]
    commented = "<!-- {{cite:cohen1960}} -->Metin.\n# KAYNAKLAR\n"
    assert check_citations(commented, refs) == ([], [])


def test_render_citations(tmp_path: Path):
    refs = _refs(tmp_path)
    text = (
        "A {{cite:husain2019}}; B {{citet:cohen1960}}; "
        "C {{cite:husain2019; cohen1960}}.\n{{ref:cohen1960}}"
    )
    out = render_citations(text, refs)
    assert "A (Husain ve ark., 2019)" in out
    assert "B Cohen (1960)" in out
    assert "C (Husain ve ark., 2019; Cohen, 1960)" in out
    assert out.endswith('Cohen, J. 1960. "Kappa". DOI: y.')
    with pytest.raises(RegistryError):
        render_citations("{{cite:nobody}}", refs)


def test_real_references_file_parses():
    refs = load_references()
    assert "codexglue" not in " ".join(refs).lower()
    assert refs["textbook"].status == "verified"
    assert refs["textbook"].label == "Aslan, 2026"
    assert "KÜNYE" not in refs["textbook"].text
    assert refs["wolf2020"].text.count(".,") >= 21  # full author list
    assert all(
        r.status == "verified" for k, r in refs.items() if k[0].isalpha() and k[-4:].isdigit()
    )


def test_find_placeholders_open_and_other(tmp_path: Path):
    refs = _refs(tmp_path)
    text = (
        "<!-- [KÜNYE yorumda] -->\n"
        "**İş bölümü.** [EKİP DOLDURACAK: iş bölümü]\n"
        "[ŞEKİL: demo ekran görüntüsü — ekip ekleyecek]\n"
        "[EKİP DOLDURACAK] ve [ŞEKİL: başka] ve [§7 EKİP ONAYI BEKLİYOR]\n"
        "Durum: TO VERIFY.\n# KAYNAKLAR\n{{ref:textbook}}\n"
    )
    open_, other = find_placeholders(text, refs)
    assert open_ == []  # Phase 15: no open team placeholder is allowed any more
    assert [ph for _, ph in other] == [
        "[EKİP DOLDURACAK: iş bölümü]",
        "[ŞEKİL: demo ekran görüntüsü — ekip ekleyecek]",
        "[EKİP DOLDURACAK]",
        "[ŞEKİL: başka]",
        "[§7 EKİP ONAYI BEKLİYOR]",
        "TO VERIFY",
        "[KÜNYE HOCAYA SORULACAK]",  # inside the rendered reference entry
    ]
    assert other[2][0] == 4  # comment lines are kept as blank lines


def test_real_report_has_no_placeholders():
    text = (REPO / "report" / "rapor.md").read_text(encoding="utf-8")
    open_, other = find_placeholders(text, load_references())
    assert other == [] and open_ == []


def test_check_crossrefs_finds_unresolved_references():
    text = "\n".join(
        [
            "# 1. GİRİŞ",
            "Bkz. Bölüm 2.1, Tablo 1, Şekil 1 ve ders materyalinin Bölüm 16'sı.",
            "## 2.1 Plan",
            "| A |",
            "|---|",
            "| x |",
            "",
            "Tablo 1. Açıklama; Tablo 3'e bakınız.",
            "",
            "![Şekil 2. Yanlış numara.](a.png)",
            "Bölüm 2.4 ve bkz. 3.1 yok; Bölüm 1 var.",
            "# KAYNAKLAR",
            "Tablo 9 burada denetlenmez.",
        ]
    )
    assert check_crossrefs(text) == [
        "Şekil captions not numbered 1..n in order: [2]",
        "line 2: Şekil 1 has no caption",
        "line 8: Tablo 3 has no caption",
        "line 11: section 2.4 not found",
        "line 11: section 3.1 not found",
    ]


def test_real_report_structure_and_crossrefs():
    """Phase 15: Sonuç Raporu headings in order; every reference resolves."""
    text = (REPO / "report" / "rapor.md").read_text(encoding="utf-8")
    assert check_crossrefs(text) == []
    body = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    h1 = re.findall(r"^# (.+)$", body, re.M)
    assert h1 == [
        "ÖZET",
        "1. GİRİŞ",
        "2. YAPILAN ÇALIŞMALAR",
        "3. SONUÇ",
        "4. ÇIKTILAR",
        "5. PROJE İLE İLGİLİ HARCAMA KALEMLERİ",
        "6. EKİP KATKILARI VE ÜRETKEN YAPAY ZEKÂ KULLANIMI",
        "EKLER",
        "KAYNAKLAR",
    ]
    h2 = re.findall(r"^## (\d+\.\d+) ", body, re.M)
    assert h2 == [f"2.{i}" for i in range(1, 12)] + ["3.1", "3.2", "6.1", "6.2"]
    cover, rest = body.split("\\sectionbreak", 1)
    assert "SONUÇ RAPORU {.kapakbaslik}" in cover and "2209" not in cover
    assert "| GENEL BİLGİLER | |" in rest.split("# ÖZET")[0]
    assert "herkese açılacak" not in body and "önerisi" not in body


# ------------------------------------------------------------------------------- derived results


def test_judgment_counts():
    import pandas as pd

    from report.derive_judgments import judgment_counts

    ann = pd.DataFrame({
        "language": ["Python"] * 5 + ["Java"],
        "query": ["q1", "q1", "q1", "q2", "q2", "q1"],
        "url": ["u1", "u1", "u2", "u1", "u1", "u1"],
        "relevance": [3, 2, 1, 0, 0, 3],
    })  # fmt: skip
    c = judgment_counts(ann)
    assert (
        c["rows"],
        c["pairs"],
        c["pairs_judged_more_than_once"],
        c["pairs_with_disagreement"],
    ) == (5, 3, 2, 1)


def _run_file(path: Path, ranks: list[int], split: str = "test") -> None:
    from src.evaluate import retrieval_metrics

    path.write_text(json.dumps({
        "split": split, "pool_size": 3, "metrics": retrieval_metrics(ranks),
        "per_query": {"ids": [f"q{i}" for i in range(len(ranks))], "ranks": ranks},
    }), encoding="utf-8")  # fmt: skip


def test_derive_ndcg_from_ranks(tmp_path: Path):
    from report.derive_ndcg import derive

    (tmp_path / "results").mkdir()
    names = ["bm25_a", "b"]
    for n, ranks in zip(names, [[1, 3, 11], [2, 2, 2]], strict=True):
        _run_file(tmp_path / "results" / f"{n}.json", ranks)
    out = derive({n: f"results/{n}.json" for n in names}, repo=tmp_path)
    assert out["metrics"]["bm25_a"] == pytest.approx((1 + 0.5 + 0) / 3)
    assert out["metrics"]["b"] == pytest.approx(1 / 1.5849625007211562)
    bad = json.loads((tmp_path / "results" / "b.json").read_text())
    bad["metrics"]["MRR@10"] = 0.9
    (tmp_path / "results" / "b.json").write_text(json.dumps(bad))
    with pytest.raises(ValueError):
        derive({n: f"results/{n}.json" for n in names}, repo=tmp_path)


def test_quick_agreement_compare(tmp_path: Path):
    from report.quick_agreement import METHODS, compare, run_prefixes

    for prefix, shift in [("20260101_000000", 0), ("20260102_000000", 0), ("20260103_000000", 1)]:
        (tmp_path / f"{prefix}_quick_valid_summary.json").write_text("{}")
        for m in METHODS:
            ranks = [1, 2, 3] if m != "minilm" else [1, 2, 3 + shift]
            _run_file(tmp_path / f"{prefix}_quick_valid_1k_{m}.json", ranks, split="valid")
    assert run_prefixes(tmp_path) == ["20260101_000000", "20260102_000000", "20260103_000000"]
    res = compare("20260102_000000", ["20260101_000000"], tmp_path)
    assert all(v["ranks_differ"] == 0 for v in res["by_reference_run"]["20260101_000000"].values())
    res = compare("20260103_000000", ["20260101_000000"], tmp_path)
    assert res["by_reference_run"]["20260101_000000"]["minilm"]["ranks_differ"] == 1


# ------------------------------------------------------------------------------- git


def _git(repo: Path, *args: str, env_name: str = "Ana Yazar") -> None:
    env = {
        "GIT_AUTHOR_NAME": env_name,
        "GIT_AUTHOR_EMAIL": "a@example.invalid",
        "GIT_COMMITTER_NAME": env_name,
        "GIT_COMMITTER_EMAIL": "a@example.invalid",
        "GIT_AUTHOR_DATE": "2026-11-05T10:00:00+03:00",
        "GIT_COMMITTER_DATE": "2026-11-05T10:00:00+03:00",
        "HOME": str(repo),
        "PATH": "/usr/bin:/bin:/usr/local/bin:/opt/homebrew/bin",
    }
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, env=env)


def test_git_history_prs_and_phases(tmp_path: Path):
    _git(tmp_path, "init", "-q", "-b", "main")
    (tmp_path / "f.txt").write_text("0")
    _git(tmp_path, "add", "f.txt")
    _git(tmp_path, "commit", "-q", "-m", "setup")
    _git(tmp_path, "checkout", "-q", "-b", "phase-1-x")
    for i, who in enumerate(["Ana Yazar", "İkinci Kişi"], start=1):
        (tmp_path / "f.txt").write_text(str(i))
        _git(tmp_path, "commit", "-q", "-am", f"c{i}", env_name=who)
    _git(tmp_path, "checkout", "-q", "main")
    _git(tmp_path, "merge", "-q", "--no-ff", "phase-1-x",
         "-m", "Merge pull request #1 from owner/phase-1-x")  # fmt: skip
    setup = subprocess.run(
        ["git", "-C", str(tmp_path), "rev-list", "--max-parents=0", "main"],
        capture_output=True, text=True, check=True,
    ).stdout.strip()  # fmt: skip
    g = GitHistory(
        tmp_path,
        authors={"Ana Yazar": "Ana Yazar", "İkinci Kişi": "İkinci Kişi"},
        phases={"0": {"commits": [setup[:7]]}, "1": {"prs": [1]}},
    )
    assert g.value(["n_prs_merged"]) == 1
    assert g.value(["pr", 1, "branch"]) == "phase-1-x"
    assert g.value(["pr", 1, "merger"]) == "Ana Yazar"
    assert g.value(["pr", 1, "authors"]) == "Ana Yazar, İkinci Kişi"
    assert g.value(["pr", 1, "n_commits"]) == 2
    assert format_value(g.value(["pr", 1, "merged_date"]), "date") == "05.11.2026"
    assert g.value(["phase", "1", "prs"]) == "#1"
    assert g.value(["phase", "1", "n_commits_by", "İkinci Kişi"]) == 1
    assert g.value(["phase", "0", "n_commits"]) == 1
    assert g.value(["commits_by", "Ana Yazar"]) == 2  # merge commits are not counted
    assert g.value(["prs_merged_by", "Ana Yazar"]) == 1
    assert g.value(["prs_merged_by", "İkinci Kişi"]) == 0
    tip = subprocess.run(
        ["git", "-C", str(tmp_path), "rev-parse", "main"],
        capture_output=True, text=True, check=True,
    ).stdout.strip()  # fmt: skip
    assert g.value(["head", "hash"]) == tip
    assert format_value(g.value(["head", "date"]), "date") == "05.11.2026"
    with pytest.raises(RegistryError):
        g.value(["pr", 2, "branch"])
    with pytest.raises(RegistryError):
        GitHistory(tmp_path).value(["pr", 1, "merger"])  # author without a mapping


def test_refresh_git_rewrites_only_git_values(tmp_path: Path):
    _git(tmp_path, "init", "-q", "-b", "main")
    for i in range(3):
        (tmp_path / "f.txt").write_text(str(i))
        _git(tmp_path, "add", "f.txt")
        _git(tmp_path, "commit", "-q", "-m", f"c{i}")
    reg = tmp_path / "numbers.yaml"
    text = "\n".join(
        [
            "# kept comment",
            "version: 1",
            "git:",
            "  branch: main",
            "  authors: {Ana Yazar: Ana Yazar}",
            "numbers:",
            "- id: git.n_commits",
            "  value: '1'",
            "  source: git",
            "  key: [n_commits]",
            "  rule: int",
            "- id: git.head.date",
            "  value: 01.01.2026",
            "  source: git",
            "  key: [head, date]",
            "  rule: date",
            "- id: other",
            "  value: '1'",
            "  source: missing.json",
            "  key: [x]",
            "  rule: int",
            "",
        ]
    )
    reg.write_text(text, encoding="utf-8")
    out = __import__("io").StringIO()
    assert refresh_git(reg, tmp_path, out=out) == 2
    new = reg.read_text(encoding="utf-8")
    assert "  value: '3'\n" in new and "  value: '05.11.2026'\n" in new
    assert new.replace("'3'", "'1'").replace("'05.11.2026'", "01.01.2026") == text
    assert refresh_git(reg, tmp_path, out=out) == 0  # idempotent


# ------------------------------------------------------------------------------- ÖZET limit


def test_ozet_text_and_word_count():
    md = "\n".join(
        [
            "# Başlık {.center}",
            "# ÖZET (25–450 kelime)",
            "Bu çalışmada MRR@10 değeri 0,528 olmuştur (Husain vd., 2019).",
            "",
            "**Anahtar Kelimeler:** bir; iki",
            "# 1.1 GİRİŞ",
            "Sayılmayan metin.",
        ]
    )
    body = ozet_text(md)
    assert body is not None and "Anahtar" not in body and "Sayılmayan" not in body
    assert count_words(body) == 9
    assert count_words("a — b – c") == 3  # dashes alone are not words
    assert ozet_text("# 1.1 GİRİŞ\nmetin") is None


def test_ozet_of_real_report_within_limit():
    text = (REPO / "report" / "rapor.md").read_text(encoding="utf-8")
    n = ozet_word_count(text, load_registry(), load_references())
    assert n is not None and 25 <= n <= 450


# ------------------------------------------------------------------------------- build


def test_png_size_reads_dpi():
    w, h, dpi = png_size(REPO / "docs/report_pack/figures/sekil_01_test_yontemler.png")
    assert w > 1000 and h > 500
    assert round(dpi) == 300


def test_build_docx_uses_template_styles(tmp_path: Path):
    md = "\n".join(
        [
            "<!-- yorum -->",
            "Kapak satırı {.kapak}",
            "",
            "SONUÇ RAPORU {.kapakbaslik}",
            "",
            "\\vspace",
            "",
            "\\sectionbreak",
            "",
            "# Başlık {.center}",
            "## 2.1 Alt bölüm",
            "**Kalın.** Gövde & metni.",
            "",
            "**Tamamı kalın ara başlık**",
            "",
            "- madde",
            "",
            "| A | B |",
            "|---|---|",
            "| 1 | 2 |",
            "",
            "Tablo 1. Açıklama.",
            "",
            "![Şekil 1. Şekil açıklaması.](docs/report_pack/figures/sekil_01_test_yontemler.png)",
            "",
            "# KAYNAKLAR",
            "",
            'Soyad, A. 2020. "Başlık".',
        ]
    )
    out = build_docx(md, tmp_path / "r.docx", TEMPLATE, REPO)
    with zipfile.ZipFile(out) as z:
        names = z.namelist()
        doc = z.read("word/document.xml").decode("utf-8")
        footer = z.read("word/footer1.xml").decode("utf-8")
        rels = z.read("word/_rels/document.xml.rels").decode("utf-8")
        styles_same = z.read("word/styles.xml") == zipfile.ZipFile(TEMPLATE).read("word/styles.xml")
    assert styles_same
    assert '<w:pStyle w:val="Balk1"/><w:jc w:val="center"/>' in doc
    assert '<w:pStyle w:val="Balk2"/>' in doc and '<w:pStyle w:val="ListeMaddemi"/>' in doc
    assert '<w:pStyle w:val="Kapak"/>' in doc and '<w:pStyle w:val="KapakBaslik"/>' in doc
    assert '<w:pStyle w:val="KapakBosluk"/>' in doc and '<w:pStyle w:val="AraBaslik"/>' in doc
    assert '<w:tblStyle w:val="TabloKlavuzu"/>' in doc and '<w:tblLayout w:type="fixed"/>' in doc
    assert '<w:pStyle w:val="TabloBaslik"/>' in doc and '<w:pStyle w:val="TabloMetniSon"/>' in doc
    assert re.search(
        r'<w:cantSplit/><w:trHeight w:val="\d+" w:hRule="atLeast"/><w:tblHeader/>', doc
    )
    assert '<w:pStyle w:val="Kaynakca"/>' in doc
    assert doc.count('<w:pStyle w:val="SmallNote"/>') == 2
    assert '<w:pStyle w:val="SekilParagraf"/>' in doc
    # styles only: no direct font, size or colour in the body
    assert "<w:sz " not in doc and "<w:rFonts" not in doc and "<w:color" not in doc
    assert "Gövde &amp; metni." in doc and "yorum" not in doc and "{.kapak" not in doc
    # two sections: the cover (empty footer, in a paragraph) and the main one (page 1)
    assert doc.count("<w:sectPr") == 2 and '<w:pgNumType w:start="1"/>' in doc
    assert doc.index("rIdFooterCover") < doc.index("Başlık")
    assert "word/media/image1.png" in names and "media/image1.png" in rels
    assert "Doğal Dil İşleme Dersi Projesi" in footer and "PAGE" in footer


def test_template_is_fresh_and_times_new_roman(tmp_path: Path):
    """The committed template equals a fresh build from template_2209a.docx (Phase 15 layout)."""
    fresh = build_template(target=tmp_path / "t.docx")
    assert fresh.read_bytes() == TEMPLATE.read_bytes()
    with zipfile.ZipFile(TEMPLATE) as z:
        styles = z.read("word/styles.xml").decode("utf-8")
        theme = z.read("word/theme/theme1.xml").decode("utf-8")
        doc = z.read("word/document.xml").decode("utf-8")
        header = z.read("word/header1.xml").decode("utf-8")
    assert "Aptos" not in styles and 'typeface="Times New Roman"' in theme
    normal = re.search(r'w:styleId="Normal".*?</w:style>', styles, re.S).group(0)
    assert '<w:sz w:val="22"/>' in normal and 'w:line="276"' in normal and 'w:after="120"' in normal
    assert '<w:jc w:val="both"/>' in normal
    assert '<w:sz w:val="24"/>' in re.search(r'w:styleId="Balk1".*?</w:style>', styles, re.S).group(
        0
    )
    assert '<w:sz w:val="18"/>' in re.search(
        r'w:styleId="SmallNote".*?</w:style>', styles, re.S
    ).group(0)
    assert '<w:pgSz w:w="11906" w:h="16838"/>' in doc and doc.count('w:left="1418"') == 2
    assert "<w:t>" not in header  # no header text


def test_table_xml_full_width_and_header_merge():
    xml = table_xml([["GENEL BİLGİLER", ""], ["**Konu**", "metin"], ["a", "b"]])
    assert '<w:gridSpan w:val="2"/>' in xml and xml.count("<w:tc>") == 5
    widths = [int(w) for w in re.findall(r'<w:gridCol w:w="(\d+)"/>', xml)]
    assert sum(widths) == TEXT_WIDTH_TWIPS
    assert f'<w:tblW w:w="{TEXT_WIDTH_TWIPS}" w:type="dxa"/>' in xml
    cx, cy = figure_extent(2910, 1626)
    assert cx == TEXT_WIDTH_TWIPS * 635 and cy < cx


def test_table_cell_lines_estimates_wrapping() -> None:
    from report.build_report import table_cell_lines

    assert table_cell_lines("Ortak", 4000) == 1
    long = "Geliştirme ortamı, veri indirme, önişleme ve sızıntı denetimi"
    assert table_cell_lines(long, 4535) == 2  # just too long for one line at 9 pt
    assert table_cell_lines(long, 9070) == 1
    assert table_cell_lines("x" * 200, 1500) > 5  # unbreakable token wraps anywhere


def test_format_value_daterange() -> None:
    assert format_value(
        ("2026-11-05T10:00:00+03:00", "2026-11-05T23:00:00+03:00"), "daterange"
    ) == ("05.11.2026")
    assert format_value(
        ("2026-11-28T10:00:00+03:00", "2026-12-09T09:00:00+03:00"), "daterange"
    ) == ("28.11–09.12.2026")
    assert format_value(("2025-12-30", "2026-01-02"), "daterange") == "30.12.2025–02.01.2026"


def test_references_are_numbered_in_list_order(tmp_path: Path) -> None:
    md = "# KAYNAKLAR\n\nAkın, A. 2020. Bir.\n\nBalcı, B. 2021. İki.\n"
    with zipfile.ZipFile(build_docx(md, tmp_path / "r.docx", TEMPLATE, REPO)) as z:
        doc = z.read("word/document.xml").decode("utf-8")
    assert ">1. Akın, A. 2020. Bir.<" in doc and ">2. Balcı, B. 2021. İki.<" in doc


def test_table_keep_together_rules() -> None:
    short = table_xml([["A", "B"], ["1", "2"], ["3", "4"], ["5", "6"]])
    rows = re.findall(r"<w:tr>.*?</w:tr>", short)
    assert all("<w:keepNext/>" in r for r in rows[:-1])  # short table: kept on one page
    assert "<w:keepNext/>" not in rows[-1].split("TabloMetniSon")[1]  # style keeps it with caption
    long_rows = [["Başlık", "Metin"]] + [[f"satır {i}", "uzun metin " * 30] for i in range(40)]
    rows = re.findall(r"<w:tr>.*?</w:tr>", table_xml(long_rows))
    assert "<w:keepNext/>" in rows[0]  # header never alone at a page end
    assert all("<w:keepNext/>" not in r for r in rows[1:])  # a long table may split


def test_report_table_tokens_fit_their_columns() -> None:
    """No token of any table in the rendered report ("MRR@10", "ΔRecall@10", dates) is wider
    than its column, so no cell breaks inside a token (header cells measured bold; a line may
    wrap after a hyphen)."""
    from report.build_report import (
        CELL_MARGIN_TWIPS,
        USABLE_FACTOR,
        _visible,
        column_widths,
        split_row,
        text_twips,
        unbreakable_units,
    )

    text = (REPO / "report" / "rapor.md").read_text(encoding="utf-8")
    md = render_refs(render_citations(strip_comments(text), load_references()), load_registry())
    tables, cur = [], []
    for line in md.splitlines() + [""]:
        if line.strip().startswith("|"):
            r = split_row(line)
            if not all(re.fullmatch(r":?-{2,}:?", c) for c in r):
                cur.append(r)
        elif cur:
            tables.append(cur)
            cur = []
    assert len(tables) >= 20
    for rows in tables:
        n = max(len(r) for r in rows)
        rows = [r + [""] * (n - len(r)) for r in rows]
        widths = column_widths(rows)
        for ri, r in enumerate(rows):
            for ci, cell in enumerate(r):
                usable = (widths[ci] - CELL_MARGIN_TWIPS) * USABLE_FACTOR
                for tok in unbreakable_units(_visible(cell).replace("*", "")):
                    assert text_twips(tok, bold=ri == 0) <= usable, (tok, rows[0])
