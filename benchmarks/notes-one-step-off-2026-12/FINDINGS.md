# 2.494 — notes written one step off with no mark. STOPPED AFTER THE TRACE (13 minutes; nothing built). The source is the BOX.

Manager-written from the lane report of 2026-12-14. Branch `lane-2.494` 82391c536 (`cases.tsv`, one row per note, and the replay
scripts; no code under `tools/` beyond the 2.485 merge). Truth: Sean's bar truth. All 36 looked at on the print by the lane, box
drawn; the manager viewed sheet00 (causes C-E). Not by Sean.

## Cause, and the lesson
The staff lines are NOT at fault: measured at each head's own x, the lines match the cell's grid to 0.06 sp (median; 95th
percentile 0.19) over all 835 judged heads on Litolff p2 + p3, and measuring locally would flip 34 right heads to fix 3 wrong.
Litolff prints half notes as slanted hollow heads; in a two-note chord a third apart the two heads touch on one stem. The staff
lines cut such a stack into pieces, each of which looks like a head sitting in a space. The detector boxes ONE PIECE, or one box
straddles both heads, and the position is read from that box. Every check on the head's "own ink" (ink trim, ink centre, holes,
stack fit) measures the same piece and agrees with the box, so no doubt is recorded.
**Lesson: "small residual, nothing disagreeing" meant the witnesses were not independent (two readings of one ink count once),
not that the reading was right. The fault is upstream of every position reader.**
p3 bar 49 (Clarinets E4->F4, G4->A4; Bassoon D3->Eb3, the first bar of its line): one shared LOOK, not a shared offset -- every
wind in that bar has a tied stacked half-note chord; the cell's grid is off by 1 px only.

## Step 0: 36 notes one or more steps off on Litolff p2 + p3 (18 hidden); Brahms p1 none hidden
| cause | notes | hidden | blue | in a marked bar |
|---|---|---|---|---|
| A. stacked hollow heads a third apart: the box on a between-lines piece, or straddling two heads | 17 | 6 (p2 Cl 48, Va 45, Va 48; p3 Cl 49 x2, Bn 49) | 6 | 5 |
| B. far heads in stacked flute chords: the LEDGER COUNT one line off (the box position was right in 4 of 6) | 6 | 3 (p3 Fl 51, 53, 55) | 2 | 1 |
| C. black heads hanging just above the top line, read as on it (p2 Oboes 32 x3, Oboes 18) | 4 | 3 | - | 1 |
| D. dense merged ink (p2 Clarinets 18: heads among accidentals and a dynamic) | 3 | 3 | - | - |
| E. single cases (a box on a stem, a tall box, a black pair) | 6 | 3 | 1 | 2 |

## Tried by replay, nothing kept
- The stack's top and bottom edges at the head's columns, heads one space apart: every variant moved 26-217 of the 799 right heads
  wrong to fix 5-17 of the 36 (hollow heads only: 26-39 broken for 5-8 fixed). Ties, beams and dynamics touching the stack spoil
  the edges. The same result as 2.454 and 2.469 round 1.
- Each head from its hole: reads the same between-lines pieces; not an independent witness.
- Blue with both steps instead of moving: about 8 of the 36 (3 hidden) for about 39 right heads marked.

## Where it goes
ONE PRINTED SHAPE CARRIES ABOUT 45 ERRORS ON SEAN'S TWO LITOLFF PAGES: the stacked hollow chord -- 17 positions here, 2.490's 12
partner heads never boxed, 2.491's 17 hidden tie errors on the same chords. No position rule reaches it (three lanes now); it is
the detector's box (one box per head in a stacked hollow chord: labels, or a finder of heads by ink -- 2.469's ground).
Cause B (6) is the ledger reader's on-line / in-space call (`ledger_grid.find_note_line`; 2.248 round 4 named the same).
