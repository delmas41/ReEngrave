# 2.542 A staff's name printed above its left end is read (lane-2.542; STAGED GATHER, flag OMR_NAME_ABOVE_STAFF, default OFF)

## Cause and process lesson
CAUSE (GATHER, shared reader): `staff_labels_vision.margin_strip` crops only LEFT of the staff, so Jurgenson's later-system names (printed above the staff, 1 to 10 staff spaces right of its start) are never in any crop. The page-wide word reader does NOT hold them either: it files only words its direction lexicon knows. On the Tchaikovsky record it holds 2 of the 35 (`Tr. basso.`, `Tr basso`, category `part`, each filed against the staff BELOW the word's own, where it sits `below`). So this is NOT a connect in ADJUDICATE: it needed a new small-crop read (a handful of word-sized crops per system).
SECOND CAUSE, found on the way: the record's staff extent is late on some systems (a staff start 800 px too far right on Tchaikovsky 141/0, 138/0, 140/0, 144/1; Litolff 4/0), so any distance from "the staff's left end" must be measured on the ink (the middle line walked left), not taken from the extent.
PROCESS LESSON: the lexicon, not the reader, is now the ceiling. The reading of the 35 words is right on 25 and wrong on none; the 10 misses are 6 words the shared lexicon does not spell (`Pic.` x3, `Cel.`, `V. II.` x2; the lane did not touch the shared lexicon, which LEGACY also reads) and 4 reading misses. A lexicon gate is what kept the false population at nothing (below), and it is also why the landing test (28 of 35) is not met.

