# Ledger-line study, 2026-12-25 (ROADMAP 2.662) — why the last far notes are placed a line or space off

Read-only. Nothing built in the pipeline, nothing committed, no tracked file changed, no gather run. Worktree at `4aa1ac253` (origin/main merged).

**CONVENTION ASSUMED / WHAT WOULD FALSIFY IT / NOT CONFIRMED.** Assumed (ours, CC's likeness, never put to Sean as a page fact): a head that RESTS on its last ledger line is the note in the space just beyond it; a head with a ledger line through its middle is ON that line. Falsified by: a tile where he reads a resting head as on the line (his 10-04 "Tile 3 is on a ledger line" is exactly this boundary — DISAGREEMENT 3 below). Not confirmed.

**Number labels.** `[counted by me]` = my scripts in this folder on the saved records, his truth files and the page rasters. `[ledger, checked]` = another report's figure that I reproduced. `[ledger, not checked]` = taken as written. Every mechanism names STAGED or LEGACY and its function. All the mechanisms below are STAGED unless said.

**What I leaned on that is not his.** The full-size Litolff truth is CARRIED from the pocket edition and not approved by Sean. Six of today's "lost" heads are places where the page, today's reader and my dry run all disagree with that truth (sheet 4). They are counted apart everywhere below.

**Records used.** Today's-main re-adjudicated records `probe-CZ3/main` and `mainB` (they write the same notes as the scored files `l2653r2/final3/*.on.musicxml`: 1,847 / 2,535 / 2,190 / 2,718 notes equal [counted by me]). These are re-reads of the 12-22 gathers. See Part 3 §3.4: they lack one landed reader's rows, and that explains most of the growth since 12-24.

---

## THE CAUSE AND THE PROCESS LESSON (first, as rule 3 asks)

**Cause.** The far heads still placed wrong are not placed wrong by a missing finder. They are placed wrong because the deciding step — "is there a line through this head's middle, or only one at its edge?" — is answered on a margin of one or two pixels, from ink that is NOT the head's: a speck or a tie's tip beside the head, joined to the head across white, or a detector box that swelled to take that ink in. Two prints of the same note a bar apart come out differently, and whitening eleven pixels of page beside one head flips the pipeline's own answer from wrong to right (§T below, an experiment, not a look).

**Process lesson.** Eleven rounds since 12-17 sharpened finders for the ledger line AT the head (list 3a of Part 1: fourteen reports stop at one sentence). None compared a right head with its wrong twin. The twin comparison took one afternoon and named a cause no report names: the row-joining rule in the rung finder and the box's height. A clean mark read right elsewhere is the control; look at the pair before building the next finder.

---

## §T. THE TWIN TEST (before any design)

Sean, 12-25, on the crop: "Some of those tiles with ties should be very easy to read. They seem very clear and simple". He is right: they are.

I listed every lost head one line or space off, beyond or at the edge of the staff, that has a RIGHT head of the same pitch and kind in the same or the next bar on the same staff: **25 pairs** [counted by me] (`twin_pairs.json`). For 24 I re-ran the pipeline's own far-head reader (STAGED GATHER, `annotate/far_head_reader.FarHeadPage.read` → `ledger_grid.derive_note_first_step`) outside the pipeline on the saved page and printed both twins side by side (`twin_rows.json` for the first 8, the task log for the last 16). The re-run reproduces the record's own reason text on most heads but not all (it differs on Trumpets 18, Trumpets 44, Violin 157, Viola 228, Viola 231, Trumpet 288 — my context lacks some evidence rows); where it differs I say so and use pixels instead.

### The four pairs Sean named, and A-4

| pair | right twin | wrong twin | what differs, in one sentence |
|---|---|---|---|
| A-1 Oboe 86 / 87 (his Bb5 Bb5, ours Bb5 C6) | box 1.24–2.54 spaces out, ink 1.19–2.53; the ledger line found at 1.05, at the ink's staff-side edge → the space beyond ledger 1 | box 1.06–2.59, ink 1.12–2.52; a "line" found at 1.92 spaces out, 0.57 of the way through the ink → ON ledger 2 | **A speck of ink about 3 by 4 pixels sits 6 pixels left of the wrong twin's head at mid-height; the heads themselves are the same.** |
| A-5 Violin 156 / 157 (his D6 D6, ours D6 Eb6) | box height 1.33 spaces; the next arc ends above the head | box height 1.59 (its staff-side edge 0.25 lower, it took in the ledger line); record: "on ledger 3 (ink:rung_through_the_middle)" | **The tip of the next arc comes down to within about 4 pixels of the wrong twin's right side, level with its upper middle; the row through the head is longer than the box by 0.05 of a space (1.5 pixels) on four rows.** [pixels read by me; my re-run did not reproduce the record's reason, so no experiment] |
| A-6 Trumpet 251 / 252 (his G5 G5, ours G5 A5) | box height 44 px; middle 0.67 of a space above the top line → G5 | box height 54 px: it took in the tips of two arcs above the head; middle 0.78 above the line → A5 (the flip is at 0.75) | **The box is 10 pixels taller on the wrong twin; the head rests on the staff's own top line, the ledger count does not own that ("line_not_beyond_the_staff_edge"), and the place was written from the box's middle.** |
| B-10 Oboe 288 / 289 (his G5 G5, ours G5 Ab5) | box height 1.12 spaces | box height 1.47 spaces ("no_rungs"; ink "too_tall") | **Same as the trumpet: a taller box on a head resting on the staff's top line, written from the box's middle.** |
| A-4 Clarinet 158 / 159 (inside the staff) | — | route "S-ink read, box disagrees (blue)" | Not traced: it is inside the staff, the 2.593 reader's ground, not a ledger read. |

### The experiment on A-1

`speck.py`: I whitened 11 ink pixels in a 7-row by 11-column patch left of the Oboe bar 87 head on the saved raster and re-ran the same reader on the same box.

- BEFORE: place −4, "on ledger 2 (ink:rung_through_the_middle; 1 between it and the staff, 1.92 sp out)" — C6, wrong.
- AFTER: place −3, "in the space beyond ledger 1 (ink:rung_at_the_staff_side_edge; 0 between it and the staff, 1.01 sp out)" — Bb5, his.

[counted by me; file `speck.out`]. The speck is visible on sheet 1 tile 1 as a dot left of the second head.

### Why a speck can do that — the code

`ledger_grid._band_centers` (STAGED, shared reader): "A row's span is its ink runs merged across white gaps up to RUNG_BRIDGE_GAP_SPACES" (0.90 of a space, about 27 pixels here). A row counts as a rung when its merged span is at least `RUNG_MIN_LEN_SPACES` (1.30) and, by `_rung_row_clears_box`, longer than the head's BOX by `RUNG_BEYOND_BOX_MIN_SPACES` (0.05 of a space = 1.5 pixels). The row through a stem-up half note's middle already runs head + hole + ring + stem: 45 pixels on the right twin against a 46.7-pixel box (misses by about 3 pixels). On the wrong twin the speck is joined across 6 pixels of white and the row is 56 pixels against 47.3. `find_note_line_on_ink` then calls a rung within a quarter of the ink's height of its centre (`HEAD_INK_BAND_SHARE` 0.25) "through the middle". The bridge was built for a real need (a line through a hollow head is broken by the head's white), and it is what lets ink beside the head stand in for a line through it.

### The same decision counted both ways on all his Litolff far heads

My own approximation of that row test (box middle ± a quarter of the box height; `margin.py`; NOT the reader's own run, which takes about 9 seconds a head here) [counted by me]:

| his place | lost | right | right heads within 0.15 of a space (4–5 pixels) of flipping |
|---|---|---|---|
| resting on a line (in a space) | 30 | 668 | 282, of them 263 on the safe side |
| on a line | 26 | 540 | 7 |

So about four in ten of the right resting heads are right by the margin that failed on Oboe 87. By the record's own route: "ON, rung through the middle" 8 lost | 76 right on Litolff [counted by me]. My approximation also finds such a thin band on 64 right resting heads that were written right, so it over-counts; the experiment on A-1 is the proof, the table is its reach.

**What this says about the fix.** A reader that flips on two prints of the same note is deciding on a margin too thin. The fix is in how it decides: what counts as a ledger line (a level stroke of a line's thickness with free ends on BOTH sides of the head, not any row that becomes long once white is bridged), and where a place is read from (never the box's middle or edge). The twins are the control for every design below.

**Two of his four twins are probably right on real main.** A-6 (Trumpet 252) and B-10 (Oboe 289) rest on the staff's own top line. The landed reader for exactly that case (2.635 A, `OMR_OFF_STAFF_BY_THE_NOTES_OWN_INK`, ON) is silent in the re-read records that were scored, because those records carry no `Q.OFF_STAFF_BY_OWN_INK` rows (§3.4). On 12-24, with those rows injected, both were right [ledger, checked against Probe CC's table]. NOT verified by a fresh gather.

---

## PART 1 — HISTORY, CHECKED AGAINST THE TREE

