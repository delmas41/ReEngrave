# 2.584: two heads on one stem read as ONE SHAPE. Micro test not clean; nothing built (STAGED GATHER, reader level only)
`origin/lane-2.584` d3f959b76: `shape.py` (the cut), `report.py`, `groups.py`, `sheet.py`, `crops.py`;
`litolff_report.txt`, `brahms_report.txt`, `*_groups.txt`; failures sheet `out/print/2584-pair-shape/` (43 tiles,
saved, not sent). Pairs from `l2578/trace.json`: same onset, within 0.6 of a space across, 2 to 4 steps apart, exactly
two notes in the column. Sean's 12-15 answers applied first (p2 Flutes 18, Oboes 18 and Oboes 32 are F). Filed by the
manager from the lane's text (Opus, 2026-12-17). The lane's numbers.

## Cause and process lesson
Where a pair's ink is the two heads alone, its top and bottom ends give both notes (median distance to the step 0.06;
hollow thirds inside the staff 36 of 41). On the whole plate the pair is rarely alone: short Litolff ledger lines,
slurs, ties and neighbouring chords join it, and black fourths and fifths do not touch. Kept 69 of 89 right thirds,
put right 19 of 33 wrong pairs, moved 19 of 115 lone heads off their step (11 read as two). Lesson: reading the pair
whole moves the cut from the head to the pair; it needs the same missing piece -- telling a ledger line, a slur or a
neighbour from head ink.

## Cut
- Local lines: one shift of the record's five lines by up to 0.7 of a space, then each line refined by 2 px. THE
  RECORD'S LINES SIT UP TO 8 px OFF ON THESE PAGES (half a step is 8 px).
- Head rows: a run at least 0.6 of a space wide, or two rims spanning 0.7, within 0.85 of a space of the head's centre.
- Line rows: one run longer than 1.55 spaces through the head; passed over where head ink resumes beyond.
- Ends: half a space at a line edge; at a free edge the half head measured on lone heads (hollow 0.80 / 0.74, black
  0.63 / 0.70; the same result measured on p2 and scored on p3). This plate's hollow heads are about 1.7 spaces tall.

## Heights (spaces; 5% / median / 95%)
Litolff: lone 1.02 / 1.31 / 2.29; third 2.19 / 2.49 / 3.07; fourth 1.21 / 2.12 / 3.14. No clean gap between one head
and a third, nor between a third and a fourth. Brahms p1: lone 1.04 / 1.17 / 3.03; thirds 2.04-2.30.

## Score (Litolff pp 2-3)
- Thirds: right kept 69 of 89; wrong put right 15 of 28. Fourths: kept 1 of 7; put right 4 of 5. Fifths: kept 1 of 4.
- Put right by name: p3 Bassoons 53-56, 67, 77; p3 Viola 52 (x3), 54, 55, 56; p2 Clarinets 21, Oboes 41, Viola 45;
  p3 Viola 49; p2 Oboes 18 and Flutes 18 at beat 1.5.
- Not put right: p2 Flutes 44, 45, 48; p3 Flutes 51, 53, 54; p3 Bassoons 49; p3 Clarinets 49; p2 Clarinets 18, 48.
- Right pairs by kind and place: hollow in staff 36 of 41, hollow on ledger lines 4 of 11, black in staff 21 of 30,
  black on ledger lines 10 of 18.
- Lone heads: 11 of 115 read as two; 96 of 115 centred on his step.

## Failure groups (43 pairs: right broken / wrong not fixed)
Ledger lines (a short ledger taken as the head's edge, or a line through a hollow hole) 10 / 8; the two heads do not
touch 8 / 1; slur, tie or stem ink at an end 5 / 4; neighbouring chord inside the head's columns 3 / 1; no head ink at
the middle 3 / 0. The 19 lone heads off their step: slur/tie/stem 8, neighbouring chord 7, ledger 4.

## Brahms p1 (counts only)
Right thirds 14 of 19; wrong pairs put right 4 of 6; lone heads read as two 17 of 119.

## Verdict
The convention is falsified as a reader on Litolff. "Each end sits on its own step" holds only where the pair's ink
is alone.

## Manager's reading (OURS)
Every failure group but one is ink that belongs to ANOTHER MARK (ledger line, slur, tie, stem, neighbour) counted as
head. That is the claim order (CLAUDE.md section 3): arcs and ledger lines are read first and claim their ink. Round 2
asks whether the shape reading comes clean when ink other readers already claimed is set aside first.

## Round 2: other readers' ink set aside first (Litolff pp 2-3; `origin/lane-2.584` 785e7a204, `round2.py`, `round2_summary.txt`, `r2_*`)
The lane's numbers. THE RECORD HOLDS NONE OF THESE KINDS AS PIXELS: arcs are 210 centre curves with a thickness (+107
boxes with no curve; the claims list stroke numbers and pixel counts); ledger lines are 1,119 detector boxes + window
densities, no claim; stems are 1,017 vertical strokes (box, thickness, ends) + the stem reader's boxes; neighbouring
heads are 1,221 boxes + oval claims.
Same cut, same scoring (right thirds kept of 89 / wrong thirds put right of 28 / lone heads read as two):
none 69 / 15 / 11; arcs as held 50 / 13 / 7; ledger boxes 66 / 14 / 10; vertical strokes 43 / 9 / 2; stem reader's
boxes 64 / 13 / 10; neighbouring heads 66 / 15 / 11; all four as held 30 / 8 / 1. Stand-ins (the lane's own): arcs
never inside a head box 69 / 13 / 7 (wrong fourths 5 of 5); own ledger rows 63 / 14 / 12.
WHY IT GETS WORSE: THE RECORD'S VERTICAL STROKES INCLUDE THE SIDE WALLS OF STACKED HOLLOW HEADS, AND ITS ARC CURVES RUN
THROUGH STACKED HEADS (`record_stems_take_head_rims.png`, `record_arcs_run_through_heads.png`) -- with all four set
aside 52 right pairs break because the two heads are no longer one shape. Ledger lines stay the largest failure group
(21), untouched by the detector's boxes or a crude stand-in.
Verdict: not clean; nothing built. Lesson: a mark claimed ahead of the heads takes head ink unless the heads are
protected first.

## Manager's close (OURS)
Six lanes have now tried to count or place touching heads on this plate from ink (2.573, 2.574, 2.576, 2.578, 2.582,
2.584) and each stops at the same wall. No seventh ink lane on this. What is left: (a) new detector labels for
stacked heads (2.502's 'next'; needs Sean's labelling and his yes; 2.579 closed retraining on the labels we HAVE);
(b) the shape reading used only to MARK a pair where it disagrees with the file (about half of such pairs are
truly wrong), never to write; (c) unchecked: whether arc curves through stacked heads cost us ties or slurs today.
