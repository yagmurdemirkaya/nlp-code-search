"""Tests for src/prepare_data.py on synthetic strings (no data files needed)."""

import ast

import pandas as pd
import pytest

from src import prepare_data as pd_

# --------------------------------------------------------------------------------------------
# Rule 1: query extraction
# --------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("docstring", "query"),
    [
        ("Read a json file into a dict.", "Read a json file into a dict."),
        ("Read a file\n    into a dict.\n\n    More text.", "Read a file into a dict."),
        (
            'r"""Return a file list in a folder.\n\n    Parameters',
            "Return a file list in a folder.",
        ),
        ('u"Short text here"', "Short text here"),
        ("Read a file.\n:param path: the path\n:returns: dict", "Read a file."),
        ("Read a file.\n    Args:\n        path: the path", "Read a file."),
        ("Read a file.\nReturns: a dict", "Read a file."),
        ("Read a file.\n    Parameters\n    ----------\n    path : str", "Read a file."),
        ("Read a file.\n    Notes\n    -----\n    x", "Read a file."),
        ("Read a file.\n@param path: the path", "Read a file."),
        ("Add two numbers.\n>>> add(1, 2)\n3", "Add two numbers."),
        ("!\r\n    @brief Returns data sample.\r\n    @details More.", "Returns data sample."),
        (
            ":func:`relu6` can be used through its shortcut.",
            ":func:`relu6` can be used through its shortcut.",
        ),
        (":param x: the value", ""),
        ("Parameters\n----------\nx : int", ""),
        ("", ""),
    ],
)
def test_extract_query(docstring: str, query: str) -> None:
    assert pd_.extract_query(docstring) == query


def test_extract_query_none() -> None:
    assert pd_.extract_query(None) == ""


# --------------------------------------------------------------------------------------------
# Rule 2: docstring removal
# --------------------------------------------------------------------------------------------


def _fn_docstring(code: str) -> str | None:
    tree = ast.parse(code)
    return ast.get_docstring(pd_.target_function(tree))


def test_strip_ast_basic() -> None:
    code = 'def f(x):\n    """Read a file.\n\n    More.\n    """\n    return x\n'
    res = pd_.strip_docstring(code)
    assert res.method == "ast" and res.n_removed == 1
    assert res.code == "def f(x):\n    return x\n"


def test_strip_ast_docstring_only_body_gets_pass() -> None:
    res = pd_.strip_docstring('def f():\n    """Abstract."""\n')
    assert res.code == "def f():\n    pass\n"
    assert _fn_docstring(res.code) is None


def test_strip_ast_inline_and_non_ascii_offsets() -> None:
    # ast col offsets are UTF-8 bytes; the non-ASCII default must not shift the cut.
    res = pd_.strip_docstring('def f(x="é"): "Doc."\n')
    assert res.code == 'def f(x="é"): pass\n'
    res = pd_.strip_docstring('def f(x="ü"):\n    "Doc ü."; return x\n')
    assert res.code == 'def f(x="ü"):\n    return x\n'


def test_strip_ast_keeps_nested_and_decorators() -> None:
    code = (
        "@decorator\nasync def outer(self):\n    '''Outer doc.'''\n"
        "    def inner():\n        '''Inner doc.'''\n    return inner\n"
    )
    res = pd_.strip_docstring(code)
    assert "Outer doc." not in res.code
    assert "Inner doc." in res.code  # only the record's own docstring is removed
    assert res.code.startswith("@decorator\nasync def outer(self):\n    def inner")


def test_strip_ast_removes_following_bare_string() -> None:
    code = 'def f():\n    """Doc."""\n    """Second string."""\n    return 1\n'
    res = pd_.strip_docstring(code)
    assert res.n_removed == 2 and res.code == "def f():\n    return 1\n"
    assert pd_.has_docstring_node(res.code) is False


