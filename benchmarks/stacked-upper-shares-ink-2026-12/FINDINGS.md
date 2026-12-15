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
