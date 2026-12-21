"""Numbers registry check for the Turkish report (Phase 13).

`report/numbers.yaml` lists every number the report may quote. Each entry has an ``id``, the
``value`` exactly as it is printed in the report (Turkish format: decimal comma, thousands dot,
``%`` before the number, U+2212 minus), the ``source`` it comes from, the ``key`` (field path)
inside that source, and the ``rule`` (rounding / format) that turns the raw value into ``value``.

This module

(a) reloads every registry value from its source and fails on any mismatch;
(b) finds every ``{{num:id}}`` reference in report/rapor.md and fails on unknown ids;
(c) flags bare digits in rapor.md that are not a registry reference, a year, a section number or
    covered by the registry's explicit ``allowlist``;
(d) checks citations against report/references.md (see :func:`check_citations`);
(e) counts the words of the rendered ÖZET and fails outside the template's 25–450 limit;
(f) fails on any placeholder marker (``[EKİP``, ``[ŞEKİL``, ``[KÜNYE``, ``[§7``, ``[PDF``,
    ``TO VERIFY``, ``PENDING``) in the rendered report; `OPEN_TEAM_PLACEHOLDERS` (listed, not a
    failure) is empty since Phase 15, when the team filled the last two;
(g) checks cross-references: every "Bölüm x.y", "Tablo n" and "Şekil n" in the body names an
    existing heading or caption, and captions are numbered 1..n in order (:func:`check_crossrefs`);

and offers :func:`render_refs`, used by report/build_report.py to replace ``{{num:id}}`` by the
registered value.

Sources:

* a repository file path: ``.json`` (``key`` is a path into the parsed JSON), ``.csv`` (``key`` =
  ``[row selector, column]``), any other text file (``op: regex``), or ``op: exists``;
* ``git``: re-derived from the local git history of ``main`` (merge commits of pull requests,
  commit dates, authors); no network access is needed;
* ``pytest``: number of tests collected by ``pytest --collect-only -q``.

Run: ``python -m report.check_numbers`` (all checks) or ``--skip pytest`` to skip slow sources.
Nothing here executes downloaded content; JSON/CSV files are parsed as data.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import subprocess
import sys
import unicodedata
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field
from datetime import date
from functools import cached_property
from pathlib import Path
from typing import Any

import yaml

from src.report_pack import MINUS, tr_dec, tr_int, tr_p, tr_pct, tr_signed

REPO = Path(__file__).resolve().parent.parent
REGISTRY_PATH = REPO / "report" / "numbers.yaml"
REPORT_PATH = REPO / "report" / "rapor.md"
REFERENCES_PATH = REPO / "report" / "references.md"

REF_RE = re.compile(r"\{\{num:([A-Za-z0-9_.\-]+)\}\}")
ANY_DIRECTIVE_RE = re.compile(r"\{\{[^{}]*\}\}")
CITE_RE = re.compile(r"\{\{(cite|citet):([^{}]+)\}\}")
BIBREF_RE = re.compile(r"\{\{ref:([^{}]+)\}\}")
ENTRY_HEAD_RE = re.compile(
    r"^###\s+([A-Za-z0-9_]+)\s*\|\s*(.+?)\s*\|\s*(verified|TO VERIFY|PENDING)\s*$"
)
KAYNAKLAR_RE = re.compile(r"^#\s+KAYNAKLAR\s*$", re.M)
DIGITS_RE = re.compile(r"\d+")

# ÖZET word limit of the TÜBİTAK 2209-A template (25–450 words), checked on the
# rendered text (numbers and citations replaced), without the "Anahtar Kelimeler" line.
OZET_HEADING_RE = re.compile(r"^#\s+ÖZET\b.*$", re.M)
OZET_MIN_WORDS, OZET_MAX_WORDS = 25, 450
WORD_RE = re.compile(r"\S*\w\S*")

TR_MONTHS = (
    "Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran",
    "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık",
)  # fmt: skip

# Always allowed in body text (CLAUDE-independent, documented in report/README.md):
# years, section numbers in headings and after "Bölüm"/"bkz."/"§", table/figure/appendix labels,
# metric names with a cut-off (MRR@10, Recall@1/5/10).
BUILTIN_ALLOW: tuple[tuple[str, str], ...] = (
    (r"\b(?:19|20)\d{2}\b", "year"),
    (r"^\s*#{1,6}\s+\d+(?:\.\d+)*\.?", "section number in a heading"),
    (r"(?:\bBölüm|\bbölüm|\bbkz\.|§)\s*\d+(?:\.\d+)*", "section reference"),
    (r"\b(?:Tablo|Şekil|Ek)\s+\d+", "table / figure / appendix label"),
    (r"\b[A-Za-z]+@\d+(?:/\d+)*", "metric name with cut-off"),
)


class RegistryError(Exception):
    """The registry itself is malformed (missing field, unknown rule, bad path)."""


# ---------------------------------------------------------------------------------------------
# Formatting
# ---------------------------------------------------------------------------------------------


def _date_of(raw: Any) -> date:
    return date.fromisoformat(str(raw)[:10])


def p_sci2(p: float) -> str:
    """p-value in scientific notation, 2 significant digits, Turkish decimal comma."""
    if not 0.0 <= p <= 1.0:
        raise RegistryError(f"p-value outside [0, 1]: {p!r}")
    if p == 0.0:
        return "< 1e" + MINUS + "300"
    mant, exp = f"{p:.1e}".split("e")
    e = int(exp)
    return f"{mant.replace('.', ',')}e{MINUS if e < 0 else ''}{abs(e)}"


def _bound3z(x: float) -> str:
    """CI bound with 3 decimals, or 4 if it would round to zero at 3 (``+0,0004``)."""
    return tr_signed(x, 4 if round(abs(x), 3) == 0 else 3)


def format_value(raw: Any, rule: str) -> str:
    """Format ``raw`` with a registry ``rule``.

    Rules: ``decN`` (fixed N decimals), ``sdecN`` (signed), ``int`` (thousands dot), ``pctN``
    (share → %), ``p`` (p-value as in the report pack), ``psci2`` (p-value in scientific
    notation, 2 significant digits: ``3,9e−1``; exact 0 → ``< 1e−300``), ``ciN``
    ((low, high) → ``[+a; +b]``), ``ci3z`` (like ``ci3``, but a bound that rounds to 0 at 3
    decimals is shown with 4: ``[+0,0004; +0,012]``), ``str``, ``shortN`` (first N characters,
    e.g. a commit hash), ``date`` (``13.12.2026``), ``date_long`` (``13 Aralık 2026``),
    ``daterange`` ((first, last) → ``05.11.2026`` if equal, else ``28.11–09.12.2026``).
    """
    m = re.fullmatch(r"(dec|sdec|pct|ci|short)(\d)", rule)
    if m:
        kind, d = m.group(1), int(m.group(2))
        if kind == "dec":
            return tr_dec(float(raw), d)
        if kind == "sdec":
            return tr_signed(float(raw), d)
        if kind == "pct":
            return tr_pct(float(raw), d)
        if kind == "ci":
            lo, hi = raw
            return f"[{tr_signed(float(lo), d)}; {tr_signed(float(hi), d)}]"
        return str(raw)[:d]
    if rule == "int":
        f = float(raw)
        if f != int(f):
            raise RegistryError(f"rule int on a non-integer value {raw!r}")
        return tr_int(int(f))
    if rule == "p":
        return tr_p(float(raw))
    if rule == "psci2":
        return p_sci2(float(raw))
    if rule == "ci3z":
        lo, hi = raw
        return f"[{_bound3z(float(lo))}; {_bound3z(float(hi))}]"
    if rule == "str":
        return str(raw)
    if rule == "date":
        return _date_of(raw).strftime("%d.%m.%Y")
    if rule == "daterange":  # (first, last) → 05.11.2026 | 28.11–09.12.2026 | 30.12.2025–02.01.2026
        d1, d2 = (_date_of(x) for x in raw)
        if d1 == d2:
            return d1.strftime("%d.%m.%Y")
        left = d1.strftime("%d.%m") if d1.year == d2.year else d1.strftime("%d.%m.%Y")
        return f"{left}–{d2.strftime('%d.%m.%Y')}"
    if rule == "date_long":
        d = _date_of(raw)
        return f"{d.day} {TR_MONTHS[d.month - 1]} {d.year}"
    raise RegistryError(f"unknown rule {rule!r}")


# ---------------------------------------------------------------------------------------------
# File sources
# ---------------------------------------------------------------------------------------------


def _num(s: Any) -> Any:
    """CSV cells are strings: turn numeric ones into int/float, keep the rest."""
    if not isinstance(s, str):
        return s
    for conv in (int, float):
        try:
            return conv(s)
        except ValueError:
            pass
    if s in ("True", "False"):
        return s == "True"
    return s


def _select(items: Sequence[Any], selector: dict[str, Any]) -> Any:
    hits = [
        it for it in items
        if isinstance(it, dict) and all(str(it.get(k)) == str(v) for k, v in selector.items())
    ]  # fmt: skip
    if len(hits) != 1:
        raise RegistryError(f"selector {selector} matched {len(hits)} items (need exactly 1)")
    return hits[0]


def walk(obj: Any, path: Sequence[Any]) -> Any:
    """Follow ``path`` into parsed JSON/CSV data.

    A path element is a dict key (str), a list index (int) or a selector (dict: pick the one list
    element whose fields equal the selector's values, compared as strings).
    """
    cur = obj
    for step in path:
        if isinstance(step, dict):
            if not isinstance(cur, list):
                raise RegistryError(f"selector {step} applied to a non-list")
            cur = _select(cur, step)
        elif isinstance(step, int) and isinstance(cur, list):
            cur = cur[step]
        else:
            if not isinstance(cur, dict) or str(step) not in cur:
                raise RegistryError(f"key {step!r} not found")
            cur = cur[str(step)]
    return cur


class FileCache:
    """Parsed repository files, loaded once per check run."""

    def __init__(self, repo: Path) -> None:
        self.repo = repo
        self._json: dict[str, Any] = {}
        self._csv: dict[str, list[dict[str, str]]] = {}
        self._text: dict[str, str] = {}

    def path(self, rel: str) -> Path:
        p = (self.repo / rel).resolve()
        if self.repo.resolve() not in p.parents:
            raise RegistryError(f"source outside the repository: {rel}")
        if not p.is_file():
            raise RegistryError(f"source file not found: {rel}")
        return p

    def json(self, rel: str) -> Any:
        if rel not in self._json:
            self._json[rel] = json.loads(self.path(rel).read_text(encoding="utf-8"))
        return self._json[rel]

    def csv(self, rel: str) -> list[dict[str, Any]]:
        if rel not in self._csv:
            with self.path(rel).open(encoding="utf-8", newline="") as f:
                rows = list(csv.DictReader(f))
            for i, r in enumerate(rows, start=1):
                r["_row"] = str(i)
            self._csv[rel] = rows
        return self._csv[rel]

    def text(self, rel: str) -> str:
        if rel not in self._text:
            self._text[rel] = self.path(rel).read_text(encoding="utf-8")
        return self._text[rel]

    def get(self, rel: str, path: Sequence[Any]) -> Any:
        if rel.endswith(".json"):
            return walk(self.json(rel), path)
        if rel.endswith(".csv"):
            if not path or not isinstance(path[0], dict):
                raise RegistryError("a CSV key starts with a row selector")
            row = _select(self.csv(rel), path[0])
            return _num(walk(row, path[1:]))
        raise RegistryError(f"no key access for {rel}; use op: regex or op: exists")


_CMP = {
    "==": lambda a, b: str(a) == str(b),
    "!=": lambda a, b: str(a) != str(b),
    "<=": lambda a, b: float(a) <= float(b),
    "<": lambda a, b: float(a) < float(b),
    ">=": lambda a, b: float(a) >= float(b),
    ">": lambda a, b: float(a) > float(b),
}


def csv_count(rows: Iterable[dict[str, str]], where: Sequence[Sequence[Any]]) -> int:
    """Count CSV rows meeting every ``[column, op, value]`` condition.

    ``value`` written as ``"col:<name>"`` compares with another column of the same row;
    string comparisons collapse whitespace first.
    """

    def norm(v: Any) -> Any:
        return " ".join(v.split()) if isinstance(v, str) else v

    n = 0
    for r in rows:
        ok = True
        for col, op, val in where:
            right = r[val[4:]] if isinstance(val, str) and val.startswith("col:") else val
            if not _CMP[op](norm(r[col]), norm(right)):
                ok = False
                break
        n += ok
    return n


# ---------------------------------------------------------------------------------------------
# Git source (local history only)
# ---------------------------------------------------------------------------------------------

MERGE_SUBJECT_RE = re.compile(r"^Merge pull request #(\d+) from [^/\s]+/(\S+)")


@dataclass
class Commit:
    sha: str
    date: str  # ISO 8601 author date with the author's offset
    author: str
    parents: list[str]
    subject: str


@dataclass
class GitHistory:
    """Facts about pull requests and phases, derived from the local ``main`` history."""

    repo: Path
    branch: str = "main"
    authors: dict[str, str] = field(default_factory=dict)
    phases: dict[str, dict[str, Any]] = field(default_factory=dict)

    def _git(self, *args: str) -> str:
        out = subprocess.run(
            ["git", "-C", str(self.repo), *args], capture_output=True, text=True, check=True
        )
        return out.stdout

    @cached_property
    def commits(self) -> dict[str, Commit]:
        fmt = "%H%x1f%aI%x1f%an%x1f%P%x1f%s"
        out = self._git("log", self.branch, f"--format={fmt}")
        res: dict[str, Commit] = {}
        for line in out.splitlines():
            sha, d, an, parents, subj = line.split("\x1f", 4)
            res[sha] = Commit(sha, d, an, parents.split(), subj)
        return res

    def person(self, author: str) -> str:
        if author not in self.authors:
            raise RegistryError(f"git author {author!r} has no entry in git.authors")
        return self.authors[author]

    def resolve(self, prefix: str) -> Commit:
        hits = [c for s, c in self.commits.items() if s.startswith(prefix)]
        if len(hits) != 1:
            raise RegistryError(f"commit {prefix} found {len(hits)} times on {self.branch}")
        return hits[0]

    @cached_property
    def pr_merges(self) -> dict[int, tuple[Commit, str]]:
        res: dict[int, tuple[Commit, str]] = {}
        for c in self.commits.values():
            m = MERGE_SUBJECT_RE.match(c.subject)
            if m and len(c.parents) == 2:
                res[int(m.group(1))] = (c, m.group(2))
        return res

    def pr_commits(self, n: int) -> list[Commit]:
        merge, _ = self.pr_merges[n]
        out = self._git("rev-list", "--no-merges", f"{merge.parents[0]}..{merge.parents[1]}")
        return [self.commits[s] for s in out.split()]

    def phase_commits(self, p: str) -> list[Commit]:
        spec = self.phases.get(str(p))
        if spec is None:
            raise RegistryError(f"phase {p} not defined in git.phases")
        res = [self.resolve(h) for h in spec.get("commits", [])]
        for n in spec.get("prs", []):
            res.extend(self.pr_commits(int(n)))
        return res

    def value(self, key: Sequence[Any]) -> Any:
        kind = key[0]
        if kind == "n_commits":  # non-merge commits on the branch
            return sum(len(c.parents) < 2 for c in self.commits.values())
        if kind == "n_commits_with_coauthor":  # non-merge commits whose Co-Authored-By has key[1]
            out = self._git(
                "log", self.branch, "--no-merges",
                "--format=%H%x1f%(trailers:key=Co-Authored-By,valueonly,separator=%x1e)",
            )  # fmt: skip
            return sum(str(key[1]) in line.split("\x1f", 1)[1] for line in out.splitlines())
        if kind == "pr":
            n, what = int(key[1]), key[2]
            if n not in self.pr_merges:
                raise RegistryError(f"PR #{n} has no merge commit on {self.branch}")
            merge, branch = self.pr_merges[n]
            cs = self.pr_commits(n)
            dates = sorted(c.date for c in cs)
            return {
                "merged_date": merge.date,
                "merge_commit": merge.sha,
                "merger": self.person(merge.author),
                "branch": branch,
                "authors": ", ".join(sorted({self.person(c.author) for c in cs})),
                "n_commits": len(cs),
                "first_date": dates[0],
                "last_date": dates[-1],
            }[what]
        if kind == "phase":
            p, what = str(key[1]), key[2]
            cs = self.phase_commits(p)
            if what == "n_commits_by":
                return sum(self.person(c.author) == key[3] for c in cs)
            dates = sorted(c.date for c in cs)
            prs = self.phases[p].get("prs", [])
            return {
                "first_date": dates[0],
                "last_date": dates[-1],
                "date_range": (dates[0], dates[-1]),
                "n_commits": len(cs),
                "prs": ", ".join(f"#{n}" for n in prs) if prs else "—",
            }[what]
        if kind == "commits_by":
            return sum(
                self.person(c.author) == key[1] for c in self.commits.values() if len(c.parents) < 2
            )
        if kind == "commit":
            c = self.resolve(str(key[1]))
            return {"exists": str(key[1]), "date": c.date, "author": self.person(c.author)}[key[2]]
        if kind == "n_prs_merged":
            return len(self.pr_merges)
        if kind == "head":  # tip of the branch: the commit the git counts are taken at
            c = self.commits[self._git("rev-parse", self.branch).strip()]
            return {"hash": c.sha, "date": c.date}[key[1]]
        if kind == "prs_merged_by":  # merged pull requests whose merge commit is by key[1]
            return sum(self.person(m.author) == key[1] for m, _ in self.pr_merges.values())
        raise RegistryError(f"unknown git key {key}")


# ---------------------------------------------------------------------------------------------
# Registry check
# ---------------------------------------------------------------------------------------------


@dataclass
class Context:
    repo: Path
    registry: dict[str, Any]
    skip: frozenset[str] = frozenset()

    @cached_property
    def files(self) -> FileCache:
        return FileCache(self.repo)

    @cached_property
    def git(self) -> GitHistory:
        g = self.registry.get("git", {})
        return GitHistory(
            self.repo,
            branch=g.get("branch", "main"),
            authors=g.get("authors", {}),
            phases={str(k): v for k, v in g.get("phases", {}).items()},
        )

    @cached_property
    def pytest_collected(self) -> int:
        out = subprocess.run(
            [sys.executable, "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider"],
            cwd=self.repo, capture_output=True, text=True,
        )  # fmt: skip
        m = re.search(r"(\d+) tests? collected", out.stdout)
        if not m:
            raise RegistryError("could not read the pytest collection count")
        return int(m.group(1))


def raw_value(entry: dict[str, Any], ctx: Context) -> Any:
    """The unformatted value of one registry entry, read from its source."""
    src, op = entry["source"], entry.get("op", "value")
    if src == "git":
        return ctx.git.value(entry["key"])
    if src == "pytest":
        return ctx.pytest_collected
    f = ctx.files
    if op == "value":
        return f.get(src, entry["key"])
    if op == "sum":
        return sum(f.get(src, k) for k in entry["keys"])
    if op == "diff":
        a, b = entry["keys"]
        return f.get(src, a) - f.get(src, b)
    if op == "ratio":
        return sum(f.get(src, k) for k in entry["num"]) / sum(f.get(src, k) for k in entry["den"])
    if op == "len":
        return len(f.get(src, entry["key"]))
    if op == "ci":
        lo, hi = entry["keys"]
        return (f.get(src, lo), f.get(src, hi))
    if op == "csv_count":
        return csv_count(f.csv(src), entry.get("where", []))
    if op == "regex":
        m = re.search(entry["pattern"], f.text(src), re.MULTILINE)
        if not m:
            raise RegistryError(f"pattern not found in {src}")
        return m.group(1)
    if op == "exists":
        f.path(src)
        return src
    raise RegistryError(f"unknown op {op!r}")


def source_kind(entry: dict[str, Any]) -> str:
    return entry["source"] if entry["source"] in ("git", "pytest") else "file"


@dataclass
class Problem:
    id: str
    message: str


def load_registry(path: Path = REGISTRY_PATH) -> dict[str, Any]:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    ids = [e.get("id") for e in data.get("numbers", [])]
    dup = sorted({i for i in ids if ids.count(i) > 1})
    if dup:
        raise RegistryError(f"duplicate ids: {dup}")
    for e in data.get("numbers", []):
        for k in ("id", "value", "source", "rule"):
            if k not in e:
                raise RegistryError(f"entry {e.get('id')!r} lacks {k!r}")
    return data


def check_registry(
    registry: dict[str, Any], repo: Path = REPO, skip: Iterable[str] = ()
) -> tuple[list[Problem], int, int]:
    """Re-derive every value. Returns (problems, n_checked, n_skipped)."""
    ctx = Context(repo, registry, frozenset(skip))
    problems: list[Problem] = []
    checked = skipped = 0
    for e in registry.get("numbers", []):
        if source_kind(e) in ctx.skip:
            skipped += 1
            continue
        checked += 1
        try:
            got = format_value(raw_value(e, ctx), e["rule"])
        except (RegistryError, KeyError, ValueError, TypeError, IndexError) as exc:
            problems.append(Problem(e["id"], f"cannot derive: {exc}"))
            continue
        except subprocess.CalledProcessError as exc:
            problems.append(Problem(e["id"], f"git failed: {exc.stderr.strip()}"))
            continue
        if got != str(e["value"]):
            problems.append(Problem(e["id"], f"registry {e['value']!r} != source {got!r}"))
    return problems, checked, skipped


# ---------------------------------------------------------------------------------------------
# Report text checks
# ---------------------------------------------------------------------------------------------


def strip_comments(text: str) -> str:
    """Remove HTML comments, keeping line breaks so line numbers stay correct."""
    return re.sub(r"<!--.*?-->", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S)


def refs_in(text: str) -> list[str]:
    return REF_RE.findall(strip_comments(text))


def unknown_refs(text: str, registry: dict[str, Any]) -> list[str]:
    known = {e["id"] for e in registry.get("numbers", [])}
    return sorted({r for r in refs_in(text) if r not in known})


def bare_numbers(text: str, allowlist: Sequence[dict[str, str]] = ()) -> list[tuple[int, str, str]]:
    """Digits in the report body that are not covered by a ref, a builtin rule or the allowlist.

    Returns ``(line number, digits, line text)``. Image targets ``](path)`` are build
    directives, not text, and are ignored; fenced code blocks are ignored as well. The reference
    list (every line after the level-1 heading ``# KAYNAKLAR``) is bibliographic data (years,
    volumes, pages, DOIs) and is not scanned.
    """
    patterns = [re.compile(p, re.M) for p, _ in BUILTIN_ALLOW]
    patterns += [re.compile(a["pattern"]) for a in allowlist]
    found: list[tuple[int, str, str]] = []
    in_fence = False
    for i, line in enumerate(strip_comments(text).splitlines(), start=1):
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if re.match(r"^#\s+KAYNAKLAR\s*$", line.strip()):
            break
        s = ANY_DIRECTIVE_RE.sub(" ", line)
        s = re.sub(r"\]\([^)]*\)", "]", s)  # image / link targets
        for p in patterns:
            s = p.sub(" ", s)
        for m in DIGITS_RE.finditer(s):
            found.append((i, m.group(0), line.strip()))
    return found


def render_refs(text: str, registry: dict[str, Any]) -> str:
    """Replace every ``{{num:id}}`` by its registered value (unknown ids raise)."""
    values = {e["id"]: str(e["value"]) for e in registry.get("numbers", [])}
    bad = unknown_refs(text, registry)
    if bad:
        raise RegistryError(f"unknown number ids in the report: {bad}")
    return REF_RE.sub(lambda m: values[m.group(1)], text)


# ---------------------------------------------------------------------------------------------
# Citations (report/references.md <-> {{cite:key}} / {{ref:key}} in rapor.md)
# ---------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Reference:
    key: str
    label: str  # in-text label, e.g. "Husain vd., 2019"
    status: str  # verified | TO VERIFY | PENDING
    text: str  # full entry in the template's reference style


def load_references(path: Path = REFERENCES_PATH) -> dict[str, Reference]:
    """Entries ``### key | label | status`` followed by a one-line entry (``- `` lines = notes)."""
    refs: dict[str, Reference] = {}
    lines = path.read_text(encoding="utf-8").splitlines()
    for i, line in enumerate(lines):
        m = ENTRY_HEAD_RE.match(line.strip())
        if not m:
            continue
        key, label, status = m.groups()
        if key in refs:
            raise RegistryError(f"{path.name}: duplicate reference key {key!r}")
        text = next(
            (
                ln.strip()
                for ln in lines[i + 1 :]
                if ln.strip() and not ln.lstrip().startswith("- ")
            ),
            "",
        )
        if not text or text.startswith("#"):
            raise RegistryError(f"{path.name}: reference {key!r} has no entry line")
        refs[key] = Reference(key, label, status, text)
    return refs