The full table (every lane, round and probe on far heads, ledger lines, hollow heads on ledger lines and chords of touching heads; what was tried in a musician's words; lost | right; verdict and why; what is on the tree today, ON or OFF) was built by a helper against the tree and is appended verbatim as APPENDIX A (sections 1 and 2). What follows is what it adds up to.

**The one stopping point** (fourteen reports; quotes in Appendix A §3a): telling, on the ink at the head, which ink is this head's own and whether the last ledger line runs THROUGH the head or only touches its edge, where the head is fused with a chord neighbour, a stem, a second head or the ledger line itself. A second stopping point named once: 2.631 round 8, "ON 27 OF 41 THE PLACE IS A BOX ANSWER".

**What this study adds to that list.** No report names the white-bridging in `_band_centers` or the box's own height as a cause, and none compared twins. Erasing ledger lines page-wide before reading heads — Sean's idea — was never tried; the nearest are "taking other marks' ink away first" (2.584 r2, AY r2, the 10-06 slur rule, Probe CN).

**Ideas tried more than once** (ten; Appendix A §3b): the rung or stub at the head (about twenty rounds since 09-29); "on the line or in the space" from a measured fraction (failed out of sample 10-04; refused by Sean 12-23, "measurements don't work"); the staff's spacing carried past the staff (refused by Sean five times); how many heads are in a lump; the page's own picture beyond the staff; other marks' ink out first; the stroke map as the ledger source; the head's size from the page (landed, 2.616); the owner first; the tie as a witness (landed across a barline only, 2.651).

**Ideas named and never tried** (Appendix A §3c): CC round 2's resting-ledger finder; 2.635 C on the untrimmed outline; a measure of a hollow head's extent that a rung does not break; "write the ink-centre place first"; the stack rule (2.312, "not built"); the joint fit scored on his pitches; 2.593's measure tested outside the staff (Sean asked, no round found); a third publisher WITH truth.

**Switches** (Appendix A §2) [ledger, not checked by me beyond the helper's static scan and live call]: subject lanes 14 ON, 1 OFF (`OMR_INFER_LEDGER_OWNER_HEADS`), 1 never on main (`OMR_NEIGHBOUR_HEAD_NOT_A_VOICE`); older ground 13 ON, 7 OFF. Never built in the pipeline: the 2.609 reader, the 2.631 finder (only the 2.635 A port, `tools/omr/annotate/first_ledger_ink.py`), 2.635 C, CC r2's finder.

**Not checked in Part 1:** Probes AB, AL, AZ, BP in full; `docs/ink-rules.md`; `docs/flags-2026-09.md`; the September–November ledger benchmarks' own FINDINGS; 2.557's flag name.

---

## PART 2 — HOW A FAR HEAD IS PLACED TODAY, STAGE BY STAGE

"Far" = more than the first space beyond the staff (`ledger_grid.far_head_needs_ledger_read`). Every value says INK or BOX.

**GATHER**

| value | read from | function |
|---|---|---|
| the head's first place | BOX (centre against the local staff lines) | `gather._notehead_positions` → `Q.NOTEHEAD_STAFF_POSITION` |
| the head's place by ink | INK, but it REFUSES every head outside the staff | `head_place_ink.head_place` → `Q.NOTEHEAD_STAFF_POSITION_INK` (2.593) |
| which heads get a ledger read | BOX (only heads whose box place is far) | `gather.gather_far_head_ledger_positions` |
| the staff's lines at the head | INK, local | `far_head_reader.frame_lines_for_head` |
| the head's box used | BOX fitted to a template ("standard"), else the detector's, else a two-way split | `FarHeadPage._standard_box`, `_chord_split` / `ledger_grid.split_chord_blob` |
| other heads kept out | BOX (their boxes are blanked) | `ledger_grid.exclusion_boxes_for` |
| the ledger lines | INK rows at the head's own column, joined across white up to 0.9 of a space, one rung per place walking out from the staff; a rung must be longer than the head's BOX | `ledger_grid.measure_ledger_rungs`, `_band_centers`, `_walk_ladder`, `_rung_row_clears_box` |
| the head's own ink extent | INK grown from the BOX; "too tall" or "not one head" → the box stands | `ledger_grid.head_ink_box` → `head_extent.ink_extent` → `head_ink.trim_head`, `head_extent.strip_line_rows` |
| the head's own line | INK where the extent is one head (`find_note_line_on_ink`: through the middle / at the staff-side edge), else BOX (`find_note_line`: `through_the_box_middle`, `staff_side_edge` within 0.20 of a space of the box edge) | `ledger_grid.derive_note_first_step` |
| how many lines between it and the staff | INK rungs, gaps must fit 0.7–1.5 of the system's own pitch, else "count_does_not_fit" | `ledger_grid.count_ledgers_between` |
| first ledger or first space | INK | `first_ledger_ink.read_first_ledger` → `Q.OFF_STAFF_BY_OWN_INK` (2.635 A) |

**ADJUDICATE** `adjudicators/position.adjudicate_notehead_position` → `Q.NOTEHEAD_POSITION`: first the note's own ink at the first ledger or first space (2.635 A), else the ledger row, else abstain.

**EVALUATE** `consequences.restate_pitch`: the ink row over the box row; replaced by a DECIDED far place; else a far head whose count abstained is written BLUE at the BOX-centre place with the ink-centre place as its other candidate; else plain.

**INFER** chooses nothing for a far head's place. **EXPORT** writes it.

**Claim order.** Ledger lines are NOT read once page-wide as their own marks. `claim_order.py`'s claimant is "notehead and ledger line (the detector's box)", per cell. `page_ledger.py` is the ink-accounting ledger, a name collision. A ledger line has no written element: it only places a far head.

**"Are ledger lines erased?" — confirm or correct.** Confirmed for the page: nothing erases ledger lines on the page canvas, and the detector sees the page with staff and ledger lines in (`gather.py:11777`, "a ledger line being erased by neither"; `page_tremolo.py:95`). Corrected in one respect: two head readers take ledger ink out LOCALLY, inside one head's own crop — `head_ink.trim_head` removes "bare line pixels" on rows a horizontal opening longer than any head keeps, and `head_extent.strip_line_rows` strips rows at the extent's top and bottom whose ink passes both sides of the head. Neither builds a grid, neither is shared, and both start from the box. I did not read the staff eraser's own function.

---

## PART 3 — EVERY LOSS FOLLOWED, GROUPED BY LIKENESS, COUNTED BOTH WAYS

### 3.1 The table today [counted by me]

Litolff: 3,635 pitches right, 66 lost (56 one line or space off, 10 two or more). Brahms: 1,334 right, 6 lost (1 one off, 5 two or more). By the route that wrote the place, lost | right, Litolff:

| route | lost | right | read from |
|---|---|---|---|
| inside-the-staff ink read | 14 | 2,220 | ink |
| ledger count refused → box middle, blue | 14 | 14 | box |
| ON a ledger, "rung through the middle" | 8 | 76 | ink beside the head |
| beyond a ledger, box edge | 7 | 65 | box |
| beyond a ledger, ink rung at the edge | 7 | 224 | ink |
| ON a ledger, line through the ink's middle | 3 | 379 | ink |
| half note along its stem (2.614) | 3 | 480 | ink |
| ink refused → box centre (two routes) | 5 | 50 | box |
| five smaller routes | 5 | 127 | mixed |

Source of the written place: lost 38 ink / 28 box; right 3,411 ink / 210 box / 14 other. A box answer is 13% wrong (28 of 238); an ink answer 1.1%.

### 3.2 The groups, by what the heads share on the page

Membership is by the record's own route and reason for every head, and by a look at the page only for the heads on the sheets; I say which.

**Group 1 — ink beside the head taken for a line through it (single heads).** Lost 8 | right 76 by route; by my margin measure 263 right resting heads sit within 5 pixels of it. Trumpets 18, Bassoons 79, Oboe 87, Flute 167, Violin 157, Flute 213, Flute 219, Flute 245. Cause proved by experiment on Oboe 87, read from pixels on Violin 157; the other six share the route and reason text only [not looked at pixel by pixel]. Sheets 1 and 2.

**Group 2 — a head on the staff's own outer line or first ledger, written from the box.** Lost 9 | on 12-24 with the landed reader's rows 207 right. Trumpets 44, Oboe 156, Trumpet 278, Oboe 289, Oboe 294, Viola 228, Viola 231, Trumpet 252, Cello 249. This group is a measuring artefact (§3.4). Where the box is taller it is because it took in a tie's tip (Trumpet 252, Oboe 289; sheet 1 tiles 3 and 4).

**Group 3 — chords of touching hollow heads: the box is not on one head.** By my ink read of each column, the box's middle is more than a third of a space from any head's centre on: hollow 7 lost | 58 right of 27 | 308; black 2 lost | 4 right of 27 | 886. More than half a space: hollow 2 | 11; black 0 | 0. So this is a hollow-head fault, as Sean said: about one hollow far box in five is off its head, one black box in two hundred. Flutes 45, 50, 54, Flute 288, Bassoon 298 (two heads), Oboe 102, Bassoon 209, Violin 224; and by the ties study's count about 13 [ledger, not checked]. Sheet 3.

**Group 4 — a ledger line between the head and the staff not seen, or one too many: the count refuses or is off.** Lost about 21 | right 79 (refused → box middle 14 | 14, less group 2's four; box-edge route 7 | 65). Trumpets 48, Flutes 55, Horn 104, Flute 168, Flute 228, Flute 229, Flute 250, Viola 295, Flutes 46, Flute 101, Horn 169, Flute 111, Viola 168, Flutes 18, Flutes 52, Violin I 43 (two heads). The lower ledger lines here are often SHORTER than the head above is wide (Violin 167 on the page: ledger 1 ends 2–3 pixels short of the head's right side), and thicker than a staff line (8 rows against 5–6).

**Group 5 — the truth is in question (6).** Oboes bar 32 (three heads; his G5, the heads sit on the top line: F5), Bassoon 89 and 90 (his D4; a ledger line with ends on both sides runs through the head's middle), Violin 95 (his Bb5; same). Today's reader and my dry run both read the printed place. Sheet 4. Bassoon 88, known wrong, is the same.

**Group 6 — not a ledger loss.** Inside the staff (the 14 on the inside-the-staff route, the three half-note-along-stem heads, Clarinet 159) and the two-or-more-places losses (Clarinets 18, Bassoon 111, Violin 109 twice, Oboe 111; Brahms Horn 8, Cello 16 "not_a_note:numeral_shaped", Clarinet 66, Clarinet 73). Another cause each; back to the loss ledger.

### 3.3 What hangs on each group

I did not re-trace the hanging rows. From the ties study round 3 [ledger, checked by reading it]: the ten tied heads hang on groups 1–3, and the tie rule's last three ties wait on the head's place. The 12-25 recount's "40 + 17" hanging rows are [ledger, not checked].

### 3.4 The +15 since 12-24: found, and it is the measurement

The records scored today (probe-CZ3, l2653r2, l2656r2 arms) are re-adjudications of the 12-22 gathers. They hold ZERO `off_staff_by_own_ink` rows [counted by me in my dump], so the landed 2.635 A reader is silent in them. Nine heads lost today were RIGHT on 12-24 in Probe CC's arm, which injected those rows: Trumpets 44, Oboe 156, Trumpet 278, Oboe 289, Oboe 294, Viola 228, Viola 231, Trumpet 252, Cello 249. Nothing lost on 12-24 is right today; no head is newly written. Of CC's 220 heads on that route, 207 are right today by other routes and 9 are lost. So the growth is not "heads once lost, now written one place off": it is a reader missing from the measuring records. The true first-loss count on a fresh gather is about 51–52, not 61. NOT verified by a fresh gather; I account for 9 of the 15, not all.

---

## PART 4 — DESIGNS

### Design (S) — Sean's

His words, 12-25: "Can we count ledger lines and spaces, create a digit grid that tells us what is where but erase the actual ledger lines so we can better see the hollow heads?" Read with his 10-01 ruling ("It can only be an ink read for the lines … generally it should have a line that extends on either side of the notehead") and the page fact "Ledger lines are their own read, by ink, beside the head".

**The rule in a musician's words.** In each note column, a ledger line is a short level stroke about as thick as a line, with free ends. The lines are counted outward from the staff's outer line, each at its own measured height: line 1, the space beyond it, line 2. A head with a line through its middle is ON that line. A head whose staff-side edge touches a line rests on it and is the note in the space beyond. NEVER: a line supplied from the staff's spacing; a line counted from ink that does not show past the head on both sides or stand bare under it; a place from the box; a place where both readings fit or neither does — there the grid is silent.

**Page fact that owns each value.** The lines: "Ledger lines are their own read, by ink, beside the head" (page-facts about line 506; his 10-01). The place: "The ledger lines name the owner and place a far head". Resting = the space beyond: OURS, not confirmed (question 1).

**What I built outside the pipeline** (`sdesign.py`, `run_s.py`): the lines found two ways — ends showing past the column's heads on both sides, or a bare stroke under or over them with both ends free; never longer than a slur could be; at least 0.6 of a staff line thick (a tie's tip is thinner). The grid chained outward, each gap 0.62–1.5 of a space. Heads read as stretches of rows whose ink spans the column, split by the page's own head height. Place from the head's two edges against each line; "resting" needs ink joining head and line. Boxes say only which columns to look in.

**Dry run, every lost and every right far or edge head** [counted by me; `s_run_final.json`]:

| pages | right heads | same place | changed | silent |
|---|---|---|---|---|
| Litolff (7 pages) | 1,208 | 805 | 0 | 403 |
| Brahms (2 pages) | 423 | 335 | 0 | 88 |

| pages | lost heads | read at his place | read at our place | silent |
|---|---|---|---|---|
| Litolff | 57 | 17 | 3 | 37 |
| Brahms | 5 | 1 | 0 | 4 |

Reads 18, changes 0 right, invents 0 (it places only heads already boxed). The three "at our place" are group 5's truth questions (Bassoon 89, 90, Violin 95). **This is not a proof of reach.** I tuned the rule on these same pages over seven passes; earlier passes changed 5 to 18 right heads, each traced to one cause (a neighbouring note's ledger line under the head; a hollow ring's top read as a bare line; a tie's tip; heads of a second on both sides of the stem; a stack reaching into the staff). The 0 is fitted. A blind page is owed.

Lost heads it reads at his place: Flutes 46, Trumpets 44, Oboe 87, Horn 104, Flutes 52, Flutes 55, Oboe 156, Horn 169, Trumpet 278, Oboe 294, Trumpet 288, Viola 295, Flute 213, Viola 228, Viola 231, Trumpet 252, Cello 249; Brahms Bassoon 62.

**How often the grid is silent:** 403 of 1,208 right Litolff heads (33%), 88 of 423 Brahms (21%). Why, Litolff: no line at the head's middle or edge 240 (mostly a lower ledger line too short or too merged to pass my test); the ink reaches into the staff 73; the box is not on one head 62; the ink does not fit two heads 14; no head ink under the box 14.

**The twins (the control).** Of 25 pairs: both read at the same place 9; one silent 8; both silent 8; read at different places 0. A-1 Oboe 86/87 and A-6 Trumpet 251/252: both twins at his place. A-5 Violin 156/157: silent on both (it does not see the ledger line the heads rest on). B-10 Oboe 288/289: one silent.

**The ten tied heads** (the ties study's sixteen tiles): both heads at his place on A-1 and A-6; one head at his place on B-1, A-2, B-6, B-7; B-3 Bassoon 88 read at the printed place against the truth; silent or not far heads on the rest.

**Novello pp 4–5** (no truth of his in my trace: agreement with today's reading only): 101 far-head boxes. Where today's count decided (70): same place 52, another place 2, silent 16. Where it refused (31): reads 1. The two disagreements (today ON ledger 3, mine resting on ledger 2) are not looked at.

**ERASING — what I saw.** I tried the erase first and it does what he feared. On a head RESTING on a ledger line, taking the line's thin ink out opens the ring at the bottom where ring and line are one stroke (Oboe 86, `dbg1.png`). On a head ON a ledger line the line inside the head is not thin at all: on Litolff the hole of a hollow head on a line is two small white slivers either side of a thick band (Oboe 84). So the dry run above erases nothing inside a head: it uses the lines' ends and bare stretches to build the grid, and reads the head's outline whole. What the staff eraser would need: to cut only where the line stands BARE, which is what my reader marks. Probe CJ r3 and CV's findings on the staff-line cut I did not re-run [ledger, not checked].

**HIS NEVER — "a line running through the middle and white on the outside … could never look like a head".** As a rule: a hollow head must show a closed ring with white inside; a level line with white above and below and no ring is a ledger line. Counted two ways [counted by me]:
- "The box's middle is not on any head read from the ink" (more than half a space off): refuses 2 lost and 11 right hollow boxes, 0 black. As a refusal of the BOX this is safe: the heads in those columns are still read from ink.
- "No white shut inside the head's ink": by my measure 7 of 27 lost and 96 of 308 right hollow far heads show none. So as a hard requirement it would refuse about a third of right hollow heads. Must be 0; it is not. My measure is crude (checked by eye on four heads only).

**"I don't understand" — what makes a box between two heads.** Flutes bars 48–55 are chords of two hollow heads in SPACES a third apart, so a ledger line runs between them and touches both. A box drawn there holds: white (the upper head's hole), a thick level band (upper ring's bottom + ledger line + lower ring's top), white (the lower head's hole). On these plates a real hollow head ON a ledger line looks the same — a thick band with a white sliver above and below (Oboe 84). The detector, on the un-erased page, cannot tell them apart. Per tile, the box's middle from the nearest head centre read from ink: Flutes 48 (F6) 0.41 of a space; Flutes 50 0.59 and 0.93; Flutes 53 (Eb6) 0.41; Flutes 54 0.38 and 0.52. The green ink extent: `head_extent.ink_extent` grows from that box through `head_ink.trim_head` and `strip_line_rows` cuts it at rows whose ink passes both sides — here the ledger lines through the two real heads — so it settles on the band between them, or grows past a head's height and says "too_tall" and the box stands (Flutes 53: ink 1.40–3.21 spaces, "too_tall"; Flutes 52: box only 0.86 of a space tall). Mechanism from the code and those numbers; not traced tile by tile. Picture: `sheets/working_picture_box_between_heads.png` (red = detector box, blue = ledger lines my reader found, magenta = head stretches).

**What (S) replaces if it passes a blind page:** the rung finder and count in `gather_far_head_ledger_positions` (`measure_ledger_rungs`, `_band_centers`, `find_note_line`, `find_note_line_on_ink`, `count_ledgers_between`) and `Q.FAR_HEAD_LEDGER_POSITION`'s box routes (`through_the_box_middle`, `staff_side_edge`, `far_side`); the box-middle blue fallback in `restate_pitch` where it reads; and `first_ledger_ink` (2.635 A), whose case it covers (8 of group 2's 9). No old reader beside the new one. **Claim order:** ledger lines become page-wide marks claimed BEFORE heads; the head reader may mark that ink, never take it; binding a line to its heads is the later page-wide step.

**The note-length fence.** Erasing would NOT by itself clear a ledger line through a hollow head's hole reading as fill: inside the head that line is not bare. What the grid gives the length reader is the fact "a line passes through this head at this height", so that band can be discounted. The note-length study's file exists; its row 9 (p2 Flutes bar 56, A5, "black head on ledger lines with a white speck; hollow by 0.001") is the opposite case. No count of its handed-over group was found in the file.

### Design (b) — the column together (chords of touching heads)

Not from one box per head. In a column, the ink between the outermost head rows is one stretch; heads touching in a column stand a third apart, so they are all on lines or all in spaces (his 12-23, hedged: "I think so. I can't imagine. 4th touching"; the consequence is OURS). One head whose line is seen places the others by counting HEADS. NEVER: a head count from a size not this page's; a stack that reaches into the staff; heads on both sides of a stem counted as one column; a stack whose heads disagree. In the dry run this is the stack step; it is the weakest part: the head height I read per page is contaminated (hollow 1.14–1.39 of a space across Litolff pages), 14 right stacks were refused as "does not fit", and an earlier pass changed 3 right heads through it. Reads X: not separable from (S)'s 18 (Flutes 46, 52, 55, Viola 295 and Bassoon 62 came through a stack). Needs 2.616's sizes and its own proof.

### Design (c) — the 2.631 finder as the one reader of a far head's place

Not run by me. What it takes: its head count from solid cores does not exist for hollow heads; its place is still a box answer on 27 of 41 (its own round 8); only its first-ledger part is ported. Of the four right Litolff heads it disagrees with: Bassoon 281 — my reader is silent (the ink reaches into the staff); Flute 230 — silent (box 0.34 of a space off its head; an earlier pass of mine also read it one place off); Flute 250 — no head ink under any of its five boxes; Bassoon 106 — not a far head in my table. So all four are stacks or boxes off their heads: group 3, not evidence against the finder, and not evidence for it. Proof of reach lacking: one situation both ways by its own rule on both publishers, and the twins.

### Design (d) — decide differently, without a new finder (the smallest change)

From §T: (1) a rung "through the middle" must have ends on BOTH sides that are each a real stub — level, a line's thickness, touching the head's ink — not ink reached across white; (2) the box's height or middle never decides: where the count refuses, write the ink-centre place blue, not the box-centre place. Dry run: only the A-1 experiment (1 read, the reader's own code, 0 others tested). Count both ways owed on the 76 right heads of that route; the reader takes about 9 seconds a head outside the pipeline, about 12 minutes for the route. This is a bug-sized change to the STAGED rung reader and would be retired with it if (S) lands.

