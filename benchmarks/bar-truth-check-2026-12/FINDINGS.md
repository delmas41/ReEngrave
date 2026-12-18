# 2.475 — Sean's bar truth as a standing check, pitch included (tooling only; no reader, no exported byte)

Manager-written from the lane report of 2026-12-13. Branch `lane-2.475` 8f00f1029. Module `tools/omr/staged/bar_truth.py`
(`score`, `compare`, `naturals`, `refresh`); controls in `controls.py` beside this file. Truth = Sean's answered bars.

## Cause and lesson
- The replay of Sean's answers (`judged`, `judged_claims`) never compares pitch; the 2.448 scorer matched a bar by measure number, which
  drifts on the whole-movement file. This check matches BY PLACE: each written note's `rg` stamp gives (page, system, staff, cell), so it
  works unchanged on a page read, a lane arm and the night file. Padding bars with no glyph take their place from their part's sequence
  only when both neighbours agree; a bar is chosen by its stamped pitched notes first (a part's padding rest carries another staff's stamp).
- **What it still cannot see is the lesson:** truth covers Litolff p2, p3 and Brahms p1 only. Brahms p22, where 2.453's wrong cello clef
  sat, has no truth -- this check would NOT have caught that error. A gate's number is only as wide as the pages and kinds it names.

## Built
- Kinds: pitch, value, rest, extra, tie, slash, slur, staccato, dynamic, word, hairpin, fermata, clef; each wrong split plain / blue / red;
  each move between two arms listed by place (right->wrong, wrong->right, unwritten->wrong, right->gone).
- `data/hand-truth/bars/` on the branch: read-only copies (manager checked: blob-identical to `origin/claude/bar-truth-2448-e2cf67`);
  `bar_truth refresh` re-copies with `git show`. `truth_store.py` not copied (needs the 125k-line `TRUTH-STORE.json`).
