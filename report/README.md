# report/ — final course report (Turkish, TÜBİTAK 2209-A format)

| File | Role |
|---|---|
| `template_2209a.docx` | Original 2209-A format template (kept unchanged; source of `template_sonuc_raporu.docx`) |
| `make_template.py`, `template_sonuc_raporu.docx` | Phase 15: `python -m report.make_template` derives the Sonuç Raporu template from the original: Times New Roman everywhere, 11 pt body (1.15 lines, justified, 6 pt after), bold headings kept with the next paragraph (level 1 12 pt, level 2 11 pt), 9 pt table and caption styles, A4 with 2.5 cm margins, no header, footer "Doğal Dil İşleme Dersi Projesi" + page number, a cover section without footer and page numbering from 1 after it. The build uses only these styles (no direct font, size or colour) |
| `rapor.md` | Source of truth for the report text (Turkish). Every number is written as `{{num:<id>}}` |
| `numbers.yaml` | Number registry: id, value (Turkish format), source file or `git` / `pytest`, key, rounding rule; `missing` lists numbers with no source file yet |
| `check_numbers.py` | (a) reloads every registry value from its source; (b) unknown `{{num:id}}` refs in rapor.md; (c) bare digits in rapor.md that are not a ref, year, section/table/figure number or allowlisted; (d) citations: `{{cite:key}}` / `{{citet:key}}` in the text and `{{ref:key}}` under KAYNAKLAR must be the same set of keys from references.md, listed alphabetically (unverified cited works give a warning); (e) word count of the rendered ÖZET (without the keyword line) must be 25–450; (f) placeholders: any `[EKİP`, `[ŞEKİL`, `[KÜNYE`, `[§7`, `[PDF`, `TO VERIFY` or `PENDING` in the rendered report fails (since Phase 15 no placeholder is open); (g) cross-references: captions are numbered 1..n in order, and every `Bölüm x` / `Bölüm x.y` / `bkz. x.y`, `Tablo n` and `Şekil n` resolves to a heading or caption (single section numbers ≥ 10, i.e. course-material chapters, are not checked) |
| `build_report.py` | Standard-library builder: rapor.md → `build/rapor.docx` with the styles of `template_sonuc_raporu.docx` (`--pdf` also exports a PDF through Pages on macOS). Tables: full text width, column widths from the cell texts, repeated bold header row, rows not split, a minimum row height from the estimated line count (Pages' PDF export otherwise clips the last line of some rows). Cover lines `{.kapak}` / `{.kapakbaslik}`, `\vspace`, `\sectionbreak` |
| `figures/` | Phase 15: demo screenshots (Şekil 2, 5, 6, 7) of the local demo on the valid pool; inspected for personal data (none; source repositories shown as attribution) |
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

**Before the final build.** Git-derived values (PR and commit counts, merge dates, and the "as of" commit `git.head.hash` / `git.head.date` quoted in Tablo 6, Tablo 15 and the AI statement) change with every merge to `main`. Run `python -m report.check_numbers --refresh-git` once on an up-to-date `main` after the last content merge, commit the updated `numbers.yaml`, then build. Only `value:` lines of `source: git` entries are rewritten. The commit that stores the refreshed registry is itself one more commit, so the quoted counts describe `main` as of the quoted commit, not including the refresh commit.
