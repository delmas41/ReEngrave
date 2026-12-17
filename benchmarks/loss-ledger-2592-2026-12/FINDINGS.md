# 2.592 -- one ledger of every lost or wrong mark on Sean's three pages (2026-12-16; a census, nothing built)

Lane `origin/lane-2.592` 101a7214b (Opus): scripts, `ledger.json` / `ledger.csv` (one row per item, the same columns
for every kind), `summary.txt`, `groups.json`, `ink_join.txt` under this directory ON THE BRANCH; four print sheets
and `KEY.txt` in `out/print/2592-ledger/`. The lane's numbers; filed by the manager. Baseline: the saved page
records (`read3/on`, Litolff pp 2-3, Brahms p1) re-adjudicated and exported on main bce83ec23, no gather.

## The population
472 wrong or unread items (Litolff p2, p3, Brahms p1; about 32 too many on Brahms, see Cautions): 319 FIRST LOSSES
(169 hidden) and 153 that HANG ON another lost thing (77 roots: a note NOT WRITTEN 41 -- alone 22, one of a chord 19;
written at the WRONG PITCH 28 -- a step off 17, the accidental only 9, further 2; written as a rest 4; other 4). 145 of the 472 are written WRONG rather than missing (68 hidden).
3,840 items right, measured the same way. 10 rows are slips in the bar truth.

## Where they are lost (every row; hidden in brackets)
| last stage alive | note | rest | tie | slur | dynamic | word | hairpin | other | all |
|---|---|---|---|---|---|---|---|---|---|
| PAGE (never boxed, no reader) | 4 (2) | 7 (3) | - | 1 (1) | 2 (1) | 7 (6) | - | 17 (8) | 38 (21) |
| GATHER | 34 (10) | - | 4 (4) | 11 (11) | 16 (10) | 12 (7) | 6 (5) | 10 (10) | 93 (57) |
| ADJUDICATE | 60 (25) | 9 (0) | 20 (12) | 29 (11) | 10 (6) | 2 (2) | 7 (5) | - | 137 (61) |
| EXPORT | 20 (1) | 12 (1) | - | - | 1 (1) | 3 (3) | - | 5 (5) | 41 (11) |
| HANGS ON ANOTHER | 77 (13) | - | 47 (19) | 12 (5) | - | - | 8 (1) | 9 (7) | 153 (45) |
| the truth's slip | 5 | - | 1 | - | 1 | - | 3 | - | 10 |
READ AT GATHER AND THEN DROPPED OR TURNED WRONG LATER: 203 of 319 first losses (64%; 94 hidden) -- 137 at
ADJUDICATE, 41 at EXPORT, 25 inside GATHER. Never read as itself: 60 (34 hidden). Written from another mark's ink: 46.

## Groups by (stage, reason), pooled over kinds, first losses
90 (38 hidden) ADJUDICATE, decided to the wrong value (note 59 -- a head a step off, a wrong accidental; slur 13,
rest 9, tie 8, word 1) | 46 (22) GATHER, another mark's ink written as something not printed (note 18, dynamic 9,
staccato 7, slur 7, word 2, trill 2, fermata 1) | 28 (17) PAGE, printed and never boxed (slash 8, rest 7, note 4,
word 3, ...) | 28 (11) ADJUDICATE, an arc traced and its binding left open (slur 16, tie 12) | 18 (15) GATHER, seen
and given up (word 10, tie 4, slur 4) | 17 (0) EXPORT, written at another beat of the bar (rest 11, note 6) | 16 (8)
GATHER, one box over two heads | 12 (0) EXPORT, a note's length left open and the note dropped | 11 (11) EXPORT,
kept and decided, then not written (fermata 5, word 3, ...) | 10 (4) no reader for the kind (grace 6, word 4) |
dynamic letters miscounted 7 + 4 | hairpin read and not bound or written 7 | hairpin joined to another mark 6 |
given to the other staff 4 | refused as part of another mark 4 + 1.

## The lane's fold into six themes (OURS; first losses) -- WITHDRAWN AS A LIKENESS: Sean, shown sheets of T1 and T5, 2026-12-16: "I don't see any consistency" (DECISIONS)
T1 two marks at one place 103 (51 hidden; notes 61, dynamics 23, staccato 7, hairpins 6, words 3, trills 2,
fermata 1; 63 more items hang on these) | T3 an arc not tied to its notes 65 (39) | T2 the bar's time 47 (6) |
T5 read, then held back by a rule 44 (26) | T6 never seen or no reader 29 (16) | T4 the sign beside the head 21 (12).

