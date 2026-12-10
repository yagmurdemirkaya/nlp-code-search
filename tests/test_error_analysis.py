"""Tests for src/error_analysis.py on synthetic data (no test-split data is read)."""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src import error_analysis as ea

# --------------------------------------------------------------------------------------------
# Groups and sampling
# --------------------------------------------------------------------------------------------


def test_assign_groups_uses_rank_above_k_as_failure() -> None:
    bm25 = np.array([1, 11, 10, 50, 3])
    dense = np.array([2, 4, 11, 12, 10])
    assert ea.assign_groups(bm25, dense, k=10).tolist() == [
        "", "bm25_fail_minilm_ok", "minilm_fail_bm25_ok", "both_fail", ""
    ]  # fmt: skip


def _ids_groups(n: int = 30) -> tuple[list[str], list[str]]:
    ids = [f"t-{i:03d}" for i in range(n)]
    groups = [ea.GROUPS[i % 3] for i in range(n)]
    return ids, groups


def test_sample_groups_is_deterministic_sorted_and_order_independent() -> None:
    ids, groups = _ids_groups()
    a = ea.sample_groups(ids, groups, n_per_group=4, seed=42)
    b = ea.sample_groups(ids[::-1], groups[::-1], n_per_group=4, seed=42)
    assert a == b
    for g, picked in a.items():
        assert picked == sorted(picked) and len(set(picked)) == 4
        assert all(groups[ids.index(i)] == g for i in picked)
    assert a != ea.sample_groups(ids, groups, n_per_group=4, seed=7)


def test_sample_groups_refuses_small_group() -> None:
    ids, groups = _ids_groups(9)
    with pytest.raises(ValueError, match="only 3"):
        ea.sample_groups(ids, groups, n_per_group=4)


def test_top_n_breaks_ties_by_lower_index() -> None:
    assert ea.top_n(np.array([0.5, 0.9, 0.9, 0.1, 0.9]), 3).tolist() == [1, 2, 4]


# --------------------------------------------------------------------------------------------
# Stored ranks
# --------------------------------------------------------------------------------------------


def _write_final_files(d: Path, ids: list[str], ranks: dict[str, list[int]]) -> None:
    feats = pd.DataFrame({"id": ids, "query_words": 5, "code_lines": 4,
                          "minilm_code_tokens": [100, 200], "unixcoder_code_tokens": [90, 300],
                          "rank_bm25_c": ranks["bm25_c"]})  # fmt: skip
    feats.to_csv(d / ea.FEATURES_CSV, index=False)
    for m in ea.RANK_METHODS:
        payload = {"split": "test", "pool_size": "full",
                   "per_query": {"ids": ids[::-1], "ranks": ranks[m][::-1]}}  # fmt: skip
        (d / ea.RANK_FILES[m]).write_text(json.dumps(payload), encoding="utf-8")


def test_load_final_ranks_aligns_ids(tmp_path: Path) -> None:
    ids = ["t-1", "t-2"]
    ranks = {m: [k + 1, 20 + k] for k, m in enumerate(ea.RANK_METHODS)}
    _write_final_files(tmp_path, ids, ranks)
    out = ea.load_final_ranks(tmp_path)
    assert out["id"].tolist() == ids
    for m in ea.RANK_METHODS:
        assert out[f"rank_{m}"].tolist() == ranks[m]


def test_load_final_ranks_detects_disagreeing_csv(tmp_path: Path) -> None:
    ranks = {m: [1, 2] for m in ea.RANK_METHODS}
    _write_final_files(tmp_path, ["t-1", "t-2"], ranks)
    feats = pd.read_csv(tmp_path / ea.FEATURES_CSV)
    feats["rank_bm25_c"] = [1, 3]
    feats.to_csv(tmp_path / ea.FEATURES_CSV, index=False)
    with pytest.raises(ValueError, match="ranks differ"):
        ea.load_final_ranks(tmp_path)


# --------------------------------------------------------------------------------------------
# Export frame and markdown view
# --------------------------------------------------------------------------------------------


