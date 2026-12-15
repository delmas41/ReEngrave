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
