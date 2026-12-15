# 2.553 -- THE SECOND READ: built OFF (`OMR_SECOND_READ`); the page read twice, what the two reads write differently written blue as the first read has it (STAGED)

Branch `lane-2.553` (from origin/main 8f6de8386), code and measure at c7ba77df2 (this FINDINGS is the commit after it). Nothing landed, no default flipped.

## Cause, and the process lesson
CAUSE (2.535, not re-measured): a reading that changes when the cell grid moves one pixel rests on a detector box the network barely holds;
those readings are wrong about ten times as often as steady ones. The cheap forms do not carry it (2.543, 2.546); only a whole second read
does, so that is what was built: `pipeline.run_staged` run a second time inside a nudged cell grid, both WRITTEN files compared by place.
WHAT THIS LANE ADDS TO THAT: the signal is measured on ITEMS (a pitch, a tie, a dynamic), but what the file can colour is a NOTE. Marking a
note blue because its tie or pitch differs also turns that note's right items blue (its value, its other marks). On Sean's three pages
that collateral is most of the cost: 206 right items turn blue for 55 wrong ones, and 73 + 20 of the 206 are right VALUES on notes marked
for something else. And 42 of the 100 hidden wrong things are kinds the note colour cannot show (dynamics 16, slurs 16, staccato 7, trill 2,
word 1): the second read SEES many of them differ, but their own writers (dynamics placing, the arc / tie writer) are fenced to other lanes
today, so they are counted, not coloured.
PROCESS LESSON: a rate measured per item does not transfer to a mark drawn per note: price a marking rule on what the reader of the file
will SEE (the coloured note and everything on it), not on the item that tripped it. 2.535's "x-1 catches 37 of 100 hidden" is 23 once the
mark is a note colour and only the kinds a note colour can show are counted.

