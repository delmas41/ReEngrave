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

## Round 2 (2026-12-16 night, `origin/lane-2.593` 08f296f30): no box centre; NOT CLEAN YET -- 74 written heads would be unread
Sean on round 1's fallback: *"Why do the 76 still use the box center?! The whole point of the land was to get away
from that"* (the manager's brief had asked for it; withdrawn).
PROCESS LESSON (the lane's): round 1's harness was not the reader the pipeline runs -- a different raster (RGB
< 128 against the pipeline's own binary), staff-wide lines that in some cells sit a whole step off the cell's own,
and only the judged heads. Test the wired reader on the pipeline's raster and lines, over every box it will meet.
READ 1 ANSWERED: (1) Clarinets 50 G4 -> A4: an unjudged head, so the table never counted it; its ring shows only
above its line and round 1 let a hole sit 0.6 of a step from where its head is -- now 0.35 (judged heads in a
space: q95 0.27); real-pixel test fails on 0a6c21839, passes now. (2) the refusals are mostly boxes later refused
as heads (Brahms black 134 of 139). (3) the 47 placed differently and not written differently: most already moved
there by the hole / stacked / ink-extent patches or never written; 2.516's pair rule could move an ink-placed lower
head afterwards (now blocked); the exact split is NOT verified (records deleted).
ROUND 1'S 76 UNPLACED, BY CAUSE: a hollow head on a line whose hole was hidden by the stem column 33; a far head
taken into the column 16; two readings fit 10; a box over two heads 6; ink beyond the outer line 6; a space read
empty 3; a thin side on a line 2.
ROUND 2: the hole read across the whole column; each hole must sit where its head is; far heads and boxes over 2.5
spaces tall left out of columns; two fitting readings -> candidates from ink, written blue; none -> the position
abstains (`head_place_no_reading`). No in-staff position comes from the box centre (a test fails if one does).
ONE BOX USE LEFT: where two readings fit, the box picks which candidate is written first -- to be replaced by the
ink's own margin (the manager's ruling, from "a refusal says how close it came").
TABLE (judged heads inside the staff; RE-RUN BY THE MANAGER, `python3 .../micro/table.py -v`, same figures):
  Litolff hollow: right 147 kept / 0 wrong / 0 blue / 25 unread; a step off: 5 fixed, 4 unread
  Litolff black:  340 / 0 / 3 / 14; a step off: 4 fixed, 3 still wrong (Oboes 32), 1 blue
  Brahms black:   387 / 0 / 2 / 1          Brahms hollow: 1 / 0 / 0 / 1
Flag ON, every written in-staff head: blue 7 Litolff, 2 Brahms; UNREAD 68 Litolff (of 734), 6 Brahms (of 497).
AS IT STANDS IT IS NOT A LANDING: 9 step-off notes fixed against 41 right notes made unread on his pages.
THE MANAGER'S LOOK AT THE 45 JUDGED UNREAD HEADS (crops `out/print/2593-unread/`, the red box is ours): nearly
every hollow one has a tie or slur end touching or crossing the head (the held chords of bars 46-54, single
half notes with an arc under them); the black ones are a staccato dot fused to the top of the head (Oboes 20, 38,
40, 42, 43) or a beam or ledger stroke against it. ONE LIKENESS: ANOTHER MARK'S INK TOUCHES THE HEAD -- and arcs,
dots and beams are all marks the claim order reads BEFORE the heads. Not tried: measuring the head with the ink
those marks have already claimed set aside.
NOT VERIFIED: no gather of round 2; what a position abstention does downstream (owner, arcs, chords, whether the
bar is marked red); the 4 whole notes; far heads not started.

## Round 3 (2026-12-17 early, `origin/lane-2.593` a9511662c): other marks' ink set aside; THE READ IS NOT CLEAN -- an unread head takes its note, its ties and its accidental with it
Sean, shown round 2 and asked whether to go on: *"Keep going - we are making progress"*; then *"Don't give up too
quickly on either of these lanes - I don't mind a bunch of rounds"* and *"I want as many of those notes as we can
get and I want rules that help us measure ink and across publishers well ... Find the fix and generalize it."*
CAUSE / LESSON (the lane's): the offline harness was STILL not the pipeline's raster -- Sauvola run on the saved
rgb arrays differs from `prepare_pages`'s `page.binary` on about 6% of ink pixels, and the wired reader read 6
judged heads differently from the table. The harness now reads the pipeline's own binary (`micro/dumpraster.py`).
Say "the pipeline's raster" only after diffing the pixels.
THE MANAGER'S LIKENESS WAS PARTLY WRONG: the held chords with an arc through them hold (Clarinets 46); the Oboes
38/40/42/43 heads have no staccato dot fused on -- a far head's box (a head on a ledger line) reached into the
head on the top line and hid its top half; Violin II 76 was a near miss on a cut-off.
WHEN EACH CLAIM IS FILED, against `gather_notehead_positions`: the arc trace (`Q.SYSTEM_ARC` detail `trace`) is
filed BEFORE and holds the ink run per column -- now set aside. Arc claims, glyph strokes and page heads are filed
before but as stroke ids whose owners are settled at ADJUDICATE. Dots, articulations, ledger ink, hairpin claims,
page claims, stems, beams are all filed AFTER. Moving them earlier is a reorder of the page-wide pass; not done.
WHAT CHANGED (flag OFF by default): an arc's claim takes a column's ink run only where it holds the whole run
(staff lines separate; a run that walls a hollow head's hole is never taken); another mark's box never hides the
column's own head rows; ink beyond a ledger position counts only when joined to the head (the dynamic under Horns
32); the hollow line-side cut-off 0.34/0.30 with both sides measured (own side of a line >= 0.36, n=46; ink past a
line from a head in a space <= 0.25, n=42); paper between black heads a fourth or more apart (small n); two
candidates ordered by the ink's own margin -- THE BOX NO LONGER CHOOSES ANYTHING.
OFFLINE TABLE, judged heads in the staff, pipeline raster (RE-RUN BY THE MANAGER, same figures):
  Litolff hollow: right 156 kept / 0 wrong / 16 unread; a step off: 4 fixed, 5 unread
  Litolff black:  351 / 0 / 6; a step off: 4 fixed, 4 "still wrong"
  Brahms black:   390 / 0 / 0        Brahms hollow: 2 / 0 / 0
  The 4 "still wrong" are Oboes 18 and 32, which SEAN HAS RULED ARE F (DECISIONS 2026-12-15, "All F"): the file is
  right and the bar-truth entries are not. No question for him there.
  Judged unread 45 -> 27 (by cause: nothing on one side of the line 9, ink past the outer line 9, hole checks 6,
  space empty 3); written heads unread 74 -> 46.
THREE-PAGE READ (OFF and ON on one tree; the lane's; counts from `read2/cmp_*.json`, read by the manager):
  Litolff p2: pitch wrong -> right 3, right -> GONE 11; value right -> gone 14; tie right -> gone 5, right -> wrong 3.
  Litolff p3: pitch wrong -> right 6, right -> gone 10, right -> WRONG 4; tie unwritten -> right 4, right -> gone 4,
              right -> wrong 4; slur unwritten -> right 3, right -> gone 5.
  Brahms p1:  pitch right -> wrong 1, right -> gone 1; rest right -> gone 2, right -> wrong 1; a clef right -> gone.
  The lane: every Litolff loss is downstream of an unread head (a tie to an unread partner; a whole bar's heads
  unread; one flat lost with its head -- Horns 55 E-flat written E). The Brahms changes are NOT explained (Clarinet
  bar 9 changed with no head moving; Bassoon bar 20 gained a clef) -- possibly read-to-read variation, not checked.
WHAT AN UNREAD HEAD DOES: its position abstains, the export drops it as `no_pitch` and marks its bar red; the note
leaves its chord, the ties to it and the accidental it carried are lost (Viola 72: a red bracket, "unread", a
bar-length forward, the slur's stop lost).
THE MANAGER'S READING (OURS): the ink measure is sound where it answers (0 right -> wrong offline over 899 right
heads; 13 step-off heads fixed in the read) and NOT A LANDING: an unread head costs far more than the step it
saves. Two things follow for round 4: (1) "no reading fits" should still say what the ink allows -- the positions
its own extent covers, ordered by how close each came -- and be written blue with those candidates, so the note,
its ties and its accidental stay; (2) the head's place should be read where the claims of stems, beams, dots and
ledger ink exist.

## Round 4 (2026-12-17 night, `origin/lane-2.593` 206da0b46): no note is lost any more; NOT A LANDING YET -- a guessed head's first choice is wrong too often, and what comes after treats the guess as an answer
CAUSE (the lane's): where no reading of a head's ink passed, the head was unread and the note was lost with its
ties and accidental, though its own ink still bounded it to a few steps.
LESSON (the lane's): keeping the note is half the fix -- whatever comes after must treat a guess as a guess. And a
third publisher shows a rule's "never": on Mozart 40 (Baerenreiter, never tuned on) about 50 boxes the detector
drew over barlines and the cut-time sign became blue notes, until the ink a candidate rests on had to be as wide
as a head.
OFF AGAINST OFF: Brahms p1 gathered OFF twice -- the written file is byte-identical (Litolff too). The read-to-read
noise is ZERO; the Brahms changes are real. Clarinet bar 9: a box the detector drew over an augmentation dot is
now refused (narrower than a head), and the export then drops the real B-flat beside it, read plain, and marks the
bar red -- not traced. Bassoon bar 20: its heads are unchanged; an extra clef follows two boxes refused in bar 19
-- not traced.
BUILT (flag OFF): where no reading passes, the head's candidates are the steps its own ink covers (staff-line rows
never count; at least 0.2 staff space of rows and a head's width, 0.6 space, of ink; at most three), ordered by
how close each reading came, written BLUE even when there is one; unread only where the head has no ink of its
own. Offline on the 27 judged heads that were unread: the right step FIRST 16, among the others 11, not among 0.
Written heads unread 46 -> 0. Blank staff gives no candidate.
TABLE FROM THE WIRED RECORD (`tablewired.py`, the pipeline's own ON record): Litolff 518 right in plain, 0 wrong,
blue 14 right-first, 11 right-among, 0 unread; Brahms 391 right in plain (one far head wrong: not this reader).
CLAIMS: of the heads still failing, 19 fail on their OWN ink (thin hollow walls, half-filled holes -- no other
mark's claim settles those) and 8 on ink past the head's edge (a slur, a chord neighbour, one dynamic). The only
GATHER step that reads the position is the far-head reader, so reading the place later is a contained move, but
the later claims carry no pixels; not built.
PAGE SIZES (`pagesize.py`): a head is 1.15-1.31 staff spaces tall on Litolff, Brahms and Mozart, so cut-offs in
staff spaces carry over; LINE THICKNESS does not (0.32 / 0.25 / 0.23 staff space): the cut-offs that depend on it
are not yet page-relative.
MOZART pp 0-1 (no truth): 536 heads placed, every one on the box's step; 31 blue; 50 unread (barline and sign
boxes); 2 thick barlines still blue; 16 violin heads ON THE TOP LINE are blue with the step above first -- on the
line by the print, the right step second; cause not found.
THREE-PAGE READ (the lane's):
  Litolff p2: pitch right -> wrong 3 (all written blue), right -> gone 0; ties / slurs right -> wrong 3 (HIDDEN)
  Litolff p3: pitch right -> wrong 7 (all blue), right -> gone 0; ties / slurs right -> wrong 9 (HIDDEN)
  Brahms p1:  pitch right -> wrong 1 (in a red bar), right -> gone 1; ties / slurs 0
  judged right -> wrong 0 on both plates (Litolff: 2 right -> marked, 2 tie answers right -> not written).
  The tie and slur losses come from blue heads whose first candidate is wrong: the arc reader takes that step and
  breaks the tie or writes a slur.
THE MANAGER'S READING (OURS): two things stand between this and a landing. (1) The ORDER of a guessed head's
candidates: "how close each reading came" puts the right step first in 16 of 27, where the detector's box -- which
may not answer -- was right in 22; an ink measure of the head's whole outline (where its silhouette is widest,
lines bridged) has not been tried. (2) A guess is used as an answer by the arc reader and the export: hidden
losses made by our own fix.
