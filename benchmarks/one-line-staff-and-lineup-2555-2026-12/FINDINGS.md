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
3. `OMR_LINEUP_FROM_NAMES` (`identity._slot_from_named_lineup`, `_pick_named_reference`, `_staves_printed`, `_narrow_beyond_the_lineup`). The rule as a musician says it:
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

ROUND 2 MEASURES (2026-12-15 evening, manager's round-2 list; tree 3f7b26d32 unless said)

STOP: THE MERGE OF origin/main (610a3667a) CONFLICTS INSIDE A FUNCTION BODY. Per the manager's rule, I aborted it and the branch is unmerged. The conflict is in `identity.py`, both times between 2.541's clef gate (main) and this lane:
(a) In the `adjudicate_slot_index` decorator's `reasons`:
   - HEAD: `"forced_by_constraints", "one_line_staff", "beyond_the_lineup", "beyond_the_lineup_no_room"),   # ROADMAP 2.555`
   - main: `"family_block_clefs_disagree", "forced_by_constraints"),`
(b) In the `adjudicate_slot_index` body, at the `_place_in_family_block(...)` call:
   - HEAD: `n_staves=n_staves, used=(ordinal.id, count.id))`
   - main: `n_staves=int(count.value), used=(ordinal.id, count.id))`, then a new block: `if placed is not None and placed.reason == "family_block_clefs_disagree": return placed` (ROADMAP 2.541's comment).
My proposed resolution, NOT applied: keep both reason lists, and take main's call with `n_staves=n_staves` (equal to `int(count.value)` when the flag is OFF). Keep main's `family_block_clefs_disagree` early return unchanged.
Because the merge stopped, steps (2)-(4) of the page-level proof did NOT run: the ON arm against `read3/on/`, the `bar_truth compare` on Litolff p2/p3 and Brahms p1, and `judged score-file` on both plates. Comparing my unmerged tree to an origin/main OFF arm would not be like with like.

THE BRAHMS WHOLE-MOVEMENT ARMS: NOT RUN TO THE END.
- The OFF arm (traced export of the 2.4 GB record) grew to 46 GB of memory in 4 hours. The manager stopped it at 23:10.
- The ON arm had just started; I stopped it on the manager's order.
- No whole-movement Brahms, Mozart or Tchaikovsky run exists. The second Litolff arm pair (traced, for score-file) never started.
- Process lesson: the traced export (`lane_report.traced_export` + `parse_symbols` over the whole record) is not page-sized. A whole-movement arm with symbols needs a page filter first.

MAHLER ON, ONCE ON THE FINAL TREE (3f7b26d32, both flags).
- Slot verdicts and slot reasons are identical to the earlier ON arm (which ran before 29dcfbe12). Every export counter is equal, and the MusicXML is identical apart from the rg trace stamps.
- So the headline numbers stand, measured on what would land: 11 of 11 systems with a reference, and notes not written 3,546 -> 1,624.

THE FINDER FLAG ON REAL PAGE GATHERS (`OMR_ONE_LINE_STAFF_COUNTED`; small gathers, one at a time, 600 dpi). Read-noise count per arm (`worker silent for|surya failed|crop abandoned`):

| arm | noise lines |
|---|---|
| mp0.off | 0 |
| mp0.on | 0 |
| mp0.on2 | 0 |
| mp3.off | 0 |
| mp3.on | 0 |
| lp2.off | 0 |
| lp2.on | 3 |
| lp2.on2 | 3 (re-run alone, still degraded) |

| page | one-line printed | found OFF | found ON | five-line OFF / ON | systems OFF / ON |
|---|---|---|---|---|---|
| Mahler p0 | 5 (my look at the page, the real-pixel test's fixture) | 1 | 5 | 17 / 17, same y | 1 / 1 |
| Mahler p3 | 4 (Becken, Gr.Tr., Kl.Tr., Tamtam; my crop look) | 4 | 4 | 17 / 17, same y | 1 / 1 |
| Litolff p2 (tuned) | 0 | 0 | 0 | 22 / 22, same y | 2 / 2 |

- Litolff p2: the exported page is BYTE-IDENTICAL OFF vs ON and OFF vs the re-run ON2.
   - The degraded ON arm's record differs from OFF only in five margin readings ("Fl."/"Fi.", "Ob."/"Od.", "Tp."/"Tr."), and with them one instrument verdict (Timpani -> Trumpet on 2/1/6).
   - The re-run ON2 reads every margin label the same as OFF, so that was OCR noise, not the flag.
   - The re-run still logs 3 noise lines, so a fully clean ON arm was not obtained.
- Mahler p3: the exported page is byte-identical OFF vs ON. The flag finds no new line here, since all 4 were already found.
- Mahler p0: the exported page DIFFERS. The ON file writes 22 parts to OFF's 18 (178 notes in both):
   - The four newly found percussion lines are written as four empty parts ("Staff p0-s0-13..16", 0 measures), beside the existing empty part for the line found OFF. That empty-part writing is export's existing behaviour for a one-line staff, not built here.
   - A RIGHT NAME BECOMES UNREAD under the flag: staff 7, the first trumpet staff, "Vier Trompeten in B.". OFF reads it by Surya twice (two clean gathers). ON reads "| Vier" by Tesseract twice (two clean gathers, files identical), so the instrument goes from Trumpet (decided) to abstained, and its part loses its name.
   - The crop box is the same in both arms. What differs is the Surya batch: 19 crops ON vs 16 OFF, the new lines' crops added. My unproven reading is that the batch composition changes Surya's answer on that crop.
   - It is right -> unread, not right -> wrong. But it is a loss caused by the flag, through a reader outside this lane's fence (margin reader, 2.542).
- Percussion heads in a neighbour's cells: NONE on p0 or p3, OFF or ON.
   - The detector draws no box at all on the percussion lines (p3: 0 note heads in the band, though the print has heads on Gr.Tr., Kl.Tr. and Tamtam). The percussion notes are unread and uncounted, not misplaced.
   - Two other percussion marks ARE filed in the first violins' cell below, the same OFF and ON:
     - The Tamtam's whole rest is refused, `rest_clipped_by_crop`.
     - The Tamtam's "pp" (3 boxes) is decided a dynamic.
   - Whether export writes that "pp" on the violins: not traced.

MOZART / TCHAIKOVSKY: NOT RUN. Their re-exports are whole-movement and not page-sized; the manager's order was no whole-movement run tonight. The trace (same reference, span == count, 0 systems differ) remains the only evidence.

THE OWNER'S RULING, quoted beside the rule.
- Asked "does a score's first page name every instrument that plays in the movement?", Sean said: "Usually it does have all instruments". He gave two exceptions: doubling instruments (the primary is listed, or "Flute 2 / Piccolo") and very large scores (30+ staves, with an instrumentation page at the front).
- OURS (manager's reading): the rule as built stays, the system naming the most instruments, then the most staves; a tie with different names abstains.
- NEVER: an instrument named later that the lineup's system did not name is never forced into an existing slot.
   - Named staff, wider system: abstains `not_in_reference`. Code: `_slot_from_named_lineup`, `reason = "not_in_reference" if mine[here] not in ref_names`.
   - Named staff, shorter system: `_forced_pairing` matches equal names only, so it abstains `not_in_reference`.
   - Measured on Mahler ON: p5's "Gr.Tr." staff, named nowhere on the first page, abstains `not_in_reference`.
   - Edge: a staff whose name was NOT read can still be placed by the family-block / constraint rules (2.26 / 2.541, unchanged). This never is stated for NAMED instruments only.
   - MET for named instruments. There is no unit test of its own: the Mahler instance is the control.

LANDING TEST, LINE BY LINE, PER PART (they may land separately)

A. The crash fix (`stroke_map.map_strokes`, no flag):
1. No crash on a one-line staff (real pixels): MET. The real-pixel test passes; Mahler p0 / p3 gathers exit 0 with 0 tracebacks.
2. At least 9 of 11 Mahler systems with a reference: not this part's.
3. No right name becomes wrong: MET. It changes only strokes on one-line staves; Litolff p2's exported page is identical with the fix in both arms.
4. The tuned plates' files unchanged: MET for Litolff (whole movement byte-identical, round 1; p2 page identical, round 2). Brahms NOT RUN.
5. `check` not above main: MET on 3f7b26d32 (247 = merge-base). Not re-run after a merge, because the merge stopped.

B. `OMR_LINEUP_FROM_NAMES`:
1. No crash on a one-line staff: not this part's.
2. At least 9 of 11 systems with a reference: MET, 11 of 11, measured again on the final tree.
3. No right name becomes wrong: MET by construction (instrument verdicts untouched, tested) and on Litolff (byte-identical whole movement). The Brahms, Mozart and Tchaikovsky files are NOT RUN; trace only.
4. The tuned plates' files unchanged: Litolff MET; Brahms NOT RUN.
5. `check`: MET (247).

C. `OMR_ONE_LINE_STAFF_COUNTED`:
1. No crash: MET (p0 and p3 gathers ON exit 0).
2. A reference on 9 of 11: not this part's. Its slot half (abstain `one_line_staff`) is inside the 11/11 run.
3. No right name becomes wrong: NOT MET in spirit, MET in letter.
   - Mahler p0's first trumpet staff goes from right (Trumpet) to UNREAD under the flag, reproduced on two clean gathers.
   - No name becomes wrong.
   - The cause lies in the margin reader's batch (outside this fence); it is not fixed.
4. The tuned plates' files unchanged: MET for Litolff p2 (page byte-identical; ON arm noise-degraded, re-run degraded too, but labels equal OFF). Brahms NOT RUN.
5. `check`: MET (247).
Found against printed: p0 5 of 5 (OFF 1), p3 4 of 4 (OFF 4). Five-line staves equal OFF/ON on all three pages.

NOT RUN in round 2:
- The merge (STOP) and everything after it: page proof ON arm, bar_truth compare, judged score-file.
- Brahms, Mozart and Tchaikovsky re-exports.
- Whether the p3 Tamtam "pp" is written on the violins.
- Why Surya's batch changes staff 7's read.
Scratch: `/private/tmp/claude-501/s/939606582134/scratchpad/l2555` (the round-2 records and files are in `r2/`). Size at the end of the round: 0.3 GB (304 MB).

ROUND 2, PAGE PROOF (2026-12-15, merged tree 6b100bb68 = origin/lane-2.555 7a73eaf7b + origin/main; STAGED, ADJUDICATE identity)

The merge: one conflict, `identity.py` `adjudicate_slot_index`, resolved as the manager dictated: reasons keep main's `family_block_clefs_disagree` and the lane's `one_line_staff`, `beyond_the_lineup`, `beyond_the_lineup_no_room` with `forced_by_constraints` once; the `_place_in_family_block` call is main's block with its early return, with `n_staves=n_staves`. ROADMAP, data-flow, ink-rules equal main's; version_memory kept both. Tests (single process): the lane's four test files + test_family_block_needs_clefs_2541 + test_staged_unnamed_block: 40 passed, 0 failed.

Arms. OFF = `read3/on/` = origin/main 9138a50c2, no flags, Litolff p1-3 (counted p2,p3) and Brahms p0-1 (counted p1), 600 dpi, exported with symbols. Main has since moved by landings 2.541 and 2.554 round 2; both were proved byte-identical on these pages. ON = this merged tree with only `OMR_LINEUP_FROM_NAMES=1`, same pages and calls (`lane_report.gather_one` then `arm` export), one gather at a time, `OMR_SURYA_KEEP_ALIVE=0`. `OMR_ONE_LINE_STAFF_COUNTED` never set.
Read noise (`worker silent for|surya failed|crop abandoned`): OFF Litolff 0, OFF Brahms 0, ON Litolff 0, ON Brahms 0. No arm degraded.

Compare:
- Exported MusicXML (`cmp`): Litolff byte-identical; Brahms byte-identical. So nothing changed by kind (part names, staves held out, notes, rests: all 0 gained/lost).
- `bar_truth compare`: Litolff p2, p3: every kind right->wrong 0, unwritten->wrong 0, wrong->right 0, right->gone 0. Brahms p1: the same, all 0.
- `judged score-file` (each arm's symbols.json; files identical so each arm gives the same numbers): Litolff TOTAL right 42, wrong 1, not written 3, marked 8, no place 306; Brahms right 14, wrong 0, not written 13, marked 5, no place 278. right->wrong 0 (the one Litolff wrong is in both arms).
- Whole-file counts of the gathered pages, OFF -> ON from symbols.json: Litolff red bars 17 -> 17, notes not written 419 -> 419, blue marks 186 -> 186, hosts 1310 -> 1310; Brahms red 12 -> 12, not written 608 -> 608, blue 111 -> 111, hosts 846 -> 846. The symbols files differ only in seconds and fingerprint.
- `python3 -m tools.omr.staged.check` on the merged tree: TOTAL 246 (main 246); the lane adds no finding on the merged tree.

Landing test, line by line (this proof):
- Crash fix, 1 (no crash, real pixels): MET (unit test passes on the merged tree; unchanged from round 1). 3 (no right name wrong): MET on Litolff and Brahms files, byte-identical. 4 (tuned plates unchanged): MET for Litolff and now Brahms p0-1. 5 (check not above main): MET, 246.
- `OMR_LINEUP_FROM_NAMES`, 2 (11 of 11 Mahler): not re-run here (round 2 measure stands). 3 (no right name wrong): MET on Litolff and Brahms, byte-identical, judged right->wrong 0, bar_truth 0. 4 (tuned plates unchanged): MET, Litolff and Brahms both byte-identical. 5 (check): MET, 246.
NOT RUN: Mozart, Tchaikovsky and Mahler on the merged tree; the OFF arm was not re-gathered on current main (the read3 arm was used, proved identical by the two landings); `OMR_ONE_LINE_STAFF_COUNTED` (stays OFF). The OFF-arm noise was not re-read beyond the 0 counts above.
Scratch: `/private/tmp/claude-501/s/939606582134/scratchpad/l2555/pp`.

ROUND 2, LINEUP BESIDE THE FAMILY-BLOCK GATE (2026-12-16; STAGED ADJUDICATE, merged tree f88ee78df, flags: unset vs `OMR_LINEUP_FROM_NAMES=1` only)

Why: the merge joined the lineup rule and 2.541's clef gate in `adjudicate_slot_index`; nothing had run them together.
1. Where the flag is read: `identity.py:471` (`if lineup_from_names_enabled():` inside `adjudicate_slot_index`; the reader is defined at 968, env name at 959). No GATHER file names it. ADJUDICATE or later: confirmed, no STOP.
2. Method: SAVED gathers only, no new gather. Each re-adjudicated and exported twice (verdicts cleared, `rebuild_gather` + `run_stages`, `lane_report`'s traced export; script `l2555/r2/arm2.py`), one process at a time, `OMR_SURYA_KEEP_ALIVE=0`, into `/private/tmp/claude-501/s/939606582134/scratchpad/l2555/r3/`.
   a. Tchaikovsky 4, pdf pages 136-138 and 141, lane 2.541 round 2's fresh gather (`scratchpad/r2/tch4_gather.record.json`; path found by its size and time, the FINDINGS gives none): 10 systems, all with a reference both arms. Slot verdicts OFF -> ON: 0 staves differ (same outcome, value, reason, candidates on all 59 staves); reasons identical: family_block 25, named 16, paired_by_name 8, full_lineup 1, ambiguous_pairing 1, unnamed_in_short_system 1, narrowed family_block_clefs_disagree 10. 141/1 and 141/2 stay narrowed `family_block_clefs_disagree` (10 staves, no name written); the five string systems 137/1, 137/2, 138/0, 138/1, 138/2 stay decided `family_block`. MusicXML identical, notes not written 999 -> 999.
   b. Mahler 5 (Peters), page gathers p0 and p3 (`l2555/r2/mp0.off.record.json`, `mp3.off.record.json`, the flag-OFF arms; the whole-movement "11 of 11" is NOT re-run here). p0: systems with a reference 1 of 1 -> 1 of 1, notes not written 20 -> 20, slot diffs 0. p3: 1 of 1 -> 1 of 1, 106 -> 106, slot diffs 0. MusicXML identical. A single-system page cannot show the lineup rule's effect (it acts across systems), so this is a no-harm check, not a measure of the gain.
   c. Mozart 40 (Barenreiter), lane 2.531's gather of 23:35 (`scratchpad/r3/moz/mozart.gather.gathered.record.json`, pages 0, 6, 7): 6 systems, reference 6 of 6 -> 6 of 6, 0 staves differ (full_lineup 45, named 9), notes not written 190 -> 190, MusicXML identical. Every staff name unchanged.
   No saved gather failed to load.
3. "No right name becomes wrong" with the flag ON beside the clef gate: MET on Tchaikovsky (59 of 59 slots identical, the 141 narrowing kept), MET on Mahler p0 and p3 (0 of 18 and 0 of 17 differ), MET on Mozart (0 of 54 differ), by identical verdicts and files, not by Sean's look. NOT RUN: Mahler whole movement on the merged tree, Brahms/Litolff beyond the earlier page proof.
No landing, no default flip, `OMR_ONE_LINE_STAFF_COUNTED` never set.

ROUND 4, THE LINEUP STANDS BEHIND WHAT ALREADY DECIDES; THE "NO-LINES STAFF" CRASH (2026-12-16; STAGED ADJUDICATE and GATHER; branch `lane-2.555-r4`; build and tests only, the owner's re-gather had the machine; no gather, no OCR, no whole-movement record load)

CAUSE AND PROCESS LESSON.
(a) The four tests that failed with `OMR_LINEUP_FROM_NAMES=1` had one cause each, both a lineup that was not the lineup the old path used. `_pick_named_reference` returns the reference row cut at the LAST PRINTED NAME; the widest-system rule it replaced always padded the row to the system's staff count. Mahler-free proof, the bare-crook fixture: reference `Flauti, (C) Hr., Hr. (Es), Oboi, Fagotti` reads names only on the horns, so the lineup row was `[None, Horn, Horn]`, three slots instead of five. A bare-crook staff in a four-staff system then met `_place_in_family_block`, which runs BEFORE the bare-crook pairing and its roster veto, saw a horn pair at the END of a short lineup with deficit 0, and placed it `family_block`. The old path's reference had two unnamed slots after the horns, so the block did not fit, `_place_in_family_block` returned None, and the bare-crook rule (and the roster contradiction veto) ran. Three tests (`roster_SILENT`, `roster_AGREES`, `roster_CONTRADICTING`) are this one step-over; the contradiction test came out DECIDED because the veto was never reached. The fourth (`TestSlotIndex`, a lone unnamed system) is a different step-over: no system names anything, `_pick_named_reference` returns None, and the lineup path abstained `no_reference` where the old path's first branch (the system is the widest, so position is the answer) gave `full_lineup`: a "cannot tell" taken from silence.
(b) PROCESS LESSON: a rule that replaces how the reference is CHOSEN must also reproduce how the old reference was SHAPED (its length), because the decisions beside it (`_place_in_family_block`, the bare-crook rule) read the row's length as evidence. Round 3 compared Mahler gains and the tuned plates, not these unit cases; the flag was never run against the identity tests before the flip.
(c) Part B: the premise "main still crashes on Mahler page 8" is not true. The tracebacks in `scratchpad/l2556pp/c2/mah_off.log` come from a worktree whose `stroke_map.py` has the unguarded `half = (ln[4] - ln[0]) / 8.0` at line 1768 and no `len(ln) < 5` guard, i.e. a tree without commit 87dd8dc23 (the round-3 fix). On main the same page's real pixels pass. A night run was judged on a tree that lacked a fix main already had.

STEP 0 (written before any code change, scratchpad `l2555r4/step0.md`): as in (a).

BUILT (STAGED ADJUDICATE, `identity._slot_from_named_lineup` and its call in `adjudicate_slot_index`; still behind `OMR_LINEUP_FROM_NAMES`, default OFF; nothing else touched):
1. The named reference row is padded with `None` to the number of staves the reference system prints (what the old path did), so the unnamed staves at the foot of the lineup still stand there. The family-block and bare-crook decisions therefore see the same lineup length as before, and `_place_in_family_block` returns None where it did.
2. Where no system on the document prints any name, the lineup path hands the system back to the old path unchanged (a lone unnamed system IS the full lineup). Two systems that name equally much and differently still abstain `no_reference` (as built in round 1).
NEVER: the lineup-from-names reference never replaces a bare-crook pairing, never decides where the roster check abstained, never takes `full_lineup` from a lone unnamed system. It only answers where the readers before it were silent. It is the same rule as the musician's: the names on the page say who plays, a line the page has already named or paired keeps that answer, where page and roster disagree nobody is named.

TESTS (single process, no `-n`; `/private/tmp/claude-501/s/939606582134/scratchpad/l2555r4/files.txt` names the 28 files: test_accidental_family_2_201, test_family_block_needs_clefs_2541, test_first_lineup_join_2_527, test_key_kind_slots, test_lineup_from_names_2555, test_margins_2_106, test_signature_slot_is_no_bar_2_446, test_slots, test_staged_bare_crook, test_staged_chord_duration, test_staged_clef_slot_claim_2_208, test_staged_duration, test_staged_family_refusals, test_staged_identity_chain, test_staged_key_narrowed_slot, test_staged_key_slots_2_100, test_staged_key_slots_any_class_2_100, test_staged_margin_label_rungs, test_staged_slot_by_name, test_staged_slot_constraints, test_staged_slot_crook, test_staged_rest_slot_and_flag_direction, test_staged_refused_head_no_duration_2_143, test_lineup_swap, test_roster, test_work_roster, test_staff_labels):
- flag unset: 673 passed, 1 failed. flag `OMR_LINEUP_FROM_NAMES=1`: 673 passed, 1 failed. The same one both ways: `test_work_roster.py::test_the_staged_identity_decision_is_ungated` ("undocumented flag predicate(s) in the staged identity module": `family_block_needs_clefs_enabled`, `lineup_from_names_enabled`, `one_line_staff_counted_enabled`). Not mine: all three names are in `origin/main`'s `identity.py` already and the failure does not depend on the flag; it is a test whose `accounted` set is empty. Not touched.
- The four named tests pass with the flag set to 1 and unset (test_staged_bare_crook + test_staged_duration + test_lineup_from_names_2555: 112 passed both ways). None edited.
- The new test (below): 4 passed.

PAGE RECORDS, flag unset vs `OMR_LINEUP_FROM_NAMES=1`, each re-adjudicated and re-exported twice from the saved records (`arm2.py`, one process at a time, scratch `l2555r4/run/`; every run under 2 GB):
- Tchaikovsky 136-138 and 141: 10 of 10 systems with a reference both arms; 0 of 62 staves differ (outcome, value, reason, candidates); MusicXML identical.
- Mozart pp 0,6,7: 6 of 6 systems; 0 of 54 staves differ; MusicXML identical.
- Mahler p0 and p3 page gathers: 1 of 1 system each, 0 of 18 and 0 of 21 differ; MusicXML identical. (One system per page: a no-harm check; the lineup rule acts across systems.)
- Litolff (read3/on, pages 1-3): 5 of 5 systems, 0 of 53 differ, MusicXML identical. Brahms (read3/on, pages 0-1): 3 of 3 systems, 0 of 41 differ, MusicXML identical; part-partition verdicts identical on every record.
- MAHLER WHOLE MOVEMENT, cheaply: the 2.552 extract `scratchpad/l2555/mahler.json` holds exactly the rows `slot_index` reads for all 11 systems (staff_lines, margin_label, staff_ordinal, system_staff_count, bracket_block). Re-adjudicated here from those rows, flag ON, r3 code against r4 code: the per-system slot reasons are IDENTICAL on all 11 systems (script `l2555r4/mah_slots.py`, outputs `mah_r3_on.txt`, `mah_r4_on.txt`). Flag OFF: 127 staves `no_reference`, 8 decided; flag ON: 11 of 11 systems have a reference, 118 staves placed or narrowed (101 `paired_by_name`, 16 `named`, 1 `full_lineup`, 1 `forced_by_constraints`, 2 narrowed `beyond_the_lineup`), 24 `ambiguous_pairing`, 9 `unnamed_in_short_system` or `not_in_reference`, 9 `beyond_the_lineup(_no_room)`. NO Mahler gain is lost by this round.

PART B.
- WHAT IT IS ON THE PRINT (crops `out/print/2555-r4/mahler_p8_staff11_context.png`, `..._left.png`): the "Becken." (cymbals) staff under the Pauken, a REAL staff printed on ONE line with its noteheads, stems, rests and barlines. The finder found it with ONE line (staff 11 of the page, row 4470), not none. It is not a lost five-line staff and not a non-staff.
- REPRODUCED AT READER LEVEL on main: render p8 at 600 dpi, `detect_staves` (17 staves, line counts all 5 but staff 11's 1), `page_strokes.map_page`: no crash. With the 87dd8dc23^ `stroke_map.py` put in place, the new test raises `IndexError` at `stroke_map.py:1768`, the line in the night log.
- TEST `tools/omr/tests/test_one_line_staff_strokes_2555_p8.py` (fixture `fixtures/one_line_staff_2555_mahler_p8.png`, p8 rows 4050..4700): strokes on the one-line staff get no step and no local space, the five-line staff beside it keeps its steps, and a staff with ZERO lines (`line_ys == []`) is also mapped without a crash. It FAILS on the pre-fix tree (4 of 4 IndexError) and PASSES on main; it cannot fail on main because main already has the fix. No code change was needed for the crash.
- HOLD OUT AND COUNT: the existing `one_line_staff` abstention is behind `OMR_ONE_LINE_STAFF_COUNTED` (not mine tonight; stays OFF). A zero- or one-line staff is never read for pitch on main (no step, no space).
- AUDIT of every reader that takes `lines_at` or indexes a staff's lines: `stroke_map.map_strokes` (guarded `len(ln) < 5` and `len(mid) >= 5`), `page_strokes.PageStaff.lines_at`, `LocalStaff` (nominal not five: returns the nominal, no index), `page_arcs.line_model` (`len(ys) % 5` returns []), `page_owner.staff_frames`/`lines_at` (`len(ys) < 5` skipped, returns None), `claims.clef_slot` (`len(lines) < 5`), `header_ink` near line 378 (`len(lines) < 5`), `clef_pagewide` (`c_uprights`, `c_bars`, `read_box` index `lines[4]`; their lines come from `cell_lines_page`, which requires exactly five), `gather` meter (`len(line_ys) < 5` before `line_ys[2]`, twice), `gather` 17573 (>= 5), `far_head_owner.lines_at` (the staff dict's own lines; fed from bar cells, which a one-line staff has none of). None would crash on a one- or zero-line staff; none changed.

LANDING TEST, line by line:
- the four tests pass with the flag set to 1: MET.
- every identity/slot/margin-label/duration file passes flag unset and flag 1: MET except `test_work_roster.py::test_the_staged_identity_decision_is_ungated`, which fails both ways and on main (its flag-predicate list is empty). NOT MET as a literal "every", stated plainly.
- Tchaikovsky and Mozart no name or reason changes: MET (0 of 62, 0 of 54).
- Mahler p0, p3 every system has a reference: MET (1 of 1 each); whole-movement slot rows 11 of 11, identical to round 3: MET.
- Litolff and Brahms identity verdicts identical: MET (0 of 53, 0 of 41, files identical).
- crash test from real pixels that fails on main: NOT MET as stated (main does not crash; it fails on the tree before 87dd8dc23 and passes on main).
- `python3 -m tools.omr.staged.check`: TOTAL 246, status ok.
NOT RUN: any gather, OCR, page read through the pipeline; Mahler p8 through the pipeline; Mahler whole-movement record (only the rows `slot_index` reads); the full fast tier; `OMR_ONE_LINE_STAFF_COUNTED`; the lost trumpet name.

PAGE PROOF the manager releases after the re-gather (flags as named; one gather at a time; `OMR_SURYA_KEEP_ALIVE=0`):
  cd <worktree on lane-2.555-r4>; export OMR_SURYA_KEEP_ALIVE=0 OMRNED_PYTHON=/Users/seanjohnson/Desktop/ReEngrave/.venv-omrned/bin/python
  # Mahler p8, flags off: gathers without a crash
  python3 -u -m tools.omr.staged /Users/seanjohnson/Desktop/ReEngrave/library/editions/mahler/symphony-5-gmw-44/mahler--symphony-5-gmw-44--peters-1904--imslp111956.pdf --pages 8 --dpi 600 --weights auto --route-weights --out /private/tmp/claude-501/s/939606582134/scratchpad/l2555r4/p8.json
  # Mahler p0, lineup flag on: every system has a reference
  OMR_LINEUP_FROM_NAMES=1 python3 -u -m tools.omr.staged <same pdf> --pages 0 --dpi 600 --weights auto --route-weights --out .../p0_on.json
  # then, per saved gather: python3 -u /private/tmp/claude-501/s/939606582134/scratchpad/l2555/r2/arm2.py <record> <out-prefix>  with the flag unset and =1