def _split_keys(raw: str) -> list[str]:
    return [k.strip() for k in raw.split(";") if k.strip()]


def split_report(text: str) -> tuple[str, str]:
    """(body, reference section) of the report; the section starts at ``# KAYNAKLAR``."""
    text = strip_comments(text)
    m = KAYNAKLAR_RE.search(text)
    return (text, "") if m is None else (text[: m.start()], text[m.end() :])


def cited_keys(text: str) -> list[str]:
    """Keys cited with ``{{cite:…}}`` / ``{{citet:…}}`` in the body, first occurrence order."""
    body, _ = split_report(text)
    seen: list[str] = []
    for m in CITE_RE.finditer(body):
        for k in _split_keys(m.group(2)):
            if k not in seen:
                seen.append(k)
    return seen


def listed_keys(text: str) -> list[str]:
    """Keys listed with ``{{ref:key}}`` in the KAYNAKLAR section, in order."""
    _, refs = split_report(text)
    return [m.group(1).strip() for m in BIBREF_RE.finditer(refs)]


def _sort_key(entry: str) -> str:
    plain = unicodedata.normalize("NFKD", entry)
    return "".join(c for c in plain if not unicodedata.combining(c)).casefold()


def check_citations(text: str, refs: dict[str, Reference]) -> tuple[list[str], list[str]]:
    """(problems, warnings). Problems: unknown keys, cited-but-not-listed, listed-but-not-cited,
    duplicates, misplaced directives, list not alphabetical. Warnings: cited work not verified."""
    problems: list[str] = []
    body, ref_section = split_report(text)
    cited, listed = cited_keys(text), listed_keys(text)
    for k in sorted(set(cited) | set(listed)):
        if k not in refs:
            problems.append(f"unknown reference key {k!r} (not in references.md)")
    for k in cited:
        if k not in listed:
            problems.append(f"cited but not in KAYNAKLAR: {k}")
    for k in listed:
        if k not in cited:
            problems.append(f"in KAYNAKLAR but never cited: {k}")
    dups = sorted({k for k in listed if listed.count(k) > 1})
    if dups:
        problems.append(f"listed more than once in KAYNAKLAR: {dups}")
    if BIBREF_RE.search(body):
        problems.append("{{ref:…}} used outside the KAYNAKLAR section")
    if CITE_RE.search(ref_section):
        problems.append("{{cite:…}} used inside the KAYNAKLAR section")
    known = [k for k in listed if k in refs]
    if known != sorted(known, key=lambda k: _sort_key(refs[k].text)):
        problems.append("KAYNAKLAR is not in alphabetical order of the entries")
    warnings = [f"cited work not verified ({refs[k].status}): {k}" for k in cited
                if k in refs and refs[k].status != "verified"]  # fmt: skip
    return problems, warnings


