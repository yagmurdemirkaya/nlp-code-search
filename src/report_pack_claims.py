"""Phase 11: numbers quoted in prose documents, checked by :mod:`src.report_pack`.

Each :class:`Claim` names a passage that must occur verbatim in a document and the number printed
there; ``src.report_pack.check_claims`` formats the named fact (a value read from a results file)
at the printed precision and compares. :data:`LOG_ONLY` lists numbers in the pack documents that
no results file records (failed attempts, configuration). :data:`NOTES` explains flagged or
borderline values in docs/report_pack/numbers_check.md.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Claim:
    """A number quoted in a prose document.

    ``quote`` must occur verbatim in ``doc``; ``number`` is the number as printed there; the
    check formats the fact with ``fmt`` (and ``args``) and compares the strings.
    """

    doc: str
    quote: str
    number: str
    fact: str
    fmt: str
    args: tuple[int, ...] = ()
    note: str = ""


def _c(doc: str, quote: str, number: str, fact: str, fmt: str, *args: int, note: str = "") -> Claim:
    return Claim(doc, quote, number, fact, fmt, tuple(args), note)


R, L, C = "README.md", "PROJE_GUNLUGU.md", "CLAUDE.md"
OUT = "docs/report_pack/report_outline_tr.md"
PVA = "docs/report_pack/planned_vs_actual.md"

CLAIMS: list[Claim] = [
    # README.md
    _c(
        R,
        "valid 19,791 and test 19,647 functions",
        "19,791",
        "prep.valid.shared_query.remaining",
        "en_int",
    ),
    _c(
        R,
        "valid 19,791 and test 19,647 functions",
        "19,647",
        "prep.test.shared_query.remaining",
        "en_int",
    ),
    *[
        _c(R, q, n, f"test.full.{m}.{k}", "en_dec", 4)
        for m, q, n, k in [
            ("bm25_a", "| 0.2462 | 0.1853 | 0.3288 | 0.3836 |", "0.2462", "MRR@10"),
            ("bm25_a", "| 0.2462 | 0.1853 | 0.3288 | 0.3836 |", "0.3836", "Recall@10"),
            ("bm25_c", "| 0.4404 | 0.3420 | 0.5733 | 0.6468 |", "0.4404", "MRR@10"),
            ("bm25_c", "| 0.4404 | 0.3420 | 0.5733 | 0.6468 |", "0.6468", "Recall@10"),
            ("minilm", "| 0.5277 | 0.4247 | 0.6653 | 0.7415 |", "0.5277", "MRR@10"),
            ("minilm", "| 0.5277 | 0.4247 | 0.6653 | 0.7415 |", "0.4247", "Recall@1"),
            ("unixcoder", "| 0.5339 | 0.4308 | 0.6716 | 0.7500 |", "0.5339", "MRR@10"),
            ("unixcoder", "| 0.5339 | 0.4308 | 0.6716 | 0.7500 |", "0.7500", "Recall@10"),
            ("hybrid", "| 0.5462 | 0.4226 | 0.7080 | 0.7829 |", "0.5462", "MRR@10"),
            ("hybrid", "| 0.5462 | 0.4226 | 0.7080 | 0.7829 |", "0.7829", "Recall@10"),
        ]
    ],
    _c(
        R,
        "MiniLM − BM25c +0.0873 [+0.0812, +0.0934]",
        "+0.0873",
        "cmp.minilm-bm25_c.diff",
        "en_signed",
        4,
    ),
    _c(
        R,
        "UniXcoder − MiniLM +0.0063 [+0.0004, +0.0123]",
        "+0.0004",
        "cmp.unixcoder-minilm.ci_low",
        "en_signed",
        4,
    ),
    _c(
        R,
        "Hybrid − BM25c +0.1058 [+0.1018, +0.1096]",
        "+0.1058",
        "cmp.hybrid-bm25_c.diff",
        "en_signed",
        4,
    ),
    _c(
        R,
        "Hybrid − MiniLM +0.0185 [+0.0148, +0.0225]",
        "+0.0185",
        "cmp.hybrid-minilm.diff",
        "en_signed",
        4,
    ),
    _c(
        R, "| BM25 (c) | 0.7055 | 0.5804 | 0.4404 |", "0.7055", "test.1k.bm25_c.MRR@10", "en_dec", 4
    ),
    _c(
        R,
        "| UniXcoder | 0.8063 | 0.6769 | 0.5339 |",
        "0.6769",
        "test.5k.unixcoder.MRR@10",
        "en_dec",
        4,
    ),
    _c(R, "| Hybrid (c = 2) | 0.704 | 0.890 |", "0.890", "real.hybrid.Recall@10", "en_dec", 3),
    _c(R, "| UniXcoder | 0.558 | 0.701 |", "0.701", "real.unixcoder.Recall@10", "en_dec", 3),
    _c(
        R,
        "| MiniLM | 0.535 | 0.153 | −0.383 [−0.472, −0.286] |",
        "−0.383",
        "tr.cmp.minilm_tr-minilm_en.MRR@10.diff",
        "en_signed",
        3,
    ),
    _c(
        R,
        "| Multilingual MiniLM (paraphrase-multilingual-MiniLM-L12-v2) | 0.248 | 0.175 |",
        "0.175",
        "tr.multilingual_minilm.tr.MRR@10",
        "en_dec",
        3,
    ),
    _c(
        R,
        "(−0.361\n[−0.457, −0.264])",
        "−0.361",
        "tr.cmp.multilingual_minilm_tr-minilm_en.MRR@10.diff",
        "en_signed",
        3,
    ),
    _c(R, "Cohen's κ (Claude vs final) = 0.895", "0.895", "ea.kappa", "en_dec", 3),
    _c(
        R,
        "(Recall@10 0.815 untruncated\n  vs 0.682 truncated",
        "0.815",
        "trunc.unixcoder.False.unixcoder.Recall@10",
        "en_dec",
        3,
    ),
    _c(
        R,
        "(Recall@10 0.815 untruncated\n  vs 0.682 truncated",
        "0.682",
        "trunc.unixcoder.True.unixcoder.Recall@10",
        "en_dec",
        3,
    ),
    # CLAUDE.md Decisions log
    _c(
        C,
        "Test full pool MRR@10: BM25a 0.2462, BM25c 0.4404, MiniLM 0.5277, UniXcoder 0.5339",
        "0.5339",
        "test.full.unixcoder.MRR@10",
        "en_dec",
        4,
    ),
    _c(
        C,
        "Hybrid (test, full pool, c = 2 from valid): MRR@10 0.5462, R@1 0.4226, R@10 0.7829",
        "0.4226",
        "test.full.hybrid.Recall@1",
        "en_dec",
        4,
    ),
    _c(
        C,
        "nDCG@10 BM25c 0.558, MiniLM 0.680, UniXcoder 0.558, hybrid 0.704",
        "0.680",
        "real.minilm.nDCG@10",
        "en_dec",
        3,
    ),
    _c(
        C,
        "multilingual −0.073 [−0.124, −0.024]",
        "−0.073",
        "tr.cmp.multilingual_minilm_tr-multilingual_minilm_en.MRR@10.diff",
        "en_signed",
        3,
    ),
    _c(C, "Cohen's kappa Claude vs final 0.895", "0.895", "ea.kappa", "en_dec", 3),
    _c(
        C,
        "Final sizes now valid 19,791, test 19,647",
        "19,647",
        "prep.test.shared_query.remaining",
        "en_int",
    ),
    _c(
        C,
        "**MiniLM 128** (MRR@10 0.5317 vs 0.5154 at 256)",
        "0.5317",
        "valid.minilm_128.MRR@10",
        "en_dec",
        4,
    ),
    _c(
        C,
        "**UniXcoder 128** (0.5265 vs 0.5231 at 256)",
        "0.5265",
        "valid.unixcoder_128.MRR@10",
        "en_dec",
        4,
    ),
    _c(
        C, "(valid MRR@10 0.4472; supersedes", "0.4472", "valid.bm25_c_selected.MRR@10", "en_dec", 4
    ),
    _c(
        C,
        "MRR@10 0.5521 (c 2) / 0.5520 (c 10) / 0.5398 (c 60)",
        "0.5520",
        "valid.hybrid_c10.MRR@10",
        "en_dec",
        4,
    ),
    _c(
        C,
        "Python annotation match rate by exact URL: 5.7% (119/2,079)",
        "2,079",
        "real.match.n_python_annotations",
        "en_int",
        note="119 = 74 test + 45 valid (`matched_by_split`); see §4",
    ),
    # PROJE_GUNLUGU.md
    _c(
        L,
        "246 / 205 remain after filtering",
        "246",
        "prep_v1.valid.fallback_after_filters",
        "en_int",
        note="first prepare_data run (rule v1); the current run gives valid 245",
    ),
    _c(
        L,
        "Token overlap (query token types found in code, variant a): 1.000 before stripping, "
        "0.368 (valid) and 0.378 (test) after.",
        "0.378",
        "prep.test.overlap_after",
        "en_dec",
        3,
    ),
    _c(L, "e.g. MiniLM 0.799 → 0.671 → 0.528", "0.671", "test.5k.minilm.MRR@10", "en_dec", 3),
    _c(L, "BM25c 0.706 → 0.580 → 0.440", "0.580", "test.5k.bm25_c.MRR@10", "en_dec", 3),
    _c(
        L,
        "(MiniLM 0.49 → 0.54, UniXcoder 0.46 → 0.59",
        "0.59",
        "bucket.query_words.3.unixcoder.MRR@10",
        "en_dec",
        2,
    ),
    _c(
        L,
        "(2–6 lines: 0.63 vs MiniLM 0.54)",
        "0.63",
        "bucket.code_lines.0.unixcoder.MRR@10",
        "en_dec",
        2,
    ),
    _c(L, "(20+ lines: 0.41 vs 0.49)", "0.41", "bucket.code_lines.3.unixcoder.MRR@10", "en_dec", 2),
    _c(L, "MiniLM 49.0%, UniXcoder 48.5%", "49.0", "trunc.minilm.True.share", "pct_en"),
    _c(L, "MiniLM 49.0%, UniXcoder 48.5%", "48.5", "trunc.unixcoder.True.share", "pct_en"),
    _c(L, "MiniLM 0.754 vs 0.729", "0.729", "trunc.minilm.True.minilm.Recall@10", "en_dec", 3),
    _c(
        L,
        "BM25c (control, never truncated) 0.638 vs 0.656",
        "0.638",
        "trunc.unixcoder.False.bm25_c.Recall@10",
        "en_dec",
        3,
    ),
    _c(
        L,
        "nDCG@10 / Recall@10: BM25c 0.558 / 0.670, MiniLM 0.680 / 0.838",
        "0.838",
        "real.minilm.Recall@10",
        "en_dec",
        3,
    ),
    _c(
        L,
        "Only 3–4.3 of each top 10 are judged",
        "3",
        "real.unixcoder.mean_judged_in_top10",
        "en_dec",
        0,
        note="lowest mean is 2.97 (UniXcoder), printed as 3",
    ),
    _c(
        L,
        "Only 3–4.3 of each top 10 are judged",
        "4.3",
        "real.hybrid.mean_judged_in_top10",
        "en_dec",
        1,
    ),
    _c(L, "1,109/2,079 (53.3%)", "1,109", "real.match.n_annotations_matched_url", "en_int"),
    _c(
        L,
        "14 TR queries have no in-vocabulary BM25 term",
        "14",
        "tr.terms.tr_queries_with_0_terms",
        "en_int",
    ),
    _c(
        L,
        "Agreement with Claude's pre-labels: **55/60 = 91.7%**",
        "55",
        "ea.agree.overall.agree",
        "en_int",
    ),
    _c(
        L,
        "By group: BM25 fails 20/20, MiniLM fails 19/20, both fail 16/20",
        "16",
        "ea.agree.both_fail.agree",
        "en_int",
    ),
    _c(
        L,
        "BM25 fails / MiniLM succeeds 3,461",
        "3,461",
        "ea.eligible.bm25_fail_minilm_ok",
        "en_int",
    ),
    _c(L, "both fail 3,479", "3,479", "ea.eligible.both_fail", "en_int"),
]

DIS_ = "docs/report_pack/ai_disclosure_tr.md"

CLAIMS += [
    # report_outline_tr.md
    _c(OUT, "(ham 23.107 / 22.176 → son 19.791 / 19.647)", "23.107", "prep.valid.input", "tr_int"),
    _c(OUT, "(ham 23.107 / 22.176 → son 19.791 / 19.647)", "22.176", "prep.test.input", "tr_int"),
    _c(
        OUT,
        "(ham 23.107 / 22.176 → son 19.791 / 19.647)",
        "19.791",
        "prep.valid.shared_query.remaining",
        "tr_int",
    ),
    _c(
        OUT,
        "(ham 23.107 / 22.176 → son 19.791 / 19.647)",
        "19.647",
        "prep.test.shared_query.remaining",
        "tr_int",
    ),
    _c(
        OUT,
        "silmeden önce 1,000, sonra valid 0,368 / test 0,378",
        "1,000",
        "prep.valid.overlap_before",
        "tr_dec",
        3,
    ),
    _c(
        OUT,
        "silmeden önce 1,000, sonra valid 0,368 / test 0,378",
        "0,368",
        "prep.valid.overlap_after",
        "tr_dec",
        3,
    ),
    _c(
        OUT,
        "silmeden önce 1,000, sonra valid 0,368 / test 0,378",
        "0,378",
        "prep.test.overlap_after",
        "tr_dec",
        3,
    ),
    _c(OUT, "tekrar eden 7 / 13 fonksiyon", "7", "prep.valid.contains_query_after", "tr_int"),
    _c(OUT, "tekrar eden 7 / 13 fonksiyon", "13", "prep.test.contains_query_after", "tr_int"),
    *[
        _c(OUT, q, n, f"test.full.{m}.MRR@10", "tr_dec", 4)
        for q, n, m in [
            ("MRR@10: BM25 (a) 0,2462;", "0,2462", "bm25_a"),
            ("BM25 (c) 0,4404; MiniLM", "0,4404", "bm25_c"),
            ("MiniLM 0,5277; UniXcoder", "0,5277", "minilm"),
            ("UniXcoder 0,5339; hibrit", "0,5339", "unixcoder"),
            ("hibrit 0,5462.", "0,5462", "hybrid"),
        ]
    ],
    _c(
        OUT,
        "ΔMRR@10 +0,0873 [+0,0812; +0,0934]",
        "+0,0873",
        "cmp.minilm-bm25_c.diff",
        "tr_signed",
        4,
    ),
    _c(
        OUT,
        "ΔMRR@10 +0,0873 [+0,0812; +0,0934]",
        "+0,0812",
        "cmp.minilm-bm25_c.ci_low",
        "tr_signed",
        4,
    ),
    _c(
        OUT,
        "ΔMRR@10 +0,0873 [+0,0812; +0,0934]",
        "+0,0934",
        "cmp.minilm-bm25_c.ci_high",
        "tr_signed",
        4,
    ),
    _c(OUT, "(+0,0063 [+0,0004; +0,0123])", "+0,0063", "cmp.unixcoder-minilm.diff", "tr_signed", 4),
    _c(
        OUT,
        "(+0,0063 [+0,0004; +0,0123])",
        "+0,0004",
        "cmp.unixcoder-minilm.ci_low",
        "tr_signed",
        4,
    ),
    _c(
        OUT,
        "(+0,0063 [+0,0004; +0,0123])",
        "+0,0123",
        "cmp.unixcoder-minilm.ci_high",
        "tr_signed",
        4,
    ),
    _c(OUT, "(0,4226 ve 0,4247)", "0,4226", "test.full.hybrid.Recall@1", "tr_dec", 4),
    _c(OUT, "(0,4226 ve 0,4247)", "0,4247", "test.full.minilm.Recall@1", "tr_dec", 4),
    _c(OUT, "MRR@10 0,2462 → 0,4404", "0,2462", "test.full.bm25_a.MRR@10", "tr_dec", 4),
    _c(OUT, "MRR@10 0,2462 → 0,4404", "0,4404", "test.full.bm25_c.MRR@10", "tr_dec", 4),
    _c(
        OUT,
        "Recall@10 kesilmeyen belgelerde 0,815, kesilenlerde 0,682",
        "0,815",
        "trunc.unixcoder.False.unixcoder.Recall@10",
        "tr_dec",
        3,
    ),
    _c(
        OUT,
        "Recall@10 kesilmeyen belgelerde 0,815, kesilenlerde 0,682",
        "0,682",
        "trunc.unixcoder.True.unixcoder.Recall@10",
        "tr_dec",
        3,
    ),
    _c(
        OUT,
        "hibrit 0,704, MiniLM 0,680, BM25 (c) ve UniXcoder 0,558",
        "0,704",
        "real.hybrid.nDCG@10",
        "tr_dec",
        3,
    ),
    _c(
        OUT,
        "hibrit 0,704, MiniLM 0,680, BM25 (c) ve UniXcoder 0,558",
        "0,680",
        "real.minilm.nDCG@10",
        "tr_dec",
        3,
    ),
    _c(
        OUT,
        "hibrit 0,704, MiniLM 0,680, BM25 (c) ve UniXcoder 0,558",
        "0,558",
        "real.bm25_c.nDCG@10",
        "tr_dec",
        3,
    ),
    _c(
        OUT,
        "hibrit 0,704, MiniLM 0,680, BM25 (c) ve UniXcoder 0,558",
        "0,558",
        "real.unixcoder.nDCG@10",
        "tr_dec",
        3,
        note="same printed value as BM25 (c)",
    ),
    _c(
        OUT,
        "(ΔnDCG@10 −0,122 [−0,175; −0,072])",
        "−0,122",
        "real.cmp.unixcoder-minilm.nDCG@10.diff",
        "tr_signed",
        3,
    ),
    _c(
        OUT,
        "(ΔnDCG@10 −0,122 [−0,175; −0,072])",
        "−0,175",
        "real.cmp.unixcoder-minilm.nDCG@10.ci_low",
        "tr_signed",
        3,
    ),
    _c(
        OUT,
        "(ΔnDCG@10 −0,122 [−0,175; −0,072])",
        "−0,072",
        "real.cmp.unixcoder-minilm.nDCG@10.ci_high",
        "tr_signed",
        3,
    ),
    _c(OUT, "etiket eşleşmesi %53,3", "%53,3", "real.match.annotation_match_rate", "tr_pct", 1),
    _c(
        OUT,
        "sözcük uyuşmazlığı baskın (14/20)",
        "14",
        "ea.dist.bm25_fail_minilm_ok.2.count",
        "tr_int",
    ),
    _c(OUT, '"eşdeğer fonksiyon döndü" (6/20)', "6", "ea.dist.both_fail.3.count", "tr_int"),
    _c(OUT, "ortanca 4 ve 9 sözcük", "4", "real.len.real_median", "tr_dec", 0),
    _c(OUT, "ortanca 4 ve 9 sözcük", "9", "real.len.docstring_test_median", "tr_dec", 0),
    _c(OUT, "100 satırın 94'ü taslakla aynı", "94", "tr.unedited", "tr_int"),
    _c(OUT, "Yalnız eşleşen 461 satır tutuldu", "461", "real.pool.extra_train", "tr_int"),
    # planned_vs_actual.md
    _c(
        PVA,
        "testte 19.647 fonksiyonun her biri sorgu",
        "19.647",
        "prep.test.shared_query.remaining",
        "tr_int",
    ),
    _c(
        PVA,
        "Ayrıştırılamayan kod beklenenden az: valid %1,26, test %1,03",
        "%1,26",
        "stats.valid.parse_fail_share",
        "tr_pct",
        2,
    ),
    _c(
        PVA,
        "Ayrıştırılamayan kod beklenenden az: valid %1,26, test %1,03",
        "%1,03",
        "stats.test.parse_fail_share",
        "tr_pct",
        2,
    ),
    _c(PVA, "İç içe havuzlar 1.000 ⊂ 5.000 ⊂ 19.647", "1.000", "test.1k.minilm.n", "tr_int"),
    _c(PVA, "İç içe havuzlar 1.000 ⊂ 5.000 ⊂ 19.647", "5.000", "test.5k.minilm.n", "tr_int"),
    _c(PVA, "İç içe havuzlar 1.000 ⊂ 5.000 ⊂ 19.647", "19.647", "test.full.minilm.n", "tr_int"),
    _c(
        PVA, "ilgili fonksiyonların 222'si train bölümünden", "222", "real.relevant_train", "tr_int"
    ),
    _c(
        PVA,
        "valid + test ile 119 / 2.079 satır (%5,7)",
        "119",
        "real.match.valid_plus_test",
        "tr_int",
    ),
    _c(
        PVA,
        "valid + test ile 119 / 2.079 satır (%5,7)",
        "2.079",
        "real.match.n_python_annotations",
        "tr_int",
    ),
    _c(
        PVA,
        "valid + test ile 119 / 2.079 satır (%5,7)",
        "%5,7",
        "real.match.valid_plus_test_rate",
        "tr_pct",
        1,
    ),
    _c(
        PVA,
        "train araması ile 1.109 / 2.079 (%53,3)",
        "1.109",
        "real.match.n_annotations_matched_url",
        "tr_int",
    ),
    _c(
        PVA,
        "train araması ile 1.109 / 2.079 (%53,3)",
        "%53,3",
        "real.match.annotation_match_rate",
        "tr_pct",
        1,
    ),
    _c(PVA, "3 grup × 40 = 120 örnek", "40", "ea.n_per_group_exported", "tr_int"),
    _c(PVA, "3 grup × 40 = 120 örnek", "120", "ea.n_exported", "tr_int"),
    _c(
        PVA,
        "Ayrıştırma düzeltildi, 462'ye indi",
        "462",
        "prep.valid.empty_or_unusable.removed",
        "tr_int",
    ),
    _c(PVA, "gövdesinin ortasında olan 21 / 22 satır", "21", "prep.valid.ast_none", "tr_int"),
    _c(PVA, "gövdesinin ortasında olan 21 / 22 satır", "22", "prep.test.ast_none", "tr_int"),
    _c(
        PVA,
        "yalnız etiketli URL'lerle eşleşen 461 satır tutuldu",
        "461",
        "real.pool.extra_train",
        "tr_int",
    ),
    _c(PVA, "Yağmur 1–50 (değişiklik yok)", "50", "tr.unedited_1_50", "tr_int"),
    _c(PVA, "Toprak 51–100 (6 satır değişti)", "6", "tr.changed_51_100", "tr_int"),
    _c(PVA, "100 satırın 94'ü taslakla aynı", "94", "tr.unedited", "tr_int"),
    _c(PVA, "uyum 55/60, kappa 0,895", "55", "ea.agree.overall.agree", "tr_int"),
    _c(PVA, "uyum 55/60, kappa 0,895", "60", "ea.agree.overall.n", "tr_int"),
    _c(PVA, "uyum 55/60, kappa 0,895", "0,895", "ea.kappa", "tr_dec", 3),
    # ai_disclosure_tr.md
    _c(
        DIS_,
        "100 satırın 94'ü taslakla aynı kaldı, 6'sı değiştirildi",
        "94",
        "tr.unedited",
        "tr_int",
    ),
    _c(
        DIS_,
        "100 satırın 94'ü taslakla aynı kaldı, 6'sı değiştirildi",
        "6",
        "tr.changed_51_100",
        "tr_int",
        note="all 6 changes are in rows 51-100",
    ),
    _c(DIS_, "uyumu 55/60, Cohen's kappa 0,895", "55", "ea.agree.overall.agree", "tr_int"),
    _c(DIS_, "uyumu 55/60, Cohen's kappa 0,895", "0,895", "ea.kappa", "tr_dec", 3),
]

IDX = "docs/report_pack/README.md"
CLAIMS += [
    # Draft captions in the generated index (tables and figures)
    _c(IDX, "tam havuz (19.791 sorgu). Seçim kuralı", "19.791", "valid.minilm_128.n", "tr_int"),
    _c(IDX, "tam havuz (19.647 sorgu ve aday)", "19.647", "test.full.minilm.n", "tr_int"),
    _c(IDX, "iç içe havuzlar 1.000 ⊂ 5.000 ⊂ 19.647", "1.000", "test.1k.minilm.n", "tr_int"),
    _c(IDX, "iç içe havuzlar 1.000 ⊂ 5.000 ⊂ 19.647", "5.000", "test.5k.minilm.n", "tr_int"),
    _c(IDX, "iç içe havuzlar 1.000 ⊂ 5.000 ⊂ 19.647", "19.647", "test.full.minilm.n", "tr_int"),
    _c(IDX, "n = 95 (nDCG@10) ve 88 (Recall@10)", "95", "real.n_queries_evaluated", "tr_int"),
    _c(IDX, "n = 95 (nDCG@10) ve 88 (Recall@10)", "88", "real.n_queries_recall", "tr_int"),
    _c(IDX, "(test, tam havuz 19.647 aday; aynı 100 sorgu", "19.647", "tr.n_candidates", "tr_int"),
    _c(IDX, "(test, tam havuz 19.647 aday; aynı 100 sorgu", "100", "tr.n_queries", "tr_int"),
    _c(IDX, "60 başarısızlık örneğinin (grup başına 20)", "60", "ea.agree.overall.n", "tr_int"),
    _c(IDX, "60 başarısızlık örneğinin (grup başına 20)", "20", "ea.agree.both_fail.n", "tr_int"),
    _c(
        IDX,
        "Test bölümü, tam havuz (19.647 sorgu): beş yöntemin",
        "19.647",
        "test.full.minilm.n",
        "tr_int",
    ),
    _c(IDX, "nDCG@10 (n = 95) ve Recall@10 (n = 88)", "95", "real.n_queries_evaluated", "tr_int"),
    _c(
        IDX,
        "etiketlerin yalnız %53,3'ü bir fonksiyonla eşleşti",
        "%53,3",
        "real.match.annotation_match_rate",
        "tr_pct",
        1,
    ),
    _c(
        IDX,
        "valid, tam havuz 19.791 fonksiyon; MacBook Air",
        "19.791",
        "valid.minilm_128.n",
        "tr_int",
    ),
]


# Phase 12 translate-then-search (README, CLAUDE.md, PROJE_GUNLUGU.md)
_P12_ROWS = [  # (method, README row prefix, tr2en MRR@10 3 dp, diff, ci_low, ci_high, gap)
    ("bm25_c", "| BM25 (c) | 0.341 | 0.166 | ", "0.261", "+0.095", "+0.030", "+0.165", "0.54"),
    ("minilm", "| MiniLM | 0.535 | 0.153 | ", "0.448", "+0.295", "+0.211", "+0.378", "0.77"),
    ("unixcoder", "| UniXcoder | 0.507 | 0.084 | ", "0.377", "+0.292", "+0.224", "+0.370", "0.69"),
    ("hybrid", "| Hybrid (RRF) | 0.507 | 0.193 | ", "0.383", "+0.191", "+0.111", "+0.263", "0.61"),
]
for _m, _pre, _x, _d, _lo, _hi, _g in _P12_ROWS:
    _row = f"{_pre}{_x} | {_d} [{_lo}, {_hi}] | {_g} |"
    _cmp = f"tts.cmp.{_m}_tr2en-{_m}_tr.MRR@10"
    CLAIMS += [
        _c(R, _row, _x, f"tts.{_m}.tr2en.MRR@10", "en_dec", 3),
        _c(R, _row, _d, f"{_cmp}.diff", "en_signed", 3),
        _c(R, _row, _lo, f"{_cmp}.ci_low", "en_signed", 3),
        _c(R, _row, _hi, f"{_cmp}.ci_high", "en_signed", 3),
        _c(R, _row, _g, f"tts.gap.{_m}.MRR@10", "en_dec", 2),
    ]
    for _doc in (C, L):
        _q = f"{_d} [{_lo}, {_hi}]"
        CLAIMS.append(_c(_doc, _q, _d, f"{_cmp}.diff", "en_signed", 3))
_BEST = "tts.cmp.minilm_tr2en-multilingual_minilm_tr.MRR@10"
CLAIMS += [
    _c(R, "Turkish by +0.273 MRR@10 [+0.187, +0.357]", "+0.273", f"{_BEST}.diff", "en_signed", 3),
    _c(
        R, "Turkish by +0.273 MRR@10 [+0.187, +0.357]", "+0.187", f"{_BEST}.ci_low", "en_signed", 3
    ),  # fmt: skip
    _c(
        R, "Turkish by +0.273 MRR@10 [+0.187, +0.357]", "+0.357", f"{_BEST}.ci_high", "en_signed", 3
    ),  # fmt: skip
    _c(
        R,
        "(mean Jaccard with the English query 0.46, vs 0.12",
        "0.46",
        "tts.jaccard.tr2en_vs_en.mean",
        "en_dec",
        2,
    ),  # fmt: skip
    _c(
        R,
        "(mean Jaccard with the English query 0.46, vs 0.12",
        "0.12",
        "tts.jaccard.tr_vs_en.mean",
        "en_dec",
        2,
    ),  # fmt: skip
    *[
        _c(_doc, q, n, fact, "en_dec", 4)
        for _doc in (C, L)
        for q, n, fact in [
            ("BM25c 0.3408 / 0.1657 / 0.2608", "0.2608", "tts.bm25_c.tr2en.MRR@10"),
            ("MiniLM 0.5353 / 0.1525 / 0.4475", "0.4475", "tts.minilm.tr2en.MRR@10"),
            ("UniXcoder 0.5070 / 0.0841 / 0.3766", "0.3766", "tts.unixcoder.tr2en.MRR@10"),
            ("hybrid 0.5070 / 0.1929 / 0.3835", "0.3835", "tts.hybrid.tr2en.MRR@10"),
            ("hybrid 0.5070 / 0.1929 / 0.3835", "0.1929", "tts.hybrid.tr.MRR@10"),
        ]
        if not (_doc == L and q.startswith("BM25c"))
    ],
    _c(L, "BM25 c 0.3408 / 0.1657 / 0.2608", "0.2608", "tts.bm25_c.tr2en.MRR@10", "en_dec", 4),
    _c(
        C,
        "Gap closed (MRR@10): 0.54 / 0.77 / 0.69 / 0.61",
        "0.77",
        "tts.gap.minilm.MRR@10",
        "en_dec",
        2,
    ),  # fmt: skip
    _c(
        L,
        "Gap closed (MRR@10): 0.54, 0.77, 0.69, 0.61",
        "0.61",
        "tts.gap.hybrid.MRR@10",
        "en_dec",
        2,
    ),  # fmt: skip
    _c(
        L, "+0.273 [+0.187, +0.357], McNemar p = 5.6e-9", "+0.273", f"{_BEST}.diff", "en_signed", 3
    ),  # fmt: skip
    _c(
        L,
        "79 queries keep English terms (138 terms); 114 survive; 20 queries",
        "20",
        "tts.terms.n_queries_with_lost_or_altered_term",
        "en_int",
    ),  # fmt: skip
    _c(
        L,
        "79 queries keep English terms (138 terms); 114 survive; 20 queries",
        "114",
        "tts.terms.n_terms_surviving",
        "en_int",
    ),  # fmt: skip
    _c(
        L,
        "mean Jaccard with `query_en` 0.46 after translation vs 0.12",
        "0.46",
        "tts.jaccard.tr2en_vs_en.mean",
        "en_dec",
        2,
    ),  # fmt: skip
]

LOG_ONLY: list[tuple[str, str, str]] = [
    (
        "docs/report_pack/planned_vs_actual.md",
        "D1: 0,3059 ve 0,6729",
        "PROJE_GUNLUGU.md Phase 1 (bm25s cross-check on the textbook corpus); "
        "tests/test_textbook.py",
    ),
    (
        "docs/report_pack/planned_vs_actual.md",
        "5.359",
        "PROJE_GUNLUGU.md Phase 2 (faulty first Python-2 marker run; its output was deleted)",
    ),
    (
        "docs/report_pack/planned_vs_actual.md",
        "950",
        "PROJE_GUNLUGU.md Phase 3 (first dry run, before the fix; no results file kept)",
    ),
    (
        "docs/report_pack/planned_vs_actual.md",
        "30 uyarı",
        "PROJE_GUNLUGU.md Phase 10; docs/audit.md (pip-audit output, not a results file)",
    ),
    (
        "docs/report_pack/references.md",
        "1.151.414 çift",
        "docs/model_notes.md (all-MiniLM-L6-v2 model card, Code Search row)",
    ),
    (
        "docs/report_pack/planned_vs_actual.md",
        "13 maddelik",
        "CLAUDE.md §5 (count of security rules)",
    ),
    (
        "docs/report_pack/planned_vs_actual.md, report_outline_tr.md",
        "%15, 1.000 yeniden örnekleme, "
        "tohum 42, 128 / 256 / 512 token, c ∈ {2; 10; 60}, derinlik 100, k1/b values",
        "configuration constants (CLAUDE.md §3, Decisions log); also stored in the results files' "
        "params",
    ),
]

NOTES = [
    "- **Fallback count in the Phase 3 log (246 / 205).** The Phase 3 entry of PROJE_GUNLUGU.md "
    "gives the number of regex-fallback functions left after filtering as 246 (valid) / 205 "
    "(test). That matches the first prepare_data run "
    "(`results/20261105_234634_prepare_data.json`, language rule v1). The current run "
    "(`results/20261105_235821_prepare_data.json`, after the language-filter refinement) "
    "gives **245** / 205. The log entry is append-only and was correct when written; the "
    "report must use 245 / 205 if it quotes this number. Not a mismatch, but a superseded "
    "value.",
    "- **Real-query match rate without train (5.7%, 119/2,079).** The Decisions log and the "
    "Phase 7 log quote 119/2,079 = 5.7% for URL matches in valid + test. The results file "
    "stores `matched_by_split` = 74 test + 45 valid = 119 (so 5.7% is correct) and, in "
    "addition, `n_annotations_matched_processed` = 107 (5.1%): matched rows whose function "
    "also survived the data filters. Table 8 shows the per-split counts and the 107; if the "
    "report quotes a rate without train, it should say which of the two definitions it uses.",
    '- **Mean judged results in the top 10 ("3–4.3").** The lowest method mean is 2.97 '
    '(UniXcoder), printed as "3" in the log; fine at that precision.',
    "- **Timing.** The test run was on a different machine (Windows, CPU only), so Table 16 "
    "uses the valid timings measured on the MacBook (Phases 4–5); BM25 single-query timing "
    "was measured with tokenization (c) at k1 = 1.2, b = 0.75 (timing does not depend on "
    "k1/b).",
]
