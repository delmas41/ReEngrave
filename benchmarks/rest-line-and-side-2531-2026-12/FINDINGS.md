# 2.531 — a half rest sits on its line, a whole rest hangs from it. BUILT OFF (`OMR_REST_LINE_AND_SIDE`). Not landed.

Manager-written from the lane report of 2026-12-15 (Opus; the lane's own FINDINGS write was refused by the subagent hook).
Branch `lane-2.531` 29882e6e8. Saved records only, re-adjudicated and re-exported, the same stages in both arms; no gather.

## Cause, and the lesson
STAGED ADJUDICATE, `rhythm._rest_ruling`: whole against half was decided by how high the block stands on the staff, against
staff-wide lines (`_rest_slot`). It never asked which EDGE touches a line. So a rest the score moved to another line is held
out (`rest_stands_where_no_rest_hangs`) or misread: a second voice's whole rest hanging off the bottom line; Baerenreiter
half rests sitting on the 4th, middle or top line. The page stroke map already records both ends of each block against its
own staff's lines at its own x; that measure separates whole from half on every block checked.
**Lesson: the rule for what a mark IS had been written as a rule for where it usually sits. Write the convention's relation
(top edge on a line = whole, bottom edge on a line = half) and displaced rests read with no extra rule.**

## Step 0
(a) Sean's three pages (12-13 night slices, re-adjudicated on main, OFF). Litolff p2-3: whole (bar) rests 253 right, 5 unread
(Clarinets 32, 67, 68, 70: a second-voice whole rest off the bottom line -- 67 boxed and held out, 68 / 70 no box, 32 lost at
export; Trumpets 46 found by the empty-bar search and not written, EXPORT); eighth 30 right / 1 unread / 3 wrong; quarter
106 / 2 / 1. Brahms p1: eighth 95 / 10 / 4, quarter 17 / 3 / 2, whole 5 / 1 / 0 (voice fusion and time shifts in bars 8-13;
Oboe 11 a voice-2 whole rest). HIS ANSWERED BARS PRINT NO HALF REST: no whole / half cause reaches 8 there.
(b) Three whole movements: a whole-rest box and a half-rest box on one block: Mozart 4, Litolff 1, Brahms 0. A written whole
rest in a voice that also holds notes: Litolff 8, Brahms 7, Mozart 39.
(c) Line and side on every whole / half box: where today's reading is decided the measure agrees (Mozart 691 whole rests
hang, 179 half rests sit). LARGEST CAUSE: a rest held out whose line and side the ink tells: 76 (Mozart 40, Litolff 33,
Brahms 4); a seeded 12 (seed 2531): 12 of 12 match the lane's look at the print. Second: a whole-rest box written whole that
sits: 14 (13 Mozart half rests on the middle line; 1 Litolff p11 Bassoons -- the open question).

## Built, and its nevers
`rhythm._rest_by_line_and_side`, called from `_rest_ruling` before the 2.257 rule; pure measure `rest_line_and_side`.
Top edge on a line, bottom off every line -> whole (`rest_hangs_from_own_line`; EXPORT's own-voice rule for displaced whole
rests then applies). The mirror -> half (`rest_sits_on_its_line`). The detector's class is a witness: the rule acts only
where the slot holds the rest out, or where ink and class disagree. Never from the bar's arithmetic. Never where both edges
or neither stand on a line (today's reading stands; both candidates and the signed margin filed in `detail.line_and_side`).
Never on ink a notehead, beam or word owns. Never outside the rest's size (0.9-2.0 spaces wide, 0.35-1.0 tall): this keeps
noteheads out. Never when the main stroke holds under 80% of the box's ink. OURS: 0.25 space for "on a line" (from 2.257);
the 80% (Mozart and Litolff only).

## Controls (real pixels; `benchmarks/rest-line-and-side-2531-2026-12/real_rows.json`; 24 tests pass)
Whole: his bar-truth Clarinets 67 + 11 whole-rest claim tiles he answered (2.288 r1 / r3): all hang. Notehead: two 2.288 r3
tiles he named "eighth note" that carry a whole-rest box: both "cannot tell". Half: four Mozart blocks, all sit -- THE
LANE'S LOOK ONLY (none of his answers holds a half rest). With the measure off the old slot test holds out or misreads
Clarinets 67 and all four half rests.

## Measure, OFF against ON
His pages: Litolff p2-3 one rest gained (Clarinets 67, unwritten -> right); `bar_truth` right -> wrong 0, unwritten -> wrong
0; Brahms p1 file byte-identical; `judged score-file` both plates right -> wrong 0, nothing else.
Mozart 40 mvt 1 (whole, with 2.528's meter): "does not add up" bars 178 -> 143; red 888 -> 760; blue 609 -> 591. Rests:
32 unwritten -> half, 13 whole -> half, 20 whole -> bar rest, 5 unwritten -> bar rest. Two notes (P190 bars 141, 143)
half / blue -> whole / plain (whole notes by the lane's look). Of 2.528's seeded twelve, 3 now add up (5, 6, 11); no bar
that added up now fails.
Litolff frozen sample: 29 newly written bar rests (mostly voice 2); 9 existing bar rests now come from their glyph at the
same place; ONE bar rest became a half rest: p11 Bassoons bar 206, which now does not add up (the half rest and the half
note land in one voice). "Does not add up" 82 -> 83, red 557 -> 560. Judged right -> wrong 0.
Notehead -> rest: none on any page. `staged.check` 252 on the lane's tree (main 251; not explained).

## Landing test
1. rests right on his pages up by 5: NOT MET (+1; his pages print no half rests: the manager's test line was written
   without looking). 2. judged right -> wrong 0: met. 3. Mozart "does not add up" falls: met. 4. no notehead becomes a
   rest: met. 5. check not above 251: NOT MET (252). 6. fast tier: NOT RUN (another pytest running).

## Open question (sheet cut, print only, not sent)
`2531-sheets/half_rests_on_other_lines.png` + key: seven blocks standing on a line other than the third (1 = Litolff p11
Bassoons on the top line; 2-7 Mozart). "Is each numbered block a half rest?" A no on 1 = the rule made a false half rest.

## Not run
Brahms frozen sample; Litolff whole movement; the fast tier; check on a clean main.