def _synthetic_export() -> tuple[pd.DataFrame, pd.DataFrame]:
    n = 6
    ids = [f"t-{i}" for i in range(n)]
    pool = pd.DataFrame({
        "id": ids,
        "query": [f"do thing {i}" for i in range(n - 1)] + ["mail bob@example.com the report"],
        "func_name": [f"f{i}" for i in range(n)],
        "code": [f"def f{i}():\n    return {i}\n" for i in range(n - 1)]
                + ['def f5():\n    api_key = "abcd1234efgh"\n    return "``` x"\n'],
        "url": [f"https://github.com/o/r/blob/abc/m.py#L{i}" for i in range(n)],
    })  # fmt: skip
    final = pd.DataFrame({"id": ids, "query_words": 3, "code_lines": 2,
                          "minilm_code_tokens": [10, 200, 10, 10, 10, 129],
                          "unixcoder_code_tokens": [10, 10, 10, 10, 10, 128],
                          **{f"rank_{m}": 1 for m in ea.RANK_METHODS}})  # fmt: skip
    sample = {"bm25_fail_minilm_ok": ["t-5", "t-1"], "minilm_fail_bm25_ok": ["t-2"],
              "both_fail": ["t-3"]}  # fmt: skip
    tops = {m: {i: [(5, 0.9), (0, 0.5), (1, 0.25)] for i in ids} for m in ea.TOP_METHODS}
    visible = dict.fromkeys(ids, 12)
    return ea.build_export_frame(sample, pool, final, tops, visible), pool


def test_build_export_frame_columns_order_flags_and_masking() -> None:
    df, _ = _synthetic_export()
    assert list(df.columns) == ea.export_columns()
    assert df["row"].tolist() == [1, 2, 3, 4]
    assert df["id"].tolist() == ["t-5", "t-1", "t-2", "t-3"]
    assert df["group"].tolist()[:2] == ["bm25_fail_minilm_ok"] * 2
    assert df["truncated_minilm"].tolist() == [True, True, False, False]
    assert df["truncated_unixcoder"].tolist() == [False] * 4  # 128 is not > 128
    row = df.iloc[0]
    assert "bob@example.com" not in row["query"] and "[EMAIL]" in row["query"]
    assert "abcd1234efgh" not in row["code"] and "abcd1234efgh" not in row["bm25_c_top1_code"]
    assert row["minilm_top2_id"] == "t-0" and row["minilm_top1_score"] == "0.9000"
    assert row["source"] == "https://github.com/o/r/blob/abc/m.py#L5"
    for col in (*ea.LABEL_COLUMNS, ea.NOTES_COLUMN):
        assert set(df[col]) == {""}


def test_csv_round_trip_and_no_overwrite(tmp_path: Path) -> None:
    df, _ = _synthetic_export()
    path = tmp_path / "e.csv"
    ea.write_csv_new(df, path)
    back = ea.read_csv_text(path)
    assert back["code"].tolist() == df["code"].tolist()
    assert back["label_yagmur"].tolist() == [""] * 4
    with pytest.raises(FileExistsError):
        ea.write_csv_new(df, path)


def test_fence_is_longer_than_backticks_inside() -> None:
    out = ea.fence("x = '``` y'\nz = '````'")
    assert out.startswith("`````python\n") and out.endswith("\n`````")


def test_with_cut_marker_inserts_marker_and_masks() -> None:
    code = "def f():\n    a = 1\n    b = 'x@example.com'\n"
    out = ea.with_cut_marker(code, len("def f():\n    a = 1\n"))
    assert ea.CUT_MARKER in out and "x@example.com" not in out
    assert out.index(ea.CUT_MARKER) < out.index("b = ")
    assert ea.CUT_MARKER not in ea.with_cut_marker(code, len(code))
    # A cut inside an email: no marker, but still masked (never a partial unmasked email).
    cut = code.index("@") + 3
    out2 = ea.with_cut_marker(code, cut)
    assert "x@example.com" not in out2 and "example.com" not in out2


