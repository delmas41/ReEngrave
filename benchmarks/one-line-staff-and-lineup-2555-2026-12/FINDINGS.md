LANE 2.555 REPORT: a one-line staff is a staff, and the lineup comes from the names, not from the widest page. STAGED GATHER (crash, staff finder) + STAGED ADJUDICATE `identity` (reference lineup). Branch `lane-2.555`.

CAUSE AND PROCESS LESSON (first)
1. THE CRASH (STAGED GATHER, `stroke_map.map_strokes`). The page stroke map measures every stroke against `PageStaff.lines_at`, the lines of the nearest staff. For a percussion staff that list has ONE line, and `ln[4]` / `mid[4]` raised IndexError. Every staged reader was written for five lines. The per-cell readers are protected by accident: one-line staves get no bar cells (`measure_extractor` `len(line_ys) >= 5`). The page-wide stroke map was the first page-wide reader with no guard.
2. THE LOST LINES (SHARED GATHER, `staff_detector._single_line_staff_rows`). On Mahler p0 the finder kept 1 of the 5 percussion lines printed:
   - Three lines were dropped as "interlopers". A candidate line's length is read on three pixel rows, and a 1-2 px line on a tilted scan drifts out of them (1904-2337 px measured against 2672). Followed along its own ink, each of the five measures 3579-3581 px.
   - "Becken." is 3.0 spaces below the Pauken staff, but the 4-space clearance is asked of complete five-line staves too.
   - Kl. Trommel and Tamtam stand 3.98 spaces apart, half a pixel inside the clearance between two lone lines.
3. THE LINEUP (STAGED ADJUDICATE, `identity._pick_reference`, called by `adjudicate_slot_index`). Traced on the record, the rule is what 2.552 said:
   - The reference is the widest system by five-line count (`Q.SYSTEM_STAFF_COUNT`), tie-broken by the most staves named, and the tied rows must agree.
   - On Mahler, p2 and p9 tie at 18 and both name 14 staves, but their rows differ (p2 also has three one-line staves, p9 one), so the rule abstains. The first page counts 17 and was never a candidate.
   - Two things 2.552 did not say:
     - (a) The two widest systems were still joined by position while the reference abstained. Their positions disagree (p2 Contrabass at ordinal 19, p9 at 17, because the one-line staves take ordinals), so the 36 staves that were written were joined wrongly too.
     - (b) Ranking systems by staves named (my first cut) also fails on this score: p7 and p8 name every five-line staff (16, flutes tacet) to the first page's 15, and their rows differ. What picks the first page is the number of INSTRUMENTS named: p0 names 14, every other system 13 or fewer.
Process lesson: both faults rest on a count standing in for a musical fact. Five lines stand in for "a staff", and the widest system stands in for "the lineup". Both hold on the four tuned scores and both fail on the fifth. A rule about a page fact should name the fact (a staff, the instruments named), and the first trace should run on every record, not the one that showed the fault. My own first cut ("most staves named") passed its unit test on four Mahler pages and failed on the ten; the whole-record trace caught it before any measurement.

STEP 0 (no code; the five saved records; print counts are MINE)
(a) Which system is the reference, and why. Function: `identity._pick_reference(sizes, widest, names)`, called from `adjudicate_slot_index` on short systems; systems with count >= widest take their position directly. `first_lineup_plan` (2.527) calls the same chooser.
| score | reference today | first system of the movement | first page? | no_reference systems today |
| Litolff Beethoven 5 | p1 s0 (12 staves, 12 named) | p1 s0 | yes | 0 of 31 |
| Breitkopf Brahms 1 | p1 s0 (14, 14 named) | p0 s0 (14, 13 named: "in C 1 2" horn line unread) | NO, the second page | 0 of 53 |
| Bärenreiter Mozart 40 | p0 s0 (9, 8 named) | p0 s0 | yes | 0 of 44 |
| Jurgenson Tchaikovsky 4 | p136 s0 (17, 16 named) | p136 s0 | yes | 0 of 23 |
| Peters Mahler 5 | NONE (p2/p9 tie at 18, rows differ) | p0 s0 (17 five-line, 15 staves / 14 instruments named) | no reference at all | 9 of 11 (144 staves) |
Reading the brief's own rule literally ("a system that names EVERY staff") would leave four scores without a reference. Our reading names every staff of the first page on 1 of 5 scores (Litolff). The misses:
   - Brahms p0: the horn crook line "in C 1 2".
   - Mozart p0: no margin text read for Violino I.
   - Tchaikovsky p136: the OCR reads "Piccelo.".
   - Mahler p0: the lower horn staff of the brace reads "|", and the one-line staff has no name.