- Sean's 12 naturals: kind `natural`, found by cell plus overlapping page box, never by glyph id alone.
- Wired: `lane_report` (a section under each plate's judged lines + a closing `BAR TRUTH CHECK` line); `compare_20261029.sh` section 4b;
  `readme_20261029.py`; a paragraph in `docs/measuring.md`; registered in `reach.NOT_A_STAGE`. 9 fast tests.

## Controls (the lane's runs)
- (a) PASS: on real page reads all 13 kinds equal the session's `score.py`. Litolff p2 pitch 37 wrong / 33 unread / 461 right, tie 4/17/50;
  p3 (`--context 2`) pitch 41/14/335; Brahms p1 pitch 24/28/501. Read note by note (the scorer read ties per chord) p2 ties are 11/17/43;
  `--legacy-chord-tie` reproduces the old reading.
- (b) PASS, one difference explained: page read and whole-movement file give identical items on Litolff p2 (1554) and p3 (1182); Brahms p1
  differs in 1 of 1753 (one tie, beat 0 E4, system 1 staff 6 cell 7: the page read re-adjudicates, the file is the saved verdicts).
- (c) PASS: 12-10 -> 12-13 ties wrong->right 9 (Bassoons and Viola 36; Flutes 52, Cello&Bass 49, Clarinets 53, Horns 53/54/66/67); arms
  swapped, the same 9 go right->wrong.
- (d) PASS: all 12 naturals score WRONG on the 12-13 night (and 12-10): 9 plain, 3 blue; 11 Brahms, 1 Litolff p2.

## 12-10 -> 12-13 on Sean's bars (12-10 record re-exported by the 12-13 tree, like with like)
| plate, kind | moves |
|---|---|
| Litolff p2+p3 pitch | right->wrong 0; wrong->right 3; unwritten->wrong 1; wrong->gone 1 |
| Litolff p2+p3 tie | wrong->right 9; unwritten->wrong 1 |
| Litolff p2+p3 value | right->gone 1 |
| Litolff p2+p3 slur | right->wrong 1; wrong->right 2 |
| Brahms p1 pitch | right->wrong 0; unwritten->wrong 1 |
| Brahms p1 extra | right->wrong 4 (all plain); wrong->right 5 |
| Brahms p1 slur | wrong->right 2; right->gone 2 |
| Brahms p1 hairpin | right->gone 1 |
Against the 12-13 night, all written plain: Litolff p3 Clarinets bar 54 beat 0 (Sean F5; nothing before; now G5). Brahms p1 Flute bar 9
beat 1.5 (Sean Ab6; nothing before; now a rest); extras Flute bar 9 Ab6, B5 and a rest, Bassoon bar 11 B3. With 12-10's own night file
also Litolff p2 Viola bar 45 beat 0 (Sean Eb3; nothing before; now a rest).

## What it cannot see
- Pages without truth (everything but Litolff p2, p3, Brahms p1). The frozen sample holds Litolff p2 only, so a lane report scores one
  page of three unless p3 and Brahms p1 are read too.
- Kinds his answers do not sweep: stems, beams, flags, dots as their own kind; clef/key/meter where his bars carry none.
- A page read with no meter page loaded writes whole rests as four quarters: p3 needs `--context 2`.
- The naturals only where the arm holds the page.

`staged.check` TOTAL 251 -> 251. Not done: `docs/data-flow.md` not regenerated (the module reads only MusicXML); the full lane report was
not run end to end (wiring exercised through `moves_for_arms`, `lines_for_report` and the tests).

## Manager's check (2026-12-13)
Re-ran `compare` on the 12-13 compare's traced `rank/*-all` files for both plates, the swapped arms and the naturals: every figure above
reproduces. The check needs the TRACED export (rg stamps); on a plain night MusicXML it sees no truth page. It first printed "right->wrong 0
on page(s) NONE" there, which read like a pass; fixed at 47d6429e9: it now prints `BAR TRUTH NOT CHECKED`, no figure, and exits 1; where
only some truth pages are held the closing line names the pages NOT SEEN. A check that saw nothing must not print a zero.

## 2026-12-18 -- TODAY'S READER AGAINST SEAN'S NEW LITOLFF TRUTH: six pages, 1,994 bars (the manager's run)
Sean, 2026-12-17: *"I am currently landing over 2000 more bars of truth on Litolff. Wait till those have landed and
then run the reader to compare to that"*; 2026-12-18: *"The truth has landed, run the comparison"* (main 340b8d16e:
Litolff pp 2, 3, 4, 6, 8, 9, 10; Brahms pp 1, 4).
WHAT WAS SCORED: STAGED, the whole pipeline's exported file, main at e05e3d7a6 with every switch at its default --
the shared OFF reading of the frozen page sample gathered 2026-12-17 night
(`library/_shared-records/sample-baselines/<commit>/litolff/litolff.off.musicxml`); main's later commits change
nothing written (2.597 landed with its switches off). One command per page:
`python3 -m tools.omr.staged.bar_truth score --plate litolff --page N FILE`. Raw output per page:
`data/reader-main-e05e3d7a6-2026-12-18/`. Bars found by place: all answered bars on every page (352, 286, 407, 300,
319; page 4 the rest of 1,994).
NOT SCORED: Litolff p3 (truth exists; not a sample page, no current read); Brahms pp 1 and 4 (the Brahms baseline
is still gathering). PAGE 4 WAS SCORED WITH A SCRATCH PATCH: its truth writes `Ab5!` / `Bb4!` ("the flat is printed
though the key gives it") and `bar_truth._pitch` on main raises on the `!`; the patch drops the `!`, so that
printed accidental is not checked. The scorer needs the `!` taught to it (owed).

                 right   of      %      wrong (hidden)   unwritten (hidden)
  pitch          2976   3441   86.5     298 (130)        167 (53)
  value          3235   3430   94.3      28 (2)          167 (53)
  rest           1065   1123   94.8      15 (0)           43 (17)
  tie             245    417   58.8      80 (27)          92 (40)
  slur (each)      28     89   31.5      29 (18)          32 (11)
  dynamic         267    334   79.9      43 (33)          24 (5)
  word             48    101   47.5      16 (9)           37 (28)
  staccato         67    104   64.4      18 (16)          19 (7)
  fermata          52     62   83.9       6 (3)            4 (2)
  clef              6     17   35.3       7 (5)            4 (2)
  extra notes written that he does not print: 52 (5 hidden)
  ("hidden" = written plain, or missing, in a bar the file does not mark)
  pitch right by page: p2 91.0%, p4 85.8%, p6 81.1%, p8 88.5%, p9 93.6%, p10 82.0%.

FIRST LOSSES, each error counted once at its first cause (the SCORER'S labels: good for sizing, each to be checked
against bars before it briefs a lane): 762 first errors (335 hidden, 427 marked) behind 1,224 wrong or unwritten items.
  note: accidental only          123 (hidden 64)   + 72 hang on these
  note one step off              105 (hidden 38)   + 57
  chord member missing            80 (hidden 52)   + 145
  rest or value                   73 (hidden 18)   + 43
  note missing alone              68 (hidden 1)    + 110
  dynamic's own                   57 (hidden 37)
  other mark's own                57 (hidden 37)
  word's own                      48 (hidden 36)
  tie's own                       35 (hidden 17)
  slur's own                      34 (hidden 16)
  extra note                      32 (hidden 5)
  note two or more steps off      18 (hidden 2)    + 20
  slash's own                     13 (hidden 10)
  note written as a rest          11 (hidden 2)    + 9
  shifted: no early event found    8
A CONTROL THAT FAILED, AND WHAT IT TEACHES: scoring a lane's ONE-PAGE gather against this truth is not like with
like -- lane 2.593's kept one-page files for pp 6 and 8 score "rest wrong" 48 and 162 where the nine-page baseline
scores 4 and 4 on the same pages (a page gathered alone loses the context the baseline's loaded page gives it;
one of the p8 files is the gather whose instrument names the OCR misread). A lane is scored against his truth
from a sample read made the same way as the baseline, never from a lone page.
BRAHMS p4, ADDED WHEN THE BRAHMS BASELINE WAS SAVED (same commit, same command, `--plate brahms --page 4`): the 39
bars he has answered so far, all found. Pitch right 117 of 123 (wrong 5: hidden 2, blue 3; unwritten 1 hidden);
value right 121 of 123; rests 48 of 48; staccato 18 of 20; dynamics 3 of 6; words 0 of 4; one extra note (blue).
16 first errors (10 hidden): word's own 4, dynamic's own 3, accidental only 3. Small: 39 bars. Brahms p1 is not a
page of the frozen sample and has no current read. THE SHARED BASELINE IS COMPLETE: both plates saved for main
e05e3d7a6 (`library/_shared-records/sample-baselines/e05e3d7a6.../{litolff,brahms}/`, Litolff 93 min, Brahms 106 min).
INSIDE THE FIVE BIGGEST FIRST CAUSES (the manager's script over the scorer's per-item output, `--json`; his value
against ours, grouped by page and staff; nothing here is checked on the print yet):
  ACCIDENTAL ONLY, 123 (64 hidden) IS NEARLY ONE THING: his note is NATURAL and ours carries the key's flat in 83
  (B4 for our B-flat4 27 times, A3 for A-flat3 18, B2 for B-flat2 16, A5 for A-flat5 9); his note is SHARP and ours
  is plain in 32 (F-sharp 20, G-sharp 5 ...); the reverse (his flat, ours plain) only 8. So about 115 of 123 are a
  natural or a sharp that stands on the note -- printed on it, or still in force from earlier in the bar -- and
  did not reach it. Clarinet 31, Bassoon 27, Violin 17, Oboe 15, Cello 13; pages 6 (40), 10 (31), 8 (25) carry most;
  they come in runs (the same letter on the same staff of a page 4-7 times), 29 stand alone. Which of three it is
  -- the sign never read, read and given to another note, or read and not carried through its bar -- is NOT known.
  CHORD MEMBER MISSING, 80 (52 hidden), drags 145 more items (ties, slurs, values): the largest by what follows.
  Winds first (Bassoon 15, Flute 13, Oboe 11, Clarinet 9), then Violin 9, Horn 7; pages 10 (24) and 6 (21).
  ONE STEP OFF, 105 (38 hidden): even across pages (9-22 each) and staves (Flute 16, Bassoon 15, Clarinet 13,
  Violin 13, Viola 10); ours higher 62, lower 43. No single likeness shows at this grain. Lane 2.593 (a head's
  place from its ink) is on part of it; its wide read scored against this truth says how much.
  NOTE MISSING ALONE, 68: 67 are in marked bars (he can see them); + 110 hang on them. REST OR VALUE, 73: 55 marked;
  Oboe 20, Flute 13.
THE SCORER NOW READS `!` (2026-12-17, Sean: *"You session can handle the communication and fix"*): `bar_truth._pitch` is
brought in step with the 2.448 session's `benchmarks/bar-truth-2026-12/fill.py:_pitch` (same regex, same return: the
flag is true for a natural or a `!`); `tools/omr/tests/test_bar_truth_printed_sign_2_448.py` parses every bar of his
Litolff page 4. Page 4 re-scored with the real scorer = the scratch-patch score line for line, so the table above
stands. STILL NOT CHECKED: that our file PRINTS that courtesy sign (the flag is carried, nothing scores it yet).
FOR THE 2.448 SESSION (a direct note to it was held and expired undelivered): when `fill.py`'s grammar gains a token,
mirror it in `bar_truth.py` (`_pitch` / `parse_bar`) in the same landing, or name the token in the landing commit.
Fast tier on this tree: 13,777 passed, 24 skipped, 6 xfailed, 1 failed -- the flow-map freshness test, which fails in
the manager's checkout only because surya is not available there (4 lines about `bar_number_text.surya_available()`),
not from this change.
INSIDE "CHORD MEMBER MISSING", 80 (the manager's pre-check from his truth, 2026-12-18; not checked on the print):
59 of the 80 are HOLLOW (half-note) chords, 75 of 80 are two-note chords; the missing note stands a third from its
partner 35 times, an octave 25, a second 7; top note missing 37, bottom 42; 30 of the hollow ones are tied; winds
first (Bassoon 14, Flute 9, Oboe 7, Clarinet 6 hollow), Violin 8. Black chords 21 (thirds 7, octaves 7).
So this is the held, tied two-note wind chord in hollow heads that 2.563, 2.571, 2.573, 2.574, 2.584 and 2.592 r3
each met ("sixth ink lane to stop at this wall; no seventh", ROADMAP 2.584) and that lane 2.593 (a head's place from
its ink; its open-arc chord-member switch) is on now. NO NEW LANE OPENED: 2.593's full-sample read, scored against
this truth, says how many of the 80 remain; what remains is then looked at as hollow thirds and hollow octaves apart.

## Both publishers side by side (the manager, 2026-12-17 night, on Sean's *"Check out our truth page data on Brahms and Litolff to help you decide. Stay big picture"*)
Litolff: his six new pages (1,994 bars) against the saved read of main e05e3d7a6. Brahms: page 1 (202 bars) against a
read of main made 2026-12-17 18:13 (`scratchpad/main/brahms.main.musicxml`; scores in `data/.../brahms_p1_main_read_1217.json`)
plus page 4 (39 bars) against the saved read. The scorer's labels; not checked on the print. Right, of what he has:

| kind | Litolff | Brahms | lost on both? |
|---|---|---|---|
| playing words | 48 of 101 (48%) | 20 of 40 (50%) | YES -- half, on both |
| slurs | 28 of 89 (31%) | 57 of 84 (68%) | yes |
| ties | 245 of 417 (59%) | 101 of 121 (83%) | yes |
| dynamics | 267 of 334 (80%) | 45 of 63 (71%) | yes |
| hairpins | (few on these pages) | 59 of 81 (73%) | Brahms |
| staccato | 67 of 104 (64%) | 31 of 34 (91%) | Litolff |
| notes, pitch | 2,976 of 3,441 (86.5%) | 715 of 745 (96%) | Litolff mostly |
| note lengths | 94% | 97% | no |
| rests | 95% | 265 of 277 (96%) | no -- our best-read kind on both |

OURS: what is lost on BOTH publishers is the marks around the notes -- words, slurs and ties, dynamics -- and those
are where a rule can generalise. Wrong and missing notes are the largest count (465) but are mostly Litolff's ink
(hollow heads, filled naturals, signs touching heads). Rests are read at 95% on both; a rest lane is justified by the
red bars it clears (32 bars wrong only for the rest), not by its size.
