# 2.547 -- the readers 2.530 left: the range check, the clef and EVALUATE `name_part` ask the staff's PART (STAGED ADJUDICATE / EVALUATE; lane-2.547; flag `OMR_THREE_READERS_OF_THE_PART`, default OFF)

## Cause and process lesson
CAUSE (STAGED): a staff's part is decided once at ADJUDICATE and three readers still ask only the staff's own printed name. The count shows the fault is real but each reader's damage is different, and it is NOT mostly the one the roadmap row names: (a) the range check re-owns NOTHING through a part -- every notehead it newly refuses is a mis-owned copy (13 of 13 looked at on the print are the lower staff's head, a barline speck, a fermata arc, a letter of `pizz.`, never a note of the staff that holds them), so it is built as ABSTAIN; (b) the clef's instrument term, passed through `part_of` as the weak +1.0 term, changes NO outcome on four scores -- the real fault (2.548) is that a clef read OUTSIDE its instrument's line-start set is outvoted, not abstained; (c) `name_part` gives 365 nameless staves their part's name; the file gain is the part name on 330 of Mozart's 395 one-staff parts.
PROCESS LESSON: (1) count the CONSUMER'S population, not the staves: 98% of the "newly vetoed" contested glyphs on the first count were beams, flags, accidentals, dynamics, specks -- a pitch range says nothing about them; the heads were 31. (2) A part that rests on count or position (`family_block`, `forced_by_constraints`) put 38 of 472 Tchaikovsky glyphs through the veto without the gate -- the same ground as 2.541: a wrong part vetoes right ink. (3) Holding a wrong clef out at ADJUDICATE is not the end: INFER `fill_clef_gap` then refills the gap from other systems or the instrument's convention; read the INFER row, not only the ADJUDICATE one.

## Step 0 (no code; four saved records; `step0.py`; STAGED). "own" = the staff's own decided instrument; "part" = through `part_of`; "gated" = the part's own slot rests on a printed name or a lineup carried from one (`named`, `paired_by_*`, `full_lineup`; NOT `family_block`, `forced_by_constraints`, a condensed-staff rule)
Slot reasons of the nameless staves: Litolff full_lineup 20 / family_block 20 / forced 67 / condensed rule 21; Brahms full_lineup 6, forced 1; Mozart full_lineup 379 (332 with a named mate); Tchaikovsky full_lineup 18, family_block 65, forced 8, no slot 49. INTERPRETATION (ours, to confirm): `full_lineup` is "a lineup carried from a printed name" (position on a system as wide as the lineup whose staves page 0 named; "a system can omit a tacet part, never invent one"). Read as position alone it leaves the part giving nothing on any of the four scores.

| reader | Litolff / Brahms / Mozart / Tchaikovsky | verdicts that would change (gated) |
|---|---|---|
| range veto: candidate staves asked | 326 / 690 / 367 / 152 | |
| ...with an own instrument | 199 / 683 / 9 / 20 | |
| ...would gain one through `part_of` (any slot reason) | 122 / 4 / 307 / 79 | |
| contested glyphs a part newly vetoes, ALL glyph kinds, gated | 97 / 99 / 2164 / 38 | owner would change 7 / 47 / 405 / 10 (NOT built: beams, flags, accidentals, specks) |
| the same, NOTEHEADS only, gated, veto lands on today's winner | 6 / 0 / 24 / 1 = 31 | owner changes **0** everywhere: they are single-candidate contests; abstain, never re-own |
| the same without the gate (adds count/position parts) | 21 / 0 / 24 / 11 | not used |
| clef: staves asked / with own instrument / would gain one through the part | 331,203,128 / 691,684,7 / 395,11,337 / 161,21,86 | outcome or winner changes by the weak +1.0 term: **0 / 0 / 0 / 0** |
| clef: part's usual clef differs from the decided one (a contradiction), all / gated | 5,2 / 0,0 / 4,4 / 13,0 | 22 / 6: below 10 and 5 of the Litolff ones are real tenor-clef cellos |
| `name_part`: asked today / new names through the part, gated | 203 / 18 | Brahms 684 / 4; Mozart 11 / 332; Tchaikovsky 21 / 15 = **369** |

