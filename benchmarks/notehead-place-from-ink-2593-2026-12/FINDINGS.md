# 2.593 -- a notehead's place from its own ink against its own lines (2026-12-16; built OFF)
Lane `origin/lane-2.593` 0a6c21839 (Opus, 21 minutes). Measure: `tools/omr/staged/head_place_ink.py`, wired into
`gather.py:gather_notehead_positions` behind `OMR_HEAD_PLACE_FROM_INK` (allow-list, OFF); scripts in `micro/` on
the branch. Sean, 2026-12-16: *"every fix we try should make sure that boxes are only for identifying and the read
must come from the ink itself"*; *"Run the lane - if we figure out the best way to measure wher the ink is we will
gain more than we think in the long run."*

CAUSE: the place filed was the box centre; a hollow head on a line is cut in two by its line, and each half is
boxed as a head in a space (Litolff p3 Clarinets 49: ink in three spaces for two heads).
PROCESS LESSON (the lane's): the manager's quick tests failed because their staff lines were worked out from box
centres and because anything near the head counted as head ink. All nine black heads the quick test broke were
other marks' ink taken as the head's -- a beam or slur crossing, a stem, another voice's head beside it, and a
neighbour's ink taken as the line's own thickness. Counting only solid, head-wide ink where it meets the line, and
masking other heads' boxes, cleared all nine.

THE RULE (ours): a head in a space fills its space and stops at both lines; a head on a line shows about the same
on both sides (a hollow head its hole on both sides); heads in one column are a third or more apart; exactly one
reading must fit, else cannot tell. VALUE TOUCHED: the place on the staff -- now "ink"; the box identifies the
head, says which heads share a column, and where to look.
CUT-OFFS (measurements on two plates, may only narrow; judged single heads): black on a line, smaller side q05
0.31 (Litolff) / 0.37 (Brahms) sp; black in a space, beyond its lines q95 0.12 / 0.04, max 0.19; hollow on a line
q25 0.39, in a space q95 0.20. Used: black 0.30 / 0.22, hollow 0.40 / 0.32; between them, unsure.

MICRO, OFFLINE (the lane's figures; judged heads inside the staff, steps -1..9):
  Litolff hollow: 132 kept right / 0 go wrong / 40 cannot tell; a step off: 3 fixed, 0 still wrong, 6 cannot tell
  Litolff black:  334 / 0 / 23; 3 fixed, 3 still wrong (Oboes 32, printed G5 written F5: one box over what is
                  likely two heads), 2 cannot tell
  Brahms black:   385 / 0 / 5        Brahms hollow: 2 / 0 / 0
  Fixed (6): Violin II 19, Clarinets 48 G4, Clarinets 49 E4, Clarinets 54, Bassoons 49 D3, Trumpets 51.
  Cannot tell (8 a step off): Clarinets 49 G4 (two readings fit), Oboes 18, Violin II 20, Violin I 36, Viola 48,
  Bassoons 48, Horns 23, Bassoons 52 (no reading fits). With the flag ON a head the ink cannot place keeps today's
  box-centre row and carries `head_place_refused` -- what is WRITTEN for those is Sean's call (not asked yet).

THE MANAGER'S CHECK OF THE REPORT AGAINST THE TREE: branch and commit as claimed, on today's main; the flag is
allow-list OFF; no LEGACY file reads it; the 4 real-pixel tests pass. NOT REPRODUCED: the micro table -- `micro/
run1.py` imports `place` and reads `staffs.json`, neither committed (`micro_result.txt` holds the lane's output).
So the table is the lane's own figure until the page read below; right->wrong 0 is NOT yet a measurement.
NOT DONE BY THE LANE: the small gather (no `bar_truth compare`, judged score, check); far heads (Sean's widening;
it proposes `OMR_FAR_HEAD_PLACE_FROM_LEDGER_INK`); whether 2.516's pair rule still moves a placed head;
`gather_notehead_recentre` and `cv_stacked_head_fit` not checked. CAUTION: 24 unjudged heads move in the harness
on cells where the record's staff-wide lines and the cell's lines disagree by a space (likely the harness).
LONG RUN (quantities answered from a box today that could use the same function; reader names not confirmed):
`accidental_staff_position`, `dot_staff_position`, a rest's height on the staff, the clef's line.

## Read 1 (2026-12-16 night): round 1's build through the pipeline -- NOT CLEAN (`origin/read-2.593` 3c778baea, `read1/`)
One small gather of Litolff pp 2-3 + Brahms p1, OFF (flag "0") and ON on one tree (lane-2.593 0a6c21839 merged
with main). `bar_truth compare` OFF -> ON:
  Litolff p2: pitch wrong->right 1 (Violin II 19), right->wrong 0, unwritten->wrong 0.
  Litolff p3: pitch wrong->right 4 (Clarinets 49 E4, Clarinets 54, Bassoons 49, Trumpets 51), RIGHT->WRONG 1
    (Clarinets 50: printed G4, the same held chord as bar 49, written A4), unwritten->wrong 1 (a tie, Clarinets 49),
    an extra slur.
  Brahms p1: pitch 0 moved; one extra note (Violin 8, a flag or beam piece boxed as a head) Ab4 -> Bb4, wrong both ways.
Judged right->wrong 0 on both plates; red and blue unchanged (Litolff 17 / 182, Brahms 9 / 114); check 246.
HOW THE ON ARM PLACED HEADS INSIDE THE STAFF (placed and agreeing with the detector's rounding / placed and
different / refused): Litolff hollow 188 / 17 / 102, black 560 / 20 / 115; Brahms hollow 35 / 6 / 61, black
697 / 11 / 196. A third of Litolff hollow heads, 60% of Brahms hollow and 22% of Brahms black are refused ("no
reading fits" the large majority) -- against 40 of 172, 0 of 2 and 5 of 390 in the lane's offline table. THE
OFFLINE TABLE IS NOT THE READER AS WIRED; it is not evidence. 54 heads placed at a different step changed 7
written pitches; where the other 47 went is not known.
Sheet of the 7 changed notes (print only; the red box is ours): `out/print/2593-read1/changed_notes.png`.
All three faults are with the lane's round 2 (a real-pixel test of Clarinets 50; the wired function reconciled
with the offline test; the 47).
