# 2.544 -- two tied notes are one voice (STAGED EXPORT) -- 2026-12-15

Branch `lane-2.544` (from origin/main 1faa462bd). Flag `OMR_TIED_NOTES_ONE_VOICE`, default OFF. Not landed. No default flipped.

## Cause and process lesson

CAUSE (STAGED EXPORT): the voices of a bar are decided one bar at a time, and the ties are read afterwards. A wind dyad (two players
on one stem) tied across a barline is put in voice 2 in one bar, because a stem divisi or a `Q.VOICES` split elsewhere in that bar
sends every down stem to voice 2. In the neighbour bar the same dyad stands alone and stays one voice. `_record_tie_spans` then
refuses the tie (`tie_ends_in_two_voices`). The tie was never an input to the voice placing. The wind rule's own tie check (2.519,
`_decide_wind_voice_bars`) also reads the record's raw pairs and counts a stem-split neighbour as voice 1.

PROCESS LESSON: the brief's population was 51, counted by 2.536 on an older main. Today's main refuses 36, and 9 of those 36 are
not two-voice ties in the FILE at all: the file writes both notes in voice 1, but the voice map (`_voice_of_notehead`) reads the
raw `Q.VOICES` verdict, which the writer does not use. The refusal word names the voice map, not the file. Count in the written
file before sizing a lane.

A landing test fixed before Step 0 (+30 ties) was larger than the whole population (36, of which 24 have a free single re-placing).
That was knowable from Step 0 alone.

## Step 0 (frozen origin/main 1faa462bd, the 12-13/12-14 records, traced exports)

(a) Decided ties refused `tie_ends_in_two_voices`:

| | Mozart | Litolff | Brahms | all |
|---|---|---|---|---|
| refused today | 7 | 3 | 26 | 36 |
| one end in a one-voice bar | 6 | 3 | 21 | 30 |
| both ends in split bars | 1 | 0 | 5 | 6 |
| file writes both ends in voice 1 (voice map reads raw `Q.VOICES`) | 4 | 1 | 4 | 9 |
| re-placing the one-voice bar's tied event into voice 2 is free | 4 | 1 | 19 | 24 |
| moving the other head is free instead | | | | 6 |
| no free single re-placing (stem read down, column mate, another tie) | | | | 6 |

- Rule that split the other end: mostly `divisi_from_exporter_stems` or `Q.VOICES two_voices_same_beat`, some stems_apart; the
  wind rule is involved in 2.