Clef contradictions listed (every one): Litolff 4/0/9, 5/1/6, 6/0/8, 12/0/10, 14/0/10 (cello decided tenor, part's usual bass: RIGHT on the print, tenor is a cello clef; 3 by count/position parts, 2 `full_lineup`); Mozart 0/1/7, 4/1/7, 16/1/7, 20/0/7 (viola decided bass: WRONG, an alto is printed; part `full_lineup`); Tchaikovsky 137/0/2, 137/1/2, 137/2/2, 138/1/2, 139/0/2, 139/1/2, 139/2/2, 140/0/2, 140/1/2 (viola bass), 141/1/2, 141/2/2 (viola treble), 141/1/3, 141/2/3 (cello treble): all `family_block`, never used. A usual-clef contradiction would send 2 right Litolff cellos to abstain: refused. Per 2.548 (the instrument's LINE-START SET, not its usual clef) the contradiction is the right test, and that is what is built.
Print check of the range-veto heads (seeded 13: Litolff 6, Mozart 6, Tchaikovsky 1; out/ crops in the scratchpad, my look, not Sean's): 13 of 13 are not a notehead of the staff that holds them (lower staff's head 6, barline speck 4, fermata arc 2, `pizz.` letter 1, dot 1... one tiny box). The part abstaining is right 13/13.

