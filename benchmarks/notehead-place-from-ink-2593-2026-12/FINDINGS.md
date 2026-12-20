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

## Round 5 (2026-12-17 before dawn, `origin/lane-2.593` 8df93d7a7): nothing right goes wrong unmarked on the note side; STILL NOT A LANDING -- ties to guessed heads go marked or blue
CAUSE (the lane's): each fault of round 4 was a reader DOWNSTREAM still using a box value the ink reader had
stopped supplying. (1) At a guessed head the arc's relation became unread, but `adjudicate_arc_kind` then took the
detector's tie/slur class. (2) Brahms Clarinet bar 9: the dot join took a dot's height from its box's head
position; with that refused the B-flat lost its dot. (3) Brahms Bassoon bar 19/20: OFF puts the clef in the right
bar only because two barline boxes that are not notes had box-centre pitches.
LESSON: when a reader stops supplying a box value, find every consumer of that value (`flow_map`) before measuring.
ORDER OF A GUESSED HEAD'S CANDIDATES (28 guessed Litolff heads; right first / right among; the judged-right heads
as control): the reading margin 17 / 11; the outline's centre 22 / 6 (disagrees with the plain reading on 15-30% of
the control); the ink's centre with line rows bridged 23 / 5 (control: Brahms black 378 of 390, Litolff black 328
of 358); the hole's centre 18 of 21 hollow / 3 (control 159 of 160). CHOSEN: the hole for a hollow head, the ink's
centre otherwise. NEITHER CAN DECIDE: on the control they are off by up to 0.65 step (hole) and 1.0 (centre).
MOZART: the 16 top-line heads were blue because, in a chord over the space below, the head's lower half fell in
the gap between two heads; the inner side of a head is now an edge too and all 16 read plain on the line. A thick
barline is unread. Only a thin tall column (under half a space wide, running past three spaces) is a stroke.
Mozart pp 0-1 now: black 502 same as the box's step / 4 blue / 52 unread (barline and sign boxes); hollow 50 / 9.
CUT-OFFS, all in staff spaces measured on the page: slack 0.15, a candidate's ink at least 0.6 wide, a tall stroke
past 3, a thin stroke under 0.5, reach 0.35, a dot box at most 0.75. A slack sized from the measured line
thickness was tried and backed out (5 plain Litolff heads went blue).
DOWNSTREAM: where a guessed end's candidates disagree, the arc's kind is unread and BOTH notes are marked (a flat
crosses a barline only through a written tie: Litolff Horns 55 had gone to E plain). A dot-sized box no head
reading fits is placed by its own ink as a dot (Clarinet 9 right again; real-pixel test). Blue heads keep their
printed accidental and their voices (Viola 48; Horns 54). Bassoon 20's clef: traced to
`export._clef_changes_by_bar`, which writes a clef in its own bar only where a head of that bar was pitched from
it; NOT fixed (the fix changes OFF).
OFFLINE TABLE (re-run by the manager): Litolff hollow right 155 plain / 0 wrong / 13 blue right-first / 3 blue
right-second / 1 unread; hollow a step off: 4 fixed, 3 blue right-first, 2 right-second; black right 351 / 0 / 6 /
0 / 0; Brahms black 390 plain, hollow 2. 18 tests pass.
THREE-PAGE READ (the lane's; ON against OFF):
  Litolff p2: pitch right -> wrong 2 (both blue, the right step among, not first); ties right -> wrong 7 (3 in
              marked bars, 4 blue); hidden 0
  Litolff p3: pitch right -> wrong 3 (2 blue, 1 in a marked bar); ties 7 (5 marked, 2 blue); hidden 1 (Clarinets
              49: OFF wrote F4 and no tie, ON writes the E4 right and its tie is missing unmarked)
  Brahms p1:  pitch 0, ties 0; hidden 1 (the extra clef at Bassoon 20)
  right -> gone: pitch 1 + 1, ties 1 + 2, slurs 2 on Litolff, all in marked bars. Judged: wrong unchanged (Litolff
  1, Brahms 0); Litolff judged right 42 -> 39, the three now marked or unwritten. Check 246.
A TIE'S "SAME PITCH" WOULD SETTLE 30 GUESSED END PAIRS ON LITOLFF -- counted, not applied.
THE MANAGER'S READING (OURS): the head's own ink is one source and it is spent; the heads it cannot settle need a
SECOND WITNESS FROM ANOTHER MARK'S INK -- the tie that joins them (if a tie can be told from a slur by its own
shape), the chord they stand in (two heads on one side of a stem are never on the same step nor a second apart).