## Step 0 (no code until here)
Page-wide word reader (Q.DIRECTION_WORD) vs the 35 printed names: 2 held (as `part`, on the wrong staff), 33 not in the record. Place: all 35 names sit 0.3 to 4.0 spaces above the top line (the word's bottom to the line), start 1.3 to 9.5 spaces right of the staff's measured left end, 1.4 to 2.1 spaces tall, wholly inside the first bar (cell 0).
False-positive population (word-sized ink above the left end, before any gate; 22 later Tchaikovsky systems, 6 Litolff and 6 Brahms system starts; my look at crops, not hand-labelled): Tchaikovsky 118 word-sized groups (35 names; the rest note stems and heads, accidental tops, `Meno mosso`/`Tempo I.` at 10 spaces or more, `pp`, `dim.`, the boxed `C`, bars of `cresc.`), Litolff 36, Brahms 63 (tempo words, dynamics, letters, bar numbers, stems). Told from the names by place plus lexicon: 25 of 35 read and right, 10 not told (not 'wrong'): so the STOP line (fewer than 25) is passed, by the line itself.

| | printed | read right | wrong | missed |
|---|---|---|---|---|
| Tchaikovsky later systems | 35 | 25 | 0 | 10 |
Misses: `V. II.` 137/0 staff 1 (Surya `V. II.`, Tesseract `V. I.`: refused as disagreeing numerals) and 140/2 staff 3 (unread); `Viole` 140/2 staff 4 (read `V10 e.`); `Cel.` 140/2 (lexicon has no `Cel.`); `Timp. Des As` 142/1 (the word runs off the crop); `Pic.` 143/0, 143/1, 144/1 (lexicon has `Picc.`, not `Pic.`); `2. Tr. ten.` 142/1 (read `2. Fr. en.`: refused); `Cor. 3.4.` 143/0 (unread). With `Pic.`, `Cel.`, `V. II.` in the lexicon the count would be 29 on the same readings (ours, not run).
A wrong name was caught in the build: `Tr. en.` (half of `2. Tr. ten.`) resolved to the trumpet where the print names a trombone; a reader that resolves alone must now account for 0.6 of what it read (the lexicon's own `coverage`); that read is now refused.
Tchaikovsky systems printing no name: 0 names (1 refusal `not_in_lexicon`).
Litolff and Brahms 12 system starts: 1 name filed, Litolff p4/0 staff 10 `Basso` (tile 36 on the sheet): it is PRINTED above the bass staff (with `Vcl.` above staff 9, not read), and the left margin has nothing for that staff (`no_ink`), so by the print it is a name, not a false one; the lexicon gives `Bass voice` (the roster/orchestral-bass rule in `adjudicate_instrument` decides downstream; not run). It is the one place the flag would change a tuned plate: the manager/Sean should look at it. The landing test says 0 false names on the 12 tuned starts: 0 by the print, 1 new true name that changes Litolff output.

## What was built (flag OMR_NAME_ABOVE_STAFF, default OFF)
`tools/omr/staged/name_above.py` (pure core: ink, word groups, the nevers, two readers, `decide`) and `gather.gather_name_above_staff` (STAGED, called from the end of `gather_margin_labels` only when the flag is on). Files one more `Q.MARGIN_LABEL` observation on the staff (`detail.placement = above_staff_left`), so `adjudicate_instrument` reads it like any label; a refusal (`not_in_lexicon` / `ambiguous`) is filed with what was read.
The never, in a musician's words: never a tempo word, rehearsal letter, dynamic, playing instruction or bar number; never a word more than 10 staff spaces from the staff's start, or past the first bar; never a word nearer the staff above than this one (ink against ink: the first ink under the word down to this staff, the last ink of the staff above, not boxes); never a word the lexicon does not resolve to one instrument, or that the two readers (Surya, Tesseract, on word-sized crops only) read as different instruments, or that one reader resolves while the other reads a different part numeral; never one reader's half reading (coverage under 0.6); a name read in the left margin outranks it (agree: nothing filed; disagree: an abstention naming both instruments).
LEGACY unchanged: `margin_strip`, `staff_labels_*` and every LEGACY reader are untouched; the new module is imported only by `staged/gather.py`, and the call is behind the flag (default OFF: no code path runs).
Also: `reach.py` (module registered), `flow_map.py` (mark), `docs/flags-2026-09.md` (row), `tools/omr/tests/test_staged_name_above_2542.py` (15 tests, real read texts; two controls that can fail: the `V. II.`/`V. I.` numeral disagreement must refuse, a block touching the staff or beyond the reach or tall must be no word).

## Controls
- Real readings (Tchaikovsky crops) through `decide`: 9 pairs resolve to the right instrument by the print; the `V. II.`/`V. I.` real pair refuses (remove the numeral check and it names a violin I: it would fail).
- The record's own 2 `part` words would have named the wrong staff (the word reader files `placement: below`).
- Drawn-strip tests cover only the shape gates (stated limit; a drawn strip is not a real mark, rule 7): the ink of the real print is covered by the Step 0 run on page crops.

## Measure
1. Names read of the 35: 25 right, 0 wrong, 10 not read (table above). Print-only sheet (36 tiles, numbered, nothing drawn) + key: `~/Desktop/ReEngrave-manager-briefs/2026-12-14/2542-sheets/2542_names_above_the_staff_print_only.png`, `2542_names_above_the_staff_key.txt` (the key carries my look at the print and the lane's read; right/wrong is by the print, mine, labelled ours).
2. False names on the 12 tuned starts: 1 name (Litolff p4/0 `Basso`, printed; see above); on Tchaikovsky systems printing none: 0.
3. INJECTION (not a gather: the 21 names the lane read, on staves the margin read did not already name, were added to the saved Tchaikovsky gather rows as `Q.MARGIN_LABEL` observations, then re-adjudicated (every stage) and re-exported; OFF reproduces 2.538's OFF row for row). The movement is still cut in two at pdf 142 in both arms (`OMR_MOVEMENT_NEEDS_NAMES` OFF).
| | OFF | ON (injected) |
|---|---|---|
| movement 1 (pdf 136-141): staves held out | 8 | 3 |
| movement 1: notes written | 1663 | 1685 (+22) |
| movement 1: notes dropped `staff_not_identified` (pp 136-141) | 93 | 72 |
| movement 2 (pdf 142-145): parts named | 0 of 17 | 7 of 17 |
| movement 2: staves held out | 43 | 33 |
| movement 2: notes written | 109 | 159 (+50) |
| movement 2: notes dropped `staff_not_identified` | 985 | 750 |
| both: staves held out / notes written | 51 / 1772 | 36 / 1844 |
Parts in the file 17 and 17 in both. The notes gained were not checked right or wrong against the print (not checked). The 36 staves still held out are the unnamed staves (2.540/2.541), and the movement cut (2.538).

## Landing test, line by line
- At least 28 of the 35 read and none wrong: NOT MET: 25 read, 0 wrong (29 with `Pic.`, `Cel.`, `V. II.` in the shared lexicon, ours, not run).
- 0 false names on the 12 tuned starts and on Tchaikovsky systems printing none: 0 false by the print; 1 true new name on Litolff p4/0 (changes that plate's output) and 0 on the no-name systems.
- LEGACY output unchanged: by construction (untouched files; flag off); not measured by a run.
- Fast tier: NOT RUN (the coordinator's instruction, eight lanes on the machine). Run: `test_staged_name_above_2542.py`, `test_staged_wiring.py`, `test_flag_docs_match_predicates.py`, `test_flag_default_direction.py`, `test_flag_triage.py`: 66 passed in the combined run, after the one fix (flag row wording) the flag-docs test then passed again with my file (20 passed).
- `python3 -m tools.omr.staged.check`: TOTAL 247 ok (mine first read 249: `name_above.py` unregistered in `reach`, the gather function in no `flow_map` mark, two unread detail keys; fixed or dropped; main 247).
- `bar_truth` compare (Litolff p2, p3, Brahms p1) and `judged score-file`: NOT RUN: the flag is OFF and nothing changed on the OFF path; a run could not differ. With the flag ON they were not run either (the tuned-plate pages were read only as crops).

## Not run
Any whole-page gather or whole-page OCR; the new GATHER wrapper `gather_name_above_staff` on a live `pws` (the core `read_system` ran on page crops with the geometry read from the saved rows; the wrapper reads `pws.staves`, `cells`, `local` and was imported and checked by `check`, not executed); `bar_truth`; `judged score-file`; the fast tier; the full lexicon extension; tiles to Sean. Brahms system starts read 3 refusals of `no_reading` (not filed). Surya server: started in a `worker_session` with keep-alive 0 and stopped by the session (the shared llama-server processes of other lanes were left alone). Two heavy re-adjudicates (OFF, ON) ran in sequence while two other lanes' `lane_report` arms were also running (I waited for my tests, not for theirs).
Branch: lane-2.542.

## Round 2 (2026-12-15)

**Cause and process lesson.** Six of the ten Round-1 misses were not an OCR fault: the shared lexicon had no entry for the spellings this
Jurgenson print uses (`Pic.`, `Cel.`, `V. I.`, `V. II.`). A reader that finds the word and a lexicon that cannot spell it fail together and
look like a bad read. Lesson: when a new reader reaches words no margin ever carried, read its misses against the lexicon before
tuning the reader. A second lesson from the fix itself: adding `v i` / `v ii` made two readers that disagree on the numeral (`V. II.` vs
`V. I.`) both resolve to Violin, silently removing the numeral control; the control had to be rebuilt on the alias, not the instrument.

**(1) Spellings, as data** (`tools/omr/instruments.py`: Piccolo `pic`; Cello `cel`; Violin `v i`, `v ii`).
- LEGACY unchanged: all 118 distinct margin-label texts (968 labels) in the four saved records looked up before and after: 0 answers changed.
- Never-cases hold: `V.` alone, `Picture`, `Pickup` resolve to nothing; `Celesta` stays Piano; `Cello`/`Celli` stay Cello.
- Numeral control: `V. II.` against `V. I.` stays ambiguous (two parts). A numeral only Tesseract reads is refused unless Surya carries it
  (Tesseract read II as I at 137/0).
- The 35, re-decided on the saved readings (not re-read from the pages): **28 read, 0 wrong, 7 not read**; 0 false names on systems printing none.
  Not read: `V. II.` 137/0 (readers disagree), `V. II.` 140/2, `Viole` 140/2, `2. Tr. ten.` 142/1, `Timp. Des As` 142/1,
  `Pic.` 143/0 (OCR gives `, I ic.`), `Cor. 3.4.` 143/0.

**(2) `Basso` on Litolff p4 system 0 (staff 10).** In the saved record the staff already has: margin `no_ink`; instrument abstained
(`no_evidence`); slot 11 (family block); clef bass. So it has no name, only a place. The lexicon answers `Basso`/`Bass` as `Bass voice`
(family voice). Rule built: a name above a staff is never a voice on an orchestral score; refused, filed as an ambiguous abstention
(`why=voice_refused`, candidate `Bass voice`), counted. What the lexicon needs: an orchestral reading of `Basso` (the strings' bass) that
depends on the work; voice handling was not touched. Re-adjudicate of the saved Litolff record with the row injected anyway (as if filed):
exported file byte-identical to OFF (the voice is vetoed downstream); `judged score-file OFF ON --doc litolff`: **right -> wrong 0**, all
other change columns 0. Not built: a guard where a name above the staff conflicts with a lineup-carried slot (the lineup is known only at
ADJUDICATE; GATHER guards only against a margin name).

**(3) One real page, through export, flag OFF and ON** (staged CLI, `OMR_SURYA_KEEP_ALIVE=0`, one gather at a time).
- Litolff p4: exported files IDENTICAL (11 parts, 848 notes, 141 rests); ON filed 0 names, refused `Basso` (voice_refused) and counted one
  `not_in_lexicon` on system 1 staff 10.
- Tchaikovsky pdf 141 (one system, five staves): ON filed 1 name, `FI.I.` on staff 141/0/0 (Surya), resolves to Flute; parts named 4 -> 5
  of 5; staves held out 0 -> 0; notes 298 -> 298, rests 55 -> 55. The file differs only in that part's name.

**Disk.** My scratch folder holds 218 MB, `out/` in the worktree 1.1 GB (the whole shared scratchpad is 72 GB, not mine). Nothing deleted; no
whole-movement record copy written.

**Landing test, line by line.** 28 of 35 read, none wrong: yes. 0 false names: yes. LEGACY unchanged on saved margin labels: yes (0 of 968).
Right -> wrong 0: yes. Own tests (17) + lexicon/label tests (236) pass; fast tier NOT run (coordinator's order). `staged.check`: TOTAL 247 (not above 247).

## Round 3: what it files where no name is printed (2026-12-15)

**Question.** A GATHER reader landing ON also runs on pages with no name above the staff. What does the reader file there?

**Method.** The name-above reader ALONE (`name_above.read_system`, flag ON, real Surya + Tesseract on the 600 dpi page, no gather), staff geometry
from the saved records (Litolff and Brahms `20261213-night`, Mozart `20261214-third`: `staff_extent`/`staff_lines`/`staff_spacing`).
`first_bar_x1` was not passed, so the reader is a little MORE permissive here than in a gather (conservative for this question).
Pages: Litolff 1, 2, 3, 4, 6, 8, 9, 10, 11, 16 (the frozen sample 2, 4, 6, 8, 9, 10, 11, 16 plus the hand-checked 2, 3 and the opening
page 1); Brahms 0, 1, 4, 5, 8, 12, 14, 19, 25 (the sample 0, 4, 5, 8, 12, 14, 19, 25 plus hand-checked 1); Mozart 0-9. 56 systems, 608 staves.
One OCR job at a time, `OMR_SURYA_KEEP_ALIVE=0`; no `pkill`. An interrupted run (a Stop) finished on its own; nothing was redone.

**Every row filed: 1.** Litolff p8 system 1 staff 9: text `Vc .` (Surya; Tesseract `Ve .`) -> Cello. By my own look at the page (OURS, to be
confirmed by Sean's eye): `Vc.` really is printed above that cello staff, left end, on the print; the staff below it prints `Basso.`.
Right on the print. Brahms: 0 rows. Mozart: 0 rows.

**Candidates looked at and refused (59 word candidates in all, read by both readers):**
- `no_reading` (neither reader gave letters): Brahms 13, Litolff 9, Mozart 19.
- `not_in_lexicon` (letters, no instrument): Brahms 2 (`a 2`, `4lZ`), Litolff 5 (`Buss.`, `Nel.`, `HS`, `aoe`, `GOI`), Mozart 8 (noise, and
  page-header text read as `Page 2 of 1 ...`, `54 55 56 57 58`).
- `voice_refused` (the round-2 never): Litolff 2: p4 s0 `Bass` and p6 s0 `Bass .` -- both are the real `Basso` printed above the lowest staff; refused
  by design, counted, not named (the lexicon needs an orchestral `Basso`).
- `ambiguous` / `margin_and_above_disagree`: 0.
- Not counted: words that failed the shape gates (height, width, same-baseline, nearer the staff above, start within 10 sp of the left end)
  never reach OCR; this is the reader's first refusal and I did not count it per word.
- The words the manager named (Solo, `a 2`, div., tempo and expression words, rehearsal letters, dynamics, `1.`/`2.`, mid-line `Fag.`): `a 2` was read
  and refused (not_in_lexicon); no other of them reached the lexicon as a candidate on these pages, and none was filed.

**Landing line for this round: 0 rows filed where no instrument name is printed: MET (1 row filed on all of Litolff, Brahms, Mozart, and it is right on
the print).** No false row, so no new never and no new control was needed (the real-crop controls from rounds 1-2 stand).

**Limits, plainly.** (1) The reader alone does not run the gather's own guards (a name already read in the margin is never overridden): those only
remove rows. (2) Pages with no staff in the saved record are not covered. (3) `first_bar_x1` omitted, as said. (4) Whether Mozart's pages hold any name above
a staff was not checked by crop for the 0-filed pages beyond the refused candidates' texts. Scratch folder now 235 MB.

### Round 3, Litolff page 8 (system 1, staff 9: `Vc.` -> Cello)

**IDENTICAL.** The exported file (re-adjudicate and re-export of the saved Litolff `20261213-night` record, OFF against ON with the row injected as a
`Q.MARGIN_LABEL` observation, `OMR_SURYA_KEEP_ALIVE=0`, one whole-movement job at a time) is byte-identical: no staff changes part or name, 0 notes move.
- BEFORE the row: margin label `no_ink` (staves 8, 9, 10 of page 8 system 1); instrument abstained (`no_evidence`); slot 10 decided by `family_block`
  (the lineup carried by position among the strings); part P11 already `Cello` in the file (named by the slot's part join).
- AFTER the row: instrument `Cello` decided (`label`); slot 10 now `paired_by_name` (same value 10); staff 8's slot 9 reason moves `family_block` ->
  `forced_by_constraints` (same value 9); a `part_name` verdict `Cello` (`from_instrument`) is added. No value moved.
- Agrees with the carried slot: YES. This is the case the unbuilt ADJUDICATE guard was for; here the name and the carried slot AGREE, so the guard
  has nothing to refuse. It is still unbuilt: a conflicting name would still be applied at ADJUDICATE, so the case where they disagree is not
  covered (none occurs on the tuned plates).
- Right on the print (by my look at the crop, OURS): `Vc.` is printed above that staff and the staff below prints `Basso.`; Cello is right.
- `judged score-file OFF ON --doc litolff`: RIGHT -> WRONG 0; every other change column 0.
