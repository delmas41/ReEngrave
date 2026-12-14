# 2.509 — would more labelled stacked hollow heads move the detector? NOT WORTH IT for the high upper box. (Measurement.)

Manager-written from the lane report of 2026-12-14 (Opus). Branch `lane-2.509` e5de3dc91: `step0.py` / `step0.txt`,
`build_arms.py`, `train_curve.sh`, `score_curve.py`, `damage.py`, `inkcheck.py`, `results/` (`chords77.txt`, `summary.txt`,
`damage.txt`), `control/`. Candidates machine-local under `omr-weights/candidates/2509-*`. Production weights never written
(sha checked before and after). Sheets: `~/Desktop/ReEngrave-manager-briefs/2026-12-14/2509-sheets/`.
Sean asked (2026-12-14): *"Since we are struggling with a little off hollow head, I'm wondering if we should retrain yolo with
more little off-white heads from that publisher, what do you think?"* -- corrected the same hour: *"Litolff not little"*.

## Cause, and the lesson
THE HIGH UPPER BOX IS NOT TAUGHT BY THE LABELS, AND MORE OF THEM DO NOT MOVE IT. Sean's own upper boxes sit on the head's step
(51 pairs: box centre minus the nearest step, median -0.03 staff space; no assisted-label bias on this shape; nothing was
relabelled since training). Where a box sits is decided by the box-regression branch (`model.22.cv2.*`), which in production
comes from the 09-03 ship (v1-v4, v7, v8: 10 stacked pairs) -- the later sets only trained the grafted hollow class rows.
Retraining that branch on 0, 16, 34 or 49 pairs, two seeds each, leaves the upper box at -0.20 to -0.26 sp in every arm.
**Lesson: before reading "trained on" from a split list, check which PART of a grafted model that split trained (2.503 used the
wrong split for box position; the manager's "labels do not own it" was right for a reason it did not have).**
Also from step 0: production's box branch was trained at imgsz 896, where the model sees a staff space of about 48 px (28-73);
at inference it sees 16 px. 2.110's matched-16 px fine-tune lost the hollow gain (34% against 74%) and ledger lines and ties;
2.506 showed a larger look at inference does not help.
A LEAK: Litolff truth page 984073 idx 3 (p3) holds 2 pairs in v7 / v13 and production trained on 7 cells of that page; 2.504's
"p2 / p3 are in no training list" checked only v24 and is wrong for p3. Every arm here removed both truth pages.
Pairs in all label sets: 51, 49 usable off the truth pages, in 40 cells (Litolff 12, Simrock 10, Tchaikovsky v12 8, Mahler 4).

## The curve (Sean's 77 chords, each candidate used for its hollow boxes only; control reproduces 2.504: production 27, October 32)
| arm (pairs; Litolff pairs) | both heads boxed, seed 0 / 1 | completes | loses | upper box vs head row (sp) |
|---|---|---|---|---|
| production | 27 | - | - | -0.21 |
| zero (0) | 18 / 19 | 4 / 3 | 13 / 11 | -0.24 / -0.26 |
| one third (16; 6) | 38 / 40 | 12 / 15 | 1 / 2 | -0.21 / -0.20 |
| two thirds (34; 6) | 29 / 26 | 6 / 7 | 4 / 8 | -0.24 / -0.24 |
| all (49; 12) | 33 / 35 | 9 / 11 | 3 / 3 | -0.23 / -0.23 |
Seeds differ by 1-3 chords, arms by 7-13: WHICH cells an arm holds matters more than how many (the two-thirds arm adds 4
low-resolution Tchaikovsky v12 cells, the set a September ablation found halved the half-note gain: suggestive only).
A crude ink probe (not Sean's) puts the upper head's hollow about 0.07 sp above his pitch row and production's box 0.14 sp
above that: about a third of the "0.2 high" is the print, two thirds the box.
Used ALONE every arm (the zero arm too: it is the recipe) loses beams, ledger lines, flags, time signatures and ties on Brahms
p0 (beam 40 -> 20-23 of 50; ledgerLine 177 -> 139-165 of 248): hollow boxes only, never in place of production.

## Verdict
More labelled pairs are not the limit: the curve is flat to falling after the first 16 and the upper box never moves. The
ready 70-cell batch is not offered. What the existing pairs DO buy: a hollow-only detector from the one-third arm boxes both
heads on 38-40 of the 77 (production 27), losing 1-2 -- the largest gain on this shape so far (2.504: 32). -> 2.511 measures
it through the pipeline with 2.114's switch. Not run: more than 2 seeds, an arm without the v12 cells, any record or A/B.
