# 2.485 — the yardstick says what Sean can SEE; a hidden note keeps its time. BUILT (tooling: `bar_truth.py`; no flag, no exported byte).

Manager-written from the lane report of 2026-12-13. Branch `lane-2.485` ef3c76517. Manager checked: the branch changes `bar_truth.py`
(+180), its test file, real-case controls and one paragraph of `docs/measuring.md`; 34 tests pass in the two bar-truth files; the new
`score` and `compare` re-run by the manager on the 12-13 rank files reproduce the lane's figures (below); `compare` with the symbols
files on brahms no longer crashes.

## What was wrong, and the lesson
- SEEN: "plain" meant the NOTE's own colour. 27 of the 29 Brahms p1 plain extras stand in bars the file marks red.
- TIME: `print-object="no"` notes and `<forward>` were skipped without their time; the voice after them slid and scored as an extra
  note plus an unread one.
- **Lesson:** a count of "plain" is not a count of what Sean cannot find.

## What changed
Every wrong or unwritten case carries `seen`: RED or BLUE by the note's own colour first; else IN A MARKED BAR if its own part's bar
carries a red `<words>` or `<bracket>` (does not add up, unread, unread note, clef?, key?, arcs, brackets, unread text); else HIDDEN.
The old `flag` stays in the JSON. `score`, `compare`, the FAIL lines and listings print HIDDEN first; the gate still fails on any
right->wrong or unwritten->wrong. Hidden notes and `<forward>` keep their time and are never scored as notes (the timed items match
2.482's `fixscore.py` exactly: 1751 and 2732). The `compare` crash: integer tile ids joined as strings, reached only when an arm
lacks a page that holds naturals; pinned by a test that crashes on main.

## 12-13 night, after (the manager's own run; wrong split HIDDEN / in a marked bar / blue)
| plate, kind | right | unread | wrong |
|---|---|---|---|
| Litolff p2+p3 pitch | 803 | 46 (HIDDEN 24, marked 22) | 72 (HIDDEN 42, marked 13, blue 17) |
| Litolff p2+p3 extra | - | - | 9 (HIDDEN 2, marked 4, blue 3) |
| Litolff p2+p3 tie | 81 | 37 (HIDDEN 22, marked 15) | 24 (HIDDEN 18, marked 2, blue 4) |
| Brahms p1 pitch | 507 | 26 (all marked) | 20 (HIDDEN 1, marked 14, blue 5) |
| Brahms p1 extra | - | - | 35 (HIDDEN 0, marked 27, blue 8) |
| Brahms p1 tie | 88 | 21 (all marked) | 15 (HIDDEN 6, marked 8, blue 1) |
Litolff also: slash unread 31 hidden. THE HIDDEN ERRORS ARE LITOLFF'S: 42 wrong pitches, 24 notes not written with no mark in their
bar, 18 wrong and 22 missing ties. On Brahms p1 nearly everything wrong already stands in a marked bar.
12-10 -> 12-13 gate, restated: Brahms p1 FAILS, right->wrong 4 (all in a marked bar: Flute bar 9, Bassoon bar 11), unwritten->wrong
1 (marked); Litolff p2 + p3 FAILS, right->wrong 1 (marked), unwritten->wrong 2 (1 marked, 1 blue: Clarinets bar 54). Neither plate
has a HIDDEN right->wrong.

## Landing test
PASS: Brahms p1 extras hidden 0. PASS: Litolff hidden 2 (Flutes 53, Bassoons 73; 2.482's third, Flutes 50, is written BLUE, so it
is a guess Sean sees -- the brief's "3" counted bars without a red mark). PASS: the marked / hidden controls (12 real bars; all fail
on main). PASS: tests (82 in the modules touched), `staged.check` 251.
FAIL AS WRITTEN: "no case scored right today is scored wrong or unread after" -- 21 are (Brahms 16: Horn bar 8 second staff,
Bassoon 12, Timpani 8, Violin 12; Litolff 5: Violin I 35 and 52, Horns 59). All stand in red-marked bars: a `<forward>` marks the
slot of a head that was never read, and the old scorer credited the note AFTER the gap. The lane kept them as corrections. NOT
CHECKED on the print by the manager; the argument is the file's own timing.

## Not done
`benchmarks/acceptance/overnight/readme_20261029.py` still prints "(N written plain)" from the old keys (outside the fence; the new
counts are in the JSON). The whole fast tier not run. The lane's commits carry no Co-Authored-By trailer.
