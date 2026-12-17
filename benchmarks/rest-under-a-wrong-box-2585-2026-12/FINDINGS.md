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

## Follow-up: where the other ten Litolff bar-start rests on pp 2-3 are first lost (the lane, from files on disk, nothing new run)
Of 2.583's 11 group-6 rests, the pipeline with (c) reads one (2/0/1/5). The other ten:
- NEVER A CANDIDATE, 7: the rest's ink TOUCHES another mark printed at the same beat and is read as one piece --
  bar 18 on Flutes, Oboes and Cellos & Basses (2/0/0/1, 2/0/1/1, 2/0/10/1: the rest stands on the `p` the system
  prints there; boxed as a double sharp / dynamic / accidentals); Bassoons 37 (2/1/3/3: a quarter rest split and
  joined to the clef that follows); Trumpets 46, Clarinets 68 and 70 (2/1/5/12, 3/1/1/3, 3/1/1/5: only ledger-line
  boxes and an arriving tie at the bar's start; NOT confirmed, needs three crops).
- LOST OUTSIDE THE REST READER, 3: Cellos & Basses 82 (3/1/7/17: boxed an arpeggio, the guard 2.585 would not
  relax); Oboes 21 (2/0/1/4: the rest IS read; the chord beside it is valued a half for a quarter, so the rest has
  no room -- 2.583 group 5); Clarinets 32 (2/0/2/15: the rest IS read; a false whole rest in the same bar makes it
  overfull and red).
WHAT THEY SHARE (the lane): the place -- the first beat, where entry dynamics and clefs are printed -- and the
mechanism -- touching ink read as one piece. The unboxed-rest reader starts from connected ink pieces, so a rest
that touches a neighbour is never measured; (c) only separates pieces that sit close. A fix would separate by
stroke, not by piece (the page stroke map already does).
MANAGER (OURS): this is the same wall as the touching heads (Litolff MERGES: an ink component is not a mark), met
from the rest's side. Not opened as a lane: 7 rests, 3 of them one bar.
