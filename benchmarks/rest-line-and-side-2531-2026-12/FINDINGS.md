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

## Round 3 (2026-12-15; lane-2.531-r3; flag `OMR_REST_LINE_AND_SIDE`, still default OFF; STAGED)

**Cause and process lesson.** Sean's tile 1 (Litolff p11 `glyph/11/0/2/4/5`, detector class restWhole) is *"a part of a tie where it coincides with a staff line"*.
STAGED ADJUDICATE `family_precision._whole_rest_ink_not_a_block_refusal` met ink that both a whole-rest block and a tie could own
(stroke owner: `some_strokes_contested`), and turned the contest into a narrowing `claim_narrowed:arc`, which EXPORT writes as a blue GUESSED rest;
`adjudicate_duration` independently read it restWhole 4.0. Upstream, the page-wide arc pass filed that arc `box_without_run` (it traced no run across the
staff-line crossing), so no arc run claimed the ink; only the detector's tie box covered it. The arc's own piece (stroke 803) leaves the block's left end
1.4 sp away at the block's height: the evidence that it is a tie was on the page and no reader asked. Lesson: a contest between "rest" and "arc" was written as a guess
for the rest, when the arc's own pieces on either side of the line could have settled it. (Seen but not mine: the arc reader fails to trace a run across a staff-line crossing.)
Sean's rule, 2026-12-15, SCOPE general: *"If the rectangle is above a line, it's a half. If it's below a line, then it's a whole."* The side of the line decides; never which line, never the detector's class.
My edge measurement stands beside it as the number (block's bottom edge on a line = half; top edge on a line = whole). **For Sean, what the OLD reader asked instead:** `rhythm._rest_slot` /
`_rest_slot_verdict` asked how high the rectangle's centre stands on the staff against two fixed heights (4th line, middle line), staff-wide, not which side of its own line it is on.

**Step 0.** (a) Cause above, inside the rest reader and the arc claim: not a stop. (b) Four saved records (Tchaikovsky 12-15 fourth, Mozart 12-14 third, Litolff and Brahms 12-13 night), written rests
on claimed arc ink: page-arc runs through a written rest's box 0 on all four; contested `claim_narrowed:arc`: 1 (tile 1, Litolff). Detector arc box over the rest's block ink, written: Tchaikovsky 2, Mozart 129, Litolff 15,
Brahms 370. Looked at 12 on the page (mine): tile 1 is tie ink; the other 11 are real whole rests hanging from a line (an arc box overlapping the box is not tie ink).

**Built (flag OFF).** `rhythm.rest_is_arc_ink` / `family_precision._rest_is_arc_ink` in `adjudicate_rest_is_not_a_rest`, after the stem, slashed-stem and clipped refusals: the box is refused `rest_is_arc_ink` where
the block's own ink runs on into a detector arc box's ink: a piece of that arc ends within 2.0 sp of the block's end, level with the block within 0.75 sp, and leaves it by at least 0.4 sp (numbers OURS, not confirmed; margins filed). Nevers: never a
rest merely under or over an arc (no arc piece at its ends); never where an earlier refusal already holds; never from the bar's sum; never a notehead made a rest. A near miss (Litolff `15/0/10/13/11`, level 0.83 vs 0.75) is already refused by `rest_has_a_stem`.
Also fixed: the round-1 `Ruling` reason was a conditional expression, which `brakes` could not resolve (the one extra open finding).

**Controls (real pixels, `real_rows_r3.json`, 27 tests).** Tile 1 refused (piece 803 at 1.39 sp, level 0.0, leaves 1.2; margins 0.61 / 0.75 / 0.8). Tiles 2-7 (Mozart, tile 7 `glyph/7/0/2/5/6` is detector restWhole) all read half by the edge rule.
Real whole rests, one per publisher (Litolff, Brahms, Mozart, Tchaikovsky) stay rests; three real whole rests under a read slur stay rests; the control fails when tile 1's arc piece is removed, moved away or made flat.
`judged_claims`: tiles 1-7 registered (`answers/answers-2.531-r3.json`; tile 1 as `arc`, 2-7 as `rest:half`); the replay is wired for litolff/brahms only, so the Mozart tiles replay as cannot-tell.
**Two voices.** Nothing in this rule or beside it uses the bar's sum across both voices to choose a rest's kind (`size_measure_rest` takes a lone decided restWhole; `reconcile_duration` skips rests; `_rest_own_voice_split` sums only the other voice and acts only on whole rests). Mozart half rests in two-voice bars will therefore still make the bar read as not adding up in EXPORT; voice handling not rebuilt, as instructed.

**Measure, OFF against ON (saved records, re-adjudicate + re-export, one job at a time; Brahms NOT run, see below).**
Mozart (12-14 third): rests +38 (17 half, 18 whole, 3 quarter); rest values ~31 (27 whole->half, 4 quarter->half, all from a refused or held-out box); words +1 -1 (one "unread note"); notes not written 1556 -> 1519; blue 322 -> 322.
All of tiles 2-7 read half. The saved record has no `meter_cut_sign` observation (it predates 2.528) and the export writes a time signature in 3 places, so no bar is checked: bars that do not add up and red bars read 0 before and 0 after.
Round 1's 178 -> 143 could not be reproduced here and is not claimed. Litolff (12-13 night, whole movement): rests +32 -12 (the 12 lost: tile 1 and its blue; 11 unplaced bar rests now written from their glyph), slurs +2 (p3, a real slur whose ends are now bound), blue 1676 -> 1666, red bars 203 -> 203, notes not written 4168 -> 4137.
The 32 gained rests: 21 whole rests hanging from their line (`rest_hangs_from_own_line`), 11 whole bar rests; I looked at all 32 on the page (mine): all real whole rests, 0 wrong. Only tile 1 is newly refused by the new never. OFF control: 18341 of 18342 verdicts reproduce the stored record (1 differs, `glyph/14/0/9/2/2`, not a rest the flag touches).
`bar_truth compare` Litolff p2 and p3: right -> wrong 0, unwritten -> wrong 0 (p3 one slur unwritten -> right). `judged score-file` litolff: right -> wrong 0, no other change.
Brahms: NOT RUN (the whole record is 2.4 GB; the throttle held my jobs until 17:30 and nothing heavy starts after 18:00). Boundary count on the saved Brahms record (computed, not a re-export): 489 rests have an arc box over the block, 14 continue into arc ink, every one already refused by an earlier rule (stem, clipped, outside the staff, page claim), so I predict no Brahms change; that is a prediction, not a measure. Brahms bar truth p1 and `judged score-file --doc brahms` therefore not run.

**Check.** `python3 -m tools.omr.staged.check`: `origin/main` snapshot 247; lane tree after merge 248; the extra finding was `staged.brakes` (round 1's conditional reason); fixed; lane tree now 247. (The earlier 252 was before main's merge.)

**Landing test, line by line.** Tiles 2-7 read half: met. Tile 1 not written as a rest: met. No real rest refused by the new never on the cases looked at (the 11 arc-box rests of Step 0, the 32 gained Litolff rests, 12 control rests): met. Litolff changed rests right on the print by my look, 0 wrong: met; Brahms: not run. Judged right -> wrong 0: met on Litolff; Brahms not run. Bar truth right -> wrong 0 and unwritten -> wrong 0: met on Litolff p2, p3; Brahms p1 not run. Mozart bars that do not add up do not go up: NOT MEASURABLE on this record (no meter); check not above main: met (247).
**NOT RUN:** Brahms OFF/ON and everything scored on it; Mozart bar-sum comparison; Tchaikovsky/Mahler measure; page gathers; full fast tier (own, 2.531 round 1, margins, brakes and flag-doc test files only).

## Round 3, page proof (2026-12-15 night; replaces the whole-movement Brahms measure)

**Brahms whole movement: NOT RUN TO COMPLETION.** The saved-record OFF job grew to 45 GB after 5 hours and the manager stopped it; the page proof below stands as the Brahms measure.
**Arms.** OFF = the manager's clean main-tree read `read3/on` (`origin/main` 9138a50c2, no flags; Litolff pages 1-3, Brahms 0-1, 600 dpi). Main has since moved by ADJUDICATE-only landing 2.541, which does not touch these pages' files (manager: byte-identical on them; not re-checked by me).
ON = the same calls (gather through export, `lane_report.gather_one` then `arm`) on my merged tree (`912ffab6e`, merge of `origin/main`) with `OMR_REST_LINE_AND_SIDE=1` from gather to export, one gather at a time, `OMR_SURYA_KEEP_ALIVE=0`.
Read noise (`worker silent for | surya failed | crop abandoned`): 0 lines in both ON gather logs; both arms clean.

**Rests, per page, OFF -> ON (counted pages).** Litolff p2: no change (rests 221, notes 552). Litolff p3: rests 147 -> 148 (+1 whole rest, `glyph/3/1/1/2/9`), 2 slur ends gained (`glyph/3/1/1/2/3` start, `3/1/1/4/2` stop), notes 390 -> 390.
Brahms p1: NOTHING CHANGED; the exported MusicXML is byte-identical (rests 230, notes 616).
Looked at on the print (mine): the Litolff p3 rest is a real whole rest hanging from its line, and the slur is a real slur over notes (both seen in the whole-movement sheet too); 0 wrong. No real rest refused by the new never on either plate; tile 1 (p11) is outside these pages.
Red bars, unread, blue, notes not written: Litolff 17 -> 17 red bars (bars red 14, unread 4, partial 6, all unchanged), blue 186 -> 186, notes not written 419 -> 418. Brahms 12 -> 12 red bars (unread 0, partial 4), blue 111 -> 111, notes not written 608 -> 608.
**Scoring.** `bar_truth compare`: Litolff p2 right -> wrong 0, unwritten -> wrong 0; Litolff p3 right -> wrong 0, unwritten -> wrong 0 (rest unwritten -> right 1, slur unwritten -> right 1); Brahms p1 right -> wrong 0, unwritten -> wrong 0, no change.
`judged score-file` (each arm's symbols): Litolff and Brahms both RIGHT -> WRONG 0, no other change.
**Check.** `python3 -m tools.omr.staged.check` on the merged tree: 246, equal to main's 246.

**Landing test, line by line (round 3 as a whole).**
1. Tiles 2-7 read half: MET (real-pixel controls, 27 tests; and in the Mozart whole movement).
2. Tile 1 not written as a rest: MET (Litolff p11 slice and whole movement; the page proof does not cover p11).
3. No real rest refused by the new never on the cases looked at: MET (Step 0's 11, Litolff's 32 gained, the control rests, the page-proof pages).
4. Every changed rest on Litolff and Brahms right by my look: MET on Litolff (32 whole movement + p3 page proof, 0 wrong); Brahms has no changed rest on p1 (whole-movement Brahms NOT RUN).
5. Judged right -> wrong 0: MET on Litolff (whole movement and pages) and on Brahms (page).
6. Bar truth right -> wrong 0 and unwritten -> wrong 0: MET on Litolff p2, p3 and Brahms p1.
7. Mozart bars that do not add up do not go up: NOT RUN (saved record predates 2.528, no meter, so no bar is checked; round 1's 178 -> 143 not reproduced).
8. Check not above main: MET (246 = 246).
**NOT RUN:** Brahms whole movement and its rest counts; the Mozart bar-sum comparison; Brahms pages beyond 0-1; Litolff p11 on a fresh gather; full fast tier.

## Round 3, Mozart line (2026-12-15 night; landing line 7)

**Where the flag is read.** `OMR_REST_LINE_AND_SIDE` is read at ADJUDICATE only (`rhythm.py` `_rest_line_and_side_enabled`, `rhythm.REST_LINE_AND_SIDE_ENV`, and the callers in `rhythm._rest_ruling` and `family_precision._rest_is_arc_ink`; no line in `gather.py`). So: ONE gather with the flag unset, then re-adjudicate and export that one gather OFF and ON (`lane_report.run_arm`, mode adjudicate).
**Read.** Mozart 40 (Baerenreiter, `editions/mozart/symphony-40-in-g-minor-k550/mozart--symphony-40-in-g-minor-k550--barenreiter-neue-mozart-1957--imslp273434.pdf`), counted pages 6 and 7 (his tiles 2 and 7 stand on them), 600 dpi, merged tree `fafaf0d16`, `OMR_SURYA_KEEP_ALIVE=0`.
Page 0 rode along as the meter/header context page, loaded and never counted (the 2.313 opening-page rule), so the gather was pages 0, 6, 7. The file now carries a meter (9 `<time>` elements, 342 measures), so bars are checked. Read-noise grep on the gather log: 0. The OFF arm reproduces the gather's own verdicts (1343 of 1343).
**Result, counted pages 6 and 7, OFF -> ON.**
- Bars that do not add up (red bars): 22 -> 17; five "does not add up: should hold 4, counted 6 (quarters)" bars lost, none gained. By first loss: bar_sum_long_with_guessed_value 5 -> 4, value_narrowed 5 -> 3, rest_box_refused:rest_clipped_by_crop 2 -> 0, bar_sum_short_all_read 6 -> 6. Unread 0 -> 0, partial 5 -> 5.
- Blue 50 -> 47; notes not written 190 -> 185; notes 422/432 -> 422/432; rests p6 64 -> 67, p7 124 -> 125.
- Rests by kind: 4 gained, 5 whole -> half (`rest_slot_contradicts_class` / `rest_stands_where_no_rest_hangs` / `rest_class` -> `rest_sits_on_its_line`, 2.0 beats): p6 `glyph/6/0/1/0/20` (his tile 2), `6/0/1/2/12`, `6/0/2/1/5`; p7 `7/1/1/4/3`, `7/0/2/5/6` (his tile 7). No rest lost.
- The 4 gained are whole rests (`rest_hangs_from_own_line`, 4.0 beats, unchanged between arms): p6 `6/0/1/0/14`, `6/0/1/2/11`, `6/0/2/1/4`; p7 `7/1/1/4/4`; each is the second voice's rest beside one of the half rests above, written now that the bar adds up. By my look at the print (mine): the five half rests stand ON a line, the four whole rests hang below one: 9 of 9 right, 0 wrong.
**Landing line 7 (Mozart bars that do not add up do not go up): MET** on these two pages (22 -> 17, none new). Not measured: the rest of the movement (whole-movement Mozart was not run; the saved record predates 2.528).
**NOT RUN:** whole-movement Mozart; `bar_truth` / `judged score-file` (no Mozart truth set); Brahms whole movement.