def test_cases_markdown_marks_correct_and_masks() -> None:
    df, pool = _synthetic_export()
    raw = dict(zip(pool["id"], pool["code"], strict=True))
    md = ea.cases_markdown(df.astype(str), raw)
    assert md.count("\n## ") == 4
    assert "`t-5` score 0.9000 **(correct)**" in md
    assert "abcd1234efgh" not in md and "bob@example.com" not in md


# --------------------------------------------------------------------------------------------
# Category codes
# --------------------------------------------------------------------------------------------


@pytest.mark.parametrize("bad", ["0", "8", "1.0", "a", "1,2"])
def test_parse_label_rejects_invalid(bad: str) -> None:
    with pytest.raises(ValueError):
        ea.parse_label(bad)


def test_parse_label_accepts_codes_and_empty() -> None:
    assert [ea.parse_label(x) for x in ["", " ", "1", " 7 "]] == [None, None, 1, 7]


# --------------------------------------------------------------------------------------------
# Analysis: distribution, confusion matrix, Cohen's kappa
# --------------------------------------------------------------------------------------------


def test_category_distribution_per_group_and_all() -> None:
    df = pd.DataFrame({"group": ["bm25_fail_minilm_ok"] * 3 + ["both_fail"] * 2,
                       "label_yagmur": ["2", "2", "1", "3", "2"]})  # fmt: skip
    dist = ea.category_distribution(df, "label_yagmur").set_index(["group", "category"])
    assert len(dist) == 4 * 7  # 3 groups + all, every category listed
    assert dist.loc[("bm25_fail_minilm_ok", 2), "count"] == 2
    assert dist.loc[("bm25_fail_minilm_ok", 2), "share"] == pytest.approx(2 / 3)
    assert dist.loc[("minilm_fail_bm25_ok", 1), "count"] == 0
    assert dist.loc[("minilm_fail_bm25_ok", 1), "share"] == 0.0
    assert dist.loc[("all", 2), "count"] == 3 and dist.loc[("all", 2), "share"] == 0.6
    assert dist.loc[("all", 3), "name"] == "equivalent_function_returned"
    for g in [*ea.GROUPS, "all"]:
        sub = dist.loc[g]
        assert sub["count"].sum() == 0 or sub["share"].sum() == pytest.approx(1.0)


def test_category_distribution_rejects_empty_labels() -> None:
    df = pd.DataFrame({"group": ["both_fail"], "label_yagmur": [""]})
    with pytest.raises(ValueError, match="empty"):
        ea.category_distribution(df, "label_yagmur")


def test_confusion_matrix_counts_pairs() -> None:
    cm = ea.confusion_matrix(["1", "1", "2", "2", "3"], [1, 2, 2, 2, 3])
    assert cm.shape == (7, 7)
    assert cm.index.name == "claude_label" and cm.columns.name == "final_label"
    assert cm.loc[1, 1] == 1 and cm.loc[1, 2] == 1 and cm.loc[2, 2] == 2 and cm.loc[3, 3] == 1
    assert cm.to_numpy().sum() == 5


def test_cohens_kappa_hand_computed() -> None:
    # p_o = 4/5; p_e = .4*.2 + .4*.6 + .2*.2 = .36; kappa = .44/.64
    assert ea.cohens_kappa([1, 1, 2, 2, 3], [1, 2, 2, 2, 3]) == pytest.approx(0.6875)


def test_cohens_kappa_classic_two_category_example() -> None:
    # 50 items: (1,1) 20, (1,2) 5, (2,1) 10, (2,2) 15 -> p_o .7, p_e .5, kappa .4
    a = [1] * 20 + [1] * 5 + [2] * 10 + [2] * 15
    b = [1] * 20 + [2] * 5 + [1] * 10 + [2] * 15
    assert ea.cohens_kappa(a, b) == pytest.approx(0.4)


def test_cohens_kappa_edges() -> None:
    assert ea.cohens_kappa([1, 2, 3, 4], [1, 2, 3, 4]) == pytest.approx(1.0)
    assert ea.cohens_kappa([1, 2], [2, 1]) == pytest.approx(-1.0)
    assert math.isnan(ea.cohens_kappa([5, 5, 5], [5, 5, 5]))
    with pytest.raises(ValueError):
        ea.cohens_kappa([1, 2], [1])
    with pytest.raises(ValueError, match="outside"):
        ea.cohens_kappa([3], [1], categories=(1, 2))


