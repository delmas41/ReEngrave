# 2.476 — a mark whose ink is joined to a barline or to the mark beside it: how many, and what they cost (read-only census)

Manager-written from the lane report of 2026-12-13. Branch `lane-2.476` 52d68dbd6; scripts beside this file. Every count is the lane's
(OURS) unless marked; 19 sampled pages, 20261213-night records and the page rasters; no gather.

## Cause and lesson
- The manager's hypothesis ("ink joined to a barline is a general upstream cause", from 2.472 and 2.473 on one day) is NOT borne out:
  barline-joined losses are 3 notes and 1 clef (the 24 notes 2.472 fixes). Two different joins were being called one. The larger kind
  is two signs, or a sign and a letter such as "ff", in one piece with no barline involved.
- The barline's CLAIMED ink separates neither kind: the claim is only the rule's own width, and in every barline case probed the join
  runs through a ragged shoulder outside it.
- **Lesson:** a claim stops a mark only if it covers the ink that joins -- measure the join before building a "stop at claimed ink" rule.
  And the ten-minute count before a lane did its job here: no build was opened on the manager's guess.

## Population (351 boxed marks within the barline claim's reach; Litolff / Brahms)
accidental 77 / 35; notehead 79 / 26; clef 6 / 8; rest 6 / 4; dot 2 / 0; dynamic 65 / 41; meter 0 / 2. Direct contact (2 px or less):
accidentals 43 / 17, noteheads 58 / 19. Most are ordinary marks printed right after a barline and read correctly. 1414 mark pairs share
ink locally and 953 more are overlapping boxes -- noisy lists.

## Losses (notes wrongly exported, or never boxed and written plain)
- Barline-joined sign: Brahms p12 b217 natural written B#; Brahms p19 b365 natural and sharp unboxed; Litolff p3 b54 flat unboxed. 3 notes,
  all in Sean's judged bars: CHECKED WRONG against his truth.
- Clef joined to the rule: Brahms p22 bass clef read treble, 24 notes (2.472). In the page raster the clef is a SEPARATE piece; the join
  exists only inside the clef reader, which cuts staff lines thinner than the scanned line.
- Two signs merged, no barline: 2.473's tiles 3 (natural with "ff"), 8 / 9 (two naturals), 10 / 11 (natural over sharp), plus four of
  2.467's second sheet. About 11 notes; wrong by Sean's bar truth for the bar; cause attributed by look, no counterfactual. 2.473's owner
  round (`OMR_SIGN_COLUMN`, OFF) already repairs tiles 3, 10, 11 downstream.
- Not joins: tiles 1, 2, 5, 6 and two of the second sheet are isolated marks (owner reach or detection).
- NOT CHECKED per note: 48 accidentals joined to a barline or neighbour on truth pages, 16 in bars whose pitch set differs from Sean's
  (bar level only; many are one merged glyph counted several times). 62 unwritten heads and rests joined to the barline claim (2.462 judged
  those not a barline-claim loss; not reopened).

## Mechanism counts
Barline-joined accidentals: 88 end at the claim edge, 24 have a ragged run beyond 0.3 sp (the three real losses are among the 24). Clefs
12 / 2, rests 9 / 1, dots 1 / 1. Merged sign pairs: 68 share a piece; 44 have a narrow neck (under 0.6 of the thicker sign); tiles 8 and
9 both have a visible waist.

## p4 b65 (tile 1 of Sean's 12)
Not a barline case (about 186 px from the barline). Three page strokes (two blobs and a 2.38 sp vertical): the natural's bowl is split in
two by line-erase residue, so `read_type`'s stagger-and-bowl test cannot name a natural, and a cluster whose kind it cannot name is
counted, not claimed. Which refusal counter fired was not confirmed.

## Stop rule
Barline-specific build: NOT justified (3 notes + 1 clef already fixed). Merged signs: about 14 notes in 12 bars -- over 10 only when the
two kinds are added, so no build is opened now. If one is opened later it is a WAIST CUT at GATHER (after the barline claim, before the
accidental reader), worded: "two printed signs are separated where the ink between them is a thin neck; never where one sign's own stroke
would be cut; a sign that touches the rule keeps the shared ink (Sean 2026-12-01)", with `read_type` on each cut piece as the control,
tested first on tiles 8, 9, 10, 11 -- and it needs Sean's view on tiles first.

Sheets in the lane worktree `agent-ac999d0794f248eb5/out/print/2476-*/`. Not done: no tiles to Sean; most sheets not viewed by the lane
(1 of 16 `acc_` tiles, 8 of 16 `accw`, 18 of 62 `unw`); no per-note pitch matching; Brahms p11 and p22 not in the slices.
