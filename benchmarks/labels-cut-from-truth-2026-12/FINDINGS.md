# 2.510 — training boxes from Sean's bar truth and the staff's own lines. TOOL BUILT (two rounds); nothing trained, nothing landed.

Manager-written from the lane reports of 2026-12-14 (Opus). Branch `lane-2.510` 9da162771. Round 1: `cutter.py`, `cut_truth.py`,
`cuts.tsv`, `vs_hand.txt`, `summary.txt`. Round 2: `round2.py`, `labels2.tsv`, `labels2_page.txt`, `vs_hand2.txt`, `control.txt`,
`summary2.txt`, `to_cells.py`, `prep_cells.py`, `cells_brahms_p1/` (+ `DO_NOT_TRAIN.txt`). Sheets in the lane's worktree:
`out/print/2510-seeded60/`, `out/print/2510-round2/round2_sheetA.png` (30 stacked uppers), `round2_sheetB.png` (16 held heads).
Every right / loose / wrong call below is the lane's look at the print, NOT Sean's.

## Cause, and the lessons
A HEAD'S INK IS NOT ITS LABEL. Sean's existing boxes mark where a head is, not how big its ink is: the labelling tool sized
them (hollow 1.19 x 1.00 staff spaces on both plates; stacked pairs meet halfway), he placed them. On Litolff the ink is fused
in stacks, slurs run into it and hollow heads are drawn TALL (1.40 sp of ink against a 1.00 sp box; on stacked uppers the ink
rises 0.3-0.6 sp above a box centred on the step). Round 1 made the ink box the label and refused 252 heads; round 2 takes y
from the TRUTH STEP on the staff's own local lines, x from the head's ink column, the size from his convention per kind and plate.
**Lessons: before a label source is used as a ruler, measure what it measures. Define the label by what it is and give ink only
the job the convention cannot do. An edge check built from a plate's median edges false-alarms on that plate's tall heads.**
Not the closed MXL warp path: no encoding is aligned to a page. It can fail the same way where the across-the-bar place is
borrowed from the record's matched head (the 30 notes the record missed stay refused) and where a clef change inside a system
is misread (every step in that bar would shift).

## Round 1 (label = ink box)
1222 of 1474 truth heads cut (82.9%; Litolff 699/921, Brahms 523/553); hollow 67-74%. Seeded 60: 50 right, 9 loose, 1 wrong,
all ten on stacked hollow heads. Stacked upper centres within 0.1 sp: 36 of 50.

## Round 2 (label = truth step + his box size)
| kind | labelled | held by the ink check | clean |
|---|---|---|---|
| single hollow | 151/156 (97%) | 44 | 107 (69%) |
| stacked lower hollow | 69/72 (96%) | 17 | 52 (72%) |
| stacked upper hollow | 63/72 (88%) | 23 | 40 (56%) |
| black | 225/231 (97%) | 5 | 95% |
| beamed black | 820/869 (94%) | 4 | 94% |
| stacked black | 74/74 | 0 | 100% |
| all | 1402/1474 (95.1%) | 93 | 1309 (88.8%) |
Labelled passes the 80% target on every hollow kind; clean (after the ink check's holds) fails it on all three -- and of 16 held
heads looked at only about 3 are truly misplaced (Horns p3 bar 50 D5, Horns p2 bar 48 D5: the box beside the head on blank
paper); the rest are false alarms on Litolff's tall heads. 180 of round 1's 252 refusals recovered. Still refused 72: no ink
column at the record's x 39, the record missed or placed the note ambiguously 30, no ink at the step 3. 19 heads the truth
calls black show white inside: labelled and flagged `truth_black_ink_white`, NOT held out (open).
Stacked uppers re-looked (the same 20 + 10 new): 27 right, 2 loose, 1 WRONG AND NOT FLAGGED (Horns, Litolff p3 bar 52, Eb5: the
x column was taken from the accidental's ink just left of the head).
Against his boxes, y rule alone, within 0.1 sp: Litolff single hollow 17/17, whole 31/33, Brahms black 110/135, Litolff black
66/102; Litolff stacked upper hollow 1/5 and lower 1/3, his boxes about 0.11 sp BELOW the step (8 boxes; another scan of the
edition) -- cannot tell his habit from our line reading. Brahms p1 page, audited black boxes: y 37/42.
Control (must fail): 5 truth notes moved one step -- 3 flagged, 2 refused, 0 silently labelled. Limit: no stacked upper was
drawn, and a head with another truth head within two steps on that side has that edge unchecked.
Cells: Brahms p1, 531 clean labels into 93 detector cells (461 YOLO rows); 12 cells left out whole because each holds a refused
or held head (labelling the rest would teach that head is background).

## Never training pages
Litolff p2, p3 and Brahms p1 (test pages), and the frozen sample (Litolff 4, 6, 8-11, 16; Brahms 4, 5, 8, 12, 14, 19, 25).
Litolff training candidates by stacked hollow chords (2.497's finder: misses about half): p13, p5, p7, then p12, p15.
Lightest truth pass for another publisher: per bar, each head's pitch and hollow / black (or whole); at most one clef per system.

## Open
- For Sean, only if a retrain goes ahead: on a Litolff stacked hollow chord, is the box on the step or a little lower? (tiles)
- The x column taking an accidental's ink (one case); the ink check's false alarms on tall heads; black-with-white not held.
- Not run: training, another publisher, Litolff cells, tiles to Sean.
