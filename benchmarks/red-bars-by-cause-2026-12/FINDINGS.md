# 2.457 — what still keeps a bar red, by cause (STAGED; census only, nothing built)

Manager-written from the lane report (hook refused the lane's write). Branch `lane-2.457` 4606cfec2. Scripts here (census.py, crop.py, rb.py,
ue.py, slim.py); crops `out/print/2457/`. Read: `lane_report --from adjudicate`, 20261210-night, main cb05ddef7 (2.449 in), frozen sample
(Litolff 2 4 6 8 9 10 11 16; Brahms 0 4 5 8 12 14 19 25). Print checks are ours.

## Cause and lesson (a counter that misleads)
The export marks a bar red in THREE ways, counted in three places: empty bars written "unread" (`empty_bars_padded`), bars written with all
notes red because they do not add up (`bars_written_red`), and partial bars with a red gap (`partial_bars` "partial") -- which lane_report
does not print at all. `empty_bars_padded` carries no reason (not a bar / never boxed / box refused / rest not found); `bars_written_red` says
only "does not add up". Proposed: record per bar the stage and reason of its FIRST loss (`no_box_drawn`, `box_refused:<reason>`,
`value_narrowed`, `rest_box_refused:<reason>`, `bar_sum_long_with_guessed_value`) and print the partial count beside red and unread.

| plate | unread (empty) | red, notes written | partial, red gap | total |
|---|---|---|---|---|
| Litolff | 51 | 83 | 45 | 179 |
| Brahms | 6 | 74 | 30 | 110 |

## Causes ranked (sample; A unread, B red, C partial)
1. Value narrowed -> red gap (C), ADJUDICATE leaves duration undecided: L 24 (+2 mixed), B 12 (+5) ~43; checked 6/6 L (real stemmed notes).
   Owner 2.437/2.438 + CLAUDE s4 bar-fill exceptions (DECISIONS 2026-12-09).
2. Detector drew no head/rest box in the cell (A), GATHER: L 12 of 51, B 0-1; checked 11: 9 real (heads crowded onto the left barline, a
   rest against the line), 1 sliver, 1 unclear. Litolff "merges"; no neighbour cell holds the boxes. New row needed.
3. Head refused `not_a_notehead:too_narrow` (A + some C), ADJUDICATE: L 13 unread + 2 partial, B 4 partial + 1 unread; checked 5 L: 4 real
   heads against the barline cut narrow. Same place as 2: the barline eats the head.
4. Red short, nothing refused (B): L 36 (22 a quarter short, 16 an eighth), B 13; B 12 crops: ~5 missed dot (2.456), ~5 eighth rest never read
   from a three-rest group (GATHER), 2 unclear. Litolff rows only (motif bars missing the opening eighth rest, cf. 2.291) -- leads.
5. Red long, nothing refused (B): L 22, B 20; checked 6 B: 5 a flagged eighth at a bar end / against the barline read as a quarter (flag
   unseen; 2.437 incomplete near barlines). Litolff: three eighths + a guessed quarter (~5).
6. Rest box refused but bar still counted (B): B 27 of 74, L 8 of 83; checked 6 B: 3 false/duplicated rests written, 3 unclear. Owner 2.288/2.315.
Smaller: `mark_group_duplicate` L 5 B 3; two-voice red bars L 8 B 6 (2.455); `rest_stroke_into_a_head` 3-4 each; tremolo
`tremolo_slash_crosses_stem` L 2 B 3; merged heads not seen.
Read control: file same OFF/ON; judged r->w 0; tree drift 16/9138 L, 42/12361 B verdicts vs the night (both arms).
Limits: 8 pages per plate; whole-movement scale = 2.445's figures; causes 4 (Litolff) and 5 (stage) are leads.
