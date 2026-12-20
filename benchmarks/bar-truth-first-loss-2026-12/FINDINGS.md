# 2.507 -- the score against Sean's bars names each error's FIRST LOSS (tooling; `tools/omr/staged/bar_truth.py`; no exported byte)

Lane-written, 2026-12-14. Branch `lane-2.507`. Night export: `library/_shared-records/overnight-20261213-night/compare/rank/{litolff,brahms}.tag-all.musicxml`
(`tag` = the 12-13 night; `base` = the 12-10 night). Reproduce everything below: `python3 benchmarks/bar-truth-first-loss-2026-12/night_controls.py`
(output kept in `night_controls.out`), `controls_2507.py` (each control fails on the base module), `pytest -q tools/omr/tests/test_bar_truth_2_507.py`.

## Cause, and the lesson
The yardstick counted ITEMS (a pitch, its value, its tie, its slash, a mark), matched by time slot, and called each one an error. One wrong
event therefore made many errors: a note missing from a chord took its neighbour's pitch (two errors), a rest boxed over a head moved every
later note of the voice (five unwritten notes and five extras), a tie or slash or dynamic on a lost note counted again as its own. Five
overnight lanes sized themselves on those counts and stopped at step 0.
**Lesson: a score that counts items counts consequences. Count the first loss, and say what hangs on it; a lane is sized by roots.**

## What was built (all in `bar_truth.py`; `written_events` untouched)
1. CHORD PAIRING (`score_bar`): every truth note is paired to the written note of its own pitch and onset first, for the whole bar; only
   then a leftover truth note takes the NEAREST leftover written note at its onset (never the first in order).
