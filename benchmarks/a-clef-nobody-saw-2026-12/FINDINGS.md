# 2.481 — a clef nobody saw is a guess: BUILT, flag `OMR_CLEF_UNSEEN_GUESS` OFF. Landing test PASSES (one line by replay).

Manager-written from the lane report of 2026-12-13. Branch `lane-2.481` b1ae25b7f. Manager checked: the branch changes
`adjudicators/clef.py` (+42), `export.py` (+30), `lilypond.py` (+15), one test file and its data; the flag reads default off; its tests
pass; `novello_on_ly_p1.png` seen -- the clefs are drawn blue with a blue "clef" over the first bar.

## Cause and lesson
- The instrument's usual clef was meant as a tie-break, but `W_INSTRUMENT` (1.0) EQUALS `MARGIN_FLOOR` (1.0): alone, against no
  rival, it clears the floor and DECIDES. In September identity abstained on nearly every scanned staff, so the term never spoke;
  once identity began deciding, the name began deciding staves the page reader had missed.
- **Lesson:** a prior weighted at the floor is a decision rule. Check a prior's weight against the floor whenever its input starts arriving.
- Sean, told the plan: *"But we should have no problem finding the clef...."* -- the table below says why each was not found.

## Step 0 (STAGED; "right" = matches the print, the lane's look at crops)
| plate | staves | clef mark read | no mark (instr / instr+fit / fit) | no-mark right / wrong | notes under (under wrong) | INFER fills (notes) |
|---|---|---|---|---|---|---|
| Litolff | 331 | 328 | 3 (1/2/0) | 3 / 0 | 157 (0) | 0 |
| Brahms | 691 | 688 | 3 (1/2/0) | 3 / 0 | 81 (0) | 0 |
| Novello | 68 | 0 | 20 (13/4/3) | 17 / 3 | 166 (46) | 40 (172) |
| Simrock | 180 | 82 | 20 (14/4/2) | 12 / 8 | 383 (294) | 74 (2568) |
| Tchaikovsky | 62 | 42 | 8 (5/3/0) | 8 / 0 | 83 (0) | 1 (5) |
Wrong today, written plain: Novello p4 st4 (bassoon) and st8 (trombones) print C clefs, written bass; Novello p7 st3 prints treble,
written tenor (key fit alone); Simrock p4 st7 prints a C clef, written bass; Simrock p7 s0 st8/12/13/14 and p8 s1 st1/2/14 (broken
staff lines; the part names themselves are wrong there).

## Why no clef mark was read (54 no-mark clefs)
- Read WITH ITS KIND and filed as a change in cell 1 (the grid stub, 2.479): Novello 15, Simrock 11. Cell 0's verdict rests on the name
  alone -- A CLEF THAT WAS SEEN IS OUTRANKED BY THE NAME. Not built here (outside the fence); the grid fix removes the case at its source.
  Novello p4 st8: the C clef was read (as alto) in cell 1 and governs 22 notes; the name's bass governs 6. st4: the reader refused
  the C clef in cell 1 (`no_bowls`); 40 notes under the wrong bass.
- Broken staff extents (2.479): Simrock 8.
- The clef reader refused, in the shifted cell 1: Novello 4 (`no_bowls`, `f_body_below_read` x3), Simrock 1 (`c_no_bar_and_bowls`).
- Litolff 3, Brahms 3: the page-wide clef reader refused a clef printed at cell 0 (`f_read_near_its_cut`, `read_near_its_cuts`,
  `no_clef_shape:g_no_ink_past_the_staff`), mostly the bottom staff or merged ink.
- No candidate ever gathered: Novello 1 (p4 st15); Tchaikovsky 8 -- the page-wide pass filed nothing on 13 of 15 staves of p2 s0
  though every clef is clearly printed. NOT TRACED.
- No line in these records prints no clef at its start.
- THE NET ONCE THE GRID IS RIGHT: about 20 of 54 remain (Litolff 3, Brahms 3, Novello ~5, Simrock 1, Tchaikovsky 8).

## Built
`adjudicate_clef` files the reason `no_clef_mark_read` on a DECIDED verdict whose every term is a prior (`instrument`,
`keysig_slot_fit`), with what it rests on; same value, margin, candidates. EXPORT colours the `<clef>` blue and puts a blue "clef" over
the first bar of every line the guess governs (MusicXML and LilyPond). Downstream reads only the clef's value, so nothing else moves.
Ours, not yet Sean's: the key-fit-alone case.

## Landing test
1. No clef VALUE or pitch change, OFF vs ON: PASS. Litolff re-adjudicated whole, 0 changes. Brahms whole was too big to re-adjudicate
   beside the night's gather (Litolff alone peaked at 17 GB): the clef decision replayed over all 691 Brahms staves (691 reproduce
   the night, 0 changes) + the full pipeline on the frozen sample (the only change is one added word).
2. Every clef that turns blue listed: PASS. Litolff p5 s0 st0 (treble, instrument + fit), p13 s1 st3 (bass, instrument + fit), p15 s0
   st3 (bass, instrument); Brahms p8 s0 st10 (bass, instrument + fit), p11 s1 st13 (bass, instrument), p21 s0 st10 (bass,
   instrument + fit). All six match the print (the lane's look).
3. Held-out: PASS. Novello 20, Simrock 20, Tchaikovsky 8 turn blue; Novello p4 st4 and st8 are blue.
4. Judged right->wrong 0 both plates; bar truth right->wrong 0; `staged.check` 251: PASS. 8 new + 670 existing tests pass.

## Not done / for Sean
The NOTES under a guessed clef are not blue (Litolff 157, Brahms 81, all under clefs that match the print; held-out: 632, of which
340 under a wrong clef). `fill_clef_gap`'s clef SIGNS are still plain (its notes are blue). Tchaikovsky p2 s0 not traced.
Crops: lane worktree `agent-a49f50761bde60b75/out/print/2481/`.
