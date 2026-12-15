# Lane 2.550: a dynamic belongs to the note it stands at (STAGED ADJUDICATE + EXPORT)

Flag: **`OMR_DYNAMIC_AT_ITS_NOTE`**, default OFF (named in `docs/flags-2026-09.md`). Branch `lane-2.550`.

## Cause and process lesson (first)

CAUSE (STAGED). `adjudicate_dynamic` spells the letters each bar's crop holds, and `export._place_directions` writes every READ dynamic word in the cell its verdict was filed on, at the head of the bar. A dynamic printed across a barline is therefore two pieces in two bars: `pp` came out `p` in bar 20 and `p` in bar 21; the `f` of "p cresc. f" was written in bar 18 (a second time, inside the marking) and in bar 19. The staff-level `dynamic_anchor` (STAGED ADJUDICATE, 2.4x) already joined touching halves and found the note each mark stands at; `flow_map` lists it FILED-BUT-NEVER-READ and export never read it.

PROCESS LESSON. A value filed and read by nobody is the recurring bug class (here: the right answer existed since 2026-10-09). Two further lessons from this lane's measure: (1) moving a mark that is already WRONG from one bar to another turns "absent, right" into "extra, wrong" on Sean's bars, so a relocation rule is only as good as the rule that says the mark is real (the two right->wrong my first build made were both already-wrong marks); (2) the brief's class (b), "a letter box on a word / player number / rehearsal letter is not a dynamic", is about 13 marks on the record, not the 30 the first look suggested.

## Step 0 (no code; saved night records: Litolff, Brahms 12-13, Mozart 12-14, Tchaikovsky 12-15)

| movement | dynamics written (plain+open) | anchor marks | anchor bar differs from written bar | touching pieces that are ONE dynamic (`ff`, `pp`) |
|---|---|---|---|---|
| Tchaikovsky | 240+7 | 249 | 11 | 0 (one `fp` pair is two dynamics, gap 1.0 sp) |
| Mozart | 155+6 | 162 | 6 | 0 |
| Litolff | 490+31 | 520 | 22 | 1 |
| Brahms | 967+63 | 1034 | 58 | 19 (one `fp`, 0.28 sp, is two) |

(a) = 97 moved + 21 pieces = well over the 40 line, so the lane went on. Print vs record: I looked at 10 of the 97 moves (6 real dynamics moving to the next bar; 3 are letters of words: the `p` of "sempre", the "a" of "a poco a poco", the "c" of "cresc.", read as dynamics; 1 uncertain) and 10 of the 21 pieces (all 10 are one `f`/`ff`/`pp` printed at the barline, written as two letters in two bars).

(b) box-level overlaps in the record: dynamic letter box at least 30% inside an OCR word box 108 (Brahms 96, Litolff 11, Tchaikovsky 1, Mozart 0); inside a note's flag box 7; `ornamentTrill` boxes 29 (Brahms 24, 10 on words such as "dim", "espr."). On the print, 40 of the 108 word-box overlaps (10 + a seeded 30): 5 are a letter OF a word (the `p` of "più", the `p` of "pesante", "dim", "poco a poco"); 35 are real dynamics standing next to a word (`p cresc.`, `pp sempre`, `f legato`). That is about 13 of 108 (12%, wide interval), under the 15 the brief set. Flag boxes: about 3 false of 7. So (b) holds under 15 as a clean class and was NOT built.

## What was built (behind the flag; default OFF changes nothing)

1. ADJUDICATE `adjudicate_dynamic_anchor`: two touching single letters that spell a dynamic (`f`+`f`, `p`+`p`) in adjacent bars, gap within 0.25 spaces, join into ONE mark (the existing halves rule joined only halves of one letter). A mark a barline cut is anchored to the first note column at or right of the cut. It also files the cells and words it joined (`sources`) and whether its own bar holds a note.
2. EXPORT `_relocate_dynamics_to_their_notes` (called in `_place_directions` before the word/marking placers): for a joined mark, takes its words out of the bars that spelled them and writes ONE at the note's bar. Also `_place_markings`: a marking (`p cresc. f`) loses a dynamic copy that is written at its note one bar later (the Litolff Timpani case).
3. Moving a plain one-piece mark to its anchor's bar is built but OFF (`export.MOVE_ONE_PIECE_DYNAMICS = False`; see the measure).

