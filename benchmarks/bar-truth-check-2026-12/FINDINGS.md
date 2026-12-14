# 2.475 — Sean's bar truth as a standing check, pitch included (tooling only; no reader, no exported byte)

Manager-written from the lane report of 2026-12-13. Branch `lane-2.475` 8f00f1029. Module `tools/omr/staged/bar_truth.py`
(`score`, `compare`, `naturals`, `refresh`); controls in `controls.py` beside this file. Truth = Sean's answered bars.

## Cause and lesson
- The replay of Sean's answers (`judged`, `judged_claims`) never compares pitch; the 2.448 scorer matched a bar by measure number, which
  drifts on the whole-movement file. This check matches BY PLACE: each written note's `rg` stamp gives (page, system, staff, cell), so it
  works unchanged on a page read, a lane arm and the night file. Padding bars with no glyph take their place from their part's sequence
  only when both neighbours agree; a bar is chosen by its stamped pitched notes first (a part's padding rest carries another staff's stamp).
- **What it still cannot see is the lesson:** truth covers Litolff p2, p3 and Brahms p1 only. Brahms p22, where 2.453's wrong cello clef
  sat, has no truth -- this check would NOT have caught that error. A gate's number is only as wide as the pages and kinds it names.

## Built
- Kinds: pitch, value, rest, extra, tie, slash, slur, staccato, dynamic, word, hairpin, fermata, clef; each wrong split plain / blue / red;
  each move between two arms listed by place (right->wrong, wrong->right, unwritten->wrong, right->gone).
- `data/hand-truth/bars/` on the branch: read-only copies (manager checked: blob-identical to `origin/claude/bar-truth-2448-e2cf67`);
  `bar_truth refresh` re-copies with `git show`. `truth_store.py` not copied (needs the 125k-line `TRUTH-STORE.json`).
- Sean's 12 naturals: kind `natural`, found by cell plus overlapping page box, never by glyph id alone.
- Wired: `lane_report` (a section under each plate's judged lines + a closing `BAR TRUTH CHECK` line); `compare_20261029.sh` section 4b;
  `readme_20261029.py`; a paragraph in `docs/measuring.md`; registered in `reach.NOT_A_STAGE`. 9 fast tests.

## Controls (the lane's runs)
- (a) PASS: on real page reads all 13 kinds equal the session's `score.py`. Litolff p2 pitch 37 wrong / 33 unread / 461 right, tie 4/17/50;
  p3 (`--context 2`) pitch 41/14/335; Brahms p1 pitch 24/28/501. Read note by note (the scorer read ties per chord) p2 ties are 11/17/43;
  `--legacy-chord-tie` reproduces the old reading.
- (b) PASS, one difference explained: page read and whole-movement file give identical items on Litolff p2 (1554) and p3 (1182); Brahms p1
  differs in 1 of 1753 (one tie, beat 0 E4, system 1 staff 6 cell 7: the page read re-adjudicates, the file is the saved verdicts).
- (c) PASS: 12-10 -> 12-13 ties wrong->right 9 (Bassoons and Viola 36; Flutes 52, Cello&Bass 49, Clarinets 53, Horns 53/54/66/67); arms
  swapped, the same 9 go right->wrong.
- (d) PASS: all 12 naturals score WRONG on the 12-13 night (and 12-10): 9 plain, 3 blue; 11 Brahms, 1 Litolff p2.

## 12-10 -> 12-13 on Sean's bars (12-10 record re-exported by the 12-13 tree, like with like)
| plate, kind | moves |
|---|---|
| Litolff p2+p3 pitch | right->wrong 0; wrong->right 3; unwritten->wrong 1; wrong->gone 1 |
| Litolff p2+p3 tie | wrong->right 9; unwritten->wrong 1 |
| Litolff p2+p3 value | right->gone 1 |
| Litolff p2+p3 slur | right->wrong 1; wrong->right 2 |
| Brahms p1 pitch | right->wrong 0; unwritten->wrong 1 |
| Brahms p1 extra | right->wrong 4 (all plain); wrong->right 5 |
| Brahms p1 slur | wrong->right 2; right->gone 2 |
| Brahms p1 hairpin | right->gone 1 |
Against the 12-13 night, all written plain: Litolff p3 Clarinets bar 54 beat 0 (Sean F5; nothing before; now G5). Brahms p1 Flute bar 9
beat 1.5 (Sean Ab6; nothing before; now a rest); extras Flute bar 9 Ab6, B5 and a rest, Bassoon bar 11 B3. With 12-10's own night file
also Litolff p2 Viola bar 45 beat 0 (Sean Eb3; nothing before; now a rest).

## What it cannot see
- Pages without truth (everything but Litolff p2, p3, Brahms p1). The frozen sample holds Litolff p2 only, so a lane report scores one
  page of three unless p3 and Brahms p1 are read too.
- Kinds his answers do not sweep: stems, beams, flags, dots as their own kind; clef/key/meter where his bars carry none.
- A page read with no meter page loaded writes whole rests as four quarters: p3 needs `--context 2`.
- The naturals only where the arm holds the page.

`staged.check` TOTAL 251 -> 251. Not done: `docs/data-flow.md` not regenerated (the module reads only MusicXML); the full lane report was
not run end to end (wiring exercised through `moves_for_arms`, `lines_for_report` and the tests).

## Manager's check (2026-12-13)
Re-ran `compare` on the 12-13 compare's traced `rank/*-all` files for both plates, the swapped arms and the naturals: every figure above
reproduces. The check needs the TRACED export (rg stamps); on a plain night MusicXML it sees no truth page. It first printed "right->wrong 0
on page(s) NONE" there, which read like a pass; fixed at 47d6429e9: it now prints `BAR TRUTH NOT CHECKED`, no figure, and exits 1; where
only some truth pages are held the closing line names the pages NOT SEEN. A check that saw nothing must not print a zero.
