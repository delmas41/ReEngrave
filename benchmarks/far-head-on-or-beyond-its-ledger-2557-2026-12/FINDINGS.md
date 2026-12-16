# 2.557 — a far notehead ON its last ledger line or IN the space beyond it (STAGED GATHER). Built OFF; 4 of his 7, not landable as it stands.

## Cause and process lesson

**Cause.** The ledger walk did find the printed lines. On 6 of his 7 heads it found the line he names, and it is right
there in the rungs: tile 8 has rungs at ledgers 1, 2 and 3; tile 12 has ledgers 1, 2 and 3. The fault is the next
step. `ledger_grid.derive_note_first_step` → `find_note_line` / `find_note_line_on_ink` decides "through the middle"
or "at the edge" against the head's EXTENT, and on these heads that extent is off by about half a step:
- Five of the seven are Litolff flute chords above the staff (tiles 8, 10, 11, 12, 13): two heads a third apart,
  printed touching.
- On 8, 10 and 11 the head's own ink could not be read as one head (`head_ink_box`: `too_tall`), so the reader fell
  back to the detector BOX. That box sits on part of the head and part of its chord mate:
  - tile 11: the box is 0.3 sp low, and the ledger-2 rung is 0.316 sp from the box middle, just outside the
    0.30 sp "through the box middle" band;
  - tile 13: the box straddles both heads.
- On 12 and 13 the ink WAS "one head", but the extent is a sliver running from one head's middle into the other, so
  the line through the head counted as "at its staff-side edge".
- Tile 7 (a hollow half note) is the reverse case. Its box is 18 px wide against ink of about 30 px, so the head's
  own side, sticking out of the box, was read as a ledger stub "through the middle".
- Tile 6 is black and merged with an accidental and the dynamic. The line through it shows only as a 3-5 px stub on
  the left.

In a musician's words: on a hollow head the line it sits on is seen running across its hole. The reader never
looked at the hole. It looked at a box, or at an ink extent that two touching heads share.

**Process lesson.** "Same reason words for the 9 wrong as for the 50 right" (2.532) did not mean the record could not
separate them. It meant the record held no measure of the mark itself. The separating evidence was on the page: the
hole of a hollow head and where it touches a line. A trace should ask what a musician LOOKS AT (the hole, the stubs),
not only what the reader filed. Also: an ink-centre test (my first probe, `inktest.py`) got 5 of 7 but moved 14 of
the 50 right heads. That is 2.248's lesson again, on real pixels, and why the build only ADDS the missed line in one
direction.

## Step 0 table

Litolff, 600 dpi page raster. The reader was replayed from the 12-13 night slice with `r2_reread.py` (2.312). Control:
it reproduces the record on all 8 heads, and on 338 of 344 far jobs on p2-p3; the 6 that differ are abstention words
and 3 positions on other heads.

pos = staff position, 0 = top line, +1 per step down. "rungs" are the walk's printed lines, as positions.