I built the reading that keeps every right reference: the system naming the most instruments, then the most staves; a tie with different names abstains. This departs from the brief's wording, so the manager should rule on it.
(b) One-line staves.
   - Printed: Mahler 24 on 10 pages (2.552's count). The other four movements print none: Litolff, Brahms, Mozart and Tchaikovsky first movements have no percussion beyond five-line timpani. That is from the scores' scoring, not a page look.
   - Found (record `staff_lines` with one entry): Mahler 17; the other four 0 (all 331 / 691 / 395 / 161 staves have five lines).
   - Mahler p0 on my branch with the flag on: 5 of 5 found (real-pixel test).
   Readers that assume five lines (grep + reading, `tools/omr/staged`, its adjudicators and the shared readers they call page-wide):
   - CRASH: `stroke_map.map_strokes` (`ln[4]`, `mid[4]`). Fixed.
   - SILENT-WRONG:
     - `page_arcs.line_model` (`len(ys) % 5`): returns [] for the WHOLE page when it has 1-4 one-line staves, and mis-groups lines into fake staves at a multiple of 5.
     - `gather.gather_page_claims` heading/footer prior (`gather.py` ~17440): one-line staves are left out of the staff tops/bottoms, so a percussion line near the top or foot of the page sits in the "heading text" zone.
     - `page_owner.staff_frames` / `bracketing`: no frame for a one-line staff, so a mark beside one can be offered the five-line staff beyond it.
     - `gather.gather_volta_brackets`: abstains for the whole system if its top staff is one-line.
     - `gather._gather_word_claims` word bands: ink on a percussion line counts as "between staves".
   - Root of most skips: `gather._spacing` reads `line_ys` only, ignores `Staff.line_spacing_px`, and files `STAFF_SPACING` abstained for every one-line staff.
   - ABSTAIN or SKIP (explicit guard):
     - `stroke_map.LocalStaff`
     - `clef_geometry._snap_to_staff_line`
     - `clef_pagewide.cell_lines_page` and `name_c_bar`
     - gather clef / key / key-object / key-change / meter / clef-slot passes (`< 5`)
     - `barline_ink.attach` (`== 5`), `barline_columns.rule_x_on_staff`
     - `bracket_ink`, `header_ink`, `far_head_owner.read_toward` (`bad_spacing`)
     - `ownership.staff_geometry` / ledgers / hairpin bind
     - `staff_detector._refit_misaligned_group`, `measure_line_geometry`
     - all the `measure_extractor` `>= 5` filters
   - UNREACHABLE today (per-cell; one-line staves have no cells): `clef_pagewide` `curl_round_line2` / `c_bars` / `read_box`, `claims.clef_slot`, `arc_claim`, `consequences`, the per-glyph rhythm / family / notehead adjudicators, `repeat_dots`.
   (This list came from a read-only sweep by a sub-agent. I verified `map_strokes`, `LocalStaff`, `page_arcs.line_model` and `clef_geometry:226` myself; the rest are its file:line citations, not re-read.)
(c) The divided strings. On p2 and p9 the print shows "Vcelle. get." / "get." / "Bässe. get." / "get.". The record reads:
   - "Voelle. get." (OCR): not_in_lexicon
   - "get.": not_in_lexicon
   - "Bässe. get.": Contrabass (orchestral_bass)
   - "get.": not_in_lexicon
   Today p2 slots them 17 / 18 / 19 / 20 and p9 slots them 15 / 16 / 17 / 18, both by position.

STOP GATE: the rule is what 2.552 thought. I did not stop. The two additions above ((a) and (b) under cause 3) are reported, not stopping faults.

WHAT WAS BUILT (flags default OFF; commits 87dd8dc23, 055381524, 83390ac20, 766484386, 6cd11de26, db1ef4ed5, 29dcfbe12)
1. BUG FIX, no flag (`stroke_map.map_strokes`). A stroke on a staff printed on one line is measured like any other, but it gets no step and no local space (`end_steps=()`, `staff_space_local=None`; every consumer already falls back to the page spacing). NEVER an index past the lines a staff has.
2. `OMR_ONE_LINE_STAFF_COUNTED`.
   - SHARED GATHER `staff_detector._single_line_staff_rows`: a percussion line's length is measured by following its own ink (`_traced_row_run`, kept inside the staves' x-window). It may stand two spaces from a complete five-line staff or from another lone line; with the flag off it must stand four.
   - Never a row the rest-of-a-staff test or the width rules refuse.
   - STAGED ADJUDICATE `identity.adjudicate_slot_index`: a one-line staff is held out with reason `one_line_staff`, not `no_ordinal`. It is never read for pitch; every five-line reader already abstains or skips on it (list above).
   - Its notes: it has no bar cells, so the record holds no notes on it to count. Whether its heads land in a neighbour's cell is NOT traced (see NOT RUN).