## Step 0 (no code; from 2.535's `items.json`, the three arms; `step0.py`, full tables `step0.txt`)
Which nudge: 2.535 had no vertical arm (a cell's y is not wrappable in one place), so x+1, x-1, x+2 only. Per single arm, all kinds:

| nudge | differ right | differ wrong | P(wrong given differ) | P(wrong given same) | ratio | hidden wrong that differ |
|---|---|---|---|---|---|---|
| x+1 | 186 | 87 | 0.319 | 0.039 | 8.1 | 30 / 100 |
| **x-1 (chosen)** | 168 | 105 | 0.385 | 0.035 | 11.1 | 37 / 100 |
| x+2 | 199 | 107 | 0.350 | 0.034 | 10.2 | 35 / 100 |

By kind, x-1 (P(wrong) differ / same, ratio): pitch (accidental inside) 0.330 / 0.033, 10.1; value 0.113 / 0.004, 25.5; rest 0.333 / 0.012, 27.9;
tie 0.500 / 0.125, 4.0; staccato 2 of 2 / 0.179, 5.6; dynamic 0.500 / 0.103, 4.9; word 3 of 8 / 0; slur 0.333 / 0.176, 1.9; fermata 0 of 2;
hairpin 0 of 2; slash 0 of 2; extra (written where his bar has nothing) wrong by definition either way.
WORTH MARKING (differing wrong at least about twice as often as steady): pitch, accidental, value, rest, tie, articulation, dynamic, word.
NOT MARKED: slur (1.4x on x+1, 1.9x on x-1, 2.1x on x+2: under the line on the two arms nearest it), fermata, hairpin, slash (no differing
one is wrong). Built this round: the note-carried kinds only. Dynamics and words pass the line but are drawn by `_place_directions` (the
dynamics writer, fenced): counted and listed in the export's `second_read` record, not coloured.

## What was built (one flag, `OMR_SECOND_READ`, default OFF; row in `docs/flags-2026-09.md`)
- `tools/omr/staged/second_read.py` (new): `nudged_cell_grid(dx)` (every interior barline edge of every system moved `dx` px, the
  system's own ends kept; 2.535's wrap of `measure_extractor._measure_x_boundaries`; counts the edges it moved), `read_again(result, read)`
  (the SAME `run_staged` call again inside the nudge -- nothing reused: OCR, staves, roster, detector all run twice, nothing was proven
  independent of the nudge), `written_symbols` (each read's own traced export, `lane_report.parse_symbols`), `compare` (match BY PLACE with
  `lane_report.pair_hosts`: page, system, staff, cell, bar, onset, pitch, then position within half a head measured from the page's own
  heads -- never a box id; a bar the second read wrote nothing into, or wrote into another part or bar number, is marked ONCE on its first
  note `second_read_bar_not_aligned` and its items are not marked one by one), `attach`, `doubt_of`.
- Driver: `tools/omr/staged/__main__.py`, the pipeline call wrapped in `_read()` and, with the flag on (and `--through infer`, no
  `--cell-map`: a master's cells are not re-cut, so no nudge could reach them), `second_read.read_again(result, _read)` once.
- THE HOOK, EXPORT: `export.shown_guess(det)` -- the guess a written note or rest is SHOWN with. The second read's doubt rides under its own
  key `second_read` on the head / rest (put there by `export._with_second_read`, called at the end of `_guess_fields`), and NO decision of
  EXPORT reads that key: `_settle_by_stem`, the unison voice guess, `_event_duration_certain`, the arc holds all read `guess` alone, so the
  doubt can colour a note and never change it. `shown_guess` is asked only where the colour, the `reengrave:guessed` carrier and the guess
  counters are written: `export._measure_events_xml` (note), `export._rest_xml`, `lilypond._tally`, `_retouch_marks`, `_lily_event_status`.
  With the doubt beside an existing guess the first guess stays the blue's rule and the doubt rides as `also` (2.412's shape).
- Not touched: the functions that assemble a part's bars, `_held_out_span`, voice / tie / dynamics placing, the detector pass.
- Registered in `reach.NOT_A_STAGE`.

THE RULE, as a musician would say it: we read the page, then read it again with the page nudged a pixel; whatever the two readings write
differently in the same place is written as the first reading has it, in blue, with both readings as candidates (`second_read_differs`).
NEVER: a value changed by the second read; a blue or red mark of the first read turned plain; a note added from the second read (what only
the second read wrote is counted: Litolff 32, Brahms 18 written notes / rests); an item matched by id; a bar's notes all turned blue for a
bar that does not line up.

## Controls (each can fail)
- `test_second_read_2553.py` (13): includes a control from REAL rows (2.535's saved symbols, Litolff p2 Violin II bars 30-31: the B natural
  the second read wrote B flat is marked; bar 30's rest, written from a box with ANOTHER id in each read, is not -- a matcher by id would
  mark it); the rest written blue is the same rest once the colour is removed; the nudge moves interior edges only.
- On the saved reads (below): OFF -> ON every written note / rest identical apart from colour (1,580 Litolff, 1,275 Brahms; 0 differ),
  every loose mark identical (0 differ), 0 blue marks lost; the ON MusicXML equals the OFF MusicXML once the colour and the
  `reengrave:guessed` carriers are removed (True, both plates); with the doubts attached and the flag OFF the file is the OFF file byte for
  byte (True, both plates); and against origin/main's tree, the same saved Litolff first read exported with the flag unset: MusicXML byte-identical (sha256
  39fcf9ac...) and the LilyPond text identical (78dbe798...).

## The measure (from 2.535's saved reads, no gather; `measure.py`; first read = BASE, second = x-1; both exported by THIS tree)
Sean's bar truth, his three pages (Litolff p2 + p3, Brahms p1), OFF -> ON:

