# 2.543 -- A second look, at the box level: STOPPED at Step 0 (STAGED, GATHER boxes; a measurement, nothing built)

Branch `lane-2.543` (from origin/main b19f4ea5b). No product code changed, no flag added, no page read. Scripts:
`benchmarks/second-look-2543-2026-12/step0.py` (the box label and every table below) and `step0_appear.py` (boxes that appear).
Inputs, read only: 2.535's saved BASE and x+1 gathered records and BASE `symbols.json` (`agent-a421747247311f11b/out/2535/w/`), and
2.535's `items.json` (Sean's bar truth on Litolff p2+p3 and Brahms p1, with each item's file-level fragility).

## Cause, and the process lesson
CAUSE. The brief's stop rule fired: a box-level second look (a pitch's or rest's own detector box, its bound accidental, or its
ledger-line boxes, not seen again as the same class in the +1 pass) gives P(wrong | does not survive) 0.09-0.18 depending on which boxes
are counted, under 0.20 in every form and under four times the surviving rate in every form but one (own box, pitches only: 0.178 vs
0.038, x4.7). 2.535's file-level signal on the same items is 0.269 vs 0.026 (x10.4). The box flips are mostly harmless and the reading
changes mostly do not come from them:
- most boxes that flicker do not change what is written: of 180 items whose box does not survive, 30 changed in the written file;
  the readers after the detector (ink checks, ledger INK, owners) absorb most box flips. The far-head position is read from ledger INK
  (`far_head_ledger_position`), not from the ledgerLine boxes: their flicker marks 54 right pitches and 1 wrong one (P 0.02, below
  the stable rate);
- most written changes do not enter through the note's own production boxes: of the 104 file-fragile pitches and rests, 74 are
  missed. For 58 of them the own box, accidental and ledger boxes were all seen again as the same class: the change came through
  another box (a beam, a stem's other head, a neighbour, a box that APPEARED in the +1 pass) or a reader's decision downstream. For 16 the
  note's own box was not a production box at all (a low-floor rescue, a view or a split head, confidence 0.05-0.25) -- exactly the
  shakiest notes, and a one-pass-per-cell second look at the production floor cannot see them again by construction.
- boxes that APPEAR in the +1 pass beside the head are noise: P(wrong) 0.049 vs 0.037 (x1.3); added to the lost boxes they make it
  worse (0.06, x1.8).
- the cheaper proxy is no better and no worse: the own box's confidence below 0.4 gives P(wrong) 0.12 vs 0.027 (x4.5) and catches 11
  of 30 hidden wrong; nothing on the curve reaches 0.20.
LESSON (ours, for the manager / Sean). 2.535's 9x separation is a property of the WHOLE re-read -- a second gather in which every
reader after the detector re-decides on a shifted box set -- not of the boxes alone. "All 30 traced changes entered at the detector" was
true and was read as "the detector's box survival is the signal"; it is not: a box can enter without deciding. Measure the cheap form
of a signal on the same truth before designing the build around it (which this step did, in 30 minutes, before any build). The
question for Sean is now different from the one he answered: the signal that works costs a second whole gather per page (2.535: 100%
more page time), not 20%.

## Step 0: definition
Population: the written PITCH and REST items of Sean's bars (1,931; with a written host matched by place, onset and pitch 1,895; with a
glyph box 1,880, of which 101 own boxes are not production boxes). Per item, record quantities:
- OWN: the host's `glyph_box` (Q.GLYPH_BOX, reader `detector`, no `source` / split detail = production pass);
- ACC: the subject of a decided `accidental_owner` verdict whose value is the head;
- LEDGER: production `ledgerLine` boxes over the head's x-span between the head and its staff (`staff_lines` row), head outside the staff.
"Seen again": a production box of the +1 record in the same staff (cell edges moved) with page-box IoU >= 0.5, matched by place, never id:
`same` class / `other` class / `none`. "Does not survive" = not `same`. A non-production box gets no look (as the build would file none).
(Box-overlap, not ink-overlap: the records carry no raster; the matched IoUs are 0.70-0.98 or below 0.4, so the cut is not near-tie.)

## Step 0: 2 x 2 against Sean's bars (x+1; written pitches and rests with a box, n = 1,880; 74 wrong, 30 hidden wrong)

