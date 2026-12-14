# 2.505 — a head inside the staff placed by its ink, not its box centre. STOPPED AFTER THE TRACE (15 minutes; nothing built).

Manager-written from the lane report of 2026-12-14. Branch `lane-2.505` 11b03a994. No code, no flag, no page read.
`heads.tsv` (every head on Sean's three pages: written, his step, record position, hole measure, ink measure), `tab_abs2.txt`.

## Cause, and the lesson
Placement by the box centre is a SMALL cause on Sean's pages. Of his 92 wrong pitches on the 12-13 night (Litolff p2 36, p3 36,
Brahms p1 20) only 25 are a head inside the staff written one step off, all on Litolff; the rest are accidental-only (26 on
Litolff), unread or rests, far heads, or off by two or more steps (mostly a chord head missing and the others paired wrongly).
On this plate a hollow head's hole is a thin slanted slit a staff line cuts in two, and where two heads stack one half opens
into the neighbour's rim: "the middle of its hole" is often half a hole.
**Lessons: count the ceiling before chasing the mechanism (the '8 of 77 chords' were never 8 of 92 wrong pitches); a measure
checked in the lane's own line frame is not a measure in the pipeline's frame (the first table put 15-20% of right heads wrong
on the box centre alone; rebuilt on the record's cell grid the box reproduces the record exactly). And the manager's: this was
briefed before the tree was read -- three earlier lanes had already tried it.**

## Prior work (from the tree)
| lane | what | fate |
|---|---|---|
| 2.50 | hollow head at its white centre | dropped; Sean: "The red is almost always right and better" (box centre) |
| 2.248 | head at its ink centre (`OMR_HEAD_INK_EXTENT`) | OFF; Sean: ink right 5 of 7, box right 2; a moved pitch at a rounding boundary turns right notes wrong |
| 2.252 | hollow head at its one hole (`OMR_HEAD_HOLE_POSITION`) | ON since 11-03; its second witness (ink centre in the same cut box) refuses most stacked uppers |
| 2.73 | head-line cut | ON; fires once on these two pages |
| 2.502 | carry the upper box down over the ink | replay 5 of 8; not built |
Where the step is set: `gather_notehead_positions` (`gather.py`), black and hollow alike; nothing later re-measures an in-staff
head. The 8 known chords: in 5 the hole reader refuses (`off_grid` 4, `ink_disagrees` 1); in 2 (p3 Oboes 53 / 55) the high box
pushes the head out of the staff, so the ledger reader takes it (`ledger_not_read`) though its true place is inside; in 1 no hole.

## Both sides (Litolff p2 + p3, the record's grid; candidate: the middle of the hole, a closed half-slit resting on a line = that line)
| heads | wrong today | wrong -> right | right today | right -> wrong |
|---|---|---|---|---|
| stacked upper, hollow | 9 | 5 (4 no hole) | 35 | 0 (6 no hole) |
| stacked lower, hollow | 1 | 1 | 48 | 3 |
| single hollow | 8 | 3 | 117 | 2 |
| black, by ink | 4 | 3 | about 600 (with Brahms) | 0 |
| beamed | 3 | 0 | 236 | 0 by ink (hole: 14 false holes) |
Hollow: 9 wrong -> right against 5 right -> wrong, and the 9 was tuned on these pages. Both stop conditions hold. Brahms p1: no
in-staff one-step wrong head. Right / wrong is Sean's bar truth by the scorer; the 5 right -> wrong were looked at on the
print by the lane and are real failures of the measure; the 9 are not checked tile by tile.
Crops: the lane's worktree `out/print/2505-trace/` (red = detector box, green tick = Sean's step, blue tick = the hole measure).

## What it leaves
No ink-placement rule. Worth one narrow look later (not opened): the 2 heads the high box pushes OUT of the staff so the ledger
reader owns a head that has no ledger line (p3 Oboes 53 / 55). Open question for Sean, only if revisited: on this plate, is
the white of a half note in the space just above the top line ever closed, or does it always run into the staff line?
