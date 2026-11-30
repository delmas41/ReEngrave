# thin-beam-unison-2026-11 -- ROADMAP 2.368 (2026-11-29)

STAGED ADJUDICATE. Two flags, built OFF on `lane-2.368`. Both landed ON 2026-11-29 ((b) Sean's yes; (a) Sean "Land it").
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

## (a) One head with two stems is one value -- `OMR_TWO_STEMS_ONE_VALUE` (LANDED ON)
- CAUSE: the two boundary cases of Sean's nine are not one head with a stem each way (tile 2: one line through the head read twice; an eighth rest boxed as a head);
  `one_voice_unmarked` rested on our 2026-10-19 assumption. Sean 2026-11-29 (page-facts): one visible readable stem means one written unison note; the other stem matches in duration.
- RULE: a head ruled `unison_two_voices` whose one stem's beam or flag is read and the other reads none takes that value in both voices.
- MEASURE: Litolff notes +50 (second voices of unison heads, most already written once), red bars 141->146, 153 changed places unjudged; Brahms notes +3, red 73->73.
  Judged right->wrong 0 on both.
- LANDED ON 2026-11-29 (Sean "Land it"): measured on 20261127-night saved records re-adjudicated on today's tree: Litolff +36 notes, red bars 142->146 (the four bars were already marked unread; the new notes in them are right, what is missing stays missing); Brahms +3 notes, red bars 75->75; judged right->wrong 0 on both; Sean's sheet of 24: value right 24/24.
- Known and NOT fixed: a two-stem head whose neighbour's stem joins by box gets one voice only (the head-to-stem reader, parked); flute bars 44 and 129 still read the left note a quarter and write a rest in both voices. Not measured on a whole movement.
