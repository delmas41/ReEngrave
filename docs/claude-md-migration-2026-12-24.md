# CLAUDE.md migration, 2026-12-24

Sean (2026-12-24, asking for the documentation cleanup, ROADMAP 2.647): *"Have it simplify our Claude.md and move
what is helpful to secondary documentation"*. The 4,376-word `CLAUDE.md` (last at `e045f7c42`) became a 3,227-word
one. `git show e045f7c42:CLAUDE.md` is the old text. The October table is `docs/claude-md-migration-2026-10-13.md`.

**What moved, in one sentence:** every rule kept a plain sentence in CLAUDE.md under its old section and rule number;
its dates, Sean's quoted words, the lane that taught it and the worked examples went to `docs/rules.md`, which holds
sections 2 to 7 of the old file WORD FOR WORD under numbered headings. Nothing was dropped and no rule was reworded
into something weaker; where a sentence here is shorter than the old paragraph, the old paragraph is the full rule
and CLAUDE.md points at it with `[N.k]`.

**The check that nothing was lost** (run on the branch, 2026-12-24):

| check | result |
|---|---|
| every non-blank line of old sections 2-7 is in `docs/rules.md` word for word | 272 of 272 |
| every `*"..."*` quotation of Sean in the old file is in `docs/rules.md` | 12 of 12 |
| every `[N.k]` in the new CLAUDE.md is a `### N.k` heading of `docs/rules.md`, and every heading is pointed at | 39 and 39 |
| old sections 1 and 8, line by line, in the new CLAUDE.md | all but the header's four lines and one table row, both reworded (rows below) |

The third check is a fast-tier test (`tools/omr/tests/test_docindex_2_647.py`), with the word budget (3,300). The
first two were run once against the old file; they cannot be a standing test because the old file is history.

**Section and rule numbers did not change.** Code comments and ROADMAP rows that cite "CLAUDE.md section 6 'No lane
without proof of reach'", "CLAUDE.md §5", "rule 7" or "section 4" still resolve, both in CLAUDE.md and in
`docs/rules.md`.

**Tests that read CLAUDE.md** (`grep -rl "CLAUDE.md" tools/omr/tests` lists 30 files; 28 only cite it in a comment):
`test_docs_not_split_mid_sentence.py` (reads the file; passes on the new text) and `test_input_domain_gather.py`
(asserts the file exists). No test pinned a sentence that moved, so no test's target was moved and no guard was
deleted.

**Legend:** KEPT = the old words are still in CLAUDE.md. SENTENCE = CLAUDE.md states the rule in fewer words; the old
paragraph is in `docs/rules.md` at the heading given. LEFT = what is no longer in CLAUDE.md and is only in
`docs/rules.md`.

