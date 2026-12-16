# 2.573 -- the chord's other hollow head: a second ring touching a read hollow head on its stem

Filed by the manager from the lane's report (Opus, 2026-12-16). STAGED GATHER (chord rescue). Built OFF behind
`OMR_CHORDS_OTHER_HOLLOW_HEAD`; STOPPED AT THE MICRO TEST: it finds none of the lost heads. `origin/lane-2.573` a69c7da44.

## Cause and process lesson
2.571 grouped 9 lost hollow chord heads as "two touching rings whose joined ink fails the rescue's one-head tests". At
pixel level, none of the 9 is a closed second ring touching a read one:
- Boxed at GATHER, lost later (5): Flutes bar 44 C6 and Eb6 (2.444's ring box refused `stem_end_ink_unladdered`, the
  stem-end box `stem_end_ink_disagrees`: ADJUDICATE counts only detector `ledgerLine` boxes and the three printed
  ledgers were never boxed); Bassoons bar 48 D3 (refused as a duplicate box); Oboes bar 49 G5 and Viola bar 49 F3 (not
  written).
- Boxed as a black head (1): Horns bar 48 D5, dropped at EXPORT (`duration_narrowed`).
- Worn OPEN rings, no white enclosed (2): Bassoons bar 82 Ab3 (the lower head of a third, its inside leaking out along
  the stem); Horns bar 50 D5 (the lower head of a second, two separate strokes).
- A sixth from its mate (1): Clarinets bar 55 Ab4; the rings do not touch; 2.444 misses it because its white is 0.95 sp
  wide against 2.444's 0.90 cap.
LESSON: a reader's refusal reason ("refused because the rings touch") is the reader's view, not the page's. Dump the
pixels of each lost mark before a lane is built on a likeness. (Manager: this build was opened straight from a trace,
without the small test the 11-16 rule asks for; the lane's own micro test caught it before any gather.)

## The rule as built (`dyad_head_rescue.other_hollow_heads`; `gather.gather_chord_other_hollow_heads`, after 2.444)
Where a hollow head is read on a stem, a second white inside one or two steps from the read head's own white is the
chord's other note: in one joined piece of ink with that head, on one stem by ink, inside the detector's sub-cut
candidate, held by no head box on the page. The measure is the hole, never the outline; staff lines measured locally.
NEVER: one white split; blank paper; a white a box holds; a black head's stem; the gap against a line; another mark's
box; a step past the ledgers. Boundaries measured one side only (NOT CONFIRMED): halves of one white 0.22-0.46 sp from
their line, up to 1.10 x 1.16 sp together; box pad 0.25 sp. Worn open strokes are not covered (2.516 round 3).

## Micro test (reader level)
Refused hollow candidates: Litolff pp 2-3 87 (5 on a lost head, 29 on a read head, 53 on no note; 2.571 had 7/31/49),
Brahms p1 20 (no note). Proposed: 0. Lost found: 0. Copies: 0. On no note: 0.
Knock-out: with the box over each of the 17 hollow chord heads the rescue wrote right taken away, the reader finds 2
(Litolff p2 Clarinets bars 44, 45 A4) and misses 15: no white inside 9 (Litolff's raster is 16 px per space and most
half notes there have no enclosed white), mate not hollow 2, no lean 1, no stem by ink 1, other 2.
Other publishers: Mozart pp 18, 20 (26 candidates) and Tchaikovsky pp 141, 143 (460): proposed 0.

## Controls (`tools/omr/tests/test_chord_other_hollow_head_2573.py`, real pixels)
Found (Clarinets 44, 45 A4, box removed) and fails when the white is filled, moved three steps, covered, or the mate
filled; held boxes never copied; blank paper refused; all 107 candidates nothing; one-ring control can fail. 221 passed
OFF and ON with the four chord-rescue files; `staged.check` 246 ok OFF and ON.

## What the 2.571 sheet-1 heads need instead
- Fl 44 C6/Eb6: ADJUDICATE's ladder should count printed ledger ink, not only detector `ledgerLine` boxes.
- Hn 48: a head boxed black and dropped at EXPORT. Bn 48, Ob 49, Va 49: downstream drops of boxes that exist.
- Bn 82, Hn 50: the worn-head rule (2.516 round 3), widened to a lower head and to the open ring (the page fact as
  worded is the UPPER head of a third).
- Cl 55: 2.444's white-width cap.

## Not run
The two small page gathers, `bar_truth compare`, `judged score-file`, tiles, the full fast tier.