## What was built (one flag, OFF; `docs/flags-2026-09.md`)
1. RANGE CHECK (`ownership._range_veto` -> `_part_range`; read by `adjudicate_glyph_owner`): where the candidate staff has no instrument of its own, a NOTEHEAD whose implied pitch is outside the written range of the instrument its part names (`staff_family.name_backed_part_on_evidence`) gives a zero-weight term; the contest whose WINNER carries it ABSTAINS `range_impossible_by_part` (held out as `owner_not_read`, counted, never written, the other staff never named). NEVER: a staff with its own name (the old -6 veto stands), a part by count or position, a clef differing from the part's, a beam / flag / accidental / dynamic / speck, an owner.
2. CLEF (`clef.adjudicate_clef`, `_held_by_instrument`; the weak term is UNCHANGED, passing `part_of` into it was counted first and changes nothing): a clef read OUTSIDE the clefs its instrument prints at the start of a line is held out NARROWED `clef_outside_its_instrument` with both the read clef and the set kept, where the instrument is the staff's own printed name or its part by lineup (`staff_family.instrument_for_clef`; the staff's own clef is not asked: no circle). NEVER: a part by count or position, a human's reading, a clef that changes inside a line (it is a different row), a clef from the part (it supplies none).
   CONVENTION ASSUMED: the per-instrument set (`staff_family.CLEFS_AT_A_LINE_START`; flute, oboe, clarinet, trumpet, violin treble; bassoon bass/tenor; horn treble/bass; trombone alto/tenor/bass; viola alto/treble; cello bass/tenor/treble; timpani, tuba, contrabass bass; harp, piano treble/bass; an unlisted instrument has none). WHAT WOULD FALSIFY IT: a score printing a line start outside its row with the clef right on the print (a bass-clef trumpet, a treble timpani). NOT CONFIRMED by the user except the cello and the string line-start pattern (2.548's report).
3. `name_part` (EVALUATE, `fires_unsettled`): a staff whose own name is unread gets `<part-name>` from its part, reason `from_part`, basis = its slot and the named mates; only a gated part, only where the staff's clef is the part's.

## Measure (re-adjudicate ADJUDICATE..EXPORT from the saved records, OFF vs ON, no gather; `arm.py`)
- Slice Litolff pp 2,3,9,12,14 and Brahms pp 1,4 (`lane_report arm`): exported MusicXML byte-identical OFF vs ON on both; `bar_truth compare` 0 / 0 (Litolff p2 seen; p3 not seen by the slice file; Brahms: no rg stamps, not checked); `judged score-file` right->wrong 0, other 0 on both docs.
- WHOLE Tchaikovsky: 7 owner verdicts change (1 head abstains by part; 6 own-name vetoes on a staff whose clef moved), 13 part names written, notes 3849 -> 3835 and rests -6. Clef: 3 staves change: 136/0/9 (trombone, decided treble, alto printed) -> held, INFER refills it bass `clef_from_instrument_convention` (a blue guess, still wrong); 136/0/14 -> held, INFER refills bass from other systems (still wrong, now a guess); 145/0/9 (INFER copy) -> unread. 145/0/14 unchanged.
- WHOLE Mozart: 24 heads abstain (all `distance` -> `range_impossible_by_part`, exactly Step 0's 24), notes 9672 = 9672 (those copies were not written anyway); 330 PART_NAME verdicts (332 predicted: 2 where the clef differs) so 330 of 395 one-staff parts print their instrument (Flute 43, Oboe 43, Horn 86, Bassoon 45, Violin 43, Cello 43, Viola 38) instead of `Staff pN-sM`; parts stay 395 (joining them is 2.527's flag). Clef: the 4 wrong viola staves (0/1/7, 4/1/7, 16/1/7, 20/0/7), decided bass on an alto, are held and INFER refills them ALTO from other systems (`clef_from_other_systems`): all 4 right on the print per 2.548.
- NOT RUN: whole Litolff and whole Brahms (787 MB and 2.4 GB re-adjudicates; the slices above are identical and Step 0 predicts no change: 2.548 found 0 decided clefs outside the set on both). The Brahms and Litolff clef claim rests on 2.548's count, not on this lane's run.

## Landing test, line by line
- range check changes at least 10 verdicts: 31 heads Step 0, 25 whole-run (24 Mozart + 1 Tchaikovsky); Litolff 6 are on pages 9,12,14 and none changed the slice file. MET. None right -> wrong on his pages: slices identical; the 13 looked at are all right to abstain. MET.
- clef changes at least 10 verdicts: 7 (Mozart 4, Tchaikovsky 3). NOT MET: below 10. The coordinator asked for the 8 targets; the weak-term version changes 0, the contradiction as a usual-clef test changes 6 and costs right cellos. Manager decides whether 7 is enough for a connected reader or whether it joins 2.548/2.539. 2.539's `OMR_F_CLEF_NEVER_ON_C_UPRIGHTS` is said by 2.548 to stop Mozart 4 and Tchaikovsky 136/0/14 directly (not measured here, not on main): the overlap is 5 of the 7.
- no DECIDED clef on Litolff or Brahms changes: on the slices identical; whole-movement not run (see above). 
- name_part: 369 verdicts planned, 343 written across the whole Mozart and Tchaikovsky runs. MET (>= 10); file gain is part names only.
- `inventory`, `wiring` do not rise: the first check run read 248 and `inventory` broken (the clef's `slot_index` read sat in a helper, not the decision's own body: fixed by reading the staff's own slot in `adjudicate_clef`); re-run: `staged.check` TOTAL 247 (main 247), inventory 9 ok, wiring 90 ok. MET.

## Not run
Whole Litolff and Brahms; a gather; a page read; the full fast tier; sheets for Sean (no question needs him except the clef line-start set and the `full_lineup` reading, above). Tests run (single process): `test_three_readers_of_the_part_2_547.py` (30), plus ownership, evaluate order, 2.530, 2.521, ledger, clef files: all pass (666 clef-family + 226 owner-family earlier, 59 after the last edit).

## Round 2: the flag split in three

`OMR_THREE_READERS_OF_THE_PART` is gone; each reader has its own flag, default OFF, each also needing `OMR_ONE_READER_OF_THE_PART` (the part itself). No behaviour change: all three set is the old flag ON, none set is the old flag OFF (`arm.py` now sets all three together; `arm1.py` runs one arm with named flags).

| flag | reader | predicate |
|---|---|---|
| `OMR_NOTEHEAD_OUT_OF_ITS_PARTS_RANGE_IS_HELD` | range check abstains on a notehead outside its part's range | `staff_family.range_held_enabled` |
| `OMR_NAMELESS_STAFF_TAKES_ITS_PARTS_NAME` | `name_part` gives a nameless staff its part's name | `staff_family.name_from_part_enabled` |
| `OMR_CLEF_OUTSIDE_ITS_INSTRUMENT_IS_HELD` | a clef outside its instrument's line-start set is held out | `staff_family.clef_held_enabled` |

Each has a row in both tables of `docs/flags-2026-09.md`; the test file points each test at its own flag and has one test per flag that the other two readers do not move when only it is set. Checks: touched test files 104 passed (single process); `staged.check` TOTAL 247, ok; `flow_map --check` was stale, regenerated, now current.

**Which whole-run number belongs to which flag.**
- Range check: the 25 abstaining heads (Mozart 24, Tchaikovsky 1) and the Mozart notes count (9672 = 9672, unchanged).
- `name_part`: the 343 names (Mozart 330, Tchaikovsky 13).
- Clef flag: the 7 clef staves (Mozart 4 viola staves, Tchaikovsky 3).

**Tchaikovsky notes 3849 to 3835 and rests 2072 to 2066 come from the clef flag, not the range check.** One re-export of Tchaikovsky with range and name set and the clef flag off gave notes 3849 and rests 2072, identical to all OFF, with the one `range_impossible_by_part` head still abstaining. So the range check and the names move no note or rest there; the -14 notes and -6 rests are the clef holds (136/0/9, 136/0/14, 145/0/9 refilled or abstained by INFER). This corrects the round 1 wording, which read the drop as the range check's.