def _citet(label: str) -> str:
    """``Soyad vd., 2019`` → ``Soyad vd. (2019)``."""
    if ", " not in label:
        return label
    who, year = label.rsplit(", ", 1)
    return f"{who} ({year})"


def render_citations(text: str, refs: dict[str, Reference]) -> str:
    """Replace ``{{cite:a;b}}``, ``{{citet:a}}`` and ``{{ref:a}}`` (unknown keys raise)."""

    def get(k: str) -> Reference:
        if k not in refs:
            raise RegistryError(f"unknown reference key {k!r}")
        return refs[k]

    def cite(m: re.Match[str]) -> str:
        keys = _split_keys(m.group(2))
        if m.group(1) == "citet":
            return "; ".join(_citet(get(k).label) for k in keys)
        return "(" + "; ".join(get(k).label for k in keys) + ")"

    text = CITE_RE.sub(cite, text)
    return BIBREF_RE.sub(lambda m: get(m.group(1).strip()).text, text)


# ---------------------------------------------------------------------------------------------
# Placeholders
# ---------------------------------------------------------------------------------------------

#: Placeholders the team fills in by hand before submission: listed by (f), never a failure.
#: Empty since Phase 15 (iş bölümü and the demo figures were filled in): every marker fails.
OPEN_TEAM_PLACEHOLDERS: tuple[str, ...] = ()
#: Any other occurrence of these markers in the rendered report fails (f).
PLACEHOLDER_RE = re.compile(
    r"\[EKİP[^\]\n]*\]?|\[ŞEKİL[^\]\n]*\]?|\[KÜNYE[^\]\n]*\]?|\[§7[^\]\n]*\]?"
    r"|\[PDF[^\]\n]*\]?|TO VERIFY|PENDING"
)


