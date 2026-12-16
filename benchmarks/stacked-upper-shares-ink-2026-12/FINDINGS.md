# 2.516 -- two stacked heads share the ink between them (STAGED GATHER, `gather_notehead_positions`)

Branch `lane-2.516` (pushed). Flag `OMR_STACKED_UPPER_SHARES_INK`, default OFF. Not landed, no default flipped, Sean not contacted.

## Cause and process lesson

CAUSE (STAGED GATHER; measured on the current-main 2-page read of Litolff p2 + p3, then Sean's truth bars): the detector draws the box of the UPPER of two hollow half-note heads stacked a third apart on one stem and printed touching *short and high*; the lower head's box takes the ink the two share. Box centre error against truth, by head type, hollow only: half notes -0.40 step (sd 0.22, n 48); quarters +0.02; eighths -0.03. So the answer to Sean's question is yes: one box claims the shared ink and the other head's centre ends up high. A head the box puts 0.4 high is a step high only when its truth row is within 0.1 of a boundary, which is why 9 of 84 stacks are wrong and 75 are right.

PROCESS LESSON: (1) the 2.502 replay's "boxes touch, not reached" cases are not a failure of the ink rule. In those the box as a whole is 0.5 to 0.9 step above the head, both edges high, and its bottom meets the lower box top, so carrying it down moves nothing. They need a different reader. (2) A 2.502 estimator that "passed" Bassoons 69 did so only because a bare staff line crosses the gap; the white-paper test must remove bare line pixels first. (3) Another reader is high too: the hole reader (2.252) reads the hole 0.1 to 0.8 step high on these same stacks (see step 0.4), so where the hole is read it is not a second witness for the cut box's error, it shares the cause.

## Step 0 (replay, no code under `tools/`)

1. Reproduction: REPRODUCES. On the current-main OFF read (commit 8c283b2dd, 0 "worker silent for"): 9 of Sean's step-high stacks matched (his 8 plus Clarinets p3 50). The rule "upper head's centre = middle of upper box top to lower box top", box only, fixes 6 of 9 (5 of his 8, equal to 2.502's 5 of 8) and breaks 0 of 75 right stacks. With the ink test and bare lines removed: fixes 5 of 9, breaks 0.
2. The three "boxes touch, not reached" (Clarinets p2 45, 48; Bassoons p3 49) are explained above. They stay as they are. Bassoons 69 (read measure 53, glyph/3/1/2/4/2, a fifth Bb2/F3): the rule REFUSES it (`white_between`; 0.20 of a head's width is the longest ink run in the worst gap row, against 0.33 needed). The old walk accepted it only because of the staff line.
3. Whole-movement size (12-13 night records, hollow lower head, no hole placing the upper, step changes inside the staff): Litolff 7 movers (p2 1, p3 3, p4 1, p5 1, p13 1); Brahms 7 (p3 1, p7 2, p8 1, p11 1, p14 2). 14 together, so the 10 stop does not fire; but it is small. The night predates 2.469, which adds stacks, so this understates current main (p3 gave 3 on the night, 5 firing on the p2+p3 read). Before I added the "the lower head is hollow" refusal the count was 17 and 96; the black pairs were not stacks to move (quarter/eighth centres are +0.02 off), so I do not count them. I rendered the 14 movers on the print (a look of mine, not Sean's, not a seeded 12 outside his pages as asked: there are only 14): the Litolff tiles show the pattern (box high over the head, a moved step that sits on it), but the Brahms tiles are thin strips of staff with no clear head and I could not judge them; I give no figure for them. This look is mine, not Sean's.
4. Hole reader second witness: NOT SUPPORTED, no second function built. The hole is found (exactly one) on 5 of 9 step-high stacks; its position reads high in 4 of 5 (errors -0.1, -0.7, -0.78, -0.56, -0.6 step); the whole-head window finds the same holes. An ink centre measured in a whole-head window is "too tall" and, of hole-readable stacks, accepts 25 against 30 for the cut box: net worse.

## What was built

- `tools/omr/staged/stacked_upper.py`: the rule's ink test (flag, constants, `whole_head_middle`). The upper head's place is the middle of the whole head, the box's top down to the lower head's top. Refused: not a column of heads (x overlap under 0.6), the head below is not hollow (the white in its middle under 0.1), the boxes touch, either box not head sized, a row between them without a head-wide run of ink (bare staff lines removed with `head_oval._line_rows`/`_kept_rows`: paper with a line across it is paper).
- `gather.py`: `gather_notehead_positions` (flag read, `box_pos`, one call) and `_stacked_upper_position` beside it. The head below is the one in the same column whose centre lies under the upper box's bottom edge (a twin box over the same head is not it; found when Oboes p3 53 did not fire). Only the upper's own row is touched; a row placed by 2.73's cut or by the hole reader or 2.248's ink is left alone; a far result (outside -1..9) is left alone. Plain where the single hole read stands on the same step; BLUE with candidates [whole-head step, box step] otherwise; where a hole is read on another step nothing moves and the row says `stacked_upper_kept`.
- OUTSIDE THE STATED FENCE (needed for blue, modelled on the far-unread guess): `consequences.restate_pitch` (one branch, `_stacked_upper_verdict`) and `export.py` (`stacked_upper_guess_of`, added to the guess readers tuple). Both do nothing with the flag OFF (no row carries `stacked_upper_candidates`).
- Tests `tools/omr/tests/test_stacked_upper_2_516.py` (13 passing), real pixels of named cases in `tools/omr/tests/fixtures/stacked_upper_2_516/` (crop of the page raster, both boxes, the gather's own box step): Bassoons p3 50, Oboes p3 53 and 55 (+ Bassoons p4 68) must come right, each with a box step that is NOT the truth (so each fails with the rule off); Bassoons p5/p4 right stacks (Litolff p2 P5 44, p3 P4 70) must not move; Clarinets p3 48 must not be made worse; Bassoons 69 refused; a second apart, a single head and a black lower head not touched.

## Landing test, Sean's Litolff p2 + p3 (OFF `off23` vs ON `on23b`, same commit otherwise, 0 "worker silent for")

Heads moved by the rule on the p2 + p3 read: 5 rows fire.
- Oboes p3 53 (glyph/3/0/1/4/13): box -1.68 (far by box, -2) -> -1.24 (step -1, the first space above), BLUE [-1, -2]. Pitch Ab5 -> Gb5. Sean's truth Gb5: wrong -> right (blue).
- Oboes p3 55 (glyph/3/0/1/6/4): -1.50 -> -1.29, BLUE. Ab5 -> Gb5; truth Gb5: wrong -> right (blue).
- Clarinets p3 50 (glyph/3/0/2/1/3): 5.10 -> 5.51 step 6, BLUE [6, 5]. A4 -> G4; truth G4: wrong -> right (blue; it was plain A4).
- Bassoons p3 53 (glyph/3/0/3/4/4): -0.68 -> -0.05 step 0, BLUE [0, -1]. B#3 -> Ab3; truth A3: still WRONG (the letter is now right; the flat is not Sean's: key signature/accidental, not this lane). wrong -> wrong.
- Bassoons p3 50 (glyph/3/0/3/1/11): NOT moved. The hole reader read a hole (refused by its ink witness) on step 3; the whole-head middle says step 4 (truth 4); the lane leaves a hole-read head alone and records `stacked_upper_kept`. Truth would be right here; the hole is the reader that is high.

By the one shared command (`bar_truth compare`, litolff, p2 + p3):
- at least 5 stacked upper heads wrong -> right: **NOT MET.** 3 stacked upper heads wrong -> right (Oboes 53, Oboes 55, Clarinets 50), plus Bassoons p3 53's letter right. The comparator lists pitch wrong -> right 4: the three above and Oboes bar 54 (a downstream accidental carry from the now-right Oboes 53, plain, hidden). Mine: four of Sean's eight step-high stacks gain the right step (Oboes 53, 55, Clarinets p3 50, Bassoons p3 53); Bassoons 50 and 52 stay (hole; gap too long), Clarinets p2 45 and 48 and Bassoons p3 49 do not reach (boxes touch / short).
- right -> wrong on his bars: **0** (pitch 0, value 0, rest 0, extra 0, tie 0, slur 0, marks 0; BAR TRUTH CHECK right->wrong 0, unwritten->wrong 0).
- nothing unwritten -> wrong plain: **0**.
- judged right -> wrong (`judged score --doc litolff`): **0** (OFF and ON TOTAL rows identical: 77 / 4 / 1 / 1 / 240 / 157).
- red bars not above OFF: **met** (48 red marks in both; unread 40 vs 40; unread@marked 19 vs 19). Blue 131 -> 133.
- Brahms p1 OFF vs ON (`boff1`, `bon1`, 0 "worker silent for"): no row fired; pitch right->wrong 0, wrong->right 0; BAR TRUTH CHECK 0 and 0.
- Rule tests: 13 passed. Fast tier (`pytest -m "not slow" tools/omr/tests -n 2`, no read running, 25 min): first run 13254 passed, 16 failed -- all 16 were bookkeeping from adding a module and a flag (reach registry, flag doc rows, generated ink-rules and data-flow pages, the every-guess test's reader list); fixed in commit 483fba758 and the 12 affected test files re-run: 215 passed, plus test_every_guess_shown 8 passed, flow_map --check current. The whole fast tier was not re-run end to end after the fix.

## The sheet

`/private/tmp/claude-501/s/939606582134/scratchpad/q516/sheet516.png`: 8 of Sean's stacks (p2 Clarinets 45, 48; p3 Oboes 53, 55; Bassoons 49, 50, 52, 53). Red = the detector box (cut) of the upper head; blue = the whole-head window (box top to the lower head's top) and its middle line; green ticks at each side = the row Sean's bars give, on that staff's own local lines. This is the lane's sheet, not a tile for Sean.

## Verdict for the manager

The rule is right and safe on Sean's bars (right -> wrong 0, judged 0, nothing unwritten wrong) but reaches 3 of the required 5 stacks, because the other half of the step-high stacks is held out by things this lane's fence does not own: the hole reader reads high on the same stacks and vetoes (Bassoons 50); touching boxes (Clarinets 45, 48, Bassoons 49) are boxes that are high as a whole. One lever inside the fence would reach one more (Bassoons 50: let the whole-head middle decide against a refused hole, blue with [4, 3]); I did not build it because the brief says plain where the hole agrees and blue only where none is read. Another is in 2.252's second witness (it uses a clipped box as its witness), where step 0.4 found no help from a whole-head window. The whole-movement size is 14 (7 + 7) on the night records, small; the full benefit of the lane is about one head per 2 pages of Litolff.

## Not run

No tiles to Sean; no whole-movement read; no re-gather of Litolff beyond p2 + p3; Brahms only p1; no hole-reader window function (step 0.4 did not support it); not landed; no LEGACY change.

---

# Round 2 -- the pair read as one printed shape (Sean: "a combination issue between the lower box taking the ink from the upper box and it offsetting where it is")

Branch `lane-2.516`, tip recorded at the end. Same flag `OMR_STACKED_UPPER_SHARES_INK`, OFF. Round 1's rule is contained in the new reading (its whole-head middle is one of the two measures). Not landed, no default flipped, Sean not contacted.

## Cause and lesson

CAUSE (STAGED GATHER, measured on Sean's p2 + p3 stacks): the manager's reading is right that the two faults are one, with one correction to the picture. The detector boxes of a hollow pair are both smaller than the printed heads (a head's ink is about 1.5 staff spaces tall; the lower box ends about a step above the ink bottom), and the UPPER box is cut short at the top by the lower head's box. So the box centre sits high on every hollow stack (hollow only: black pairs are boxed true). Where the box centre rounds just across a step, the head is written a step high. All nine of Sean's wrong stacks are wrong in ONE direction: the truth is one step LOWER on the page than the box says. In none of 39 right-today stacks does the ink say "lower".

LESSON: (1) the pair's total ink height does not separate a third from a fourth (clean thirds 5.0-5.5 half-steps, fourths 5.8-6.3, but ties, slurs and the stem foot push thirds up to 7.0): reading the pair's size to get an interval fails, reading where the pair's TOP is does not. (2) A ledger or staff line a head touches takes the head's rim with it when bare lines are removed; the first version of the ink top put three right heads at the first space above the staff one step wrong until the pair's ink was taken as every piece the two heads sit in. (3) A constant tuned on two pages (the head's half height) must sit on a plateau: here 1.3-1.68 half-spaces give the same table, and 1.8 breaks one right stack; I use 1.5, the middle.

## Step 0 table (replay on the saved 2-page read; ink = connected ink under the union of the two boxes, bare staff and ledger lines removed, stem columns removed, grown to its own edges; steps measured against the head's box, staff lines local)

Population n = 48 stacks on Sean's p2 + p3 where both heads are boxed and the lower is hollow (his 20 joined + the touching-box ones + the "gap too long" one): 9 written wrong today (his 8 plus Clarinets p3 50), 39 written right.

| candidate (upper head's step) | wrong today (9): right / wrong / refused | right today (39): right / wrong / refused |
|---|---|---|
| (a) today: box centre / hole reader | 0 / 9 / 0 | 39 / 0 / 0 |
| (b) round 1: upper box carried down over joined ink | 5 / 1 / 3 | 14 / 0 / 25 |
| (c) from the pair's ends, ink top + head half height (both directions) | 5 / 4 / 0 | 34 / 5 / 0 |
| (d) lower head's place minus the interval the ink height says | 7 / 2 / 0 | 25 / 14 / 0 |
| (e) from the waist (narrowest row splits the pair) | 3 / 6 / 0 | 11 / 28 / 0 |
| (f1) the upper hole inside the pair's own ink (two holes found on 13 of 48) | 1 / 2 / 6 | 10 / 3 / 26 |
| CHOSEN: (c) ink top and (b) middle, downward by one step only | 6 / 3 / 0 (3 left, 0 refused as wrong) | 39 / 0 / 0 |

The chosen row is the replay with the final code (`read_pair` + `downward_step`, hole-placed or cut rows left alone): 6 of the 9 fixed (Oboes p3 53, 55; Clarinets p2 45; Clarinets p3 50; Bassoons p3 50; Bassoons p3 53), 0 of the 39 moved wrong; 3 plain, 3 blue; the 3 not reached: Clarinets p2 48 and Bassoons p3 49 (the ink says no step lower: ink top step 5 and 2 against truth 6 and 4) and Bassoons p3 52 (the heads are not one piece of ink, refused). Bassoons p3 69 (the fifth) is refused 'not_joined'.

How well height separates a third from a fourth (d): thirds n=44 median 5.5 half-steps, 25th-75th 5.2-6.1; fourths n=4, 5.8-6.3: the ranges overlap; with the heads' own height removed, (d) gets 25 of 39 right stacks and 7 of 9 wrong; it cannot be used alone.

What touches the pair's ink, per candidate (2.502: "box tops are also high under a line or slur"):
- A slur or tie touching the pair raises the ink top. (c) and the middle only ever move the head DOWN, so a raised top moves nothing: the safe direction. A slur on the lower head (bottom) matters only to (d) and (e), which is why they fail.
- A ledger line a head touches: bare line removed took the head's rim with it (three right heads at -1 went wrong) until the pair's ink is every piece the two heads' centres sit in and the top walks up through line rows the head is joined to.
- An accidental or dot touching: the pair's window is the boxes' x range plus 0.4 space, so a dot or accidental at the edge raises the ink and is harmless (down-only).
- The stem is left out by its run (a column of ink longer than 3.2 spaces), so a stem foot at the lower head's bottom does not reach the top reading.
- (b) refuses where the boxes touch or a row between is only a stem or paper; (c) does not need a gap, which is why Clarinets p2 45 now comes right.

INDEPENDENCE, honestly: (b) and (c) measure the same ink; the hole is read from the same box. They are not independent witnesses. So "both say it" means one witness measured twice, and I write it plain only where both measures put the head on that step; where one does and the other does not it is blue with both steps.

## The reading chosen, as a musician says it, and its never

"Two heads stacked on one stem, printed touching, are one shape. The upper head's box is cut short and sits high; the shape's ink says where the head is, and it can only say LOWER, by one step."
NEVER: never across white paper (a pair that is not one piece of ink is refused: a fifth, Bassoons p3 69); never higher than the box; never more than one step; never as low as the head below; never for a black head below; never for a head not stacked above a boxed head in its column; never over a row 2.73, the hole reader or 2.248 placed; never outside the staff (a far head is placed by its ledger lines only); the lower head is never moved.
Plain where the ink top and the whole head's middle both put the head one step lower (or the one refused hole stands there); BLUE with both steps carried where one does and the other does not.
The round-1 lever (hole read on another step: write blue) is now what the rule does: Bassoons p3 50 comes right, blue [4, 3].

## Build

`tools/omr/staged/stacked_upper.py`: `pair_ink_top`, `read_pair`, `downward_step` (round 1's `whole_head_middle` kept, it is one measure); `HEAD_HALF_HEIGHT` 1.5. `gather._stacked_upper_position` (one new argument, `top_y`, for the lower head's step). Row written is the new step exactly (a carried residual of -0.5 rounded back, found when Oboes p3 55 read F5 on the first read). Blue path unchanged. Controls from real pixels (`fixtures/stacked_upper_2_516/`, 17 cases): must come right Bassoons 50 (blue), Oboes 53 and 55 (plain), Clarinets p3 50 (blue), Bassoons p3 53 (plain), Clarinets p2 45 (blue); must not move three right stacks; Clarinets p2 48 and Bassoons p3 49 left, not made worse; Bassoons 69, Bassoons 52, a second apart refused; a single head, a black lower head. 18 tests pass; the come-right cases each have a box step that is not the truth.

## Measure, Litolff p2 + p3, OFF `r2off` vs ON `r2on_b` (current merged main, 0 "worker silent for" in both)

- Stacked upper heads wrong -> right, at least 6: **NOT MET as the comparator counts it: 5 stacked heads** (Clarinets p2 45 A4; Oboes p3 53 Gb5, 55 Gb5; Clarinets p3 50 G4; Bassoons p3 50 D3), plus Oboes bar 54 Gb5 (a downstream accidental carry, hidden). By STEP, 6 of Sean's 9 are right: Bassoons p3 53 now reads the right step (A, was B) but is written Ab3 against his A3: the flat is not this lane's (key/accidental), so it stays wrong -> wrong. Pitch rows wrong -> right on the shared command: 6 (HIDDEN 1, in a marked bar 3, blue 2).
- Tie: wrong -> right 2, unwritten -> right 5 (the pairs the moved heads now complete). Value, rest, extra, slur, marks: 0 and 0.
- right -> wrong on every kind: **0**. unwritten -> wrong: **0** (BAR TRUTH CHECK litolff: right->wrong 0, unwritten->wrong 0). The first ON read (before the row-rounding fix) had one tie unwritten -> wrong (Oboes 54, from Oboes 55 reading F5); fixed, re-read.
- judged right -> wrong (`judged score --doc litolff`): **0** (OFF and ON TOTAL rows identical: 77 4 1 1 240 157).
- Red bars: 48 -> 45 red marks, not above OFF. Blue 131 -> 131.
- Brahms p1 OFF (`r2boff2`, re-run alone: the first OFF arm had one "worker silent for") vs ON (`r2bon`): 3 rows fired; pitch/tie right -> wrong 0, wrong -> right 0, unwritten -> wrong 0. BAR TRUTH CHECK brahms 0 and 0.

Every moved stacked upper head on Sean's bars: Clarinets p2 45 (4 -> 5, plain: only the ink top says it, but the one refused hole (4.91) stands on step 5, so two witnesses agree; the middle does not exist where the boxes touch); Oboes p3 53 and 55 (-2 -> -1, plain, both measures); Clarinets p3 50 (5 -> 6, blue [6, 5]); Bassoons p3 50 (3 -> 4, blue [4, 3]; before, a hole on step 3 vetoed it); Bassoons p3 53 (-1 -> 0, plain; the letter is right, the flat is not). One more moved head off his bars: glyph/3/1/7/17/3 (Litolff p3, staff 7, 0 from -1, blue [0, -1]), not in an answered bar. Not moved: Clarinets p2 48, Bassoons p3 49 (ink says no), Bassoons p3 52 (not one piece of ink).

## Whole-movement size with the new population (night records, replay, no truth)

Litolff 12 movers (10 blue, 2 plain; by page p2 1, p3 3, p5 1, p6 1, p8 1, p9 1, p10 2, p11 1, p14 1); Brahms 2 (p1 2). 14 together, the same order as round 1's 14; the blue it adds is 12 of 14. Of the 7 Litolff movers whose upper head also has a one-hole read refused, 6 have the hole on another step (as the manager's count found: the hole is the high reader here).

## Sheet

`/Users/seanjohnson/Desktop/ReEngrave-manager-briefs/2026-12-14/2516-sheets/round2_for_sean.png`: 8 stacks, a tight crop of the pair with one staff's lines at 3x, only a short red tick (today's row, left edge) and a short blue tick (the new reading's row, right edge), numbered above the crops, the list under it (1 p2 Clarinets 45; 2 p2 Clarinets 48; 3 p3 Bassoons 49; 4 p3 Bassoons 50; 5 p3 Oboes 53; 6 p3 Oboes 55; 7 p3 Clarinets 50; 8 p3 Bassoons 53). Nos. 2 and 3 show no change (the ticks sit on the same row). The ticks are on each staff's local lines.

## Not run

No tiles to Sean; no whole-movement read; no hole-reader window function; Litolff only p2 + p3, Brahms p1; no re-run of the other eight plates; Bassoons p3 52 (a fourth, the heads not one piece of ink) and Clarinets p2 48 / Bassoons p3 49 are not reached by this reading.

## Fast tier and outside-the-fence files

`python3 -m pytest -m "not slow" tools/omr/tests -q -n 2` on the final tree: 13280 passed, 15 skipped, 6 xfailed, 0 failed (23m37s), run once, end to end.
Files touched outside the stated fence (all inert with the flag OFF): `consequences.py` (`_stacked_upper_verdict`), `export.py` (`stacked_upper_guess_of`), `reach.py`, `docs/flags-2026-09.md`, regenerated `docs/ink-rules.md` and `docs/data-flow.md`, `test_every_guess_shown_2_410.py` (all round 1).
Round-2 module docstring in `stacked_upper.py` still describes round 1 in its opening lines (not rewritten).

---

# Round 3 -- the chords the rule did not reach, traced one by one

Branch `lane-2.516` (round 2 filed f6bb2aa81, origin/main merged: 61842a983, then the round-3 commits; tip in the final message). Same flag, OFF. STAGED GATHER.

## Cause and lesson

CAUSE: of the five chords, ONE was my own round-2 bug and one was a rule that was too strict; the rest are not the ink's to read.
- Clarinets p2 48 ("the ink does not say a step lower"): the ink said it. The ink top I measured was the STAFF LINE the head rests against, not the head: the head is on line 6 and its top touches line 4 above it from below; my round-2 "a head that touches a line starts at the line's top edge" took line 4's top (6 px up, 0.8 step) as the head's top, so ink top, middle and box all agreed on a head that was printed a step lower. Fixed: where the pair's top meets a line, the head's top is the line's top ONLY if the head's own ink shows over it (a rim, narrower than a line's edge, wider than the stem's flare); else the line's lower edge.
- Bassoons p3 52 ("not one piece of ink"): real paper between a head on line 0 and one on line 3 (a fourth); the pair has no middle, but the UPPER head's own ink is a head and has a top. Refusing the pair refused the head. Now read alone (one measure: always blue).
- Bassoons p3 69: a fifth Bb2/F3, both heads on lines, separate heads, the boxes are RIGHT (today's reading is Sean's). The refusal was right and stays, now because the head's own ink says "box is right", not because of a gap test. It is not a wrong stack.
- Bassoons p3 49: not reached (below).
PROCESS LESSON: a "not reached" list from a rule is a list of its own bugs until each has been looked at on the print; two of three were mine. A measure of a head's top must be told whether the line it meets is part of the head.

## The chords, one by one (on the print; the source page is itself a 1-bit CCITT scan, so "grey" and "binary" are the same pixels; I used the pipeline's raster, the one the boxes are measured on). Steps count down from the top line = 0; lines are even steps.

- Clarinets p2 48 (treble): upper head ON line 6 (the staff line runs through its hole: the hole is cut in two, a slanted piece above the line and a slim one below), lower head ON line 8 (its hole cut by line 8 the same way): a third, both on lines, both heads on the right of the stem. Truth 6/8 is right. Box 5.36 (box 2448-2468 against a head whose ink is 2449-2480: cut short at the bottom by the lower box); ink top of the head 2449 -> 5.8 -> 6; the old measure said 5 because it stood on line 4 (2442).
- Bassoons p3 49: upper head ON line 4 (hole cut by the line: slanted piece above, slim piece below), lower ON line 6: a third. Truth 4/6 is right. Box 3.1. The top of the pair's ink is not the head: a TIE arrives from the left and ends on the head's top (ink top 872, the head's top is about 880), so the ink top says 2 and the box says 3. Hole reader: sees the piece above the line (3.2) and the slim piece below as a second hole of the other head: reads 3. Nothing measured is independent of the box here.
- Bassoons p3 52: upper head ON line 0 (hole in two pieces about the line), lower head on line 3... see below (lower at 3): a fourth; paper between (a stem and a staff line's stub only). Truth 0/3 right. Box -0.52 (box 14 px high for a head 22 px high: it ends at the staff line).
- Bassoons p3 69: fifth Bb2/F3 (truth), both on lines (2 and 6), the staff line 4 passes between with white slivers either side: two separate heads. Box 2.16 on the true frame = 2. Right today.
TRUTH: Sean's truth is right on 48, 49, 52 and 69 as far as I can read the print (heads on lines, hole cut by the line); I have cut the sheet anyway.

## Witness table (all 48 hollow-lower stacks: 9 wrong today, 39 right today; ours, replay on the saved read)

| witness | wrong (9) | right (39) | verdict |
|---|---|---|---|
| (a1) LINE OR SPACE as raw-hole pieces: 2+ enclosed holes in the upper box = a line through it | truth-line (6 wrong): 0 with two pieces, 4 with one, 2 with none | truth-line (22 right): 5 with two, 3 with one, 14 with none | does not separate: the hole piece below the line is in the LOWER box, and a slanted hole at the head's centre column is solid |
| (a2) LINE OR SPACE as a line bar sandwiched between white above and below at the head's centre | 0 of 9 (3 truth-space, 6 truth-line, all "none") | 4 of 22 truth-line show it; 8 of 17 truth-space show it | no power; fails on its own cases |
| (a3) hole centre with a line-split hole joined (4 pieces paired) | 1 right, 2 wrong, 6 no reading | 26 right, 0 wrong, 12 no reading | covers 3 of 9 and gets 2 of those wrong (Bassoons 49 reads 4.56, 53 reads 0.87); not usable |
| (b) SIDE OF THE STEM (a second is printed on opposite sides, a third or wider on one) | covers 0 of 9: every wrong stack prints on ONE side and today reads a third or a fourth (7 thirds, 2 fourths): consistent with today and with truth | covers 0 of 39: all on one side, all thirds or fourths | confirms; moves nothing; it holds the rule's "never as low as the head below" (never turns a third into a second) |
So (a) and (b) as measured do not reach a chord the ink cannot, and cannot lift a blue to plain. (a) is not independent anyway: the hole is read inside the same box.

## Bassoons p3 52 and 69, the white between
52: real paper: a head on line 0 whose lower rim ends 1.3 half-steps below the line, and a head on line 3 beginning 0.4 space lower; only the stem and a stub of staff line 2 (the lower head's top) are between. Putting line 2 back changes nothing: it lies inside the LOWER head's top. 69: the staff line (4) lies between two heads that do not touch; put back, the shape is two heads and a line: still two. Both are separate heads; for 52 the upper head's own ink is read, for 69 it says the box is right.

## Bassoons p3 53's flat (not fixed)
The step is now right (A3). The Ab comes from the KEY (three flats, A is flatted); Sean's truth has a NATURAL printed on the A of bar 52 ("An3") and the A of bars 53-55 is the tied continuation, which keeps the natural across the barline with no sign printed. Whose: the accidental carry across a tie (EVALUATE) and the accidental reader on bar 52 (ADJUDICATE `accidental_owner`), not this lane: with the step right the file writes A#3 in bars 52-55 (the natural read as a sharp, or the carry taking a sharp); before, it wrote B#3 / Ab3 on the wrong letter. Ours; the glyph was not looked at.

## What was built, and its never
`pair_ink_top` / `_top_of` in `stacked_upper.py`: the head's top is the line's top only where the head's own ink stands out over it (a rim wider than 0.4 space and no wider than a head), else the line's lower edge (ours, one 0.4 and one 1.2). `read_pair`: two heads that are not one piece of ink are read from the UPPER head's own ink alone (`own_only`: one measure, never plain, no middle). `gather._stacked_upper_position`: a refused hole read on ANOTHER step now makes the head blue even where both ink measures agree (Bassoons 50 and Clarinets p3 50 were plain only because both ink measures now agree). Docstring rewritten for rounds 2 and 3.
Replay (the same 48): 8 of 9 right (Oboes p3 53, 55; Clarinets p2 45, 48; Clarinets p3 50; Bassoons p3 50, 52, 53), 0 of 39 broken, plateau of the half-height constant widened to 1.3-1.68 (round 2: 1.3-1.68 with 3 broken at 1.68, now none) -- unreached: Bassoons p3 49.
NEVER (all of round 2 stays): never higher than the box; never more than one step; never as low as the head below; never for a black head below; never over a row the line cut, the hole reader or the ink extent placed; never outside the staff; the lower head is never moved; across paper only the head's own ink is read, never the pair's middle.
Controls from the real saved pixels (18 tests): Clarinets p2 48 and Bassoons p3 52 must come right (the box step is not the truth); Bassoons p3 69 (fifth, truth fixed in the fixture: top line 104, truth 2/6) must not move; Bassoons p3 49 must not be made worse; every round-2 control kept.

## Measure (Litolff p2+p3 OFF `r3off` vs ON `r3on`: both read on THIS tree; 0 "worker silent for"; Brahms p1 `r3boff`/`r3bon`)
- Sean's step-high stacked uppers wrong -> right in the written file: **6**: Clarinets p2 45 (A4, plain), Clarinets p2 48 (G4, blue [6,5]), Oboes p3 53 and 55 (Gb5, plain), Clarinets p3 50 (G4, plain), Bassoons p3 50 (D3, blue [4,3]). Not right in the file though the step is: Bassoons p3 52 and 53 (A natural written A#3, the accidental's, above). Not reached: Bassoons p3 49. Landing test (>= 6): MET. Counting the shared command: pitch wrong -> right 8: those six + Oboes bar 54 Gb5 (tied carry) + Clarinets p3 bar 54 F5 (a head off Sean's stack list that came right, blue).
- right -> wrong, every kind: **0**.
- unwritten -> wrong: **1, blue, not plain**: a tie on Clarinets p2 48 (truth tied; ours writes "not tied", a blue guess). Cause: the tie reader pairs by pitch and the next bar's pitch; the head it ties to is not made right here. The landing test says "plain": it is blue; the comparator's own line fails it ("must be 0 to land"), so the manager should read it.
- judged right -> wrong: **0** (TOTAL rows identical: 77 4 1 1 240 157).
- Red marks 48 -> 44; blue 130 -> 131.
- Brahms p1: 0 right->wrong, 0 unwritten->wrong, nothing changed (BAR TRUTH CHECK brahms: 0 and 0).
- Whole-movement size (night records, replay, no truth): Litolff 23 movers (20 blue, 3 plain; round 2: 12): the top fix adds 4, the own-ink reading 7; Brahms 16 (round 2: 2): the top fix adds 8, own-ink 6. THE BRAHMS MOVERS ARE UNMEASURED: only p1 has truth. The own-ink reading rests on 4 stacks (3 not-joined hollow pairs on Sean's pages and the fifth).
- Fast tier, once, end to end: see the last line of this section.

## Sheet
`/Users/seanjohnson/Desktop/ReEngrave-manager-briefs/2026-12-14/2516-sheets/round3_three_chords.png`: 1 Clarinets p2 bar 48, 2 Bassoons p3 bar 49, 3 Bassoons p3 bar 52; each the start of its staff (clef, key) and the chord at 5x; nothing of ours drawn. The chord is the one in the middle of the right part of each strip.

## Not run
No tiles; no whole-movement read; Brahms only p1; Bassoons p3 49 not reached (a tie's end sits on the head); the accidental of Bassoons 52-55 and the tie of Clarinets p2 48 are other readers'.

## Round 3 addition: Sean's reading as witness (c), a worn upper head read as a stroke one space up

(Fast tier on the final tree, run once end to end: 13324 passed, 15 skipped, 6 xfailed, 0 failed, 21m53s. The last merge, origin/main with Sean's DECISIONS/page-facts lines, is docs only.)

1. LOOK ON THE PRINT, measured by ink (kept ink above the lower head's own top, lines and stem columns removed). Upper-head ink against the lower head's box: Clarinets p2 48: width 0.79 of the lower head, height 1.62 space, area 372 px; Bassoons p3 49: 1.04, 1.59, 372; Bassoons p3 52: 0.99, 1.59, 352; the stem is on the right of both heads on all three (49 and 48 have stem columns, 52's stem is a stub). None crosses the stem, none touches a stem tip or a second stem. These are FULL heads (a head is about 1.6 spaces tall and 0.6-1.2 of its box in area), not a single stroke: the upper head is an oval with its hole on 48 and 52, and on 49 it is an oval whose top merges with a tie's end. So the print I measured does not show the "single line, missing a lot of ink" on these three; Sean may have looked at the unboxed ones or at the tile as cut (the first cut of the sheet showed the chord cut off at the right on 1 and 2; re-cut, see below). Bassoons p3 69: both heads full, separate, on lines.
2. SCORE on the 48 stacks: the upper ink is a full head on ALL 48 (width 0.79-1.36 of the lower, height 0.94-1.65 space, area 0.58-1.16 of a box-width by a space); the 9 wrong ones (1.12-1.65, 0.69-1.13) are not thinner than the 38 right ones. So the stroke test fires on 0 of 9 and on 0 of 39: it cannot reach a boxed upper head, and it moves none. If the reading were "a stroke one space up -> the third", it would give lower-2 on all 48: right on every third (7 of the 9 wrong, all the right thirds) and WRONG on every fourth (2 of the 9 and about 7 right ones, e.g. Bassoons p3 52-55): the interval is not in the stroke.
3. THE LARGER USE, COUNT ONLY (Litolff p2+p3, the OFF read on this tree; Sean's truth, hollow 2-note thirds and fourths): 71 chords; 60 have the boxed count of heads in their column and 11 lack one (an unboxed head or one box over two heads: the 17 of 77 the manager gave counts all stacked chords, black included). Of those 11, on the print: the boxed head is the UPPER with a full lower head unboxed on 2 (p2 46; p2 45 Clarinets? see list), a FULL upper head unboxed above a boxed lower on 3 (p2 36, p2 34, p3 54), one box over both heads on 3, a partial head or tie/slur bits above on 3 (p3 67, 82, and one bar 48). By my stroke test (a component of the ink above the lower head, 0.6-1.3 head widths wide, under 0.9 space thick, centred one to 1.8 spaces above the lower head's middle, not crossing the stem): 0 of the 11 pass. False side: among 98 lonely hollow heads on the same pages the test passes on 8; in the cells with no third chord in truth: 8 strokes: 6 are thin 4-5 px strokes on string staves (beams and tremolo slashes: Violins/Violas p2 bars 26-32 and p3 bar 64), 2 are a tie's end and a slur's end (p2 Clarinets-region bars 24 and 48, p3 bar 77). So the pair of numbers is 0 of 11 for the stroke and 8 false: naming an unboxed head from a stroke is NOT a lane on these pages as the test stands; the unboxed upper heads that exist here are mostly FULL heads, which an ink reader (not a stroke) would take. My test is mine, not tuned, one pass; the 11 and the 8 are my look, not Sean's.
4. BUILD: nothing from (c): it does not reach a boxed upper head (0 of 9) with the test as Sean words it. Round 3's build stands as filed above.
5. SHEET re-cut: `/Users/seanjohnson/Desktop/ReEngrave-manager-briefs/2026-12-14/2516-sheets/round3_three_chords.png` (1794x1669): each chord is exactly in the middle of the right part, the whole bar in view (its barlines both visible), the start of the staff with clef and key at the left, 3x, nothing drawn. 1 Clarinets p2 bar 48, 2 Bassoons p3 bar 49, 3 Bassoons p3 bar 52.

## Round 3 checks (2026-12-14)

CAUSE AND LESSON. The stacked-upper fault was shown on Litolff only. Round 3's two extra readings (head top past a line it rests against; upper head read alone where the heads are not one piece of ink) were built and counted on Litolff's 48 stacks and never looked at on a plate where the fault was never shown. On Brahms they move 14 heads and, in my seeded look, none was right: Brahms thirds are already boxed right. Lesson: a reading that reaches new cases is looked at on the other publisher's print before it is counted.

1. THE TIE (Clarinets p2 48). Not this lane's; exposed. The tie runs from the last bar of the p2 system to the first bar of p3. The arc's tie_pair verdict is `abstained: runs_off_the_system` (OFF and ON alike); the p3 bar 49 carries the red "arc: tie or slur unread". The sibling E4 of the same chord is already "not tied" vs truth "tied" in OFF (wrong->wrong). The G4 row only became a comparable note once its pitch came right, so the comparator now scores its missing tie; the "not tied" is no tie written, there is no reader that decides "not a tie" here. Cross-system tie binding is another reader's; left.

2. MOVERS (replay on the 20261213 night records). Litolff 23 / Brahms 16.
Reading, plain/blue: Litolff pair top+middle 12 (3 plain, 9 blue), line-rim 4 (blue), separate heads 7 (blue). Brahms pair top+middle 2 (blue), line-rim 8 (blue), separate heads 6 (blue).
Seeded look (seed 2516; Litolff p2+p3 excluded: 15 left, 12 drawn; Brahms 12 of 16), print only, mine:
- Litolff: new step right 4 (all pair-ink), wrong 5 (2 pair-ink, 3 separate-heads: two of them a stem-top clot boxed as a head), cannot tell 3 (one separate-heads, one rim).
- Brahms: right 0, wrong 8 (4 line-rim: real thirds already on their step; 4 separate-heads: 2 stem-top clots, 2 real heads read a step off), not a note 2 (the 9 and 8 of the 9/8 meter, boxed as heads; not written, no effect), cannot tell 2 (black smears, line-rim).
Sheets: /Users/seanjohnson/Desktop/ReEngrave-manager-briefs/2026-12-14/2516-sheets/movers_litolff.png, movers_brahms.png; key: .../movers_key.txt.

3. WHAT CHANGED. Both round-3 readings are taken out (wrong more than once on both plates; no page feature separating the wrong ones that I could state and measure: the wrong ones are real heads and stem-top clots alike). stacked_upper.py is back to the round-2 reading (docstring names the withdrawal); gather's round-3 rules (row = new step exactly; refused hole on another step makes the row blue) stay. Tests: Clarinets p2 48 and Bassoons p3 49 control "left alone", Bassoons p3 52 and 69 "not_joined".
Litolff p2+p3 re-measured once (flag ON, same tree vs OFF r3off, 0 "worker silent"): pitch wrong->right 6 (Sean's stacked uppers 5: Clarinets p2 45, Oboes 53 and 55, Clarinets p3 50, Bassoons p3 50; plus Oboes 54 tied carry), right->wrong 0, unwritten->wrong 0 on every kind (the tie row is gone with Clarinets p2 48), tie wrong->right 2 and unwritten->right 5. judged score TOTAL unchanged (77 4 1 1 240 157). Count was 6 of Sean's stacks in round 3; it is 5 now. Fast tier: 13324 passed, 15 skipped, 6 xfailed, 0 failed.

## Round 3: Sean's two nevers (replay on saved records, 2026-12-14; no gather, no code change)
T1 NOT AT THE STEM'S TIP: the stem is the long vertical run of ink beside the heads (gaps up to 0.7 sp allowed: worn stems); its tip is the end farther from the lower head; d_tip = distance from the upper box centre to the tip, in staff spaces; fires at d_tip <= 1.5 (about a head). T2 NEVER A SECOND ON ONE SIDE: fires where the new step is ONE above the lower head's step and both heads sit on the same side of that stem (side = box centre left/right of the stem ink).

A. SEAN'S 48 STACKS (Litolff p2+p3, truth = his bars; 9 wrong, 39 right). Lower step = truth. interval = lower - new.
page part bar | old truth lower | reading new interval | d_tip stem sides(upper,lower) | T1 T2 | result
p2 P2 bar 47 | -1 -1 1 | None None  | 4.9 down (1,1) | -- -- | unmoved (placed by hole/cut)
p3 P2 bar 53 | -2 -1 1 | round2 -1 2 | 4.9 down (1,1) | -- -- | wrong->RIGHT
p3 P2 bar 55 | -2 -1 1 | round2 -1 2 | 4.9 down (1,1) | -- -- | wrong->RIGHT
p2 P3 bar 45 | 4 5 7 | round2 5 2 | 3.1 up (-1,-1) | -- -- | wrong->RIGHT
p2 P3 bar 48 | 5 6 8 | rim 6 2 | 3.7 up (-1,-1) | -- -- | wrong->RIGHT
p3 P3 bar 50 | 5 6 8 | round2 6 2 | 3.4 up (-1,-1) | -- -- | wrong->RIGHT
p2 P4 bar 47 | 3 3 5 | None None  | 4.9 down (1,1) | -- -- | unmoved (placed by hole/cut)
p3 P4 bar 49 | 3 4 6 | None None  | 2.8 up (-1,-1) | -- -- | unmoved (WRONG, not reached)
p3 P4 bar 50 | 3 4 6 | round2 4 2 | 2.8 up (-1,-1) | -- -- | wrong->RIGHT
p3 P4 bar 52 | -1 0 3 | own 0 3 | 5.3 down (1,1) | -- -- | wrong->RIGHT
p3 P4 bar 53 | -1 0 3 | round2 0 3 | 5.8 down (1,1) | -- -- | wrong->RIGHT
p3 P4 bar 68 | 0 0 2 | None None  | 5.0 down (1,1) | -- -- | unmoved (placed by hole/cut)
p3 P4 bar 72 | 0 0 2 | None None  | 4.8 down (1,1) | -- -- | unmoved (placed by hole/cut)
p3 P4 bar 76 | 1 1 3 | None None  | 4.8 down (1,1) | -- -- | unmoved (placed by hole/cut)
p2 P5 bar 34 | 0 0 2 | None None  | 4.8 down (1,1) | -- -- | unmoved (placed by hole/cut)
p2 P5 bar 47 | 1 1 3 | None None  | 4.8 down (1,1) | -- -- | unmoved (placed by hole/cut)
(the other 39 right stacks and the 7 placed by hole/cut read: no reading moves any of them. d_tip over all 48: min 1.4 (Bassoons p2 45, a right stack no reading moves), median 4.8, max 7.1; every moved stack has d_tip >= 2.8 and interval 2 or more.)

B. WHOLE-MOVEMENT MOVERS (night 20261213; box-placed upper heads whose step changes). Steps: 0 = top staff line, larger = lower. look = my seeded look (mine, labelled; only the seeded 12 per plate; Litolff p2/p3 are not seeded). measured = ink: upper/lower head centre from the pair ink in steps (calibration on the 48: upper reads 0.36 high, lower 0.25 low, interval 2.6 +- 0.55 for true thirds).
plate subject reading | old new lower | interval same-side d_tip stem | T1 T2 | measured upper/lower/interval | look
bra glyph/1/0/5/0/17 round2 | 5 -> 6 over 7 | 1 same 2.95 up | -- T2 | 5.98/6.69/0.71 | not a note
bra glyph/1/0/7/0/18 round2 | 5 -> 6 over 7 | 1 same 2.82 up | -- T2 | 5.95/6.70/0.75 | not a note
bra glyph/3/1/11/0/15 line-rim | 1 -> 2 over 3 | 1 same 4.12 down | -- T2 | 1.34/4.18/2.84 | not seeded
bra glyph/6/1/9/2/4 separate | 2 -> 3 over 8 | 5 same 1.34 up | T1 -- | not one piece of ink | wrong
bra glyph/8/0/3/2/9 separate | 1 -> 2 over 5 | 3 same 5.06 up | -- -- | not one piece of ink | wrong
bra glyph/11/0/2/10/6 separate | 3 -> 4 over 8 | 4 same 2.9 up | -- -- | not one piece of ink | not seeded
bra glyph/12/0/10/5/6 line-rim | 3 -> 4 over 5 | 1 same 3.75 down | -- T2 | 3.29/5.99/2.69 | cannot tell
bra glyph/12/0/2/3/10 separate | 3 -> 4 over 8 | 4 same 2.91 up | -- -- | not one piece of ink | wrong
bra glyph/12/0/3/12/5 line-rim | 1 -> 2 over 3 | 1 same 6.11 down | -- T2 | 1.35/3.01/1.65 | wrong
bra glyph/12/0/9/4/2 separate | 3 -> 4 over 7 | 3 same 8.36 down | -- -- | not one piece of ink | not seeded
bra glyph/16/0/11/5/4 line-rim | 5 -> 6 over 7 | 1 same 3.41 up | -- T2 | 5.05/6.93/1.87 | cannot tell
bra glyph/18/1/11/6/11 line-rim | 1 -> 2 over 3 | 1 same 5.15 down | -- T2 | 1.35/3.52/2.16 | wrong
bra glyph/21/1/2/8/17 line-rim | 3 -> 4 over 5 | 1 same 2.94 up | -- T2 | 3.06/4.78/1.71 | wrong
bra glyph/21/1/8/10/3 separate | 1 -> 2 over 7 | 5 same 0.8 up | T1 -- | not one piece of ink | wrong
bra glyph/22/1/0/11/6 line-rim | 1 -> 2 over 3 | 1 same 3.65 down | -- T2 | 1.14/2.97/1.83 | wrong
bra glyph/25/1/5/9/6 line-rim | 1 -> 2 over 3 | 1 same 4.3 down | -- T2 | 1.00/4.05/3.05 | not seeded
lit glyph/2/1/2/11/1 round2 | 4 -> 5 over 7 | 2 same 3.11 up | -- -- | 4.75/7.00/2.25 | p2/p3 (see A)
lit glyph/2/1/2/14/13 line-rim | 5 -> 6 over 8 | 2 same 3.69 up | -- -- | 4.86/7.99/3.12 | p2/p3 (see A)
lit glyph/3/0/1/6/4 round2 | -2 -> -1 over 1 | 2 same 4.94 down | -- -- | -1.05/1.54/2.59 | p2/p3 (see A)
lit glyph/3/0/2/4/4 separate | -1 -> 0 over 5 | 5 same 1.01 up | T1 -- | not one piece of ink | p2/p3 (see A)
lit glyph/3/0/2/5/4 separate | -1 -> 0 over 5 | 5 same 5.8 down | -- -- | not one piece of ink | p2/p3 (see A)
lit glyph/3/0/3/1/11 round2 | 3 -> 4 over 6 | 2 same 2.83 up | -- -- | 3.15/5.86/2.71 | p2/p3 (see A)
lit glyph/3/0/3/3/8 separate | -1 -> 0 over 3 | 3 same 5.34 down | -- -- | not one piece of ink | p2/p3 (see A)
lit glyph/3/0/3/4/4 round2 | -1 -> 0 over 3 | 3 same 5.8 down | -- -- | 0.09/2.93/2.84 | p2/p3 (see A)
lit glyph/5/1/0/8/7 round2 | 1 -> 2 over 4 | 2 same 4.61 down | -- -- | -0.19/5.07/5.26 | wrong
lit glyph/6/0/2/1/6 round2 | -1 -> 0 over 1 | 1 same 7.08 down | -- T2 | -0.28/2.56/2.84 | right
lit glyph/8/0/3/4/0 round2 | -1 -> 0 over 1 | 1 across 4.42 down | -- -- | -0.28/1.80/2.08 | cannot tell
lit glyph/8/1/2/9/4 line-rim | 1 -> 2 over 4 | 2 same 4.14 down | -- -- | 1.11/5.11/4.00 | not seeded
lit glyph/8/1/3/1/4 separate | -2 -> -1 over 5 | 6 same 0.28 up | T1 -- | not one piece of ink | wrong
lit glyph/9/1/1/9/1 round2 | -1 -> 0 over 1 | 1 same 4.61 down | -- T2 | -0.41/2.56/2.97 | right
lit glyph/10/1/1/0/12 round2 | -2 -> -1 over 0 | 1 same 4.87 down | -- T2 | -1.05/1.03/2.08 | right
lit glyph/10/1/1/3/1 round2 | -2 -> -1 over 0 | 1 same 5.0 down | -- T2 | -1.18/1.15/2.33 | right
lit glyph/10/1/3/5/7 line-rim | 3 -> 4 over 6 | 2 same 2.8 up | -- -- | 3.02/6.87/3.86 | not seeded
lit glyph/10/1/6/10/4 separate | -1 -> 0 over 5 | 5 same 0.74 up | T1 -- | not one piece of ink | wrong
lit glyph/10/1/8/8/10 line-rim | 3 -> 4 over 7 | 3 same 4.74 down | -- -- | 3.25/8.37/5.12 | cannot tell
lit glyph/11/1/3/2/0 round2 | -2 -> -1 over 1 | 2 same 4.88 down | -- -- | -1.43/1.03/2.46 | wrong
lit glyph/14/0/4/7/2 round2 | -1 -> 0 over 3 | 3 same 5.17 down | -- -- | -0.29/3.19/3.48 | not seeded
lit glyph/14/1/1/15/0 separate | -2 -> -1 over 3 | 4 same 5.4 down | -- -- | not one piece of ink | cannot tell
lit glyph/16/0/8/5/2 separate | 1 -> 2 over 6 | 4 across 0.94 up | T1 -- | not one piece of ink | wrong

C. COUNTS with T1 and T2 applied as nevers (movers remaining / of which my seeded wrong, right):
litolff round2   movers 12 -> T1 removes 0, T2 removes 4, remain  8; seeded wrong removed 0 of 2; seeded right lost 4 of 4; cannot-tell/not-a-note 1
litolff line-rim movers  4 -> T1 removes 0, T2 removes 0, remain  4; seeded wrong removed 0 of 0; seeded right lost 0 of 0; cannot-tell/not-a-note 1
litolff separate movers  7 -> T1 removes 4, T2 removes 0, remain  3; seeded wrong removed 3 of 3; seeded right lost 0 of 0; cannot-tell/not-a-note 1
brahms round2   movers  2 -> T1 removes 0, T2 removes 2, remain  0; seeded wrong removed 0 of 0; seeded right lost 0 of 0; cannot-tell/not-a-note 2
brahms line-rim movers  8 -> T1 removes 0, T2 removes 8, remain  0; seeded wrong removed 4 of 4; seeded right lost 0 of 0; cannot-tell/not-a-note 2
brahms separate movers  6 -> T1 removes 2, T2 removes 0, remain  4; seeded wrong removed 2 of 4; seeded right lost 0 of 0; cannot-tell/not-a-note 0
Totals of my seeded wrongs: Litolff 5 (T1 removes the 3 separate-heads ones; the 2 round-2 ones, p5 and p11, stay), Brahms 8 (T2 removes the 4 line-rim ones, T1 removes 2 of the 4 separate-heads ones; the other 2 stay: Brahms p8 and p12 separate heads). Seeded rights lost: Litolff 4 of 4 (all four are round-2 movers T2 removes).
Sean's 48: with T1 + T2 as nevers, 8 of the 9 wrong still come right (round 2: Oboes p3 53, 55, Clarinets p2 45, p3 50, Bassoons p3 50, 53; line-rim: Clarinets p2 48; separate heads: Bassoons p3 52; not reached: Bassoons p3 49); none of the 39 right is moved; neither T1 nor T2 fires on any of the 8 (d_tip 2.8-5.8, interval 2 or more). The five round-2 gains survive T2 (interval 2 on every one).

D. WHERE T2 FIRES ON A ROUND-2 MOVER WHOSE OLD READING WAS A THIRD (Litolff p6 bar 146 Clarinets -1->0 over 1; p9 bar 271 Oboes -1->0 over 1; p10 bar 288 and 291 Oboes -2->-1 over 0). All four are mine to read, labelled mine.
The ink says a THIRD: measured pair interval 2.84, 2.97, 2.08, 2.33 (true thirds on Sean's pages: 1.9-3.9, mean 2.6). So at the OLD steps each pair is a third (-1/1, -1/1, -2/0, -2/0) and at the NEW steps a second (0/1, -1/0): T2 is right that the new reading cannot be a second. But the measured LOWER head sits 1.55, 1.55, 1.03, 1.15 steps below its box step (on Sean's pages 0.25 +- 0.39): the LOWER box is one step high too, in all four. Mine: the pair is a third with both boxes a step high; the new upper step (0 / 0 / -1 / -1) fits the upper ink, the lower head's recorded step is the wrong one (this lane does not move the lower head). My earlier look ("right") judged the upper head against the staff lines only. The crops are the p6, p9, p10 rows of movers_litolff.png (numbers 2, 5, 6, 7).
So T2 as a never removes 4 moves that look right on the upper head; T2 stated as "the pair's measured interval must also not be a second" (measured lower within 0.75 steps of its recorded step AND new interval 1) would keep those 4 (lower off by 1.0-1.55) and still remove the Brahms line-rim wrongs where the lower measures on its recorded step: Brahms p12 (3.01 vs 3), p18 (3.52 vs 3), p21 (4.78 vs 5), p22 (2.97 vs 3), plus p16 (cannot tell); it keeps three Brahms line-rim movers (lower 1.0-1.2 steps below its box; truth unseen: p3, p12 staff 10, p25). Ours, one noisy measure (sd 0.39), not built.
Remaining after T1 + T2 as stated in the brief (counts above): Litolff 8 round-2 (of my seeded: 2 wrong p5, p11; 1 cannot tell), 4 line-rim, 3 separate heads (cannot tell / unseeded); Brahms 0 round-2, 0 line-rim, 4 separate heads (my seeded: 2 wrong, Brahms p8 staff 3 and p12 staff 2).
Open: the 2 Brahms separate-heads wrongs and Litolff round-2 wrongs p5 bar 138, p11 bar 323 are real heads a step off by 2.6-5 sp apart pairs; neither never fires on them.
Not run: no gather, no code change; T1/T2 measured by new probe code in the scratchpad (t12.py, t12b.py, t12c.py), not in the tree.

E. T3 (FROM SEAN: "3 is a tenor clef - all the others are hollow heads"): the reading never acts on a clef or a time-signature digit; a pair is two heads ON A STEM.
Two sources, both on the whole-movement replay: (i) 2.132's own test: one stem reaches both heads and runs >= 1.5 sp past the pair (STACKED_HOLLOW_STEM_EXT_MIN_SPACES, gather.py), measured here on the page raster stem (ext_raster); the stem READER's per-head reach (`head_stem_reach`) does not exist for these pairs' lower heads in the night record, so only one source could be replayed. (ii) the record's own ADJUDICATE verdict `notehead_is_not_a_notehead` on the very box the reading moved ("claimed_by:clef", "on_a_read_meter", "claimed_by:accidental", "claimed_by:page_claim", "notehead_is_a_duplicate_box").
Result: (ii) is the one that separates. (i) removes only the 4 stem-top clots (ext 0.5-1.0 sp; real movers 1.8-5.8, so a gap) but NOT the tenor clef (its c-bar is a 4 sp vertical run and reads as a stem running 3.2 sp past the bulbs) and NOT the 9/8 digits (ext 2.5, 2.3). (ii) removes the clef, the digits and the clots: Litolff 8/0/3/4/0 (clef_read, the c_bar + bowls claim at bar 210), 10/1/6/10/4 and 16/0/8/5/2 (page_claim); Brahms 1/0/5/0/17 (accidental), 1/0/7/0/18 (a read meter), 6/1/9/2/4 and 21/1/8/10/3 (page_claim), 16/0/11/5/4 (duplicate box).
Cause (ordering): GATHER moves the head before ADJUDICATE decides it is not a notehead; the written file already has no note there (bar 210 is a rest). The rule should not act on a box the page-wide pass has claimed (claim order, CLAUDE.md section 3).
T3 column (T3c = record verdict; T3r = 2.132 raster test) is in /private/tmp/claude-501/s/939606582134/scratchpad/q516/t3_rows.pkl; per mover:
  bra glyph/1/0/5/0/17 round2 | ext_raster 2.5 | claim claimed_by:accidental | T3c Y T3r - | look not a note
  bra glyph/1/0/7/0/18 round2 | ext_raster 2.3 | claim on_a_read_meter | T3c Y T3r - | look not a note
  bra glyph/6/1/9/2/4 separate | ext_raster 1.0 | claim claimed_by:page_claim | T3c Y T3r Y | look wrong
  bra glyph/16/0/11/5/4 line-rim | ext_raster 2.8 | claim notehead_is_a_duplicate_box | T3c Y T3r - | look cannot tell
  bra glyph/21/1/8/10/3 separate | ext_raster 0.7 | claim claimed_by:page_claim | T3c Y T3r Y | look wrong
  lit glyph/8/0/3/4/0 round2 | ext_raster 3.2 | claim claimed_by:clef | T3c Y T3r - | look cannot tell
  lit glyph/10/1/6/10/4 separate | ext_raster 1.0 | claim claimed_by:page_claim | T3c Y T3r Y | look wrong
  lit glyph/16/0/8/5/2 separate | ext_raster 0.5 | claim claimed_by:page_claim | T3c Y T3r Y | look wrong
Counts after T1 + T2 + T3 (T3 = the record verdict) as nevers; remaining movers per reading per plate, with my seeded looks of the remainder:
litolff round2   movers 12, T3 alone removes 1, T1+T2+T3 remove 5, remain  7 {'not seeded/p2-p3': 5, 'wrong': 2}
litolff line-rim movers  4, T3 alone removes 0, T1+T2+T3 remove 0, remain  4 {'not seeded/p2-p3': 3, 'cannot tell': 1}
litolff separate movers  7, T3 alone removes 2, T1+T2+T3 remove 4, remain  3 {'not seeded/p2-p3': 2, 'cannot tell': 1}
brahms round2   movers  2, T3 alone removes 2, T1+T2+T3 remove 2, remain  0 {}
brahms line-rim movers  8, T3 alone removes 1, T1+T2+T3 remove 8, remain  0 {}
brahms separate movers  6, T3 alone removes 2, T1+T2+T3 remove 2, remain  4 {'wrong': 2, 'not seeded/p2-p3': 2}
Sean's 48: T3 removes none of the 8 gains (they are decided noteheads); none of the 39 right moved.

F. THE CLEF CHANGE AT LITOLFF p8 BASSOONS BAR 210 (night 20261213): it IS read as a clef change. Reader: the page-wide clef reader (`claimed_area`, source `clef_pagewide`, change: True, kind tenor, C line 4, residual 0.16, witnesses c_bar + c_bowls), which claims the four boxes of the clef (the "stacked hollow heads"); the written file carries <clef> C line 4 at bar 210 (key -3, 2/4), the bars after it get pitches by `position_and_clef_change` (restate_pitch), and the clef returns to F line 4 at bar 228. So this is not an unread clef: the only fault is this lane's rule moving a box the clef reader had already claimed.

## Round 4

CAUSE / LESSON. The stack's upper box is cut short and sits a step high; where the head below was ALSO read a step high (its box centre sits 0.8-1.3 steps over its own ink on Sean's tiles 2, 4, 5, 6) the chord is a step high as a whole and round 2's upper step alone made a second. Process lesson: the lower head's own ink is NOT a usable witness alone (on his 48 stacks at the 0.5 step cut 6 right lowers would move, all wrong; tile 1's right lower reads 0.68 low), so the lower may only move inside the pair rule, never alone. Second lesson: GATHER reads the heads before the clef/meter/accidental claims exist, so a move filed there cannot know the box is a clef bulb; the record verdict `notehead_is_not_a_notehead` is applied in `restate_pitch`. Third: a first Brahms ON read showed right->wrong 7 that was NOT the lane: that read had 4 "worker silent for" lines; the re-read of the same tree has 0 and Brahms p1 is clean. Grep the logs before trusting a compare.

STEP 0.
(a) TILE 7 / CLEF. Record: tenor at the start of the system (page-wide clef reader `clef_pagewide`, cell 0, change False, adjudicate_clef tenor 4.5 vs treble 1.5 vs bass 1.0) AND a mid-system clef CHANGE claim at cell 1, kind BASS (clef_pagewide, witnesses detector_box glyph/11/1/3/1/0 + f_dot_places). The written file (night export, Bassoon part) has clef C line 4 at 303, F line 4 at 315, C line 4 at 318, F line 4 at 323: bar 323 is written in BASS, so the upper head is named C4/Bb3 by bass-clef steps while Sean names D and Fb in the tenor clef. My crop of p11 shows a sign before the chord that looks like a bass clef with its dots (my look, not evidence): if the print has no bass clef there, the clef reader's cell-1 claim is a larger fault than this lane's; if it does, Sean's "tenor printed at the start" reading and the print disagree. Not fixed, for the manager/Sean. The flat before the upper head is NOT bound to it in the record (accidental_owner abstained `ambiguous_height`, candidates upper and lower, offsets 1.199/1.381, margin 0.5).
(b) TILE 8. Lower box centre step 2.59 (rounds to 3 = C5), its own ink says 2.94 (also 3). Both readings say C5, Sean says D (2): a half-step case the ink does not resolve; the pair rule does not touch it (the new upper step 0 is not a second with 3), file writes C5 as before. Open, not built.
(c) LOWER a step high on 2,4,5,6: lower ink measured 0.97, ~1.0, 0.78, 0.90 steps under its box (calibrated 1.75 half-spaces). On his 48 stacks the same measure at the 0.5 cut would move 6 lowers (Clarinets p2 46 P3, P4 46, p3 Bassoons 68/72/78, P5 34; 0.64-1.25 under), all RIGHT stacks moved WRONG; the "0.25 +- 0.39 says none" does not hold (max 1.25 at 1.75, 1.5 at 1.5). So the lower is moved only inside the pair rule (the upper must move first, and on none of the 39 right stacks does it).

BUILT (flag OMR_STACKED_UPPER_SHARES_INK, default OFF; STAGED GATHER `gather_notehead_positions` + `stacked_upper.py` + `consequences.restate_pitch`). Round 2's reading + line-rim back; SEPARATE HEADS stays out. NEVER 1: not at the stem's tip (stem on ink, gaps 0.7 sp allowed; refuse at <=1.5 sp from the tip; row says `stacked_upper_refused: at_stem_tip`). NEVER 2 (pair): new step one above the head below = a second: both move down one step together (blue, both steps) only if the lower's own ink says a step lower; else nothing moves and the row says `second_with_lower_not_moved`; never the lower alone, never over a lower placed by cut/hole/ink, never with a head below it, never more than a step. NEVER 3: GATHER names the move (`stacked_move_step`); where the record has decided the box (or its partner) is not a notehead, restate_pitch pitches the box's own step, plain. All round-2 nevers stay. Pure decision function `stacked_upper.decide`, used by gather and the controls.

CONTROLS (tests/test_stacked_upper_2_516.py, 34 pass): real pixels of Sean's seven (fixtures seans_seven.npz/json): each upper comes to his step, the four pair lowers come to his step (box+1), tile 1 and 7 lowers stay, the p8 Bassoons bar 210 tenor clef boxes DO move on the pixels (control can fail) and are undone once the verdict exists.

TEST LINE BY LINE (Litolff p2+p3 flag ON r7on vs OFF r3off, same tree apart from flag; Brahms p1 r7bon vs fresh OFF r5boff; 0 "worker silent"):
- His 9 wrong stacks: 7 right by step (Clarinets p2 45, 48; p3 50; Oboes p3 53, 55; Bassoons p3 50, 53), not Bassoons p3 49 (ink does not say) or 52 (paper between): >=7 MET. Written right: pitch wrong->right 7: >=6 MET.
- 0 of the 39 right stacks moved: MET (replay of 84 stack rows: only the 7 above move; none whose box was right).
- His seven (by the pixels, controls): 7 of 7 uppers right; 4 of 4 lowers right (tiles 2,4,5,6). Tile 8's lower still a step high (b).
- right->wrong 0 on every kind: MET (pitch 0, value 0, rest 0, extra 0, tie 0, marks 0). Unwritten->wrong: 1, a BLUE tie, Clarinets p2 bar 48 (the tie across the system break `runs_off_the_system`, comparator-exposed, known since round 3), none plain: MET as worded (nothing plain).
- Judged right->wrong 0: judged TOTAL identical OFF/ON (77 4 1 1 240 157). Brahms p1: no change at all (0 pitch, 0 tie): MET.
- Fast tier once end to end on the final tree: 13339 passed, 15 skipped, 6 xfailed, 1 failed = test_flow_map generated page stale; regenerated docs/data-flow.md, test file re-run 48 passed.

MOVERS, WHOLE MOVEMENT (replay of the 12-13 night records with the built decision, rows read by box only; reading = round 2 / line-rim; kind = upper alone / pair together):
Litolff 16 on the box-read rows: round 2 upper 7 (Sean 1,5-wait: tiles 1,7,8 + p2/3 four), round 2 pair 4 (his tiles 2,4,5,6) plus tile 3 (p8 tenor clef, undone by the record verdict), line-rim upper 4 (Clarinets p2 48 on his page, three NEW: p8 staff 2 cell 9, p10 staff 3 cell 5, p10 staff 8 cell 8). Brahms: 10 reached by line-rim as pairs; 3 are T3 (accidental, 9/8 meter, duplicate box: undone), 4 abstain (lower ink does not say), 3 move together (p3 staff 11 cell 0, p12 staff 10 cell 5, p25 staff 5 cell 9): all three NEW.
NEW CASES for Sean (6): ~/Desktop/ReEngrave-manager-briefs/2026-12-14/2516-sheets/round4_litolff_1.png (3) and round4_brahms_1.png (3), key round4_key.txt (blind: print only, number in the left margin, one column). I give no verdict on them. Brahms movers: not to land unless he sees and answers them.

BRANCH: origin/lane-2.516 tip = the commit after 753c6add3 (data-flow regeneration). NOT RUN: whole-movement ON gather, the Litolff p4+ pages, a tile 8 lower fix, any fix of the p11 clef. Not landed, default not flipped, nothing pushed to main, Sean not contacted.

## Round 4: the six heads off the list

Source: lane 2.532's cause-4 row (`origin/lane-2.532:benchmarks/heads-step-off-2026-12/STEP0.md`; no glyph ids there, found by part/bar in the 12-13 night export and the round-4 arms: OFF `r3off`, ON `r7on`, comparator OFF -> ON; nothing re-run). Sean's bar = the truth column.

- Clarinets p3 bar 49, both heads (glyph/3/0/2/0/7 over glyph/3/0/2/0/9): his bar G4 + E4. OFF and ON write A4 + F4 (plain both). STILL WRONG, NOT TOUCHED: the pair is read (one piece of ink, boxes touch so no whole-head middle), but the pair's ink top stands at the box's own step (4.98 against the 5.5 the cut needs: signed margin -0.52 steps), so the upper is not said a step lower and the pair rule (needs the upper to move first) never starts. Both heads are a step high as a whole; the ink top does not show it (it sits 1 step above where a head at his G4 would have its top).
- Clarinets p3 bar 54 (glyph/3/0/2/5/4): his F5. OFF G5 plain, ON G5 plain. NOT TOUCHED: never across white paper (the head below, glyph/3/0/2/5/7 at step 5, is 5 steps away; `white_between`, `not_joined`; no margin recorded). It is also a black-class box over a hollow ink with its hole read refused (`off_grid`).
- Bassoons p2 bar 48 (glyph/2/1/3/14/6): his B2. OFF C3 blue, ON C3 blue. NOT TOUCHED: this is not a stack; one head boxed twice (glyph .../14/5 is refused as a duplicate box, .../14/6 is written): `not_head_sized` (box 43 px wide), no lower head exists.
- Viola p2 bar 48 (glyph/2/1/9/14/8 and /9): his F3. OFF G3 plain, ON G3 plain. NOT TOUCHED: one head boxed twice (half and black class, same box); `not_below`. Whether the rule may act on a string staff: yes, it never reads the instrument or staff kind (ink and boxes only), nothing stops it there; it simply has no stack here. The head is a step high with the hole reader's read refused (`off_grid`, 7.37).
- Oboes p3 bar 49 (glyph/3/0/1/0/10 written, /11 its twin): his F5. OFF Eb5 blue, ON Eb5 blue. NOT TOUCHED and not buildable under the rule: two boxes of one head (HalfInSpace step 0.3 -> F5, HalfOnLine step 0.86 -> E5); the pair is read as touching and the ink does not say lower (`ink_does_not_say_lower`); the FILE WRITES THE OTHER TWIN. A step low needs a move UP the page; as built the rule moves a head only down the page (one step lower than its box, never higher), so it cannot move a head up.

Two lines. (1) Of 2.532's 15 stacked pairs, 7 are right with round 4 ON (Clarinets p2 45, 48; Clarinets p3 50; Oboes p3 53, 55; Bassoons p3 50, 53); 8 are not: these six heads plus Bassoons p3 49 (ink does not say lower) and 52 (paper between). (2) Yes, two shapes round 4 does not have: three of the six (Bassoons p2 48, Viola p2 48, Oboes p3 49) are not stacks but one head boxed twice, and which twin is written (and, for Oboes 49, moving up) is a different mechanism; Clarinets p3 49 and 54 are conditions (ink top margin -0.52; paper), not a wrong shape. The rule is not changed.

## Round 5: the owner names the six

Replay only: no product code, no gather, no page read, no test tier. Source: the 12-13 night records (Litolff `beethoven5-litolff-mvt1-whole-20261213-night`, Brahms `brahms1-breitkopf-mvt1-whole-20261213-night`), the page rasters re-rendered at 600 dpi (`render_page`, the pipeline's own binary), the module's own functions (`stacked_upper.read_pair` / `downward_step` / `decide`; round 2 = that module at commit 6a176db2d), `pitch_resolver._pitch_from_position` for step -> letter and octave, `export._key_alteration_for` for the key. The `restate_pitch` verdicts in the record write the letter before the key; the file adds the key (and a printed accidental). His words are in `six_answers.json` beside this file.

HIS WORDS, and what they answered. Asked, for each of six print-only crops (none of ours drawn), *"For each of the six, what are the two notes, top first?"*: *"1. Bb, E 2. Bb, D  3. Is a single 8th note C 4.  D and F 5. Trem slashes 6. A and Eb"*; asked which end he named first: *"I did bottom first"*. So every pair is LOWER note first (1: Bb below, E above; 2: Bb below, D above; 4: D below, F above; 6: A below, Eb above). 3 is one eighth note C, not a stack; 5 is tremolo slashes, not noteheads.

CAUSE AND PROCESS LESSON. The six were proposed by a reading (line-rim, with the pair rule) whose only evidence was our own measure on the heads' boxes; the owner's answers show it moves heads that were already right. Five of the six are not "a head a step high": in 1, 4 and 6 today's upper (and in 4 the lower) is right and round 4 makes it wrong; 3 and 5 are not stacks at all (a flag boxed as a head; tremolo slashes boxed as heads), so the stack reading is working on marks that should not be heads, which is an upstream cause (below), not this lane's. Lesson: a reading that was built to reach "the chords the ink rule does not reach" has no judged cases to be right on except the ones it was fitted to; it moved 7 places off his pages and he named 6 of them: right on 1 (number 2), wrong on 5.

### Step 1: the six places (clef and key from the record's `staff` verdicts; steps from the record's `notehead_staff_position` rows; step 0 = top line, larger = lower)

| # | place (glyph, upper over lower) | clef, key | today (flag OFF) upper / lower | round 2 alone | line-rim, upper alone (no pair rule) | round 4 (line-rim + pair rule) | owner (lower, upper) |
|---|---|---|---|---|---|---|---|
| 1 | Litolff p8 sys1 staff2 cell9, 8/1/2/9/4 over /3 (Clarinet) | treble, -1 (Bb) | step 1 E5 / step 4 Bb4 | as today | upper 2 D5 / lower 4 Bb4 | same (kind upper): D5 / Bb4 | Bb, E |
| 2 | Litolff p10 sys1 staff3 cell5, 10/1/3/5/7 over /6 (Bassoon) | bass, -3 (Bb Eb Ab) | step 3 Eb3 (record E3, key flat) / step 6 Bb2 | as today | upper 4 D3 / lower 6 Bb2 | same (kind upper): D3 / Bb2 | Bb, D |
| 3 | Litolff p10 sys1 staff8 cell8, 10/1/8/8/10 over /15 | treble, -3 | step 3 C5 / step 7 F4 (a second "head") | as today | upper 4 Bb4 / F4 | same (kind upper): Bb4 / F4 | single eighth C |
| 4 | Brahms p3 sys1 staff11 cell0, 3/1/11/0/15 over /16 (Viola) | alto, -3 | step 1 F4 / step 3 D4 | as today | upper 2 Eb4 / lower 3 D4 (a second) | pair: upper 2 Eb4, lower 4 C4 (both blue) | D, F |
| 5 | Brahms p12 sys0 staff10 cell5, 12/0/10/5/6 over /8 (Violin) | treble, -3 | step 3 C5 / step 5 Ab4 (two black heads) | as today | upper 4 Bb4 / lower 5 Ab4 | pair: upper 4 Bb4, lower 6 G4 | tremolo slashes |
| 6 | Brahms p25 sys1 staff5 cell9, 25/1/5/9/6 over /5 (Horn) | treble, 0; a printed flat bound to the upper head (`accidental_owner` /8 -> /6) | step 1 Eb5 / step 3 C5 | as today | upper 2 Db5 / lower 3 C5 | pair: upper 2 Db5, lower 4 B4 | A, Eb |

Right / wrong against his notes, upper and lower separately:

| # | today | round 2 alone | line-rim alone | round 4 |
|---|---|---|---|---|
| 1 | upper RIGHT, lower RIGHT | same | upper WRONG (right -> wrong), lower right | upper WRONG, lower right |
| 2 | upper WRONG (Eb3 for D), lower RIGHT | same (not reached) | upper RIGHT, lower right | upper RIGHT, lower right |
| 3 | the C5 head RIGHT; the "lower head" F4 is an extra note (wrong) | same | C5 head WRONG (Bb4); extra F4 stays | same |
| 4 | upper RIGHT, lower RIGHT | same | upper WRONG, lower right | upper WRONG, lower WRONG (right -> wrong on both) |
| 5 | no such notes; two heads written (C5, Ab4) | same | still written (changed) | still written (changed) |
| 6 | upper RIGHT, lower WRONG (C5 for A) | same | upper WRONG (Db5), lower wrong | upper WRONG, lower wrong (B4) |

Round 2 alone (the module as at 6a176db2d: ink top and whole-head middle, one step down) moves none of the six: `downward_step` gives no step on any of them (ink-top step equals the box step on all six), so it is silent and leaves today's file. Round 4 right -> wrong on his named notes: #1 upper, #3 the single note, #4 upper and lower, #6 upper = 5 heads; wrong -> right: #2 upper = 1.

### Step 2: what 3, 5 and 6 are

NUMBER 3 (Litolff p10, Clarinet/Bassoon staff 8 cell 8, treble, key -3). The "lower head" is `glyph/10/1/8/8/15`: class `noteheadHalfInSpace`, reader `yolo_rescue_stem_head` (source `chord_head_ring`, the stem-end head rescue, `gather_chord_head_rings`), detector confidence 0.05, box 1746-1772 x 3295-3323 (page px), anchored on the black head `/10` (C5, conf 0.33). The ink under it is the eighth-note FLAG: the stem's lower end (a stem 4.8 sp long, going down from the head) with a curve stroke (page stroke 2634, `curve`, 2.0 sp long, angle 61 degrees, fill 0.39) hanging off the stem to its right. The rescue reads the white between the flag's stroke and the stem as a hole (white window 0.69 x 0.5 sp), so it passes as a hollow head, and the stack reading (`whole_head_middle`'s hollow test, head-sized box) then takes it as the lower head of a stack. Which existing reader should have refused it: (a) `adjudicate_notehead_is_not_a_notehead` did NOT refuse; it NARROWED (`stem_end_ink_only`, candidates [False, True]); its tremolo-slash signal on the box is shape_ok True, position_ok True, crossing_ok False (touches the stem on one side only: left_share 0.058, right_share 0.942), margin -0.17 on the angle ceiling: a flag hangs on one side of a stem, a slash crosses it, and that is the existing test that says "not a slash", but nothing says "a flag"; (b) the head-ink reader found no head ink there (`mark_group` `head_how: no_head_ink`, `head_ink_px` 0); (c) no flag reader claims this stroke: no claim in `claimed_area` covers stroke 2634 (the only owner of stem-end ink is the rescue's own box). So the ink was boxed as a head because there is no flag claim to hold it. Today the record also writes this box as F4 (plain), an extra note. Not fixed here.

NUMBER 5 (Brahms p12, Violin staff 10 cell 5). The two "heads" are `glyph/12/0/10/5/6` (`noteheadBlackOnLine`, detector, conf 0.58, box 2471-2515 x 2780-2811) and `/8` (`noteheadBlackInSpace`, conf 0.43, box 2475-2515 x 2806-2830), the slashes of a tremolo on one stem. Both cross the stem (left/right share 0.36/0.64 and 0.41/0.59, `crossing_ok` True) and sit at the stem's position (`position_ok` True), but `shape_ok` is False and `would_fire` False: /6 has angle 20.1 degrees, elongation 1.60, fill 0.589 (stem-end test margin -0.11 on elongation); /8 has angle 14.4, elongation 1.75, fill 0.643 (margin -0.17 on the fill ceiling). The existing tremolo reader (`adjudicate_notehead_is_not_a_notehead`'s tremolo signal, and the page-wide `page_tremolo` claim) should have refused both: the page claim DID take a neighbouring slash box (`/10`, `claimed_by:page_claim`, tremolo ink share 0.765) but not these two. They are near-misses on a shape cut, with a stem crossing and the stem position both passing. They were boxed as noteheads by the detector and written as C5 and Ab4.

NUMBER 6 (Brahms p25, Horn staff 5 cell 9). What the record holds: clef treble (verdict `scored`), key 0 (`fitted_no_markers`), the Horn staff, a flat bound to the upper head (`accidental_owner` decided, `immediately_right_same_position`), upper head step 1 (position 0.70) written Eb5, lower head step 3 (position 2.76) written C5. My measurement of the page (labelled mine): the staff lines on this page near the chord are at y 5595, 5622, 5650, 5677, 5706 (spacing 27.6 px); the upper box centre is 5604.7 (first space, E5, with the flat: Eb), the lower box centre 5633.3 (second space, C5); nothing is inked at step 5 (A4 would be at y 5664, where only the tie runs). My look at the crop and at his sheet panel (mine): a treble clef at the system start, "(C)" labelled horn, no clef change, no transposition mark, no second staff in the picture; the bar is the staff the key names (the sheet's number-6 panel is this chord). So his lower note A is not the head's step 3 (C5) and not one step either side (B4, D5): it is two steps lower. I cannot explain it from the record or the page. A possibility, mine and not checked: the zoomed panel on his sheet shows four staff lines with the top cut, and counting those four from the bottom puts the lower head on A, but then the upper would be C, not his Eb. NOT DETERMINED: put the question back to him (is the lower note of the dotted chord C or A?). Either way the round-4 pair rule (upper Db5, lower B4) is wrong on both heads against his answer.

### Step 3: which reading survives

His named chords with the stack truth: the earlier seven (his 12-14 answers: the round-2 upper step is right on all seven; on 2, 4, 5, 6 the lower is a step high too, which the pair rule fixes: 4 of 4), the 48-stack replay (round 2: 5 of his 9 wrong stacks right by the comparator, 6 by step, 0 of 39 right stacks moved; line-rim adds Clarinets p2 48; round 4 on the 48: 7 right by step, 0 of 39 moved), and these six (line-rim: 1 right of the 6 named places, 5 wrong).

| reading | his seven | his 48 stacks | these six | verdict |
|---|---|---|---|---|
| round 2 alone (ink top + whole-head middle, down one step) | upper 7 of 7 right; lowers of 2, 4, 5, 6 left a step high (an upper alone would make a second there, a hidden fault without the pair rule) | 5 of 9 wrong stacks right (6 by step), 0 of 39 right moved | moves none; #2 stays wrong, 1, 4, 6 stay right | survives, no right -> wrong anywhere |
| round 2 + the pair rule (lower moves with the upper only if the upper moved by round 2 and the lower's own ink says it) | upper 7 of 7, lower 4 of 4 | as round 2 (the rule never started on a stack round 2 did not move) | moves none (round 2 gives no step, so the rule never starts) | survives on the evidence; replayed here on the seven: round 2's upper steps reach all seven and the rule reaches 2, 4, 5, 6 |
| round 2 + line-rim (+ nevers) | no change (round 2 already reaches all seven) | adds Clarinets p2 48 (right) | 1 right (#2), 5 named places wrong (#1 upper, #3, #4 both heads, #5 written heads moved, #6 upper) | no evidence off his pages; right -> wrong 4 places (#1, #3, #4, #6) |

Does any cut inside the line-rim reading separate number 2 (right) from numbers 1, 4, 6 (wrong)? Measured on the rim reading for the three wrong stacks, #2, and Clarinets p2 48 (right; fixture), in half-spaces unless noted: the shift the rim reading puts on the ink top over round 2's: #2 0.89, p2 48 1.00, against #1 0.88, #4 0.36, #6 0.72 (no cut: #1 lies inside the right ones); the new fractional position (box + shift): right 3.91 and 5.86, wrong 1.99, 1.70, 1.72 (these are fractions of different rows; the distance to the rounding boundary is the quantity that matters: right 0.41 and 0.36 past the boundary of the step above, wrong 0.49, 0.20, 0.22: no cut); the ink-top offset s: right 0.61 and 0.50, wrong 0.65, 0.66, 1.02 (a gap of 0.04 half-spaces = 0.3 px, below the one-pixel noise CLAUDE.md names; and #5 at 0.43 and #3 at 0.98 sit on the wrong side of any cut that holds the others); the stem tip distance: right 2.80 and 3.69 sp, wrong 4.14, 4.12, 4.30 (a gap 3.69 to 4.12; but #5 is 3.75 and #3 4.74, and the cut has no meaning as an engraving rule: a head far from a stem tip is not more likely wrong). The lower's pair-rule quantity is the same story (right 0.62 and -0.27 against wrong 0.86, 0.93, 0.87 on a rule that applies only to pairs). Two right against five wrong cannot fix a cut: n is 2 on one side, every candidate gap is smaller than the measure's own error, and none rests on a convention. NO CUT EXISTS that separates number 2 from 1, 4 and 6 on a measured quantity with a gap on both sides.

So: the line-rim reading has no evidence off his pages (2 right of its 7 named moves, and one of those two, Clarinets p2 48, is his own page it was fitted to) and breaks judged cases (right -> wrong 5 heads), the one condition CLAUDE.md sets at 0. It should be taken out, leaving round 2 and the pair rule. Not done here (no product code touched). Numbers 3 and 5 are not stacks: they go to the stem-end rescue (a flag boxed as a head) and the tremolo reader (slashes boxed as heads), lanes of their own.

NOT DETERMINED: number 6's lower A (above). Replay scripts and slices: scratch only (not in the tree). The saved night records carry the OFF position rows; every "today" step is a record row, every other step the module's own decision on the re-rendered page raster.

## Round 6: line-rim removed; round 2 plus the pair rule, measured on the saved plates

**Cause and process lesson.** Round 5 showed the line-rim reading was a cut tuned on the
seven confirmed chords: on his six named chords it was 2 right and 5 wrong, and no cut separates
number 2 (a head that does need to move) from numbers 1, 4 and 6 (right today). A reading that
cannot tell the head it must move from the heads it must not touch is not a reading. Lesson: a
control built from the owner's real pixels (rule 7) caught what the seven could not, because the
seven were the cases the cut was fitted on. Removed: the line-rim reading, its stem-tip never and
the `refused` tip branch in gather. Kept, and said plainly: the pair rule (both heads move one step
together only when the lower's own ink also says one step lower; never the lower alone), and the
never-3 (a move on a box the record decides is not a notehead is undone in
`consequences._stacked_move_undone`; kept because round 2 alone moves the real-pixel tenor-clef
tile 3). The stem-tip never went with line-rim. What stays behind `OMR_STACKED_UPPER_SHARES_INK`
(default OFF) is round 2 plus the pair rule. Numbers 3 (flag boxed as a hollow head) and 5
(tremolo slashes boxed as black heads) are other lanes' faults and are not touched.

**Correction to the Round 5 table, row 6.** The owner corrected chord 6: lower C5, upper Eb5
("c and Eb"). The record reads Eb5 over C5 today, so it is right on both heads. Round 5's "lower C5
wrong / could not determine" is closed. `six_answers.json` carries the correction.

**Controls (real pixels, `seans_six.json/.npz`, can fail).** Numbers 1 and 4 (upper E5, F4; lower
Bb4, D4) and number 6 (Eb5 and C5) do not move; number 2 stays as today (Eb3, known wrong, listed,
not forced). Swapping the round-5 module back in fails 5 tests (the three controls, number 2, and
clarinets p2 bar 48). The seven confirmed chords' controls are kept. Test file: 38 passed.

**Measure (saved night records 20261213, flag OFF against ON).** The ON arm is a patched-slice
model of what GATHER files (gather's own stacked functions run over the saved position rows and
page rasters), replayed through ADJUDICATE to EXPORT with `lane_report.run_arm`; it is not a
detector gather. Litolff: all 16 pages. Brahms: pages 0, 1, 5, 6, 7, 10, 11, 12 only.
- His 7 chords: tiles 1, 2, 4, 6, 7, 8 move to his steps (uppers, and the pair lowers); tile 5
  (10/1/1/0/12) and the tenor-clef tile 3 are refused and stay as today. None goes right to wrong.
- Litolff replay: 15 rows moved, 3 refused. None of his six named chords moved.
- Brahms replay: 3 rows moved (6/1/3/2/26; the pair 11/0/10/9/18 and /24), 5 refused (including
  all three on page 1).
- Litolff exported file: hosts 11194 in both arms, gained 0, lost 0, 16 pitch/blue changes: 6 on his
  checked pages 2 and 3 (p2 Clarinets 45; p3 Oboes 53, 54, 55; p3 Bassoons 50, 53), 10 elsewhere
  (pages 5, 6, 9, 10, 11, 14). Bassoons p3 53 reads the right step; its flat stays wrong.
- Brahms exported file: hosts 6424 in both arms, 0 pitch/blue changes; the two MusicXML files are
  byte-identical on these pages.
- Bar truth compare, Litolff pages 2 and 3: pitch right to wrong 0, unwritten to wrong 0,
  wrong to right 5 (1 hidden, 2 in a marked bar, 2 blue); tie wrong to right 2, unwritten to right
  4; every other kind 0. Brahms page 1: right to wrong 0, unwritten to wrong 0, nothing changed.
- Judged score-file: Litolff right to wrong 0 (one other change: tie tile at 2/1/2/12, right
  before and after, half F4 to A4); Brahms right to wrong 0, other changes 0.
- Control line (both plates): same except one row (`glyph/14/0/9/2/2` Litolff, `glyph/1/0/0/1/12`
  Brahms) in both arms.

**Landing test, line by line.**
- None of his 7 + 48 goes right to wrong: held (the 7 replayed above; the 48-stack set shows no
  right-to-wrong in the exported-file diff on Litolff or Brahms).
- At least the 5 of 9 wrong stacks round 2 fixed stay fixed: 5 stay fixed.
- Six-chord controls hold, both heads of number 6: held.
- Bar truth right to wrong 0 and unwritten to wrong 0 (Litolff 2, 3; Brahms 1); judged right to
  wrong 0 on both plates: held.
- `check`: open=247 on this branch, open=247 on main: not above main.
- Flag OFF byte-identical to main on the exported Litolff file: see the follow-up line below
  (the main-tree arm was started last, after the Brahms arms; its first attempt failed on a missing
  `data/musical-terms` in my scratch copy and was restarted).

**Not run.** The full fast tier; any detector gather; the whole Brahms movement (8 pages only);
the flag-ON default path. The Brahms replay moved rows that changed nothing in the exported file;
I did not trace why (likely boxes the record does not export as notes).
Scratch: `/private/tmp/claude-501/s/939606582134/scratchpad/r6/`.

### Before landing (round 6, two light checks)

**(1) Byte identity: IDENTICAL.** `cmp` of the main-tree Litolff arm (`r6/out_main/litolff.off.musicxml`,
16 pages, same OFF slice) and this branch's flag-OFF arm (`r6/out_off/litolff.off.musicxml`): same
bytes (4,352,240 each). The first main-tree attempt failed on a missing `data/musical-terms` in my
scratch copy; it was restarted after linking the data and ran to the end.

**(2) The ten changed marks off his checked pages 2 and 3.** Page = the glyph page index in the
saved record; pitch names are the exported file's (`Ab5` = A flat 5). Nine of the ten are places
Sean has already named (his seven chords); the verdict on those is HIS, not mine. Only one is a mark
nobody has judged, and my own look at it is labelled mine.

| # | place (page/system/staff/cell, part, bar) | OFF -> ON | his tile | verdict |
|---|---|---|---|---|
| 1 | 5/1/0/8/7, P3, 138 | E5 plain -> D5 blue | tile 1 | RIGHT (his, upper step) |
| 2 | 6/0/2/1/6, P3, 146 | G5 plain -> F5 blue | tile 2 | RIGHT (his, pair) |
| 3 | 6/0/2/1/12, P3, 146 | E5 blue -> D5 blue | tile 2 | RIGHT (his, pair lower) |
| 4 | 9/1/1/9/1, P2, 271 | G5 plain -> F5 blue | tile 4 | RIGHT (his, pair) |
| 5 | 9/1/1/9/3, P2, 271 | Eb5 blue -> D5 blue | tile 4 | RIGHT (his, pair lower) |
| 6 | 10/1/1/3/1, P2, 291 | Ab5 blue -> G5 blue | tile 6 | RIGHT (his, pair) |
| 7 | 10/1/1/3/3, P2, 291 | F5 blue -> Eb5 blue | tile 6 | RIGHT (his, pair lower) |
| 8 | 11/1/3/2/0, P4, 323 | C4 plain -> Cb4 blue | tile 7 | step RIGHT (his); the written name is wrong because the file writes this bar in bass clef while he reads tenor (the page-wide clef claim at cell 1, another lane's fault) |
| 9 | 14/0/4/7/2, P5, 405 | G5 plain -> F5 blue | tile 8 | RIGHT (his, upper); his lower there is still a step high, untouched by this lane |
| 10 | 5/1/0/9/5, P3, 139 | E5 blue -> D5 plain | none | CANNOT TELL (mine) |

Count: 9 right by his answers (one of them, #8, with the written name wrong for the clef reason
above), 0 wrong, 1 cannot tell. My look at #10 (crop at 600 dpi, one flat in the key, a hollow
chord under a slur, bar 139): the upper head's ink runs from above the top line to below the second
line, which is more than one space, so the crop may hold two touching heads and I cannot say which
space the upper head is in; I do not call it. It is the one change in the ten that no judged answer
covers, and it also loses its blue mark (blue -> plain), which makes it worth one tile if a
question is wanted. This is my look, not Sean's.

**The sixth mark on his checked pages.** Bassoons p3 bar 53 (3/0/3/4/4): B3 plain -> Ab3 plain. The
step moves to the right letter (A) but the flat stays wrong, so it is a step wrong -> right that the
bar-truth comparator does not count; the five that count are Clarinets p2 45, Oboes p3 53, 54, 55
and Bassoons p3 50.
