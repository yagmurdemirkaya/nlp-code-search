# Error labeling guide (Phase 9)

**Design B: AI pre-labeled, human-verified** (decided 2026-12-10, before any human label existed;
it replaces the earlier plan of two blind human labelers, for time reasons). Claude labeled all
**60** cases of the labeling subset (below; the export holds 120) with the categories and decision
order of this guide. Each case has **one** label: the **main cause** of the failure. Two
verifiers then check Claude's labels, **30 cases each** (10 per group): Yağmur and Toprak. Phase 9b
reports the agreement rate (agree / 60, per verifier and per group) and Cohen's kappa (textbook
§3.9) between Claude's labels and the final labels. Because verifiers see Claude's label first,
agreement is biased upwards (anchoring); the report says so.

## Files

| File | Use |
|---|---|
| `results/error_analysis_cases.md` | **Read here.** Every case: query, ranks, the correct function (MiniLM's 128-token cut marked), top-3 of BM25 c, MiniLM and UniXcoder, source link. |
| `results/error_labels_claude.csv` | Claude's labels: `row, id, group, claude_label, claude_reason`. Do not edit. |
| `results/error_verify_yagmur.csv`, `results/error_verify_toprak.csv` | **Verify here**, your own sheet only: 30 rows. Columns `row, id, group, claude_label, claude_reason, verdict, final_label, notes`; fill only the last three. `row` is the case number in the cases file. |
| `results/error_analysis.csv` | Full export (120 rows, all fields). Not needed for verification; do not edit it. |

`error_analysis.csv` and `error_analysis_cases.md` contain full third-party code, so they are
**not in git** (gitignored; the repo becomes public at submission). They were generated once, on
Yağmur's machine, and are sent to Toprak outside the repo, so that both read identical cases.
Put them into `results/` and run `python -m src.error_analysis verify` before verifying: it
compares both files with the SHA-256 recorded in `results/20261209_220622_error_analysis_export.json`.
Do not regenerate them yourself. Each function in them keeps its source repository's license
(linked); do not redistribute the files. The Claude sheet and the verification sheets hold no
third-party code and are committed.

## Labeling subset: the 60 cases

To fit the time budget, only 60 of the 120 exported cases are labeled (decided 2026-12-09,
before any labeling; Phase 9b results are reported as tendencies). The subset is the first 20
ids of each group in the **seeded draw order** (`default_rng(42)`, the same draw that produced
the export sample), listed here sorted by id. The draw order is used instead of the export's
id-sorted order because ids follow the raw file order, which is grouped by repository: the
first 20 by id would only cover the lower part of the id range. Recorded in
`results/20261209_222836_error_analysis_label_subset.json` (ids, rows, draw positions).

In `results/error_analysis_cases.md` each case heading is `## <row>. <id> — <group>`. Only the
rows below are labeled; skip the others.

**`bm25_fail_minilm_ok`** (export rows 1–40; these 20): 1 `test-001371`, 3 `test-001945`, 4 `test-002012`, 5 `test-002049`, 6 `test-002932`, 8 `test-004304`, 9 `test-005084`, 13 `test-010163`, 16 `test-010686`, 17 `test-010714`, 18 `test-011783`, 21 `test-012601`, 23 `test-014187`, 24 `test-014386`, 26 `test-015627`, 33 `test-018426`, 35 `test-018718`, 38 `test-019548`, 39 `test-020482`, 40 `test-021418`

**`minilm_fail_bm25_ok`** (export rows 41–80; these 20): 42 `test-000838`, 44 `test-003591`, 46 `test-004200`, 47 `test-005136`, 49 `test-006133`, 50 `test-006661`, 52 `test-007052`, 55 `test-008987`, 61 `test-012751`, 64 `test-013863`, 65 `test-014244`, 66 `test-014530`, 67 `test-014925`, 68 `test-016072`, 69 `test-016483`, 71 `test-016599`, 73 `test-016835`, 76 `test-017337`, 77 `test-017466`, 80 `test-020364`

**`both_fail`** (export rows 81–120; these 20): 84 `test-002569`, 86 `test-003626`, 88 `test-003936`, 89 `test-003941`, 91 `test-006978`, 93 `test-007712`, 94 `test-007837`, 97 `test-009074`, 98 `test-009119`, 100 `test-010051`, 102 `test-011292`, 104 `test-011429`, 105 `test-011483`, 108 `test-014823`, 109 `test-015429`, 110 `test-015631`, 111 `test-015659`, 112 `test-016133`, 114 `test-017218`, 119 `test-021290`

## Who verifies which rows

Split rule: within each group, in the seeded draw order, rows go alternately to Yağmur, Toprak,
Yağmur, ... (10 per group each). Recorded in `results/<ts>_error_analysis_verify_split.json`;
your sheet already holds exactly your rows.

**Yağmur (30)**
- `bm25_fail_minilm_ok`: 1 `test-001371`, 9 `test-005084`, 13 `test-010163`, 16 `test-010686`, 17 `test-010714`, 18 `test-011783`, 21 `test-012601`, 33 `test-018426`, 38 `test-019548`, 40 `test-021418`
- `minilm_fail_bm25_ok`: 42 `test-000838`, 44 `test-003591`, 49 `test-006133`, 50 `test-006661`, 65 `test-014244`, 67 `test-014925`, 68 `test-016072`, 69 `test-016483`, 76 `test-017337`, 77 `test-017466`
- `both_fail`: 86 `test-003626`, 89 `test-003941`, 94 `test-007837`, 100 `test-010051`, 104 `test-011429`, 108 `test-014823`, 110 `test-015631`, 112 `test-016133`, 114 `test-017218`, 119 `test-021290`

**Toprak (30)**
- `bm25_fail_minilm_ok`: 3 `test-001945`, 4 `test-002012`, 5 `test-002049`, 6 `test-002932`, 8 `test-004304`, 23 `test-014187`, 24 `test-014386`, 26 `test-015627`, 35 `test-018718`, 39 `test-020482`
- `minilm_fail_bm25_ok`: 46 `test-004200`, 47 `test-005136`, 52 `test-007052`, 55 `test-008987`, 61 `test-012751`, 64 `test-013863`, 66 `test-014530`, 71 `test-016599`, 73 `test-016835`, 80 `test-020364`
- `both_fail`: 84 `test-002569`, 88 `test-003936`, 91 `test-006978`, 93 `test-007712`, 97 `test-009074`, 98 `test-009119`, 102 `test-011292`, 105 `test-011483`, 109 `test-015429`, 111 `test-015659`

## How to verify

For each row of your sheet:

1. **Open the case** in `results/error_analysis_cases.md` (search for `## <row>.`). Never agree
   without opening the case.
2. Read the **query**, the **correct function's name and first lines** (note the MiniLM cut
   marker for dense failures), and the **failing method's top result(s)**: BM25 c for
   `bm25_fail_minilm_ok`, MiniLM for `minilm_fail_bm25_ok`, both for `both_fail`.