## Round 6 (2026-12-17 morning, `origin/lane-2.593` fcd57128c): no second witness from other marks; nothing hidden is left; STILL NOT A LANDING
CAUSE (the lane's): the head's own ink is spent, and on these plates the other marks' ink does not stand in for
it. A tie's two ends are not reliably more level than a step-slur's, and a guessed head rarely has a decided head
on its own side of its stem.
LESSON: measure a witness's two populations on judged marks before building it; neither witness passed, so
nothing was built for them.
TIE LEVELNESS (the height difference of the arc's two ends, in staff spaces; ties and step slurs from Sean's bar
truth): Litolff ties n=91, median 0.43, p90 1.19, max 2.15; step slurs n=13, min 0.12, median 0.41, p90 1.52.
Litolff core ends: ties n=62, median 0.28, max 1.65; slurs n=8, 0.32 to 0.95. Brahms ties n=35, median 0.47, p90
1.43, max 3.77; slurs 0.20 / 0.95 / 1.70. NO EMPTY BAND: a tie cannot be told from a step slur by how level it
lies. (Closed the same way by PLACE in 2.586/2.591. Mozart crops not looked at.)
CHORD RULE (two heads on one side of a stem: never the same step, never a second): Litolff guessed heads 0
settled, 2 narrowed, 23 nothing struck, 74 no decided head on the same side, 33 no stem; control 219 kept, 2 WOULD
STRIKE THE RIGHT STEP (Flutes 51 and 53, far heads at -6/-7: the stem or the side is read wrong at far heads --
not patched). Brahms guessed 1 / 53 / 64; control 91 kept, 0 struck. Not built.
THE TWO HIDDEN ITEMS, each behind a switch built OFF:
  Litolff p3 Clarinets 49: the open tie of the E4 named only the first head of its chord (the G4, which has its
  own tie), so no mark was written. `OMR_OPEN_ARC_CHORD_MEMBERS` (`not_dropped.open_run_notes`) names every head
  of the chord; bar 49 is now marked.
  Brahms Bassoon 19/20: `OMR_CLEF_CHANGE_BAR_FROM_ITS_INK` (`export._clef_changes_by_bar`) writes a clef change
  in the bar its own ink stands in (real-row test). Head flag off: both plates' files byte-identical with the
  switch on or off. Head flag on: bar 19's clef right, bar 20's extra gone. Unjudged: Litolff p2 Bassoons' tenor
  clef moves from bar 36 to bar 35 (a whole-rest bar whose END holds the clef's ink). OPEN: the switch writes the
  clef at the bar's START while its ink stands at the bar's END.
READ (OFF against ON with the head flag and both switches; the manager read the three `cmp_r6_final_*` files):
  Litolff p2: pitch wrong -> right 5, unwritten -> right 1; right -> wrong 2 (both blue); right -> gone 1 (marked
              bar). Ties right -> wrong 7 (3 marked bar, 4 blue), unwritten -> wrong 3 (1 marked, 2 blue), right
              -> gone 1 (marked). Extras wrong -> right 2. Hidden 0.
  Litolff p3: pitch wrong -> right 6; right -> wrong 3 (2 blue, 1 marked bar); unwritten -> wrong 1 (blue); right
              -> gone 1 (marked). Ties unwritten -> right 4; right -> wrong 7 (5 marked, 2 blue); unwritten ->
              wrong 1 (marked); right -> gone 2 (marked). Slurs wrong -> right 1, unwritten -> right 3; right ->
              gone 2 (marked). Hidden 0.
  Brahms p1:  slurs unwritten -> right 2; nothing else moved; the Bassoon clef put back. Bar-truth check passes.
  The bar-truth check FAILS on both Litolff pages on its own terms (right -> wrong 9 and 10, every one blue or in
  a marked bar, none hidden): not a landing under the 12-14 general criteria; the trade is Sean's to weigh.
  Blue heads, judged: 21 with the right step first, 5 with it among the candidates. Judged answers: wrong
  unchanged (Litolff 1, Brahms 0); Litolff judged right 42 -> 39. Check 246 (re-run by the manager); 59 lane and
  flag tests pass; both new switches read OFF by default.
THE MANAGER'S READING (OURS): the 14 ties are the price of round 5's order "an arc at a guessed head is unread".
The file already writes the guessed head's FIRST candidate in blue; the tie that pitch implies can be written in
blue with it (a guess that follows a guess, labelled, never plain) -- round 7.

## Round 7 (2026-12-17 morning, `origin/lane-2.593` 8f08d7bef): the tie follows a guessed note, in blue; the clef at its place in the bar; WHY five heads had the wrong guess first; STILL NOT A LANDING
CAUSE (the lane's): round 5 made every arc that touches a guessed head unread -- too strong, since the head's
first candidate usually gives the right arc. And export knew which bar a clef stood in but not WHERE in the bar:
that is a fact about the clef's own ink and has to be filed at GATHER.
LESSON: where a convention needs a place on the page, file it where the ink is read; export cannot recover it.
THE TIE (`OMR_ARC_KIND_FOLLOWS_GUESSED_HEAD`, built OFF): where a guessed head's candidates disagree on the arc's
kind, the arc takes the kind the FIRST candidate gives, written GUESSED -- blue at both notes, carrying the other
kind, reason word "tie or slur: follows a guessed note"; never plain, never on an open arc, never moves a pitch.
Of round 6's 18 lost ties: 11 right again in blue; 4 wrong in blue (Horns 53: the next head is a right-second
head; Horns 72, 73: the head is bound to the wrong step; Oboes 48: the tie is not written); 3 stay red (Clarinets
45: another rule refuses the slur; Clarinets 48, 49: open arcs). New cost: 5 blue slurs where ties belong.
THE CLEF (`OMR_CLEF_CHANGE_BAR_FROM_ITS_INK`): GATHER files which marks of the bar stand left and right of the
clef's own ink; EXPORT writes the clef after the last event left of it, in MusicXML and LilyPond. Litolff Bassoons
35: after the whole rest, bar 36 starts in tenor. Brahms Bassoon 18: inside the bar, after five heads. Bassoon 19:
at the bar's end. Brahms Cello 6 also moves (after the first note). No pitch moved; bar truth unchanged by the
switch alone. Before this LilyPond wrote no clef change inside a part at all.
THE FIVE RIGHT-SECOND HEADS -- ONE LIKENESS, AND IT IS A BOX AGAIN: all hollow, bound, one step off. In four
(Clarinets 46, Bassoons 48, Horns 54, Bassoons 67) the BOX WINDOW lets in a second white hole and the two are
averaged; the hole nearest the head is right in all four. In two (Violin I 36, Viola 36) a staff line runs through
the hole and only the upper half is read. A musician looks at which white oval is this head's own and whether the
line runs through its middle.
READ (the manager read the three `cmp_r7_on7_*` files; OFF against ON with the head flag and all three switches):
  Litolff p2: pitch wrong -> right 5, unwritten -> right 1, right -> wrong 2 (blue), right -> gone 1 (marked bar);
              ties right -> wrong 1, unwritten -> wrong 2, right -> gone 1 scored HIDDEN, unwritten -> right 1;
              slurs right -> wrong 1 scored HIDDEN.
  Litolff p3: pitch wrong -> right 6, right -> wrong 1 (blue), unwritten -> wrong 1 (blue), RIGHT -> GONE 1 SCORED
              HIDDEN (it was "in a marked bar" in round 6 -- not explained by the lane; to trace); ties unwritten
              -> right 4, right -> wrong 3 (blue), right -> gone 1 scored HIDDEN; slurs unwritten -> right 3, wrong
              -> right 1, right -> wrong 4 scored HIDDEN.
  Brahms p1:  slurs unwritten -> right 2; nothing else.
  THE SCORER CANNOT SEE THIS ROUND: `bar_truth` reads no colour on a tie or slur (so the blue ones score HIDDEN)
  and counts each blue reason word as a wrong extra word (8, 14 and 1). Its check fails on all three pages on
  that alone. Judged answers: wrong unchanged (Litolff 1, Brahms 0). Check 246; 79 lane, flag and flow-map tests
  pass (the manager's run); the new switch reads OFF.
NOT DONE: LilyPond does not colour a tie; Mozart not run; the two-note arc path unchanged.

## Round 8 (2026-12-17 morning, `origin/lane-2.593` 42f65a2f8): the hollow head's OWN hole decides; nothing right is lost unmarked; the landing is put to Sean
CAUSE (the lane's): round 5's error of up to 0.65 step was the search WINDOW, not the hole -- the window took in
half-holes and neighbouring heads' holes. Measured on the head's own ring the hole is off by at most 0.40 step.
LESSON: an offline table must use the pipeline's own arc claims and columns: in the gather a tie's claimed ink cut
the ring of Litolff p3 Bassoons 53, the hole leaked, and the head was written F3 for E-flat 3 while the offline
table said right (`micro/table_claim.py` now runs the table with the pipeline's claims; same figures).
THE RULE: a hollow head's hole is the white its own ink ring encloses, grown from the ink (`own_holes`), never
what falls inside a window. Two halves split by a staff line are ONE hole of a head ON that line when the same
ring closes both and they stand exactly that line's thickness apart (measured at the head). An arc's claimed ink
still counts as a wall of the hole. BOUNDARIES on judged heads: joined height 0.83-1.03 staff space when right,
1.44 or more when wrong; a half hole at most 0.52, a whole one at least 0.62; of 99 heads in a space whose hole
touches a line, none is read on the line. The hole DECIDES where it is whole and names one step the ink allows.
ONE-SIDED: "within 0.45 step" (worst judged head 0.40; no judged head on its far side).
TABLE (re-run by the manager on 42f65a2f8): Litolff hollow right 155 -> 166 plain, 0 wrong, blue right-first 13
-> 5, right-second 3 -> 0, 1 unread; hollow a step off before: 6 fixed plain, 3 blue right-first; Litolff black
351 plain / 6 blue right-first / 0 wrong; Brahms 390 + 2 plain. Mozart pp 0-1 hollow: 53 same as the box's step,
6 blue (was 50 and 9).
UNMARKED ITEMS OF ROUND 7, NAMED: Litolff p3 Bassoons 67 (the detector never boxed the G3; a written tie hid the
open arc's red words -- the words now stay when the arc the note carries is a different run); Viola 36 and Horns
54 (right-first now); Horns 72/73 (three boxes on one head; the guess now follows to the box the file writes).
FILE AND SCORER: a guessed tie or slur element carries its own colour and an id naming its run; LilyPond draws it
blue (unit test only -- no LilyPond file was made in the read). `bar_truth` scores a blue tie or slur as blue and
does not count our reason words as page words; OFF files score byte-identical under the old and new scorer.
READ (the manager read `read2/r8/litolff_2.txt`, `litolff_3.txt`, `brahms_1.txt`; OFF against ON with the head
flag and the three switches):
  Litolff p2: pitch wrong -> right 7, unwritten -> right 1, right -> wrong 0, right -> gone 1 (marked bar: Oboes
              48). Ties unwritten -> right 1, unwritten -> wrong 3 (1 marked, 2 blue). Extras wrong -> right 2.
  Litolff p3: pitch wrong -> right 6, right -> wrong 0, unwritten -> wrong 1 (blue), right -> gone 1 (marked bar).
              Ties unwritten -> right 4, right -> wrong 2 (blue), unwritten -> wrong 1 (marked). Slurs unwritten
              -> right 3, wrong -> right 1, right -> wrong 2 (blue).
  Brahms p1:  slurs unwritten -> right 2; nothing else; the bar-truth check passes.
  HIDDEN costs 0 on all three pages. The bar-truth check still FAILS on the Litolff pages on its own terms: p2
  unwritten -> wrong 3; p3 right -> wrong 4 (all blue: Horns 72/73) and unwritten -> wrong 2. Judged answers:
  Litolff 42 right / 1 wrong / 8 marked -> 41 / 1 / 9 (the one is blue with the right step); Brahms 14 / 0 both.
  Check 246; 75 lane, flag and scorer tests pass (the manager's run).
NOT YET: the frozen page sample (this is a GATHER change; only Sean's three pages and Mozart pp 0-1 are read);
far heads; three Bassoons heads with two holes (69, 72, 78) keep the old ordering.

## The frozen page sample on round 8 (2026-12-17, 42f65a2f8, four switches OFF=0 / ON=1, `lane_report --from gather`, 8 pages a plate): NOT CLEAN ON LITOLFF -- not landed
Run by a separate measuring agent; reports and both arms' files kept at
`/private/tmp/claude-501/s/939606582134/scratchpad/out-full-{litolff,brahms}/` (machine-local, may be cleared).
LITOLFF (pages 2, 4, 6, 8, 9, 10, 11, 16; 348 judged tiles): notes +7 -8, rests -4, accidentals +3 -2, dots +2,
flags +7 -2, beams -8 ~1, ties +34 -24, slurs +12 -6, pitches ~98, blue +154 -8, words +112 -21, clefs +8 -8,
keys +1 -20, meters +1 -20; red bars 82 -> 86; notes not written 2009 -> 2014 (no jump).
  JUDGED RIGHT -> WRONG 1: `2.158-review tile 12`, `glyph/11/0/1/10/7` -- Sean said 2 beats; ON "decided 3 beats
  (head_and_marks)". The manager's look in the files: Litolff p11 Oboes bar 212, a half note B4 (blue, natural,
  slur start); OFF writes no dot, ON writes it DOTTED -- three beats in a 2/4 bar. Cause not yet known (round 9).
  Bar truth (p2 only held by both files): pitch wrong -> right 7, right -> wrong 0, right -> gone 1 (marked);
  ties unwritten -> wrong 3 (bar 48 Clarinets G4, Oboes F5, Bassoons B2: his ties, ON writes the note untied --
  1 in a marked bar, 2 blue, 0 hidden; as round 8 read it).
BRAHMS (pages 0, 4, 5, 8, 12, 14, 19, 25; 263 judged tiles): notes +1 -2, accidentals +3 -5, dots +4 -1, slurs
+20 -2, pitches ~16, blue +70 -3, clefs +4 -2, keys +2 -14, meters +2 -14; red bars 72 -> 72; notes not written
2883 -> 2884; judged right -> wrong 0, unwritten -> wrong 0. Bar truth not scored (no truth page in both files).
Control on both: "OFF==record NOT CHECKED" (re-gather mode; no shared OFF baseline exists).
THE KEYS AND METERS ARE NOT LOSSES (the manager compared the two written files): every "lost" key and meter is
the same key and meter re-stated beside a mid-line clef change in the OFF file (Litolff P4, Brahms P4 / P12 / P13);
ON writes the clef alone at its place in the bar. Six Litolff P4 clef changes moved to the end of the bar before
(a clef printed before the barline) -- to be looked at on a crop sheet in round 9.
THE MANAGER'S READING (OURS): Sean's go was "Yes land it" IF the read was clean; it is not, by one answer, so
nothing landed. Eight rounds measured the head's PLACE and its pitch; nobody measured the readers that take the
place as an input (the dot's owner, flags, beams, rests moved too). Round 9: the cause, every dot and value that
moved, the fix in the consumer, proof on the saved sample records.

## Round 9 (2026-12-17, `origin/lane-2.593` 980183fab): the false dot's cause -- a clean place woke a place-only dot rule; 19 readers take a head's place, three were measured; the fix withdrawn
CAUSE (the lane's): the switch is `OMR_HEAD_PLACE_FROM_INK`. The B4 head's place, read from its ink, became
clean (4.32 -> 4.0). The dot rule of ROADMAP 2.128 (`right_of_a_head_at_its_dot_step`) accepts a dot BY ITS PLACE
ALONE and had been silent only because the place was unclear; it now took the speck `glyph/11/0/1/10/1` -- about
0.3 space of ink touching the line below, where the lower slur begins (the lane's look: the slur's tip cut off by
the line; on the crop it is a quarter the size of a Brahms dot) -- as the half note's dot, and the other head on
the stem shared the value. It breaks the rules that own a dot's owner: page-facts (a dot stands in a space; a
dot does not touch its note), DECISIONS 2026-12-12 (a dot belongs to the head whose ink it stands beside).
The same switch made `_hangs_from_local_line` refuse every whole rest (their rows carry the ink keys): WHOLE
RESTS WERE WRITTEN AS QUARTER NOTES (Litolff p6 bars 88 and 101, p8 bar 112 on two staves) -- rests -4, notes +3.
LESSON (the consumer list): these readers take a head's place as input -- dots (`_pos_verdicts` /
`dot_head_compatible`, `_attached_dots`, `_dots_boxed_as_heads`, `reconcile_unjoined_dots`, `_missed_dot_page`);
the whole rest (`_hangs_from_local_line`); the accidental's owner, arc kind and stem join
(`adjudicate_accidental_owner`, `adjudicate_arc_kind`, `_head_extent`, `_long_chord_stem_tip`); chord seconds
(`_vertically_separated`); the ledger count and not-a-notehead (`gather_far_head_ledger_positions`,
`_unladdered`); and later `consequences`, `carry_clef_past_unread_mark`, export `_tie_end_unsure`,
`_settle_folded_pitches`. Rounds 1-8 measured pitch, arc kind and ties/slurs. Two of the unmeasured broke.
Every consumer from `flow_map --quantity Q.NOTEHEAD_STAFF_POSITION` is measured before a place reader changes.
THE SEVEN DOTS THAT MOVED (right / wrong is the lane's look; sheet `out/print/2593-r9/dots_sheet.png`, red box =
the head's detector box, blue box = the dot's): Litolff 11/0/1/10/7 and 10/8 gained, WRONG (3 beats in 2/4);
Brahms 5/1/12/9/12 gained, WRONG (no dot in the print; a new red bar); Brahms 8/0/2/0/10, 8/0/3/5/19, 8/0/8/10/4
gained, right (the dot stands in the space, the 6/8 bars fill); Brahms 8/0/7/12/0 LOST, wrong (the dot is plain;
a new red bar).
NEW RED BARS, first change: Litolff P1 88, P2 101, P11 112, P12 112 the whole rest became a quarter note; P2 212
the false dot; Brahms P13 45 a dot gained, P11 58 a dot lost. One more on each plate not found. Eighths lost
(e.g. 4/1/7/0/1 -> narrowed `dot_ink_no_box` via `_missed_dot_page`): not traced.
KEPT (f74be6544): under the head switch the whole-rest hang test starts from the place the OFF arm reads (a BOX
place: say so) -- restores the OFF reading; not yet proved on a page.
WITHDRAWN (7a4b8154a, reverted by 980183fab): "a dot reached by its place alone narrows the note, never decides
it dotted" fixed this note and narrowed 25 real Brahms dotted quarters on pp 5 and 8 -- and A NARROWED NOTE IS
NOT WRITTEN AT ALL, so 26 notes left the file. Two ink cues measured, neither separates the speck from Brahms's
real dots (distance from the line; box size against the head); on the binarized page many Brahms dots merge
with the lines. The real-pixel test of `glyph/11/0/1/10/7` stays (two ON cases expected to fail; its red control
passes).
THE CLEFS (sheet `out/print/2593-r9/clefs.png`, the detector's boxes): the Litolff P4 changes at 72, 92, 180,
213, 221, 240, 265 and P11 59 stand just before the barline -- the end of the bar before is their place; P4 248
right; Brahms P4 134 right. WRONG: Litolff P4 202 -- the tenor clef stands INSIDE bar 202 after the rest; ON
writes it at the start of 203, so the notes after it in 202 are read in the old clef
(`OMR_CLEF_CHANGE_BAR_FROM_ITS_INK`).
Check 246. Judged right -> wrong is STILL 1 on the branch. Nothing landed.
THE MANAGER'S READING AND DECISION (OURS): the gain this lane measured is PITCH (and the arc kinds that follow
it). Round 10 narrows the switch to that: only the readers whose change was measured take the ink place; every
other reader in the list above reads exactly what it reads today, until it is measured in its own round (the
dot's owner by ink first). That is unfinished by the rule "boxes identify; the ink is read" and is said so; it
is not a regression. Also for the ledger of losses: "a narrowed note is not written" -- `value_narrowed` is the
largest red-bar reason on both sample plates (Litolff 61 bars, Brahms 47-48).

## Round 10 (2026-12-17/18, Opus): THE INK PLACE IS FILED BESIDE THE OLD PLACE AND READ ONLY BY PITCH AND TIE/SLUR KIND -- dots, rests, values hold; two things moved that must not; NOT LANDED
Filed by the manager from the lane's report (`origin/lane-2.593` d9c13aa2f; kept records
`/private/tmp/claude-501/s/939606582134/scratchpad/r10/`, 2.7 GB). STAGED; GATHER files the fact, ADJUDICATE and
EXPORT read it. The lane's numbers; the manager's look where it says so.
CAUSE (of round 9's faults): one place quantity fed about 19 readers and eight rounds measured two of them.
PROCESS LESSON: a quantity's readers are listed from the code before its value changes.
BUILT: with `OMR_HEAD_PLACE_FROM_INK` on, the head's ink place is filed as its own fact
(`Q.NOTEHEAD_STAFF_POSITION_INK`) beside the place every other reader uses, which is filed exactly as with the
switch off. `test_head_place_seam_2593.py` takes the list of ink readers from `flow_map.build()` and fails when a
new reader of the ink place appears or a listed one stops reading it.
  ON INK: the pitch (`consequences.restate_pitch`, `_stacked_upper_verdict`); the tie/slur kind
  (`adjudicate_arc_kind`, `_local_position`, `_head_step`, `_guessed_steps`, `_position_detail`,
  `_tall_end_step`); `export._tie_end_unsure`; `_head_place_refusals`; and `_head_extent` (only the tie
  same-pitch step calls it).
  UNCHANGED ("box, unchanged, owed its own round"): `_pos_verdicts` / `dot_head_compatible`, `_attached_dots`,
  `_dots_boxed_as_heads`, `reconcile_unjoined_dots`, `_missed_dot_page`, `_hangs_from_local_line`,
  `adjudicate_accidental_owner`, `_long_chord_stem_tip`, `_holds`, `_vertically_separated`,
  `gather_far_head_ledger_positions`, `_unladdered`, `consequences._staff_step`, `carry_clef_past_unread_mark`,
  `export._step_of` / `_settle_folded_pitches`.
THE CONTROL FAILS WHERE IT SHOULD: round 9's ON on Litolff p11 -- dots +2, accidental +1, judged right->wrong 1.
FIVE PAGES, OFF against ON (one gather per arm, records kept):
  Litolff 11: ties +4 -6, slurs +2, pitches ~9, blue +10; red 0->0; not written 152->152
  Litolff 6:  pitches ~11, blue +16 -2; red 0->0; not written 340->340
  Brahms 5:   pitches ~2, blue +4; red 0->0; not written 624->624
  Brahms 8:   NOTES -1, slurs +4 -2, pitches ~2, blue +9; red 0->0; not written 235->236
  Litolff 8:  ACCIDENTALS -2 (one printed sharp, both voice copies), ties -2, slurs +2, pitches ~12, blue +19 -1
  Dots, rests, flags, beams, values: 0 moved on all five. "Keys / meters lost" are OFF's repeats beside a
  bar-start clef, as in the round-8 sample.
THE TWO THAT MOVED:
  Brahms p8 `glyph/8/0/2/7/11` (OFF: a half note B-flat 4; ON: not written, marked unread): THE MANAGER'S LOOK AT THE
  PRINT (`out/print/2593-r10/brahms8_lost_note.png`): the box lies on the END OF A TIE under the real dotted
  head -- it is no notehead. OFF wrote a false note; the ink reader rightly finds no head there. Not a loss.
  Litolff p8 bar 24 `glyph/8/1/2/1/2`: the ink place differs by a step from the place at which the unchanged
  accidental reader gave this head its printed sharp, and the sharp is no longer written. Not yet looked at on
  the print; the printed sharp is evidence about the head's line. OPEN -- round 11.
SEAN'S SEVEN DOT NOTES: ON writes all seven exactly as OFF (tiles 1, 2 right: no dot; tiles 3-6 as on main: wrong
by his answers, unchanged, not this lane's).
HIS TRUTH PAGES: pitch wrong->right Litolff p2 7, p3 6; right->wrong 0; Brahms p1 two slurs unwritten->right; the
judged table equals round 8 row for row (hollow 166 right, 0 wrong). Judged right->wrong 0 on every page gathered.
THE CLEF SWITCH is kept and fixed: a clef printed inside a bar goes at that bar's start, in blue, only where notes
of that bar were pitched from it; otherwise to the next bar as OFF does (real-pixel test, Litolff p11 bars 202,
213, 221). Check 246. Tests 122 pass (the lane's run).
NOT VERIFIED (the lane's): the two p8 changes against the print (the manager looked at the Brahms one only); the
last change (a cell with no staff grid is refused once) was not re-gathered; the run used the lane's own two
scripts, not the one shared command; the first Litolff p8 ON gather read the instrument names differently (OCR),
the second matched OFF.

## Round 11 (2026-12-18; `origin/lane-2.593` 1273bfc5c; the lane's numbers unless marked; trace data on the lane branch under `r12/`, crop sheet `out/print/2593-r12/`)
**Cause and lesson.** "Ink place" was scored as one reader and it is two. Where a reading of the head's own ink
PASSES its checks the answer has earned its place; where NO reading passes, the reader still picked a step -- the
one nearest the centre of whatever ink is in its window -- and that choice is worse than the box. Each path needs
its own count, both ways, before it decides anything.

- r11 built: a box taller than one head is looked through WHOLE for its head's step (`TALL_BOX_WHOLE_WINDOW`;
  real-pixel test from Litolff p8 Clarinets bar 24, C#5 kept). An accidental's place filed today (box centre plus
  anchor) disagreed with the head's ink on 101 heads; on Sean's 13 truth cases the ink was right 13 of 13, so that
  rule was not built.
- **Wide read, Litolff half -- NOT CLEAN (the manager's `bar_truth compare`, ON
  `library/_shared-records/sample-read-2593-r11/litolff` against the shared baseline of main e05e3d7a6, pages 2, 4,
  6, 8, 9, 10):** pitch wrong->right 37, right->wrong 17 (3 HIDDEN: p4 Bassoon 89 C3->Cb3, p4 Horn 94 E5->D5, p10
  Oboe 291 G5->Ab5); ties unwritten->wrong 7, right->wrong 3; slurs right->wrong 5.
- **The 17 by how the ink read the head (the lane's trace over every moved head of the six pages):**

  | how the place was read | right->wrong | wrong->right | wrong->wrong |
  |---|---|---|---|
  | a reading passed | 4 | 29 | 6 |
  | no reading passed (ink-centre fallback) | 11 | 4 | 4 |
  | stacked-upper fallback | 1 | 0 | 0 |

  (Oboe 102 matched no head.) 346 heads on the six pages took the fallback; 110 differ from the box. Another head's
  or an arc's ink in the window does NOT separate the sides (arc ink in 5 of 11 losses and 10 of 29 gains).
- The three hidden: Bassoon 89 -- the place did not move; bar 88 became Cb3, both arc ends on one step, written a
  tie, the tie carries the flat. Horn 94 -- two boxes on one half head, a tie's ink at its top, a reading passed.
  Oboe 291 -- the stacked-upper refusal hands back a box float (-1.64) where the OFF pass has -1.0: wiring.
- Ties and slurs by switch (re-adjudicated from the saved gather): `OMR_ARC_KIND_FOLLOWS_GUESSED_HEAD` tie
  wrong->right 2 (p2 Horns, Viola bar 23), losses 0; `OMR_OPEN_ARC_CHORD_MEMBERS` moves nothing on his bars. The
  tie and slur losses follow the fallback pitch moves. The label "tie or slur: follows a guessed note" is scored as
  a word by main's scorer (a scorer gap; the lane's branch edits `bar_truth.py`, which is the truth session's tool).
- **Brahms half: no result.** The full-sample ON arm ended rc=143 in EVALUATE at 30 GB peak; its gather was lost.
  The lane's page-4-alone gather carries no meter (70 whole-bar rests written four beats), so the manager's score
  of it against the eight-page baseline is not like with like and is not counted.

**Manager (OURS), round 12:** the never -- where no reading of a head's own ink fits, that ink does not choose the
step; the head is written exactly as main writes it today and the refusal is recorded with its candidates; those
heads go to the loss ledger as one situation (counted right/wrong by his truth first). Stacked-upper wiring fixed.
Bassoon 88-89: look at the print before any rule. The four passed-reading losses traced for a shared likeness,
counted both ways over the 39 passed moves. Brahms: page 4 alone, OFF and ON, like with like; the full sample once
the Litolff half is clean.

## Round 12 (2026-12-18; `origin/lane-2.593` 8afe9c43c; the lane's numbers; the manager re-scored the replay's pages 4 and 10 with main's `bar_truth compare` and got the same)
**Cause and lesson.** One switch ran two readers: a reading of the head's ink that passed its checks, and a fallback
that answered from whatever ink was in the window when no reading fit. Before a mechanism is scored, split it by
which path gave the answer and count each path both ways.

- **The never, built** (`head_place_ink.NO_READING_WRITES_AS_TODAY`, `gather._ink_place_as_today`): where no reading
  of a head's own ink fits, that ink does not choose the step; the head is written as main writes it (same step, same
  colour) and the row carries the refusal with the steps the ink allowed and its margin. Real-pixel control: Litolff
  p8 Clarinets bar 235 (`glyph/8/1/2/7/6`) stays on B-flat 4; fails on the round-11 tree.
- **The stacked-upper fallback** no longer reaches the ink place (Oboe 291: `_stacked_pair_resolve`'s refusal
  returned a box float).
- **Proof: the saved Litolff ON gather replayed with the never, six truth pages, main's bar truth against e05e3d7a6:**

  | measure | round 11 | round 12 |
  |---|---|---|
  | pitch right->wrong | 17 | 4 |
  | pitch wrong->right | 37 | 29 |
  | tie right->wrong / right->gone | 3 / 3 | 0 / 0 |
  | tie unwritten->wrong | 7 | 6 |
  | tie wrong->right / unwritten->right | -- | 5 / 6 |
  | slur right->wrong | 5 | 2 |
  | the label scored as a word | 30 | 0 |

  The four: Horn 94 E5->D5 (plain; two boxes on one half head, a tie's ink at its top), Violin 106 D5->Eb5 (blue),
  Violin 289 Eb4->D4 (blue; its slash lost), Bassoon 89 C3->Cb3 (plain; not a place loss -- see below). What the
  three place losses share (a second box on the head) also holds on 11 of the 29 gains: not a rule; ledger.
- **The 346 no-reading heads** on the six pages, by main's step: 122 right, 38 wrong, 39 outside his answered bars,
  147 not matched to a scored note -- one ledger situation.
- **Bassoon bars 88-89 (Litolff p4):** nothing stands before bar 89's head but the end of the arc; bar 88 is a
  C-flat half note tied over. Page-facts (Sean 2026-10-30): "A tie carries an accidental even across a bar line."
  His bar truth has bar 89 as C natural. His rule against his truth: a question for him, nothing built.
- **Brahms p4, single page both arms (like with like):** no pitch moved; slur unwritten->right 3; one right->wrong
  that is our own blue label scored as a word (Viola 63).
- The Brahms full read's rc=143 was not sent by the lane's scripts (no timeout, no kill in them); cause unknown.

**Manager (OURS), round 13:** where a head's ink reading passes and its step differs from main's, the head is
written at the ink's step in blue with both steps as candidates -- unless a measured bar separates the plain ones;
Oboe 290-291's arc traced; main merged; then the full page-sample read, ON only, against the re-saved baseline.

## Round 13 (2026-12-18; `origin/lane-2.593` 31dcfc164; the lane's numbers; the manager read its scored rows)
**Cause and lesson.** A passed reading of a head's own ink was written plain even where it disagreed with the step
every other reader takes from the box; no measured bar ever justified that. When a new reader replaces an old one, a
disagreement between them is evidence in its own right: it is written as a guess carrying both answers, never
settled quietly for the new reader.
- Built (OFF, `head_place_ink.INK_BOX_DISAGREE_GUESSED`, `gather._ink_box_disagree`): where a passed ink reading and
  main's step differ, the head is written at the INK's step, blue, with both steps as candidates (the ink's first),
  reason "its ink and its box disagree on the line or space"; where they agree, unchanged.
- Replay on the saved Litolff ON gather, six truth pages, main's bar truth (6937ae882) against e05e3d7a6: pitch
  right->wrong 4, ALL BLUE (Bassoon 89, Horn 94, Violin 106, Violin 289), none plain; wrong->right 29, all blue;
  wrong->wrong 6, all blue. Cost: 19 notes that were right and plain in round 12 are right and blue; 163 heads blue
  plate-wide. Ties wrong->right 5, unwritten->right 6, unwritten->wrong 6; slurs wrong->right 2, unwritten->right 1,
  right->wrong 2 (Violin 106 marked; Oboe 290->291 plain, hidden); slash right->gone 1 (Violin 289); clef
  unwritten->right 3, wrong->right 3. The 17 words right->wrong under main's scorer are our own blue label (80 in
  the file): the scorer change is with the bar-truth session.
- Oboe 290->291: the page arc binder (`ownership._page_binding`, run 70, no detector box) chose near-tied head ends
  and found their pitches different, so wrote a slur: the loss ledger, not this lane.
- Owed: a real-pixel control on Horn 94 (the first is a record-value test); the full page-sample read, ON only,
  against the baseline re-saved on main 6937ae882.
- Main 6937ae882 merged (no code conflict); check 246, every line ok (the lane's paste).

## The full page-sample read and Round 14 (2026-12-18; `origin/lane-2.593` 6c45f4d95; filed by the manager; the lane's numbers except where "manager's" is said)
- FULL READ (fe2d2c311, four switches ON only, against the shared reading 6937ae882; both proof pages IDENTICAL against the
  baseline's own alone reads; 183 min, max resident 41 GB). On his truth pages (manager's `bar_truth compare`, main's scorer): pitch
  wrong->right 30 (with Bassoon 89, right by his 12-18 "Cb"), right->wrong 3, all blue -- p4 Horn 94 (D for E), p4 Violin 106
  (E-flat for D), p10 Violin 289 (D for E-flat); ties wrong->right 5, unwritten->right 6; slurs wrong->right 2, unwritten->right 4
  (3 on Brahms p4); clefs 6; six notes newly written blue without their tie; Oboe 290-291 ties written as a blue slur; judged
  right->wrong 0; red bars 82->82, 69->69; no dot, rest, flag, beam or value moved; the keys and meters that vanished (19 + 13) each
  repeated the one in force at a clef change. NOT CLEAN by the 12-17 definition; Sean, shown the sheet: "One more round".
- ROUND 14, THE COUNT (every head the ink places, written as its own note, his truth pages): hollow on a line 176 -- ink right 152,
  box right 137, ink wrong where box right 0, ink right where box wrong 15; hollow in a space 257 -- 245 / 243 / 1 (Bassoon 89) / 3;
  filled fused to a second 25 -- 21 / 21 / 1 (Horn 94) / 1; another mark runs on from the oval 5 -- 5 / 5 / 0 / 0; alone 1883 --
  1746 / 1738 / 2 (Violin 106, 289) / 10. THE INK BEATS OR EQUALS THE BOX IN EVERY SITUATION; THE THREE WRONG NOTES SHARE NONE.
  Horn 94 and Violin 289 are hollow in print and boxed filled (123 such heads on Litolff: ink loses 2, gains 4); taking "hollow"
  from the ink's own hole fixed none of the three and moved 5 right heads wrong -- not built. Brahms p4: 550 heads, ink = box.
  The three are written blue carrying both steps (D5/E5, E5/D5, D4/E4 -- candidates spelled without the key's flat).
- ROUND 14, WHAT WAS BUILT: the arc binder took each end's step from the head's BOX (`ownership._tall_end_step` /
  `_step_with_extent`) although the head's place is now read from INK -- one note carried two places. Now, where a head's place was
  read from its ink, the binder's end step is that ink place (`ownership._ink_end_step`, rides `OMR_HEAD_PLACE_FROM_INK`); the ink
  may only settle "same place", never "different" (a first build let it, and wrote one plain extra slur at p9 Trumpet 251-252).
  Counted both ways first: 3 become right, 0 wrong. Replayed from the full read's own gathered records (control: the unchanged
  replay reproduces the ON file but for one `cresc.` spelling per plate): Litolff Oboe 290-291 and Clarinet 84-85 slur -> tie, the
  wrong Clarinet 84 slur gone, one new tie on p4 Clarinet off his bars; Brahms 0 of 2672 arcs moved. Now on his pages (manager's
  scoring): pitch 30 / 3 as before; ties wrong->right 6, unwritten->right 7, five notes newly written blue without their tie
  (Clarinets 48, Bassoons 48 p2; Violin 157 p6; Oboe 288, Clarinet 292 p10 -- the binder change cannot reach them, no end step
  moved); slurs wrong->right 3, unwritten->right 4, right->wrong 1 (Violin 106, in a marked bar, it follows the wrong pitch);
  NOTHING WRONG WRITTEN PLAIN. Tests 390 pass; check 246, all ok.
- PROCESS LESSON: when one value moves to the ink, every reader of that value moves with it (ask `flow_map --quantity` for the
  consumers before the landing read, not after). And the ink read and the box read fail on DIFFERENT heads: where they disagree
  by a step the honest answer is the blue two-candidate guess; no upstream cause was found for the three.

## Round 15, steps 1-3: a second look at the two-step heads (2026-12-19; `origin/lane-2.593` 4dc5dde80, scripts and tables in `r15/`; the lane's numbers from about ten minutes of scripts -- quick witnesses, not readers; the reading of the tables under MANAGER is the manager's)
- Sean 2026-12-19: "Keep working on the ink lane. There has to be a way to mimic what the human eye and brain does to identify
  these notes in the right place. Is it determining how much ink is where? Multiple passes on blue notes? What do you think?"
- POPULATION, his seven sample truth pages: ink and box disagree 37 (his step among the candidates on 36; 33 written right, 3
  wrong); two readings of the ink fit, Litolff 109 (written at the box's step, 41 blue), Brahms 5; one head boxed twice, 8
  measurable (of Probe S's 31 the ink reads both boxes at ONE step on 14 and one box has no ink reading on 17 -- the step apart
  is box against box, never ink against ink). Brahms p4: 7 heads in all, every one written his.
- WITNESSES, each both ways (Litolff, 142 heads with his step among the candidates; control 400 filled + 339 hollow right heads):
  the neighbour ruler picks his 52, the other 8, silent 82 (contradicts the control 12 / 30, mostly across a barline or inside
  a chord); where a line enters the head 62 / 9 / 71 (22 / 53); the page's own heads 83 / 12 / 47 (19 / 6); the stem's end
  19 / 11 / 112 (16 / 27; it is the head's own outline, not a separate stroke); the hole as white enclosed by the head reads 22
  of 73 printed-hollow heads boxed filled and calls 2 of 1892 filled heads hollow.
- PAIRS: line entry + the page's own heads agree on 51, his on 49, and never both contradict a right control head (0 of 1150 with
  Brahms); as a second pass it would move 6 two-step heads -- 5 wrong -> right (Violin 289 among them), 1 right -> wrong
  (`glyph/2/1/1/14/3`, by look two printed heads a second apart). First look + the page's own heads: 51, his 50, moves 3, all
  right. First look + line entry: 35, his 34, moves 4, all right. The neighbour ruler with the first look moves 8: 5 right, 3 wrong.
- Violin 106 (`glyph/4/1/8/8/10`): every witness reads the top space (E-flat) against his D. Horn 94: the first look and the
  neighbour say his step, line entry and the stem's end the other.
- The lane stopped before building: no pair is right on EVERY case, and its cause -- "all witnesses read the same merged ink at
  600 dpi black and white" -- is right as far as it goes.
- MANAGER (OURS): (1) the bar "right on every case" was the manager's and was too strict for a pass that only chooses which of
  two carried steps is written first and leaves the note BLUE -- the cost of being wrong there is a marked guess in the other
  order; plain is a different, stricter bar and needs its own count (three witnesses agreeing). (2) Both scans are ONE-BIT
  images inside the PDF (Litolff 2897 x 3813 px for a 4.8 x 6.4 inch miniature page -- a staff space is 16 px, a notehead about
  22 x 15 px; Brahms 5276 x 6940): there is no grey edge to recover, and a filled head in a Litolff space is a black block
  between its two lines. (3) Violin 106 on the page raster is such a block filling the TOP SPACE, nothing below the second
  line -- put to Sean as a question about his answer, as Bassoon 89 was. ROUND 15 CONTINUES with a fresh agent: the two
  witnesses rebuilt as readers and the second pass measured by replay.

## Round 15, continued: the second look, built and replayed (2026-12-19, Opus; `origin/lane-2.593-r15` 03bf28e70; the lane's numbers except where MANAGER; scripts, crops and replay scores in `r15b/`)
- CAUSE (the lane's): a Litolff page is one-bit and tiny -- a filled head in a space and one on a line differ by about two pixels
  of white, so the head's own outline cannot settle two steps. The eye settles it from a second source: the page's other heads.
- PROCESS LESSON: measure a witness only with what the pipeline can know -- "the page's own heads" was rebuilt from heads the first
  look placed plainly, not from Sean's right answers, and got stronger.
- LOOK FIRST (40 two-step heads, written down before any witness): where the hole sits against the line; whether the head fills its
  space or leaves white at the far line; the same shape elsewhere on the page; the other head of a second; ledger lines beyond the staff.
- WITNESSES, both ways (Litolff: 142 two-step heads whose right step is a candidate, Violin 106 his by his 12-19 "Eb"; control: EVERY
  plain head he says right, 1,810 Litolff and 498 Brahms) -- his / other / silent; right heads contradicted Litolff / Brahms:
  where a line enters the head (outline) 63 / 8 / 71; 132 / 53. White next to the line (outline, new) 34 / 4 / 104; at most 12 / 0.
  The page's own heads 99 / 11 / 32; 69 / 9. The neighbour ruler 53 / 7 / 82; 83 / 11. Dropped: the second's partner (silent on
  all 142), the head's touch, the stem's end.
- REORDER (built; the note stays BLUE): where line entry and the page's own heads agree on one CANDIDATE it is written first --
  58 heads, 57 his (the other is one box over two printed heads); the two never both contradict a right head (0 of 2,308).
- PLAIN is NOT earned: first look + the page's heads + the neighbour agree on 33, all his, control 0 -- but on 2 more heads all
  three agree on a wrong step the ink never offered (`glyph/10/1/5/8/9`, `glyph/6/1/1/10/5`).
- NEAR STEPS: 109 Litolff and 5 Brahms heads on his pages were written PLAIN at the box's step though the ink allowed two steps
  (88 right, 17 wrong); they are now blue with both. MANAGER'S COUNT of the files: blue marks Litolff 1,055 -> 1,157, Brahms
  516 -> 565 across the sample -- the price of marking those 17 is about 90 right notes turned blue on his Litolff pages.
- REPLAY, MANAGER'S OWN SCORE (the control arm reproduces round 14 but for `cresc.` spellings): against the control, p10 Violin 289
  and one p8 head wrong -> right (blue); p2 Oboes 48 (one box over two heads) G5 gone and F5 written, its tie unwritten (blue); one
  p10 slash unwritten -> right, NOT yet accounted for; Brahms p4 nothing. Against the shared OFF reading, pitch wrong -> right
  p2 5, p4 7, p6 5, p8 3, p9 3, p10 7 = 30 (+2 right by his 12-18 "Cb" and 12-19 "Eb", still printed as right -> wrong until the
  truth is rebuilt); right -> wrong ONE: p4 Horn 94 (blue; a head boxed twice). Ties unwritten -> wrong 6, all blue.
- OFF HIS PAGES 9 notes moved: 2 right by the lane's look, 3 hollow heads at the top line it cannot tell, 4 on Brahms not looked at.
- MOZART 40, Baerenreiter (pp 0, 6, 7; 1,180 heads): the pair goes against a plain reading on 5 -- all far heads on ledger lines or a
  stacked pair outside the staff; the pass is now silent past the first space outside the staff (the ledger lines decide there).
- INK OR BOX: the step written first and both candidates come from ink; the box only says which outline.
- NOT A PAGE READ YET: the witness facts were filed by the replay script. A real gather files none, so in the pipeline the reorder
  is silent and only the near-step blue fires. Tests pass, `staged.check` 246.
- ROUND 16 (open): file the facts where the page is read; one head boxed twice is one head (Horn 94); merge main; then the landing read.

## Round 16, part 1: the second look is filed where the page is read; "boxed twice" is not Horn 94's fault (2026-12-19, Opus; `origin/lane-2.593-r16` 3a2e3da21; the lane's numbers; tables and scripts in `r16/`)
- CAUSE (the lane's): Horn 94 is not two boxes reading two places -- both boxes read the SAME ink, and that ink reads D where Sean
  reads E. "Read the head once, from its ink" cannot fix it. PROCESS LESSON: count a rule both ways before blaming the group --
  Probe S's "a step apart" was box against box; ink against ink it is one step.
- FILED WHERE THE PAGE IS READ: `gather.gather_head_place_second_look` runs once per page at the end of
  `gather_notehead_positions` and files `Q.HEAD_PLACE_SECOND_LOOK` (the candidate steps and what each witness names), computed by
  `head_place_second.page_facts` -- one implementation, which the replay script now calls. The second look itself stays in
  ADJUDICATE. The witnesses are sized from each page's own line thickness and staff space: on Litolff and Brahms p4 that equals
  round 15's fixed sizes; on other Brahms pages the lines are 7 px, not 6, so 50 facts differ and 11 heads off his pages change order.
- PROOF (Litolff pp 8 and 10, Brahms p4 read the way the lane read takes pages, 22 min, 11.4 GB): the filed facts match the
  replay's on every head (129 + 12); p10 Violin 289 is written E-flat 4 and p8 Bassoon 245 A-flat 2, both right, both blue.
- BOXED TWICE, both ways on his pages (Litolff / Brahms p4): one outline and the ink says nothing 334 (15 wrong today) / 77; one
  outline at the step written 102 (3 wrong, Horn 94 among them) / 34; the rule would move ONE note, right -> wrong (Clarinet 244);
  two outlines, left as today, 314 / 57. Nothing wrong -> right. NOT BUILT.
- SMALL ANSWERS: p2 Oboes 48 lost its tie because the note became a guess carrying two steps (a guess stays a guess downstream,
  round 5), not through `_ink_end_step`. The p10 slash is Violin 289's tremolo stroke: the scorer matches a slash through its
  note's pitch -- accounted. The four Brahms notes off his pages, by the print: p12 Violin 76 a box over tremolo strokes (both
  arms invent a note), p12 bar 80 and p25 bar 141 right, p25 bar 153 cannot tell.
- The lane STOPPED before the merge and the landing read because the manager's brief said to stop if the boxed-twice dry run
  failed -- a condition that was too tight (the wiring was the gate for the read, not Horn 94). PART 2: merge main, fast tier,
  check, the landing read; Horn 94 goes to Sean as a tile (the ink reads D, he reads E, the first look and its neighbour say E).

## Round 16, part 2: main merged, the landing read (2026-12-19; `origin/lane-2.593-r16` 6e87feb48; the lane's numbers except where MANAGER; scores in `r16/landing/`, the read in scratchpad `r16read`)
- MERGE of main: one conflict, the generated `docs/data-flow.md` (regenerated); `gather.py` and `ownership.py` merged on their own.
  Fast tier 14,031 passed, 0 failed. `staged.check` TOTAL 247 against main's 246: the one over is flow_map's "filed only behind an
  OFF flag" for the new second-look row -- it goes when the switch is ON by default (to be confirmed at the landing).
- THE LANDING READ: the four switches ON, the full frozen page sample from GATHER, against the shared reading of main d1f8983df
  (184 min, 41.6 GB peak; companions 32 min). Both check pages identical to the baseline's own; no stalled reads in the logs.
  Judged answers right -> wrong 0 (263 tiles).
- MANAGER'S OWN SCORE of the files, per truth page: pitch wrong -> right Litolff p2 5, p4 7, p6 5, p8 4, p9 3, p10 7 (31) and
  companion p3 6; Brahms p4 and p1 none. Pitch right -> wrong 3 on p4, all blue: Bassoon 89 and Violin 106 are RIGHT by Sean's
  12-18 "Cb" and 12-19 "Eb" (truth not yet rebuilt; Violin 106's slur follows it); HORN 94 (E5 written D5) is the one note a step
  off -- by the manager's look at the tile too the head sits in the top space, so the ink reading is what is wrong.
  Ties wrong -> right 6, unwritten -> right 7 + 4 on p3; seven "unwritten -> wrong", all BLUE and all the same thing: the note is
  now right and its tie is still unread and marked (p2 Oboes, Clarinets, Bassoons 48; p6 Violin 157; p10 Oboe 288, Clarinet 292;
  p3 Clarinets 49). Slurs wrong -> right 3 + 1, unwritten -> right 1 + 3 (Litolff) and 3 + 2 (Brahms p4, p1); right -> gone 1 in a
  marked bar (p3 Bassoons 73, NOT yet traced). Clefs: the Bassoon clef change on pp 4, 6, 10 now stands in the bar where it is
  printed. p2 Oboes 48 (one box over two heads): F5 written for G5. No dot, rest, flag, beam or accidental moved (lane's).
- MARKS (manager's count of the files): blue Litolff 969 -> 1,202, Brahms 509 -> 567; red labels "arc: tie or slur unread"
  164 -> 209 and 120 -> 137, everything else red unchanged; red bars 82 -> 82, 69 -> 69 (lane's).
- THE SCORER: main's `bar_truth` counts our blue label "tie or slur: follows a guessed note" as a wrong word (22 on his Litolff
  pages); the lane's label skip (b850f4347, in the truth session's file) goes in with the landing.
- NOT CLEAN by the 12-17 bar on exactly: Horn 94 (one note right -> wrong, blue); the p3 Bassoons 73 slur (to trace). Put to Sean.
- THE p3 BASSOONS 73 SLUR, TRACED (a small read-only agent, from the saved records; the page not looked at): it is the upper arc,
  F3 in bar 73 to G3 in bar 74. On main its two ends' places sat 0.44 space apart, just over the 0.435 "two different places"
  cut-off, so it was written a slur (`page_binding_different_pitch`). With the right end's place read from its INK they sit 0.28
  apart, so `_page_binding` refuses it (`step_between`) and the arc is marked red "arc: tie or slur unread" on its first note;
  the other slur there is written right as before. The extra plain C3 main wrote in that bar is now a blue second B-flat.
  Nothing there is wrong and unmarked. ACCOUNTED: a slur main got right by 0.005 of a space is now honestly unread and marked --
  the 0.435 cut-off is a number tuned on box places and is owed a re-measure against ink places (to the ledger, with 2.595's
  Bassoons 67 at 0.27).
- CORRECTION, 2026-12-19 midday: HORN 94 IS D. Sean, shown the tile: *"The horn note is a D"* (DECISIONS 12-19;
  `answers/answers-2593-r16-horn-94.json`). His truth's E5 was a slip; our ink reading is right; the manager's look ("the head sits
  in the top space") was wrong. The landing read therefore has NO pitch right -> wrong on his pages, and round 16's "boxed twice"
  count loses one of its three wrong cases. The truth session is told.

## The landing's gate caught a real fault (2026-12-19 afternoon; the landing agent's numbers; `origin/lane-2.593-landing` 86484da6f = main + the lane + the flip; NOT on main)
- With the four switches ON by default the fast tier failed 127 tests in 24 files (13,951 pass). Twenty files fail through
  `OMR_HEAD_PLACE_FROM_INK` alone, and the cause is in the lane, not in the tests: with the switch ON every reader of a head's place
  reads ONLY `Q.NOTEHEAD_STAFF_POSITION_INK`, which GATHER files only when the switch is ON. A record gathered before the lane has
  no such rows, so re-adjudicated on the new defaults it loses nearly everything -- the saved Brahms slice of the 20261029-night
  gather: pitched notes 4,764 -> 6, ties 934 -> 0, slurs 582 -> 0, accidentals 1,096 -> 0, red 633 -> 4,722; nothing raised.
  The lane's own rule ("no ink reading -> as today") was never met by a record with no ink rows: all sixteen rounds read pages
  gathered with the switch on, and ran the fast tier with it off.
- The landing read Sean approved was real pages gathered ON; it stands. Round 17 (Opus, a fix round to the landing): one definition
  of the fallback used by every reader; proofs on an old record (identical to OFF), a new record (identical to the lane today)
  and a control from a real pre-lane slice that fails on the old commit.
- MANAGER'S LESSON (OURS): a lane's last round before its landing read runs the fast tier with its switches ON, and re-adjudicates
  one saved gather made without them. The gate "fast tier on the merged tree" did its job here; the lane brief should have.

## Round 17 and LANDED (2026-12-19; Opus fix round, `origin/lane-2.593-landing` 7e1d6525f = main; the agent's numbers, proofs re-checked by the manager)
- THE FIX: one definition, `head_place_ink.place_rows`, taken by every reader of a head's place (`consequences.restate_pitch`;
  `ownership._local_position`, `_head_step`, `_guessed_steps`, `_position_detail`, `_tall_end_step`, `_head_extent`,
  `adjudicate_arc_kind`; `export._tie_end_unsure`, `_head_place_refusals`): a head whose ink was read is at its ink's place; a head
  with NO ink place on the record is read exactly as before the lane. Per head. An ON gather files an ink row for every head
  (where the ink cannot tell, the shared row copied with its refusal), so on such a record nothing changes.
- PROOFS (manager ran the `cmp`s): the old Brahms slice with defaults = with the switches `0`, byte for byte (4,764 pitches, was 6);
  a fresh two-page ON gather (Litolff p4, Brahms p4) reads byte-identically before and after the fix; the control
  `test_head_place_old_record_2593` (real pre-lane Litolff rows) fails on 86484da6f and passes on the fix.
- GATE: fast tier 14,080 passed, 1 failed (stale data-flow page, regenerated). `test_every_guess_shown_2_410` lacked the new ninth
  guess reader in its stub list; two lane tests pinned "OFF when unset"; `test_staged_pipeline` now expects the ink place as the
  pitch's source on a fresh gather. `staged.check` 246, ok (manager's run on main too).
- LANDED: main 7e1d6525f, four switches ON by default (`OMR_HEAD_PLACE_FROM_INK`, `OMR_ARC_KIND_FOLLOWS_GUESSED_HEAD`,
  `OMR_OPEN_ARC_CHORD_MEMBERS`, `OMR_CLEF_CHANGE_BAR_FROM_ITS_INK`); the scorer's label skip went in with it.
- TO THE LEDGER (2.601), not another round: heads boxed twice (15 + 2 wrong today on Litolff); the 0.435 "two different places"
  cut-off re-measured on ink places (p3 Bassoons 73, 67); the seven ties still unread beside a note now right; p2 Oboes 48 (one
  box over two heads); the extra blue (Litolff +233, Brahms +58 on the sample).