## Likenesses, share of the lost against share of the right
| likeness | lost | right | verdict |
|---|---|---|---|
| a refused box over its place | 36% | 15% | holds (rests 46/18, notes 29/10) |
| (notes) another head's box within one step | 42% | 27% | holds, WEAKLY |
| (marks) its ink runs into another mark | 70% | 58% | holds for hairpins 54/25, words 57/33, dynamics 76/52; FAILS for rests 29/51 and arcs |
| any other kind's box over its place | 77% | 47% | holds for rests 75/23 only |
| the bar's time slid | 10% | 1% | holds (rests 32/1) |
| two voices in his bar | 31% | 13% | holds (rests 79/13, dynamics 55/14, slurs 24/5, words 25/4) |
| a two-player wind or brass staff | 63% | 47% | weak |
| between two staves, given to the wrong one | 2% | 0% | fails as a large cause (5 items) |
| a note inside the staff lines | 55% | 71% | fails (the other way round) |
| near a barline | 1% | 3% | fails |

## What needs a reading and what only needs a mark
Marking instead of dropping needs nothing new for the 22 EXPORT losses of T5 or the 28 open arc bindings of T3:
the reading is already in the record. T1 and T6 need a reading first.

## Cautions (the manager, OURS)
- T1's 103 leans on notes (61), and for notes the likeness holds only weakly (42% against 27%): "a head decided a
  step off" (59) is the largest single group and the root of most of the 153 dependents; whether it is the same
  thing as the touching dynamics and hairpins is NOT shown.
- THE LEDGER'S BRAHMS FILE IS NOT MAIN'S (corrected the same evening; the manager first misread this as a fault of
  the 2.568 + 2.581 landing -- it is not). The lane's own `dump.py` re-adjudication writes Brahms p1 with 204 wrong
  or unread items (142 first losses); the lanes' usual driver (`lane_report`-style `arm.py`: `rebuild_gather` then
  `run_stages`) on the SAME record and the SAME main writes 172 (124 first losses), exactly the manager's earlier
  score. Controlled check on main (`scratchpad/regress/`): main before the landing -> main now, Brahms p1:
  right->wrong 0, unwritten->wrong 0, unwritten->right pitch 4, value 4, tie 1 (+1 wrong->right), hairpin 1 -- the
  landing's +11 HOLDS. So about 32 Brahms rows of this ledger (Oboe 11, Bassoon 11-13, Flute 12; most of them in
  T2 "the bar's time") are an artifact of the lane's dump script, and the true population on main is about 440,
  not 472. Litolff matched within 1-4 items a row. Brahms rows to be rebuilt from the right driver.
  LESSON (the manager): a file made by another process is not a baseline; the 10-minute controlled run came after
  the claim instead of before it.
- A mark's place is found by a search window per kind; arcs from their start end only; 58 rows of dynamics, words
  and hairpins take other lanes' traces (the ledger's own trace gives the same reason for 30, the same "was it
  read" for 46); 45 lost marks have no box and no ink measure. Sheet boxes loose: sheet 1 tile 4, sheet 4 tiles 1
  and 9 (the `arco` boxes); sheet 2 tiles 4 and 6 are one arc.

PROCESS LESSON (the lane): seven lanes each traced one kind of mark and each found its own small cause; in one
table most of it is read and then lost at one of two places (deciding, writing), and the dependents hang on a few
roots.

