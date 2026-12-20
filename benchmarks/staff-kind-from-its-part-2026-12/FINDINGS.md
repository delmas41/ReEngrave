# 2.521: where staves with no instrument lose their name
STAGED. Branch `lane-2.521`, sha bf62482f4. Flag `OMR_STAFF_KIND_FROM_ITS_PART`, default OFF. Not landed, no default changed, the user not contacted.

## Cause and process lesson
No staff loses its instrument. Every staff with no name has a decided slot that joins it to a named part, and the file already writes it under the right `<part-name>`. Only the per-staff `Q.PART_NAME` is empty, because `adjudicate_instrument` names a staff only from its own margin label.
- Litolff prints the string names only on page 1.
- Brahms prints `Hr.` once between the two horn staves of a brace, so each staff only gets its crook, e.g. `(C)` or `(Es)`.

EXPORT asks "what kind of staff is this?" in three ways:
1. By the part's name (2.314, `export.py` near line 6765).
2. Through `staff_family.decide`: own name, else the same decided slot with the same clef (2.306; used by 2.375, 2.447 and 2.449).
3. By the staff's own name only: `_x_placed_streams` (2.439, ON) via `staff_unison_family(run.name)`, and 2.519's `_tag_wind_voice_cells`.

Only the third way is blind on these staves. The answer was computed and not read. That is the value-computed-and-unread class again, this time as three copies of one question.

Process lesson: a fact the record already holds needs one reader. A new rule that depends on a staff's kind should call the existing one (`staff_family` / `run_unison_family`), not re-ask by the narrowest key.

## The count (saved 12-13 night records, keyed by (page, system, staff))
- **Litolff:** 331 staves.
  - 203 have their own name; 128 do not (2066 bars, 1771 with notes).
  - All 128 are string staves on pages 2-16, 8-10 per page: p2 8/22, p3 8/19, p4 9/22, p5 8/16, p6 10/22, p7 8/22, p8 9/20, p9 9/22, p10 8/22, p11 9/20, p12 9/23, p13 8/22, p14 9/23, p15 8/22, p16 8/22.
  - Narrowed: 0 in the standing verdicts. The 21 narrowed Cello/Contrabass slot verdicts are superseded by the condensed cello-slot decision.
- **Brahms:** 691 staves; 7 have no name (63 bars): p0 1, p4 2, p16 1, p17 1, p24 1, p25 1.
- `<part-name>` is right for all 135 unnamed staves on both plates.
- 2.519's own count: the 171 Litolff "unknown" bars are all string staves, which that rule leaves alone anyway. The 22 Brahms bars are the crook-only horns.

## Mechanisms (where the name is first lost)
| mechanism | Litolff staves / bars | Brahms staves / bars | function, stage |
|---|---|---|---|
| No margin label on this system (string names only on p1; margin reader abstains `no_ink`), so Q.INSTRUMENT abstains `no_evidence`. Carry is done by the slot (decided for all 127): forced_by_constraints 67, condensed cello slot 21, family_block 20, full_lineup 19 | 127 / 2056 | 0 | GATHER margin reader; ADJUDICATE `adjudicate_instrument`; EVALUATE `name_part` |
| Label printed and read, not in the lexicon | 1 / 10 (staff/6/1/7 read as a stray stroke) | 7 / 63 (`(C)`, `(Es)`, `in C 1 2`: crook only, with the brace word `Hr.` not attached, the 2.95 named gap; `Vel.` for `Vcl.`) | ADJUDICATE `adjudicate_instrument` (`not_in_lexicon`) |
| Read and not matched to the roster | 0 | 0 | |
| Filed and unread: the slot join and staff_family give the kind, but `run.name` readers do not read it | all 128 | all 7 | EXPORT `_x_placed_streams` (2.439), 2.519 `_tag_wind_voice_cells` |
| Held out by a rule: staff_family's same-clef guard (2.306) | 5 / 73 (cello slot printed in tenor clef) | 3 / 28 (horn slot 5 also holds a horn read in bass clef, 26/1/5; the cello slot holds tenor and treble) | `staff_family.decide` |

With the connection, 123/128 Litolff staves (1993 bars) are named strings and 4/7 Brahms staves (35 bars) are named brass. The rest stay unknown.

## Seeded look on the print (seed 2521; my own look)
- **Litolff, 12 of the 128:**
  - staves: 9/0/11, 9/0/9, 2/0/9, 15/0/8, 4/0/8, 5/1/4, 16/1/9, 7/1/10, 12/0/7, 14/1/9, 2/0/8, 15/1/7.
  - On every one the margin is bare. The staff's place in the string group, its clef (treble / alto / bass) and the named page-1 lineup give a musician the name: Violin I or II, Viola, or Cello/Bass.
  - The kind (strings) is right on 12 of 12. The slot's name is right on 12 of 12. On staves shared by two instruments ("Bassi", or "Vcl." and "Basso" printed inside the system) the slot names it Cello, which is half the name. The kind is still right.
  - On p4, "Vcl." and "Basso" are printed inside the system and are not read. They are not margin labels.
