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

# Round 2 (2026-12-14): both sides of the cut on Sean's bars, then the build (flag OFF `OMR_FARHEAD_CLEAN_HEAD_BY_PAGE`)

## Step 1 -- area (sp2) of every isolated on-line filled head that passes the symbol gate (`step1_areas.py`; tree = main 41c7ce023 + this lane)
A head is CONFIRMED ONE NOTE when Sean's bar truth holds, at the written note's beat on that staff, exactly one pitch and it is the written one.
| page | class | n | min / q1 / median / q3 / max | at or under 1.45 |
|---|---|---|---|---|
| Litolff p2 | single (truth) | 10 | 1.47 / 1.50 / 1.54 / 1.57 / 1.64 | 0 |
| Litolff p2 | chord, members not a second (truth) | 6 | 1.49 / 1.58 / 1.59 / 1.60 / 1.65 | 0 |
| Litolff p3 | single (truth) | 13 | 1.35 / 1.45 / 1.46 / 1.54 / 1.56 | 5 |
| Litolff p3 | truth has no note at that beat | 1 | 1.52 | 0 |
| Brahms p1 | single (truth) | 88 | 1.25 / 1.31 / 1.33 / 1.36 / 1.44 | 88 |
| Brahms p1 | chord, not a second (truth) | 11 | 1.33 / 1.36 / 1.40 / 1.44 / 1.50 | 9 |
| Brahms p1 | no truth bar | 29 | 1.24 / 1.27 / 1.29 / 1.33 / 1.37 | 29 |
Population check, NOT judged: Litolff p16 62 heads 1.34-2.10 (46 pass every other test, median 1.49; the two above 1.8, 1.86 and 2.10, are fused ink and
already fail the oval test); Brahms p4 67 heads 1.22 / 1.27 / 1.31 / 1.35 / 1.44. NO ink that Sean's truth names a chord of a second, a head with its
accidental or a stem blob reaches the area test on his pages: they fail isolation, the symbol gate or the oval test first, so the truth pages hold
no not-one-head ink above 1.45 to keep out (the keep-out side is p16's two fused blobs, not judged). The sides do not overlap: judged singles end at
1.65 (every Litolff page), fused ink starts at 1.86. 1.45 falls inside Litolff's singles (p2: none of its 16 at or under it; p3: 8 of 13 above it) and just
above Brahms' (1.44 max): the constant was tuned on Brahms.
The rule, as a musician says it: a clean head is one oval of ink alone on its line, about the size of the page's other such heads; never two heads
touching, never a head joined to its accidental or a stem. The number beside it: 1.15 times the median area of the page's own heads that pass every
other test (needs 8 of them, the same 8). Singles sit within +8% of that median on every judged page; fused ink at +22% or more. Used only where the
constant leaves a page with fewer than 8, so a page it already serves (every Brahms page, Litolff p16) is bit-identical (checked on the dumps).

## Step 3 -- Litolff p2+p3 with pages 1 and 16 as context, OFF vs ON (`bar_truth compare`, traced export)
- pitch, p2 / p3, OFF -> ON: wrong 34 -> 34 (hidden 16, marked 8, blue 10 both) / 37 -> 37 (22/5/10 both); right 474 -> 474 / 344 -> 344; unread 23 / 9 both.
  right->wrong 0, wrong->right 0, unwritten->wrong 0, right->gone 0, on EVERY kind of the bars (all 13 kinds 0). Far heads only: no far head's pitch moved.
- `far_head_ledger_position` readings: p2 100 -> 99, p3 72 -> 73, p1 19 -> 19, p16 175 -> 175 (night: p2 98, p3 73). Of the 346 far heads of p2+p3,
  2 differ: glyph/2/1/8/12/1 (-2 -> abstained) and glyph/3/0/1/4/13 (abstained -> -2). Shape source: OFF "document pool n=14" on p1-p3, ON "page n=15" (p2) and
  "page n=13" (p3). So the page's own shape places his far heads as well as the pooled one, not better: identical on his bars.
- p2+p3 ALONE, ON vs the ON context read: far-head positions 346 heads, 0 differ (99 and 73 readings, shape "page n=15" / "page n=13"). Before (OFF, p2+p3
  alone, same read before the merge): 0 readings, 297 abstained, pitch wrong p2 62 / p3 60 (blue 40 / 30); ON alone: wrong 34 / 42 (blue 10 / 9).
  So the short read now matches the context read on far heads exactly. The pitch count is NOT within 3: p3 42 vs 37 (p2+p3 76 vs 71). Those 5 are not far
  positions (0 differ): the alone read has no page-1 meter/key and had one OCR timeout ("worker silent for 20.0s", 1 line; the OFF context read also had one,
  the ON context read none): 16 items move, onsets shifted by a whole rest (Flutes 71-74, Clarinets 69 write a rest), 1 of them a far head written at the wrong beat.
- Judged right->wrong, Litolff, OFF vs ON context records: 0 of 277 scored. Brahms p1 OFF vs ON: no read run; by construction the flag is silent where the
  constant already gives 8 or more clean heads (Brahms p1 129, p4 67, Litolff p16 9: shape and samples identical flag on and off on the dumps).
- Not far-head, for a later lane (clef-change branch of `consequences.restate_pitch`, written PLAIN at the box position): glyph/2/1/3/3/1 is a black head just
  above the top line of a staff between an alto clef and a bass clef, under a slur, stem down; glyph/2/1/3/9/1 is a black head just above the top line, sitting
  under an sf mark in a bar of a staff where the clef is not in the crop.