## Round 2 (2026-12-16 evening): Brahms rows rebuilt on main's real file; sheets of the root notes (`origin/lane-2.592` 7e46e308a)
WHY THE FIRST BRAHMS FILE WAS WRONG: the lane's `dump.py` exported the saved record's OLD verdicts -- it never
cleared them or called `rebuild_gather` / `run_stages`. Rebuilt with the lanes' driver; the musicxml is
byte-identical to the manager's controlled main arm.
TOTALS ON MAIN (these replace the figures above): 440 wrong or unread items (204 hidden) = 301 first losses + 139
hanging on 72 root notes; 3,866 right. Read at GATHER and lost later: 188 of 301 (62%). Last stage alive, all
kinds: PAGE 39 (21 hidden), GATHER 89 (57), ADJUDICATE 128 (62), EXPORT 35 (11), HANGS ON ANOTHER 139 (46), truth
slips 10. Largest (stage, reason): decided wrong 81 (39 hidden); another mark's ink written as something not
printed 42 (22); never boxed 29 (17); an arc's binding left open 28 (11); seen and given up at GATHER 18 (15); one
box over two heads 16 (8).
THE 72 ROOTS, four sheets in `out/print/2592-root-notes/` (print only, every tile one staff with clef and key at
one scale, one red box of ours on the head, a caption under the tile): A written a step off 19 | B the accidental
wrong, or written as a rest 13 | C one note of a chord not written 17 | D a note not written, alone 23.
THE MANAGER'S LOOK AT THE SHEETS (OURS, before Sean's): on A, 17 of 19 are Litolff HOLLOW heads, nearly all one
note of a two-note chord on a wind staff held and tied bar after bar (p2 bars 44-48, p3 bars 49-55; the flutes on
ledger lines); C shows the same picture for about 11 of 17 (the other head of such a chord not written). So about
28 of the 72 roots are one passage's one case -- the touching hollow heads that 2.573-2.584 could not part -- and
how much of a whole movement that passage stands for is NOT known. B: the flat or natural is printed beside the
head or carried by a tie and not applied (Viola Gb3 three times; Bassoons A3 twice). D is mixed: black heads in
beamed pairs in Litolff bar 18, two-voice Brahms bars 8-12.
Boxes the lane is unsure of: A13, A18, B3, C1, C9; B11 is an extra note ("printed: none"); D7 and D21 are rests;
D12 marks the place only.

## Round 3 (2026-12-16 night): why the root notes are a step off -- the manager's micro test (Sean: "Yes"; no lane, nothing built)
Sean, on the four sheets: *"Your readings of those pages is right. I am wondering why we are getting the notes off
by a line or a space. Does it have to do with the staff not being straight?"* Scripts: `inkpos/` (they read the
session's saved rasters and the 2.578 trace; kept as the record of the method).
CAUSE, ON THE PIXELS (Litolff p3 Clarinets and Bassoons bar 49, printed row by row): NOT the staff. A hollow head
ON A LINE is cut in two by its line, and on this plate each half between two lines looks like a head IN A SPACE.
Two such heads a third apart put ink in THREE spaces (top half | the two halves that meet | bottom half); the
detector boxes the upper two as two `noteheadHalfInSpace`, and the head's place is its box centre -- half a space
high. The third band, the lower head's bottom half hanging under its line, is outside both boxes. The record's own
ink centre for each box agrees with the box centre (so "ink centre inside the box" cannot help), and
`cv_stacked_head_fit` scores the two spaces above the two lines here (0.87 / 0.91 against 0.82 / 0.76).
TEST 1, a head's place from the top and bottom of its run of ink (`test.py`): NOT CLEAN -- hollow 4 fixed, 23 read
right go wrong; the ends pick up arcs, ledger lines and the next head (the wall 2.573-2.584 stopped at).
TEST 2, THE RULE AS A MUSICIAN SAYS IT (`bands2.py`): a head in a space stays between its two lines; a head on a
line shows on BOTH sides of its line. A head (or a stack a third apart) read in the spaces with head ink hanging
under its lowest line and none above its top line is on the lines one step down; and the mirror cases. Never
where another boxed mark is printed against it; inside the staff only. On Sean's three pages:
  hollow heads: 5 a step off FIXED (Clarinets 49 both, Horns 23, Violin I 36, Bassoons 52), 0 moved the wrong
    way, 0 of 190 read right moved (186 Litolff, 4 Brahms);
  black heads: NOT CLEAN -- 3 fixed, 9 read right moved wrong (8 in Brahms bars 8-9, two voices; not looked at).
NOT REACHED by this cut: the flute chords on ledger lines (5), stacks where one head is right and one wrong
(Clarinets 48, Bassoons 49), Viola 48 (a tremolo slash against it), and sheet C's notes never written.
Oboes 18 and 32 (printed G5, written F5, four black heads) show head ink on both sides of the top line: not this
cause; not looked at.
SIZE, HONESTLY: 5 of the 72 roots today, perhaps 10-15 with ledger lines and mixed stacks; the thresholds (a third
of a space hanging, a sixth clear) were set on these pages and are not measured on another publisher.