- **Brahms, all 7:** five horn staves carry only `(C)` / `(Es)` / `in C 1 2`, with `Hr.` / `4 Hörner` printed between them. The other two (25/1/10, `Vel.`) are a cello. The slot's name is right on 7 of 7. The connection names 4 (all right, brass); 3 stay unknown.

## The truth pages (staves in the user's sheets, scored against the record)
| page | own name right / unnamed / wrong | part name right | kind with flag ON right |
|---|---|---|---|
| Litolff p2 | 14 / 8 / 0 | 22 of 22 | 22 of 22 |
| Litolff p3 | 11 / 8 / 0 | 19 of 19 | 19 of 19 |
| Brahms p1 | 22 / 0 / 0 | 22 of 22 | 22 of 22 |

The unnamed ones are the Violin I, Violin II, Viola and Cello & Bass staves on each system. Cello & Bass is scored right as Cello.

## What was built and its never
The build is a connection, not a guess.
- `export._connect_unnamed_staff_kind`, called in `build`, sets `StaffRun.kind_from_part`.
  - It sets it only where `staff_family.decide` answers "same part named elsewhere" with strings, woodwind or brass.
  - It never writes a name, a part name or a transposition.
- `export.run_unison_family(run)` gives the own name's family first, else that kind. With the flag OFF it is exactly `staff_unison_family(run.name)`.
- `_x_placed_streams` now calls it.

Never, in plain words: a staff with its own name keeps it; nothing comes from position alone (no decided slot means no kind); named staves of the part that disagree give no kind; a clef different from the part's gives no kind (a cello in tenor clef stays unknown); percussion and other kinds get nothing.

Controls are 4 tests (`tools/omr/tests/test_staff_kind_from_part_2_521.py`) on real verdict rows cut from the 12-13 night records (`fixtures/staff_kind_from_part_2_521.json`). They cover Litolff p2 bare strings, the p4 tenor-clef cello, Brahms 4/0/6 (Es) horn becoming brass, and Brahms 4/0/5 (C) horn staying unknown. The control can fail: with the slot rows removed, nothing connects.

Also added: a row in docs/flags-2026-09.md, and docs/data-flow.md regenerated.

**WHAT IT CHANGES TODAY: NOTHING.** I re-exported both whole 12-13 night movements, OFF against ON, on the same tree (export only; the change is EXPORT only). Both files are byte-identical and every counter is equal. On main, the only ON reader that asks by own name (2.439) sends 7 Litolff and 15 Brahms bars through `_place_columns`, and none of them is on an unnamed staff where the kind decides.

Its use is for 2.519: when that lands, its one call `staff_unison_family(run.name)` in `_tag_wind_voice_cells` should become `run_unison_family(run)`. That would bring in the 4 Brahms crook-only horn staves (about 27 bars with two or more heads). No Litolff bar moves, because those staves are strings.

No question for the user arose. The brace word naming every staff of a brace is already his ruling (page-facts §4, 2026-10-12; 2.95). The remaining unknowns (a tenor-clef cello, a horn slot holding a bass-clef horn, `Vel.`) are our own clef guard, and lifting it would change no written bar today either.

## The landing test, line by line
- Sean's three pages, no staff named right -> wrong and none newly named wrong: PASS. The file is unchanged; the kind with the flag is right on 63 of 63.
- A seeded 12 of newly named staves, at least 11 right and 0 wrong: PASS. Litolff 12 of 12; Brahms 4 of 4 (all 7 looked at).
- Nothing right -> wrong on his bars: PASS. Both files are byte-identical.
- Judged right -> wrong 0: 0 by construction. `judged score` reads the record, which is unchanged, and EXPORT is identical.
- Red bars not above OFF: PASS (identical).
- Fast tier, once, end to end (at 71cc7dd99, `-n 2`; run alone after another lane's run finished): 13309 passed, 1 failed, 15 skipped, 6 xfailed.
  - The one failure is `test_flag_docs_match_predicates::test_undocumented_is_exact_no_stale_entries`: the flag's row was outside the two tables the test reads.
  - Fixed in bf62482f4 (rows added to both tables). That file and the lane's own tests were re-run: 9 passed. The full tier was not re-run after this docs-only fix.

## Sheets (print only, numbered; my look, so a thin orange box marks the staff)
- `~/Desktop/ReEngrave-manager-briefs/2026-12-14/2521-sheets/look/litolff_01..12.png`
- `~/Desktop/ReEngrave-manager-briefs/2026-12-14/2521-sheets/look/brahms_01..07.png`
- Contact sheets: `litolff_contact_1.png`, `litolff_contact_2.png`, `brahms_contact.png`
- Keys: `litolff_key.json`, `brahms_key.json`

These are not blind tiles; there is no question for the user.

## Not run
- No re-adjudicate or gather: the change is EXPORT-only, so a re-export of the saved record is the comparable process.
- 2.519 merged with this flag: not built here. 2.519's function belongs to that lane.
- No full frozen sample run.

Scratch: `/private/tmp/claude-501/s/939606582134/scratchpad/r2521/` (extract.py, an.py, conn.py, crop.py, run.py, *_staves.json, w_*.xml/json).