def find_placeholders(
    text: str, refs: dict[str, Reference]
) -> tuple[list[tuple[int, str]], list[tuple[int, str]]]:
    """(open team placeholders, other placeholders) as (line, text) in the rendered report.

    The report is checked after removing comments and replacing citations and reference entries,
    so a marker inside a cited reference entry (e.g. ``[KÜNYE …]``) is found as well.
    """
    rendered = render_citations(strip_comments(text), refs)
    open_: list[tuple[int, str]] = []
    other: list[tuple[int, str]] = []
    for i, line in enumerate(rendered.splitlines(), start=1):
        for m in PLACEHOLDER_RE.finditer(line):
            (open_ if m.group(0) in OPEN_TEAM_PLACEHOLDERS else other).append((i, m.group(0)))
    return open_, other


# ---------------------------------------------------------------------------------------------
# ÖZET word limit
# ---------------------------------------------------------------------------------------------


def ozet_text(rendered: str) -> str | None:
    """Body of the ÖZET section of an already rendered report, without the keyword line.

    The section runs from the level-1 heading ``# ÖZET …`` to the next level-1 heading. Returns
    ``None`` if the report has no ÖZET heading.
    """
    m = OZET_HEADING_RE.search(rendered)
    if m is None:
        return None
    rest = rendered[m.end() :]
    nxt = re.search(r"^#\s", rest, re.M)
    body = rest[: nxt.start()] if nxt else rest
    lines = [ln for ln in body.splitlines() if not ln.strip().startswith("**Anahtar Kelimeler")]
    return "\n".join(lines)


