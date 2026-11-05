"""Tokenization variants for BM25 over code and queries (CLAUDE.md §3 rule 10).

The same function tokenizes queries and documents, so both sides always share one vocabulary.

(a) ``tokens_a``: lowercase, then split on every character that is not alphanumeric or ``_``
    (a run of Python ``\\w`` characters is one token). Identifiers stay whole:
    ``parse_config_dict`` -> ``["parse_config_dict"]``, ``readJsonFile`` -> ``["readjsonfile"]``.
    The underscore is kept inside tokens by team decision (Decisions log, 2026-11-06), so that
    the a -> b step measures identifier splitting. Tokens made only of underscores (``_``) are
    dropped, because they contain no alphanumeric character.
(b) ``tokens_b``: the ``\\w`` runs of (a), but taken from the *original-case* text, then split on
    ``_`` (snake_case) and at camelCase boundaries, then lowercased.
    camelCase boundaries (ASCII case only):

    * lowercase letter or digit followed by an uppercase letter: ``readJson`` -> read | Json,
      ``utf8Decode`` -> utf8 | Decode;
    * an uppercase run followed by an uppercase letter that starts a lowercase word:
      ``HTTPServer`` -> HTTP | Server.

    Letters and digits are not separated (``base64``, ``md5``, ``HTTP2Server`` -> http2 | server).
    Compound forms are not kept: ``readJsonFile`` yields only read, json, file.
(c) ``tokens_c``: (b), then remove Python keywords (``keyword.kwlist``, lowercased, so
    ``True``/``False``/``None`` are included; soft keywords such as ``match``/``type`` are *not*
    removed because they are common English and identifier words) and English stopwords
    (:data:`ENGLISH_STOPWORDS`). Removal happens after splitting, so ``is_valid`` -> valid.

English stopword list: the 33-word English stop set of Apache Lucene's ``EnglishAnalyzer``
(``ENGLISH_STOP_WORDS_SET``, Apache-2.0), copied here; it is the same list as
``bm25s.stopwords.STOPWORDS_EN`` (bm25s 0.3.16, MIT), checked in tests. A short list was chosen on
purpose: larger lists (e.g. scikit-learn's 318 words) remove words that matter in code queries,
such as "name", "get", "find", "first", "empty".
"""

from __future__ import annotations

import keyword
import re
from collections.abc import Callable

# Apache Lucene EnglishAnalyzer.ENGLISH_STOP_WORDS_SET (= bm25s.stopwords.STOPWORDS_EN).
ENGLISH_STOPWORDS: frozenset[str] = frozenset(
    """a an and are as at be but by for if in into is it no not of on or such that the their
    then there these they this to was will with""".split()
)
PYTHON_KEYWORDS: frozenset[str] = frozenset(k.lower() for k in keyword.kwlist)
REMOVED_IN_C: frozenset[str] = ENGLISH_STOPWORDS | PYTHON_KEYWORDS

_WORD = re.compile(r"\w+")
_HAS_ALNUM = re.compile(r"[^\W_]")
_CAMEL_BOUNDARY = re.compile(r"(?<=[a-z0-9])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])")


def tokens_a(text: str) -> list[str]:
    """Variant (a): lowercase + split on non-alphanumerics, ``_`` kept inside tokens."""
    return [t for t in _WORD.findall(text.lower()) if _HAS_ALNUM.search(t)]


def split_identifier(word: str) -> list[str]:
    """Split one ``\\w+`` run on ``_`` and camelCase boundaries; returns original-case parts.

    >>> split_identifier("getHTTPResponse_code")
    ['get', 'HTTP', 'Response', 'code']
    """
    parts: list[str] = []
    for piece in word.split("_"):
        if not piece:
            continue
        # Fast path: no case change inside the piece, so no camelCase boundary is possible.
        if piece.islower() or piece.isupper() or not any(c.isalpha() for c in piece):
            parts.append(piece)
        else:
            parts.extend(p for p in _CAMEL_BOUNDARY.split(piece) if p)
    return parts


def tokens_b(text: str) -> list[str]:
    """Variant (b): (a) + snake_case and camelCase splitting."""
    return [p.lower() for word in _WORD.findall(text) for p in split_identifier(word)]


def tokens_c(text: str) -> list[str]:
    """Variant (c): (b) + removal of Python keywords and English stopwords."""
    return [t for t in tokens_b(text) if t not in REMOVED_IN_C]


TOKENIZERS: dict[str, Callable[[str], list[str]]] = {"a": tokens_a, "b": tokens_b, "c": tokens_c}


def get_tokenizer(variant: str) -> Callable[[str], list[str]]:
    """Return the tokenizer function for variant ``"a"``, ``"b"`` or ``"c"``."""
    try:
        return TOKENIZERS[variant]
    except KeyError:
        raise ValueError(f"unknown tokenization variant {variant!r}; choose from a, b, c") from None
