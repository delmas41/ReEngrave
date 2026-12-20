# 2.562 -- a head on another staff's lines is not a voice of this bar: BUILT OFF, HELD (almost nothing reaches the file)

2026-12-16, Sonnet. STAGED ADJUDICATE `rhythm.adjudicate_voices`. Filed here by the manager from the lane's returned
report (a hook refuses a lane's own write of this file); the numbers and the print look are the lane's. Code,
tests, scripts, `seed12.json`, `dang.json`, `run4.json`, `d_split.json` and the crops (`out/print/2562/`) are on
`origin/lane-2.562` (d7a825e1c). Flag `OMR_NEIGHBOUR_HEAD_NOT_A_VOICE`, default OFF.

## Cause and process lesson

The recorded events (`Q.EVENT`) group every notehead box in the bar, including heads the page owner
(`Q.GLYPH_OWNER`) has already given to the staff above or below. `adjudicate_voices` counts them: a neighbour's
down-stem head at the same place as this staff's up-stem head fires "same beat, opposite stems" = two voices,
decided outright; and any stream holding such a head sums to unknown (its duration is already abstained
`owned_by_another_staff`). 2.439 (landed) repaired this in EXPORT only (`_recorded_voice_split` drops a stream made
only of another staff's heads); its own list left "`adjudicate_voices` should exclude another staff's heads" not
built. 2.500 (held OFF) is a different thing (clipped pieces in `Cell.unplaced`).

LESSON. Counting the faulty VERDICT is not counting the damaged FILE: a later stage had already repaired most of
these bars in the written output. Measure the exported bar, not only the record, before sizing a lane -- the same
trap as census 2.560's own copy of EXPORT's red rules.

## The count, both sides (Litolff 20261216-night extract; saved Litolff pp 1-3 and Brahms pp 0-1 re-adjudicated)

- At the record level: of census group D's 44 bars, 28 count a head a decided owner verdict gives to another staff;
  leaving those out makes 23 of 44 add up. Group E (33 bars): 13 have such a head, 1 adds up without it.
- In the written file it shrinks: 20 of the 23 hold a stream made ONLY of neighbour heads, which 2.439's EXPORT
  already drops (inferred from the structure for 19; checked on the file for Timpani 43, written right with the
  flag OFF). Only 3 are mixed streams that could change the file (`4/0/4/12`, `4/1/0/14`, `12/1/0/9`).
- Print look (the lane's): in 19 of 19 bars looked at, the heads that would leave stand on the neighbouring
  staff's lines or ledger lines.
- Danger side: on his Litolff p2-p3 five voice verdicts change and all five agree with his truth (Timpani 43 two
  voices -> one; three Timpani bars abstain -> one). Three bars that already add up change one voice -> two
  (unison); the one zoomed has a stem both ways on the print. No right head his truth names is dropped.

## Built

`adjudicate_voices` leaves out of the bar's events any notehead whose owner verdict is DECIDED and names another
staff; it reads the owner and decides none; the left-out heads are recorded (`neighbour_heads_left_out`). Never a
head this staff owns (a far note on its own ledger lines included), never a head whose owner is undecided, never a
rest, never a bar with no mark of its own left. EXPORT and the owner readers untouched.

One existing test was EDITED on the lane branch and needs the manager's eye before any landing:
`test_staged_voices.py::test_a_displaced_rest_never_moves_to_the_NEIGHBOUR_STAFF` asserted `Q.VOICES` does not
declare `GLYPH_OWNER`; changed to `assertIn` with a rest control added.

Controls (real rows: Timpani 43 p2, Flute `12/1/0/9`, Violin `7/0/8/12`), each shown failing under three mutants.
Tests: 10 files, 220 tests, pass OFF and ON. Check 246 ok.

## Landing test

Litolff pp 1-3 written file byte-identical OFF vs ON; Brahms pp 0-1 differs by one hairpin-stop position; bar
truth right -> wrong 0, unwritten -> wrong 0; `judged score-file` NOT RUN (no symbols file written); 12 of 12 on
the print (the lane's look). Pages 4-16 not re-exported: the effect on the file of the 3 mixed bars is unmeasured.

HELD by the manager: about 3 bars in the written file. It stays as a correct connection (the voice count should
not hold another staff's heads) to fold into a later voices round, not worth a landing on its own.