def test_strip_ast_none() -> None:
    res = pd_.strip_docstring("def f():\n    x = 1\n    '''Not a docstring.'''\n")
    assert res.method == "ast_none" and "Not a docstring." in res.code


def test_strip_regex_fallback_python2() -> None:
    code = 'def f(a, b=\'x:)\', *args):\n    """Print it.\n\n    Long."""\n    print "hi"\n'
    res = pd_.strip_docstring(code)
    assert res.method == "regex"
    assert res.code == "def f(a, b='x:)', *args):\n    print \"hi\"\n"


def test_strip_regex_fallback_variants() -> None:
    multi = "def f(a,\n      b): # comment\n    r'Single quoted.'\n    print a\n"
    assert pd_.strip_docstring(multi).code == "def f(a,\n      b): # comment\n    print a\n"
    annotated = 'def f(a) -> Dict[str, int]:\n    u"""Doc."""\n    exec "x"\n'
    assert pd_.strip_docstring(annotated).code == 'def f(a) -> Dict[str, int]:\n    exec "x"\n'
    none = 'def f(a):\n    print "no docstring"\n'
    res = pd_.strip_docstring(none)
    # `print "no docstring"` starts with `print`, not a literal: nothing removed.
    assert res.method == "regex_none" and res.code == none


def test_has_docstring_node() -> None:
    assert pd_.has_docstring_node('def f():\n    "x"\n') is True
    assert pd_.has_docstring_node("def f():\n    return 1\n") is False
    assert pd_.has_docstring_node('def f():\n    print "x"\n') is None


# --------------------------------------------------------------------------------------------
# Rule 3: filters
# --------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("text", "share"),
    [
        ("Return the sum of a list.", 0.0),
        ("Retourne la liste des éléments.", 0.0),
        ("Dosyayı oku ve sözlüğe çevir.", 0.0),  # Turkish letters are Latin script
        ("Генерирует предложение.", 1.0),
        ("设置密码", 1.0),
        ("Set 密码", 2 / 5),
        ("123 !!", 0.0),
        ("获取列表 详情请参考 http://mp.weixin.qq.com/wiki/3/17e69.html", 1.0),  # URL removed
        ("see www.example.com/abc 中文", 1.0 * 2 / 5),
        ("Compute -2𝐲ᵀBEⱼ𝐛ⱼ.", 0.0),  # math symbols and modifier letters ignored
        ("Return κ and ϵ for x.", 0.0),  # Greek ignored
        ("κ 中", 1.0),
    ],
)
def test_non_latin_share(text: str, share: float) -> None:
    assert pd_.non_latin_share(text) == pytest.approx(share)


@pytest.mark.parametrize(
    ("ch", "cls"),
    [
        ("a", "latin"),
        ("ğ", "latin"),
        ("ⱼ", "latin"),
        ("Ａ", "latin"),
        ("中", "non_latin"),
        ("자", "non_latin"),
        ("カ", "non_latin"),
        ("ж", "non_latin"),
        ("ز", "non_latin"),
        ("ש", "non_latin"),
        ("ก", "non_latin"),
        ("क", "non_latin"),
        ("κ", "ignored"),
        ("𝐲", "ignored"),
        ("ᵀ", "ignored"),
        ("1", "ignored"),
        (" ", "ignored"),
    ],
)
def test_script_class(ch: str, cls: str) -> None:
    assert pd_.script_class(ch) == cls


def test_language_threshold_and_v1() -> None:
    assert pd_.MAX_NON_LATIN_SHARE == 0.15
    assert not pd_.is_non_latin_query("abcdef 中")  # 1/7 = 0.14
    assert pd_.is_non_latin_query("abcde 中")  # 1/6 = 0.17
    # v1 counted every letter, including URL letters and math symbols.
    assert pd_.non_latin_share_v1("Compute 𝐲") == pytest.approx(1 / 8)
    assert pd_.non_latin_share_v1("中 http://ab.cd") == pytest.approx(1 / 9)


