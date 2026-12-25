# Documentation cleanup (ROADMAP 2.647) — FINDINGS

Sean, 2026-12-24: *"Can you have 1 fable agent looking over all our lanes, probes, attempts through our builds and try
to clean up all our documentation so that when a question comes up it is easy and clear to find answers."* and *"Have it
simplify our Claude.md and move what is helpful to secondary documentation"*.

One Fable agent, branch `docs-cleanup-1224`, head 5f308bd33 (NOT on main at this filing). Filed by the manager from the
agent's final message (a hook refuses a subagent's report files). **Checked by the manager** (2026-12-24, about 21:50):
the branch's diff (60 files; no file under `tools/omr/staged/` touched; merges cleanly into main today); the new
CLAUDE.md read in full (3,227 words against 4,376); `python3 -m tools.docindex --check` in the agent's worktree prints
"0 dead pointers, 0 empty marks, 0 question lines not in the register"; `docindex waiting` and `docindex mark tie`
answer from the live documents. **Not checked by the manager:** the 231 register rows one by one; that `docs/rules.md`
holds the old sections word for word (the agent's script says 272 of 272 lines and 12 of 12 quotations); the six new
page-facts lines against DECISIONS (the agent's script says every quotation is a substring).

## Cause and process lesson (the agent's, from the files)

- **Cause.** Every document is appended to and none is ever folded. A result is written three times the hour it
  arrives (a FINDINGS section, a note pasted into its ROADMAP row, a version_memory entry); a ruling two or three times
  (DECISIONS, page-facts, a dated paragraph in CLAUDE.md). The copy easiest to append to grows, and it is not the copy
  a later reader opens first.
- **Counts on e045f7c42.** ROADMAP row 2.601 is 48,591 characters and holds 84 pasted notes, 54 of which name the
  FINDINGS section they repeat; 29 rows over 6,000 characters hold 295 KB of the file's 1.8 MB; 46 START HERE blocks
  (118 KB) stand above the rows; version_memory is 589 entries; CLAUDE.md regrew from about 1,800 words on 10-13 to
  4,376. Of 768 ROADMAP rows, 185 open with one status word and end with another and 86 have none. 86 questions to
  Sean are still written as "owed" or "waiting" though his answer is on file elsewhere.
- **Process lesson.** An appended record needs either a reader that answers from the whole record each time, or a
  budget that fails loudly. CLAUDE.md now has the budget; the other files get the reader. The habit to adopt: a result
  is filed once, in its FINDINGS section; the ROADMAP row gets a status word and a pointer, not a summary.

## What was built (Phase 1, on the branch)

- **`python3 -m tools.docindex`** — the index: `sean WORDS`, `mark KEY`, `lane N`, `probe XX`, `losses`, `waiting`,
  `switch OMR_X`, `dead WORDS`, `toc PATH`, `--check`. It keeps no copy: every call reads DECISIONS, ROADMAP,
  page-facts and every FINDINGS heading as they stand. A command and not generated pages, because the sources are
  appended to many times a night and a committed page would be stale within the hour.
- **`tools/docindex/tables.py`** — hand-kept words for 28 marks and the status and question words; a fast-tier test
  fails if a mark's words name nothing in the tree. Headlines that name no mark are listed as unsorted (4,754), never
  dropped.
- **`tools/docindex/sean_questions.tsv`** — the hand-kept register of questions to Sean, 231 rows: asked with no
  answer found 79; our reading never put to him 43; passed over 7; answered elsewhere 86; not a question 16. A test
  fails if a row's words are no longer in the file it names; `--check` lists any question line in the live documents
  that is in no row.
- **`docs/find-an-answer.md`** — the front door: each kind of question, then the one command or home.
- **`tools/omr/tests/test_docindex_2_647.py`** — 20 tests, about 13 seconds. The documentation set ran 153 passed, 1
  failed: `test_flow_map_2_331`, not from this branch (a fresh build prints `surya_available()=OFF` in that worktree:
  the page test depends on machine state).
- **CLAUDE.md** — 4,376 words to 3,227; a test holds it under 3,300. The eight sections and ten rule numbers are
  unchanged; each rule is a plain sentence ending in a `[N.k]` pointer into **`docs/rules.md`**, which holds the old
  sections 2 to 7 word for word. The migration table is `docs/claude-md-migration-2026-12-24.md`; it names three
  further cuts (about 550 words) left to the manager.
- **`docs/page-facts.md`** — the six rulings Probe CQ found only in DECISIONS, each in his dated words (11-18 a beam
  is always straight; 11-20 a clef claims only its own ink and a mid-line treble clef needs its spiral; 11-22 a clef is
  read, never assumed; 12-15 an unnamed system has the staves of the one above, "not a strict rule"; 12-15 two
  instruments on one note name, "Not always"; 12-21 the arc carries the accidental, marked not yet settled). The
  articulation line now says it is ours and undated and points to the 12-22 ruling.
- **Four stale statements corrected**, each checked against the tree: `docs/running.md` (the 4.1 import is merged),
  `docs/detector.md` (STAGED routes weights too), `docs/staged-internals.md` (`check` writes its file only with
  `--write`), `PROJECT_BRIEF.md` (Phases 3 and 4 no longer "wait"). 43 handoff and next-steps notes carry a one-line
  HISTORICAL banner; their text is unchanged.

## Left for the manager

- `page-facts-candidates.tsv`: 57 rulings the helpers could not find in page-facts by grep (not verified one by one;
  about 20 look firm). `stale-statements.tsv`: 10 left (the flag counts and the `OMR_IMGSZ` default are Probe CO's
  ground). `docs-folder-survey.tsv`: 130 docs classified. Ten of Probe CQ's eleven undated page-facts bullets are still
  undated; the line 177 quote was not checked.
- Two pairs a human should read together: page-facts "DROPS the loser, never relocates it" beside DECISIONS
  2026-10-06 *"All note heads should be found and written on their staff"*; DECISIONS 2026-09-23 "hold the bar out"
  beside 2026-10-19 "written in red".
- `docs/engraving-conventions.md` — proposed, not decided: mark it historical with page-facts the single home (frozen
  since 2026-10-14, nine entries read the old way; against: `staged/check.py`, `staged/inferences.py` and
  `review/feedback.py` import the registry).

## Phase 2 — proposed, NOT applied (the four live files)

1. Row 2.601: the status cell becomes one line naming `loss_ledger`, `docindex losses` and `docindex toc`; the 84
   notes move word for word, in order, into a new last section of the ledger FINDINGS (30 of them name no FINDINGS
   section and may be the only home of what they say, so they move rather than get cut). Check: every bold run of the
   old row is a substring of the new FINDINGS; register rows re-pointed.
2. The other 28 oversized rows: the same move into each lane's own FINDINGS when the row is next touched; new rows
   start with one status word and a date and stay under 3,000 characters, with a test.
3. The 46 START HERE blocks: all but one move word for word to `docs/history/` (62 register rows point into them and
   are re-pointed in the same commit; byte counts match).
4. Ledger FINDINGS: do not split it (every pointer is by heading); six lines at its top name `docindex toc` and
   `docindex probe XX`.
5. DECISIONS: no line touched; two optional header lines naming `docindex sean` and `docindex mark`.
6. version_memory: September (105 entries, 339 KB), then October and November, move to `docs/history/`, folding in
   the 108 entries that stand out of order at the end; the pieces concatenated in order are byte-identical to the old
   file. From now on an entry is what changed, its row and its commit.
7. PROJECT_BRIEF: keep about 60 lines; the rest word for word to `docs/history/`.
8. Landing brief: add `python3 -m tools.docindex --check`; when Sean answers, the DECISIONS line, the page fact and
   the register row go in one commit.

## Limits (the agent's)

`dead` is a word search (it finds 86 of the 140 DECISIONS lines the helpers judged closed and lists 155 they did not).
`losses` parses the 12-24 recount; on a recount in another form it says it cannot read it. Register states are the
helpers' reading, spot-scanned only; "open" means no answer was found. Not read: the bodies of the 420 benchmark
FINDINGS (headings only), ROADMAP rows in full, most of version_memory, the chronicle, the flags doc,
`docs/engraving-conventions.md`, any code comment, page or crop. DECISIONS was read in full by four helpers, not by the
agent. Helper outputs: `/private/tmp/claude-501/s/939606582134/scratchpad/docs-cleanup/`.
