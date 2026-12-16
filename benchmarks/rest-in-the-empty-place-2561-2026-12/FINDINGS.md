# 2.561 -- a rest in the bar's empty place is read from its own ink: STOPPED AT THE COUNT

2026-12-16, Opus. STAGED. Nothing built, no flag. Written here by the manager from the lane's returned report (a
hook refuses a lane's own write of this file); the numbers and the print look are the lane's, not Sean's. Scripts
(`step0.py`, `alone.py`, `look_again.py`, `classify.py`), data (`step0.json`, `print_look.json`, `alone.json`,
`look_again.json`) and the 43 print-only crops (`out/print/2561/`) are on `origin/lane-2.561` (746d382cb).

## Cause and process lesson

The 90 one-line-short bars of census 2.560 are not one loss.

- On the print about half the empty places hold a printed rest: 23 of a seeded 40 (15 eighth rests, 8 quarter
  rests). 16 hold no rest (blank paper 6, a note 8, a clef change, an accidental). 1 unsure. (The census's own
  seeded 12 said 9 of 12: the two samples disagree, and the larger one is this.)
- The 23 rests are lost at FIVE different steps. The largest holds 6 of 23, about 13 of the 90 bars. The stop line
  was 30.
- Neither cause named in the option put to Sean still costs anything on today's tree: the staff-line eraser cut 1
  of the 23 rests into pieces too small to read; the height limit on eighth rests refused 0 (its fix,
  `OMR_EIGHTH_REST_TALL_TAIL`, has been ON since 12-08). Option 1 as briefed reaches about 2 bars.
- "Nothing filed in 35 of 55 front gaps" is true but has three causes. The one that is our own reader's is new: the
  reader joins every ink piece that comes within a quarter space of another one. An eighth rest whose tail nearly
  touches the `ff` below it, or a clef change after it, is measured together with that mark; the joined shape is
  too big to be a rest and nothing is filed.

LESSON. "No reading filed" is not one cause: re-run the reader at the place and see which of its own steps dropped
the ink before naming the stage. A cause carried from an older lane (2.524: the erased image; 2.405: the height
limit) is re-scored on the current tree before it opens a build -- and before it is offered to Sean as an option
(the manager offered both on 2026-12-16 and he chose them; both were already fixed or immaterial).

## The count (Step 0)

Population: the 90 bars with an empty place (census group A with a place at the bar's start or end, 74; group D
with an empty place at the start, 16). A seeded 40 (seed 2561) plus his Litolff p2 bars (p3 has none): 43 places
looked at. His truth confirms the opening `r/8` on Flutes 18, Oboes 18 (p2) and in both voices on Oboes 22,
Clarinets 22, Horns 18, Horns 22; Bassoons 37 (p2) is `r/4`, a quarter rest just before an F clef change.

How the first loss was found: STAGED GATHER `gather_unboxed_rest_ink` re-run on cells rebuilt from the 600 dpi page
as `measure_extractor._build_measure_cell` builds them, with the record's own detector boxes (85 of 90 cells file
the same number of clusters as the night record), each cluster matched to the record's `unboxed_ink_is_a_rest` row.

First step that lost each of the 23 seeded rests (scaled to the 90 bars):
- (a) NEVER FILED: 10 (about 22 of 90), three reasons:
  - (a1) the rest's ink touches another mark (a beam, a stem, an `sf`, the key): one piece far bigger than a rest: 4
  - (a2) the rest is its own piece, but the reader's quarter-space join adds a neighbour (`ff`, `f`, a clef): 5
  - (a3) the staff-line eraser cut it into pieces under the size window: 1
- (b) FILED AND ABSTAINED: 2 (one too wide for the eighth window; one touched by a ledger-line box, 0.001 short).
- (c) ANOTHER BOX HOLDS THE INK AND THE REST READER DEFERS TO IT: 6 (about 13 of 90): a flag box on a quarter rest
  1; an arpeggio box on a quarter rest 2; a clef box covering the rest beside a clef change 1; a rest box that was
  itself refused (`rest_stroke_into_a_head`) 2 -- the unboxed reader calls that ink "already read", so NO reader
  owns the rest at all.
- (d) READ AS A REST AT ADJUDICATE: 5 -- not losses for this lane (the bar is short for another reason, or the
  census does not add an unboxed rest to a two-voice bar).

What each option measures:
- Option 1 as briefed: eraser 1 of 23, height limit 0 of 23: about 2 bars. Reading on the unerased image would make
  (a1) worse, because the staff lines join everything.
- Our own reader fixed at the cause actually found (each piece read alone, no join), all 16 Litolff pages: 4 new
  decided rests, all in short bars (cells 5/1/0/0, 7/1/3/7, 8/1/0/13, 8/1/1/13; only 7/1/3/7 looked at on the print:
  an eighth rest); 0 decided in bars that add up; 26 more rest-shaped pieces appear, every one under an existing box.
- Option 2, the production detector shown only the empty place, enlarged (reader level, weights read-only, staff
  lines kept): at 24 px a space it boxes the right kind on 13 of 27 printed rests, one the wrong kind, confidence
  0.12-0.66; most were already boxed by the production pass and then refused or claimed (step c); it finds only 2
  of the rests that had no box at all. On 17 no-rest places: 1 false rest at 24 px; at 16 px, 4 false whole and
  quarter rests on quarter notes.

Danger side: the no-join reading decides 0 new rests in bars that add up, over all 16 Litolff pages. Brahms not
measured.

STOP: no single step loses 30 of the 90 bars; (c) and (a2) fixed together reach about 25, under the test's 40.

## What a next round could build (the lane's, not put to Sean)

1. A rest box refused by one reader must not hide the rest's ink from the other (2 of 23).
2. A flag box with no stem, or an arpeggio box with no chord beside it, gives way to quarter-rest-shaped ink (2.334
   and 2.339 do this only after the other box's own decision has refused it) (3 of 23).
3. Measure a rest-sized piece alone before joining it to a neighbouring mark (about 4 bars measured, danger 0).
Together about 25 of the 90 bars at most; the rest are bars that hold no rest at all (about 40%) or rests already
read.

Prior work checked: ink-rules rows 50, 74, 75, 77, 78; 2.99 (the unboxed-rest reader); 2.334, 2.339; 2.405 (ON);
2.206 (eraser fix, ON); 2.524 (re-scored: 1 of 23 eraser cuts); 2.531 (untouched; 2.524's three unread half rests,
Trumpets 46, Clarinets 68 and 70, are its ground and still unread on the 12-15 read).

## Not run

No gather, pipeline page read, OCR, record load or re-adjudicate; no tests, no `staged.check` (no code changed);
nothing on Brahms or Mozart; of the 4 new no-join rests only one looked at on the print.
