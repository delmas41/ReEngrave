# Ties and slurs: the study (ROADMAP 2.659)

Read-only. Written 2026-12-25 11:44 MST (from `date`). Tree: main at a1c1f8105 (no `tools/` change since e006d9744, the tree Probe CZ round 3 exported on).
Nothing in the repository was changed; no gather was run; no whole-movement record was loaded.

Every number is labelled: **[counted by me]**, **[ledger, checked]**, **[ledger, not checked]**. Every mechanism names its path (STAGED or LEGACY) and function.
Beside a value: **ink** (read from the mark's own ink) or **box** (answered from a detector box's centre, edge or size).

Sean's question (2026-12-25): *"What are we doing with arcs at the end of systems and multiple arcs tied to the same note? How can we make those work? ... Report the count of ties from the other agent to this one when it is done."*

CONVENTION ASSUMED / WHAT WOULD FALSIFY IT / NOT CONFIRMED: the full-size Litolff truth (pp 1,2,3,5,7,8,9) is CARRIED from the pocket edition and not approved by Sean. Every Litolff count below leans on it. A page of his own answers on the full-size plate would confirm or falsify them.

---

## The cause, in one paragraph

His two cases are one case on the page. At the end of a line Breitkopf prints, over each wind chord, two curves stacked above the top note (its tie, and a slur that goes on) and one below the bottom note (its tie) — Brahms bar 78 into 79, five staves at once. We read each of those curves ALONE: its staff by where it lies between the staves, its note by the nearest head, its partner on the next line only later, in the writer (EXPORT), one curve per note, with tie-or-slur decided there from two written pitches and a BOX height. Nothing in the reader ever holds "the curves that leave this chord" or "the curve that left line 1 and arrived on line 2" as one thing. Inside a line, the larger loss is not the curve at all: a tie is decided from the two notes' read places, so a note read one line or space off takes its tie with it.

---

## PART 1. Everything done on ties and slurs, against the tree

