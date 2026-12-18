# report/ — final course report (Turkish, TÜBİTAK 2209-A format)

| File | Role |
|---|---|
| `template_2209a.docx` | Content-free format template (never edited; the build copies its styles, header, footer, page setup) |
| `rapor.md` | Source of truth for the report text (Turkish). Every number is written as `{{num:<id>}}` |
| `numbers.yaml` | Number registry: id, value (Turkish format), source file or `git` / `pytest`, key, rounding rule; `missing` lists numbers with no source file yet |
| `check_numbers.py` | (a) reloads every registry value from its source; (b) unknown `{{num:id}}` refs in rapor.md; (c) bare digits in rapor.md that are not a ref, year, section/table/figure number or allowlisted; (d) citations: `{{cite:key}}` / `{{citet:key}}` in the text and `{{ref:key}}` under KAYNAKLAR must be the same set of keys from references.md, listed alphabetically (unverified cited works give a warning); (e) word count of the rendered ÖZET (without the keyword line) must be 25–450; (f) placeholders: the two open team placeholders (`[EKİP DOLDURACAK: iş bölümü]`, `[ŞEKİL: demo ekran görüntüsü — ekip ekleyecek]`) are listed, any other `[EKİP`, `[ŞEKİL`, `[KÜNYE`, `[§7`, `[PDF`, `TO VERIFY` or `PENDING` in the rendered report fails |
| `build_report.py` | Standard-library builder: rapor.md → `build/rapor.docx` in the template's look (`--pdf` also exports a PDF through Pages on macOS) |
| `outline.md` | Section plan (Turkish): bullets, registry ids, tables and figures per template heading |
| `glossary.md`, `claims.md` | Turkish ↔ English term pairs (first use per paragraph); claim → evidence ledger for every paragraph id `[P…]` in rapor.md |
| `references.md` | Reference list: `### key \| in-text label \| status` + one entry line in the template's style; papers verified by the team on 2026-12-13 |
| `derive_ndcg.py`, `derive_judgments.py`, `quick_agreement.py` | Phase 13b: numbers derived from stored results only (nDCG@10 from stored test ranks; real-query judgment counts; quick-run agreement), each writing a timestamped results JSON |

```bash
.venv/bin/python -m report.check_numbers          # all checks (runs pytest --collect-only for the test count)
.venv/bin/python -m report.check_numbers --refresh-git   # rewrite every git-derived value from main, then check
.venv/bin/python -m report.build_report --pdf     # checks (without pytest) + build/rapor.docx + build/rapor.pdf
```

`build/` is gitignored; the team exports and submits the final PDF. Numbers in the report come only from `numbers.yaml`, whose values are re-derived from results/, docs/, git history and pytest on every check.

**Before the final build.** Git-derived values (PR and commit counts, merge dates, and the "as of" commit `git.head.hash` / `git.head.date` quoted in Tablo 11, Tablo 12 and the AI statement) change with every merge to `main`. Run `python -m report.check_numbers --refresh-git` once on an up-to-date `main` after the last content merge, commit the updated `numbers.yaml`, then build. Only `value:` lines of `source: git` entries are rewritten. The commit that stores the refreshed registry is itself one more commit, so the quoted counts describe `main` as of the quoted commit, not including the refresh commit.
