"""Tests for src/privacy.py mask_pii(). All secrets below are fake, made-up strings."""

import pytest

from src.privacy import (
    CRED_PLACEHOLDER,
    EMAIL_PLACEHOLDER,
    KEY_PLACEHOLDER,
    SECRET_PLACEHOLDER,
    count_pii,
    mask_pii,
)


@pytest.mark.parametrize(
    "text",
    [
        "Contact jane.doe@example.com for details",
        "Author: John <john_smith+cs@mail.example.co.uk>",
        "__email__ = 'dev@my-project.org'",
    ],
)
def test_emails_masked(text: str) -> None:
    out = mask_pii(text)
    assert EMAIL_PLACEHOLDER in out
    assert "@example" not in out and "@mail" not in out and "@my-project" not in out


def test_email_surroundings_kept() -> None:
    assert mask_pii("mail a@b.com now") == f"mail {EMAIL_PLACEHOLDER} now"


@pytest.mark.parametrize(
    "text",
    [
        "@property\ndef name(self):",
        "@app.route('/x')",
        "x = a @ b",
        "see https://github.com/user/repo",
        "version 1.2.3",
    ],
)
def test_non_emails_untouched(text: str) -> None:
    assert mask_pii(text) == text


@pytest.mark.parametrize(
    "token",
    [
        "AKIAABCDEFGHIJKLMNOP",
        "ghp_" + "a1B2" * 9,
        "xoxb-1234567890-abcdefghij",
        "AIza" + "B" * 35,
        "sk_live_" + "x9" * 10,
        "sk-" + "Zq" * 12,
        "hf_" + "Ab3" * 11,
        "eyJhbGciOiJIUzI1.eyJzdWIiOiIxMjM0.SflKxwRJSMeKKF2Q",
    ],
)
def test_prefixed_tokens_masked(token: str) -> None:
    out = mask_pii(f"key = {token} # end")
    assert token not in out
    assert SECRET_PLACEHOLDER in out
    assert out.endswith("# end")


@pytest.mark.parametrize(
    "line",
    [
        "API_KEY = 'q8w7e6r5t4y3u2i1'",
        'self.access_token = "abcd1234efgh5678"',
        '{"client_secret": "Zx81Lm02Pq"}',
        "password='hunter2hunter2'",
    ],
)
def test_assigned_secrets_masked(line: str) -> None:
    out = mask_pii(line)
    assert SECRET_PLACEHOLDER in out
    for fake in ("q8w7e6r5", "abcd1234", "Zx81Lm02", "hunter2hunter2"):
        assert fake not in out


@pytest.mark.parametrize(
    "line",
    [
        "password = 'abc'",  # too short to be a credential
        "token = os.environ['GITHUB_TOKEN']",  # env lookup, no literal
        "api_key = 'MY_API_KEY'",  # env var name
        "tokenizer = 'whitespace_tokenizer'",  # 'token' prefix of another word
        "token_url = 'https://example.org/oauth/token'",  # URL, not a secret
    ],
)
def test_assigned_non_secrets_untouched(line: str) -> None:
    assert mask_pii(line) == line


def test_url_credentials_masked() -> None:
    out = mask_pii("db = 'postgres://admin:s3cr3t@db.example.com:5432/app'")
    assert "s3cr3t" not in out and "admin" not in out
    assert f"postgres://{CRED_PLACEHOLDER}@db.example.com" in out


def test_private_key_block_masked() -> None:
    text = "k = '''-----BEGIN RSA PRIVATE KEY-----\nMIIEow\nabc\n-----END RSA PRIVATE KEY-----'''"
    out = mask_pii(text)
    assert "MIIEow" not in out
    assert KEY_PLACEHOLDER in out


def test_empty_and_idempotent() -> None:
    assert mask_pii("") == ""
    text = "x@y.com token='abcdefgh12345678'"
    once = mask_pii(text)
    assert mask_pii(once) == once


def test_count_pii() -> None:
    counts = count_pii("a@b.com c@d.org AKIAABCDEFGHIJKLMNOP password='abcdefgh1'")
    assert counts["email"] == 2
    assert counts["token"] == 1
    assert counts["assigned_secret"] == 1
    assert count_pii("") == dict.fromkeys(counts, 0)
