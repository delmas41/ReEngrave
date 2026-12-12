# ROADMAP 2.430: the staff line is a mark -- what the eraser loses and fuses (STUDY, read-only; STAGED GATHER)

Branch `lane-2.430` (7f2119cc8), read on main 238dcd6ee. Pages Litolff 4, 10 + Brahms 4, 5, 20261210-night records. Written by the manager from the
lane's final report (the lane's hook refused this file; precedent 2.276, 2.421, 2.426, 2.428). Scripts `dev/`; print-only crops `out/print/2430/bc1-5.png`.
Sean asked: *"What are we missing on the beam vs staff line work? There has to be a better way."*

## Cause and process lesson
Nothing claims the staff line: the frozen cell eraser removes it first, and six readers on main re-derive it from what the eraser left
(`gather`, `header_ink` and `letter_look` `erase_staff_lines`; the `beam_ink` line functions; `page_strokes` line labels;
`stroke_map._restored_thickness`), plus 2.429's on its branch. Lesson: a count of re-derivations measures a missing claim, not a hard mark. By the
exported file the eraser costs almost nothing today -- the case for claiming the line first is architecture, not file gain.

## One line model (ours)
Per line, at every x, measured on the raw page, seeded from the cells' own line fits. Bare columns within 1 px of it: Litolff 99.8%, Brahms 97-98%.
The page-level line y is off by up to half a space at page edges; a first model seeded from it inflated "lost" ink ~8x on L4.

## LOST (ink beyond the line taken by the eraser)
Litolff 0.31% of erased ink, Brahms 0.73%. Mostly thin slur/tie pieces (L 89, B 283); heads L 16 / B 31; clefs L 6 / B 56; flats or keys L 3 / B 36;
beams L 2 / B 0. Cost: 37 of 48 heads that lost ink are decided; at most 3 refusals could be the eraser's (not verified); all 25 rests decided; 2.429's
31 recovered tails changed nothing in the file. Litolff's crushed flats (2.428) are not the eraser's (0 flat pieces lost on L4). Arc ends stopping on a
line with only line-thick ink running on: L 88, B 61 -- an upper bound (of 8 looked at, 2 were real tails).

## FUSED (line ink left in the canvas)
24% of Litolff's and 15% of Brahms's line ink stays, almost all inside crossing marks (right by Sean 12-01); the line kept alone only 44 / 15 times.
Beams along a line: L 146, B 39 stretches; 74 / 14 hang or stand on the line, adding its thickness (L 11 + 5 px, ~1.45 beams). `beam_ink` already takes
the line out: a line in the stack does not raise narrowed stem readings (L4 38% vs 60% without, L10 34 vs 70, B4 78 vs 85, B5 65 vs 75). Exception: B4
"open" readings 123 with a line vs 46 without; the 2 cropped were head ends, not shown to be the line's.

## Does one line model tell line from mark by "ink beyond the line at this x"?
- Yes: every lost piece, heads, rests, clefs, flats; one beam over a line; two beams with the line between (L 7); beams with >= 0.85 of a beam beyond
  the line (L 40, B 2).
- Only with the page's beam thickness: a beam overlapping vs touching the line (L 34, B 12, bc3); one thick beam vs two (L 21, B 3, bc4).
- Never by thickness: a tail lying IN a line (0-1 px excess, bc1/bc2) -- only the curve's path shows it. Path inferred under long beams: 27 of 146 L,
  28 of 39 B stretches (bc5).

## Proposed order (each step its own flag, built OFF)
S1 a page-wide line claim, first in CLAIM_ORDER (line-only ink; shared rows stay the crossing mark's). S2 `beam_ink` reads band ink from the raw page
minus that claim and claims its beams (retires `staff_line_rows`, `staff_line_thickness`, `restore_on_lines`, the line half of `_thicker_than_line`).
S3 `STAFF_LINE_BIT` labels from S1. S4 the three `erase_staff_lines` use S1's band. S5 `page_arcs` tails follow the curve over S1's band. S6 last: the page
canvas from the raw page minus S1 (moves every reader's input; print each reader's thresholds first, 2.206 s6). File gain measured ~0; it removes a
re-derivation per reader and gives later readers a beam claim to ask.

## Question that would settle two boundaries (not yet asked; needs a tile, bc3)
"Here a beam lies along the bottom staff line. Is the line part of the beam's own thickness, or is the beam printed just under it, touching it?"
page-facts (2.419) holds "where a beam lies ON a staff line, the ink thicker than the line is the beam's"; it does not say how engravers place a beam
against a line (sit / straddle / hang), which decides the overlap and one-vs-two cases above.

## Not verified
No pipeline run (costs by verdicts, not counterfactual); kinds are box-overlap guesses (some Brahms sharps filed as flats); the 0.4 sp bare cut and
3 sp window are ours; 4 pages only.