def count_words(text: str) -> int:
    """Whitespace-separated tokens that contain at least one letter or digit."""
    return len(WORD_RE.findall(text))


def ozet_word_count(text: str, registry: dict[str, Any], refs: dict[str, Reference]) -> int | None:
    """Words in the rendered ÖZET of ``text`` (report source), or ``None`` without an ÖZET."""
    rendered = render_refs(render_citations(strip_comments(text), refs), registry)
    body = ozet_text(rendered)
    return None if body is None else count_words(body)


# ---------------------------------------------------------------------------------------------
# Cross-references (Phase 15)
# ---------------------------------------------------------------------------------------------

HEADING_NUM_RE = re.compile(r"^#{1,2}\s+(\d+(?:\.\d+)?)\.?\s", re.M)
CAPTION_NUM_RE = re.compile(r"^(?:!\[)?(Tablo|Şekil)\s+(\d+)\.\s", re.M)
XREF_RE = re.compile(r"\b(?:Bölüm|bölüm|bkz\.)\s+(\d+(?:\.\d+)?)(?!\.\d)|\b(Tablo|Şekil)\s+(\d+)\b")


def check_crossrefs(text: str) -> list[str]:
    """(g) Section, table and figure references must resolve; captions numbered 1..n in order.

    Headings ``# 2. …`` / ``## 2.3 …`` define sections; caption paragraphs ``Tablo n. …`` and
    figure captions ``![Şekil n. …](…)`` define tables and figures. A reference ``Bölüm 2.3``,
    ``bkz. 2.3``, ``Tablo n`` or ``Şekil n`` in the body must name one of them. Single section
    numbers of 10 or more are chapters of the course material (e.g. "Bölüm 16"), not report
    sections, and are not checked. The reference list is not scanned.
    """
    body, _ = split_report(text)
    problems: list[str] = []
    sections = set(HEADING_NUM_RE.findall(body))
    caps: dict[str, list[int]] = {"Tablo": [], "Şekil": []}
    for kind, n in CAPTION_NUM_RE.findall(body):
        caps[kind].append(int(n))
    for kind, nums in caps.items():
        if nums != list(range(1, len(nums) + 1)):
            problems.append(f"{kind} captions not numbered 1..n in order: {nums}")
    for ln, line in enumerate(body.splitlines(), start=1):
        if CAPTION_NUM_RE.match(line) and line.startswith(("Tablo", "Şekil", "![")):
            line = line[CAPTION_NUM_RE.match(line).end() :]  # a caption's own label
        for m in XREF_RE.finditer(line):
            if m.group(1):
                sec = m.group(1)
                if "." not in sec and int(sec) >= 10:
                    continue
                if sec not in sections:
                    problems.append(f"line {ln}: section {sec} not found")
            elif int(m.group(3)) not in caps[m.group(2)]:
                problems.append(f"line {ln}: {m.group(2)} {m.group(3)} has no caption")
    return problems