| old paragraph | now in CLAUDE.md | full text | LEFT (only in docs/rules.md) |
|---|---|---|---|
| **Header** "The spec ... restates no measurement ... stays short; the detail is in the docs §8 indexes" | KEPT, reworded: adds that each rule's history is in `docs/rules.md`, and the word budget | -- | "every number is produced by a tool it names or lives in a benchmark FINDINGS.md" is now "restates no measurement" (rule 9 says where findings go) |
| Header: read order | KEPT verbatim; one line added pointing to `docs/find-an-answer.md` | -- | -- |
| **§1** product, definition of done, north star, "Ask him" | KEPT verbatim | -- | -- |
| **§2 rule 1** brief from the tree | KEPT; adds `python3 -m tools.docindex dead <thing>` | 2.1 | "open the benchmark directory named after the thing" |
| rule 2 say which path | KEPT verbatim | 2.2 | -- |
| rule 3 ask first + **Find the cause, not just a fix** | SENTENCE (both halves) | 2.3 | his date 2026-10-21; "*why is this, and what does it teach us about our process?*" as a quotation |
| rule 4 one objective, three measures + **a lane reports exactly three things** + **tiles only for a real question** | SENTENCE (all three) | 2.4 | dates 2026-10-21, 2026-11-17; his words *"Only give tiles if you have real questions ..."*; "12" blind tiles; "in minutes; the whole movement is the overnight's job" |
| rule 5 reach before accuracy | KEPT verbatim | 2.5 | -- |
| rule 6 connect, never guess | KEPT verbatim | 2.6 | -- |
| rule 7 a control must be able to fail + real judged case + who says it's right + **check a count** + **a rate from another population** | SENTENCE (all five) | 2.7 | dates; the 2.288 r3 case; ROADMAP 2.295; "three of them were wrong in one day"; the 2.196 case |
| rule 8 a fallback never converts | KEPT verbatim | 2.8 | -- |
| rule 9 no new flag ... without a roadmap item | KEPT verbatim | 2.9 | -- |
| rule 10 the tree outranks every ledger | KEPT verbatim | 2.10 | -- |
| **§3** two readers | KEPT; the list of shared modules is now a pointer to `docs/staged-internals.md` §1 | 3.1 | the list "the detector, staff/system/measure extraction, the header readers, the text readers, the library" |
| §3 the stage table | KEPT verbatim | 3.2 | -- |
| §3 does the answer FOLLOW or is it merely BEST | KEPT | 3.3 | "(Sean, 2026-09-30)"; the pointer sentence to staged-internals (it is in §8) |
| §3 **Claim order** | KEPT, the rule whole | 3.4 | dates 2026-10-28/29; "(start and stop)"; ROADMAP 2.223 |
| **§4** nothing uncertain is ever written unmarked | KEPT | 4.1 | *"I don't want any hidden. I can't fix those."*; the section's date 2026-10-12/13 |
| §4 nothing boxed or seen is dropped | SENTENCE | 4.2 | his words of 2026-12-24 in full; "ROADMAP 2.639 audits the sites; not built" |
| §4 a note is an eighth only on evidence + the two exceptions | KEPT | 4.3 | date 2026-10-17; "(one head, or one chord on one stem)"; "(a black head with no stem joined, quarter or eighth: either, Sean 2026-12-09; ours, not built)" |
| §4 the written value comes from the shape; tuplets | KEPT verbatim | 4.4 | -- |
| §4 only a clef stands before the key accidentals | KEPT verbatim | 4.5 | -- |
| §4 the 95% bar is not fixed | SENTENCE | 4.6 | *"I am not tied to 95%"* |
| §4 **How inference decides** (four bullets) | SENTENCE (one paragraph: prior and cut-off; evidence by source; a refusal says how close) | 4.7 | date 2026-10-13; "near-misses go to Sean as blind tiles, which tell 'keep working' from 'wrong axis'"; the "before landing, ask" checklist |
| §4 **How a rule is worded**: say it as a musician would; specific only at a boundary; every rule states its never | SENTENCE (one bullet) | 4.8 | his words *"there is a trick to only being specific when it is required"*; the examples ("The stem touches its head", the second / two voices, "never over blank paper"); "the same sentence travels unchanged from ROADMAP row to brief, docstring, reason word and control" |
| §4 **Boxes identify; the ink is read** | KEPT, slightly shortened | 4.9 | his words of 2026-12-16; "a `[box+ink]` reader can still take its answer from the box centre, as a notehead's place does" |
| §4 **Measure the mark, not its box** + joining and separating go by ink | SENTENCE | 4.10 | his words of 2026-11-18 |
| §4 Sean's words are quoted with what they answered | KEPT | 4.11 | "(tile -> that symbol's convention)"; "The cases that exposed a fault are evidence, never the rule." |
| **§5** page facts and DECISIONS never quietly disagree | KEPT verbatim, with "page-facts is the one home" added | 5.1 | -- |
| §5 the seven conventions | KEPT, each shortened | 5.2 | dates and lane numbers; "(a majority of the system's staves is enough)"; "written plain"; "there is no far note without one"; "a scanned staff tilts and ~1 px decides a near-boundary pitch"; the `Hr.` / `Fag.` examples; "(catalog, roster, a clef-free range check)" |
| **§6** check yourself; grep before a question reaches Sean | KEPT; adds `python3 -m tools.docindex sean <words>` | 6.1 | the 2.204 case of 2026-10-28 |
| §6 **Compare like with like** + the comparable baseline | SENTENCE | 6.2 | date; "(a re-adjudicated record against a re-adjudicated record, never against an overnight gather or a cached run)"; "(the lane report's control line)" |
| §6 **Where** | KEPT, lightly shortened | 6.3 | -- |
| §6 **Lean lanes, one shared box** | SENTENCE | 6.4 | DECISIONS 2026-10-12 "HOW LANES RUN"; "Sonnet by default and Opus where it helps"; "plus small 2-page checks beside it (two small page gathers may run at once)"; "OCR servers are shut when a run ends (`OMR_SURYA_KEEP_ALIVE=0`)"; "or serial"; "test output quiet (pass count + failures only)"; "blind tiles and print checks are kept in full"; "never per-change whole-movement A/Bs" |
| §6 **Evidence** | SENTENCE | 6.5 | "Who says it's right" (it is rule 7); "(no arrows, never wider than the tile)"; "both ends of an arc, the staff a far head is counted from (2026-11-01: two tile sets could not be answered)" |
| §6 **Apply a ruling in the stage where its fact exists** | SENTENCE | 6.6 | the 2.306 r7 case; "(the page owner's ledger answer is deferred on most pages); check when the fact is filed before building on it" |
| §6 **Name the rule that owns the value** | KEPT | 6.7 | the 2.248 case |
| §6 **No lane without proof of reach** | KEPT, the three lines whole, shortened round them | 6.8 | his words of 2026-12-17; "(a cheap agent or the manager; a probe is not a lane ...)"; "asked of him on one sheet of six lost and six right: 'what makes these the same mark?'"; "where the three cannot be written it is not a lane yet"; "rounds are only for bringing what is built to its landing" |
| §6 **Every loss is counted by what caused it** | KEPT as the gate's last sentence | 6.8 | his words of 2026-12-22 in full; "a ranking, a lane's size and a landing's 'what moved'"; "a table by kind of mark is a description, never the ranking" |
| §6 **Landing** | SENTENCE | 6.9 | his words *"the testing is too much and slowing us down"*; "an A/B on a cached run or a dirty record is not a result"; "a default flip is not such a change"; "a landing brief names no gather"; "(and `PROJECT_BRIEF.md` where the state it describes moved) and, if it learned something general, a rule here or a DECISIONS line" |
| §6 **Three test-time rules** | KEPT, shortened | 6.10 | his *"Yes adopt them"* and what he was asked; "the landing's fast tier on the merged tree is the second whole run"; "reads the pages again only where code changed after the read"; "Agents build in parallel" |
| §6 **Tests** | KEPT verbatim | 6.11 | -- |
| **§7** the detector in one paragraph | KEPT verbatim | 7.1 | -- |
| **§8** the table | KEPT; rows added for `docs/find-an-answer.md`, `python3 -m tools.docindex`, `docs/rules.md`, this table; the `docs/data-flow.md` and `docs/ink-rules.md` rows shortened | -- | "by mark and by fact"; "convention / erasure workaround / double-count workaround / other ... ROADMAP 2.207" |
| §8 the tree diagram and the last paragraph | KEPT; one line added for `tools/docindex/` | -- | -- |

