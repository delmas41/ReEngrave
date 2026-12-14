# 2.513 -- the printed marks that are not notes, slurs, ties, dynamics or words: where each is first lost (STAGED). STOPPED AFTER THE TRACE.

Lane-written 2026-12-14, branch `lane-2.513`, main e7056f7bb. Nothing in `tools/` changed.

## Cause, and the lesson
"Other mark's own" is not one cause and not one stage. Litolff p2+p3 (15) and Brahms p1 (30) hold six kinds of mark with eleven different
first losses; the largest single one is 12 Brahms hairpins the page-wide hairpin reader never boxed, and those are three ink situations
(a wedge glued to a slur, a tip at a barline / letter / beam, a wedge carried over a barline), which 2.483 already named. Two items are the
YARDSTICK'S, not the pipeline's: the scorer never reads `<trill-mark>` (the file writes 2 of Sean's 3 trills; scored unread), and one fermata
is written twice because two boxes sit on one printed fermata.
Lesson: the row is a bucket of kinds; a first-loss ranking must be read one kind at a time before it sizes a lane. And a mark the scorer cannot
see (trill, `<ornaments>`) is counted unread however well it is written: list what the scorer reads before counting a kind "unread".

## Current-main read (e7056f7bb; Litolff p2+p3 with pages 1 and 16 as context, Brahms p0+p1; both arms of a no-op flag; the OFF gather of each
plate logged "worker silent for" twice, so the CLEAN arm (ON, 0 lines) is the one scored; OFF = ON on every total checked)
Sean's truth holds Litolff p2, p3 and Brahms p1 (Brahms p0 has no bar truth in `data/hand-truth/bars`).
| page | pitch right / wrong / unread | other marks |
|---|---|---|
| Litolff p2 | 478 / 30 / 23 | fermata 15 right, 6 unread, 1 wrong; staccato 10 right, 5 wrong |
| Litolff p3 | 348 / 33 / 9 | staccato 2 wrong; hairpin 1 unread; clef 1 unread |
| Brahms p1 | 510 / 17 / 26 | hairpin 56 right, 23 unread (13 hidden); grace 6, trill 3, rehearsal 1 unread |
First losses (errors counted once): Litolff p2 116, p3 82 ("other mark's own" 11 + 4); Brahms p1 157 ("other mark's own" 30: 13 hidden, 17 marked,
still the largest row; before 2.483 it was 39).

## The table (night record 20261213 for Litolff, current read for Brahms; hidden = written plain in a bar with no red mark)
| plate | kind | first loss | n | hidden / marked |
|---|---|---|---|---|
| Litolff | staccato written where none is printed | ADJUDICATE `dot_role` accepts a small low-score box (0.25-0.56; 4 `augmentationDot`, 3 `articStaccato`) as a staccato because it is centred and offset from a head (`centred_and_offset_from_a_head`); the print shows no dot (beam ends, stem ends) | 7 | 7 / 0 |
| Litolff | fermata not written | the fermata's owner is a head ADJUDICATE itself refused (a duplicate box: Horns 24; claimed by a rest: Cello & Bass 21; a twin merged into a shared event: Viola 24); EXPORT `fermata_owning_glyph_not_written` | 3 | 3 / 0 |
| Litolff | fermata not written | ADJUDICATE abstains `no_carrier` (nothing to hang on in the bar: Trumpets 24, Timpani 24) | 2 | 1 / 1 |
| Litolff | fermata written twice | GATHER two boxes on one printed fermata, each owned (Timpani 21) | 1 | 1 / 0 |
| Litolff | hairpin | never boxed (Horns 62, the dim after an `sf`) | 1 | 1 / 0 |
| Litolff | clef change | never boxed (Cello & Bass 82; two false `arpeggiato` boxes there) | 1 | 0 / 1 |
| Brahms | hairpin | never boxed (no wedge row in its cell; by cell count, +-1) | 12 | about 9 / 3 |
| Brahms | hairpin | refused at ADJUDICATE `wedge_anchor`: `tip_unbound` 5, `inside_a_word` 2, `no_page_frame` 1 | 8 | mostly hidden |
| Brahms | hairpin | read, bound, its anchor note not written (EXPORT `wedge_anchor_note_not_written`) | 4 | 4 marked |
| Brahms | grace note | no reader exists (2.156 parked) | 6 | 0 / 6 |
| Brahms | trill | written (`<trill-mark>` at Violin I and II bar 8) but the SCORER does not read it | 2 | 0 / 2 (scorer's) |
| Brahms | trill | never boxed (Cello bar 8) | 1 | 0 / 1 |
Hairpin split sums to 24 against 23 unread: the cell-count method is +-1. The 12 never-boxed ones were looked at on 12 tiles: wedges carried in
over a barline (Flute 18, 19, Bassoon 18 look so), wedges inside a slur group (Violin 16, Viola 15), and bar 8's crowded staves (not decidable
by eye). No one mechanism.
Seeded 12 per plate on the print (`sheets/`): Litolff 12 of 12 real (the staccato bars show no dot); Brahms 11 of 12 real, the 12th the trill the
file wrote (scorer's). Well under a third: not stopped there.

## Verdict
STOPPED AFTER THE TRACE. No first loss reaches 10 real cases (8 on one plate) as ONE mechanism: largest are 12 Brahms hairpins never boxed (three
ink situations; 2.483 built the one cause of 10 and stopped), 7 Litolff staccato accepted at ADJUDICATE (one short of 8; one plate), 3+2 fermatas.
Nothing built.
For others: (1) the scorer must read `<trill-mark>` (`bar_truth.part_marks` reads only staccato, slur, wedge, words, fermata) -- 2.507's owner.
(2) The fermata owner picking a refused box is a connect (a decided fermata owner should be the kept twin, never the refused one): 13 of 86 fermatas
on the Litolff read pages, 3 on Sean's bars. (3) Litolff staccato: 7 hidden, all written plain on a box scored 0.56 or lower with no printed dot.

## Not run
Page reads of any change (nothing built); the Brahms trill never-boxed and the Litolff clef / hairpin each seen on one case only; a per-case x
match of the 23 Brahms hairpins to wedge rows (cell counts only); fast tier. Sheets: `/private/tmp/claude-501/s/939606582134/scratchpad/r2513/sheets/`.
