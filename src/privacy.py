"""Mask personal data in text shown in docs, report material or the demo (CLAUDE.md §5.11).

Provides `mask_pii()`, which replaces email addresses and likely API keys/tokens with placeholders.
It is a display filter, not a guarantee: it errs on the side of masking (e.g. `a@b.shape`, a matrix
product written without spaces, is masked as an email) and cannot find every secret.

Masked categories (applied in this order):
1. PEM private-key blocks                         -> [PRIVATE_KEY]
2. Credentials inside URLs (scheme://user:pw@)    -> scheme://[CREDENTIALS]@
3. Tokens with well-known prefixes (AWS, GitHub, Slack, Google, Stripe, OpenAI-style, JWT)
                                                   -> [SECRET]
4. Values assigned to secret-looking names (api_key, token, secret, password, ...) when the
   quoted value is at least 8 characters          -> name = "[SECRET]"
5. Email addresses                                 -> [EMAIL]
"""

from __future__ import annotations

import re

EMAIL_PLACEHOLDER = "[EMAIL]"
SECRET_PLACEHOLDER = "[SECRET]"
KEY_PLACEHOLDER = "[PRIVATE_KEY]"
CRED_PLACEHOLDER = "[CREDENTIALS]"

_PRIVATE_KEY = re.compile(
    r"-----BEGIN (?:[A-Z]+ )*PRIVATE KEY-----.*?(?:-----END (?:[A-Z]+ )*PRIVATE KEY-----|\Z)",
    re.DOTALL,
)
_URL_CREDENTIALS = re.compile(r"(?P<scheme>[A-Za-z][A-Za-z0-9+.-]*://)[^/\s:@]+:[^/\s@]+@")
_PREFIXED_TOKENS = re.compile(
    r"""(?x)
    \b(?:
        (?:AKIA|ASIA)[0-9A-Z]{16}                     # AWS access key id
      | gh[pousr]_[A-Za-z0-9]{36,}                    # GitHub tokens
      | github_pat_[A-Za-z0-9_]{22,}                  # GitHub fine-grained token
      | xox[abposr]-[A-Za-z0-9-]{10,}                 # Slack
      | AIza[0-9A-Za-z_-]{35}                         # Google API key
      | (?:sk|pk|rk)_(?:live|test)_[A-Za-z0-9]{16,}   # Stripe
      | sk-[A-Za-z0-9_-]{20,}                         # OpenAI-style secret key
      | hf_[A-Za-z0-9]{30,}                           # Hugging Face token
      | eyJ[A-Za-z0-9_-]{8,}\.eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}  # JWT
    )
    """
)
_SECRET_NAMES = (
    r"(?:api[_-]?key|apikey|access[_-]?key|secret(?:[_-]?key)?|client[_-]?secret|"
    r"auth[_-]?token|access[_-]?token|token|passwd|password|pwd|private[_-]?key)"
)
_ASSIGNED_SECRET = re.compile(
    rf"""(?ix)
    (?P<lhs>\b[\w.]*{_SECRET_NAMES}(?![A-Za-z])\w*['"]?\s*[:=]\s*)  # name = / "name":
    (?P<q>['"])(?P<val>[^'"\s]{{8,}})(?P=q)                # quoted value, >= 8 chars, no spaces
    """
)
_EMAIL = re.compile(
    r"(?<![\w.%+-])[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}\b"
)


def mask_pii(text: str) -> str:
    """Return `text` with emails and likely API keys/tokens replaced by placeholders."""
    if not text:
        return text
    out = _PRIVATE_KEY.sub(KEY_PLACEHOLDER, text)
    out = _URL_CREDENTIALS.sub(lambda m: f"{m['scheme']}{CRED_PLACEHOLDER}@", out)
    out = _PREFIXED_TOKENS.sub(SECRET_PLACEHOLDER, out)
    out = _ASSIGNED_SECRET.sub(
        lambda m: (
            f"{m['lhs']}{m['q']}{SECRET_PLACEHOLDER}{m['q']}"
            if not _is_placeholder_value(m["val"])
            else m[0]
        ),
        out,
    )
    out = _EMAIL.sub(EMAIL_PLACEHOLDER, out)
    return out


def _is_placeholder_value(value: str) -> bool:
    """True for values that are obviously not secrets: placeholders, ENV_VAR names, URLs."""
    return value.startswith("[") or (value.isupper() and "_" in value) or "://" in value


def count_pii(text: str) -> dict[str, int]:
    """Count matches per category in the original text (for statistics, no masking)."""
    if not text:
        return {
            "private_key": 0,
            "url_credentials": 0,
            "token": 0,
            "assigned_secret": 0,
            "email": 0,
        }
    return {
        "private_key": len(_PRIVATE_KEY.findall(text)),
        "url_credentials": len(_URL_CREDENTIALS.findall(text)),
        "token": len(_PREFIXED_TOKENS.findall(text)),
        "assigned_secret": sum(
            not _is_placeholder_value(m["val"]) for m in _ASSIGNED_SECRET.finditer(text)
        ),
        "email": len(_EMAIL.findall(text)),
    }