3. Go through the decision order below yourself and pick a label.
4. Then read Claude's `claude_label` and `claude_reason`.
5. Fill your row:
   - `verdict = agree` **only if you would have chosen the same label**; then `final_label` =
     `claude_label`.
   - Otherwise `verdict = change`, `final_label` = your code (1–7, different from Claude's), and a
     one-line reason in `notes` (e.g. "query is generic, many fits → 1").
   - A wrong reason with the right label is still `agree`; you may mention it in `notes`.

Rules:

1. Work on your own sheet only; do not discuss single cases with the other verifier until both
   sheets are complete. You may discuss this guide.
2. Change only `verdict`, `final_label` and `notes`. Do not edit the other columns or reorder rows.
   A plain text editor is safest; if you use a spreadsheet app, export as CSV (UTF-8).
3. `verdict` is exactly `agree` or `change`; `final_label` is one code `1`–`7` (no text, no `1.0`).
4. Check your sheet any time: `python -m src.error_analysis check-verify --verifier yagmur` (or
   `toprak`). It writes nothing and reports progress (done / agree / change / partial / empty) or
   the rule violations. When **both** sheets are complete: `python -m src.error_analysis
   merge-verify` writes `results/error_labels_final.csv` and the agreement log
   `results/<ts>_error_analysis_verification.json` (never overwrites).
5. Judge from what is shown: the query, the correct function, the returned functions, the ranks
   and the truncation information. Do not run any code from the cases (CLAUDE.md §5.1).
6. If a case takes more than ~5 minutes, decide, and write `unsure` in `notes`.

## What a case is

- **Query** = first paragraph of the function's docstring (CLAUDE.md §3 rule 1). **Correct
  answer** = the function itself, with its docstring removed. Ranks are from the final test run
  (full pool of 19,647 functions); a rank above 10 is a **failure**.
- **Groups** (sampled with seed 42, 40 each in the export, **20 each labeled**):
  - `bm25_fail_minilm_ok`: BM25 (tokenization c) failed, MiniLM found it in the top 10. Label why
    **BM25** failed.
  - `minilm_fail_bm25_ok`: MiniLM failed, BM25 succeeded. Label why **MiniLM** failed.
  - `both_fail`: both failed. Label the main cause for the case as a whole (usually something in
    the query/code pair, since both methods missed it).
- UniXcoder and hybrid ranks are shown as extra context only; do not label their failures.
- **Truncation**: dense models only read the first 128 tokens (MiniLM: 126 code tokens +
  [CLS]/[SEP]). In the cases file a line `# ==== MiniLM 128-token cut ... ====` marks where MiniLM
  stops reading. BM25 always reads the whole function.

## Decision order

Go through the questions in this order; **the first "yes" is the label.** The order puts data
and evaluation problems before model problems, so that we do not blame a method for a case it
could not have solved.

1. Does the query not describe what the code does? → **4**
2. Is one of the failing method's top-ranked functions equivalent to the correct one? → **3**
3. Could the query fit many different functions equally well? → **1**
4. (Dense failure only) Is the part of the code that matches the query after the 128-token cut? → **5**
5. Is the function's name misleading, or did a wrong function win mainly because of its name? → **6**
6. Do the query and the code describe the same thing with different words? → **2**
7. None of the above → **7** (the reason must say why)

## Categories

### 1 — Ambiguous or short query

**Definition.** The query is a correct description of the function but too short or too generic
to single it out: a reader who sees only the query could not tell the correct function from
several *different* functions in the top 10. Typical: 3–5 words, a generic verb + noun ("Return
the value.", "Get the name of the object."), or a description that depends on context the query
does not contain (class, library, "this" thing).

**Not 1 if** the returned functions do the same thing as the correct one (→ 3), or the query is
wrong for the code (→ 4).

**Example (illustrative, not from the sample).** Query: "Close the connection." Correct:
`def close(self): self._sock.close(); self._sock = None`. The top 10 holds eight other `close`
methods of different classes (database cursor, file wrapper, websocket). Each fits the query.

### 2 — Vocabulary mismatch

**Definition.** The query is specific enough and correct, but its words differ from the words in
the code (identifiers, strings, comments): synonyms, abbreviations, paraphrase or a
domain-level description of low-level code. Mainly a BM25 failure (no shared terms), but also
fits dense failures where the paraphrase is not bridged.

**Not 2 if** the name of the function is actively misleading (→ 6), or the query is too generic
(→ 1).

**Example.** Query: "Remove duplicate entries while keeping the original order." Code:
`def uniq(seq): seen = set(); return [x for x in seq if not (x in seen or seen.add(x))]`. No
code token matches "remove", "duplicate", "entries", "order".

### 3 — Equivalent or near-duplicate function returned (evaluation false negative)

**Definition.** At least one function ranked **above** the correct one by the failing method (in
the shown top 3, or plainly implied by the shown list) does the **same job** as the correct
function: same or near-identical code (copied across repositories or forks, a different version
of the same helper), or a different implementation of the same behaviour that answers the query
equally well. Under our single-answer evaluation (CLAUDE.md §3 rule 4) this counts as a miss,
but a user would be satisfied: the "failure" is in the evaluation, not the method.

**Not 3 if** the returned function only shares the topic or name but does something else (→ 1
or 6). Exact whitespace-normalized duplicates were removed in Phase 3, so expect small
differences (names, comments, one extra line).

**Example.** Query: "Convert a camelCase string to snake_case." Correct:
`def to_snake(name): return re.sub(r'(?<!^)(?=[A-Z])', '_', name).lower()`. MiniLM's top 1, from
another repository: `def camel_to_snake(s): return re.sub('([A-Z])', r'_\1', s).lower().lstrip('_')`.

### 4 — Docstring does not describe the code

**Definition.** The query (docstring summary) is a poor description of this function's behaviour:
it describes something else (copied or stale docstring), the class/module rather than the
function, only a side detail, a TODO/deprecation/placeholder note, a reference ("See
`foo`."), or formatting/markup left over after extraction. Even a perfect system could not match
query and code reliably.

**Not 4 if** the description is right but just short or generic (→ 1).

**Example.** Query: "Deprecated, use the new API instead." Correct: a 20-line function that
parses a date string. The query says nothing about dates or parsing.

### 5 — Truncated long function (dense failures only)

**Definition.** `truncated_minilm` is True (for `both_fail`: at least one dense model truncated)
**and** the terms or logic that match the query appear only **after** the 128-token cut, so the
dense model could not see them. The visible part (signature, setup, argument checks) does not
reveal the purpose.

**Not 5 if** the function is truncated but its name and first lines already match the query
(truncation then is not the main cause), or the failing method is BM25 only (BM25 reads the
whole function).

**Example.** Query: "Upload the generated report to the S3 bucket." Correct: a 90-line function
whose first 126 tokens build the report (pandas, formatting); the `boto3`/`upload_file` lines
come after the cut. MiniLM's top 3 are report-formatting functions.

### 6 — Misleading function name

**Definition.** The function name points in the wrong direction, and that explains the failure:
either (a) the **correct** function's name is uninformative (`run`, `process`, `helper`, `f`,
`handle`, `do_it`) or suggests a different purpose than the query and body, or (b) a **wrong**
function ranked above it mainly because its *name* matches the query words while its body does
something different.

**Not 6 if** the name is just a synonym of the query words (→ 2), or the wrong function really
does the same job (→ 3).

**Example.** Query: "Validate the user's email address format." Correct: `def check(self, value):
return EMAIL_RE.match(value) is not None`. BM25's top 1 is `def validate_user(user)`, which checks
account permissions, and ranks high because of "validate" and "user".

### 7 — Other

**Definition.** The main cause fits none of 1–6. Examples: tokenization artefact (e.g. a query
term split oddly), very short code (one-line wrapper) with nothing to match, non-English query
text, a ranking that looks random with no visible reason. **Always give a short reason** (Claude's
`claude_reason`, or your `notes` when you change a label to 7).

**Example.** Query: "Liest die Konfigurationsdatei ein und gibt ein Dictionary zurück." (German;
Latin-script non-English queries pass the language filter, CLAUDE.md §3 rule 3). Correct:
`def load_config(path): with open(path) as fh: return json.load(fh)`. Note: "non-English query".

## Notes column

Short, English or Turkish: for `change`, the reason (required); otherwise optional: a second
cause ("also 5"), `unsure`, or a remark on Claude's reason. No personal data; refer to code by id
or function name.
