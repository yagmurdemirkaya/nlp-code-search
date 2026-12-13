# report/ — final course report (Turkish, TÜBİTAK 2209-A format)

| File | Role |
|---|---|
| `template_2209a.docx` | Content-free format template (never edited; the build copies its styles, header, footer, page setup) |
| `rapor.md` | Source of truth for the report text (Turkish). Every number is written as `{{num:<id>}}` |
| `numbers.yaml` | Number registry: id, value (Turkish format), source file or `git` / `pytest`, key, rounding rule; `missing` lists numbers with no source file yet |
| `check_numbers.py` | (a) reloads every registry value from its source; (b) unknown `{{num:id}}` refs in rapor.md; (c) bare digits in rapor.md that are not a ref, year, section/table/figure number or allowlisted |
| `build_report.py` | Standard-library builder: rapor.md → `build/rapor.docx` in the template's look (`--pdf` also exports a PDF through Pages on macOS) |
| `outline.md` | Section plan (Turkish): bullets, registry ids, tables and figures per template heading |
| `references.md` | Candidate reference list with `verified` / `TO VERIFY` status |

```bash
.venv/bin/python -m report.check_numbers          # all checks (runs pytest --collect-only for the test count)
.venv/bin/python -m report.build_report --pdf     # checks (without pytest) + build/rapor.docx + build/rapor.pdf
```

`build/` is gitignored; the team exports and submits the final PDF. Numbers in the report come only from `numbers.yaml`, whose values are re-derived from results/, docs/, git history and pytest on every check.
