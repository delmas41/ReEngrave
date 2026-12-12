# 2.437 -- THEME 1: printed flags, dots and beams joined to their notes by ink (STAGED ADJUDICATE)

Written by the manager from the lane's report (a hook refused the lane's FINDINGS write). Built OFF: `OMR_DOT_JOINS_BY_INK`
(`adjudicators/rhythm.py` `_attached_dots`, `aug_dot_join.missed_dot_mark`), commits 4b2830fff, b03888d2f.

## Cause and process lesson
The theme is several causes, not one mechanism. The 2.435 scoreboard sized it partly from the export counter
`augmentation_decided_but_unattached` = 1260 (Brahms): that is a ledger count, not lost dots -- 635 name foreign ghost heads whose real
head IS dotted, 547 name heads owned by another staff (533 of those owners dotted), 38 duplicate/superseded rows; ~30 are real. Third time
this counter has misled a lane (2.127, 2.234). LESSON: a bookkeeping counter is not a loss; size from the written file and the print.

## Split (whole Brahms night; theme size per scoreboard ~241 B / ~156 L)
- Dot read and decided but not joined to the written note: ~30-40 Brahms, ~0 Litolff. ~10 a twin box on the same head (or a rest box over
  it) won the dot; 7 EVALUATE `stem_value_follows` copied an undotted half twin's value; 10 the dot names a foreign ghost whose owner twin
  is plain; a few unboxed dots refused `read_by_a_box` only because a slur/beam box covers them.
- Never read (the bulk): dot never boxed or boxed as another class (~7 of 15 sampled); slur at the stem tip counted as a hook (26); a speck
  or staccato taken as the dot (4 sampled bars); Litolff lone eighths -- no flag box and the tip reader abstains, so plain quarters are
  decided (549 L, 422 B) -- but 30 random crops show these are mostly REAL quarters.
- `beams_ambiguous` and tremolo-as-beam: already handled by 2.407 r6 and 2.423.

## Built (the largest joinable part)
A dot belongs to the printed head it stands beside, whatever boxes stand on that head: a box whose centre is in the middle of this head
(0.25 of its width/height -- our number) counts as the same note; slur/tie/beam/hairpin boxes no longer make an unboxed dot "read by a box".
Never: another staff's head, a refused head, a chord second or neighbour. Tests: `test_dot_joins_by_ink_2_437.py` (12, real Brahms p16
rows; never controls pass); 104 neighbouring dot tests pass OFF and ON.

## Measure (ADJUDICATE replay of 20261210-night rows, OFF vs ON, by glyph id)
Brahms 12 pages: 38 durations changed, 27 reason only. Litolff 5 pages: 0. Every value change cropped: right quarter -> dotted quarter at
16/1/12/1/5, 16/0/4/11/8, 11/1/12/9/0; narrowed to dotted quarter 25/1/0/9/16; hidden error now marked (plain -> narrowed) 12/0/5/4/11,
5/0/11/0/8; five half -> dotted half (15/0/7/8/1, /7; 11/0/2/9/3, /7, /12) where the dot is right but the print shows BLACK heads -- the half
is a false hollow box (2.438's theme). Judged right->wrong 0 (no judged tile on a changed note). Page read (Brahms p2 8 11 16, --from gather)
queued behind other reads.

## Not built
Litolff lone-eighth flag (mostly real quarters on the print; cause is the detector/flag reader). Never-read dots: detector, 2.359, stem-tip reader.