# ---------------------------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------------------------


def run_checks(
    registry_path: Path = REGISTRY_PATH,
    report_path: Path = REPORT_PATH,
    repo: Path = REPO,
    skip: Iterable[str] = (),
    out=sys.stdout,
    references_path: Path = REFERENCES_PATH,
) -> bool:
    registry = load_registry(registry_path)
    ok = True
    problems, checked, skipped = check_registry(registry, repo, skip)
    print(
        f"(a) registry: {len(registry['numbers'])} entries, {checked} checked, {skipped} skipped, "
        f"{len(problems)} mismatches",
        file=out,
    )
    for p in problems:
        print(f"    {p.id}: {p.message}", file=out)
    ok &= not problems
    if report_path.is_file():
        text = report_path.read_text(encoding="utf-8")
        bad = unknown_refs(text, registry)
        print(f"(b) {report_path.name}: {len(refs_in(text))} refs, {len(bad)} unknown", file=out)
        for b in bad:
            print(f"    unknown id: {b}", file=out)
        bare = bare_numbers(text, registry.get("allowlist", []))
        print(f"(c) {report_path.name}: {len(bare)} bare numbers", file=out)
        for ln, tok, line in bare:
            print(f"    line {ln}: {tok!r} in {line[:90]!r}", file=out)
        ok &= not bad and not bare
        refs = load_references(references_path)
        cprob, cwarn = check_citations(text, refs)
        rendered = render_citations(strip_comments(text), refs) if not cprob else ""
        bad_in_refs = unknown_refs(rendered, registry)
        print(
            f"(d) citations: {len(cited_keys(text))} cited, {len(listed_keys(text))} listed in "
            f"KAYNAKLAR, {len(cprob) + len(bad_in_refs)} problems, {len(cwarn)} warnings",
            file=out,
        )
        for msg in cprob + [f"unknown number id in a reference entry: {b}" for b in bad_in_refs]:
            print(f"    {msg}", file=out)
        for msg in cwarn:
            print(f"    WARNING {msg}", file=out)
        ok &= not cprob and not bad_in_refs
        n_words = None if cprob or bad else ozet_word_count(text, registry, refs)
        if n_words is None:
            print("(e) ÖZET: not counted (no ÖZET heading, or (b)/(d) failed)", file=out)
            ok = False
        else:
            within = OZET_MIN_WORDS <= n_words <= OZET_MAX_WORDS
            print(
                f"(e) ÖZET: {n_words} words (limit {OZET_MIN_WORDS}–{OZET_MAX_WORDS})"
                + ("" if within else " OUT OF LIMIT"),
                file=out,
            )
            ok &= within
        if cprob:
            print("(f) placeholders: not checked ((d) failed)", file=out)
            ok = False
        else:
            open_ph, other_ph = find_placeholders(text, refs)
            print(
                f"(f) placeholders: {len(open_ph)} open team placeholders, {len(other_ph)} other",
                file=out,
            )
            for ln, ph in open_ph:
                print(f"    open (team): line {ln}: {ph}", file=out)
            for ln, ph in other_ph:
                print(f"    line {ln}: {ph}", file=out)
            ok &= not other_ph
        xprob = check_crossrefs(text)
        print(f"(g) cross-references: {len(xprob)} problems", file=out)
        for msg in xprob:
            print(f"    {msg}", file=out)
        ok &= not xprob
    else:
        print(f"(b)/(c) skipped: {report_path} not found", file=out)
    print("OK" if ok else "FAILED", file=out)
    return ok


