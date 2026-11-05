"""Tests for the inspection helpers in src/data_stats.py (synthetic strings only)."""

import re

import pandas as pd
import pytest

from src import data_stats as ds


def test_parse_status() -> None:
    assert ds.parse_status("def f():\n    return 1\n") == "ok"
    assert ds.parse_status("    def f(self):\n        return 1\n") == "ok_dedent"
    assert ds.parse_status('def f():\n    print "py2"\n') == "fail"
    assert ds.parse_status("def f(:\n") == "fail"


@pytest.mark.parametrize(
    ("code", "expected"),
    [
        ('def f():\n    print "x"\n', True),
        ("try:\n    pass\nexcept ValueError, e:\n    pass\n", True),
        ("os.chmod(p, 0755)", True),
        ("if d.has_key(k): pass", True),
        ("x = 10L", True),
        ("def f():\n    print('x')\n", False),
        ("eps = 0.02", False),
        ("url = 'https://arxiv.org/abs/1607.06450'", False),
        ('"""Use ``foo`` here."""', False),
        ("x = 0", False),
    ],
)
def test_has_py2_marker(code: str, expected: bool) -> None:
    assert ds.has_py2_marker(code) is expected


def test_first_paragraph() -> None:
    assert ds.first_paragraph("Read a file.\n\n:param p: path") == "Read a file."
    assert ds.first_paragraph("Line one\nline two\n   \nrest") == "Line one\nline two"
    assert ds.first_paragraph("") == ""


@pytest.mark.parametrize(
    ("text", "flag"),
    [
        ("Return the sum of a list of numbers.", "likely_english"),
        ("设置密码", "non_latin"),
        ("Генерирует предложение.", "non_latin"),
        ("reprojette en WGS84 et recupere l'extend", "latin_no_english_words"),
        ("Short text", "likely_english"),  # under 5 words: not flagged
        ("", "likely_english"),
    ],
)
def test_language_flag(text: str, flag: str) -> None:
    assert ds.language_flag(text) == flag


def test_string_prefix_pattern() -> None:
    assert re.match(ds._STRING_PREFIX, 'r"""Flat-top window')
    assert re.match(ds._STRING_PREFIX, "u'Text")
    assert not re.match(ds._STRING_PREFIX, "Return the result")
    assert not re.match(ds._STRING_PREFIX, "reads a file")


def test_describe() -> None:
    d = ds.describe(pd.Series([1, 2, 3, 4, 5]))
    assert d["mean"] == 3 and d["min"] == 1 and d["max"] == 5 and d["p50"] == 3
