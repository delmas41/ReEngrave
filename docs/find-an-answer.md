# Find an answer

One page: each kind of question, and the ONE place that answers it. This page holds no answers itself -- it points,
and where there is a command it gives the command. The commands read the documents as they stand, so they cannot be
out of date; a test fails if this page names a file or a command that is not in the tree
(`tools/omr/tests/test_docindex_2_647.py`).

Every command below is `python3 -m tools.docindex ...`, written `docindex ...` for short. It prints places
(`file:line`) and the headline that stands there; open the place for the answer.

| the question | ask | the home of the answer |
|---|---|---|
| **1. What has Sean said about X?** | `docindex sean WORD WORD` -- his rulings naming every word, newest first, his words as the file quotes them | a convention of the page: `docs/page-facts.md`. Any ruling: one dated line in `docs/DECISIONS.md`. A tile answer: the `answers.json` its DECISIONS line names |
| **2. What was already tried on this mark, and how did it end?** | `docindex mark` (the marks) then `docindex mark stem` -- page facts, rulings, every lane with its state, every probe and round | lanes: `ROADMAP.md` rows. Measurements: `benchmarks/<name>/FINDINGS.md`. Old rules and their fate: `docs/ink-rules.md` |
| **Is this idea dead?** | `docindex dead WORD` -- closed, dropped, parked, "not a lane", "do not rebuild" | `docs/page-facts.md` section 5 ("Tried and rejected"); the row or FINDINGS section the command names |
| **3. Where does lane N or probe XX stand, and where is its evidence?** | `docindex lane 2.631`, `docindex probe CG` | its `ROADMAP.md` row; its FINDINGS sections. Where its code is: `git merge-base --is-ancestor <branch> origin/main` -- the tree outranks the row |
| **4. What are we losing today, by cause, and what covers each cause?** | `docindex losses` -- the newest count by cause, largest first, with the lanes and probes filed on each. A fresh count: `python3 -m tools.omr.staged.loss_ledger` | the newest section headed "... recounted BY CAUSE ..." in `benchmarks/loss-ledger-2601-2026-12/FINDINGS.md` |
| **5. Which questions wait for Sean, and which did he pass over?** | `docindex waiting` (or `docindex waiting clef`) -- open; ours and never put to him; passed over; answered long ago, with the answer's place | the question stays where it was written; its state is one row of `tools/docindex/sean_questions.tsv` |
| **6. Is switch Y on, since when, what did it replace?** | `docindex switch OMR_Y` -- the default read from the code, its row in the flag table, its lane, its first commit | the code. `docs/flags-2026-09.md` is the table, kept in step by a test |
| **7. How do I run, test, measure, land?** | -- | run: `docs/running.md`. Measure and test tiers: `docs/measuring.md`. Land: `CLAUDE.md` section 6 "Landing" and `docs/rules.md` 6.9, 6.10. The derived checks: `python3 -m tools.omr.staged.check` |
| **8. Which rule owns this value?** | `docindex mark KEY` (its first block is the page facts that own the mark); `docindex sean WORD` | `docs/page-facts.md`; then the newest DECISIONS line on it. Where the value is read in the code: `python3 -m tools.omr.staged.flow_map --mark X` (`docs/data-flow.md`) |
| **What does the engraving book (Gould) say about this mark?** | open the private file, find the mark in its first table | `library/reference/engraving-rules/gould-rules-for-our-work.md` -- on this machine only, never committed or copied into a public file; a prior to test, outranked by Sean's rulings. The older registry: `docs/engraving-conventions.md` |
| **Why is this rule a rule?** | open `docs/rules.md` at the number CLAUDE.md gives in brackets | `docs/rules.md` |
| **What is in this long file?** | `docindex toc benchmarks/loss-ledger-2601-2026-12/FINDINGS.md` | -- |
| **Does this change work?** | `python3 -m tools.omr.staged.does_it_work --on OMR_X` (or `--off`, or no switch for a code change): his answered pages, right and broken | `docs/measuring.md`, "Does it work?" |
| **Did Sean already judge this mark?** | `python3 -m tools.omr.staged.judged score REC --doc litolff` | `data/hand-truth/` (generated; never edited by hand) |

## Before you ask Sean

1. `docindex sean` with two words of the question. 2. `docindex waiting` with one word: it may be answered, or he may
have passed over it. 3. grep `docs/page-facts.md`. Only then one plain question -- and when he answers, the DECISIONS
line, the page fact (same commit) and the register row.

## Before you propose a lane or a probe

1. `docindex dead` with the mark's name. 2. `docindex mark KEY`: read what was landed, what was closed and why.
3. `docindex losses`: is the cause still counted, and what was tried on it. 4. The proof-of-reach gate
(`CLAUDE.md` section 6; ink claimed or unclaimed is counted by `python3 -m tools.omr.staged.claim_readout ink`).

## What the index is, and is not

- It is a search of headlines with places. A state it prints beside a ROADMAP row ("LANDED", "CLOSED", "starts
  DROPPED, ends BUILT OFF") is the status word it found, printed with the row's own last words. The row is the truth;
  the tree outranks the row.
- "Nothing found" means these words found nothing. It never means nothing exists: try another word for the mark.
- A closed investigation may have been reopened by a later line (Sean, 2026-12-24: a first rule that fails goes back
  for another round). Read the place before quoting it as dead.
- Two things in it are kept by hand, each with a check: which words name which mark (`tools/docindex/tables.py`), and
  the state of each question put to Sean (`tools/docindex/sean_questions.tsv`). `python3 -m tools.docindex --check`
  at a landing lists every new line that speaks of a question to him and is in no row.

## How the documents divide the work

| document | holds | never holds |
|---|---|---|
| `CLAUDE.md` | each rule, one plain sentence | history, measurements |
| `docs/rules.md` | the history of each rule: his words, the date, the case | new rules without a sentence in CLAUDE.md |
| `docs/DECISIONS.md` | one dated line per ruling, append-only | measurements; edits in place |
| `docs/page-facts.md` | what is true of the printed page, with his words, date and scope | process rules; lane history |
| `ROADMAP.md` | one row per item: what it is, and its state | findings (they go in FINDINGS) |
| `benchmarks/<name>/FINDINGS.md` | every measurement | rulings (they are DECISIONS lines) |
| `docs/flags-2026-09.md` | every switch and its default | -- |
| `version_memory.md` | one entry per session: what changed | findings, rulings |
| `PROJECT_BRIEF.md` | the short "what and where" | state that moves |
