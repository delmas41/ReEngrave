# 2.480 -- why a short Litolff read has no page shape (trace only; nothing built)

STAGED GATHER (`far_head_reader.FarHeadPage`, `gather.FarHeadState`). Branch `lane-2.480`, tree 78a4758cc. Reads: Litolff p2+p3 and p2+p16,
detector cache + master cell map, 0 "worker silent for" in the read that is scored.

## Cause and process lesson
The brief's cause (the pool "never reaches 8") is half right and one level too high. The pool is starved because the clean-head test
(`measure_clean_head`) refuses almost every Litolff head on ONE number: `AREA_SP2 = (0.7, 1.45)`. Litolff p2's clean-looking on-line heads
measure 1.47-1.66 sp2 (long axis 1.5-1.7, inside the 1.0-1.8 gate); p16's measure 1.40-1.66 and only the 9 under 1.45 count. The cut sits in
the middle of Litolff's own head sizes. Lesson: the 8 is not the gate; a cut-off tuned on another population (rule 7) starves the pool
and, worse, biases it to the thinnest heads of the plate.
Also: p2 prints heavier than p16 (staff-line thickness 3 px vs 2), so a shape pooled from other pages is not p2's own.

## Step 0 numbers
1. Clean on-line heads per page (this tree): p2: 187 filled on-line heads -> 27 isolated -> 16 pass the symbol gate -> 0 pass the head test
   (15 `area`, 1 `not_oval`). p3: 87 -> 22 -> 15 -> 5. p16: 259 -> 79 -> 63 -> 9. From the night's `shape_source`: pages 1-7 together hold 9
   (all released at page 7), p8 +1, p9 0, p10 +1, p11 +1, p12 +3, p13 0, p14 +2, p15 +3. Pool n=9 at page 7, 20 at page 15; p16 reads on its own n=9.
   p2+p3 = 5 < 8, so a 2-page read abstains (`no_page_shape` 199 on p2 + 98 on p3 of the 2-page read; 0 observed).
   With the area ceiling at 1.75 (a probe, not a proposal): p2 would hold 15, p16 46; p2's shape long 1.65 / short 1.20 / tilt 45 deg
   against p16's 1.56-1.59 / 1.17-1.19 / 39-40 deg.
2. Whole movement: NO page abstains `no_page_shape` on either plate (night 20261213: Litolff pages 1-16 all read, pages 1-7 held until the pool
   reached 9 and then read with the same pool; Brahms every page reads on its OWN shape, n 12-129, so a Brahms 1-page read fires). So no product
   loss from the abstention. But the plate's shape is a median of 9-20 heads taken from the thin tail (area < 1.45) of pages other than the one read,
   and p2's own heavier heads differ from it (probe above). Whether that is right or wrong has no judge yet.
3. What the fallback writes (2-page read p2+p3, OFF): 297 far heads abstained `no_page_shape`; `OMR_FARHEAD_UNREAD_GUESSED` (default ON since
   2026-11-02, `consequences.restate_pitch`) already writes the box-centre step BLUE with box/ink candidates: 168 + 1 written blue by
   their own key; 2 written PLAIN (verdict reason `position_and_clef_change`, the clef-change branch has no far guess: glyph/2/1/3/3/1 and
   glyph/2/1/3/9/1); the rest are not written under their own key (re-owned, twin, bar held out; not traced further).
   Sean's bars, pitch: p2 night 36 wrong (hidden 19, in a marked bar 8, blue 9) vs the 2-page read 62 (hidden 17, marked 5, blue 40);
   p3 night 36 (23/5/8) vs 60 (25/5/30). The "28 extra wrong pitches" are blue, not hidden: hidden wrong pitch on p2+p3 is 42 in both.

## What was not built, and why
(a) CONNECT cannot be met inside the brief: p2+p3 hold 5 clean heads under today's test; reaching 8 means changing the test (the area
ceiling) -- a cut-off, which changes the plate's shape and so every far head's position on pages that fired in the night (landing test 2 fails
by design) and needs both sides measured on Sean's bars first. (b) NEVER is already true except the two clef-change cases above (fix is in
`consequences.py`, outside the lane's fence).
Open question for the manager, one musician's sentence: is a Litolff head of 1.5 sp2 a clean head? (The crops are in the p2 dump; a tile of 12
p2 heads at 1.47-1.66 would settle it.)
