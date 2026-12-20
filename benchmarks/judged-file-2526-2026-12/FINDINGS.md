# 2.526 -- Sean's judged answers against the written file

Cause: `judged score` reads the record, so a lane that only changes EXPORT (2.519) had no third measure. Lesson: a measure must read the stage the lane changes.
Command: `python3 -m tools.omr.staged.judged score-file [OFF.musicxml] ON.musicxml --doc litolff|brahms` (`tools/omr/staged/judged_file.py`, docstring is the spec).

## Saved 20261213-night exports (`rank/{litolff,brahms}.tag-all.musicxml`), answers by kind
Litolff: value right 59 / wrong 0 / not written 8 / marked 34 / no place 118; rest 7/0/0/0/24; not a note 39/1/0/2/30; is a note 1/0/0/12/0; arc 9/0/0/0/16. TOTAL 115/1/8/48/188.
Brahms: value 38/0/1/8/132; rest 8/2/0/0/30; not a note 51/0/0/0/26; arc 3/0/0/0/11. TOTAL 100/2/1/8/199.
No place, by reason (Litolff / Brahms): tile window not the mark's box 85/77; no page box 67/63; no glyph or cell subject 14/22; several values in one answer 6/19; bar-level 11/17.
The 2 Brahms wrongs are the whole-rest answers of 2.96-review 5 / 2.98-review 11 (p22 cell 0/2/8: the file writes a whole-bar rest AND two quarter notes in that bar).

## Planted faults (from real tiles, `tools/omr/tests/test_judged_file_2_526.py`)
drop a note -> not written; change a value -> wrong; tie -> slur -> wrong (or marked, would be wrong, in a red bar); a note from ink he says is no note -> wrong; rest -> note -> wrong. Three mutants of the comparators fail the tests.

## 2.519 (wind and brass voices) off / on, saved night record, tree origin/lane-2.520
Both plates, all pages: right->wrong 0, right->marked 0, right->not written 0, wrong->right 0, other changes 0. The files differ (`<voice>2` Litolff 845 -> 2500, Brahms 689 -> 4475) but no judged answer with a place sits on a changed note.