3. `OMR_LINEUP_FROM_NAMES` (`identity._slot_from_named_lineup`, `_pick_named_reference`, `_staves_printed`, `_narrow_beyond_the_lineup`; the body of the old short-system path moved unchanged into `_short_system_slot`). The rule as a musician says it:
   - The lineup is the list of instruments the score names, read off the system that names the most instruments, which is a movement's first page.
   - A system that prints exactly the lineup's staves (five-line count and every staff found) is the lineup, staff for staff.
   - A shorter system pairs by name, crook and block as before.
   - A wider one (divided strings) pairs its named staves by name; a staff beyond the lineup with no name of its own is narrowed to the slots between its named neighbours, never decided.
   - NEVER a reference by staff count; never one chosen between two systems naming equally many different names (abstains `no_reference`); never a named staff renamed (instrument verdicts identical OFF and ON, tested).
   - A shorter system is handed back to `adjudicate_slot_index` and paired by its own body, unchanged. (A first cut moved that body into a helper; `check` then rose 247 -> 251 because the inventory walk follows helpers only three deep, so three `wants` looked unread. It was put back, and `check` is 247 again.)
   - Fence kept: `_place_in_family_block`, `_family_block_clef_gate`, the margin readers and `export.py` were not touched. `_pick_reference` itself is unchanged, so 2.527's `first_lineup_plan` is unchanged.

CONTROLS (real rows / real pixels, each able to fail)
- `test_one_line_staff_strokes_2555.py`: Mahler p0 pixels, Pauken plus the Gr. Trommel line. On main's `stroke_map` it gives IndexError (3 errors, checked); on the branch it passes, with steps on the five-line strokes and none on the one-line ones.
- `test_one_line_staves_found_2555.py`: Mahler p0 pixels, rows 3700-5560. OFF finds 1 of 5 percussion lines, which is main's behaviour reproduced. ON finds 5 of 5, and no five-line staff is added or lost.
- `test_lineup_from_names_2555.py`: real margin texts and line counts of Mahler p0, p1, p2, p7, p8 and p9.
   - OFF reproduces `no_reference` on p0 and p1.
   - ON: p0 takes its positions; p1 pairs by name; p2's named staves take p0's slots ("Bässe. get." goes to the Bässe slot); the cello "get." staves are NOT decided; p9 matches p2.
   - A two-system tie abstains, and instrument verdicts are identical between the arms.
