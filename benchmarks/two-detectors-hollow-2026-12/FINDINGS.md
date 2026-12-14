# 2.504 — does the October hollow-tuned detector box the stacked heads production misses? STOPPED AFTER THE TEST: SMALL.

Manager-written from the lane's report of 2026-12-14. Branch `lane-2.503`; `chords77.tsv`, `summary.txt`, `pairs30_*` here.
Cells only: no gather, nothing trained, no flag. A test of 2.4b's untried idea (1), two detectors at GATHER.
Weights: `omr-weights/candidates/hollow4-2.4b-REVERSE-withv24-armB` (hollow heads equal the raw October fine-tune's to the
box; the raw `last.pt` is gone); control `REVERSE-control-armA` (no v24). Neither trained on Litolff p2 or p3.
Method (the lane's own, not Sean's): cells from the master map; CPU, conf 0.25, hollow classes only; a head counts as boxed
when a separate box covers its pitch ROW (not an ink check). 14 of the 77 have no box from any detector and 14 more had no
cell found.
| | production | hollow-tuned | control arm |
|---|---|---|---|
| both heads boxed, of Sean's 77 | 27 | 32 | -- |
| completes, of the 50 production leaves incomplete | -- | 9 | 4 |
| loses, of those production boxed fully | -- | 4 | 10 |
| upper box centre against its head row (n 50), sp | -0.21 | -0.23 | -- |
| hollow boxes on none of Sean's hollow rows | 15 | 14 | -- |
On the 30 labelled pairs of 2.503: upper heads with no box 9 (production) against 11; trained-on upper centre -0.24 against
-0.09 (v24 was the fine-tune's training set: proves nothing there). Singles near zero for all.
The manager looked at `2504-sheets/chords_prod_red_ft_blue_8.png`: two chords completed, one head dropped, the rest the same.
READ: about 5 chords in 77 for a second detector pass per cell, nothing for the high upper box, and the October damage to
beams / ledger lines / ties untested here. Not put to Sean. Not checked: position from ink; the 8 upper-high chords could not
be isolated from the record; Brahms.
