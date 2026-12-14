# 2.478 — the clef at the start of every line, on a third publisher: STOPPED AT STEP 0. Nothing built, no flag.

Manager-written from the lane report of 2026-12-13. Branch `lane-2.478` 409056765 (on `origin/lane-2.472`); scripts `trace_record.py`,
`system_strip.py` beside this file. Held-out records `library/_shared-records/held-out-2471/` (Dvorak 9 Simrock p4-10, Dvorak 8 Novello p4-7).

## Cause and lesson
- The line-start clef is mostly lost BEFORE the clef reader runs, in shared measure-cell extraction (`measure_extractor._measure_x_boundaries`,
  under both readers). It starts bar 1 at the MEDIAN LEFT END OF THE STAFF LINES and drops any barline within 2.0 staff spaces of that
  point. Simrock and Novello print the staff lines 2.0-2.2 spaces left of the system's opening rule; that stub just clears the 2.0 cut and
  becomes cell 0. The real clef lands in cell 1, where the page-wide pass reads it with the right kind but files it as a MID-LINE CHANGE;
  the line-start reader only looks in cell 0. (Manager: read the code -- `x_lo = median(staff.x_start)`, `edge_margin = max(10, 2.0 *
  spacing)`, a number observed on Bolero -- and saw `nov_p4_s0_zoom.png`: cell 0's left edge is left of the opening rule, cell 1's is on it.)
- On Simrock p7 s0 and p8 s1 the thin broken staff lines put the median line start in the MIDDLE of the first bar: the first bar (clef,
  key, notes) is in no cell at all.
- The acceptance plates have no cell 0 narrower than 14.9 spaces, which is why this never showed on them.
- **Lesson:** a cut-off tuned on two plates, in shared extraction code, decides what every header reader sees. A header failure off our
  plates is traced to the cell grid before any reader is blamed. The trace-first step stopped a clef-side workaround being built on a stub.

## Step 0 (first loss per staff; record + the gather's own rows; printed clef by the lane's look at system crops)
| first loss | Simrock (78 not read) | Novello (48 not read) |
|---|---|---|
| stub cell 0; clef filed as a change in cell 1 (kind read on 43 of 47 / 36 of 48) | 47 (p4 s0: 3; p8 s0; p9 s0; p9 s1) | 48 (p5-p7) |
| first bar in no cell (median staff start mid-bar) | 22 (p7 s0, p8 s1) | 0 |
| the clef reader's own refusal (C: no bar and bowls; F: near its cut or no dots) | 9 (p5 s0, p6 s0/s1, p7 s1, p10 s1) | 0 |
| staff lines too faint for the line cut | 0 | 0 |
69 of 78 Simrock and 48 of 48 Novello losses are the shared cell grid. The 9 reader refusals are too few for a lane.

Who checked: all 78 Simrock and 48 Novello not-read staves seen on the print by the lane (OURS). INFER's fill matches the printed clef
FAMILY on all 78 Simrock (the 4 narrowed are treble; which line a C clef sits on NOT judged). On Novello INFER is WRONG on 5: staves 4
(bassoon) and 8 (trombone) print C clefs on p5, p6, p7 and are written bass; p7 s0 staff 8 is narrowed.

## Second finding (ADJUDICATE `adjudicate_clef`; outside this lane)
None of Novello's 20 "read" clefs rests on a clef seen on the page: 13 rest on the instrument's expected clef alone, 4 on that plus a
key-signature fit, 3 on a key-signature fit alone. On p4, staves 4 and 8 are DECIDED bass from the names (Bassoon, Trombone) while the
print shows C clefs, and that wrong clef is carried to p5-p7. p7 s0 staff 3 is decided tenor from a key fit alone; the print shows treble.
On Simrock 14 reads rest on the instrument alone. A clef can be DECIDED with no clef seen, and it carries. Against CLAUDE s4 (nothing
uncertain written unmarked; a convention is a prior) -- put to Sean.

## What follows
2.479: bar 1 starts at the system's opening rule, never at the staff-line stub; a system's start is never placed mid-bar from broken staff
lines (holds about 95 + 22 line starts, and likely the meter and key at the same system starts -- 2.477 told to check before it builds).
Crops in the lane worktree `agent-a31c087117f8d7cf9/out/print/2478/` (green = cell 0's left edge, red = cell 1's). Not done: no raster
replay of the by-ink reader (the record shows the clef read once its cell exists); the Novello key reader once a clef is known.
