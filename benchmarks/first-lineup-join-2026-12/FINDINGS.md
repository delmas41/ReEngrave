# 2.527 -- the part join survives one short system (STAGED, OMR_JOIN_BY_FIRST_LINEUP, OFF) -- lane report

CONVENTION ASSUMED (ours, NOT CONFIRMED): names printed once, on the first page, mean the same staves in the same order on every later
system until a system prints another lineup. WHAT WOULD FALSIFY IT: a later reduced system that drops staves without printing names.
The rule never joins such a system by position, because its count differs, so it is held out.

## Cause and process lesson
Cause: one staff the GATHER staff finder never found sent the whole movement to 395 parts. The staff is the cello-and-bass staff on
pdf p5, the lower system.

That one miss reached the whole file through two all-or-nothing gates:
- ADJUDICATE `adjudicate_part_partition` checks `_short_slots_rest_on_evidence` over the whole document;
- EXPORT's ordinal join needs every system to have one count.

So one short system without evidence threw away 387 slots already DECIDED (`full_lineup`/`named`) on the other 43 systems.

Process lesson: a gate over a document must fail per system. A fact decided on 43 systems is not undecided because the 44th lacks it.
The two abstentions below are the 2.521 lesson again: a reader asks a staff's own name instead of its part.

## Trace
(a) Where the join breaks, and what the other 43 systems had.
The partition verdict is `{join: ordinal, reason: slots_are_ordinals}` (deduced_anchor). The counts are {8, 9}, so EXPORT `build` has
`ordinal_ok=False` and takes the fragments branch for the whole document. The other 43 systems had:
- slot decided, the page-0 positions, on all 387 staves;
- clefs read off the mark (GGF GG GGAF) on 39 systems;
- bracket groups 000/11/2222 on all 43;
- key -2 (horns 0).

Why the two readers abstained on 42 of 44 systems:
- `group_symbol` `no_identity`: it asks only the staves' own Q.INSTRUMENT, and no later system prints a name. It is about brace vs
  keyboard bracket, not the join.
- `system_key` `no_staff_read_a_key`: `_concert` takes a witness only from a staff's own margin-label transposition. Nine staves did
  read a key, so the reason word is misleading.

Both read zero on Litolff and Brahms, because every system there prints at least the wind names.

(b) Why EVALUATE's slot decisions decided nothing. They did decide, on all 43 full systems. The failure is the consumer: export
accepted slot evidence only for the whole document at once. The p5/1 slots were abstained or narrowed, and its own "names" are
garbage, read from clefs and flats: 'Viola' via alias, 'Bassoon' via roster recovery.

(c) Which reader dropped the clean lowest staff on p5:
1. The shared GATHER `staff_detector.detect_staves` -> `_candidate_staff_rows`, the horizontal ink profile, needs one row with ink of
   at least MIN_LINE_LENGTH_FRAC x width (1356 px).
2. Page 5 is bowed: about -10 px across the page at the top, +20 px (viola) and about +27 px (cello) at the bottom.
3. Each cello line's ink spreads over many rows, each at most about 958 px long, below the threshold. The comb pass did not recover
   it (only `n_comb_staves_dropped_overlapping_strict: 12` recorded).
4. The same bow pushes the lower staves' left ends right, so that system's cell 0 starts at x=762, not about 278. Its clefs and keys
   fall in "the margin", which is why they are unread and the margin OCR reads them as names.
5. This is general to warped scans but one staff here. Reported, not built.

## The rule and its never
STAGED EXPORT `export._first_lineup_join` calls `identity.first_lineup_plan` (pure). It reads the staff's part through the existing
slot / instrument / clef / staff_group verdicts and adds no new way to ask. It acts only where the record's join is not `slot` and
the systems print different numbers of staves.
- A system with the full count takes the first page's lineup top to bottom. A staff whose clef, read off its own mark, contradicts
  the lineup is held out of that part for that system.
- A system one staff short is joined only where its bracket groups, read clefs and any names it prints fit the lineup with exactly
  one staff left out, one way. The report names the staff left out (`missing_slot`, `missing_name`).
- Every other system is held out. Its bars are written UNREAD (red) in every part, never as tacet silence, and counted:
  `unread_bar_marks.held_out_system`, in the balanced equality in both MusicXML and LilyPond.
- Held-out runs vote bar numbers only for systems no part covers.

Never:
- from position alone where the count differs;
- across a printed change of lineup (a system printing other names ends the join there; it and every later system are held out);
- a name the first page does not print: a part is named only by its own staves' reading, never the roster, so no Clarinet;
- changing a slot join (Litolff, Brahms);
- changing how other systems join because of a held-out system.

## Measure (re-export of saved records only; stages run: EXPORT (+ LilyPond engrave); record not re-adjudicated; no gather)
Mozart 40 i, record mozart40-barenreiter-mvt1-whole-20261214-third, OFF -> ON:
- parts: 395 -> 9 (join `fragments` -> `first_lineup`). Every part has 299 measures, the dossier's count.
- staves named: 11 names read -> 8 of 9 parts named: Flute, Oboe, Bassoon, Horn, Horn, [unnamed], Violin, Viola, Cello. Violino I
  is printed on p0 but not read in this whole-movement run (2.525: the 1- and 2-page runs read it). It stays unnamed, never filled
  from the roster.