NEVER: a mark that is not spelled; a guess (blue) is touched; a dynamic the text reader read inside one word (`p cresc.` read together) stays with it; a plain one-piece mark stays in the bar that read it; a word is never invented (an entry the bar did not write is not moved); never another staff's note.

## Controls (each can fail; real rows)

- `tools/omr/tests/data_dynamic_at_its_note_2_550.json.gz`: real letter and head rows of Brahms p1 sys 1 staff 8 (the `pp`) and Litolff p2 sys 0 staff 3 (the `f`). ON gives one `pp` in the bar right of the barline; OFF keeps two `p`. Controls: letters apart, a `pf` union that is no dynamic, the same bar, a bar with no note; the one-piece move that is switched off; a marking whose dynamic is not written at its note keeps it.
- 23 tests in `test_dynamic_at_its_note_2_550.py` pass; `test_staged_dynamic_anchor_2026_10_09.py` and the neighbours pass (see "tests").
- First build moved plain one-piece marks too: it FAILED the bar-truth control (right->wrong 2 on Brahms p1, both already-wrong marks), which is why that part is off.

## The measure (saved slices, ADJUDICATE..EXPORT replayed, traced, OFF vs ON; the slice replay of 2.5xx `lane_report` arms)

Dynamics written, OFF -> ON: Litolff pages 2,3: 118 -> 116 (2 removed: the doubled `f` of Bassoon 18 and Timpani 18; 0 added, 0 moved, 1 joined mark). Brahms page 1: 66 -> 65 (`p`,`p` -> one `pp`: 1 removed, 1 joined, 0 moved).

`bar_truth compare` (Sean's answered bars): Litolff p2,p3 mark:dynamic wrong->right 1, right->wrong 0, unwritten->wrong 0. Brahms p1 mark:dynamic wrong->right 2 (the Violin I `pp`: the extra `p` in bar 20 gone, bar 21 `p` became `pp`), right->wrong 0. Every other kind 0 / 0. `BAR TRUTH CHECK` green on both. `judged score-file` (Litolff and Brahms): RIGHT -> WRONG 0, other changes 0.

## Landing test, line by line

- G3's 4 right: Brahms Violin I `pp` in bar 21 and no `p` in 20: right (2 of the 4). Litolff Bassoon 18 and Timpani 18: the `f` is no longer written in 18 and is written once in 19: right in the file (2 of the 4; `bar_truth` scores 1 wrong->right on these two plates, so one of them is not a swept answer). MET in the file.
- At least 4 of G2's 6 no longer written: NOT MET. G2 is class (b); it was not built (about 13 on the record). Not touched.
- Dynamics right on his pages not down: not down (right->wrong 0).
- Nothing right->wrong: 0 on both plates, `judged score-file` 0.
- Seeded 12 moved dynamics on unchecked pages, 11 right: NOT MET as worded, because plain moves are off. The joined marks: 10 of the 21 whole-movement pieces checked on the print, all 10 one dynamic written at the right bar by the cut rule. The 10 plain moves checked: 6 right, 3 are letters of words, 1 uncertain, below the line, which is why they are off.

## Not run

No whole-movement re-adjudicate or export (the Brahms record needs about 20 GB; the machine was at load 15-20 with other lanes); the claim is on Sean's three pages through the saved slices, the 4 movements' counts are from the saved night records. `python3 -m tools.omr.staged.check`: TOTAL open=246 (was 247 at the brief; not risen). Tests: 23 own + 243 across the dynamic, anchor, marking and flag-doc files (`-m "not slow"`) pass. No tiles went to Sean (no new question: his existing answers and the labelled pages settle it).

What a next lane needs: (1) class (b) at 13 is under the bar; the 3 words that survive the existing word-letter rule (`OMR_WORD_LETTER_NOT_DYNAMIC`) are OCR boxes truncated mid-word ("poco a p"); (2) plain moves need the mark's owner first: the `p` hanging between two staves that belongs to the lower staff (Clarinet bar 13 -> 14) and a `pp` whose first letter is read as `f` (Flute bars 20/21) are what an anchor move punished.