def test_cohens_kappa_symmetric() -> None:
    rng = np.random.default_rng(42)
    a, b = rng.integers(1, 8, 60).tolist(), rng.integers(1, 8, 60).tolist()
    assert ea.cohens_kappa(a, b) == pytest.approx(ea.cohens_kappa(b, a))


def test_verify_export_files_uses_newest_log(tmp_path: Path) -> None:
    from src.download_data import sha256_file

    for name, text in ((ea.EXPORT_CSV_NAME, "a,b\n"), (ea.CASES_MD_NAME, "# x\n")):
        (tmp_path / name).write_text(text, encoding="utf-8")
    sha = {n: sha256_file(tmp_path / n) for n in (ea.EXPORT_CSV_NAME, ea.CASES_MD_NAME)}
    old = {"outputs_sha256": dict.fromkeys(sha, "0" * 64)}
    (tmp_path / "20260101_000000_error_analysis_export.json").write_text(json.dumps(old))
    (tmp_path / "20261231_000000_error_analysis_export.json").write_text(
        json.dumps({"outputs_sha256": sha})
    )
    assert ea.verify_export_files(tmp_path) == sha
    (tmp_path / ea.CASES_MD_NAME).write_text("# edited\n", encoding="utf-8")
    with pytest.raises(ValueError, match="differs"):
        ea.verify_export_files(tmp_path)
    (tmp_path / ea.EXPORT_CSV_NAME).unlink()
    with pytest.raises(FileNotFoundError):
        ea.verify_export_files(tmp_path, names=(ea.EXPORT_CSV_NAME,))


# --------------------------------------------------------------------------------------------
# Labeling subset (60 of 120 rows)
# --------------------------------------------------------------------------------------------


def test_draw_groups_sorted_equals_sample_groups_and_subset_uses_draw_order() -> None:
    ids, groups = _ids_groups(60)
    draw = ea.draw_groups(ids, groups, n_per_group=8, seed=42)
    assert {g: sorted(d) for g, d in draw.items()} == ea.sample_groups(ids, groups, 8, 42)
    sub = ea.label_subset(draw, n_per_group=3)
    for g in ea.GROUPS:
        assert sub[g] == sorted(draw[g][:3])
    with pytest.raises(ValueError, match="only 8"):
        ea.label_subset(draw, n_per_group=9)


def _write_subset_inputs(d: Path, n_per_group: int = 6) -> list[str]:
    """Final rank files with 10 queries per group and an export log of a seeded sample."""
    n = 30
    ids = [f"test-{i:06d}" for i in range(n)]
    pattern = {"bm25_fail_minilm_ok": (50, 1), "minilm_fail_bm25_ok": (1, 50),
               "both_fail": (50, 50)}  # fmt: skip
    groups = [ea.GROUPS[i % 3] for i in range(n)]
    ranks = {m: [1] * n for m in ea.RANK_METHODS}
    ranks["bm25_c"] = [pattern[g][0] for g in groups]
    ranks["minilm"] = [pattern[g][1] for g in groups]
    feats = pd.DataFrame({"id": ids, "query_words": 5, "code_lines": 4,
                          "minilm_code_tokens": 10, "unixcoder_code_tokens": 10})  # fmt: skip
    feats.to_csv(d / ea.FEATURES_CSV, index=False)
    for m in ea.RANK_METHODS:
        payload = {"split": "test", "pool_size": "full",
                   "per_query": {"ids": ids, "ranks": ranks[m]}}  # fmt: skip
        (d / ea.RANK_FILES[m]).write_text(json.dumps(payload), encoding="utf-8")
    sample = ea.sample_groups(ids, groups, n_per_group, 42)
    log = {"per_query": {"ids": [i for g in ea.GROUPS for i in sample[g]],
                         "groups": [g for g in ea.GROUPS for _ in sample[g]]}}  # fmt: skip
    (d / "20261209_000000_error_analysis_export.json").write_text(json.dumps(log))
    return log["per_query"]["ids"]


