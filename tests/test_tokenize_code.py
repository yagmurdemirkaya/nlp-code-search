"""Tokenization variants a/b/c (CLAUDE.md §3 rule 10)."""

import keyword

import pytest

from src.tokenize_code import (
    ENGLISH_STOPWORDS,
    PYTHON_KEYWORDS,
    get_tokenizer,
    split_identifier,
    tokens_a,
    tokens_b,
    tokens_c,
)

A_CASES = [
    ("readJsonFile", ["readjsonfile"]),
    ("parse_config_dict", ["parse_config_dict"]),
    ("HTTPServer", ["httpserver"]),
    ("__init__", ["__init__"]),
    ("read a JSON file into a dict", ["read", "a", "json", "file", "into", "a", "dict"]),
    ("os.path.join(a, b)", ["os", "path", "join", "a", "b"]),
    ("x = foo(_, y)", ["x", "foo", "y"]),  # a bare "_" has no alphanumeric character
    ("Größe ändern", ["größe", "ändern"]),  # Unicode letters are alphanumeric
    ("base64 md5 2to3", ["base64", "md5", "2to3"]),
]

B_CASES = [
    ("readJsonFile", ["read", "json", "file"]),
    ("parse_config_dict", ["parse", "config", "dict"]),
    ("HTTPServer", ["http", "server"]),
    ("__init__", ["init"]),
    ("getHTTPResponseCode", ["get", "http", "response", "code"]),
    ("utf8Decode", ["utf8", "decode"]),
    ("HTTP2Server", ["http2", "server"]),
    ("XMLHttpRequest", ["xml", "http", "request"]),
    ("MAX_LEN", ["max", "len"]),
    ("IOError", ["io", "error"]),
    ("base64", ["base64"]),
    ("def is_valid(self): return True", ["def", "is", "valid", "self", "return", "true"]),
    ("Read a JSON file", ["read", "a", "json", "file"]),
]

C_CASES = [
    ("Read a JSON file into a dict", ["read", "json", "file", "dict"]),
    ("def is_valid(self): return True", ["valid", "self"]),
    ("if x is None: raise ValueError", ["x", "value", "error"]),
    ("match the type of this case", ["match", "type", "case"]),  # soft keywords are kept
    ("__init__", ["init"]),
]


@pytest.mark.parametrize(("text", "expected"), A_CASES)
def test_variant_a(text: str, expected: list[str]) -> None:
    assert tokens_a(text) == expected


@pytest.mark.parametrize(("text", "expected"), B_CASES)
def test_variant_b(text: str, expected: list[str]) -> None:
    assert tokens_b(text) == expected


@pytest.mark.parametrize(("text", "expected"), C_CASES)
def test_variant_c(text: str, expected: list[str]) -> None:
    assert tokens_c(text) == expected


def test_split_identifier_keeps_case() -> None:
    assert split_identifier("getHTTPResponse_code") == ["get", "HTTP", "Response", "code"]
    assert split_identifier("___") == []


def test_empty_text() -> None:
    for v in "abc":
        assert get_tokenizer(v)("") == []
        assert get_tokenizer(v)("  ,;() ") == []


def test_b_refines_a() -> None:
    """Joining the (b) parts of each (a) token without "_" gives the (a) token without "_"."""
    text = "def loadYAMLConfig(path_name, use_cache=True):\n    return _cache[pathName]"
    joined_b = "".join(tokens_b(text))
    assert joined_b == "".join(t.replace("_", "") for t in tokens_a(text))


def test_c_is_subset_of_b() -> None:
    text = "Return the list of all files in a directory, if it exists."
    b = tokens_b(text)
    assert tokens_c(text) == [t for t in b if t not in ENGLISH_STOPWORDS | PYTHON_KEYWORDS]


def test_keyword_list() -> None:
    assert PYTHON_KEYWORDS == {k.lower() for k in keyword.kwlist}
    assert {"true", "false", "none", "def", "return", "lambda"} <= PYTHON_KEYWORDS
    assert not {"self", "match", "type", "case"} & PYTHON_KEYWORDS


def test_stopwords_equal_bm25s_english_list() -> None:
    bm25s_stop = pytest.importorskip("bm25s.stopwords")
    assert len(ENGLISH_STOPWORDS) == 33
    assert set(bm25s_stop.STOPWORDS_EN) == ENGLISH_STOPWORDS


def test_unknown_variant() -> None:
    with pytest.raises(ValueError):
        get_tokenizer("d")
