# thin-beam-unison-2026-11 -- ROADMAP 2.368 (2026-11-29)

STAGED ADJUDICATE. Two flags, built OFF on `lane-2.368`. (b) landed ON 2026-11-29 (Sean's yes); (a) stays OFF.
Measured on the 20261127-night saved records, re-adjudicated (2.366a's GATHER change is not in them), frozen-sample pages
Litolff 4-8, 12 and Brahms 2, 7, 12, 13, 24, 25 (a development control, not the frozen sample). Not measured on a whole movement.
Raw: `out/lane-report/2.368a/`, `out/lane-report/2.368b/`. Controls: `tools/omr/tests/test_thin_beam_unison_2_368.py` (rows of Sean's judged notes from the ledger group A).

## (b) A thin or sagging beam is still a beam -- `OMR_THIN_BEAM_ENDS_AT_ITS_STEMS` (LANDED ON)
- CAUSE: 42 notes narrowed quarter | eighth because the ink at their stem tip is a flat stroke the stroke map measures under the 0.5-space beam cut
  (`thin_line_at_tip` 0.25-0.44, or the trough `doubt` 0.44-0.50). On Litolff the cell crop runs through the beam (every such stroke has `cut` "t"); on
  Brahms the short slanted eighth-pair beams (15-30 degrees) read 0.39-0.50 by the map's column measure.
- PROCESS LESSON: thickness is the wrong axis. Sean's judged thin beams and the hairpin strokes on the same pages both read 0.25-0.50. What separates them
  is where the stroke ENDS: his 15 judged thin-beam eighths stop 0.03-0.24 sp from a stem's middle at both ends; his hairpins (tiles 15, 16) run 0.57 and 5.2 sp past their last stem.
- RULE (musician's words): a straight stroke at the tips of the stems it joins, that stops at a stem at each end and hangs all those stems the same way, is a beam, however thin the scan left it.
  NEVER a stroke another mark claimed (hairpin trace, arc, word), a curve, a stroke under two spaces or steeper than a beam, a stroke with an end free of a stem,
  a stroke two stems meet from opposite sides, a stroke a stem runs through, a second level.
- MEASURE: notes +21 Litolff, +15 Brahms (every changed note a ledger group-A note; 11 judged by Sean, all right). Red bars Litolff 141->142, Brahms 73->75.
  Judged right->wrong 0, unwritten->wrong 0. Both arms' control line says the tree moved, not only the flag (record vs. re-adjudication); numbers are the flag's difference on one tree.
- Not done: tiles 14/24 (one stem of its own beside a stray vertical); the crop cutting the beam upstream (GATHER).

## (a) One head with two stems is one value -- `OMR_TWO_STEMS_ONE_VALUE` (BUILT, OFF)
- CAUSE: the two boundary cases of Sean's nine are not one head with a stem each way (tile 2: one line through the head read twice; an eighth rest boxed as a head);
  `one_voice_unmarked` rested on our 2026-10-19 assumption. Sean 2026-11-29 (page-facts): one visible readable stem means one written unison note; the other stem matches in duration.
- RULE: a head ruled `unison_two_voices` whose one stem's beam or flag is read and the other reads none takes that value in both voices.
- MEASURE: Litolff notes +50 (second voices of unison heads, most already written once), red bars 141->146, 153 changed places unjudged; Brahms notes +3, red 73->73.
  Judged right->wrong 0 on both.
- WAITS FOR SEAN: his 12-tile sheet `out/print/thin-beam-unison/` (9 from the changes, 3 controls). Flip only on his answers.

## (a) round 2 -- Sean's 24 judged heads (2026-11-29, lane `lane-2.368a-r2`; NO CODE CHANGE, flag stays OFF)
Method: the same slices as round 1 (20261127-night, Litolff 4-8,12 and Brahms 2,7,12,13,24,25), re-adjudicated, flag OFF vs ON; record and file kept for the 24 heads.
To reproduce round 1's 24 heads the thin-beam half (b, landed ON since) was set OFF for the diagnosis arms; the lane report below is on today's tree (b ON).
- CAUSE, tiles 9, 10, 12 (one stem, "wrong second voice"): the rule never touched them. Their `Q.UNISON_VOICES` is `not_a_unison` (`Q.HEAD_STEM` `one_stem` / `no_stem`) and their eighth value is identical in both arms. What changed is the bar: the
  heads beside them (tiles 7, 8 on Litolff p4 P3 bar 44; the F4/Eb4/Ab3 eighths of P10 bar 40) became real two-stem unisons, so EXPORT lays the bar out as two voices. Tile 9/10, a two-note chord on one down stem, moves from voice 1 to voice 2 (down stem, lower voice);
  tile 12 gets the existing hidden unison copy in voice 1 (2.323, `print-object="no"`, Sean's 2026-11-19 "a single note in a bar with several voices is a unison"). Round 1's manifest called a moved or hidden-copy note "a second voice written"; no printed note was added at any of the three.
  The ink-join guard asked for (both stems' ink touching the head) was tried on the record's own stem facts (`one_beam_count.stems[].own_head`): it is empty for real two-stem heads Sean confirmed (tiles 4, 5, 16-18, 21, 23, 24), so it would drop true gains and cannot fail on the three (they never reach the rule). Not added.
  PROCESS LESSON: a "second voice written" tile list built from a file diff by place counts a note that only changed voice, or a hidden copy, as a new voice; and the stem join of every unison head today is the old box join (`OMR_PAGE_STEMS`, the ink join, is OFF), so "joined by ink" is not a fact the record holds for unisons.
- CAUSE, tiles 13 and 22 (two stems, only one voice written): `Q.HEAD_STEM` is `two_stems` over THREE stem candidates -- the neighbouring head's stem lies just outside the head's box (x_frac 1.22 / -0.18) and the box join takes it -- so the head is not ruled a unison and the rule never runs. Upstream (box join, not ink join); not this rule's. Tile 1 has both voices written; its second voice sits a quarter late (see the bars).
- CAUSE, the five newly red bars (P1 44, 129, 205; P2 45, 175): not damage by the new notes. In OFF each bar was already wrong and marked `unread` (P2 45 and 175 wholly unread; P1 44, 129, 205 held one or two notes then `unread`). The unison rule writes the notes it can read, the rest of the bar stays missing, and the bar now says "does not add up" instead of "unread":
  P2 45 counted 0.5 of 2 (Bb5 only), P2 175 1.5 of 2 (three of four Ab5), P1 205 voice 1 2 / voice 2 1.5 (D6 has one voice only: the up stem of that head is not read), P1 44 voice 1 1.5 / voice 2 3.5 and P1 129 voice 1 1.5 / voice 2 2.5. In the last two the page's left note is a flagged eighth read as a quarter (both arms), its rest is written in both voices (legacy `split_events_into_voices`, rests in both voices), and only the first of three beamed unison heads gets both voices (the other two read `one_stem`, the up stem not joined): voice 1 is short, voice 2 long.
  Existing ruling on a partial second voice: none found in page-facts or DECISIONS (the unison copy rule 2026-11-19 covers a lone note, not a run of unison heads with one voice written). Not fixed; a question for Sean below.
- MEASURE (today's tree, b ON both arms; `out/lane-report/2.368a-r2/`): Litolff notes +36, rests +1, red bars 142 -> 146 (round 1: +50, 141 -> 146, with b OFF); Brahms notes +3, red 75 -> 75. Judged right->wrong 0 and unwritten->wrong 0 on both plates. Sean's 24 heads: value right 24/24 (unchanged); second voice printed at 0 of the 3 one-stem heads.
  Control line says neither arm reproduces the record (tree moved), as in round 1.
- QUESTION FOR SEAN: where one voice of a unison run is written but the other voice's stems are not read, is it better to leave those bars marked "unread" (as now with the flag OFF) or to write the notes read so far and mark the bar red?