| tile | glyph | Sean | file | rungs (pos) | box pos (mid) | ink | reader's line, test | what decided it (function) | stubs at the line he names (left / right of box, px) |
|---|---|---|---|---|---|---|---|---|---|
| 6 | 2/0/2/1/10 | A3 (12), ON ledger 2 below | Bb3 (11) | 10.05 only | 10.10-13.43 (11.76) | not one head, too_tall 2.56 sp (accidental + dynamic merged) | ledger 1 at the box's staff-side edge → space | `find_note_line` `staff_side_edge` (box). Ledger 2 is not among the rungs | ledger 2 at about 768: only a 3-5 px widening left, 1-2 right (barely in the raster) |
| 7 | 2/0/8/15/0 | Bb3 (11), space beyond ledger 1 | C4 (10) | none | 9.92-11.64 (10.78) | not one head, too_wide (box 18 px, ink about 30) | a jut "through the middle" → ON ledger 1 | `find_note_line` → `_jut_from_head_ink` (the head's own side outside a narrow box) | ledger 1 at rows 1659-1663, at the head's TOP edge (run 2360-2393) |
| 8 | 2/1/0/11/9 | C6 (-4), ON ledger 2 | Bb5 (-3) | -2.54, -4.87, -7.19 | -5.43..-2.92 (-4.18) | too_tall (hollow stack) | ledger 1 at the box edge → space | `find_note_line` `staff_side_edge` (box) | ledger 2: 4 / 5; a hole touches it |
| 10 | 3/0/0/2/4 | F6 (-7), space beyond ledger 3 | Eb6 (-6) | -2.62, -4.30, -6.75 | -8.88..-6.09 (-7.48), chord_split | too_tall (two black heads, D6+F6, merged) | ledger 3 "through_the_head" → ON | `find_note_line` → `through_head_on_rung_evidence` (box from `_chord_split`) | ledger 3: 3 / 5, at the TOP head's lower edge |
| 11 | 3/0/0/4/8 | C6 (-4), ON ledger 2 | Bb5 (-3) | -2.05, -4.39, -6.72 | -4.64..-2.86 (-3.75) | too_tall (hollow stack) | no line in the box band (ledger 2 0.316 sp off the box middle, band 0.30) → hidden-ledger look → ledger 1 → space | `find_note_line` + `hidden_ledger_row` / `ledger_jut_on_row` | ledger 2: 6 / 4; the hole below it touches it |
| 12 | 3/0/0/5/6 | Eb6 (-6), ON ledger 3 | D6 (-5) | -2.05, -4.35, -6.78 | -8.19..-5.99 (-7.09) | "one head" but -7.36..-4.80: from the upper head's middle into the lower head | ledger 2 at the ink's staff-side edge → space | `find_note_line_on_ink` `ink:rung_at_the_staff_side_edge` | ledger 3: 5 / 10; the hole touches it |
| 13 | 3/0/0/6/2 | Eb6 (-6), ON ledger 3 (top of two) | D6 (-5) | -1.85, -4.40, -6.44 | -6.57..-4.08 (-5.33), straddles both heads | "one head", 0.64 sp sliver between the heads | ledger 2 at the ink edge → space | `find_note_line_on_ink` `ink:rung_at_the_staff_side_edge` | ledger 3: 6 / 7; the hole touches it |
| 5 | 2/0/0/1/1 | F6 (-7) | F6 (-7), right | -1.52 .. -6.54 | -8.89..-6.40 | too_tall | ledger 3 at the box edge → space | `find_note_line` `staff_side_edge` | black head; no hole |

**What tells ON from BEYOND on the page, in a musician's words.** A head ON a line has the line through its middle,
and on a hollow head that line runs across the hole. In Litolff's slanted heads the hole is cut so that its white
touches the line. A head IN the space beyond has the line at its inner edge: its hole is clear of the line, with the
head's own wall between them. On a black head only the stubs show, and where two black heads touch (tile 10) the
stubs at the line between them stand at one head's edge and the other's edge at once.

**(b) Size**, `holetest.py` / `model_on.py` on the replayed reader:
- Litolff, whole movement (all 16 pages; 4310 far jobs, 2183 with a position, replay reproduces 4211): 820 heads
  written in the space beyond a line. On 13 of them, a hole inside the head's box is cut by the next printed line
  out. On 1 more, the box holds both a cut hole and a clear one.
- So 14 ≥ 8 and the STOP gate does not fire on the count.
- Brahms: NOT MEASURED. The 8-page replay (pages 0, 1, 5, 6, 7, 10, 11, 12) was started and sat in state T (suspended
  by the throttle) for the rest of the lane. It was not killed.
- My look at the 8 changes off his pages (`2557-sheets/zoom_lit.png`, mine, not Sean's): 6 look like hollow chord
  heads with the line across the hole (ON, as the rule says). On 2 (p5 2/0... bass staff `glyph/5/0/8/15/5`, and
  `glyph/15/0/0/1/3`) I cannot tell at this resolution. None is plainly wrong by my look.

**(c) Against what is known.** Of the 50 heads where the ledger reading is right against the box (2.532's table), the
built rule moves **0**.
- My first two probes would have moved 14 (ink centre) and 2 (holes in both directions).
- The 2: `glyph/2/1/7/11/2` (C6 on ledger 2, with a chord mate's clear hole below it) and `glyph/3/1/2/14/6` (a mate's
  hole touching ledger 1).
- That is why the rule only acts where the reader has the SPACE and the hole is cut by the NEXT line out. It never
  takes a counted line away.

**Gate.**
- The line through the head is in the raster on 8, 11, 12 and 13. On 6 it is barely there (a few px of stub): that
  one head is near "worn away".
- The count (14) is over 8.
- The fault is in `ledger_grid.find_note_line` / `find_note_line_on_ink` / `head_ink_box`. These are not fenced:
  2.516's `stacked_upper` acts inside the staff only ("never outside the staff"). Not stopped.

## What was built (flag `OMR_FAR_HEAD_ON_OR_BEYOND_ITS_LEDGER`, default OFF)

The changes are in `tools/omr/annotate/ledger_grid.py`:
- `hole_cut_by_the_next_line`, with `_head_holes` and `_line_rows_at`;
- a hook in `derive_note_first_step`, after the note's line is found and before the count. It is GATHER, where the
  ledger count is filed.

The rule, as a musician says it: count the ledger lines from the staff out to the head. A hollow head whose hole is
cut by the next printed line out is ON that line.
- Where the reader has the head in the space beyond line k, and the next line out (a rung the walk found, one pitch
  further) runs across a hole inside this head's box, the head is ON line k+1.
- `count_ledgers_between` then counts the chain as before. A chain that does not fit still refuses.
- Where the box holds both a cut hole and a clear hole in the space, the head is not placed. The reason word
  `on_or_beyond_both_fit (... a hole cut by the line ±n px, a hole clear of it ±n px)` names both steps and the
  signed margins, and the head is written blue by today's unread-far-head path.
- Numbers beside the rule: touching = within 1 px of the line's rows (`HOLE_TOUCH_PX`).
- The hole must lie inside the box's rows ±0.15 sp and within half a space of its centre column. A hole is at most
  0.8 sp tall and at least 0.15 sp wide.
- The row `ledger_reason` carries `the_next_line_through_its_hole`; the hole detail is on the note-first dict.

**Nevers:**
- never a line the walk did not find;
- never another staff's line or an arc's ink (`not_ledger`, 2.240);
- never a hole outside this head's box (a chord mate's);
- never a black head (no hole: the reading stands);
- never from the box or the ink centre;
- never takes a counted line away (only adds the missed line through the head);
- never the lower head of an in-staff stacked pair (it acts only on far heads).

**Not built:** tiles 6, 7 and 10.
- 10 is two touching black heads. The stubs stand at both heads' edges; I found no ink test that separates it
  without the box.
- 7 is the reverse direction. A clear hole near a line is a chord mate's as often as this head's (the two right heads
  above), and its hole is open in the binarised raster anyway.
- 6's line is barely printed.

## Controls (real pixels, rule 7)

`tools/omr/tests/test_far_head_on_or_beyond_2_557.py` with `fixtures/far_head_on_or_beyond_2_557/cases.{json,npz}`
holds 18 heads cut from the page raster, with the exact inputs GATHER gave `derive_note_first_step` (captured by a
spy, cut by `scripts/build_fixture.py`). Every case is replayed OFF (it must read as today: the control that can fail)
and ON:
- his 8, 11, 12 and 13 must read his note;
- tile 5 is unmoved;
- tiles 6, 7 and 10 are unchanged (recorded as not reached);
- 10 heads right today by bar truth are unmoved: above and below the staff, treble and alto; two of them carry a
  chord mate's hole that a looser rule moved.

Result: 37 passed; with the two older test files of this function, 58 passed.

Not met:
- No Brahms control (the Brahms replay never ran).
- No head under a slur was picked.
- `judged_claims` takes ink-kind claims, not pitches, so the eight answers are not registered there. They are
  replayed in this test file instead.

## Measure

Reader level, Litolff p2-p3, with the flag ON in the real reader (`r2_reread.py`, the same inputs as the record): 6
placements change, and nothing else moves:
- his 8, 11, 12 and 13 → his notes (wrong → right);
- `glyph/2/1/0/10/8`: bar 44 is unread today, and the head goes to C6, which is the bar truth's C6;
- `glyph/3/0/0/4/7`: a second box on bar 53's top head goes to Eb6, the bar truth's Eb6 (the written Eb6 comes from
  another box today).

Bar truth on his pages: right → wrong 0. Not checked: 0.

Whole Litolff (a model of what GATHER would file: the built function applied to the replayed reader's own line,
`not_ledger` not replayed): 13 move and 1 is both-fit (list in `data/litwhole_on_model.json`).

Brahms: not run (above).

NOT RUN:
- the whole-movement export OFF/ON;
- `bar_truth compare` on exported files;
- `judged score-file`.

The ON arm would have to be a patched record (the change is GATHER) re-adjudicated and exported. That did not fit in
the lane's time with the machine throttled.

Sheet of the changed heads off his pages: 8, not 12 (Litolff has only 8; Brahms not run).
`~/Desktop/ReEngrave-manager-briefs/2026-12-14/2557-sheets/sheet_lit.png` (print, the staff's opening clef and key
beside each head, a thin orange box at the head's box, numbered), key `sheet_lit_key.txt`. The 3x zoom is
`zoom_lit.png`. For the manager, not Sean.

## Landing test, line by line

- At least 6 of his 7 read as he placed them: **NOT MET**, 4 of 7 (8, 11, 12, 13).
- Tile 5 unmoved: **MET** (real-pixel control and replay).
- No far head right today on his pages moved wrong (bar truth right → wrong 0, unwritten → wrong 0): **MET at reader
  level**, p2-p3 replay: 0 right moved, and the 1 unread one goes to the truth's note. Not run on exported files or on
  Brahms p1.
- Judged right → wrong 0: **NOT RUN**.
- 12 on the sheet, none plainly wrong by my look: **PARTLY**. 8 heads (all there are on Litolff), none plainly wrong by
  my look, 2 I cannot tell.
- `check` not above main: **NOT RUN**.
- Flag OFF byte-identical to main on one exported page: **NOT RUN**. By construction the OFF path calls nothing new and
  adds no key, and the 37 OFF/ON fixture tests reproduce today's readings.

## Branch

`origin/lane-2.557` (sha in the push line).

## Not run

- No gather, no page read, no OCR.
- The Brahms whole-movement replay was started and stayed suspended (state T), not killed.
- No whole-movement export OFF/ON, no `bar_truth compare` on files, no `judged score-file`, no `staged.check`, no fast
  tier, no flag-OFF byte-identity export.
- No Brahms or slur control.
- Nothing was put to Sean.