| plate | wrong written | hidden wrong | hidden -> blue | wrong plain -> blue | right plain -> blue | right per wrong |
|---|---|---|---|---|---|---|
| Litolff p2+p3 | 129 | 74 | 18 | 28 | 158 | 5.6 |
| Brahms p1 | 106 | 26 | 5 | 27 | 48 | 1.8 |
| **all** | 235 | 100 | **23** | **55** | **206** | **3.7** |

By kind (all three pages): pitch hidden 11 of 31 caught, wrong -> blue 20, right -> blue 84; tie hidden 11 of 23, wrong 17, right 21; value
wrong 6, right 93 (collateral: a value is almost never the wrong thing, 12 of 1,407 differ-or-not); rest wrong 3, right 8; extra wrong 9.
Not coloured (counted): dynamic hidden 16, slur 16, staccato 7, trill 2, word 1 -- 42 of the 100 hidden. Of the 58 hidden wrong things a
note colour can show, 23 turn blue (40%).
x+1 instead (Litolff only): hidden 12 of 74, wrong 27, right 165 -- worse; x-1 kept.
Blue written notes / rests per page, before -> after: Litolff p2 95 -> 150 (+55 of 773), p3 48 -> 86 (+38 of 537), Brahms p1 88 -> 131 (+43
of 846); context pages Litolff p1 +18, Brahms p0 +11. Bars not lined up, each marked once: Litolff 7 (all "nothing written there in the
second read"), Brahms 2.
`bar_truth compare` OFF -> ON, each page: right -> wrong 0, unwritten -> wrong 0 (Litolff p2, p3, Brahms p1); every truth item's verdict and
written value identical (0 changed). `judged score-file` OFF -> ON: Litolff RIGHT -> WRONG 0 (3 right -> marked blue, 1 wrong -> marked
blue: 2.73-review 10, a dynamic read as an eighth), Brahms RIGHT -> WRONG 0 (1 right -> marked).

## One page end to end (Litolff p2, flag ON, once)
Run once, 12:28-12:53, `OMR_SECOND_READ=1 OMR_SURYA_KEEP_ALIVE=0 python3 -m tools.omr.staged <Litolff pdf> --pages 2 --dpi 600 --weights
auto --route-weights --out --musicxml --pdf` (one other page gather, another lane's Mahler read, was running; no detector cache). The page
ALONE (no context page 1): its meter is not read (`meters_not_read` 2) and its lower staves are unnamed, so this page reads worse than the
frozen sample's p2 -- it proves the wiring and the time, not the numbers above.
- TIME: 1,464 s in all: the first read 776 s (gather 726 s on a loaded machine), the SECOND read 613 s, the comparison (two traced
  exports) 15 s, then export and LilyPond. The second read costs about as much as the first: about double the page time, as Sean was told.
- The nudge reached the grid: 60 interior edges moved. 781 written notes / rests in each read, 764 paired by place.
- Marked: 65 notes and 11 rests (`second_read_differs` 72 + 1 bar mark in the export's count; 15 of the marked were already blue; the file's blue notes / rests rise by 58, below); by what differed: pitch 18, tie 19,
  articulation 12, written only by the first read 16, value 6, note-or-rest 7, accidental 4, tuplet 2; 1 bar not lined up (part
  P5, written bar 21: the second read wrote nothing there), marked once. Counted, not coloured: slur 4, dynamic 8, words 12, fermata 6, beam 19, flag 2;
  17 notes / rests only the second read wrote (never added).
- Blue written notes / rests 73 -> 131 of 781; 0 blue lost; every written note / rest and loose mark identical OFF -> ON apart from colour;
  the ON MusicXML equals the OFF once colour and carriers are removed; the CLI's ON MusicXML and .ly equal a re-render of the saved record.
- Sean's bar truth on this lone page, OFF -> ON: hidden wrong 186 -> 168 (18 turned blue), wrong blue 17 -> 37, right blue 134 -> 225
  (+91), every verdict and written value the same.
- THE PAIR FOR SEAN: `/Users/seanjohnson/Desktop/ReEngrave-manager-briefs/2026-12-14/2553-pages/litolff-p2-second-read-OFF.pdf` and
  `litolff-p2-second-read-ON.pdf` (OFF rendered from the same saved first read with the flag off; with 2.535's noise floor of zero a
  separate OFF gather would write the same file). The blue in the ON page was looked at on the first page of the PDF (rendered).

## The landing test, line by line (the manager and Sean decide)
1. No note, value or mark of the first read changed except plain -> blue: MET (0 of 2,855 written notes / rests and 0 loose marks differ
   apart from colour on the saved reads; on the Litolff p2 run: 781 written notes / rests and every loose mark identical, 0 blue lost).
2. At least a quarter of the hidden wrong items on his pages turn blue: NOT MET -- 23 of 100. (40% of the 58 a note colour can show; the
   other 42 are dynamics, slurs, staccato, trill, word, not coloured this round.)
3. For every wrong item caught no more than four right ones turn blue: MET, 206 / 55 = 3.7 (Litolff alone 5.6, Brahms 1.8).
4. The tuned plates' judged answers right -> wrong 0: MET (Litolff 0, Brahms 0).
5. The flag OFF is byte-identical: MET (with the flag off nothing runs and `shown_guess` is `det.get("guess")`; with doubts attached and
   the flag off the file is byte-identical; against origin/main's tree on the saved Litolff read, MusicXML and LilyPond byte-identical).

## Not run / open
- Dynamics and words are not coloured (their writer is fenced); slurs not marked by step 0; a staccato on a blue note IS drawn blue in the
  LilyPond PDF (`_retouch_marks`), but bar_truth counts no staccato as blue, and none of the 7 hidden wrong staccatos sat on a marked note.
- No vertical nudge (no clean place to wrap, as 2.535). Only x-1 and x+1 priced through the product; x+2 only in step 0.
- `tools.omr.staged.check`: `python3 -m tools.omr.staged.check` TOTAL open=247 (main 247; not above).
- The full fast tier was not run (by rule). Test files run, single process: `test_second_read_2553.py` (new, 13) and the files that test the changed functions -- `test_every_guess_shown_2_410`,
  `test_far_head_unread_guessed_2_248_r3`, `test_head_ink_consumer_2_220`, `test_no_stem_seen_2_399`, `test_staged_guess_flag_2_103`,
  `test_guesses_kept_at_every_write_2_412`, `test_dynamic_guess_2_107`, `test_lilypond_unread_note_marks_2_345`, `test_staged_lilypond`,
  `test_staged_cli_pdf`, `test_staged_through`, `test_staged_single_gather`, `test_staged_reach`, `test_flag_docs_match_predicates`,
  `test_flag_triage`, `test_docs_not_split_mid_sentence`, `test_staged_lane_report_2_188`, `test_arc_on_guessed_step_head_2469_r4`: first
  run 294 passed, 5 failed (2.410 x4 and 2.399 call `_guess_fields(None, ...)` / read its source for the reader order); fixed by keeping
  `_guess_fields`' own body and adding the doubt in `_with_second_read`; those three files then 119 passed, 0 failed.
- The CLI's `run_meter` provenance after a second read is the second read's (the first read's stage times are not kept); the second read's
  seconds are in `result["second_read"]`. Memory: two whole records are held at once while the second is exported; on a whole movement
  that doubles the peak (not measured).
- `export.py` was edited (the `_guess_fields` refactor, same behaviour) while the page run was in its first gather; export is imported
  after both reads, so the run's export used the committed code (2d9c78832). Commits carry the Opus 5.5 trailer (the model that ran),
  not the Fable 5.2 line in the shared rules.
- Scratch: the lane's scratch folder `/private/tmp/claude-501/s/939606582134/scratchpad/2553/` holds 0.11 GB (114 MB: the measure's exports,
  the page run's record and PDFs, an origin/main tools copy). 2.535's saved reads (1.6 GB) were read in place, not copied.