Full detail, 69 entries with commits, switches, who closed each: `/private/tmp/claude-501/s/939606582134/scratchpad/ties-study/history.md` (a helper's read; its measured numbers are all **[ledger, not checked]**). Its switch defaults were called from fresh python with every `OMR_*` unset (`called.txt` beside it); I re-called a sample myself **[counted by me]**: `where_ink_ends_enabled` False, `end_by_ink_enabled` False, `tie_follows_its_head_enabled` False; `chord_note_own_tie`, `edge_to_next_first_note`, `piece_at_system_edge`, `join_by_height`, `two_at_one_note`, `unread_kind_drawn`, `tie_or_slur_by_ink`, `far_tie_by_ledger_count`, `arc_seen_not_joined`, `arc_open_end`, `tie_carry`, `tie_carry_within_bar` all True. They agree with the helper's list (56 ON, 10 OFF).

| lane | set out to | live on main today | closed by |
|---|---|---|---|
| Sept: arc specialists, CV arcs, `OMR_ARC_RECLASS` (LEGACY) | find/kind arcs by a model or by shape | no (dead; RECLASS OFF) | ours |
| Sept: arc export, tie chain, chord tie per note, tie pairing (LEGACY `_paired_spans`, `_number_spans`; STAGED `_place_arcs`, `_pair_arcs`) | write arcs at all | yes: STAGED export still calls the LEGACY helpers | landed |
| 3.2b/3.2c `adjudicate_tie_pair` (STAGED) | pair ties in ADJUDICATE | yes, as "the old path": kept only where `paired_by_page_binding` | ours |
| 2.54 adjacency / whole-bar refusal | a tie joins neighbours | yes | Sean's rule 10-01 |
| 2.60 a "tie" box that is a staff line | refuse it | yes (row says "not merged": the tree says merged) | ours |
| 2.75 tie vs slur by his rule | same pitch, adjacent = tie | yes | Sean 10-09/10 |
| 2.160/2.164 tie tails boxed as heads | stop false heads | yes | landed |
| 2.166 arcs once per system (`gather_system_arcs`) | one read per system | yes, still runs beside the page reader | landed |
| 2.223 page-wide binder (`arc_claim.bind_end`, `_page_binding`) | bind ends to notes page-wide | yes | landed |
| 2.240 cells are views | arcs take their end notes' staff | yes | landed |
| 2.250/2.252 binder reads the end note's pitch; fused dyads | fewer ties as slurs | yes | landed |
| 2.271 arcs across systems (`_across_system_spans`) | join the two pieces at EXPORT | yes (2 switches `OMR_ARC_ACROSS_SYSTEMS`, `OMR_ARC_CLOSEST_HEAD` read OFF; the join runs through later switches) | row still "in flight" |
| 2.274 arcs from page ink (`page_arcs.gather_page_arcs`) | trace curves from ink | yes: the reader of record | landed |
| 2.281 continues in another curve | one arc in two pieces inside a line | yes (a refusal reason) | landed |
| 2.305 / 2.310 page arc reader stands alone; "ends where its ink ends" | binder of record `page_arc_bind.closest_binder` | yes | Sean 11-15 wording |
| 2.338 end by ink (`OMR_ARC_END_BY_INK`) | re-bind every end by ink | OFF | ours |
| 2.343 tie to an unwritten note is marked | red words | yes | landed |
| 2.344 same notes = tie, sign or not (sounding pitch) | kind by sounding pitch | yes; no ROADMAP row; the sounding reading is OURS | Sean 11-24 in part |
| 2.358 / 2.369 r1-r7 join to read notes; printed-not-written | more bound ends | partly (r4 dead) | no Sean landing line |
| 2.422 piece at a system edge | a run-off piece is an edge | yes | landed |
| 2.424 / 2.425 / 2.429 end touches note; stacked at a break; tip along a line | three end rules | no (commits not on main) | ours |
| 2.460 equal steps one position; 2.465 other voice not between | two kind/end rules | yes | manager landings |
| 2.474 each chord note its own tie (`_chord_note_own_ties`) | twin tie in 2-note chords | yes; landed after +1 of +12 on "Land all 3" | Sean |
| 2.536 one EXPORT reader `_arc_reading`; step 2 tie follows head | one place that says tie/slur | step 1 yes; step 2 OFF | ours |
| 2.544, 2.586, 2.591, traces 2.484-2.512 | voice, barline rule, tie names its note | no | ours |
| 2.593 r5-r8 kind following a guessed head | no tie broken on a first guess | yes | landed |
| 2.594 nothing dropped without a trace | open arcs marked | yes | manager landing |
| 2.595 r1-r10 | make them land: unread kind drawn (r3), edge to next first note (r4), slur over its own tie marked (r5), stem-to-stem marked (r7), stacked tie+slur (way 2b) | yes, except `OMR_ARC_END_WHERE_ITS_INK_ENDS` held OFF (8 wrong for 4 right) | manager; the hold is ours |
| 2.608 open slur end from the arc's line | fill open ends | yes | landed |
| 2.611 tie carries accidental inside a bar | carry | yes | Sean 12-22 |
| 2.620 Breitkopf slurs traced | a rule | no (2 invented, 3 wrong) | ours |
| 2.621 seen and not joined is drawn blue | dashed blue curve | yes | Sean 12-22 |
| 2.637 ties and slurs judged by ink | settle BOUND runs by ink; silent ink keeps the box answer | yes; no Sean reply on the silent case (DECISIONS:45) | ours, told to him |
| 2.651 far tie by ledger count | tie between far heads | yes | landed |
| 2.655 Part D, the old path | count what it still writes | old path still on | ours |
| Probe CZ r1-r3 (2.657) | sort 760 silent marks; count the break join | "not a lane" | ours |

Contradictions between ledgers and the tree (13), things tried and failed (25), and what was closed on our say alone: lists 2, 3, 4 of `history.md`. The ones this study leans on: 2.425 (stacked arcs at a break, "2 cases") and Probe CZ r3 ("the join gains 5, not a lane") were both sized on the page SAMPLE, where the partner page is missing; see Part 3.

---

## PART 2. How an arc is read today

All STAGED unless named LEGACY.

**GATHER.** `page_arcs.gather_page_arcs` / `read_runs` trace curves from the page raster: points, two ends, tips — **ink**. Claims `arc_trace`. The older `arcs_system.gather_system_arcs` and the detector's arc boxes still run and act as "witnesses" (**box**). A run's home staff: its witness box's owner, else the staff nearest the run (**box / position between staves, not the note at its end**).

**ADJUDICATE, end binding.** `ownership.adjudicate_page_arc_binding` gives one verdict per page; per run `page_arc_bind.closest_binder` -> `arc_claim.bind_end` / `_bind_end_by_rule`. The end point is **ink**; the heads it is measured against are **box** centres (`cx`, `cy`) and box extents. Refusals, as a musician would say them:

- `system_edge`: no note of the staff lies beyond this end; the curve runs off the line.
- `continues_in_another_curve`: another curve begins nearer this end than any note, so the curve is taken to go on in that one.
- `two_columns_at_end`: two successive notes stand equally near the end (within half a space, our number).
- `end_far_beyond_head`: the end stands more than two spaces above or below the head (our number, measured to the head **box** centre), and its ink reaches neither stem nor head.
- `head_on_the_arcs_far_side`: the nearest note is on the wrong side of the curve by more than two spaces.
- `nearer_note_on_another_staff`; `unread_ink_at_end` (unread ink where a note could stand); `one_head_both_ends`.
- `chord_end_equidistant`, `chord_member_unclear`, `chord_end_side_unread`: which note of the chord. Two-note chord: the curve's side picks the outer note. Three or more: only by the end's own height within 1.2 spaces.
- `far_note_after_own_line`, `no_stretch_of_ink`, `no_ends`, `staff_ink_vs_owner`.

**ADJUDICATE, tie or slur.** `ownership._page_binding`: from the two bound heads' READ places and how level their centres are (local positions; **box** where no ink place was read). Same place = tie; two places = slur. Refusals: `step_conflict` (the heads look level but were read a line or space apart, or the reverse), `step_between` (two places read, heights not shown to be two), `step_unread`, `same_pitch_heads_between`, `same_pitch_accidental_unknown`, `same_pitch_awaits_sounding`. The code says it outright (ownership.py:3845): "The binder does not move a pitch to make a tie ... it refuses the slur." Then `_chord_note_own_ties` (2.474, two-note chords only; never a second tie on a pair), `_open_ends_after_all` (2.608), `_stacked_tie_and_slur` (2.595: exactly two curves on one pair, nearer = tie), `_ties_and_slurs_judged_by_ink` (2.637: bound runs only).

**The old path** still runs beside it: `adjudicate_arc_owner`, `adjudicate_arc_kind`, `adjudicate_tie_pair` on detector boxes (**box**). EXPORT keeps an old tie only where its reason is `paired_by_page_binding` and its box was not replaced. 2.655 r2 Part D **[ledger, not checked]**: it still writes 23 right ties and 16 right slurs the page pass misses (2 ties, 11 slurs wrong).

**EXPORT.** `_arc_reading` builds ties keyed (start head, stop head) and slurs; `_place_arcs` writes nothing with the page pass on; `_pair_arcs` writes ties as per-head flags and slurs numbered by LEGACY `_number_spans` (6 numbers); `_draw_seen_not_joined` draws the dashed blue curve; `_mark_half_written_arcs` the red words; `_record_tie_spans` carries the accidental. Order and start/stop come from head **box** x-centres. LilyPond twin (`lilypond.py` + LEGACY `_lily_event`): chord-level `~` only, `\=N(` slurs, one colour per event. Detail: `/private/tmp/claude-501/s/939606582134/scratchpad/ties-study/export_onearc.md` (helper's read; I verified the parts quoted below).

### (a) An arc at the end of a system: every path

1. The leaving piece must be bound to its own note AND be `system_edge` at the other end. If its own note is refused, the piece is never an edge (`adjudicate_page_arc_binding`: edge fields set only when the other end has a head; `plan_of` lists only runs with `edge`). **[counted by me]** leaving pieces whose own note was not bound: Brahms sample 10 of 31, Litolff 4 of 31, Novello 2 of 11.
2. EXPORT `_across_system_spans` pairs right-edge pieces of run r with left-edge pieces of run r+1 inside one part: one-and-one, or `pair_by_height`. Edge witness: the piece's end within 4 spaces of the last CELL's right edge (**box**).
3. `_join_one_pair`: refuses if the two notes are in two voices, or either note is already taken (ONE shared `taken` set per part: one cross-break curve per note). Tie only if adjacent, equal written pitch, and equal ROUNDED place from `Q.NOTEHEAD_STAFF_POSITION` — the **box** place (export.py:6631; verified by me), although the written pitch may have come from the ink place. Otherwise it writes a PLAIN slur (export.py:6211).
4. A leaving piece with no pickup: `_edge_to_next_first_note` -> `page_arc_bind.edge_to_first_note`: plain tie if the next line's first note has the same place and pitch; else a dashed red "tie or slur unread". Refusals: `no_next_system`, `partner_page_not_in_record`, `not_the_last_note`, `no_first_note`, `first_note_not_in_first_bar`, `rest_before_first_note`, `place_unknown`, `chord_member_by_height_unclear`, `pickup_unpaired_there`, `end_already_spanned`, `two_voices`.
5. The joined arc exists only in the written file. The record never holds it; ADJUDICATE, EVALUATE and INFER never see it; the accidental carry does not run on it **[helper's reading, not checked]**.

### (b) Several arcs on one note: every one-arc limit

Binder: a stacked neighbour reads as `continues_in_another_curve` or `two_columns_at_end`; the chord rule covers two-note chords with one curve above and one below; "never a second tie where one arc's ink is printed" (ownership.py:7784); the stacked rule needs exactly two curves on one PAIR of bound notes (so not at a line end, where there is no pair yet).
Export and LilyPond (17 limits, `export_onearc.md`; the ones that bite here): one cross-break curve per note (`taken`); a slur join refused if either note already starts or ends any slur; a tie and a slur on the same two notes across a break become one; a second slur refused on a chord that already carries one vanishes uncounted; LEGACY slur numbers are freed by head-box x; LilyPond ties whole chords only.
Handled right today: a tie and a slur on one note INSIDE a line when the binder delivers both; one `<tied>` per head in a chord; chains; a slur stopping and another starting on a single note.
2.595 changed: unread kind drawn dashed; edge to next first note; a slur over its own tie marked; the stacked rule. It did not touch the per-note limits above.

---

## PART 3. The losses, counted by cause

Source **[counted by me]**: `bar_truth.score_file` on main's written files from Probe CZ3's saved records (`probe-CZ3/ex`, `ex2`), every tie of his truth classified from his own bar text; script `/private/tmp/claude-501/s/939606582134/scratchpad/ties-study/tcount.py`, output `tcount.json`; causes joined to the binder's capture by `tcause.py` -> `tcause.json`. Scorer limit: a tie on a note written at a wrong pitch is counted "unread" whether or not the file ties it.

### Ties

| | Brahms pp 1, 4 (his truth) | Litolff full size, 7 pages (carried truth) |
|---|---|---|
| his ties | 187 | 505 |
| right | 162 | 406 |
| not tied / drawn blue / on a lost note | 13 / 3 / 9 | 60 / 6 / 33 |
| ties written where he has none | 1 | 2 |

By first cause, the 25 and 99 not right:

| first cause | Brahms | Litolff |
|---|---|---|
| the NOTE (missing, a rest, one line or space off, its accidental, a chord note missing) | 9 | 56 |
| end of the page, next page not in the sample | 10 | 14 |
| no curve traced at the note | 1 | 9 |
| curve bound, tie-or-slur refused or called a slur (`step_conflict`, `step_between`, `step_unread`, accidental unknown, slur) | 1 | 8 |
| an end refused (`end_far_beyond_head` 4, `continues_in_another_curve` 2, `two_columns` 1, `unread_ink` 1, `chord_end_equidistant` 1) | 0 | 9 |
| binder wrote the tie, the file has none (EXPORT) | 2 | 1 |
| only curves ending at the note / at a line end | 2 | 2 |

What hangs under "the NOTE" on Litolff (54 inside a line): in 13 the tie IS bound and written, on a note of the wrong pitch; in about 24 the curve is bound to both notes and then called a slur (7) or refused as `step_conflict` / `step_between` / `step_unread` because the two notes were read at two places; about 11 are end refusals; 6 lack a curve. So **the single largest tie cause is that tie-or-slur is decided from the two notes' read places**: about 30 of his Litolff ties, 41 refused runs on those pages. Sean named this on 2026-12-21 (DECISIONS:120-121); "how the kind is told when one end is a step off" is still NOT DECIDED there.

### His two cases, both ways (ties)

| situation | Brahms right / all | Litolff right / all |
|---|---|---|
| over a barline inside a line | 83 / 89 | 404 / 486 |
| inside a bar | 74 / 82 | 0 / 0 |
| line end, next line on the same page | 5 / 6 | 2 / 4 |
| line end, last line of the page (sample: partner missing) | 0 / 10 | 0 / 15 |
| the same 25 page-end ties in the 12-23 whole-movement files (partner present) | 5 / 10 | 7 / 15 |
| note in a chord (all its notes tied) | 44 / 52 | 264 / 347 |
| single note | 118 / 135 | 142 / 158 |
| in a chain of ties | 19 / 22 | 255 / 315 |
| a slur starts or stops on one of the tie's notes | 69 / 78 | 6 / 6 |

Line ends with the partner present: 19 right of 35 (54%), against 92% (Brahms) and 83% (Litolff) inside a line. Of the 16 lost, 12 are the tie's own, 4 hang on a note. The whole-movement files are the 20261223-night re-gather's written files (tree 5a6ab8846, before 2.637 and 2.651): `/Users/seanjohnson/Desktop/ReEngrave-measure-raw-1223/report/truth/new/fs.whole.off.musicxml`, `.../report/brahms/truth/new/whole.musicxml`, scores `score.new.pN.json` beside them. I read the written files and scores only.

What I saw on the page and in those files, case by case **[looked at by me]**:

- Brahms 78 -> 79 (page turn), Flutes, Clarinets, Bassoons: a two-note chord; above the top note two stacked curves (tie, and a slur going on), below the bottom note one (tie). Oboes and Viola: one note, tie and slur stacked. Written: the bottom ties of Clarinets and Bassoons and the Oboe tie; every top-note tie lost; Viola nothing; Flutes nothing.
  - Viola, Flutes: both curves bound to the one note, two edge pieces from one head -> nothing written, red words (one curve per note at a break).
  - Bassoons: both upper curves given to the CLARINET staff (they lie under its cell) -> `head_on_the_arcs_far_side`; an Oboe curve given to the Flute staff -> `nearer_note_on_another_staff`.
  - Clarinets: the nearer curve's traced end runs down the stem -> refused by 0.02 of a space; the outer curve was not traced at all.
  - Flutes: two voices ("a 2") on one page, one chord on the next -> refused.
- Litolff 48 -> 49 (page turn), five wind chords, both notes tied: Flutes F6 -> F6 written as a PLAIN SLUR and D6 -> D6 dashed red, though the file has the same pitch on both sides (the box place differs from the ink place the pitch was written from); Bassoons D3 right, B2 dashed red (next page's note read B sharp); Clarinets both right; Oboes and Horns hang on notes.

Whole-movement counters, 12-23 export logs **[ledger, not checked]**: Litolff 16 pages, 85 edge pieces, 26 ties + 10 slurs joined, 8 ties + 4 unread by edge-to-first-note, about 23 pieces refused; Brahms 27 pages, 329 edge pieces, 74 ties + 29 slurs joined, 16 + 4, about 110 refused (ambiguous 34, two voices 12, end inside its run 12, pickup unpaired there 18, first note not in first bar 12, not the last note 7, no first note 7). Pieces whose own note was never bound are not in these counts.

### Slurs

| | Brahms | Litolff |
|---|---|---|
| his slurs (paired in his truth) | 115 | 115 |
| right | 86 | 73 |
| drawn blue, kind open | 12 | 19 |
| not written | 7 | 12 |
| an end on another note | 10 | 11 |
| written where he has none (plain / blue) | 5 / 2 | 15 / 12 |
| his truth cannot pair (page or answer ends) | 17 | 1 |

First cause of the blue and the missing (50): the note 6; the slur's own 44. Joined to the binder (coarse: unwritten curves starting in the slur's bar on its staff): `two_columns_at_end` in 11 of 19 Brahms and 12 of 31 Litolff; `end_far_beyond_head` 5 and 5; `step_conflict` 6 (Litolff); no unwritten curve found 3 and 6. Both ways: a slur alone, Brahms 26 right of 34, Litolff 57 of 86; a slur with a tie on one of its end notes, Brahms 60 of 76; **two slurs starting or stopping on the same beat of one staff, Brahms 3 right of 12**, Litolff 15 of 24. The Brahms Flute and Bassoon bars 11-12 (sheet 3) are the type: two players in thirds, a slur over, a slur under, and ties between the heads.

### The count from Probe CZ round 3, checked

Barline inside a line, Brahms 125 right / 12 wrong / 0 lost and Litolff 457 / 29 / 7: **[ledger, not checked]** — CZ counted curves the layers account calls silent; my per-tie count is the table above and is not the same population. Line break with the next line in the record: Brahms 4 right / 0 lost **[ledger, checked: his truth has 6, 5 right; the Bassoon bar 14 E4 tie is not written and CZ did not count it]**; Litolff 2 right / 1 wrong **[checked, agrees; one more hangs on a note]**. Next line not in the record: Brahms 10 **[checked, agrees]**, Litolff 12 **[checked: 15 by his truth, 3 of them on a lost note]**, Novello 6 **[not checked, no truth]**. "The join gains 5, not a lane" **[checked and qualified]**: true of the sample, where 25 of 35 line-end ties have no partner page; with the partner present half are still lost.

### Cross-page data

Consecutive pages in saved gathers: only page 0 -> 1 on both plates, Litolff 7 -> 8, Novello 4 -> 5 (`probe-CZ3/cap/*.json`); six joins were made at 0 -> 1 and none can be judged (no truth on page 0). The 12-23 whole-movement written files do hold the answer for his pages, on an older tree. What would measure it on today's tree: an export-only re-run of the 12-23 after-INFER results if they were kept (I found records, not pickles), or three small gathers of consecutive truth pages (Brahms 1-2, 4-5; Litolff 1-2-3, 7-8-9).

---

## PART 4. How to make the two cases work

**Step 1. One curve across a break is made one curve in ADJUDICATE, from ink.**
Rule: *A curve that leaves the last note of a line and a curve that arrives at the first note of the same instrument's next line are one curve. Where several leave one chord they are matched to the arriving curves in order, from the notes outward. If the two notes stand on the same line or space it is a tie and the second note has the first note's pitch; if not, it is a slur.* Never: across a rest or a note in between; to another instrument's staff; a tie where the two places differ; a plain slur where either place is unread (that is a blue curve); anything plain where the next line was not read.
Owned by: page-facts 208-212 (one arc in two pieces, staves matched by instrument, Sean 11-13 "Correct"), 200 (the nearer is the tie), 214 (same pitch and place = tie), 215 (the tie carries the accidental).
Stage: ADJUDICATE; it FOLLOWS, so plain; blue only where a place is guessed.
Values: both places from the heads' ink place (`Q.NOTEHEAD_STAFF_POSITION_INK`), never the box; the leaving piece's staff from the note its ink starts at.
Data model: the page binding's run gains a partner (page, run) and the pair is one arc between two notes; a note end holds a LIST of arcs.
Replaces (retire as it lands): EXPORT `_across_system_spans`, `_join_one_pair`, `_edge_to_next_first_note`, `_with_across_system_joins`; `page_arc_bind.edge_to_first_note`. Export only writes.
Probe: line-end ties on his pages with the partner present, 19 right and 16 lost (35) **[counted by me]** plus the slurs; dry run on consecutive-page gathers; reads X, changes 0 right, invents 0. Expected size per movement: the refused pieces above (about 23 Litolff, about 110 Brahms) plus the unbound leaving pieces — an upper bound, not a promise.

**Step 2. The curves at one note are read together, from the note outward.**
Rule: *At a note or chord, on each side, the curve nearest the heads is the outer note's own (its tie if it reaches the same pitch); a curve between the heads belongs to the note it stands beside; a farther curve on that side is a slur or the other player's.* Never: two ties from one note on one side; a curve given to another staff while a note of its own stands at its end; the second curve dropped because the first took the note.
Owned by: page-facts 200, 213, 217-218; the chord sentence itself is OURS (never said by Sean).
Replaces: the stacked-neighbour uses of `continues_in_another_curve` and `two_columns_at_end`, `_chord_note_own_ties`, `_stacked_tie_and_slur`, and export limits on one slur per note end.
Size: unknown until a dry run. The population is the end refusals on his pages (`two_columns` 39, `continues` 24, `end_far_beyond_head` 42 **[counted by me]**) and Brahms's 9 lost of 12 two-slur beats. Earlier narrow tries failed (2.474 +1 of +12; 2.425; 2.594 r4), so this needs its probe before any build. I did not dry-run it.

**Step 3. Tie or slur when one note was read a line or space off.** Waits on Sean (question 1). Size about 30 of his Litolff ties.

**Not to do.** Another reach-number round on single ends (2.338, 2.424, 2.429 and the ink-end switch all failed); kind from the side ("way too simple and strict", Sean 12-12); a patch to the export `taken` set; a new reader beside the old path; counting tie losses that hang on a note as arc work (65 here).

---

## PART 5. What only Sean can answer

1. (DECISIONS:121, open.) Two notes joined by a short curve over a barline, heads level, but we read one of them a line or space off. Write: (a) the tie, and move the second note to the first note's pitch, both blue; (b) the curve in blue with its kind open (today); (c) nothing.
2. (Never asked as a rule; sheet 3.) For each boxed slur: on which note does it start and on which does it end?
3. (Three wordings on file: "the bottom", "closer to the staff", "nearer the noteheads".) Of two stacked curves, which is the tie: the one nearer the note heads, or the one nearer the staff? They differ when the notes stand above the staff with the curves below.

Not asked, no case found on his pages: fewer curves than chord notes; one curve over three held notes.

Rules of ours standing where he said nothing, and page facts that disagree with DECISIONS (listed, no winner picked): `/private/tmp/claude-501/s/939606582134/scratchpad/ties-study/rulings.md` sections B1-B3. The ones that touch this proposal: the reach numbers 2.0, 1.6, 0.5, 1.2 against his "no reach number" (DECISIONS:532); the chord sentence; the 10-09 chord rule still cited at `arc_claim.py:481` and absent from page-facts; page-facts 208 "second piece" against 2.595 r4 writing a plain tie with no second piece traced.

Sheets (prepared, not sent; key apart in `sheets_key.json`):
- `/private/tmp/claude-501/s/939606582134/scratchpad/ties-study/sheet1_curves_at_the_end_of_a_line.png` — six line ends, both pieces.
- `/private/tmp/claude-501/s/939606582134/scratchpad/ties-study/sheet2_ties_in_chords_and_under_slurs.png` — twelve lost ties: chords, chains, deep cups.
- `/private/tmp/claude-501/s/939606582134/scratchpad/ties-study/sheet3_slur_ends.png` — twelve slurs for question 2.

## Not verified

- The Litolff truth is carried, not his.
- Not every counted loss was looked at on the page: I looked at the six line ends of sheet 1, the twelve ties of sheet 2 and six Brahms tiles of sheet 3. The six Litolff tiles of sheet 3 were rebuilt and not looked at again.
- The slur causes are a coarse join (bar and staff), not curve by curve.
- The whole-movement results are from tree 5a6ab8846, not today's.
- The helper files (`history.md`, `rulings.md`, `export_onearc.md`) beyond the points marked verified.
- Step 1 and step 2 have no dry run.