def test_make_label_subset_writes_sheets_and_log(tmp_path: Path) -> None:
    export_ids = _write_subset_inputs(tmp_path)
    old = pd.DataFrame({"row": range(1, 19), "id": export_ids, "group": "x", "label": "",
                        "notes": ""})  # fmt: skip
    for w in ea.LABELERS:
        ea.write_csv_new(old, ea.sheet_path(w, tmp_path))
    out = ea.make_label_subset(tmp_path, n_per_group=6, n_label=2)
    assert out["n_queries"] == 6 and ea.latest_subset_ids(tmp_path) == out["per_query"]["ids"]
    sheet = ea.read_csv_text(ea.sheet_path("toprak", tmp_path))
    assert list(sheet.columns) == list(ea.SHEET_COLUMNS) and len(sheet) == 6
    assert [export_ids[int(r) - 1] for r in sheet["row"]] == sheet["id"].tolist()
    assert all(p in (1, 2) for p in out["per_query"]["draw_position"])
    log = json.loads((tmp_path / "20261209_000000_error_analysis_export.json").read_text())
    rows = ea.export_rows_from_log(log)
    expected = ea.blank_sheet(rows, out["per_query"]["ids"])
    assert sheet.equals(expected.astype(str))


def test_make_label_subset_refuses_filled_sheet(tmp_path: Path) -> None:
    _write_subset_inputs(tmp_path)
    filled = pd.DataFrame({"row": ["1"], "id": ["x"], "group": ["g"], "label": ["3"],
                           "notes": [""]})  # fmt: skip
    ea.write_csv_new(filled, ea.sheet_path("yagmur", tmp_path))
    with pytest.raises(SystemExit, match="already holds"):
        ea.make_label_subset(tmp_path, n_per_group=6, n_label=2)


# --------------------------------------------------------------------------------------------
# Design B: Claude labels + human verification
# --------------------------------------------------------------------------------------------


def _claude_and_rows(n_per_group: int = 4) -> tuple[pd.DataFrame, pd.DataFrame, list[int]]:
    """Synthetic subset (rows, draw positions) and a complete Claude sheet."""
    ids, groups, rows, draw = [], [], [], []
    for gi, g in enumerate(ea.GROUPS):
        for k in range(n_per_group):
            ids.append(f"test-{gi}{k:05d}")
            groups.append(g)
            rows.append(str(gi * 10 + k + 1))
            draw.append(n_per_group - k)  # reversed: draw order != id order
    ref = pd.DataFrame({"row": rows, "id": ids, "group": groups})
    labels = [str(1 + i % 7) for i in range(len(ids))]
    claude = ref.assign(claude_label=labels,
                        claude_reason=[f"reason {i}" for i in range(len(ids))])  # fmt: skip
    return claude, ref, draw


def test_check_claude_sheet_accepts_complete_and_rejects_bad() -> None:
    claude, ref, _ = _claude_and_rows()
    assert ea.check_claude_sheet(claude, ref) == [int(x) for x in claude["claude_label"]]
    bad = claude.copy()
    bad.loc[0, "claude_label"] = ""
    bad.loc[1, "claude_label"] = "8"
    bad.loc[2, "claude_reason"] = " "
    bad.loc[3, "claude_reason"] = "two\nlines"
    with pytest.raises(ValueError) as exc:
        ea.check_claude_sheet(bad, ref)
    msg = str(exc.value)
    assert "empty claude_label" in msg and "invalid label '8'" in msg
    assert msg.count("one non-empty line") == 2
    with pytest.raises(ValueError, match="differs"):
        ea.check_claude_sheet(claude.iloc[::-1].reset_index(drop=True), ref)
    with pytest.raises(ValueError, match="columns"):
        ea.check_claude_sheet(claude.rename(columns={"claude_label": "label"}), ref)