| label | not-survive right | not-survive wrong | survive right | survive wrong | P(wrong given not survive) | P(wrong given survive) | ratio | hidden wrong caught |
|---|---|---|---|---|---|---|---|---|
| FILE level (2.535, content change, x+1) | 76 | 28 | 1730 | 46 | 0.269 | 0.026 | 10.4 | 10 |
| box: own | 86 | 13 | 1720 | 61 | 0.131 | 0.034 | 3.8 | 7 |
| box: accidental only | 30 | 2 | 1776 | 72 | 0.063 | 0.039 | 1.6 | 0 |
| box: ledger only | 54 | 1 | 1752 | 73 | 0.018 | 0.040 | 0.45 | 0 |
| box: own + accidental | 116 | 15 | 1690 | 59 | 0.115 | 0.034 | 3.4 | 7 |
| box: own + accidental + ledger (the brief's) | 164 | 16 | 1642 | 58 | 0.089 | 0.034 | 2.6 | 7 |
| box: appears in +1 beside the head | 289 | 15 | 1517 | 59 | 0.049 | 0.037 | 1.3 | 6 |
| box: own lost or anything appears | 358 | 26 | 1448 | 48 | 0.068 | 0.032 | 2.1 | 12 |

Pitches alone (n 1,407): file 0.263 vs 0.030 (x8.9, 10 hidden); box own 0.178 vs 0.038 (x4.7, 7 hidden); own+acc+ledger 0.104 vs
0.038 (x2.7). Rests alone (n 473): file 0.333 vs 0.015 (3 of 9 wrong); box own 0 of 26 wrong.
Against the file-level label (own+acc+ledger): file-fragile 104, box-fragile 180, both 30; of the 28 file-fragile wrong the box label
finds 7 and adds 9 wrong of its own (it adds 150 items, 141 right).

Confidence proxy (n 1,880; "min" = lowest of own / accidental / ledger boxes; "and"/"or" combine with the box second look):

| cut | own conf < cut: P(wrong) / ratio / hidden | min conf < cut | min conf AND box lost | min conf OR box lost |
|---|---|---|---|---|
| 0.3 | 0.138 / 4.3 / 3 (17 of 123) | 0.106 / 3.4 / 4 | 0.116 / 3.4 / 2 | 0.090 / 3.2 / 9 |
| 0.4 | 0.121 / 4.5 / 11 (30 of 249) | 0.086 / 3.2 / 12 | 0.093 / 2.8 / 4 | 0.085 / 3.6 / 15 |
| 0.5 | 0.099 / 4.2 / 17 (39 of 396) | 0.070 / 2.8 / 18 | 0.093 / 2.9 / 6 | 0.070 / 3.0 / 19 |
| 0.6 | 0.078 / 3.3 / 17 | 0.060 / 2.4 / 18 | 0.092 / 2.9 / 6 | 0.061 / 2.5 / 19 |
| 0.7 | 0.060 / 2.6 / 21 | 0.052 / 2.2 / 23 | 0.090 / 2.8 / 7 | 0.052 / 2.3 / 23 |
| 0.8 | 0.050 / 3.9 / 27 (67 of 1337) | 0.047 / 4.0 / 28 | 0.092 / 2.9 / 7 | 0.047 / 3.9 / 28 |

STOP: every box-level form is under 0.20; all but one under 4x. Per the brief, nothing was built.

## Controls (each able to fail; real rows)
- The label fires where 2.535 traced a box change on x+1: Viola bar 66 F4 (own head InSpace -> OnLine, file-fragile) -> label True;
  Violin II bar 31 B3 (its natural, 0.48, not seen again) -> True; Bassoons bar 81 Eb3 (its flat, 0.47, not seen again) -> True. So the
  definition can find a detector change; it is the separation that fails.
- It misses where the change was not a lost first-pass box: Cello bar 9 Bb3 (an accidental APPEARED in +1) and Viola bar 52 G3 / Violin II
  bar 47 C5 (own box a sub-floor rescue/split, no production look) -> label False, as the definition says.
- Pitch spelling control: the first run matched 1,347 of 1,931 items (symbols spell Eb6 as `E-16`); fixed, 1,895 matched -- the earlier
  run's tables are not used.

## What was built
Nothing. No flag (`docs/flags-2026-09.md` unchanged), no GATHER pass, no EXPORT change. The design that was ready (for the record, not
built): GATHER files one observation per production box from a second detector pass on the cell rebuilt at x0+1..x1+1 (never in the
glyphs); EXPORT applies it only at the last write of a note/rest (`_measure_events_xml` / `_rest_xml` / `lilypond._lily_event_status`,
under a new key no reader before render sees, so EVALUATE / INFER / bar arithmetic cannot differ), skipping notes already blue and notes
in red bars.

## Measure (a)-(e), landing test, sheets
Not run: no build. No page reads, no `bar_truth compare`, no `judged score-file`, no timing, no `staged.check`, no PNGs in
`2543-sheets/`. Landing test: not applicable (built nothing). By the Step-0 numbers it would have failed "at least 25 of 100 hidden
wrong" (the box label reaches 7 of the 30 hidden wrong pitches and rests it can see; only 31 of the 100 hidden wrong are pitches or rests
at all -- the rest are ties 23, dynamics 16, slurs 16, ...).
Ties (asked, not built): out of scope by design; 2.535's file-level x+1 table has tie 0.364 vs 0.151 (x2.4), the weakest separation of
the event kinds.

## Not run / not done
- Fast tier NOT run (the coordinator's change: no full tier; and no code under `tools/` changed, so no test file applies).
- No ink-overlap matching (records carry no raster); no x-1 / x+2 box arms (the build was one +1 pass).
- No tiles to Sean: no question his bars do not settle. The open question for the manager is whether a whole second read per page (2.535's
  form, about double the page time) is worth putting to Sean; the cheap box-level form is measured and does not carry the signal.

Branch sha: e3336138a (lane-2.543; this line added in the follow-up commit).
