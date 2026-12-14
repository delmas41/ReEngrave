# 2.506 -- the SAME production detector shown a stacked hollow chord larger: STOPPED (chord half fails by a wide margin)

Branch `lane-2.506`. STAGED GATHER detector only, cells only, no code under `tools/`, no flag, nothing trained.
Weights: production `hollow-graft-shift09-2026-09-04`, CPU, conf 0.25. Harness = 2.504's matching (lane-2.503 `two_detectors.py`), truth = Sean's 77 chords, his pitches.
Arms: C16 = `detect()` as shipped (control); V16/V20/V24/V32 = `YoloDetector.detect_view` (WHOLE cell resized to exactly that staff space, no crop, nothing erased).
No "worker silent" lines (no OCR in this test). Scripts here; `detections.pkl` = every raw box.

CAUSE / LESSON: a larger look does not fix the upper box; it breaks the lower. The upper box centre stays about 0.2 sp high at every scale (the 2.503 finding: it is how the model draws that head, not what it is shown), and above a staff space of 16 the model turns the two welded heads into one tall block or into black/other classes, so the chord loses its partner. The tree half-answered it: 2.171 found x1.4 lifts welded heads in general, and 2.110's OLD fine-tune (hollow gain) was trained at ~48 px; but on this exact shape, with the production weights, the scale axis is closed. Process lesson: a scale gain measured on "lost symbols" (2.171, counted by box present) must be re-measured on the shape's own acceptance count (both heads, right row) before it opens a lane -- a head can gain a box and the chord still loses one.

## Chords (Sean's 77; both heads boxed = each pitch row covered by its own hollow box)
| arm | both | one | none | completed vs C16 | LOST vs C16 | upper centre vs row, sp (all both-boxed) | completed with centre within 0.25 sp | off-row hollow boxes (77 cells) |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
| C16 control | 27 | 30 | 20 | 0 | 0 | -0.21 (n27) | - | 15 |
| V16 | 27 | 28 | 22 | 1 | 1 | -0.21 | 0 of 1 | 15 |
| V20 | 10 | 37 | 30 | 2 | 19 | -0.17 | 2 of 2 | 8 |
| V24 | 9 | 24 | 44 | 4 | 22 | -0.18 | 3 of 4 | 11 |
| V32 | 1 | 5 | 71 | 0 | 26 | -0.04 (n1) | - | 5 |
Control reproduces the 27 of 77 (2.504). Verdict bars: completes >= 10 more, loses <= 3: best arm completes 4, loses 22. The "one" and "none" columns include 16 chords with no column found by any arm (column pooled from C16 alone; pooling all arms gives the same both counts).
By Sean's night record (ON): of 38 written RIGHT, both-boxed C16 13 / V20 7 / V24 4 / V32 0; of 39 WRONG, 14 / 3 / 5 / 1.

## Never side (40 single hollow + 40 single black asked; ONLY 5 hollow and 10 black qualified)
Heads from Sean's complete-pitch bars with no chord token, instruments of known clef (Flutes, Oboes, Clarinets, Violins, Bassoons, Cello&Bass), pitch once in the bar, exactly one shipped box near its row, centre within 0.25 sp ("right" = OURS: Sean's pitch row plus the shipped box agreeing). The pool came from the 110 extra cells I gathered; not widened because the chord half had already failed.
| arm | hollow kept/dropped/moved (of 5) | black kept/dropped/moved (of 10) |
|---|---|---|
| C16 | 5/0/0 | 10/0/0 |
| V16 | 4/1/0 | 8/1/1 |
| V20 | 4/1/0 | 9/0/1 |
| V24 | 3/2/0 | 9/0/1 |
| V32 | 0/5/0 | 9/1/0 |
Too few for a rate; direction: larger drops right hollow heads (V32 all five). The V16 view path alone already differs from `detect()` on 1 hollow and 2 black heads (no round32 of imgsz).

## Sheet
`/Users/seanjohnson/Desktop/ReEngrave-manager-briefs/2026-12-14/2506-sheet/v24_completes_red16_blue24_vs_loses.png` (red = shipped 16 px, blue = 24 px, green tick = Sean's rows; top row the first 4 V24 completions, bottom the first 4 losses). I looked: the 4 completions are mostly the shipped box already near and V24 adding or re-sizing the lower box (p3 b55 the upper box stays high/merged); the losses are the lower head's box dropped or the pair read as one block. Nothing here is Sean-judged beyond his pitches.

## Not run
Crop windows around the chord (whole cell shown; cells are narrow bars, so context is a bar); sizes between 16 and 20 (a 1.4x = 22 px is between V20 and V24, both bad); other weights at larger scale; the full never side (5+10 not 40+40); Brahms; anti-aliased down-sample; any gather; any tiles to Sean.
