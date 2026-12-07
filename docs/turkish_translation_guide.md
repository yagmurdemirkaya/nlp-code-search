# Turkish query translation guide (Phase 8)

File: `results/turkish_queries_todo.csv` (UTF-8; columns `id, query_en, query_tr_draft, query_tr,
translator, notes, source`).

**Method: AI-drafted, human post-edited** (changed on 2026-12-07, before any Phase 8 metric; see
the Decisions log in CLAUDE.md). `query_tr_draft` holds an AI draft (Claude) for every row.
Yağmur post-edits all 100 rows; Toprak does not translate. Fill in only `query_tr` and, if needed,
`notes`. Do not change `id`, `query_en`, `query_tr_draft`, `translator`, `source` or the row order.
The export script never overwrites a file that holds drafts, translations or notes, so keep a
backup while you work. The report must describe these queries as "AI-drafted, human post-edited".

**Recommended way to post-edit (since 2026-12-07): `results/turkish_postedit.md`**, not the CSV.
It has one block per row (`### <row> (<id>)`, `EN:`, `TR:`); `TR:` starts as the AI draft (or
the existing `query_tr`). Edit only the `TR:` lines, one line each, in a plain text editor, and
save. Then run `python -m src.apply_postedit --check` (validates, writes nothing) and
`python -m src.apply_postedit --apply` (writes the TR lines into `query_tr` only, then runs the
check below). Notes still go into the CSV's `notes` column. The rules below apply unchanged.

## Rules

1. **Write what a Turkish developer would actually type into a code-search box.** Short, natural
   Turkish, not a formal sentence. Dropping articles, "this function…" phrasing or filler words
   from the English is fine. Adding words that are not in the English is not.
2. **Keep the meaning, not the word order.** Do not translate word for word as a dictionary would.
   If the natural Turkish phrasing changes the structure, use it.
3. **Keep code identifiers, library, product and format names as they are**: e.g. `numpy`,
   `HDF5`, `S3`, `Flask-Security`, `MIMEText`, `True`, `None`, quoted names like `'n'`, protocol
   or header names. Do not add Turkish suffixes in a way that changes the identifier itself; if a
   suffix is needed, use the apostrophe (as in normal Turkish writing for foreign names).
4. **Common technical loanwords:** use the form Turkish developers really use, which is often the
   English word (e.g. "callback", "thread", "socket", "commit"). Do not invent a pure-Turkish
   term that nobody would search for. When both are common, pick one and stay consistent.
5. **Post-edit every draft; never copy one unread.** For each row, read `query_en` and the draft
   in `query_tr_draft`, then write into `query_tr` how you would naturally search for this in
   Turkish, rewriting the draft as much as needed (rules 1–4 apply to the final text). Keep the
   draft unchanged only if you have read it and it already is exactly how you would search. Do
   not use any other MT or LLM tool to rewrite or check `query_tr`. After post-editing, run
   `python -m src.check_translations`: it lists empty `query_tr` rows and rows identical to the
   draft (listed for review, not errors).
6. **Multi-sentence queries** (all queries are at most 30 words): translate the whole text as
   given (it is the query the models will see), keeping it as natural as possible. Do not shorten
   it to the first sentence.
7. **Typos and broken English** in `query_en` (misspelled or missing words): translate the
   intended meaning, and mention it in `notes`.
8. **Use `notes`** for anything a reader of the results should know: unclear meaning, a
   query that is really non-English or code-like, a term you kept in English on purpose, or a
   query you think cannot be translated sensibly. Never leave `query_tr` empty without a note
   explaining why.
9. **Do not look at the code** of the function (the `source` link) or its search results while
   post-editing; work from `query_en` and the draft only, as a user would.
10. One post-editor (Yağmur) for all 100 rows, so conventions (rule 4) are consistent by
    construction. Record any convention chosen in `notes` the first time it is used.

## How the 100 queries were chosen

`src/turkish_queries.py`: the full test pool (19,647 queries), minus queries containing a
code-shaped token (backticks or a reST role, snake_case or dunder names, camelCase/PascalCase
humps, dotted names, call syntax `f(`, or `= [ ] { } ->`; 5,066), minus queries that `mask_pii()`
would change (0), minus queries longer than 30 whitespace words (350 more); then the first 100 of
a seed-42 permutation of the sorted eligible ids (14,231). Counts and the sampled ids:
`results/20261128_230506_turkish_queries_sample.json`. The rule is a heuristic, so some
identifier-like tokens remain (rule 3 covers them).

The sample is therefore biased toward short, plain-language queries. This is acceptable because
Phase 8b compares the same queries in English and Turkish; it is not a sample of all test queries.

The English queries are docstring text from public GitHub repositories (CodeSearchNet; each
repository keeps its own license). They are committed only to make the Turkish experiment
reproducible (a logged exception to CLAUDE.md §2); the `source` column gives each query's
function URL, which names its repository, as attribution.
