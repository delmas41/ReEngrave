# 2.438 — a hollow head is a head (STAGED GATHER stem-end head reader)

Built OFF behind `OMR_HOLLOW_HEAD_AT_STEM_END`. Written by the manager from the lane's
report (the hook refused the lane's own write). Branch `lane-2.438` at ea728ae5f.

## Cause

The three refusal names on Litolff's unread bars (too_narrow, owned by another staff,
no head box) are one failure in the STAGED GATHER stem-end head reader, which was built
for black heads and assumes one in two places:

1. It reads the head at the stem's tip. A half note's stem runs through the ring, so the
   tip sits 0.25-0.75 sp past the head's centre; the read sees a black sliver, boxes it
   black and refuses it too_narrow (10/1/10/1: tip 0.81x0.44 sp filled; 0.5 sp back a
   1.69x1.19 sp ring).
2. The stem finder's pair-rule and cell-edge refusals are lifted only by a detected head
   box. The ring's thick wall counts as the "pair", the stem is refused, and nothing reads
   the head.

**Process lesson:** a reader tested on one kind of mark carries that kind into steps
that are not about the mark (where the seed goes, what lifts a refusal). The record names
the downstream refusal, never the upstream assumption: trace a lost mark from the stage
that should have seen it.

Split of 20 random unread Litolff bars (seed 2438): 12 reached (5 cause 1, 7 cause 2);
not reached: duration narrowed 2, no ring found 4, key claim 1, half-note stem boxed as
a quarter rest 1, tremolo 1.

## Fix

- No ring at the tip: re-read with the seed 0.25/0.5/0.75 sp back along the stem. A black
  head is never re-read.
- Strokes refused only by the pair rule or cell edge are read, and count as a stem only
  under a ring.
- A new ring is at least 1.1 sp wide and its white inside leans 10-60 deg. Both cut-offs
  fitted on Litolff only: CONVENTION ASSUMED / NOT CONFIRMED. Without the lean check,
  naturals, sharps, digits, letters and a rest box were read as rings.
- A re-run box much larger than its ring is re-boxed on the ring's ink (11/1/3/3 had a box
  over two heads, pitched between them).
- Pitch, value and kind readers unchanged; the ring goes through ADJUDICATE like any
  stem-end head.
- Controls are real Litolff pixels (`test_staged_hollow_head_at_stem_end.py`, fixture
  `hollow_head_at_stem_end_2438.npz`): 3 half notes fail OFF and pass ON; 6 never-cases
  (digits, letter c, natural, rest box, sliver, black head) do not change; removing the
  re-seed, lean or width check makes them fail. 60 tests pass.

## Size

Census Litolff pp1-16 (`census.py`, `new_rings_litolff.json`): 92 new rings, 89 half-note
heads on the print by the lane's look; in 47 of 102 unread bars; 17 of 277 unwritten
notes. Brahms barely touched.

## Page read (`--from gather --tag 20261210-night --workers 2`, tree fb926d119)

- Litolff pp5/10/11: notes +20 -2 (17 new half heads, written blue), unread bars 54->37,
  red bars 48->47, notes not written 641->639; ties +8 -2, slurs +17 -5; words -19 are
  unread markers going away.
- Brahms p6 (round 1 only, before the width check and box fix): no change, red 26->26.
- Judged right->wrong 0 on both plates (220 Litolff, 205 Brahms tiles). No OCR failures.
  No question for Sean arose.

## Not verified / not reached

- 19 of Sean's 26 judged-wrong hollow tiles are a second mechanism: the detector boxed the
  hollow head and ADJUDICATE refused it (duplicate, stacked duplicate, cut piece) or gave
  it 1 beat from a black-class box. Next lane.
- Two rings refused at ADJUDICATE: per-box `head_ink` reads ring + stem edge 1.78-1.84 sp,
  over the shared 1.75 cap (unchanged; widening needs both sides measured).
- On a stem with two heads only one head is written.
- New pitches checked only as heads on the print, not note by note.
- Brahms not re-read on the final tree.