2. SHIFTED (`_shifted_overlay`): a truth note not right and a written note no truth note claimed (or one paired wrong more than an
   accidental away) are paired by sequence: same pitch, same value, one time shift d for the run; two or more pairs (or one wholly unwritten
   note against one plain extra). Rests join only a run notes made. Verdicts are NOT changed (`score` counts what it always counted); the
   members carry `via="shifted"`, `shift=d` and `hang` = the one early event (a note or rest that moves time; the head whose slot another
   written note holds; or, none, the run's first note is its own first loss: "shifted: no early event found").
3. DEPENDS ON (`name_first_losses`, run by `score_file`): every non-right item gets `root`, `loss`, `hangs_on`, `root_seen`. value / tie /
   slash hang on the same note's pitch; a tie also on the note it ENDS on (next note of its pitch where its value runs out: same bar, next
   bar, or the next system's first bar on that staff; none in Sean's truth = `stop_unseen`, its own); a mark with a beat (`slur-stop@0.5`,
   `p@0`) on the event at that beat when every note of it is not right; an accidental-only pitch error on an earlier one of the same letter,
   octave and accidental in its bar (a printed sign carries to the bar's end). Marks now carry the beat (`t`).
4. RANKING (`first_losses`, `ranking_lines`; printed by `bar_truth score`): each root once, per page and for all pages held, split HIDDEN /
   marked (in a marked bar, blue or red: Sean sees them), with the count of items that hang on those roots.
5. `lane_report` crash at `bar_truth.py:944`: NOT REPRODUCED. 944 is the `rows.append(dict(... where=ref["where"] ...))` of `compare_items`.
   `moves_for_arms` (the lane report's call) run on all 16 pairs of the night's four arms per plate, with and without symbols hosts: no
   error. The only reads there that can KeyError are `ref["where"]`, `ref["truth"]` (an item without them); now `.get` (pinned by a test).
   The 2.485 round-1 fix (integer tile ids joined as strings) is already on main; if the crash was that one, it is closed.

## Controls (the five hand counts; each reproduced, or the cases looked at)
| control | hand count | tool | verdict |
|---|---|---|---|
| ties hidden on a wrong/unwritten note, Litolff p2+p3 | 32 of 40 | 29 of 38 | All 8 'tie's own' cases of the lane's table are the tool's own too. The 3 missing: Oboes 45 G5, Horns 50 E5 (scored 'start note unwritten' by the old pairing; the note IS written, so the tie is not in error: now right) and Flutes 48 F6 (the same artifact; its tie is now its own, end note on the next line). The hand count was inflated by the pairing fault, which the tool now removes. Off by 3, all three explained by chord pairing. |
| slashes on a missing or wrong chord member | 9 of 15 | 9 of 15 | exact |
| Brahms p1 unwritten pitches written right at a shifted time | 18 of 26 | 16 of 26 | within 2. Per bar: Bsn 11 5 (hand 5), Bsn 12 2 (2), Bsn 13 2 (2), Clar 10 1, Clar 13 2, Horn 8 + Horn2 8 4 (3+1), Flute 12 / Oboe 9 / Timpani 8 / Violin 12: 0 (hand: heads refused, value undecided). The hand table's own 'really absent' column sums to 11, not 8, so the hand figure is 15-18. The tool is not wrong where they differ: no pair of same pitch and value exists in those bars. |
| chord mispairing among Litolff's 42 hidden wrong pitches | 7 of 42 | 7 of 42 | exact (listed in FINDINGS below: Flutes 48 D6, Oboes 41 G5, Oboes 45 Eb5, Bassoons 40 C3, Viola 48 D3, Clarinets 55 Ab4, Horns 50 D5). Old -> new, all Litolff items: 11 unwritten -> right, 13 wrong -> unwritten, 2 unwritten -> wrong; pitch wrong 72 -> 61 (HIDDEN 42 -> 36), right 803 -> 814. |
| (fifth, 2.482's) extras in bars already red | not rerun | | 2.485's, already on main |

Controls that can fail: `controls_2507.py` runs the seven real-bar checks against `origin/main`'s module: all seven fail there, all hold on the new one.

## The ranking, 12-13 night (first losses counted once; HIDDEN / marked)
LITOLFF p2 + p3: 237 first losses from 350 wrong or unwritten items (HIDDEN 156, marked 81).
| first loss | total | HIDDEN | marked | items hanging on it |
|---|---|---|---|---|
| slur's own | 48 | 40 | 8 | |
| note one step off | 33 | 16 | 17 | 27 |
| chord member missing | 30 | 24 | 6 | 50 |
| dynamic's own | 23 | 18 | 5 | |
| note: accidental only | 19 | 14 | 5 | 11 |
| note missing alone | 15 | 0 | 15 | 21 |
| other mark's own (staccato, fermata, hairpin) | 15 | 14 | 1 | |
| rest or value | 14 | 4 | 10 | 3 |
| tie's own | 13 | 9 | 4 | |
| word's own | 10 | 8 | 2 | |
| extra note | 8 | 2 | 6 | |
| slash's own | 6 | 5 | 1 | |
| note written as a rest | 2 | 1 | 1 | 1 |
| note two or more steps off | 1 | 1 | 0 | |
BRAHMS p1: 190 first losses from 297 items (HIDDEN 67, marked 123): slur's own 46 (21 hidden), other marks 39 (hairpin, grace, trill; 18 hidden),
rest or value 26 (1 hidden; 18 hang), words 15, dynamics 14, extras 13 (all marked), tie's own 11, note written as a rest 6 (0 hidden, 41 items
hang on these), chord member missing 5, note missing alone 5, shifted no early event 4, accidental only 3, two or more steps 2, slash 1.
THE THREE LARGEST: Litolff -- the slur's own (48; 40 hidden), a note one step off (33), a chord member missing (30; 24 hidden, 50 more
items hang on them). Brahms -- the slur's own (46), a mark's own (39), a rest or value (26, nearly all marked). Of the HIDDEN losses on Litolff
the order is slur 40, chord member 24, dynamic 18, step off 16, accidental only 14, other marks 14. The tie is NOT among the large ones
once its notes are counted (13 own, 9 hidden); the slash neither (6).

## Not run / limits
- Verdicts of shifted notes stay 'unwritten' / 'wrong' in `score` and `compare` (annotation only): the gate counts are unchanged except
  those the chord pairing moved. A 'shifted' verdict would need a `transition` row; not built.
- Pairing by sequence needs same pitch AND value: a shifted note whose value is also wrong stays its own loss. A run explained by a
  rest of unknown length (`got` 'a rest') has no value to test.
- The accidental-carry rule assumes a sign carries to the bar's end (page-facts); not tested against a bar where the sign is repeated.
- Ties across a system break are looked up on the next system's first bar of the SAME staff index, on the same page only.
- Hand-checked on the print: nothing (tooling, scored against his truth; no crops). The fast tier beyond the three bar_truth files was not run.

## Round 2 -- the slur row counts SLURS (lane-written, 2026-12-14; `bar_truth.py`, tooling only, no exported byte)
Cause (2.512's trace): the row counted slur ENDS matched within a bar by name only, so a three-bar slur was three items and a wrong end inside
its bar scored right; an extra mark never hung on the note it sat on; "hidden" was stamped per end. Litolff's "48" was 24 slurs, Brahms's "46" 30.
**Lesson: a thing with two ends is one item; pair the ends before you score them, and say what the truth could not pair.**
Built: `score_slurs` (kind `slur`, printed `slur (each)`): his marks paired by staff and order, the newest open start first (his marks carry no
voice; oldest-first let one stray start carry every later slur off by one: Brahms Violin bar 8); the file's by staff and slur number; matched
by ends (same bar and beat); scored right / wrong end (which) / not written / written where none is printed. A slur his marks cannot pair
(a stop with no start, a start with no stop before the answered bars end or break) is `unpaired_slurs`, an entry, never an item. An extra slur
hangs on its note (the note it is written on if wrong or an extra; else the note a lost TIE at that beat hangs on: the chord's second tie
read as a slur). HIDDEN only if neither bar of the slur (his or the file's) carries a red mark; `named_seen` keeps the stricter reading
(only a red mark that names an arc: bracket, arc, slur, tie) -- it gives the same counts on both plates tonight.
12-13 night, slurs (before = round 1's slur ENDS): Litolff p2+p3 48 (40 hidden, 8 marked) -> 24 failing of 62 (54 printed, 38 right, 14 not
written, 2 wrong stop, 8 written where none printed; 16 hidden, 8 marked; 8 hang on a note, 16 are the slur's own: 10 hidden, 6 marked);
Brahms p1 46 (21 hidden, 25 marked) -> 30 failing of 77 (71 printed, 47 right, 16 not written, 8 wrong end, 6 where none printed; 11 hidden,
19 marked; 9 hang on a note, 21 own: 11 hidden, 10 marked). UNPAIRED IN THE TRUTH: Litolff 1 (Violin II bar 17 stop, slur from the page
before); Brahms 7 (Flute stops at bars 20 and 21; Bassoon stop bar 21; Violin I, Violin II, Cello bar 8 starts at beat 3 with no stop; Viola
bar 18 start at beat 2.5). Not seen by the score: Viola bar 8 prints two long slurs where his truth has one (counted as one extra).
Not run: gathers, page reads; the pairing of two slurs open at once is by nesting (a choice, flagged `ambiguous`, 0 tonight).

## Round 3 (2026-12-14, lane-2.507-r3; tooling only, no exported byte)

**Cause and lesson.** `part_marks` read the written file for dynamics, words, fermatas, slurs, staccato, wedges and clefs, and never `<trill-mark/>`, so a
trill the file wrote scored as unread (2.513's "2 of 3 trills are written"). `moves_table` printed four of the six moves `compare_items` counts; a lane read "0"
from it when two notes had come right. Both were the yardstick's, not the pipeline's: list what the scorer can see before counting a kind unread.

**Trill.** A written `<trill-mark/>` is the truth's `tr`, one per onset. The other elements the exporter writes in `<notations>` that `part_marks` does not read:
`<accent>`, `<strong-accent>`, `<tenuto>`, `<staccatissimo>` (`export._MXL_ARTICULATION`), `<turn>`, `<inverted-turn>`, `<mordent>` (`_MXL_ORNAMENT`). Sean's truth
has no kind for any of them (the truth's mark names are dynamics, cresc./dim., words, `tr`, `grace-<pitch>`, slurs, hairpins, clef, rehearsal), so none is read;
`<tremolo>` is already the slash; `<grace/>` is not written by the staged exporter (no reader, 2.156), so `grace-*` stays unread.
Brahms p1, 12-13 night: trills 2 unread -> 2 right (Violin I and II bar 8); a trill the file writes where the truth has NONE shows now: Oboe bar 13 and Flute
bar 17, 2 extras (hidden). "Other mark's own" 39 -> 39 (HIDDEN 18 -> 20, marked 21 -> 19): two losses removed, two extras seen. Controls (real bars, fail before):
`brahms_violin_i_ii_8_trill_written`, `brahms_oboe_13_trill_written_none_printed`; `controls_2507_r3.py`.

**The table.** `unwritten->right` is printed last on each kind's line, with the same HIDDEN / in a marked bar / blue / red split; no other column moves. Control: a
real pair of 2.511's one-third arms cut to Litolff Trumpets bar 52 (`litolff_trumpets_52_unwritten_to_right.{off,on}.xml`; `real_cases.py --pairs ARM_WORK_DIR`):
pitch C5, its value and its tie, 1 each, HIDDEN. The column was already in `res["counts"]`, so `lane_report` prints it through `lines_for_report` unchanged.
`test_bar_truth_2_485.py::brahms_violin_8_grace_trill` asserted the trill UNREAD (the fault itself); it now asserts the trill right, the two graces unread.
