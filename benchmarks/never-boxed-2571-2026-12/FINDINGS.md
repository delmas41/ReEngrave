# 2.571 -- the notes and rests nobody boxed: what they share, and why no second look found them

Filed by the manager from the lane's report (Opus, 2026-12-16). STAGED GATHER (detector, second-look readers); a trace,
nothing built. Scripts, data, sheets and KEY.txt: `origin/lane-2.571` a2c9f1bb0. Inputs, read only: the 2.563 ledger and
its page extracts (Litolff pp 2-3 from the 20261216-night record; Brahms p1 from `read3/on`), the page renders, the
production weights the records name.

## Cause and process lesson
Nearly half the never-boxed marks are one thing on the page: A HOLLOW HEAD THAT IS ONE OF TWO OR MORE NOTES ON ONE STEM
(a second or a third). The detector sees every one of them below its line (0.09-0.23). The chord rescue (2.268 / 2.461)
finds a candidate on 8 of the 9 and refuses each one, because the two hollow rings touch and their joined ink fails its
one-head tests ("ink centred on another step", "too wide", "an upright through it", "across the stem").
LESSON. Sorting the losses by the stage that dropped them gave "many small causes". Sorting them by what the page shows,
and re-running the detector under its line on the pipeline's own bar picture, gives one likeness covering 45% of them
against 7% of the marks read right. Trace a lost mark to what the readers saw below their own lines, not only to what
they filed above them.

## The population (his bar truth; nothing written at its place)
A mark counts as boxed when a production detector box of its own kind, in its own staff's bar picture, holds at least
half of its own ink pixels. Truly not in the file: Litolff p2-3 31, Brahms p1 14. Never boxed in their own kind: 18 and
1; plus 1 written at another beat. The 20: no box at all 10; only a second-look reader's box 5; a production box of
another kind 3; a box from the staff above 1; inside a larger flag box 1.
Reconciliation: 2.563's 17 -> 19 (a stricter test both ways); 2.564's "at least 21 of 39" on Litolff pp 2-3 was a
bar-level test (here 19 of 39); 2.564's "at least 12 of 39" on Brahms p1 is 1 here: most Brahms misses were boxed and
written at another beat.
The happier contrast: 83 marks read right were written from a second-look box alone (Litolff 77): stem-end rescue 32
(3 hollow chord heads), chord rescue 26 (14), detector views 12, low-confidence rescue 13 (5).

## What the detector saw (production weights, the pipeline's own bar picture, floor 0.05)
The cut was proved by re-running at 0.25 against the record's boxes: 102 of 103 pictures match every box exactly.
| what it saw | lost (20) | rescued (83) |
|---|---|---|
| a box of its own kind, below 0.25 | 13 (all 9 hollow chord heads) | 41 |
| a box of another kind (whole rest 2, flag 2, head over a rest 1) | 5 | 7 |
| swallowed in one tall box over two heads | 1 | 4 |
| nothing mark-sized | 1 | 31 |
19 of 20 lie inside their bar picture. On Litolff, hollow heads in chords that were read right score a median 0.45 (49 of
123 under 0.4); single hollow heads 0.49; black heads 0.73-0.79.

## Why no second look found them
- 2.52 empty-bar search and 2.55 low-confidence rescue: look only in a bar with no head or rest box, so skipped 16 of 20.
- 2.268 / 2.461 chord rescue: saw a candidate on 12 of 20 and on 8 of the 9 hollow chord heads, and refused: ink centred
  on another step 6, across the stem 4, an upright through it 3, stem not at the ink edge 3; once or twice each not a
  head wide, a barline not a stem, not oval, too wide, no stem joins it.
- 2.179 stem-end rescue: silent, the shared stem already carries a head.
- 2.444 chord rings: boxed both Flutes bar 44 heads; both refused at ADJUDICATE `stem_end_ink_unladdered`.
- 2.172 detector views, 2.99 unboxed-rest reader: nothing near. Re-centre and the splits need a box on the mark.

## The groups (lost against read right with their own box, n = 1,753; Litolff in brackets)
1. A hollow head in a chord (a second or a third on one stem): 9 marks. 45% against 7% (47% against 11%). HOLDS.
2. A head the detector boxed as something else (whole rest, flag, a tall box over two heads, the staff above): 5 marks.
3. A rest of the resting player, or a rest wedged against a chord or the other voice: 6 marks. 20% against 3%. HOLDS, small.
Other: hollow head, any 50% against 12% (holds); a second beside it 15% against 1% (holds); within 1.5 space after the
barline 20% against 14% (weak); on ledger lines 10% against 15% (no).
THE STUB TEST (2.565's likeness): 65% lost against 59% read right; joined to a barline 0 of 20. DOES NOT HOLD.

## Size on the movements (size, not right or wrong)
Hollow-head candidates under the line on a stem a boxed head shares, refused by the chord rescue: Litolff 629 (16
pages), Brahms 432 (27 pages); median score 0.11. On Litolff pp 2-3 there are 87: 7 on truly lost heads, 31 on heads
already read right, 49 on neither. Lowering the line alone does not separate them.

## What would find the largest group (not built here; ROADMAP 2.573)
A second look from the ink, in the chord rescue, which already has the candidate: where a hollow head is read on a stem,
a second hollow ring touching it one or two steps away (above, below, or across the stem for a second) is the chord's
other note; never where the ink is one ring, never over blank paper, never a ring another mark's box holds. Or labels
for the detector (hollow heads in seconds and thirds, a few hundred): Sean decides any training.

## Not run
No gather, page read or OCR; no tests or `staged.check`; group 3 not sized on the movements. Unsure tiles: sheet 3
tile 4 (Cello bar 18), sheet 2 tile 2.

## CORRECTION (2026-12-16 evening, from lane 2.573's pixel look)
The PAGE LIKENESS stands (a hollow head in a chord: 9 of the 20, 45% against 7%), and so does "the detector scores
them under its line". The MECHANISM given above ("the two rings touch, so the chord rescue's one-head tests refuse
them") DOES NOT HOLD: on the pixels none of the 9 is a closed second ring touching a read one -- 5 had a second-look
box and were lost later, 1 was boxed black and dropped for value, 2 are worn open rings, 1 stands a sixth from its
mate. See `benchmarks/chords-other-hollow-head-2573-2026-12/FINDINGS.md`. The proposal above is withdrawn.