### Design (e) — what else on the page knows the place (blue only)

The tie: his ruling, "a sure note should change the unsure note if it is tied but that can only be known to be a tie if it is on the same line or space or if there is already a slur above it". The twins show its reach: in 9 pairs my reader reads both twins alike, and in 8 more it reads one — there a tie or a repeated bar could carry the sure head's place to the unsure one, GUESSED. The same chord in a doubling instrument: not run. NEVER decides plain.

### Design (f) — what other readers do

Appendix B (a Sonnet helper's web reading; it read through a summariser, so quotes are second-hand). Audiveris finds ledger lines page-wide BEFORE heads, as short level sticks no thicker than about three staff lines, each needing the previous ledger under it; looks for heads only on a ledger and in the one space beyond the last; treats ledger pixels as neutral when matching heads; and deletes a ledger with no head on it or beyond. MUSCIMA++'s pitch rule counts ledger-line objects tied to a head: on the nth line, or one more in the space beyond. That is design (S), and independent support for his idea. Not opened: Rossant & Bloch, Rebelo, DeepScoresV2, commercial readers, Behind Bars.

### Which pass, how they fit, the order

1. **Fresh gather of the truth pages first** (Sean's overnight; not a lane). It tells whether group 2's nine are really right on main, and so whether the count is about 52.
2. **Design (d)** as a bug fix to the rung reader, with the twins as its control. Smallest, proved on one head, owed on 76.
3. **Design (S)** as the page-wide pass: ledger lines read once, claimed before heads; then heads placed on the grid at ADJUDICATE. A blind page before any lane; a third publisher with truth.
4. **Design (b)** inside (S), after 2.616's sizes are trusted per page.
5. **Design (e)**, blue only, last.

**What NOT to do.** Another round on a finder for the line at the head (fourteen reports). A fraction-of-the-head measurement as the decider (failed 10-04; refused 12-23). The staff's spacing carried past the staff (refused five times). A hard "closed ring with white inside" test (refuses a third of right hollow heads). Erasing ledger ink inside a head. Scoring on records re-read without a landed reader's rows.

**Which heads cannot be read, and what is honest there.** Where a lower ledger line is merged with a neighbour's or hidden under a black head with no end showing; chords where heads on both sides of a stem share ink; a box with no head ink under it. Honest: blue, with both places — the one the lines seen give and the one a hidden line would give — and the tie or the twin allowed to choose, still blue.

---

## QUESTIONS ONLY SEAN CAN ANSWER

Checked against his past words (Appendix A §4, §5).

1. **A head sitting on top of its last ledger line.** (Sheet 1, tiles 1 and 2.) Is it always the note in the space beyond that line? Choices: always / usually, but it can be on the line / show me the case. His 10-04 "Tile 3 is on a ledger line" and 10-06 "all 24 are rule correct" pull two ways.
2. **Sheet 4.** The truth file has G5 for the three oboe notes in bar 32, D4 for the bassoon in bars 89 and 90, Bb5 for the violin in bar 95. The page seems to show them on the line. Choices per tile: the truth file is right / the page reading is right.
3. **Lower ledger lines shorter than the head above.** (Sheet 2.) When a ledger line between the head and the staff does not reach past the head on one side, is it still a ledger line? Choices: yes, always / only if it crosses the stem / no. His 10-01 words cover the line AT the head ("extends on either side").
4. **Two heads touching with a ledger line between them.** (Sheet 3.) Are they always a third apart, both in spaces? Choices: always / not always. He said "I think so" on 12-23.

---

## WHAT I DID NOT VERIFY

- No fresh gather: the "+15" explanation covers 9 heads and rests on Probe CC's 12-24 table.
- The pixel cause in group 1 is proved on one head and read on one more; six share only the route.
- Design (S)'s "changes 0 right" is tuned on the pages it is scored on. No blind page, no third publisher with truth.
- Novello: no truth; two disagreements not looked at.
- The margin table is my approximation of the reader's row test, not the reader.
- The staff eraser's own code; Probe CJ r3 and CV on the staff-line cut; the hanging-row counts; Part 1's table (the helper's, spot-read by me).
- Design (b) alone, design (c), design (e): not run.
- The sheets are drawn from the binarised page raster, not the grey scan.
- Disagreements between page facts and DECISIONS: nine, listed in Appendix A §5, none resolved by me.


---

# APPENDIX A — the history sweep against the tree (a helper's work, appended verbatim)

# Ledger lines / far heads: history sweep (raw), for ROADMAP 2.662

Read-only sweep, 2026-12-25, tree = worktree `agent-a86cab932bd9a174f` at HEAD `03fcef2c5`.
Every mechanism below is on the STAGED path unless a row says otherwise (no LEGACY mechanism is a subject here).

Citation keys: `R:n` = `ROADMAP.md` line n. `F:n` = `benchmarks/loss-ledger-2601-2026-12/FINDINGS.md` line n
(the section's heading line unless a range is given). `D:n` = `docs/DECISIONS.md` line n. `PF:n` = `docs/page-facts.md` line n.
Numbers are as the documents give them; "L | B" = Litolff | Brahms. Quotes in "..." are the document's own words.

How the tree state was checked (no test, no gather run):
- default when unset: static scan `tools/omr/tests/test_flag_default_direction.default_on_flags()` through
  `/private/tmp/claude-501/s/939606582134/scratchpad/ledger-study/switch_defaults.sh` (deny-list `not in ("0","false","no","off")` = ON; allow-list = OFF);
- the subject lanes' predicates were also called live with every `OMR_*` unset, and each lane commit tested with
  `git merge-base --is-ancestor <sha> HEAD`: `/private/tmp/claude-501/s/939606582134/scratchpad/ledger-study/live_and_merged.sh`.

Not read (marked again where it matters): Probe AB (F:518), Probe AL (F:803), Probe AZ (F:1059), Probe BP (F:1848) beyond what
other sections quote of them; the two ties-study files in full (only F:6501-6594 skimmed); `docs/ink-rules.md`,
`docs/flags-2026-09.md`; other `benchmarks/*/FINDINGS.md` (the Sept-Nov ledger benchmarks are taken from their ROADMAP rows only).

---

## 1. THE TABLE

### 1a. The subject lanes

| item | (a) what it tried: rule, function, switch | (b) what it measured | (c) where it stopped (quoted) | (d) on the tree today |
|---|---|---|---|---|
| **2.562** R:1793 | ADJUDICATE `adjudicate_voices`: a head another staff owns is not counted in this bar's voices. `OMR_NEIGHBOUR_HEAD_NOT_A_VOICE` | pocket Litolff: 28 of the census's 44 bars; 23 add up without them; 20 of the 23 already handled by 2.439's EXPORT repair; 3 mixed streams remain; pp 2-3 five voice verdicts change, all agree; written pp 1-3 byte-identical | "HELD, built OFF; reopened only if the ledger's extra notes on the full-size pages turn out to be another staff's heads." | NEVER ON MAIN: lane commit `d7a825e1c` not an ancestor of HEAD; the switch name has no hit in `tools/` |
| **2.593** r1-r16 R:1824 | GATHER `gather.py:gather_notehead_positions` (gather.py:2252), `_head_places_from_ink` (gather.py:2635), `head_place_ink.py`: a head in a space stays between its two lines, a head on a line shows on both sides of it; never from a box's centre, edge or size. Inside the staff only | r1 offline: 0 of 853 right go wrong, 68 cannot tell, 6 fixed. r2: 41 right made unread. r3: right->gone 21. r4: unread 46->0, right->wrong 3 + 7 blue. r8 (hollow head's own hole decides): 155->166 plain right, 0 wrong. r9: 19 readers take a head's place, rounds 1-8 measured three. r11: wide read not clean, 17 right->wrong (11 from the ink-centre fallback). r14: wrong->right 30, right->wrong 3 blue. r16 landing read: pitch wrong->right 37 (Litolff), right->wrong ONE (p4 Horn 94, blue), ties +17, slurs +13, judged 0 | r1: "Far heads not reached." Probe AA on it (F:540): "2.593 reads a head's place from its ink only inside the staff; a head placed by the ledger count or by the box-centre fallback was not reached". r10: ink place read only by pitch and tie/slur kind ("every other reader (dots, rests, accidentals, stems, far heads) reads what it reads on main") | LIVE. `6c45f4d95`, `6e87feb48` merged. `OMR_HEAD_PLACE_FROM_INK` ON (`head_place_ink.enabled`, head_place_ink.py:114); `OMR_ARC_KIND_FOLLOWS_GUESSED_HEAD` ON (:193); `OMR_OPEN_ARC_CHORD_MEMBERS` ON (not_dropped.py:224); `OMR_CLEF_CHANGE_BAR_FROM_ITS_INK` ON (export.py:1400, gather.py:17513). The far-head test Sean allowed on 12-16 (D:188, "on its own switch and built OFF") was never built: no such switch on the tree |
| **2.603** R:1834 | GATHER `page_own_hollow_heads.py` (`learn_page`, `local_lines`): an unboxed hollow head is read by likeness to the page's own half-note heads | Study Z: Litolff 40 lost / 860 right; dry run reads 28 of 40, 0 right changed, 0 invented. r4 Litolff pp 4,6,10: 23 notes unwritten->right, 23 ties/slurs gained, one right->wrong blue (Bassoon 168) | landed (Sean 12-20 "Land it"). Known fault named later (Probe AY r3, F:996): `local_lines` can slip a staff about 0.4 space | LIVE. `46b8171f3`, `9a03e7fad` merged. `OMR_HOLLOW_HEAD_LIKE_THE_PAGES_OWN` ON (`page_own_hollow_heads.enabled`, :140) |
| **2.604** R:1835 | `stem_end_ledger_ink.py`: a hollow far head at a stem's end is KEPT when its ledger lines are printed, counted from ink | Probe AB: 12 lost / 18 right; reads 11 of 12, 0 changed, 0 invented. Landing: unwritten->right 8 pitches 9 lengths, right->wrong 0, unwritten->wrong 4 all blue | "the ink count only ADDS -- it never refuses a head the boxes keep and never moves a head's step (Study AC: on this scan the step cannot be read at the head)" | LIVE. `883484397` merged. `OMR_STEM_END_HEAD_KEPT_BY_ITS_LEDGER_INK` ON (`stem_end_ledger_ink.enabled`, :79) |
| **2.609** R:1840 | rule only: a far head is placed by the ledger lines as its own ink meets them, not by the box edge | see Probes AT, AU, AY r6, BA, BA pass 2 below | Probe AT: "NOT A LANE AS WRITTEN -- the dry run reaches nothing". After BA pass 2: "Handed to lane 2.616 as its first reader." | NEVER BUILT as its own reader (row state OPEN). The ties study still lists it as an existing finder with "proof of reach still owed" (F:6589-6590) |
| **2.610** R:1841 | `head_place_second.py`: a BOXED hollow half note ON the staff is placed by likeness to the page's own; one head boxed twice is written once at EXPORT (`export_unison.written_member`). Never beyond the staff | r2, full-size pp 1,2,3,5,7,8,9: 35 pitches wrong->right, 18 extra gone, 0 right->wrong (2 "extra" rows right->wrong) | "LANDED 2026-12-22 (merge lane-2.610, 5874bf21e)" | LIVE. `5874bf21e` merged. `OMR_BOXED_HOLLOW_HEAD_LIKE_THE_PAGES_OWN` ON (`head_place_second.pages_own_enabled`, :296) |
| **2.614** R:1845 | `half_note_heads_along_stem.py` (`Q.HALF_NOTE_HEADS_ALONG_STEM`; ADJUDICATE `adjudicate_half_note_head_place`, adjudicators/position.py:147): how many half-note heads on a stem and where, read along the stem | Probe AY r7 proof: reads 41 of 42, changes 0 of 312, invents 0. Lane: wrong->right 67, unwritten->right 12, unwritten->wrong 4 ties blue | "NEVER beyond the staff -- a far head is placed by its ledger lines only" | LIVE. `4a2793e00`, `a7864e26d` merged. `OMR_HALF_NOTE_HEAD_READ_ALONG_ITS_STEM` ON (`enabled`, :67); helper `OMR_HALF_NOTE_PLACE_UNDECIDED_IS_BLUE` ON (:86) |
| **2.616** R:1847 | GATHER page-wide `page_sizes.py` (`Q.PAGE_SIZE`): the page files its own sizes by kind; first reader: beyond the staff a half note's ink is one head while it is no taller than the page's own half-note heads (too-tall bound and trim cap sized together) | full-size pp 2,3,7: 6 pitches wrong->right, 1 extra gone, 3 ties 1 slur, right->wrong 0 | landed 2026-12-22 (merge `6246ccf71`). It changes how tall a far hollow head may be; it does not change which line is the head's own | LIVE. `be31a5842`, `6246ccf71` merged. `OMR_PAGE_FILES_ITS_OWN_SIZES` ON (page_sizes.py:72); `OMR_HALF_NOTE_HEAD_AS_TALL_AS_THE_PAGE_PRINTS` ON (`hollow_bound_enabled`, :469) |
| **2.625** R:1856, F:2036, F:2467 | ADJUDICATE wiring `second_on_one_stem.py`, `rhythm._join_ink_seconds`, `ownership._ink_second_mates`: a second on one stem sounds together | Probe BP: reads 13 of 14, 0, 0. r2: 50 items to right, right->wrong 0, hidden 0 | "never beyond the staff (ledger lines place it)" | LIVE. `6e9e20a01`, `75d1269e3` merged. `OMR_SECOND_ON_ONE_STEM_SOUNDS_TOGETHER` ON (`enabled`, :46) |
| **2.631 r1** F:2316 | finder OUTSIDE the pipeline (`benchmarks/loss-ledger-2601-2026-12/l2631/`, lane branches only): place a far head by distances (how far its ink runs past the last line; is the ladder "a space apart") | gate on right heads, agree / disagree / cannot tell: L 1,024 / 12 / 177 of 1,213; B 407 / 1 / 20 of 428 | "STOPPED AT THE GATE: 12 + 1 DISAGREEMENTS IT COULD BRING TO 0 ONLY WITH TUNED NUMBERS". Sean's correction D:71 (below) | NOT MERGED (`6bc4afe87`) |
| **2.631 r2** F:2527 | count ledger strokes; through / touching / clear | L 960 / 32 / 221; B 399 / 3 / 26 | "NOTHING TELLS FROM THE INK HOW MANY HEADS TOUCH AT A LINE AND WHICH HEAD THE LINE GOES THROUGH" | NOT MERGED (`d611cf6fd`) |
| **2.631 r3** F:2667 | head count by holes and waists; stacked touching heads are a third apart (Sean D:69) | L 721 / 29 / 463; B 297 / 7 / 124; thirds rule placed 77, 71 right | "THE WALL IS THE FIRST STEP: HOW MANY HEADS ARE IN A LUMP OF INK" | NOT MERGED (`f9a8a49c8`) |
| **2.631 r4** F:2796 | head count from solid cores | L 762 / 7 / 444; B 350 / 1 / 77; 0 wrong on black | continued to r5 | NOT MERGED (`e15c92a50`) |
| **2.631 r5** F:2900 | through / touching from the ledger's stubs | L 906 / 0 / 303; B 368 / 0 / 60. Lost 52: 16 at his place / 8 at ours / 1 elsewhere / 27 silent | continued to r6 | NOT MERGED (`0cd8eff21`) |
| **2.631 r6** F:2987 | same, hollow heads added | L 965 / 0 / 244; B 394 / 0 / 34. Lost: 21 / 7 / 1 / 23; right changed 0, invented 0 | "the build and what a SILENT far head is written as are named to Sean first" | NOT MERGED (`256147776`) |
| **2.631 r7** F:3071 | "ownership before placement" (other-staff guess); "notes side by side at the same height..."; "count the ladder" | L 969 / 0 / 247; B 394 / 0 / 34. Truly lost L 41, B 1 (finder 22 + 1 at his place, 19 silent). Other-staff guess: 0 heads. "count the ladder" wrong on 67 | 23 | "the finder's ink rules have stopped gaining"; the three rules dropped | NOT MERGED (`f88620c7e`) |
| **2.631 r8** F:3110 | TRACE of the 41 + 1 lost through the stages, beside right twins on the same route. Groups, lost | right same route (Litolff; Brahms) | **A1** 7 | 346; 0 | 133: the box puts a ledger-1 note in the first space; GATHER gate `far_head_needs_ledger_read` (ledger_grid.py:512) never asks; six written PLAIN. **A2** 4 | 3. **B** 9 | 13; 0 | 2: the count refuses, the box middle is written blue. **C** 7 | 78; 0 | 11: `find_note_line_on_ink` (ledger_grid.py:3889) takes a line inside the head; "the last ledger counted 'in between' touches the head's edge on 6 of 7 lost and 1 of 76 right". **D** 7 | 146; 1 | 58: counted from the box where the head ink is not one head (`derive_note_first_step`). **E** 7 | 628: the in-staff ink path wrong, five of seven chord heads | "ON 27 OF 41 THE PLACE IS A BOX ANSWER." "seven rounds sharpened a ledger reader that never sees the heads the box shuts out." | NOT MERGED (`89d5b3278`). The finder lives on the tree only as 2.635 A's port `tools/omr/annotate/first_ledger_ink.py` |
| **Sean's answers, print-against-truth sheet** F:3038; D:64, D:65 | a check of who is right on the seven lost far heads the finder read "at ours" | of the seven: four the truth file, three the comparison; "the finder wrong on none" (D:64) | process lesson D:65: a pitch in the truth file in a bar whose answer was about another mark was never checked by him | n/a (truth file fix [not checked on tree]) |
| **The 23 lost far notes the finder is silent on, shown to Sean** F:3056; D:63 | four sheets from the page image: are they another staff's, far, or crowded? | 19 are one line or space off; eleven sit in a fused third lump two heads tall | "no ink rule is built for them before each is traced through the stages beside a neighbour we read right" (D:63); became r8 | n/a |
| **2.635 dry runs** R:1866, F:3205 | A: the note's own ink, not the box's middle, decides whether it is off the staff (ledger 1 or first space). C: the last ledger at the head's edge, not a line inside the head, is its own | A: reads 8 of 11, 0 right changed (345 + 260 L, 133 + 103 B), silent on 3 lost; the pipeline's own far-head reader asked the same would move 20 right heads (`ink:rung_through_the_middle`). C: reads 3 of 7, moves two right heads (p1 Violin I 43, p8 Flute 250) | "PART C STOPS -- IT MOVES A RIGHT HEAD IT CANNOT TELL FROM ITS LOST ONES"; "'through the bottom of the head' against 'touching it' needs the UNTRIMMED outline" (F:3233-3235) | dry-run / C branch `7c4fc35a5` NOT MERGED; C never built |
| **2.635 (A) built** F:3241 | GATHER `first_ledger_or_first_space` (ledger_grid.py:542), `first_ledger_ink.py`, files `Q.OFF_STAFF_BY_OWN_INK` | 852 of 852 as the finder's rows; 13 pitches wrong->right, right->wrong 0, Brahms nothing; reach on Litolff: 1,252 asked, 253 ledger 1, 362 first space, 637 silent | "(A) LANDED ON 2026-12-24 (main 8f5a5e660)... Part C is not built (back to the loss ledger)." | LIVE. `ddfa3896f`, `8f5a5e660` merged. `OMR_OFF_STAFF_BY_THE_NOTES_OWN_INK` ON (`ledger_grid.off_staff_by_own_ink_enabled`, ledger_grid.py:539) |
| **2.651** R:1882, F:5458 | ADJUDICATE `ownership._page_binding`, `far_tie_by_ledger_count.py`: two notes beyond the staff joined by an arc ACROSS THE BARLINE stand at one place when each note's own ledger count puts them there; the boxes' heights never overrule the count; never inside one bar; never where the two counts differ | proof: reads 6, changes 0 of 48, invents 0. Final: 9 ties written, 6 pitches wrong->right, right->wrong 0, one tie seen->wrong in a red-word bar (Flutes 44 C6) | leftovers "five right ties whose two counts differ (a ledger-count fault)" | LIVE. `8ea05af96`, `990bb8cb0` merged. `OMR_FAR_TIE_ACROSS_BARLINE_BY_LEDGER_COUNT` ON (`enabled`, :64; mode `plain`) |
| **2.662** R:1893; D:12 | this study | row gives: head a line or space off, first losses + hanging: L 61 + 40, B 5 + 17 (recount F:6474-6494: family 101 | 22 = 123, "GREW on Litolff by 15"); 36 of 53 beyond the staff; a head RESTING on its last ledger written ON the next ledger out: 14 lost / 315 right | "STUDY OPEN (Fable, read-only)" | open |

### 1b. The probes

| item | (a) tried | (b) measured | (c) stopped (quoted) | (d) tree |
|---|---|---|---|---|
| **Probe AA** F:540 | size the far heads in the lost rows; a crude ink rule for the step | 54 of 89 Litolff rows are far heads, 51 one step off. Crude rule: his step on 7 of 54, ours 3, a third step 16, abstains 28. Two ways it fails today: count ABSTAINED 23 (blue, grid drift) / DECIDED 28 | "LINE 3 FAILS"; "NOT A LANE YET"; the reader "never asks whether the head sits ON the outermost printed line or IN THE SPACE BEYOND it" | nothing built |
| **Study AC** F:564 | three ways to see a ledger line at a filled head on the Litolff raster (pocket scan, 17 px a space) | best way: L 407 right / CHANGES 37 RIGHT / 587 [as written]; B 301 / 2 / 116; lost: reads 6 of 46 | "ON THE LITOLFF RASTER A LEDGER LINE THROUGH A FILLED HEAD CANNOT BE SEEN AT THE HEAD"; "LINE 3 FAILS... NO LANE"; "What could reopen it: a measure of a hollow head's extent that a rung does not break." | nothing built |
| **Probe AM** F:828 | is `HOLE_ACROSS_LINE_MAX` (head_place_ink.py:77, = 1.0) sized on the pocket scan; why ledger reads flip | joining to 1.3 turns 2 right wrong per Litolff scan; ledger flips: 5 of 7 because a rung lies within 0.20 space of the BOX's staff-side edge (`find_note_line` ledger_grid.py:3662, `TOUCH_TOL_SPACES` = 0.20, ledger_grid.py:169) | NOT A LANE | constants unchanged on tree |
| **Step-off notes by how the height was decided** F:896; D:128 | sort of all 105 step-off notes on the seven full-size pages by the reader's saved reason | 34 on-staff hollow, ink reading refused (33 hollow; his pitch among candidates 33); 42 off-staff: 27 ledger read wrong (box staff-side edge 17, through the middle 8), 15 not read and placed by box centre; then 16, 5, 8 | a sort, not a lane | n/a |
| **Probe AS** F:906 | ring rule for a hollow head on a line | reads 4 of 33, writes 3 wrong; the box on a Litolff half note on a line sits half a step off in 45% at full size | NOT A LANE AS WORDED | nothing built |
| **Probe AT** F:917 | 2.609's rule as a dry run; route table | far hollow 212 right / 35 off; black 661 / 15; Breitkopf 293 / 1. Line 3: reads 0 of 6 on p1 | "NOT A LANE AS WRITTEN -- the dry run reaches nothing"; "the fault is one step earlier, in finding the head's own ink"; "A HOLLOW head whose note is ON A LINE ... is written in the space beside it: 55 to 61 of the 105" | nothing built |
| **Probe AU** F:929 | three ways incl. the page's own pictures, beyond the staff | beyond the staff "(b) reads 5 of 32, (c) 0"; (a) moves 23 right; inside the staff (c) 16 lost right / 3 right wrong / 0 invented (-> 2.610) | "settle which head a find belongs to, by ink, before what it reads; every wrong answer in Probes AS, AT and AU took a neighbouring head's ink." | (c) inside the staff landed as 2.610 |
| **Probe AY r1** F:968 | one head or several: ask each line and space whether a head like the page's own sits there (Sean D:125 "Try it") | changes 30 of 89 pocket thirds; NO on ledger lines 55 of 84 | "a YES can be trusted, a NO cannot; NOT A LANE" | nothing built |
| **AY r2** F:983 | same on full size | 158 of 712 right pairs changed; "a Litolff chord on ledger lines above the staff, a ledger line through its heads: 122 of 334" | continued | nothing built |
| **AY r3** F:996 | step A: ledger rungs from ink; separate far pictures | dropped on the control: the probe's homemade stub finder misses short Breitkopf ledgers | step A DROPPED | nothing built |
| **AY r4** F:1011 | narrowed | - | "the ONE situation left is a head on or hanging from a ledger line beyond the staff" | nothing built |
| **AY r5** F:1024, correction F:1037 | beyond the staff with the probe's own stand-in ledger reader | reads 23 of 53, changes 106 of 533 | manager's correction on Sean's words (section 3, F:1037): the losses beyond the staff were the probe's own stand-ins, not the pipeline's reader | nothing built |
| **AY r6** F:1043 | the pipeline's FILED far-head reading against his notes | full size black 469 of 487; hollow 136 of 164 (25 a step off); Brahms 288 of 290, 5 of 5. Hollow step-offs (25): ON a ledger filed in the space beyond 11 / in a space filed on a ledger 6 / abstained 5 / never asked 3 (black 11: 4 / 3 / 3 / 1) | "Beyond the staff the head reader's COUNT adds nothing (reads 4 of 9 wrong counts, changes 9 right)" | nothing built |
| **AY r7** F:1073 | the gate inside the staff | reads 41 of 42, changes 0 of 312, invents 0 | "Beyond the staff this reader says only how many heads; their place is the ledger reader's." Head reader "parked at round 7" | inside the staff landed as 2.614 |
| **Probe BA** F:1088, correction F:1100, code read F:1106 | are hollow heads bigger; does size separate wrong from right | full size: hollow about 15% taller, 8% wider; Brahms 6% wider. The reader learns ONE shape from black on-line heads; the too-tall bound 1.35 (`head_extent.MAX_INK_HEIGHT_SPACES`, head_extent.py:28) refuses 21-43% of hollow | verdict "the guess is dead" WITHDRAWN on Sean's words (D:121) | - |
| **BA pass 2** F:1111 | bound and trim cap sized together from the page's own half heads | 5 step-offs + 3 abstentions right of 140, 0 right changed; 6 of 25 hollow step-offs right; inside the staff 506 of 601 hollow placed by box centre | "Handed to lane 2.616 as its first reader." | landed as 2.616 |
| **Probe BM** F:1798 | a placing rule on the head's own ink and ledger lines | reads 9 of 37, writes 5 at ours, CHANGES 44 right; Brahms changes 16 of 297 | "NOT YET -- ... THE DRY RUN CHANGES MORE RIGHT HEADS THAN IT READS LOST ONES"; "this is the FOURTH probe to stop at the same step (AA, AC, AT, BM) -- finding the head's own ink and its own ledger lines at the head; no placing rule goes to a dry run again until that finder is shown to work on the RIGHT heads first." (F:1804-1806) | nothing built |
| **Probe CD** F:3587 | heads a line or space off by mechanism | D1 / D2 / D4 = 9 | 1 / 17 | 0 / 1 | 0; mechanism (6) box and ink place disagree, the later read wins plain: 3 | 1 (Oboe 87, Flutes 213, 219; Brahms Bassoon 62) | no lane lines; handed to CC | nothing built |
| **Probe CC r1** F:3638 | the 53 Litolff heads a line or space off on today's main, by which read placed them | placed by ink 34, by box 19 (beyond the staff 18 | 18; inside 16 | 1). Groups: (1) count refused, box middle blue 9 | 14; (2) counted ON a ledger from a line inside the head 8 | 53; (3) 2.593 in-staff ink wrong 8 | 2208; (4) smaller. r8's groups on today's main: A1 7->2, A2 4->0, B 9, C 7, D 8, E 7->6. Likeness: RESTING on the last ledger, written ON the next one out: 14 | 1 lost against 315 | 121 right | "LACKS LINE 3: a finder that sees that ledger on the ink (where AA, AC, AT, BM and 2.635 C each stopped)" (F:3663-3664) | nothing built |
| **CC r2** F:3684 | a finder for the resting ledger | "3 OF 15 LOST AT HIS PLACE, 0 RIGHT CHANGED OF 436" | "SILENT ON THE OTHER 12 FOR THE OLD REASON: THE NOTE'S OWN INK CANNOT BE ISOLATED IN A CHORD. NOT A LANE ALONE" (F:3687-3689); "what fails is finding the note's own ink where it is fused with chord neighbours, stems or a second head -- where AA, AC, AT, BM and 2.635 C all stopped" (F:3710-3712); "NOT OPENED... ON THE LEDGER as a ready second witness" | never built |
| **Probe CG r1-r3** F:4092, F:4357, F:4440 | one head boxed twice / two heads joined (2.290 `page_heads`, `mark_group`) | Litolff 3 + 6 losses; the place reader alone beyond the staff: 62 of 104 exact; half B (blue only): marks 8 wrong, turns 2 right blue | r2 two walls: "(1) A TOUCHING HOLLOW THIRD LOOKS LIKE ONE HEAD ... (2) COUNTING LEDGER LINES PLACES A FAR HEAD BADLY -- Litolff ledger lines are only about 1.1 head wide and one can be hidden under a chord's other head" (F:4358-4362); r3 CLOSED; half B "a small item ready to go, not a lane" | never built |
| **Probe CJ r1** F:4467 | why a tie between two far heads at the same ledger place is refused | cause (a): binder refuses on `step_conflict`, boxes 0.39-0.86 apart | Rule A -> lane 2.651 | - |
| **CJ r2** F:5116 | the three lines for Rule A | 48 right / 6 lost; reads 6, changes 0, invents 0 | "Five right ties have counts that DIFFER... evidence that the ledger count is itself not infallible" | landed as 2.651 |
| **CJ r3** F:5551 | the staff-line eraser cut (2,187 pairs) | - | not a sign-only lane | nothing built |
| **Probe CL** F:4739 | how the place was decided beyond the staff, by route | first reader, plain: L 482 right / 9 wrong (1.8%), B 208 / 0; any fallback, plain: 335 / 14 (4.0%), 70 / 1; black heads, line found on the box about 3x worse (79 / 4 against 543 / 8) | NOT A LANE; "about 9 of the 15 are one head of a stacked pair or close chord with the box on part of two heads" | nothing built |
| **Probe CN** F:5237 | the far-head LEDGER COUNT with other marks' claimed ink removed | Brahms reads 2, breaks 13, invents 1; Litolff pp 1-2 reads 4, breaks 12 ("real ledger lines the map gives to arcs, beams, signs or flags"). On truth heads today's reader is right B 290 of 296, L pp 1-2 152 of 173 | NOT A LANE: cause is ORDER (head readers run gather.py 19687-19995 before the claims 20012-20062 [line numbers as the probe gives them, not re-checked]) and unclean claims | nothing built |
| **Probe CV r1-r2** F:5649, F:5734 | the staff-line cut as a cause of lost head place | head place: 0 confirmed lost | CLOSED | nothing built |
| **Probe CX** F:5956; D:27 | re-test INFER `OMR_INFER_LEDGER_OWNER_HEADS=1` (ROADMAP 2.141) | changes 0 bars / 0 notes | "reads 0, changes 0 right, invents 0. NOT A LANE"; suggestion to retire the switch put to Sean | switch exists, OFF (`infer.ledger_owner_heads_enabled`, infer.py:241, allow-list) |
| **The ink study** F:5328 (`ink-ownership-study-2026-12-24.md`) | fit the page's own shapes TOGETHER to a lump of ink (prototype `sep.py`, outside the pipeline) | "Two stacked heads: the joint fit reads both in 13 of 15, today's reader 2" | "Head + head, the biggest row, separates but was not scored against his pitches"; NOT a lane yet; became the 2.653 ink layer for signs, not heads | not in the pipeline for heads |
| **Ties study r1 / r2** (2.659) F:6501, F:6563 | the knot of tie, slur and a note one place off | r2: the tie rule reaches 6 to 8 of 56; ten ties and ten notes hang on hollow chord heads on ledger lines, five in ONE chain of tied flute chords (bars 49-54) | "has ONE cause upstream -- a hollow head on ledger lines in a chord placed one line or space off"; order proposed (1) "the place of a hollow head on ledger lines in a chord, from its ink (the existing finders 2.609, 2.631, 2.635; proof of reach still owed)" (F:6589-6590) | nothing built |

### 1c. Earlier lanes on the same ground (from their ROADMAP rows; their own FINDINGS not opened)

| item | tried | measured | stopped / fate | tree |
|---|---|---|---|---|
| 2.6d R:1158 | ledger rungs by CV, `Q.LEDGER_RUNG_INK` | - | closed 10-08 | [not checked] |
| 2.37 R:1234 | ledger CV first | Litolff about 2 of 23 | "the stub past the head is not resolvable by density"; merged 09-29 | [not checked] |
| 2.44 R:1245 | far head from the PRINTED ledgers (Sean 09-30 "Start it", D:1427) | - | dropped, superseded | - |
| 2.44d R:1265 | combine geometry + rungs (`combine_farhead_position`) | Litolff 28 / 8 / 8 against geometry 30 / 14 / 0 | dropped: "disagree is a coin flip"; retired by Sean 10-27 (D:855) | function wired into no staged stage (PF:523-525) |
| 2.44e R:1266 | round-8 rung reader | 40 / 3 / 1 in-sample | - | [not checked] |
| 2.56 R:1260 | wire the far-head reader; page head-size pooling (min 8 clean heads, `no_page_shape`) | - | landed | `OMR_FARHEAD_LEDGER` ON (gather.py:2810) |
| 2.56b R:1261 | owner from ledgers | - | ON since 10-07 | `OMR_FARHEAD_OWNER_LEDGERS` ON (gather.py:2824) |
| 2.216 R:1444 | ledger beats stem for the owner (Sean 10-28, D:839) | his tiles: ledger right 8 / 8, stem 0 / 8 | landed | `OMR_OWNER_LEDGER_WINS` ON (ownership.py:339) |
| 2.217 R:1445 | ledgers from the stroke map (`OMR_LEDGERS_FROM_STROKES`) | wrong 9 of 9, one step outward | PARKED 10-27 | switch name has no hit in `tools/` |
| 2.248 R:1475 | ink extent of a far head; blue fallback | r4 tiles (D:704): position right on 7 of 12; "5 of 5 misses" from spacing/box (D:703) | landed 11-02 | `OMR_HEAD_INK_EXTENT` OFF (head_extent.py:90); `OMR_FARHEAD_UNREAD_GUESSED` ON (head_extent.py:279) |
| 2.252 | hollow head's hole | 11 of 11 tiles (PF:541) | landed ON 11-03 | `OMR_HEAD_HOLE_POSITION` ON (head_hole_position.py:38); `OMR_TALL_HEAD_SPLIT` ON (box_kind.py:385) |
| 2.255 R:1482 | make the ledger READ succeed where it abstains | tiles 11 / 12 against 6 / 12 | r2 landed 11-02 | `OMR_LEDGER_READ` ON (`far_head_reader.ledger_read_enabled`, far_head_reader.py:92) |
| 2.311 R:1546 / 2.312 R:1547 | count ledger lines to the note's own INK, not its box (Sean 11-17 "Yes, build it", D:517) | 2.311 tiles (D:519): by counting 6 right of 6; by the fallback `consequences.restate_pitch` 4 wrong of 6. 2.312: "9 of 12 'ink is not one head' are one head fused to its short ledger stubs, 3 a stack -- stack rule not built" | landed 11-17 | `OMR_LEDGER_COUNT_TO_INK` ON (ledger_grid.py:3765) |
| 2.337 R:1572 | EXPORT `_fold_far_positions` | - | landed | `OMR_FOLD_FAR_BY_LEDGER` ON (export.py:5029) |
| 2.388 R:1622 | a far head with no ledger found | Sean 12-03 "Stay blue" | `OMR_FARHEAD_NO_LEDGER_REFUSED`, `OMR_FARHEAD_DOC_SHAPE` on the lane only | neither name has a hit in `tools/` |
| 2.480 R:1714 | short page read pooling | - | - | `OMR_FARHEAD_CLEAN_HEAD_BY_PAGE` ON (far_head_reader.py:132) [its link to 2.480 not checked] |
| 2.516 R:1747 | stacked upper head shares ink | - | round 3 worn-stroke rule "NOT BUILT" | `OMR_STACKED_UPPER_SHARES_INK` ON (stacked_upper.py:77) |
| 2.557 R:1788 | far head ON its last ledger or IN the space beyond (Sean placed seven, D:213-215): on all seven the file is one step nearer the staff | "13 move and 1 is refused" | "this flag stays OFF as a candidate second witness" | flag name [not checked] |
| 2.573 R:1804 | a chord's other hollow head | finds 0 | not landed | [not checked] |
| 2.575 R:1806 | trace of 305 far notes | 246 right; an ink count where the reader already reads "broke 7 right, fixed 2 of 8" | trace only | - |
| 2.576 R:1807 | on-the-line rule for hollow far heads | "The on-the-line rule for hollow far heads fixes 3 of 7 and breaks 2 right ones" | not built | - |
| 2.584 R:1815 | a pair as one shape | 20 of 89 right thirds move | not built | - |
| 2.438 R:1672 / 2.439 R:1673 | hollow head at stem end; voices placed by x | - | landed (2.439 on 12-12) | `OMR_HOLLOW_HEAD_AT_STEM_END` ON (stem_end_heads.py:483); `OMR_VOICES_PLACED_BY_X` ON (export.py:11383) |
| 2.141 R:1374 | INFER ledger-owner heads | Sean's 10-15 tiles: Brahms 3/3, pocket Litolff 1/3 (D:27) | see Probe CX | `OMR_INFER_LEDGER_OWNER_HEADS` OFF |
| page-facts section 5 rejections PF:679-685 | `combine_farhead_position`; far-head head templates; `OMR_STACKED_HOLLOW_PAIR` / `OMR_SECOND_HOLLOW_DETECTOR` parked | - | rejected / parked | both switches OFF (gather.py:12307; second_hollow.py:42) |

---

## 2. SWITCH RECORD (static scan + live call; default is "when unset")

Subject lanes:

| switch | predicate, file:line | unset | merged |
|---|---|---|---|
| `OMR_HEAD_PLACE_FROM_INK` (2.593) | `head_place_ink.enabled`, tools/omr/staged/head_place_ink.py:114 | ON | yes |
| `OMR_ARC_KIND_FOLLOWS_GUESSED_HEAD` (2.593) | `head_place_ink.arc_follows_guess_enabled`, head_place_ink.py:193 | ON | yes |
| `OMR_OPEN_ARC_CHORD_MEMBERS` (2.593) | tools/omr/staged/not_dropped.py:224 | ON | yes |
| `OMR_CLEF_CHANGE_BAR_FROM_ITS_INK` (2.593) | tools/omr/staged/export.py:1400; gather.py:17513 | ON | yes |
| `OMR_HOLLOW_HEAD_LIKE_THE_PAGES_OWN` (2.603) | `page_own_hollow_heads.enabled`, :140 | ON | yes |
| `OMR_STEM_END_HEAD_KEPT_BY_ITS_LEDGER_INK` (2.604) | `stem_end_ledger_ink.enabled`, :79 | ON | yes |
| `OMR_BOXED_HOLLOW_HEAD_LIKE_THE_PAGES_OWN` (2.610) | `head_place_second.pages_own_enabled`, :296 | ON | yes |
| `OMR_HALF_NOTE_HEAD_READ_ALONG_ITS_STEM` (2.614) | `half_note_heads_along_stem.enabled`, :67 | ON | yes |
| `OMR_HALF_NOTE_PLACE_UNDECIDED_IS_BLUE` (2.614 helper) | half_note_heads_along_stem.py:86 | ON | yes |
| `OMR_PAGE_FILES_ITS_OWN_SIZES` (2.616) | `page_sizes.enabled`, page_sizes.py:72 | ON | yes |
| `OMR_HALF_NOTE_HEAD_AS_TALL_AS_THE_PAGE_PRINTS` (2.616) | `page_sizes.hollow_bound_enabled`, :469 | ON | yes |
| `OMR_SECOND_ON_ONE_STEM_SOUNDS_TOGETHER` (2.625) | `second_on_one_stem.enabled`, :46 | ON | yes |
| `OMR_OFF_STAFF_BY_THE_NOTES_OWN_INK` (2.635 A) | `ledger_grid.off_staff_by_own_ink_enabled`, tools/omr/annotate/ledger_grid.py:539 | ON | yes |
| `OMR_FAR_TIE_ACROSS_BARLINE_BY_LEDGER_COUNT` (2.651) | `far_tie_by_ledger_count.enabled`, :64 | ON | yes |
| `OMR_INFER_LEDGER_OWNER_HEADS` (2.141 / CX) | `infer.ledger_owner_heads_enabled`, tools/omr/staged/infer.py:241 | OFF | yes (code on main) |
| `OMR_NEIGHBOUR_HEAD_NOT_A_VOICE` (2.562) | none on tree | - | NO (`d7a825e1c`) |

Older far-head / ledger / head-place switches on main:
ON: `OMR_FARHEAD_LEDGER` gather.py:2810; `OMR_FARHEAD_OWNER_LEDGERS` gather.py:2824; `OMR_OWNER_LEDGER_WINS` adjudicators/ownership.py:339;
`OMR_FARHEAD_UNREAD_GUESSED` head_extent.py:279; `OMR_LEDGER_READ` annotate/far_head_reader.py:92; `OMR_LEDGER_COUNT_TO_INK`
annotate/ledger_grid.py:3765; `OMR_FOLD_FAR_BY_LEDGER` export.py:5029; `OMR_FARHEAD_CLEAN_HEAD_BY_PAGE` far_head_reader.py:132;
`OMR_HEAD_HOLE_POSITION` head_hole_position.py:38; `OMR_TALL_HEAD_SPLIT` box_kind.py:385; `OMR_STACKED_UPPER_SHARES_INK`
stacked_upper.py:77; `OMR_HOLLOW_HEAD_AT_STEM_END` stem_end_heads.py:483; `OMR_VOICES_PLACED_BY_X` export.py:11383.
Also ON, lane not traced here [not checked]: `OMR_GATHER_LEDGER` page_pass.py:54; `OMR_GATHER_LEDGER_EARLY` page_pass.py:59;
`OMR_PAGE_LEDGER_OWNS` page_ledger.py:67; `OMR_ONE_HEAD_SIZE` symbol_size.py:55; `OMR_HEAD_TRIM_LINE_ONLY` / `_V2` head_ink.py:77 / :89;
`OMR_STACKED_HEAD_STEP_APART` notehead_precision.py:2250, gather.py:12240; `OMR_STACKED_SECOND_HEAD` gather.py:12262;
`OMR_TWO_HEADS_ON_ONE_STEM` notehead_precision.py:2285.
OFF: `OMR_HEAD_INK_EXTENT` head_extent.py:90; `OMR_HEAD_OWN_ROWS` head_ink.py:102; `OMR_HOLLOW_HEAD_WINS` adjudicators/rhythm.py:3247;
`OMR_SECOND_HOLLOW_DETECTOR` second_hollow.py:42; `OMR_STACKED_HOLLOW_PAIR` gather.py:12307; `OMR_STACK_TWO_HEADS` stroke_map.py:266;
`OMR_TIE_FOLLOWS_ITS_HEAD` export.py:5342.
Named in documents, no hit in `tools/`: `OMR_NEIGHBOUR_HEAD_NOT_A_VOICE`, `OMR_FARHEAD_NO_LEDGER_REFUSED`, `OMR_FARHEAD_DOC_SHAPE`,
`OMR_LEDGERS_FROM_STROKES`.

COUNT. Subject lanes: 14 ON (13 lane switches + 1 blue helper), 1 OFF, 1 never on main. Older ground: 13 ON, 7 OFF, 4 names gone
from the tree. A further 9 related ON switches were seen and not traced to a lane.

Never built in the pipeline (no code under `tools/`): 2.609's own reader; the 2.631 finder beyond the 2.635 A port; 2.635 part C;
CC r2's resting-ledger finder; CG half B; the ink study's joint fit for heads; the far-head test of 2.593's measure (D:188).

---

## 3. THREE LISTS

### 3a. The ONE point most tries stopped at

Telling, on the ink at the head, WHICH ink is this head's own and which ledger line is its own -- that is, whether the last
ledger runs THROUGH the head or only touches its edge -- where the head is fused with a chord neighbour (a touching third), a
stem, a second head or the ledger itself. Each source's wording:

- Probe AA (F:540): the reader "never asks whether the head sits ON the outermost printed line or IN THE SPACE BEYOND it".
- Study AC (F:564): "ON THE LITOLFF RASTER A LEDGER LINE THROUGH A FILLED HEAD CANNOT BE SEEN AT THE HEAD".
- Probe AT (F:917): "the fault is one step earlier, in finding the head's own ink".
- Probe AU (F:929): "settle which head a find belongs to, by ink, before what it reads; every wrong answer in Probes AS, AT and AU took a neighbouring head's ink."
- Probe AY r4 (F:1011): "the ONE situation left is a head on or hanging from a ledger line beyond the staff".
- Probe BM (F:1804-1806): "this is the FOURTH probe to stop at the same step (AA, AC, AT, BM) -- finding the head's own ink and its own ledger lines at the head".
- 2.631 r2 (F:2527): "NOTHING TELLS FROM THE INK HOW MANY HEADS TOUCH AT A LINE AND WHICH HEAD THE LINE GOES THROUGH".
- 2.631 r3 (F:2667): "THE WALL IS THE FIRST STEP: HOW MANY HEADS ARE IN A LUMP OF INK".
- 2.635 C (F:3233-3235): "IT MOVES A RIGHT HEAD IT CANNOT TELL FROM ITS LOST ONES"; "'through the bottom of the head' against 'touching it' needs the UNTRIMMED outline".
- Probe CC r1 (F:3663-3664): "LACKS LINE 3: a finder that sees that ledger on the ink (where AA, AC, AT, BM and 2.635 C each stopped)".
- Probe CC r2 (F:3687-3689, F:3710-3712): "THE NOTE'S OWN INK CANNOT BE ISOLATED IN A CHORD"; "what fails is finding the note's own ink where it is fused with chord neighbours, stems or a second head".
- Probe CG r2 (F:4358-4362): "(1) A TOUCHING HOLLOW THIRD LOOKS LIKE ONE HEAD ... (2) COUNTING LEDGER LINES PLACES A FAR HEAD BADLY".
- 2.312 (R:1547): "9 of 12 'ink is not one head' are one head fused to its short ledger stubs, 3 a stack -- stack rule not built".
- Ties study r2 (F:6563): "ONE cause upstream -- a hollow head on ledger lines in a chord placed one line or space off".

A second, different stopping point, named once and not re-tested since: 2.631 r8 (F:3110) -- "seven rounds sharpened a ledger
reader that never sees the heads the box shuts out" ("ON 27 OF 41 THE PLACE IS A BOX ANSWER"). 2.635 A answered group A only
(A1 7->2, A2 4->0 per CC r1); groups B 9, C 7, D 8, E 6 stand.

### 3b. Ideas tried more than once

1. A ledger's rung or stub seen on the ink AT the head (through / touching): 2.37 (09-29), 2.6d (10-08), the October rung rounds
   (D:1461-1537), 2.255 (11-02), 2.312 (11-17), Study AC, AY r3 and r5, BM, 2.631 r1-r6, 2.635 C, CC r2 (all 12-17..12-24).
2. "On the line or in the space beyond" from how far the head's ink reaches / a measured fraction: `frac_stf` 10-04 (D:1520,
   margin 0.012, failed out of sample D:1524), 2.557 (12-15), 2.576, Study AC, 2.631 r1 (distances; refused by Sean D:71), r8 group D.
3. The staff's spacing carried past the staff / geometry: before 09-30; 2.44; 2.44d combine (10-01..10-27); fallback
   `consequences.restate_pitch` (2.311 tiles: 4 wrong of 6); AY r1-r4's grid; 2.631 r1's "a space apart". Refused by Sean
   09-30, 10-01, 10-27, 11-02, 12-23.
4. How many heads are in a lump (holes, waists, height, slits, solid cores): AM, AS, 2.631 r2-r4, CG r2, AY r1-r7, 2.584, 2.573.
5. The page's own picture / likeness beyond the staff: AU (b), AY r1-r3 (separate far pictures dropped), far-head templates
   (10-02, rejected PF:682), the ink study's joint fit.
6. Taking other marks' ink away first: 2.584 r2, AY r2 step 4, the 10-06 slur rule (refused real ledgers on 6 of 12, D:1526), Probe CN.
7. The stroke map as the ledger source: 2.217 (parked 10-27, wrong 9 of 9), 2.631 r6's list of facts.
8. A head's size from the page's own heads of its kind: 2.56 pooling, 2.480, BA, BA pass 2, 2.616 (this one landed).
9. The owner first (another staff's head): 2.562 (held), 2.631 r7 (0 heads; dropped), Sean's own guess answered by himself D:63.
10. A tie as a witness of the far head's place: CJ r1-r2 -> 2.651 (landed, across a barline only), ties study r2 step (3) (not built).

### 3c. Ideas NAMED in a report and never tried

- Probe CC r2: the resting-ledger finder as a "ready second witness" (not opened).
- 2.635 C done on the UNTRIMMED outline, stub against rows (F:3233-3235).
- Study AC: "a measure of a hollow head's extent that a rung does not break."
- 2.631 r8 group B: "write the ink-centre place first" dry run ("Not finished").
- 2.631 r6: the facts GATHER does not file for a far head (stroke map thin/thick, staff lines at the head's x, solid core,
  stem columns, stack order).
- AY r2/r3: "the pair's own picture" / a picture with the mate filled in ("not run").
- The ink study: the joint fit scored on head + head against his pitches ("was not scored").
- Probe CN: "(a) ownership at the joins ... (b) reads moved after the claims exist".
- 2.312: the stack rule ("not built"). 2.516 r3: the worn-stroke rule ("NOT BUILT"; Sean's words D:235).
- CG half B, blue-only ("a small item ready to go, not a lane").
- Probe CL: the `line_how` field's words used as a route marker.
- 2.593's measure suggested and tested outside the staff (Sean D:188) -- no switch, no round found.
- Probe CX: retire `OMR_INFER_LEDGER_OWNER_HEADS` (put to Sean; no answer found).
- A third publisher WITH truth (Novello has none); every count above rests on two publishers, the Litolff truth "carried, provisional".
- Sean 10-01 (D:1479): two far heads a third apart with no line through either have a ledger BETWEEN them, "go looking for it"
  -- built in the October rung reader; whether today's `find_note_line_on_ink` path still applies it [not checked].
- Ties study r2 order step (1): "proof of reach still owed" for the hollow chord head on ledger lines.

---

## 4. SEAN'S WORDS (verbatim, dated; file and line)

Ledger lines and far heads:

- 2026-09-29, D:1415: "There is no such thing as a far note with no ledger line."
- 2026-09-29, D:1418: "we should be able to geometrically know based upon distance of spaces and ledger lines where a note is falling"
- 2026-09-30, D:1427 (ruler crop, Litolff p3): "the ledger lines look like they are not evenly separated"; then "Start it" (2.44).
- 2026-09-30, PF:497: "scans will shift the geometry, and therefore anything that uses geometry compared to the staff needs to be measuring locally instead of globally"
- 2026-10-01, D:1461: "We need to treat ledger lines entirely different from the staff lines. They need to be done as a separate process, entirely locally. Most of them on these old scores were done by hand so they are not even necessarily even or predictable by geometry. It can only be an ink read for the lines. When there is a ledger line that goes through a notehead it can sometimes be hard to see but generally it should have a line that extends on either side of the notehead."
- 2026-10-01, D:1463: "missed the ledger line that it is on. There is a larger space between the lower ledger lines and the one right underneath the note"
- 2026-10-01, D:1464: "there is no ledger line. It is the first space above the staff and should probably be treated as a note on the staff not as one that should be a part of ledger lines"
- 2026-10-01, D:1479: "when there are multiple note heads stacked in thirds and neither of them has a line through them then there must be a line between them and to go looking for it"
- 2026-10-01, D:1481: "2 note heads a 3rd apart but there is a weird ink blotch in between them. The ledger line it is missing only goes out under one side of the note. It is clear to a human eye because the thin horizontal line is clearly there"; "looks correct"; "has 2 orange lines both on the edges of the same ledger line"
- 2026-10-01, D:1483: "It would never leave one out. It may leave more room between lines or notes but it would not make sense to leave out the lines"
- 2026-10-01, D:1484: "The gap doesn't require a ledger line but in between notes a 3rd apart does."
- 2026-10-01, D:1485: "A gap should have a ledger line but it is possible for it not to be there due to hand drawn spacing"
- 2026-10-01, D:1495: "there are rare cases where the ledger line will only come out on one side not both but any line jutting out of a notehead outside of the staff where we think a ledger line should be is enough"
- 2026-10-04, D:1519: "Tile 3 is on a ledger line - the first below the staff"
- 2026-10-04, D:1520: "yes, a line through the head means it's on the line"
- 2026-10-05, D:1521: "the lines that it sits on or that run through it can only be either on the edge of the box or running through the box. There can't be a line that is far away from the box itself"
- 2026-10-06, D:1524: "6 is reading way off it belongs to the staff below, and is counting a slur as staff lines. 9 and 10 the base was right - all the others the reader is correct"
- 2026-10-06, D:1525: "all 24 are rule correct"
- 2026-10-06, D:1526: "3, 5, 6 ,7, 11 and 12 are ledger lines"
- 2026-10-06/07, D:1537: "fix the edge-merging rule ... do we know why it doesn't see the ledger lines?"
- 2026-10-27, D:855 (PF:519): "I lean towards just focusing on ledger lines"
- 2026-10-28, D:839: "2.216 let's go with B for now"
- 2026-11-02, D:703: "land and open the ledger lane ... the ledger lines are hand drawn at varying measurements so if we cant read the ledger lines then the geometry fails. we have to get better at reading ledger lines"
- 2026-11-17, D:517: "Yes, build it" (to: rebuild the count to work from the note's own ink, or park?). D:519: twelve far heads read aloud by line and space (his words in `out/print/2.311-ledger`, e.g. "second space above the staff", "fourth space", "third space", "second ledger line below the staff").
- 2026-11-26, D:421: "In none of those cases are the ink of the dot connected to the note, but the ledger lines are all connected to the ink of the note that they are a part of."
- 2026-12-03, PF:487-496 (D:333 [line not re-read]): "Stay blue"
- 2026-12-15, D:215: "6 is an A, and 9 is a C."
- 2026-12-15, D:214: "Six is the second ledger line below the staff on a treble clef, and nine is an alto clef on the second space below the staff."
- 2026-12-15, D:213: "Tile 5 is the fourth space above the staff. Tile 7 is the second space below the staff, a B flat. 8 is the second line above the staff. 9 has a box around both notes that are the first and second space below the staff. 10 is the fourth space above the staff. 11 is the second line above the staff. 12 is the third line above the staff. And 13 has two notes. It looks like the box is around the top one, which is the third line above the staff."
- 2026-12-16, D:188: "If the lane figures out a way to measure the hollow heads it can suggest and test if it can help or modify our current outside of the staff notes.."
- 2026-12-21, D:128 (Sheet A): "on the first sheet, 5 and 12 more of the head is in the note that we read rather than what it actually is. So those make sense to me why they would misread. For 11, 10, 9, 8, 7, 6, 4. The boxes are all off. For 1, 2, and 3, I don't understand why those are off, because the boxes are on the right spot and they should be pretty clearly easy to read. 1, the ledger lines are a little bit different spacing wise than they are in other places, but I thought that we were reading that way. 2 is particularly confusing to me because it's clearly a C, and 3, there's definitely not a line going through it, a ledger line going through it, so I don't see how that could be a C."
- 2026-12-21, F:1037: "The issue it has with ledger lines. I thought we fixed that a long time ago. We already took into account that the ledger lines are not the same spacing as the staff and since they were often hand drawn in we had to count the ledger lines themselves."
- 2026-12-23, D:75: "Start a lane to Build the finder for noteheads beyond the staff as groundwork, not as a fix. Prove it finds the head and its ledger lines on the ones we already get right, then apply your rule. This is the largest cause both publishers share."
- 2026-12-23, D:71: "The ledger line reader really needs to be very aware of all the work that we've already done, because we've measured all the spaces and know that many of these spaces are not even. And that measurements don't work."
- 2026-12-23, D:69: "I think so. I can't imagine. 4th touching" (to: two heads on one stem straight above one another and touching, always a third apart?).
- 2026-12-23, D:68: "keep going on this for as many more rounds as it needs."
- 2026-12-23, D:65: "There is a sheet with 9 tiles and then one with 4 all of the answers look different than what it says I said. Oboes bar 32 F bassoon bar 89 C oboe 249 G flute 168 is a box around 2 notes A Nat and Eb."
- 2026-12-23, D:64: "Clarinets 18 box is around an E"
- 2026-12-23, D:63: "a good amount of those far notes that it can't tell might be notes in different staffs"; "Can I see tiles of the 23 lost?"; "All of those notes look very easy to read, and we are reading other notes around them that look very similar. I do not think that those notes are particularly far away from the staff and it doesn't seem like an issue of crowding."; "None of them belong to a different staff"
- 2026-12-23, D:62: "Is the finder a move away from boxes to ink?"; "Start it."
- 2026-12-24, D:40: "Yes" (to: start a small build on the tie rule across a barline between two notes beyond the staff).
- 2026-12-25, D:27: "I don't know about the Litolff ledger guess. Not sure what that is"; "We are doing something like that with the gap rule. Let's try this one out and see what happens - I am not super hopeful so don't spend too much time on it. Probe it"
- 2026-12-25, D:12 (as quoted in the summary of that line): "Reading ledger lines is still the biggest loss for these?"; "Send an agent out on ledger lines too"

Where a head sits; one head or several; what a head may be measured against:

- 2026-09-29 (quoted at D:120): "All regular noteheads are the same size so the box should be predictable" -- corrected by him 12-21.
- 2026-09-30, D:1422: "Yes - a second is always on opposite sides of the stem"
- 2026-10-01, PF:540: "The red is almost always right and better" (the 2.50 sheet; a hollow head's position is its box centre).
- 2026-10-09, D:1593: "In many of the hand labels cells I have found that half notes, especially ones that are on lines or ledger lines get split up into two smaller boxes instead of one large box around the note head. I think the way the boxes are automatically choosing the hollow note heads is off"
- 2026-11-13, D:550: "Yes, always" (in a second on one stem the higher note is right of the stem).
- 2026-11-26, D:399: "Tile 18, half, 2 heads, but the square is only around 1"
- 2026-12-14, D:235: "These hollow heads in 3rds are really rough. Lots of ink missing. I am not sure what we can do other than imply the best possible outcome. Visually I can see that the upper line is about the same width and spacing as the lower head but it is not oval and mi[...]" (line cut at 620 characters in my read; full text at D:235 and PF:545).
- 2026-12-16, D:192: "Your readings of those pages is right. I am wondering why we are getting the notes off by a line or a space. Does it have to do with the staff not being straight? We delay with that once before but it was a long time ago."
- 2026-12-16, D:190: "We should have a strong rule that every fix we try should make sure that boxes are only for identifying and the read must come from the ink itself.!"
- 2026-12-16, D:187: "Why do the 76 still use the box center?! The whole point of the land was to get away from that"
- 2026-12-16, D:191: "Yes" (to the small test of a hollow head's height from its own ink).
- 2026-12-17, D:196: "These all look very similar to me, and I can tell very simply that they're all 2 notes."
- 2026-12-19, D:149: "1-11 hollow heads 12 is an 8th note and a slur"
- 2026-12-21, D:125: "No need to count this. I know that that would actually be a very helpful tool. And until we know how we would be reading it, it would be hard to determine whether or not it would be useful. Let's come up with 3 or 4 different ways and a suggested main path for how to determine the difference between multiple heads and the ink"; "Try it"; "Keep exploring this. I really think that if we can solve some of these problems and figure out how to dial this in, it's going to give us some help. So keep going back to the lane until you see the progress we're looking for."
- 2026-12-21, D:121: "I feel like your assessment of wether the size matters vs right and wrongs answers was too quick and not necesarrily looking for the ways it could impact change. I don't want that to be forgotten. It needs more passes and a deeper look. Not from a simple does the fact change what we get right but how could we use this fact to get more right answers."
- 2026-12-21, D:120 (PF:235): "I misspoke. I did not mean to say that. Only that, generally speaking, a notehead of a particular type, any particular symbol, generally Should have a relatively predictable and the box match that. So we shouldn't have small slivers of box for node heads as an example."; "I was not saying that hollow and black no hands were the same size"
- 2026-12-22, D:118: "If that is what you mean by step (a second of some kind) then any 2 notes that are a step away will always be on opposite sides of the stem."; "Never 2 notes on the same side that close to each other"
- 2026-12-25, D:20: "If 2 notes are on the same space or line and are joined by a tie over a barline and the second note does not have an accidental the. The first note and tie set the pitch of the following note. If there are not a tie and a slur then the bottom is definitely a tie and the notes are the same set by the first note."
- 2026-12-25, D:18: "The tie/slur/pitch off by a space all seem interrelated. We need more ideas on how to fix that including my rules I just gave."
- 2026-12-25, D:13 (PF:216): "Agree that a sure note should change the unsure note if it is tied but that can only be known to be a tie if it is on the same line or space or if there is already a slur above it"
- 2026-12-25, D:16 (PF:214): "The tie is always the one closest to the notes and the slur is on the outside above or below."

Not collected [not checked]: his words inside `out/print/**/answers*.json` beyond what DECISIONS quotes; D:201, D:233-234,
D:1412-1441 other than the lines above; `python3 -m tools.docindex sean ledger` output (804 lines captured at
`/private/tmp/claude-501/s/939606582134/scratchpad/ledger-study/sean_ledger.txt`, only its top skimmed).

---

## 5. DISAGREEMENTS (listed; no winner picked)

Page facts against DECISIONS, or his words against his words:

1. **Geometry or ink.** D:1418 (09-29): "we should be able to geometrically know based upon distance of spaces and ledger lines
   where a note is falling" against D:1461 (10-01) "It can only be an ink read for the lines", D:855 (10-27), D:703 (11-02),
   D:71 (12-23) "measurements don't work". DECISIONS is append-only and D:1418 carries no "superseded" mark in the text I read.
2. **Box centre for a hollow head.** PF:540-544: "A hollow head's position is its detector box centre, except where its one hole
   says another" and "the 2026-10-01 line stands for every head the hole read refuses", against D:190 / D:187 (12-16: boxes only
   identify; "Why do the 76 still use the box center?!") and 2.593 landed ON (R:1824). PF:540 is marked "superseded in part
   2026-11-03" only; it carries no 12-16 / 12-19 update.
3. **A line at the staff-side edge.** D:1519 (10-04): a line touching the head's staff-side edge, head ON it ("Tile 3 is on a
   ledger line") against D:1525 (10-06, "all 24 are rule correct": a visible ledger at the staff-side edge means the space
   beyond). D:1519 itself says "what separates them is NOT yet known"; D:1520's `frac_stf` separator failed out of sample
   (D:1524). This is the same boundary every 12-17..12-24 probe stopped at (list 3a).
4. **A gap in the ladder.** D:1483 ("It would never leave one out"), D:1484 ("The gap doesn't require a ledger line"), D:1485
   ("A gap should have a ledger line but it is possible for it not to be there") -- three wordings on one day; D:1485 is labelled
   final by us. 2.631 r7's "count the ladder" was dropped as wrong on 67 | 23.
5. **"No far note without a ledger" against "Stay blue".** PF:487-496 holds both (09-29 and 12-03); a far head with no ledger
   found is a reader failure AND is still written, blue. 2.631 r8 group B (9 lost) is exactly this route.
6. **One line through or on the edge of the BOX.** D:1521 (10-05) states the far-head order in terms of "the box"; D:517 (11-17)
   and D:190 (12-16) move the count to the note's own ink. The 10-05 control ("a reading whose line is not through the box or on
   its staff-side edge is WRONG") is worded on a box.
7. **The ledger lines "name the owner" and decide plain** (PF:472, D:839 "for now ... reconsider after a lot of measuring on
   different scores") -- the reconsideration is not recorded as done.
8. **Document against tree.** Study AC (F:564) names `OMR_LEDGER_READ` as OFF; on the tree its predicate is a deny-list, ON
   when unset (far_head_reader.py:92; 2.255 r2 landed 11-02).
9. **Document against tree.** R:1840 keeps 2.609 OPEN while its one reader was "Handed to lane 2.616"; the ties study (F:6589)
   lists 2.609, 2.631, 2.635 as "existing finders" -- on the tree only 2.635 A exists.

Rules of OURS with no words of his behind them (each is labelled ours in its own source):

- "a head in a space stays between its two lines; a head on a line shows on both sides of its line" (2.593; D:191: "the wording ... is OURS", "Not put to Sean as a page fact").
- 2.635's rule: the note's own ink decides whether it is off the staff and which line is its own (D:62: "The rule's wording is OURS").
- 2.651's limits: "never inside one bar; never where the two counts differ" (D:40: OURS).
- 2.631's through / touching / clear sentences and the head count from solid cores (D:68, D:75: groundwork; "your rule" read by us as his page fact).
- CC's likeness "RESTING on the last ledger, written ON the next one out" and CC r2's resting-ledger rule (F:3638, F:3684).
- "One size for all heads": `standard_head_box.py:9-14` ("The head on a page is one size"), `far_head_reader` (one shape from
  black heads), `head_extent.MAX_INK_HEIGHT_SPACES = 1.35` (head_extent.py:28), `OMR_ONE_HEAD_SIZE` ON (symbol_size.py:55) --
  PF:235: these hold "on OUR premise, not on a ruling" since D:120. Which kind is bigger is our measurement (Probe BA), not his.
- The numbers: `TOUCH_TOL_SPACES = 0.20` (ledger_grid.py:169), `HOLE_ACROSS_LINE_MAX = 1.0` (head_place_ink.py:77; sized on the
  pocket scan per Probe AM), the 1.6-space trim cap (R:328: "a Litolff-measured cut; re-measure on the next publisher"), the
  10-06 threshold 0.175 sp (D:1525).
- "Stacked touching heads are a third apart" is his (D:69) but hedged in his words ("I think so. I can't imagine. 4th touching");
  the consequence "the covered head's line follows from its neighbour's" is ours.
- D:20 last sentence: our reading takes his word "not" as a slip; "put back to him before either is a page fact".
- The Litolff truth on the full-size pages is carried from the pocket scan ("provisional"); D:65: four recorded pitches there
  were never his reading.


---

# APPENDIX B — what other readers do (a helper's web reading, appended verbatim)

# Ledger-line / staff-position of noteheads beyond the staff: what existing OMR does

Tags: [S] = read in source code (raw GitHub); [D] = read in docs/handbook; [P] = read in paper; [snip] = search snippet only, not verified; [unread] = could not open.
Note: WebFetch summarises pages through a small model, so "read" means read through that summariser; quoted constants/method names come from its output of the raw file and were not re-checked against the file by hand.

## A. Audiveris (Java) — LEDGERS before HEADS; ledgers are page-wide objects found first

Order of steps: LEDGERS runs BEFORE HEADS, so ledgers cannot use head evidence [D handbook LEDGERS page]. HEADS then scans along staff lines AND ledgers. REDUCTION (after HEADS, STEMS) discards ledgers left unused [D].

### A1. Candidate finding — `sheet/ledger/LedgersBuilder.java` [S]
- `buildLedgers`, `getCandidateFilaments`: sections = ink of the NO-STAFF image with staff areas (plus half-interline margin) erased; adjacent runs merged only if same start/end x -> rectangular horizontal sections [D]. `StickFactory` builds `StraightFilament`s, `Orientation.HORIZONTAL`, `maxThickness` from the line thickness (ledger "can be as thick as 3 times the staff line thickness" [D]; constant `maxThicknessHigh`=3.25 line-thickness [S]), `minCoreSectionLength` = 1.0 large-interline, `minSideRatio` 0.9. No predicate on sections (comment: predicate filtering misses many ledgers).
- `purgeBeamOverlaps`: drops a candidate whose middle point lies inside a good BeamInter area. `purgeTooLong`: drops width > `maxLedgerLength` = 20 interlines. No stem handling in this file.
- Indexing outward (`filterLedgers`): per staff, index -1,-2,-3... above (reference = `staff.getFirstLine()`), +1,+2,... below (reference = `getLastLine()`); the loop for a side STOPS at the first index where `lookupLine` accepts 0 ledgers.
- N+1 requires N (`getYReference`): `prevIndex = index<0 ? index+1 : index-1`. If prevIndex != 0, a candidate needs an already-accepted ledger at prevIndex whose x-overlap with it exceeds `minAbscissaOverlap` = 0.75 interline, else it is an orphan (null). Its reference y comes from that previous ledger's centre line at the stick's mid x; if prevIndex == 0 the reference is the staff line at the stick's x.
- `lookupLine`: box = staff-line bounds shifted by index*interline, grown by 2*`ledgerMarginY` (0.35 interline); candidate's mid point must lie in the box; `yTarget = yRef + signum(index)*interline`. Length thresholds depend on the previous ledger's width: if previous width >= `minWideLedgerLength` (1.5 interline), length range 1.4..2.0, else 1.0..1.5 interline (so a wide ledger below/above predicts a wide next one — this is how a chord's stack is handled). Graded by weighted suite, accepted if grade >= `suite.getMinThreshold()`.
- `LedgerSuite` checks (weight): MinThickness 0.5 (0..0.25 large-scale), MaxThickness 0 (1.0..3.25 line thickness), MinLength 4 (the dominant check), Convexity 2 (count of convex ends 0–2, range -0.5..2: samples NO_STAFF pixels just above and below each end of the stick; an end is convex when neither neighbour is ink — i.e. "both ends free"), Straightness 1 (<=0.3), LeftPitch 0.5 / RightPitch 0.5 (|startY - yTarget| and |stopY - yTarget| <= 0.35 interline). Each failure has a name (Hori-TooShort, -TooConcave, -TooShifted...).
- `reduceLedgers`: accepted ledgers sorted by x; any pair with positive x-overlap on the same line gets an `Exclusion` (cause OVERLAP) and `sig.reduceExclusions` decides. Survivors -> `staff.addLedger(ledger, index)`. `rebuildLedgers` re-runs `filterLedgers` on affected staves after removals.
- Post-analysis `LedgersPostAnalysis` [D only, source file not read]: mean/std of ledger attributes over the whole sheet; each ledger re-checked for vertical distance from previous ledger/staff line and thickness; one "too close to the ledger above" is removed.
- `LedgerInter` [S]: fields `thickness`, `median` (Line2D), `index` (negative above staff). It has NO relation to heads and does not require a head.

### A2. Heads against ledgers — `sheet/note/NoteHeadsBuilder.java` (class is NoteHeadsBuilder, not HeadsBuilder) [S, first 100k of 105k chars read]
- Distance table (`DistancesBuilder`) [D]: copy of binary image with staff lines, ledgers, barlines, connectors and stem seeds ERASED to white and marked -1 (ignored cells, skipped during matching) — "these black pixels would remain whether or not a head is present". So a head's overlap with a ledger line is not scored; ledgers are neutral, not support.
- Position enumeration `processStaff(staff, useSeeds)`: minPitch=-lineCount, maxPitch=+lineCount; per staff line three `Scanner`s: space above (dir -1), on line (dir 0), and for the last line the space below (dir +1). Pitch integer counts half-interlines. `lineCount==1`: "No ledger on a 1-line staff!".
- Ledgers: for dir in {-1,+1}: start `pitch = dir*4`, loop i=dir,2dir.. calling `staff.getLedgers(i)`; each ledger level adds 2*dir to pitch; on each ledger a Scanner runs at the ledger pitch with dir 0, and if `lookFurther` (false for the upper/lower staff of a merged grand staff on the facing side) a second Scanner runs at `pitch+dir` = the SPACE BEYOND that ledger. The loop ends when `getLedgers(i)` is null/empty: NOTHING is scanned beyond the last accepted ledger except that one space. So a head in the space beyond the last ledger is found because the scan reaches one space further than the last ledger (case 3 of the question: head on a ledger vs head resting beyond it are different pitch scanners; no scanner exists two steps beyond).
- `getLedgerAdapters(staff, pitch)`: empty for even pitch or |pitch|<=4; for an odd pitch outside the staff `getTheoreticalOrdinate` uses the average of the line and a ledger when x is inside the ledger's x-range, else half-interline offset from the line -> expected y of the space head is ledger-based where a ledger is under it.
- x scanning `lookupRange`: from `max(line.leftAbscissa, staff.headerStop)` to `line.rightAbscissa - minTemplateWidth`; skips ahead when no ink within `templateHalf`(=3*interline/2); two modes: stem-seed (`lookupSeeds`, LEFT_STEM / RIGHT_STEM anchors, x refined by `LineUtil.xAtY`) and full pass; black-spot abscissae (from BEAMS head spots) try all templates, other abscissae try only hollow templates (`scannerTemplateNotesHollow`).
- Hollow heads: `MATCHED_SHAPES` = HeadsOval + QuarterHeads + HalfHeads, "stem-less heads deliberately left out" of the stem-based set. A NOTEHEAD_BLACK match is re-tested by `evalBlackAsVoid` (`minHoleWhiteRatio` 0.2 -> becomes NOTEHEAD_VOID). Whole heads (stem-less): `WholeHeadChecker.check` [S]: largest 8-connected ink blob in the head box + 0.75 interline margin taken from NO_STAFF image; rejected if it touches the window border (merged with slur etc.); trimmed rows <50% of max width; height 0.7..1.5 interline; width/height 1.35..2.2 (half head ~1.2); enclosed hole area >= 0.005*interline^2 ("a stem-less black head has none"). Comment: a head sitting on a staff line keeps stubs of the erased line above/below, trimming removes them. Ledgers are NOT mentioned in that class.
- Template: foreground weight 6, interior background 4, exterior-ring background 1 [D]. Grade from `Template.impactOf(dist)`; `maxDistanceLow` cut; best guess abandoned at `reallyBadDistance`. Pitch ties between same-x heads one step apart resolved by `pitchTieLoser` when grade difference <= `maxPitchTieGradeDiff` (0.02) (otherwise higher grade wins; both are Exclusions via OVERLAP IoU in SIG). Seed-based heads beat abscissa-based ones (`overlapSeed`, gradeMargin 0.1, minIouHeads 0.1).
- No ledger-specific template and no SIG support relation between head and ledger in the code read.

### A3. The reverse check — `sig/SigReducer.java` [S]
- `checkLedgers()` (called from `checkConsistencies()` after `checkHeads()`, before `checkStems()`): loop until nothing removed; for each staff ledger call `ledgerHasHeadOrLedger(staff, index, ledger, allHeads)`: "ledger has either a note head centered on it (or one step further) or another ledger just further". Box = ledger bounds grown vertically by one interline. Test 1: a ledger at `nextIndex = index + signum(index)` overlapping horizontally (xOverlap>0) -> keep. Test 2: a head intersecting the box with `getIntegerPitch()` == `Staff.getLedgerPitchPosition(index)` or that +signum(index) -> keep. Otherwise the ledger is removed. So an orphan ledger is deleted; heads are NOT deleted for lacking a ledger. A head two steps beyond a ledger does not validate it.
- `fixAllSharedLedgers` / `fixSharedLedger`: ledgers between two staves (grand staff) — column box between last line of upper and first line of lower staff +/- 0.33 interline; the best head (by grade) decides which staff owns the column: owner = staff vertically FARTHER from the best head (hmm: as reported by the reader of the file), head pitch reset (`setPitch(null)`) and ledgers of other staff purged; no head -> whole column of ledgers purged.

### A4. Known failures [inferred from docs, not an issue list]
No dedicated limitations section on the LEDGERS/HEADS pages [D]. Implied: missing intermediate ledger blocks all further ones; low-grade candidate stops the search outward; ledger decisions cannot use head evidence; ledger pixels erased (-1) in the distance table, so ink of a head overlapping a ledger is invisible to matching. I did NOT find or read Audiveris GitHub issues on ledgers [unread]. Handbook limitations page `/_pages/reference/limitations/` [unread].

## B. oemer (Python, BreezeWhite/oemer) — `oemer/notehead_extraction.py`, `gen_notes()` [S]
- Heads found by U-Net segmentation (notehead class) + morphology + bounding-box filters; staff-line positions come from the staff extraction; unit size = staff-space estimate.
- `gen_notes()` assigns `nn.staff_line_pos` ("doesn't equal pitch"; `NoteHead.pitch` left None). Staff chosen by `find_closest_staffs(cen_x, cen_y)`. Grid: `step = unit_size/2`; `pos_cen = [line.y_center for line in lines[::-1]]`, spaces inserted at midpoints, plus one extra half-step slot above and below (`[pos_cen[0]+step] + pos_cen + [pos_cen[-1]-step]`, 11 entries). `pos_idx = argmin(|pos_cen - cen_y|)`. Interior: `staff_line_pos = pos_idx`. Edge slots: `pos = round(diff/step)`; below -> `-pos`; above -> `pos + len(pos_cen) - 1`. I.e. beyond the staff the position is EXTRAPOLATED purely from head centre y divided by half a unit size and rounded. Note the code comments assume treble clef.
- Ledger lines: NO detection or use in this file [S]. Whether other oemer modules handle ledgers [unread].
- Failure case implied: errors in centre y or unit size accumulate linearly with distance beyond the staff; no ledger evidence to correct them; hollow heads/merged chords not specially treated.

## C. Literature
- MUSCIMA++ / muscima tools (Hajic & Pecina), `muscima/inference.py`, `PitchInferenceEngine.staffline_delta(notehead)` [S, first 100k of 111k chars]: ledger_line is its own annotated class, noteheads LINK (graph edges) to ledger_line objects and, from v1.0, to staffline/staffspace objects. Branch a: head linked to exactly one staffline/staffspace -> `delta = 5 - i` with stafflines sorted top-to-bottom (delta = steps from the middle line). Branch b: no staffline child but ledger_line children: `n_lls = count of ledger_line children`; `is_above_staff = notehead.top < staff.top`; `closest_ll` = ledger minimising (x.top - nh.top)^2 + (x.bottom - nh.bottom)^2; `_on_ledger_line` decided by vertical overlap of head and closest ledger, with partial overlaps decided by the dtop/dbottom ratio against `ON_STAFFLINE_RATIO_TRHESHOLD`; `delta = (2*n_lls - 1) + 5`, plus 1 if in a ledger SPACE rather than on the line; negated below the staff. So: 1 ledger on=6, space beyond=7; 2 ledgers on=8, beyond=9. Errors raised if no staffline AND no ledger child, or >1 staffline. Ties: right note of a tie copies left note's pitch. Ledger count comes from graph links annotated by hand (ground truth), so ledger-to-head linking, not detection, is the hard part — and is exactly the step our problem lacks.
- MUSCIMA++ paper (arXiv 1703.04824, via ar5iv) [P]: ledger_line is a class (6,847 instances); known mask issue: "the mask of empty noteheads that lie on a ledger line includes the part of the ledger line" (Sec. V-F). v0.9 had no staff objects, so pitch could not be inferred until staff relations were added in v1.0 [P/snippet]. The paper does not describe ledger-to-notehead linking itself.
- DeepScoresV2 (Tuggener et al. ICPR 2020) [snip]: 135 classes, "staff position of noteheads" given as ground truth (the dataset stores relative staff position per head); whether `ledgerLine` is a class and whether staff position derives from ledger counts — NOT verified. PDF was binary, not readable. (Class list in github.com/yvan674/obb_anns suggested.)
- Rebelo et al. 2012 survey, Fornes, Pacha, Rossant & Bloch 2007 EURASIP (10.1155/2007/81541): fetch failed (PDF binary / 503). Snippet only: Rossant & Bloch use fuzzy modelling of symbol classes and music writing rules and give pitch "considering position on the staff, clef, key signature and accidentals" [snip]. How they handle ledger lines: NOT verified. A snippet from a handwritten-notehead paper (Pacha/Hajic, arXiv 1708.01806) says ledger lines crossing noteheads complicate notehead detection [snip]. Munglinker (Pacha/Hajic/Calvo-Zaragoza 2018, ISMIR 175_Paper) not read [unread].
- Staff-line removal consequence (general): removal tools leave stubs on heads on lines; Audiveris WholeHeadChecker comment confirms stubs [S].

## D. Commercial/other
Nothing documented that I could open (SmartScore, PhotoScore, PlayScore, SharpEye, Gamera, OpenOMR) [unread]. homr (github.com/liebharc/homr) appeared in search; not read.

## E. Engraving conventions (from forum/doc quotes; Behind Bars itself NOT opened)
- Ledger lines are somewhat thicker than staff lines; spaced exactly as staff lines; must be clear enough to identify pitch at a glance (LilyPond essay, lilypond.org/doc/v2.25/Documentation/essay/ledger-lines [D]); engravers shorten a ledger to allow closer spacing with accidentals.
- Chord with a second (MuseScore issue quoting Behind Bars p.27) [snip]: notes further from the stem end than the adjacent pair take single-width ledger lines; ledgers for chords with a second were "too long" bug. Every full-size note on a ledger needs a full-size ledger; ledger lines long enough for all notes on that line or farther out because the line supports the one beyond (MuseScore forum) [snip].
- Colorado College engraving notes [snip]: with down stems the ledger above the highest "suspended" note is shorter; up stems shorten lowest ledger below the lowest suspended note (page itself returned 410, so not verified).
- NOT found with source: typical overhang values (staff spaces), stem-length-to-middle-line rule. Audiveris constants give a machine view: ledger length 1.0–1.5 (or 1.4–2.0 after a wide ledger) interline, thickness up to 3.25 staff-line thicknesses, vertical tolerance 0.35 interline, never longer than 20 interline [S].

## URLs
- https://audiveris.github.io/audiveris/_pages/explanation/steps/ledgers/
- https://audiveris.github.io/audiveris/_pages/explanation/steps/heads/
- https://github.com/Audiveris/audiveris/blob/development/app/src/main/java/org/audiveris/omr/sheet/ledger/LedgersBuilder.java
- .../sheet/ledger/LedgersFilter.java, LedgersPostAnalysis.java, LedgersStep.java (names only, listing seen)
- .../sheet/note/NoteHeadsBuilder.java, WholeHeadChecker.java, DistancesBuilder.java
- .../sig/inter/LedgerInter.java ; .../sig/SigReducer.java
- https://github.com/BreezeWhite/oemer/blob/main/oemer/notehead_extraction.py
- https://github.com/hajicj/muscima/blob/master/muscima/inference.py
- https://arxiv.org/abs/1703.04824 (MUSCIMA++)
- https://lilypond.org/doc/v2.25/Documentation/essay/ledger-lines
- https://musescore.org/en/node/22235 (403 to fetcher; snippet only)
- https://asp-eurasipjournals.springeropen.com/articles/10.1155/2007/81541 (not opened)