- Existing tests:
   - slot / identity / 2.527: 69 passed
   - stroke map / page strokes: 21 passed
   - `test_one_line_staves.py`: 28 passed together with the new file

THE MEASURE (saved records re-adjudicated and re-exported on this branch, OFF vs ON (both flags), one arm at a time: `review.rerun.rebuild_gather` + `run_stages` + `export_with_subjects`)
Mahler 5 mvt 1 (Peters 1904, 10 pages, 11 systems; the 2.552 record `mahler5-peters-mvt1-whole-20261215-fifth`). OFF ran 14:15-15:01, ON 15:01-15:51.
- Systems with a reference: OFF 2 of 11 (reproduces 2.552), ON 11 of 11.
- Staff slots, OFF: no_reference 127, no_ordinal 17, named 28, full_lineup 8.
- Staff slots, ON:
   - decided: paired_by_name 101, named 16, full_lineup 1, forced_by_constraints 2
   - narrowed: beyond_the_lineup 2
   - abstained: ambiguous_pairing 24, one_line_staff 17, unnamed_in_short_system 7, beyond_the_lineup 6, beyond_the_lineup_no_room 3, not_in_reference 1
- Staves named right / wrong / abstained: the instrument verdicts are identical between the arms by construction (tested), so 2.552's 135 / 7 / 21 stands unchanged. What moved is which PART each staff is written into.
- Slots checked against the print (MY reading of the margin names, not Sean's):
   - All 103 decided slots off the first page were set against the first-page name of the slot they took.
   - 101 are by name and agree.
   - "Erste Viol. 3" on p3 (the staff between Erste Viol. and Violen; the OCR misread "Zweite") went to the Zweite Violinen slot. Its instrument is Violin and its place is right; the misread is the margin reader's (2.542), not this rule's.
   - The 2 forced slots (p1 "3 4" -> the second trumpet staff; p4 "Erst 1 2" -> Fagotte, between the clarinets and the Contrafagott) are where the print puts them, by my look at the names around them.
   - p3's garbled brass names ("Posaunen. 6", "Tuba. 3" on the horn/trumpet staves) all abstain, none decided.
   - OFF, by contrast, joined p2 and p9 by position (p2 Contrabass at slot 19, p9 at 17).
- Parts in the file: OFF 20, ON 17; the dossier lists 38 players' parts. ON gains a Flute part, which OFF never wrote. It loses the four positional "Staff p2-s0-N" / doubled Violin parts OFF built from p2. Divided cellos and basses beyond the lineup, horns with ambiguous names, and the 17 percussion lines are not written.
- Events written (notes + rests in the file): OFF 1,089, ON 3,515.
   - notes_not_written: 3,546 -> 1,624
   - staff_not_identified refusals: 3,015 -> 1,090
   - arcs not written: 1,329 -> 1,174
   - articulations: 214 -> 172
   - direction words: 65 -> 12
   - ornaments: 41 -> 14
   - wedges: 51 -> 32
   - fermatas: 2 -> 1
   - dot_role not placed: 227 -> 218
- One new red mark: meters_not_read 0 -> 1. It is not a new misreading. A part now written lies on a system whose meter was never decided, and export marks that system's first bar "meter?" in red, as 2.348 rules.
Litolff Beethoven 5 mvt 1 (the 20261213 night record, 31 systems). OFF ran 15:51-17:01, ON 17:01-17:38, the ON arm on the final tree 29dcfbe12.
- The MusicXML files are BYTE-IDENTICAL.
- Every one of the 331 slot verdicts is the same: 0 changed. The reference is the same, and part_partition is the same.
- So judged right->wrong on Litolff is 0 trivially. The traced `judged score-file` was not run.
Brahms, Mozart, Tchaikovsky: NOT re-run whole (one heavy job at a time, two-job throttle, 18:00 stop). In its place, a trace on all three records:
   - The ON reference is the same system as OFF: Brahms p1 s0, Mozart p0 s0, Tchaikovsky p136 s0.
   - Every system's span (staves printed) equals its five-line count: no one-line staff on any of the three.
   - The "is the lineup" test picks the same systems as OFF's `count >= widest` on every system: 0 differ.
   - So ON runs the same branch with the same reference and `n_staves` for every staff, and gives the same slot values. This is an argument from the code and the records, not a measured file.

LANDING TEST, LINE BY LINE
1. No crash on a one-line staff, tested from real pixels: MET.
   - `test_one_line_staff_strokes_2555.py` uses Mahler p0 pixels. Main's code gives IndexError; the branch passes.
   - The one Mahler page-0 GATHER on the branch (87dd8dc23, 13:15-13:21) exits 0 with no Traceback and writes 178 notes. 2.552's gather crashed on this page.
2. At least 9 of Mahler's 11 systems have a reference: MET, 11 of 11 with the flag ON (OFF 2).
3. No name that was right becomes wrong on any of the five scores: MET by construction, and tested.
   - Instrument verdicts are identical OFF/ON in the unit test on real rows. The ON arm touches only `slot_index` (which PART a staff goes into), never `instrument`.
   - Litolff: the file is byte-identical.
   - Brahms, Mozart, Tchaikovsky: same reference and same branch, by trace only; their files were not re-exported.
   - Mahler parts: 0 decided slots disagree with the slot's first-page name, by my look, not Sean's.
4. The two tuned plates' files are unchanged:
   - Litolff: MET, byte-identical.
   - Brahms: NOT MEASURED. The trace says no slot can change (same reference, span == count on every system, the lineup test differs on 0 systems), but the file was not re-exported (18:00 stop, two-job throttle).
5. `check` is not above main: MET.
   - Branch 247, the merge-base 0828c9743 247.
   - A first run gave 251: my helper extraction hid three `wants` from the inventory's three-deep helper walk, plus one wiring scope note. It was fixed in 29dcfbe12, and inventory and wiring now equal the merge-base finding for finding.

BRANCH / NOT RUN
Branch `origin/lane-2.555`, head = the FINDINGS commit on top of 29dcfbe12. Flags default OFF: `OMR_ONE_LINE_STAFF_COUNTED`, `OMR_LINEUP_FROM_NAMES` (rows in `docs/flags-2026-09.md`).
Tests run (single process, own and touched files only), all pass:
- test_one_line_staff_strokes_2555: 3
- stroke_map_2_195 + page_strokes_2_260a_m2: 21
- test_one_line_staves_found_2555 + test_one_line_staves: 28
- test_lineup_from_names_2555 + slot_by_name / slot_constraints / slot_crook / identity_chain + first_lineup_join_2_527: 77
Scratch folder: 0.05 GB (`/private/tmp/claude-501/s/939606582134/scratchpad/l2555`, 48 MB).
NOT RUN:
- Brahms, Mozart and Tchaikovsky whole re-adjudicate/re-export. Brahms is the tuned plate whose file is NOT byte-checked.
- The traced `judged score-file` on any score.
- The Mahler ON arm ran before the refactor 29dcfbe12. The refactor is behaviour-preserving: 77 tests are identical, and the Litolff ON arm ran on it byte-identical. The Mahler file was not re-run on the final tree.
- The staff-finder flag is measured on Mahler p0 pixels only. No Mahler re-gather with it ON, so the 7 missing lines on the other pages are not counted as found. The ON measure above used the saved record's 17 lines.
- Whether a percussion line's heads land in a neighbour staff's cells: not traced.
- The silent-wrong five-line readers (`page_arcs.line_model`, the page-claims heading prior, `page_owner` frames, volta brackets, word bands, `gather._spacing`) are listed, not fixed.
- No tiles: no question arose that Sean's answers and the print could not settle. The open one is the manager's ruling on reading the brief's "names every staff" as "names the most instruments".