**Read this before trusting the short file on a fine point.** A SENTENCE row means the short form is enough to act on
in the common case, and the full rule decides the uncommon one. The rows where the LEFT column holds a real condition
rather than a date or an example are: rule 4 (twelve tiles), 4.3 (the stemless black head), 4.7 (the checklist before landing), 6.2 (what a comparable baseline is), 6.4
(the model for a lane; two small gathers at once; OCR servers; quiet test output; no per-change whole-movement A/Bs),
6.5 (what a tile must show), 6.8 (the sheet of six and six; "not a lane yet"; what rounds are for), 6.9 (a default
flip; a landing brief names no gather) and 6.10 (the second whole run). If the manager would rather have any of these
back in CLAUDE.md, it is one sentence each and the budget has room for about four.

**Why it is not shorter.** The brief asked for a three-minute file. With every rule keeping its own sentence the
floor is about 3,000 words: thirty-nine numbered rules, the stage table and the index of documents. The next cut is a
choice, not a tidy-up, so it is left to the manager: (a) section 5's seven conventions are page facts restated
(about 230 words; page-facts is their home, and a restated page fact is what went stale in the conventions registry);
(b) section 8's tree diagram (about 70 words); (c) "How inference decides" and "How a rule is worded" as two pointers
(about 250 words).
