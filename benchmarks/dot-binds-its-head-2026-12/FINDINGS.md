# 2.452 — a dot binds its head (STAGED EXPORT counter; stopped at census, nothing built in the reader)

Manager-written from the lane report (hook refused the lane's write). Branch `lane-2.452` 63a3659cd (merged main 427a079cc).
Scripts here: census.py, probe.py, crops.py. Crops (machine-local, untracked): lane worktree `out/print/2452/`.

## Cause
`augmentation_decided_but_unattached` counts dot ROWS, not printed dots: when two staves both box one printed dot, the unused copy was
counted as a loss. Main 231fb5892, re-adjudicated, Brahms p0-26 reproduces the night's 1,260 exactly (population 10,115). 40 seeded rows
checked on the print (ours, `out/print/2452/seed40`): 0 dotted notes written plain -- 38 the other box of a dot the file writes dotted, 1 a
dot carried by another row, 1 an eighth's flag tip. 4th lane this counter misled (2.127, 2.234, 2.435/2.437, 2.452).
**Lesson:** a printed dot is its ink; a loss is measured from the written file against the print, never from record rows; a lane that finds
a misleading counter renames it in the same lane.

## Counter fix (no flag; report-only, exported bytes unchanged by construction, not diffed)
`export._place_dot_role_marks` files each unattached dot under why (`_unattached_dot_fate`). Brahms 1,260 = same dot carried by its other
box 1,184; head not written 35; note already dotted 23 (~2 more on p0-8, run before the fate existed); unattached 18. `counter_kinds` notes
for the four names; also in `AWAITING_NIGHT` (exempted in `test_counter_kinds_2_440.py` until a night export carries them -- delete then).

## Real number (ours, written file + print probe; NOT CHECKED by Sean)
~13 boxed dotted notes written plain in the whole Brahms movement, 5 causes:
- A, 5 (EVALUATE `stem_value_follows` / `share_stem_value`, 2.447's fence): a dot read on the head's own ink overwritten by the stem-mate's
  plain value -- 6/1/3/6/17, 8/0/2/7/0, 11/1/10/4/1, 16/0/11/4/0, 14/0/3/4/5 (three had been narrowed/decided dotted at ADJUDICATE).
- B, 4 (2.450 ground): dot bound to the wrong box of its head -- 8/0/2/0/10 (dot to a refused twin), 10/1/3/4/8 + 10/1/3/5/11 (two
  fitting boxes, role ambiguous), 19/0/11/8/3 (both dot boxes name a ghost copy another staff owns).
- Other 4: 2 ambiguous, 1 `on_a_stroke`, 1 read as a wedge.
- Never boxed by the detector: ~8 more (e.g. 8/0/3/8/8, 12/0/9/6/6, 22/1/4/4/0).
Largest in-fence cause (B, 4) < the frame's ~10: stopped, not built.

## Measures
File changes: none (counter only). Judged right->wrong 0 by construction (not run); p0 truth score not run. No question for Sean.
Not verified: Litolff (census starved by 2.449's replays; night counter 0); fast tier (3 files, 33 pass); byte identity.
Lane: land the counter split as is; cause A to 2.447, cause B to 2.450's follow-up.