def _records(rows: list[tuple[str, str]]) -> pd.DataFrame:
    """Interim-like frame from (docstring, body) pairs."""
    data = []
    for i, (doc, body) in enumerate(rows):
        data.append(
            {
                "id": f"valid-{i:06d}",
                "split": "valid",
                "repo": "o/r",
                "path": "m.py",
                "func_name": f"f{i}",
                "url": "u",
                "code": f'def f{i}():\n    """{doc}"""\n    {body}\n',
                "docstring": doc,
            }
        )
    return pd.DataFrame(data)


def test_apply_filters_order_and_counts() -> None:
    raw = _records(
        [
            ("Read a json file.", "return 1"),  # kept
            (":param x: only params", "return 2"),  # empty_or_unusable
            ("Too short", "return 3"),  # query_under_3_words
            ("Генерирует новое предложение тут.", "return 4"),  # non_latin_query
            ("Write a json file.", "return   1"),  # duplicate code of row 0 (whitespace)
            ("Same query text here.", "return 5"),  # shared_query (both dropped)
            ("same  query text here.", "return 6"),
            ("Compute the mean value.", "return 7"),  # kept
        ]
    )
    raw.loc[4, "code"] = (
        raw.loc[0, "code"]
        .replace("return 1", "return   1")
        .replace("Read a json file.", "Write a json file.")
    )
    final, log, removed = pd_.apply_filters(pd_.build_records(raw))
    assert [(s["step"], s["removed"], s["remaining"]) for s in log] == [
        ("input", 0, 8),
        ("empty_or_unusable", 1, 7),
        ("query_under_3_words", 1, 6),
        ("non_latin_query", 1, 5),
        ("duplicate_code", 1, 4),
        ("shared_query", 2, 2),
    ]
    assert final["id"].tolist() == ["valid-000000", "valid-000007"]
    assert removed["duplicate_code"]["id"].tolist() == ["valid-000004"]
    assert "Read a json file." not in final.loc[0, "code"]


# --------------------------------------------------------------------------------------------
# Rule 7: pools; leakage helpers
# --------------------------------------------------------------------------------------------


def test_make_pools_nested_and_deterministic() -> None:
    ids = [f"valid-{i:06d}" for i in range(50)]
    sizes = {"1k": 10, "5k": 30, "full": None}
    pools = pd_.make_pools(ids, seed=42, sizes=sizes)
    assert [len(pools[k]) for k in sizes] == [10, 30, 50]
    assert set(pools["1k"]) <= set(pools["5k"]) <= set(pools["full"]) == set(ids)
    assert all(p == sorted(p) for p in pools.values())
    assert pools == pd_.make_pools(ids, seed=42, sizes=sizes)
    assert pools["1k"] != pd_.make_pools(ids, seed=7, sizes=sizes)["1k"]
    assert pd_.make_pools(ids[:5], sizes=sizes)["1k"] == ids[:5]  # pool larger than the split


def test_query_coverage_and_contains() -> None:
    assert pd_.query_coverage("Read a JSON file", "def read_json(file): ...") == pytest.approx(
        3 / 4
    )
    assert pd_.query_coverage("", "x") == 0.0
    assert pd_.contains_query("x = 1  # Read  the File\n", "read the file")
    assert not pd_.contains_query("def read_file(): pass", "read the file")


def test_language_tables_show_source_url() -> None:
    """Language-filter examples in docs/data_prep.md carry the function URL (attribution)."""
    reaching = pd.DataFrame({
        "id": ["valid-000001"], "split": ["valid"],
        "url": ["https://github.com/o/r/blob/abc/m.py#L1-L2"],
        "query": ["设置密码 for the user"],
    })  # fmt: skip
    lines = pd_._lang_rows(pd_.language_comparison(reaching))
    assert lines[0].endswith("| query | source |")
    assert lines[2].endswith("| https://github.com/o/r/blob/abc/m.py#L1-L2 |")