def test_split_for_verifiers_alternates_in_draw_order_per_group() -> None:
    claude, ref, draw = _claude_and_rows(4)
    split = ea.split_for_verifiers(ref["id"].tolist(), ref["group"].tolist(), draw)
    assert set(split) == set(ea.VERIFIERS)
    assert sorted(split["yagmur"] + split["toprak"]) == sorted(ref["id"])
    for g in ea.GROUPS:
        sub = ref[ref["group"] == g].assign(
            draw=[d for d, gg in zip(draw, ref["group"], strict=True) if gg == g]
        )
        in_draw_order = sub.sort_values("draw")["id"].tolist()
        assert [i for i in in_draw_order if i in split["yagmur"]] == in_draw_order[0::2]
        assert [i for i in in_draw_order if i in split["toprak"]] == in_draw_order[1::2]
    for v in ea.VERIFIERS:
        assert split[v] == sorted(split[v]) and len(split[v]) == 6


def test_split_for_verifiers_real_shape_gives_ten_per_group() -> None:
    ids = [f"t-{i:03d}" for i in range(60)]
    groups = [ea.GROUPS[i // 20] for i in range(60)]
    draw = [1 + (7 * i) % 20 for i in range(60)]
    split = ea.split_for_verifiers(ids, groups, draw)
    for v in ea.VERIFIERS:
        assert len(split[v]) == 30
        assert {
            g: sum(groups[ids.index(i)] == g for i in split[v]) for g in ea.GROUPS
        } == dict.fromkeys(ea.GROUPS, 10)


def _filled(claude: pd.DataFrame, ids: list[str]) -> pd.DataFrame:
    sheet = ea.blank_verify_sheet(claude, ids)
    sheet["verdict"] = "agree"
    sheet["final_label"] = sheet["claude_label"]
    return sheet


def test_check_verify_sheet_rules_and_progress() -> None:
    claude, ref, draw = _claude_and_rows()
    ids = ea.split_for_verifiers(ref["id"].tolist(), ref["group"].tolist(), draw)["yagmur"]
    blank = ea.blank_verify_sheet(claude, ids)
    assert list(blank.columns) == list(ea.VERIFY_COLUMNS)
    assert ea.check_verify_sheet(blank, claude, ids, complete=False) == {
        "n_rows": 6, "done": 0, "agree": 0, "change": 0, "partial": 0, "empty": 6}  # fmt: skip
    with pytest.raises(ValueError, match="unfinished"):
        ea.check_verify_sheet(blank, claude, ids, complete=True)

    s = _filled(claude, ids)
    other = str(1 + int(s.loc[1, "claude_label"]) % 7)
    s.loc[1, ["verdict", "final_label", "notes"]] = ["change", other, "query is generic"]
    s.loc[2, ["verdict", "final_label"]] = [" agree ", ""]  # partial
    c = ea.check_verify_sheet(s, claude, ids, complete=False)
    assert c == {"n_rows": 6, "done": 5, "agree": 4, "change": 1, "partial": 1, "empty": 0}
    with pytest.raises(ValueError, match="unfinished rows"):
        ea.check_verify_sheet(s, claude, ids, complete=True)


@pytest.mark.parametrize(
    ("verdict", "final", "note", "match"),
    [
        ("agree", "other", "", "agree needs final_label = claude_label"),
        ("change", "same", "x", "change needs a final_label other than"),
        ("change", "other", " ", "change needs a one-line reason"),
        ("Agree!", "same", "", "verdict"),
        ("agree", "9", "", "final_label"),
    ],
)
def test_check_verify_sheet_rejects_rule_violations(
    verdict: str, final: str, note: str, match: str
) -> None:
    claude, ref, draw = _claude_and_rows()
    ids = ea.split_for_verifiers(ref["id"].tolist(), ref["group"].tolist(), draw)["toprak"]
    s = _filled(claude, ids)
    same = s.loc[0, "claude_label"]
    value = {"same": same, "other": str(1 + int(same) % 7)}.get(final, final)
    s.loc[0, ["verdict", "final_label", "notes"]] = [verdict, value, note]
    with pytest.raises(ValueError, match=match):
        ea.check_verify_sheet(s, claude, ids, complete=False)


def test_check_verify_sheet_rejects_edited_claude_cells_and_wrong_rows() -> None:
    claude, ref, draw = _claude_and_rows()
    split = ea.split_for_verifiers(ref["id"].tolist(), ref["group"].tolist(), draw)
    s = _filled(claude, split["yagmur"])
    s.loc[0, "claude_label"] = str(1 + int(s.loc[0, "claude_label"]) % 7)
    with pytest.raises(ValueError, match="claude_label"):
        ea.check_verify_sheet(s, claude, split["yagmur"], complete=False)
    with pytest.raises(ValueError, match="rows"):
        ea.check_verify_sheet(_filled(claude, split["toprak"]), claude, split["yagmur"], False)


def test_merge_verified_and_agreement() -> None:
    claude, ref, draw = _claude_and_rows()
    split = ea.split_for_verifiers(ref["id"].tolist(), ref["group"].tolist(), draw)
    sheets = {v: _filled(claude, split[v]) for v in ea.VERIFIERS}
    t = sheets["toprak"]
    new = str(1 + int(t.loc[0, "claude_label"]) % 7)
    t.loc[0, ["verdict", "final_label", "notes"]] = ["change", new, "really vocabulary"]
    final = ea.merge_verified(claude, sheets, split)
    assert list(final.columns) == list(ea.FINAL_COLUMNS)
    assert final["id"].tolist() == claude["id"].tolist()
    changed = final[final["verdict"] == "change"]
    assert changed["id"].tolist() == [t.loc[0, "id"]] and changed["verifier"].tolist() == ["toprak"]
    assert changed["final_label"].tolist() == [new]

    a = ea.verification_agreement(final)
    assert a["overall"] == {"n": 12, "agree": 11, "rate": pytest.approx(11 / 12)}
    assert a["per_verifier"]["yagmur"]["agree"] == 6
    assert a["per_verifier"]["toprak"] == {"n": 6, "agree": 5, "rate": pytest.approx(5 / 6)}
    g = final.set_index("id").loc[t.loc[0, "id"], "group"]
    assert a["per_group"][g]["agree"] == 3 and a["per_group"][g]["n"] == 4
    assert a["cohens_kappa_claude_vs_final"] == pytest.approx(
        ea.cohens_kappa(final["claude_label"], final["final_label"])
    )
    assert sum(map(sum, a["confusion_matrix"]["counts"])) == 12

    with pytest.raises(ValueError, match="exactly once"):
        ea.merge_verified(claude, sheets, {"yagmur": split["yagmur"], "toprak": split["yagmur"]})
    incomplete = dict(sheets, yagmur=ea.blank_verify_sheet(claude, split["yagmur"]))
    with pytest.raises(ValueError, match="unfinished"):
        ea.merge_verified(claude, incomplete, split)


def test_make_verify_check_and_merge_end_to_end(tmp_path: Path) -> None:
    claude, ref, draw = _claude_and_rows()
    pq = {"ids": ref["id"].tolist(), "groups": ref["group"].tolist(),
          "rows": [int(r) for r in ref["row"]], "draw_position": draw}  # fmt: skip
    subset = {"per_query": pq}
    (tmp_path / "20261209_000000_error_analysis_label_subset.json").write_text(json.dumps(subset))
    ea.write_csv_new(claude, tmp_path / ea.CLAUDE_SHEET_NAME)
    out = ea.make_verify_sheets(tmp_path)
    assert sum(len(out["assignment"][v]["ids"]) for v in ea.VERIFIERS) == 12
    with pytest.raises(SystemExit, match="refusing"):
        ea.make_verify_sheets(tmp_path)
    assignment = ea.read_assignment(tmp_path)
    claude_back = ea.read_csv_text(tmp_path / ea.CLAUDE_SHEET_NAME)
    for v in ea.VERIFIERS:
        path = ea.verify_sheet_path(v, tmp_path)
        blank = ea.read_csv_text(path)
        assert ea.check_verify_sheet(blank, claude_back, assignment[v], False)["empty"] == 6
        path.unlink()
        ea.write_csv_new(_filled(claude_back, assignment[v]), path)
    result = ea.merge_verify(tmp_path)
    assert result["agreement"]["overall"]["agree"] == 12
    assert result["agreement"]["cohens_kappa_claude_vs_final"] == pytest.approx(1.0)
    assert len(ea.read_csv_text(tmp_path / ea.FINAL_LABELS_NAME)) == 12
    assert len(list(tmp_path.glob("*_error_analysis_verification.json"))) == 1
    with pytest.raises(SystemExit, match="refusing"):
        ea.merge_verify(tmp_path)


def test_verify_sheet_path_rejects_unknown_verifier() -> None:
    with pytest.raises(ValueError, match="unknown verifier"):
        ea.verify_sheet_path("claude")


# --------------------------------------------------------------------------------------------
# Phase 9b analysis
# --------------------------------------------------------------------------------------------


def _final_table() -> tuple[pd.DataFrame, dict[str, int]]:
    """Group 0: labels 2,2,3,3,1 (tie 2/3 -> 2 first); group 1: 5,5,5,6; group 2: 7,4,4."""
    spec = {ea.GROUPS[0]: [2, 3, 2, 3, 1], ea.GROUPS[1]: [6, 5, 5, 5], ea.GROUPS[2]: [7, 4, 4]}
    rows, draw = [], {}
    k = 0
    for g, labels in spec.items():
        for j, lab in enumerate(labels):
            i = f"t-{k:03d}"
            rows.append({"id": i, "group": g, "claude_label": str(lab), "final_label": str(lab)})
            draw[i] = len(labels) - j  # reverse: later rows come first in draw order
            k += 1
    return pd.DataFrame(rows), draw


def test_select_cases_rule_ties_and_draw_order() -> None:
    final, draw = _final_table()
    cases = ea.select_cases(final, draw)
    got = [(c["group"], c["category"], c["count_in_group"], c["id"]) for c in cases]
    assert got == [
        (
            ea.GROUPS[0],
            2,
            2,
            "t-002",
        ),  # 2 and 3 tied at 2 -> lower code first; later row drawn first
        (ea.GROUPS[0], 3, 2, "t-003"),
        (ea.GROUPS[1], 5, 3, "t-008"),
        (ea.GROUPS[1], 6, 1, "t-005"),
        (ea.GROUPS[2], 4, 2, "t-011"),
        (ea.GROUPS[2], 7, 1, "t-009"),
    ]


def test_distribution_markdown_and_figure(tmp_path: Path) -> None:
    final, _ = _final_table()
    dist = ea.category_distribution(final, "final_label")
    md = ea.distribution_markdown(dist)
    assert md.count("\n") == 2 + len(ea.CATEGORY_CODES) + 1
    assert "| 2 | vocabulary_mismatch | 2 (40%) | 0 (0%) | 0 (0%) | 2 (17%) |" in md
    assert md.rstrip().endswith("| | **n** | 5 | 4 | 3 | 12 |")
    path = ea.plot_distribution(dist, tmp_path / "fig.png")
    assert path.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"


def test_case_details_masks_query_and_names_top1() -> None:
    cases = [{"group": ea.GROUPS[2], "category": 4, "id": "t-1"}]
    export = pd.DataFrame({"id": ["t-1"], "query": ["mail me at someone@example.com now"],
                           "rank_bm25_c": ["12"], "rank_minilm": ["30"],
                           "bm25_c_top1_id": ["t-2"], "minilm_top1_id": ["t-3"]})  # fmt: skip
    processed = pd.DataFrame({"id": ["t-1", "t-2", "t-3"], "repo": ["a/x", "b/y", "c/z"],
                              "func_name": ["f", "g", "h"]})  # fmt: skip
    (d,) = ea.case_details(cases, export, processed)
    assert "someone@example.com" not in d["query"]
    assert (d["func_name"], d["repo"], d["rank_bm25_c"], d["rank_minilm"]) == ("f", "a/x", 12, 30)
    assert d["failing_top1"] == {
        "bm25_c": {"id": "t-2", "func_name": "g", "repo": "b/y"},
        "minilm": {"id": "t-3", "func_name": "h", "repo": "c/z"},
    }
