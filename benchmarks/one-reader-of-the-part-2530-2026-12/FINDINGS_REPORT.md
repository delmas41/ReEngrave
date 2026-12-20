# 2.530 ONE READER OF A STAFF'S PART: lane report (STAGED only)

## Cause and process lesson
Cause:
- The part of every staff is DECIDED at ADJUDICATE (`Q.SLOT_INDEX`, from the first line-up's names). Yet five later readers ask only "what does
  THIS staff print in its margin?"
- An orchestral score names its staves once, on the first page. So from page 2 on, every staff of Mozart 40 (42 of 44 systems) and every cello
  slot of Litolff reads as "no instrument" to those readers.
- `group_symbol` and `system_key` therefore abstained on 42 of 44 Mozart systems, though the part of every one of their staves was known.
- 2.306 (`stem_value`) and 2.447 (`family_on_log`) had each fixed this for their own reader, privately, with its own copy of the part read.

Process lesson:
- When a value is decided once (the part), every reader must go through ONE function that asks for it. Each lane that found a reader blind to
  the part fixed only its own reader. So the census, not the symptom, is the unit of work.
- The census also showed a second cost of copies: the `inventory`/`wiring` derivations see a read only in the decision's own body. Reads routed
  through a helper module looked inert (check went from 251 to 261) until each consumer made its reads in its own body.

## The census (Step 0; no code)
Every place in `tools/omr/staged/` that reads a staff's own name or instrument verdict to decide something. Counted on the three saved records,
standing verdicts, by (page, system, staff). "Part, no name" means the slot is decided and there is no own `Q.INSTRUMENT` name.
- Mozart (`mozart40-...-20261214-third`): 395 staves, 11 named. 380 have a decided part and no name (379 decided in ADJUDICATE). 42 of 44 systems
  print no name at all.
- Litolff (`beethoven5-...-20261213-night`): 331 staves. 128 have a part and no name (107 decided in ADJUDICATE, 21 cello-slot staves only by INFER).
- Brahms (`brahms1-...-20261213-night`): 691 staves. 7 have a part and no name: 5 horns showing only a crook, 1 `Vel.`, and 1 more cello-slot staff.

Ranked by staves affected (Mozart / Litolff / Brahms):

| # | consumer | stage | what it decides | on a staff with a part and no own name | staves |
|---|---|---|---|---|---|
| 1 | `header._concert` -> `adjudicate_system_key` (witness), `_system_checked` (from `adjudicate_key_signature` and `adjudicate_part_key`) | ADJUDICATE | the concert keys a system's staves agree on; a staff's key with no peer abstains | not a witness and never checked: `_transposition` reads only its own margin label. On Mozart, 42 of 44 systems abstain `no_staff_read_a_key` | 379 / 107 / 7. A transposition can be given on 248 / 102 / 0. The rest: horns and Violino I with no named part on Mozart; Brahms horns and cello |
| 2 | `structure.adjudicate_group_symbol` | ADJUDICATE | brace or bracket per system | the system abstains `no_identity` when none of its staves prints a name | 378 staves on 42 systems / 0 / 0 |
| 3 | `text._held_back` via `text._staff_family` | ADJUDICATE (`adjudicate_direction`) | a technique word under a staff of another family is held back; a heading is held back if out of place | kept, because the family is undecided | 379 / 107 / 7 staves. Cells with words: 26 / 49 / 2 |
| 4 | `ownership._range_veto` | ADJUDICATE (`adjudicate_glyph_owner`, per glyph) | vetoes an owner whose written range makes the head impossible | no veto | 379 / 107 / 7. NOT BUILT: see below |
| 5 | `clef.adjudicate_clef` (the instrument's expected clef term) | ADJUDICATE | the clef | no instrument term | 379 / 107 / 7. NOT BUILT: circular. The part's clef is what checks the part |
| 6 | EVALUATE `name_part` | EVALUATE | per-staff `Q.PART_NAME`, from the staff's own instrument only | no `Q.PART_NAME`, so EXPORT `run.name` is empty | 380 / 128 / 7. NOT BUILT: `<part-name>` already takes the part's name, and filling `run.name` would move every `run.name` reader at once (its own item) |
| 7 | EXPORT `_tag_wind_voice_cells` (2.519, ON): two calls of `staff_unison_family(run.name)` | EXPORT | a wind or brass bar with heads together is written as two voices | skipped, because the kind is not known | 210 / 0 / 6 wind or brass staves (Brahms: 4 under 2.521's same-clef rule, plus 2 horns where the part also holds a horn read in bass clef) |
| 8 | EXPORT `_x_placed_streams` (2.439, ON), via `run_unison_family` | EXPORT | a rest over a note is two players | not known while 2.521's flag is OFF | 336 / 128 / 7 kinds |

Already reading the part, so not changed:
- ADJUDICATE `stem_value._staff_family` (2.306).
- EVALUATE `staff_family.family_on_log` (2.447).
- EXPORT `families_of_record` readers (2.375, 2.447, 2.449).
- `header._slot_of` and `adjudicate_part_key` (2.9b; this carries the part's transposition itself).
- INFER `_part_of`, `fill_clef_gap`, `collapse_slot_index_to_family_block`.
- EXPORT's part-name join, `_two_stems_streams`' family by the part's name, and LilyPond's part name.

Out of scope:
- Fenced: `export._first_lineup_join`, 2.527's.
- The identity producers themselves (`identity.adjudicate_slot_index`, `_apply_constraints`, `_names_by_system`, ...). They decide the part, so they
  read names by design.
- Display only: `readout`, `review/server`.

## What was built, and its never
Everything sits behind one flag, `OMR_ONE_READER_OF_THE_PART`, which is OFF. Nothing is landed and no default is changed. The fenced functions
(`_first_lineup_join`, `first_lineup_plan`, the GATHER header/meter readers) are untouched.

- **The one reader** is `staff_family.part_of`, which extends `decide` (2.306); its inputs come from `part_mates_from`. It answers family, name,
  `clef_agrees`, source, why. Each consumer makes its part reads in its own decision body through `part_mates_from`, so `inventory` and `wiring`
  see the reads. `decide` itself is unchanged for its own readers (2.306, 2.447, 2.375).
- **ADJUDICATE `adjudicate_group_symbol`** (`_group_symbol_by_part`). A system that prints no name is bracketed when its staves' parts are strings,
  woodwind or brass (new reason `bracket_by_part`). If any staff's part is keyboard, harp, voice or percussion, the system abstains
  (`part_not_a_kind_we_give`). This reads no clef, because it runs before `Q.CLEF`.
- **ADJUDICATE `header._concert`** (`_transposition_of_part`), used by both `adjudicate_system_key` and `_system_checked`. A staff with no label
  takes the transposition that all the named staves of its part read off their own labels. This happens only when the staff is in their clef.
  Horns, trumpets and timpani still give none.
- **ADJUDICATE `text._held_back`** (`_staff_family_by_part`). A direction word's staff family comes from the part.
- **EXPORT `_connect_unnamed_staff_kind`**. Under this flag it gives the KIND across a differing clef; under 2.521's flag alone it is unchanged.
  `_tag_wind_voice_cells` now calls `run_unison_family(run)` in both places; with both flags OFF that is exactly the old `staff_unison_family(run.name)`.

**Never** (one sentence, carried into every docstring):
- A staff's own printed name always wins.
- The part gives a name or a kind only where the slot is DECIDED. Nothing comes from position alone.
- Nothing is given where the part's named staves disagree.
- Where the staff's clef differs from theirs, or was not read, the part gives the KIND only, never the name or the transposition. A cello in tenor
  clef is strings; a viola misread in bass clef gets no transposition.
- Percussion, keyboard, harp, voice and unknown get nothing.

Not built:
- `ownership._range_veto`: it runs per glyph and reads document-wide, and it DISCARDS ink.
- `clef.adjudicate_clef`: circular, because the clef is the check on the part.
- EVALUATE `name_part`: filling `run.name` moves every `run.name` reader at once; that is its own item.

Controls: `tools/omr/tests/test_one_reader_of_the_part_2_530.py`, 11 tests, on REAL rows:
- the Mozart record's p0/0, p0/1 and p3/0 identity rows and the margin labels (`fixtures/one_reader_of_the_part_2_530.json`);
- 2.521's Litolff and Brahms cut.

The control can fail: with the slot rows taken out, no staff reads a part.

The flag has rows in `docs/flags-2026-09.md`, and `docs/data-flow.md` is regenerated.

## The measure (stages run: ADJUDICATE..EXPORT replayed from the saved GATHER rows for Mozart and Litolff; EXPORT only for Brahms; the same stages in both arms; no gather)
Mozart 40, `OMR_JOIN_BY_FIRST_LINEUP=1` in both arms (re-adjudicated):

| | OFF | ON |
|---|---|---|
| `group_symbol` decided | 2 of 44 | 44 of 44 (42 `bracket_by_part`) |
| `system_key` decided | 1 of 44 | 43 of 44 |
| red bars | 237 | 237 |
| blue marks | 273 | 273 |

- The 44th `system_key` is p5/1, the warped system (`one_staff_only`).
- `system_key` corroborates -2 on 41 systems. On p18/0 and p18/1 it corroborates both -3 and -2, because two staves read -3 there. No
  key_signature verdict moved.
- Measures are 2691 in both arms (9 parts x 299).
- Changed measures: 1. Flute m115 (p8/1 cell 1): the OCR word `lh` is now held back as wrong-family.
- 2.519's voices rule now TAGS 216 wind/brass bars, and all 216 are untagged for `no_meter`. That is the meter lane's (2.528); no voice bar is
  written yet.

Litolff 12-13 night (re-adjudicated):
- `system_key` decided goes from 30/31 to 31/31. Unnamed strings now stand as witnesses in 102 staves.
- Two oboe staves (12/1/1 and 15/0/1) were guessed -3 by INFER (`fill_part_key`). They are now READ -3 (`markers`), corroborated by the string
  witnesses.
- Changed bars: 5, all Oboe (P2) m355, m433, m434, m435, m436. They go from blue to plain; the pitches are identical.
- Blue goes from 1679 to 1676; red stays 471.
- No wind-voice or direction change.

Brahms 12-13 night (re-exported):
- 19 changed bars, all horns. Each goes from one chord in one voice to two voices (2.519's ruling); red and blue are unchanged in every one.
  - P6 (Horn, C) m1-7 (p0/0/5), m67-69 (p4/0/5)
  - P7 (Horn, Es) m60-62 and m69 (p4/0/6), m330, m333-335 (p17/1/6), m462 (p24/0/6)
- Two of the six horn staves are reached only across a differing clef: their part also holds a horn read in bass clef. The census counted
  this, and the EXPORT test confirms it for p4/0/5. I did not split the 19 bars staff by staff between that rule and 2.521's same-clef rule.
- Wind counters: tagged 1635 -> 1657; adds up 1381 -> 1401.
- None of the 19 is on Sean's page 1.

The judged checks:
- `bar_truth` on Brahms p1, OFF -> ON: 0 changes of any kind. The ON file scores pitch right 514 / wrong 15 / unread 24.
- `bar_truth` on Litolff p2+p3: 0 changes of any kind.
- `judged score-file --doc brahms`: RIGHT -> WRONG 0, other changes 0 (100 right / 2 wrong / 1 not written / 8 marked).
- `judged score-file --doc litolff`: RIGHT -> WRONG 0, other changes 0 (115 / 1 / 8 / 48).

`python3 -m tools.omr.staged.check`: 251, the same as the pre-change merged tree (ab30bbe0a: 251).

## The landing test, line by line
- Mozart `group_symbol` and `system_key` decided on at least 40 of 44: PASS (44 and 43).
- Nothing decided wrong against the print's first page: PASS on its own terms. Page 0 is in G minor with 2 flats, and both p0 systems corroborate
  [-2]; both are bracketed.
  - NOTE: the print of p0 also has a BRACE over the two horns and over Violino I/II. `group_symbol`'s value is one word per system under A-GROUP-2
    ("a brace is one player on two staves"). That is not a mistake of this lane: p0/0's own-name verdict says `bracket` too. The value does not
    describe a sub-brace grouping of two players.
- Litolff and Brahms: nothing right -> wrong on his three pages: PASS (`bar_truth` 0 / 0).
- `score-file` right -> wrong 0: PASS on both plates.
- Every changed bar off his pages listed: PASS (Brahms 19, Litolff 5, Mozart 1, all above).
- check not above 251: PASS (251).
- Fast tier green: see "Fast tier" below (13365 passed; 3 stale-generated-page failures fixed by regenerating; that file then 7 passed).

## The sheet (print only, numbered, no verdict of mine)
`~/Desktop/ReEngrave-manager-briefs/2026-12-14/2530-sheets/sheet_1.png`, `sheet_2.png`, `sheet_3.png` (4 tiles each), and `key.json`.
- Seed 2530, 12 of the 19 changed Brahms horn bars.
- Each tile shows the staff's own clef and key at the left, a grey rule, then the bar.
- Tiles 1-2: p0/0/5 cells 5-6. Tiles 3-5: p4/0/5 cells 8-10. Tiles 6-8: p4/0/6 cells 1-3. Tiles 9-11: p17/1/6 cells 0, 4, 5. Tile 12: p24/0/6
  cell 8.
- The question these bars carry: are the two heads two horns (two voices, as the ON file writes) and not one chord? That is already Sean's
  2026-12-14 ruling for winds and brass. The only new fact is that these staves are horns. Their print shows `(C)` / `(Es)` under `Hr.`.

## Fast tier
`python3 -m pytest -m "not slow" tools/omr/tests -q -n 2`, run once with nothing beside it: 13365 passed, 3 failed, 16 skipped, 6 xfailed.
- All 3 failures were `test_ink_rules_page.py`: the generated `docs/ink-rules.md` did not yet list the two new reasons (`bracket_by_part`,
  `part_not_a_kind_we_give`, now under NOT YET CLASSIFIED / U).
- I regenerated it (`build_rule_page.py --write`) and committed it. That file's tests now pass (7 passed).
- I did NOT re-run the whole tier after the regeneration. The only change after the run was that generated doc.
- Landing-test line "fast tier green": green after the doc fix, on that evidence.

## Branch
`origin/lane-2.530` at feb3a5137:
- 0b9ec3770 build
- cdf99c08c reads in each consumer's body
- c01bcb7fa data-flow
- feb3a5137 ink-rules page

It is based on origin/main 134f5b4bf, plus merges of lane-2.521 and lane-2.527 (2.530 needs 2.521's `run_unison_family`, and the Mozart arms need
2.527's `OMR_JOIN_BY_FIRST_LINEUP`). It cannot land before those two.

## Not run / not built
- No gather.
- Brahms was EXPORT-only, not re-adjudicated. Its 2 direction-word cells and the 7 staves' `_concert` path were therefore not exercised on Brahms
  (the census expects 0 transposition there: horns give none and the cello's clef differs).
- The Mozart ON arm ran on 0b9ec3770, before the reads moved into each body (the same semantics, and the tests are the same).
- Not built: `_range_veto`, the clef term, `name_part` (reasons in the census).
- The 2.306/2.447 readers keep the strict same-clef rule for the kind. `part_of` gives the kind across clefs, so the two now differ for a horn
  read in bass clef. That seam is noted, not closed.
- No tiles were sent to Sean. The sheet is for the manager to decide.
- I did not ask the meter question for Mozart (2.528's).