- red bars: unread 32 -> 19 own + 89 held out = 108 written. The 89 are the 7 bars of p5/1 in 9 parts plus the bars of 4 viola
  staves held out.
- held out: 0 -> 12 staves:
  - p5/1, all 8 staves: why `no_fit`, no fit found. Its read clefs and brackets do not fit any one-left-out placement, because its
    clefs were mostly unread past the wrong left edge.
  - 4 viola staves (0/1, 4/1, 16/1, 20/0): `clef_contradicts_the_lineup`. The print shows alto on all four; we read bass. Our misread.
- notes written: 9672 -> 9404 (269 now `staff_not_identified`, the notes of held-out staves).
- LilyPond: OFF 2 pages, 197 bar-check failures -> ON 5 pages, 170. Pages 1-3 are aligned and named. Pages 4-5 drift after
  bar-check failures; the bar sums are wrong upstream of this lane.
- OFF is byte-identical to the base main f51e0b418 export (xml, ly, coverage).

Beethoven 5 Litolff (12-13 night) OFF vs ON: musicxml, ly and coverage byte-identical (12 parts, join slot).
Brahms 1 Breitkopf (12-13 night) OFF vs ON: musicxml, ly and coverage byte-identical (14 parts, join slot).

judged: the record is unchanged and the exported files of both plates are byte-identical OFF/ON. `judged score` and
`judged score-file` are therefore unchanged by construction. That is a computation, not a measurement, and I did not run them.
right->wrong = 0.

Fast tier, once, after merging origin/main 32a4878b9 (the merge touched none of the lane's three files):
13354 passed, 15 skipped, 6 xfailed (25m45s).
`flow_map --check` current. The flag rows are in both tables of docs/flags-2026-09.md.

Controls (tools/omr/tests/test_first_lineup_join_2_527.py, 9 tests): REAL verdict rows of this record for p0/0, p0/1, p5/1, p9/0 and
p9/1 (fixtures/first_lineup_join_2_527.json):
- OFF gives 44 fragments;
- ON: the page-9 full systems join to 9 slots with page-0 names;
- p5/1 is held out (`no_fit`) and its garbage names name nothing;
- the p0/1 viola misread is held out;
- held bars are written unread, never tacet;
- p9/0 with its real cello rows removed joins, saying missing Cello;
- p9/0 with Violin II removed fits two ways and is held out;
- with the page-0 names removed, nothing is named;
- a slot join returns None;
- a system two short is held out;
- a printed lineup change ends the join.

The Litolff p2 / Brahms p4 rows were NOT cut into the fixture. Their whole-movement OFF/ON byte-identity stands in for them.

## Landing test, line by line
- Mozart 9 parts: MET (395 -> 9).
- All 43 full systems named as page 0 names them: MET for 39 systems whole. The 4 systems with a viola misread join 8 of 9; the viola
  bars there are unread, not misjoined. Violino I is unnamed throughout because p0 did not read it. Seeded look (random.seed 2527) at
  12 full systems against the print: 3/1 4/0 6/0 6/1 9/1 12/0 14/1 15/0 16/1 18/1 20/1 21/0. All print 3 winds (bracket), 2 horns
  (brace), Vn I, Vn II, Va (alto), Vc/B (bass), the same order as page 0. My look, labelled mine; Sean has not judged it.
- The short system not guessed: MET. Held out `no_fit`, 7 bars unread in all 9 parts.
- Litolff and Brahms files identical: MET (byte-identical xml, ly, coverage).
- judged right->wrong 0: MET by construction (see above).
- Fast tier green: MET.

## For Sean (print only, nothing of ours drawn), in ~/Desktop/ReEngrave-manager-briefs/2026-12-14/2527-sheets/
- 1: 2527_sheet1_p5_lower_system_as_printed.png. pdf p5 lower system, whole width, as printed: 9 staves, the lowest one the staff we
  never found. The question: on this edition, do the staves without names always stand in page 0's order?
- 2: 2527_sheet2_engraved_first_page_ON.png. The engraved first page from the ON file.

## Branch
origin/lane-2.527 at 8d3ca616ae8ac83a51c37465ef4ac77ef85bcdd9:
- e49af9f76: code;
- 2.527 tests: controls, flag rows, data-flow;
- merge of origin/main.
Not landed, default not flipped, ROADMAP row not updated.

## Not run
- No gather.
- No re-adjudicate.
- `judged score` / `score-file` (unchanged by construction).
- The convention falsification on another publisher. I looked at Eulenburg Beethoven 6 and Simrock Brahms 4: both print names on
  every system, so this rule would never act there (its join is `slot`). That supports the rule's scope only, not the convention.
- No tiles.
- The staff-finder bow fix (c): reported, not built.
- The Litolff p2 / Brahms p4 row-level fixture.
