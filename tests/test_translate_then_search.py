"""Phase 12 translate-then-search: diagnostics, gap closed, examples, comparisons, test guard."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

import src.translate_then_search as tts


def test_diag_tokens_drops_turkish_suffixes_and_casefolds() -> None:
    assert tts.diag_tokens("JSON'dan key’in değerini OKU") == {"json", "key", "değerini", "oku"}
    assert tts.diag_tokens("İstanbul file's") == {"istanbul", "file"}
    assert tts.diag_tokens("read_file v2") == {"read_file", "v2"}
    assert tts.diag_tokens("") == set()


def test_jaccard_hand_example() -> None:
    # {read, a, json, file} vs {read, json, into, dict}: 2 shared / 6 in the union
    assert tts.jaccard("Read a JSON file", "read json into dict") == pytest.approx(2 / 6)
    assert tts.jaccard("same words", "Same words.") == 1.0
    assert tts.jaccard("", "") == 1.0
    assert tts.jaccard("a", "b") == 0.0


def test_term_preservation() -> None:
    tr = "JSON dosyasını oku ve dict'e çevir"
    en = "Read a JSON file into a dict"
    res = tts.term_preservation(tr, en, "Read the JSON file and convert it to a dictionary")
    assert res["kept"] == ["dict", "json"]
    assert res["lost"] == ["dict"]  # "dictionary" is an altered term
    assert res["share"] == pytest.approx(0.5)
    none = tts.term_preservation("dosyayı oku", "read the file", "read the file")
    assert none == {"kept": [], "lost": [], "share": None}


def test_gap_closed_formula() -> None:
    # en 0.5, tr 0.1, tr2en 0.3 -> (0.3 - 0.1) / (0.5 - 0.1) = 0.5
    assert tts.gap_closed(0.5, 0.1, 0.3) == pytest.approx(0.5)
    assert tts.gap_closed(0.5, 0.1, 0.5) == pytest.approx(1.0)
    assert tts.gap_closed(0.5, 0.1, 0.6) == pytest.approx(1.25)
    assert tts.gap_closed(0.5, 0.1, 0.0) == pytest.approx(-0.25)
    assert tts.gap_closed(0.2, 0.2, 0.3) is None
    assert tts.gap_closed(0.1, 0.2, 0.3) is None


def test_best_method_ties_go_to_method_order() -> None:
    assert (
        tts.best_method({"bm25_c": 0.2, "minilm": 0.5, "unixcoder": 0.4, "hybrid": 0.5}) == "minilm"
    )
    assert (
        tts.best_method({"bm25_c": 0.1, "minilm": 0.2, "unixcoder": 0.2, "hybrid": 0.6}) == "hybrid"
    )


def test_select_examples_order_ties_and_short_lists() -> None:
    ids = ["test-000005", "test-000001", "test-000003", "test-000002", "test-000004"]
    tr = np.array([10, 50, 50, 7, 3])
    tr2en = np.array([1, 41, 41, 7, 9])  # deltas: 9, 9, 9, 0, -6
    up, down = tts.select_examples(ids, tr, tr2en, k=2)
    assert up == [1, 2]  # three ties at +9 -> lower ids first
    assert down == [4]  # only one drop
    assert tts.select_examples(ids, tr, tr, k=5) == ([], [])


def test_compare_bootstrap_and_mcnemar() -> None:
    a = np.array([1, 1, 2, 20, 1, 30])
    b = np.array([5, 20, 2, 20, 30, 1])
    res = tts.compare(a, b)
    want = np.mean(1 / a * (a <= 10) - 1 / b * (b <= 10))
    assert res["MRR@10"]["diff"] == pytest.approx(want)
    assert res["MRR@10"]["ci_low"] <= res["MRR@10"]["diff"] <= res["MRR@10"]["ci_high"]
    assert set(res) == {"MRR@10", "Recall@1", "Recall@5", "Recall@10", "mcnemar_hit@10"}
    assert res["mcnemar_hit@10"]["a_only"] == 2 and res["mcnemar_hit@10"]["b_only"] == 1
    assert res["mcnemar_hit@10"]["p_value"] == pytest.approx(1.0)


def test_diagnostics_summary() -> None:
    qdf = pd.DataFrame({"id": ["q1", "q2"],
                        "query_en": ["read a json file", "sort the list"],
                        "query_tr": ["json dosyasını oku", "listeyi sırala"],
                        "query_tr2en": ["read the json file", "sort the list"]})  # fmt: skip
    summary, rows = tts.diagnostics(qdf)
    tp = summary["term_preservation"]
    assert tp["n_queries_with_kept_terms"] == 1 and tp["mean_share_surviving"] == 1.0
    assert tp["n_queries_with_lost_or_altered_term"] == 0
    assert summary["jaccard_tr2en_vs_en"]["n_equal_1"] == 1
    assert rows["jaccard_tr2en_en"].tolist() == pytest.approx([3 / 5, 1.0])


def test_runner_refuses_without_final_test_run() -> None:
    with pytest.raises(SystemExit, match="FINAL TEST RUN"):
        tts.main([])


def test_translations_file_is_never_overwritten(tmp_path, monkeypatch) -> None:
    existing = tmp_path / "translations_tr_en.csv"
    existing.write_text("id\n", encoding="utf-8")
    monkeypatch.setattr(tts, "TRANSLATIONS_CSV", existing)
    with pytest.raises(FileExistsError):
        tts.translate_queries(pd.DataFrame({"id": ["x"], "query_tr": ["a"], "query_en": ["a"]}))
    assert existing.read_text(encoding="utf-8") == "id\n"
