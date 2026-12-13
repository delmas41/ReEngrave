# 2.462 — a notehead printed against the barline is read as a note (STAGED, ADJUDICATE census) — stopped, premise wrong, nothing built

Manager-written from the lane report (hook refused the lane's write). Branch `lane-2.462` 80fb92642, read on main 2d48b486e, 20261210-night.
Scripts here (census.py, crop.py, crop_flags.py); crops `out/print/2462/` (committed on the branch). Print checks are OURS.

## Cause and lesson
The barline claim loses no real heads: every head box refused `claimed_by:barline` sits ON the barline's own ink -- a narrow "notehead" box the
detector drew on the barline, usually where a staff line crosses it, and the barline rightly keeps it. 2.457's "heads crowded onto the barline,
cut narrow" are Litolff hollow halves 1.3-9.8 sp from the nearest barline refused by the `too_narrow` width floor -- 2.438's cause (landed ON at
GATHER; a replay of a pre-2.438 night cannot show it). **Lesson:** a census bucket named by an agent's own look ("against the barline") was not
measured before it opened a lane; one measurement (box-to-barline gap) would have shown it. Rule 7 applies to a bucket's DESCRIPTION as well as
its size. 2.463's "likely the flag's own head" was never confirmed head by head and is false.
## Census
Litolff: 33 `claimed_by:barline` + 1 `too_narrow` within 1 sp of a barline: 0 real heads, 1 unclear (8/1/10/10/4); 0.25-0.5 sp wide, 100% of
their ink the barline's. Brahms: 746 `claimed_by:barline` within 1 sp (744 under 0.7 sp); 24 random + all 10 head-sized looked at: none a
head; the 10 head-sized are accidentals refused by accidental ink (correct). 2.463's 8 flag bars: the refused boxes are slivers on the barline;
the flag's own head stands ~1 sp clear and is read and accepted in all 8; in 2 (5/1/10/0, 5/0/13/0) no box was drawn on the flag -- the loss
is 2.463's joining/detection question. 2.457's too_narrow: 19 in Litolff red/unread/partial bars, still refused on main: 13 real hollow halves
(thin slanted oval boxed `noteheadBlack` at 0.76-0.99 sp vs the 1.0 floor), 3 filled heads in one beamed group (9/1/1/6, maybe duplicates),
1 not a head, 2 unclear. Never-boxed (2.457's 12): mostly hollow halves, often behind an accidental.
Convention settled (page-facts, Sean 2026-12-01: ink a later mark overlaps on a barline is the later mark's); no question.
**Lead:** after the overnight re-gather, re-count Litolff `too_narrow` hollow halves (e.g. 10/1/10/1/3, 11/0/2/5/2, 4/1/9/14/10); a residue is 2.438's.
