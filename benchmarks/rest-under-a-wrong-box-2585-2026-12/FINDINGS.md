# 2.585 -- a printed rest at the start of a bar: the three connects 2.561 found (2026-12-16)

Lane `origin/lane-2.585` e106f495a (Opus, about 2.5 hours). The lane's numbers; filed by the manager from its report.
STAGED GATHER, flag `OMR_REST_UNDER_A_WRONG_BOX`, default OFF, in `gather.gather_unboxed_rest_ink` only (LEGACY does
not call it; checked on the branch: no LEGACY file names the flag).

## Cause
The quarter-space join in the rest reader joins an eighth rest to whatever sits within a quarter space of it -- an
`ff`, a clef change, a stem, a double sharp. The joined shape is then too big for a rest, nothing is filed, and the
next note slides early. The rest's own shape was never measured. Wrong-kind boxes are a smaller cause on our plates.

## Process lesson
Measure a mark on its own before joining it to its neighbours. A join is a guess about what belongs together; keep
the pieces that fit the window on their own.

## The three connects, micro-tested on real pixels
- (a) a refused rest box releases its ink: NOT built. 2 rests on the whole Litolff movement (9/1/7/8, 10/0/1/7);
  two more places also carry a notehead box on the ink. No false rests.
- (b) a stemless flag or eighth-shaped arpeggio gives way: NOT built. 1 judged place (7/1/1/5); three more
  candidates never shown to read end to end (the flag test needs page strokes no saved record holds). Relaxing the
  arpeggio "no chord" guard is REJECTED: a false rest at 6/0/8/8 (a sharp beside its head).
- (c) a rest-sized piece is measured alone before the join: BUILT OFF. Rule: a rest-sized piece of ink is read on
  its own before it is joined to a neighbour; never a piece another box already reads, never outside the rest
  window. Gained, all eighth rests: 2/0/1/5 (2.561 no.3; through the whole pipeline), 7/1/3/7 (no.19), 5/1/0/0,
  8/1/0/13, 8/1/1/13 (reader-level probe only). False rests: none at 2.561's 17 no-rest places, none in the bar truth.

## Measure (small gathers OFF and ON on the merged tree, shared commands)
Litolff pp 2-3: pitch unwritten->right 1, value unwritten->right 1, rest wrong->right 1, all in a marked bar;
right->wrong 0, unwritten->wrong 0. Red 17 -> 16, blue 181. Brahms p1: no musical change (red 9, blue 109).
Judged right->wrong 0 on both plates. Flag OFF is byte-identical to main. `staged.check` 246. 18 touched test files
408 passed, 3 skipped, OFF and ON; 2.567's test file unedited. Not run: tiles, the movement, other pages.

## Manager's reading (OURS)
SMALL AND HELD, NOT LANDED: the brief's bar was 3 rests on the judged places; (c) gains 2 there (the lane counted
the movement). The lane was sized on 2.583's group 6 (about 22 length items hanging on a rest missing at a bar's
start); one of them moved. Where the others are first lost was asked of the lane afterwards (see below when filed).
The flag's name describes (b), which was removed; rename before any landing.