def _yaml_scalar(value: str) -> str:
    """A single-quoted YAML scalar (safe for '#', ':', leading '[' and digits-only values)."""
    return "'" + value.replace("'", "''") + "'"


def refresh_git(registry_path: Path = REGISTRY_PATH, repo: Path = REPO, out=sys.stdout) -> int:
    """Re-derive every ``source: git`` value from the local ``main`` history and rewrite it.

    Only the ``value:`` line of block-style git entries changes; the rest of the file is kept
    byte for byte. Run once after the last content merge, before the final build (git counts,
    PR dates and the ``git.head.*`` "as of" commit move with every merge). Returns the number of
    values changed.
    """
    text = registry_path.read_text(encoding="utf-8")
    registry = yaml.safe_load(text)
    ctx = Context(repo, registry)
    changed = 0
    for e in registry.get("numbers", []):
        if e.get("source") != "git":
            continue
        new = format_value(raw_value(e, ctx), e["rule"])
        if str(e["value"]) == new:
            continue
        pat = re.compile(rf"(^- id: {re.escape(e['id'])}\n  value: )[^\n]*$", re.M)
        repl = r"\g<1>" + _yaml_scalar(new).replace("\\", r"\\")
        text, n = pat.subn(repl, text)
        if n != 1:
            raise RegistryError(f"{e['id']}: expected one block-style entry, found {n}")
        print(f"    {e['id']}: {e['value']} -> {new}", file=out)
        changed += 1
    if changed:
        registry_path.write_text(text, encoding="utf-8")
    print(f"refresh-git: {changed} values updated", file=out)
    return changed


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    ap.add_argument("--registry", type=Path, default=REGISTRY_PATH)
    ap.add_argument("--report", type=Path, default=REPORT_PATH)
    ap.add_argument(
        "--skip", default="", help="comma-separated source kinds to skip: file, git, pytest"
    )
    ap.add_argument(
        "--refresh-git",
        action="store_true",
        help="rewrite every git-derived value from the local main history, then run all checks",
    )
    args = ap.parse_args(argv)
    if args.refresh_git:
        refresh_git(args.registry)
    skip = [s for s in args.skip.split(",") if s]
    return 0 if run_checks(args.registry, args.report, skip=skip) else 1


if __name__ == "__main__":
    raise SystemExit(main())
