# 2.479 — the first bar of a line begins at the line's opening rule: BUILT, flag `OMR_FIRST_BAR_AT_OPENING_RULE` OFF.
Landing test: lines 1, 2, 4 PASS; line 3 passes on Novello, and on Simrock with ONE clef now wrong (the line-start clef reader's).

Manager-written from the lane report of 2026-12-13. Branch `lane-2.479` 4eb56f490. Manager checked: the branch's code change is
`tools/omr/measure_extractor.py` (+59) and one test file; the flag reads default OFF; 22 tests pass; `simrock_p4_staff12_start.png`
seen -- an alto clef, one sharp, 4 over 8. Scripts and step-0 data beside this file (`step0.py`, `table.py`, `replay.py`, `crops.py`).

## Cause and lesson
- The shared cell grid (STAGED and LEGACY) starts bar 1 where the staff lines end on the left and drops a barline only within 2.0
  spaces of that point. The 2.0 was set in August (46ca8c64b) from ONE score: on Bolero the opening rule sat 1.5 spaces in, and the
  commit called 2.0 "far wider than any opening rule's offset". Simrock and Novello print the rule 2.03-2.18 spaces in, so the stub
  of staff lines before it became its own "bar 1".
- **Lesson:** an edge cut-off in shared code had only ever been measured on the plates it was tuned on. Re-measuring it on three
  other publishers was the whole fix; no reader change was needed.

## Step 0: distance from the staff-line ends to the opening rule (recomputing OFF from the raster matches the saved records' cells on
all 104 systems -- the control)
| publisher | system starts | opening rule (spaces in) | nearest real first barline |
|---|---|---|---|
| Brahms / Breitkopf | 53 | 0.31-1.35 | 19.7 |
| Litolff | 31 | 0.89-1.27 | 14.9 |
| Jurgenson | 4 | -0.35-0.41 | 19.3 |
| Simrock | 12 | 1.11-2.18; p7 s0 at -20.5 and p8 s1 at -25.1 (the start is mid-bar) | 18.5 |
| Novello | 4 | 2.03-2.16 | 26.7 |
The opening rule IS read at every system start, as the system's leftmost barline column (the left-edge reader does not name it: it
looks only within 0.5 spaces of the line start). On p7 s0 / p8 s1 the STAVES are wrong, not the rule: 8 of 15 and 9 of 15 staves read
their line start 7-60 spaces right of the true one (the staff detector; untouched, worked around).

## The rule
A line of score opens with one rule joining its staves, and the staff lines begin there; the first bar runs from there to the first
barline. Never a bar made of the sliver of staff lines before that rule; never a first bar starting in its own middle because lines
are broken; where no opening rule is read (a staff alone) nothing changes; a pickup's barline stands after the clef, key and meter,
so it is kept. The number beside it: the rule is the leftmost column where at least 2 staves' lines begin less than 4 spaces before
it (the page-wide pass's existing header-column width, not a new tuned value).

## Landing test
1. PASS. Boundary differences OFF vs ON: 0 of 31 Litolff and 0 of 53 Brahms systems (20261213-night records); Jurgenson 0 of 4.
2. PASS. No stub cell 0 remains: on 10 held-out starts cell 0 went from about 2.1 spaces to 23-31; on p7 s0 and p8 s1 cell 0 now
   holds the whole first bar, ending at the same first barline, so no bar index moves.
3. Confirming read (OFF and ON on one short gather; checked on the print by the lane's look):
   | page | clef read OFF | clef read ON | key read OFF | key read ON | meter |
   |---|---|---|---|---|---|
   | Simrock p4 (15 staves) | 12, 11 right | 15, 14 right | 9 | 15, all right | abstains in both (4/8: 2.477) |
   | Novello p5 (17 staves) | 1 | 15, all right; 2 C clefs narrowed (bassoon, staff 8) | 1 | 12 | abstains in both |
   GAINED on Simrock: staff 7 (C clef) wrong OFF (bass), right ON. LOST on Simrock: staff 12 prints an ALTO clef; OFF read it right,
   ON the line-start clef reader reads it BASS and writes it plain. That reader only sees the line start now that cell 0 is correct;
   it is not this lane's code.
4. PASS. 122 existing extraction tests pass OFF and ON, the flag-doc and cell-map tests too. Judged right->wrong 0 (nothing on
   Litolff or Brahms changes). `staged.check` and the full fast tier NOT RUN by the lane.

## Not done
No Bolero p31 never-case (no record or fixture exists). No real pickup at a line start on these pages (its test moves a Litolff
barline to stand in). The Simrock staff 12 alto-read-as-bass. The staff detector's wrong line starts on Simrock p7 s0 / p8 s1.
Crops (blue / cyan = cell 0 ON, red / orange = OFF): lane worktree `agent-a2d455cf74a2cde14/out/print/2479/`.