- Shape: "a chord on one stem, all heads tied into voice 2 of the neighbour" is the bulk (Brahms 13, Mozart 4, Litolff 2).
- Print look (mine, not Sean's): all 10 seeded cases are real ties on the print.
- Sheet (print only, nothing drawn, not sent): `/Users/seanjohnson/Desktop/ReEngrave-manager-briefs/2026-12-14/2544-sheets/sheet1.png`,
  `sheet2.png`, `KEY.txt`.

(b) Old pairs retired because their box witnesses a written run:
- Same two heads: Mozart 123, Litolff 468, Brahms 1591.
- One head: Mozart 1, Litolff 5, Brahms 18.
- Neither: Litolff 7, Brahms 4.
- Of the "one" and "neither" pairs, only 11 carry `paired_by_page_binding` (Litolff 1, Brahms 10). The rest 2.305 r9 would retire
  anyway.
- Most of the 11 are slurs that start on the same head. One is a Brahms p14 tie from the bar before.
- Under 15, so **(b) NOT built.**

(c) The wind rule, reading the written ties instead of the raw pairs:
- Mozart: file identical.
- Litolff: 9 bars differ. Brahms: 7 bars differ.
- `bar_truth compare` on Litolff p2, p3 and Brahms p1: every kind 0 moved, right->wrong 0. No evidence either way; not built.

## What was built (one flag, `OMR_TIED_NOTES_ONE_VOICE`, default OFF; in `docs/flags-2026-09.md`)

The rule: a note, or a chord on one stem, in a bar written as one voice, tied across the barline to the same pitch in the LOWER
voice of the next or previous bar, is written in the lower voice in its own bar too. The rest of the bar is placed in time in the
upper voice. Notes it is tied to inside its own bar go with it.

The nevers, each a test:
- never against a stem read up;
- never a chord split;
- never a tie the file does not write, never between two pitches;
- never a note whose other tie leads into voice 1;
- never part a tie inside the bar (all or nothing);
- never a bar that cannot be placed in time, or that would stop adding up (left as today, counted `tied_voice_left_*`).

Functions changed (all in my fence), in `tools/omr/staged/export.py`:
- `_tied_notes_take_their_voice`: new, called in `build` after `_decide_wind_voice_bars`.
- `tied_notes_one_voice_enabled`: new.
- `_voice_split`: a `tied_note_keeps_its_voice` branch.
- `_voice_of_notehead`: numbers a marked bar by that split.
- `_tied_voice_marked`: new helper.
- The writer's placement-in-time condition in `_measure_xml`.

Not changed: `_arc_reading`, `_record_tie_spans`, `_retire_old_tie_pairs`, `_decide_wind_voice_bars`, `_place_voices_in_time`.

Not built:
- (b): 11 cases.
- The "file writes both in voice 1" class: 9 cases. I tried it as a voice-map read of the writer's split; on the Mozart cut it
  also changed 16 bars' SLURS, so I reverted it (uncommitted).
- The both-split class: 6 cases.

Round 1 on Brahms moved a tied-over note and left its tie partner in the same bar behind, so a written tie was lost (Bassoon 174,
Contrabassoon 447). Fixed in round 2 (all or nothing, partners taken along), with two controls from that shape.

## Controls

- Flag OFF is byte-identical to frozen main on the Mozart and Brahms cuts (`cmp`).
- `tools/omr/tests/test_tied_notes_one_voice_2_544.py`: 9 tests from a real Brahms p22 Flute bar pair (409 -> 410). Each never
  fails on the code without its guard; "never parts a tie inside the bar" failed on round 1's code.
- Touched tests pass, single process: 2.519, 2.536, two_stems_r5, staged_voices, decided_voices_stand.

## Measure (whole movements, once each, frozen trees, OFF = frozen main, ON = branch with the flag)

| | ties written (start/stop) | bars changed | colour marks (red+blue) | blue |
|---|---|---|---|---|
| Mozart | 128/128 -> 128/128 | 0 | 600 -> 600 | 322 -> 322 |
| Litolff | 581/581 -> 582/582 | 2 | 2853 -> 2853 | 1670 -> 1670 |
| Brahms | 1817/1817 -> 1835/1836 | 18 | 2777 -> 2771 | 1515 -> 1515 |

- **Litolff:** Bassoon 162-163: the A2 already written in voice 2 now carries its tie.
- **Brahms, the 18 bars:** Flute 263-264, 492-493; Clarinet 194-195, 414-415, 417-418; Bassoon 80-81, 173-174, 444-445;
  Contrabassoon 446-447.
- **Brahms bars that now add up:** 414 and 492 were overfull as one voice (96 and 80 of 48) and now split to 48/48 and 32/48.
- **No bar that added up stops adding up.** Every changed bar's voices are 48 or less of 48.
- **Not checked on the print (no truth there):**
  - Two tied-over notes changed spelling to the tied note's accidental: Clarinet 195 A5 -> Ab5, Bassoon 174 G3 -> Gb3 (voice 2).
  - Clarinet 195 gets one tie stop without a start: the placer's unison copy duplicated it (Brahms stops 1836 vs starts 1835).
  - Bars 418 and 447 are now written as unison copies in both voices.
  - Bassoon 174 is crowded.

`bar_truth compare` (OFF vs ON, with symbols):
- Litolff p2 and p3, Brahms p1: every kind 0 moved; right->wrong 0, unwritten->wrong 0.
- None of the 18 changed bars is on his pages.

`judged score-file`:
- Litolff: RIGHT -> WRONG 0, other changes 0.
- Brahms: RIGHT -> WRONG 0, other changes 0.
- Mozart: the file is identical.

## Landing test, line by line

1. "At least 30 more decided ties written, both ends in one voice": **FAIL.** +19 (Brahms +18, Litolff +1, Mozart 0). The
   population is 36, and 24 have a free re-placing.
2. "On his pages ties right go up": **FAIL (no change).** No changed bar is on Litolff p2/p3 or Brahms p1; tie right stays 93 on
   Brahms p1.
3. "Nothing right -> wrong": PASS (0, both tools).
4. "His 'not tied' items stay untied": PASS. Bassoon 13 and Horn 8 hold "not tied" items, which are written tied in BOTH arms.
   Nothing new was tied.
5. "No bar that added up stops adding up": PASS (none). Two overfull bars now add up.

## Coordinator items (2.549's five Brahms p1 bars; 12-13 night record; my tree, flag OFF)

(1) Why the placer refuses or what it loses:
- **Bassoon 12** (cell 1/0/3/4): the wind split (5 eighths per player) is refused `the_fuller_voice_does_not_come_to_the_bar`
  (2.5 of 3.0 quarters). It is refused again `a_glyph_of_the_bar_was_not_written`: glyph/1/0/3/4/34 refused
  `not_a_rest:rest_stroke_into_a_head`. The bar is given back and written by stem pairs, with the players merged into chords
  (F3+B3, C3+Eb3).
- **Horn 8** (cells 1/0/5/0, 1/0/6/0): staff 5's wind split is refused `the_fuller_voice_does_not_come_to_the_bar`. The value
  that fails is the head values: D5 half + C4 dotted half + C4 dotted quarter = 6.5 quarters in a 3-quarter bar, so the values
  are misread, not the placer. It is also refused `a_glyph_of_the_bar_was_not_written` (/3 `not_a_notehead:too_narrow`, /10
  `not_a_notehead:on_a_read_meter`) and written as one voice. Staff 6 is placed at `_two_stems_bar_verdict` but refused in the
  writer `a_glyph_of_the_bar_was_not_written` (/23 `not_a_notehead:on_a_read_meter`).
- **Flute 11** (cell 1/0/0/3): the placer does NOT refuse; the wind split places. `_decide_wind_voice_bars` untags it
  `a_tie_or_slur_would_join_two_voices`. The writer then splits by `divisi_from_exporter_stems`: the lower flute's eighths
  (Ab5, Gb5, Ab5) become chord members of voice 1, and only rest + Ab5 stay in voice 2. That loses his "tied" Ab5 (sheet case 5,
  /3/10 -> /3/12, a tie inside the bar).

(2) `bar_truth compare`, Brahms p1, item by item: all five bars are wrong->wrong, the same in OFF and ON.
- Clarinet 10: 6 items. Extra G4 x2; Bb4 written as a rest; G4 written Bb4; extra slur; G4 value 3 vs 1.
- Bassoon 12: 6 items. Extra F3, C4; Ab3 -> F3; Bb3 -> B3; C4 -> B3; slur.
- Bassoon 13: 6 items. Extras Db4, E3, E4; Db4 -> rest; Db4 written tied (truth "not tied"); value 1 vs 0.5.
- Horn 8: 13 items. Extras C3/C4 x2, two rests, C5, f; C4 -> D5; rest 0.5 vs 1.0; slur; C5 written tied (truth "not tied");
  value 2 vs 3.
- Flute 11: 2 items. Ab5 not tied (truth tied); value 0.5 vs 1.

(3) Reading the tie in the voice placing fixes NONE of the five. All five are within-bar or already-split bars, and this rule moves
only notes in a one-voice bar tied into the neighbour's lower voice. Owed, not built:
- (a) Flute 11: `_decide_wind_voice_bars`' arc check should not give back a bar whose wind split puts the tie's two notes in one
  voice. With the wind split the Ab5 -> Ab5 tie lies in voice 2. This is in my fence but outside this build.
- (b) Bassoon 12: the placer is one eighth short per voice only because a rest was refused. That is owed to the rest reader
  (2.549's refused-rest census), or to a placer rule for a shortfall the size of a refused glyph.
- (c) Horn 8: the head VALUES (a D5 half and two dotted values that overfill the bar) are owed to the value reader. The placer
  is right to refuse.
- (d) Clarinet 10 and Bassoon 13: as 2.549 found (abstain / refused rests). Not the placer.

## Branch, and what was not run

- Branch `origin/lane-2.544`. The sha is in the push line of this commit. Code commits: aeb7c718e (rule, tests, flag doc) and
  bb8cba37d (within-bar partners taken along).
- `python3 -m tools.omr.staged.check` (run once, at the end): TOTAL open=247, the same as main's 247. Flag-doc tests (`test_flag_docs_match_predicates`, `test_flag_default_direction`): 10 passed.
- Not run:
  - the full fast tier (by the brief);
  - Sean's tiles: no question arose that his answers and pages settle, but the sheet is cut if the manager wants the "one player
    or both" question;
  - a print look at the 18 changed Brahms bars, including the two spelling changes;
  - `docs/data-flow.md` regeneration.
- An uncommitted, reverted try (voice map reads the writer's split) was discarded with `git checkout -- export.py` on my own
  uncommitted edit.
