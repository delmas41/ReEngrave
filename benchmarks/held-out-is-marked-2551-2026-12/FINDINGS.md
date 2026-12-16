# 2.551 -- A STAFF WE HOLD OUT IS WRITTEN AS UNREAD, NEVER DROPPED (STAGED EXPORT; lane-2.551; Opus)

CAUSE AND PROCESS LESSON
EXPORT had two ways of saying "this part has no staff on this system" and only one meaning for them. `_tacet_walk` hands
every part a hole wherever it has no run on a system, and `_part_xml` fills every hole as TACET: whole rests with `measure="yes"`
where the system's meter was read, and NOTHING where it was not (`_pad_tacet_span`'s refusal). That is right only when every staff
of the system was named, because then an absent part really is a staff the print dropped. Where the join held a staff out
(`staff_not_identified`), the hole may be that staff, and the same code wrote silence over it or left it out; and a system whose
every staff was held out was in no part, so `_document_bar_offsets` never saw it and every later bar number slid. 2.527 had built
the right branch (`_held_out_span`, unread) but fed it from its own join only. The lesson, again: a hole in a part means two
different facts ("the print drops this staff" / "we could not say whose staff this is"), and a renderer that is told only "hole"
must pick one -- the distinction has to travel from the join to the writer as data, not be re-guessed downstream. Second lesson
(the reconcile, below): one CLI line called a subset "total bars marked red", and two lanes read two different numbers as one thing.

STEP 0 (four saved records, re-exported on main fd5d81ca7 = this branch's OFF, MusicXML byte-identical to main's own export on
Tchaikovsky, checked; counts from the RECORD and the exported FILE, not from the print)
(a)+(b) staff-systems held out, by reason; the bars they hold; what the file holds in the parts with no own staff there:
  Tchaikovsky 4 iii (Jurgenson; the saved record still splits at the trio: two movement files, as the CLI writes them)
    mvt1: 8 staves on 2 systems (unnamed_in_short_system 7, ambiguous_pairing 1); 72 staff-bars; notes held 93.
      140/2 (6 of 7 held, 10 bars, no meter read): 16 parts x 10 bars = 160 part-bars IN NO PART (tacet without a meter: left out).
      141/0 (2 of 5 held, 6 bars, 2/4): 14 parts x 6 = 84 part-bars WRITTEN AS WHOLE RESTS (`measure="yes"`): rule 8's worst case.
      unread-marked today: 0 of them. Systems every staff held: 0.
    mvt2: 43 staves on 6 systems (unnamed_in_short_system 42, ambiguous_pairing 1); 252 staff-bars; notes held 985.
      143/0, 143/1, 144/0, 144/1: EVERY staff held (8 of 8): 22 bars of print in NO part at all, off the number line
      (file 19 bars for a movement of 41); 374 part-bars missing.
      142/0, 142/1: 27 parts x system bars = 194 part-bars in no part (no meter). Whole rests: 0.
  Mozart 40 i (Baerenreiter): with 2.527 OFF the join is `fragments` (395 parts, one per staff-system): no staff held out; every part
    is an unnamed fragment, not padded (5-9 bars each against 299). That is 2.527's fault, not this one, and is left alone.
    With 2.527 ON: 12 staves held on 5 systems (5/1 every staff: 8 of 8), 82 staff-bars, notes held 269; 2.527 already writes every
    held place unread (89 part-bars); parts 9 x 299.
  Beethoven 5 i (Litolff) and Brahms 1 i (Breitkopf): 0 staves held out; nothing to mark.
  Whole rests written for a staff we could not name: Tchaikovsky 84 (141/0); others 0.
(c) bars per part against the movement's bars from the barlines (each system's decided `measure_partition`):
  Tchaikovsky mvt1 159: parts 110 (x11), 120 (x1), 149 (x5) -- 6 different lengths. mvt2 41: 19 (x1), 11 (x5), 5 (x11).
  The shortfall in mvt1 is mostly NOT held staves: 3 systems with no meter read (138/0, 139/0, 140/0; 2.528's carry lost there)
  whose dropped staves (12 parts x 39 bars = 468) are tacet bars left out for want of a length.
  Mozart (2.527 ON) 299 x 9; Litolff 502 x 12; Brahms 513 x 14: equal.
(d) the Tchaikovsky red bars, reconciled: the log's "bars marked red in the file 127" (mvt1) + 14 (mvt2) = 141 is
  `unread_bar_marks.written` = bars written UNREAD with nothing (or a gap) in them (mvt1: 29 read nothing + 98 partial bars with an
  unread gap; mvt2: 14 read nothing). The coverage file's 379 is `bars_written_red` (OMR_RED_BARS) = bars written WITH their notes,
  coloured red because the durations do not add up ("does not add up: should hold 2, counted 1"). Disjoint populations (0 bar keys
  shared); red bars in those files = 141 + 379 = 520. The CLI line "total bars marked red in the file" (`__main__.
  _print_accounting_summary`, not this lane's fence) counts only the first kind: proposal 2.

WHAT WAS BUILT (STAGED EXPORT; flag `OMR_HELD_OUT_IS_MARKED`, default OFF; in `docs/flags-2026-09.md`, both tables)
Functions changed, all in the fence: `export._held_out_marked` (new, called once at the end of `build`), `_number_line_held_runs` and
`_held_places_by_part` (new; both exporters read them where they read 2.527's two private lists), `_pad_tacet_span` (new keyword
`unsized_unread`), `_part_xml` (passes it), `to_musicxml` (meters of a wholly held system; the held places; the unread equality gains
`tacet_without_meter`), `_tacet_report` (the new term in its balance). LilyPond twin: `lilypond._collect_bars` (the unsized tacet bar)
and `to_lilypond` (the same three reads and the same equality term). Not touched: `voice_of`, `_voice_split`, `_decide_wind_voice_bars`,
`_place_voices_in_time`, `_arc_reading`, `_record_tie_spans`, `_place_directions`, `_relocate_dynamics_to_their_notes`, `identity`.
As a musician would say it:
  - every printed system gives every part its bars. Where we could not say which part a staff is (the join held it out), every named
    part with no staff of its own on that system may be that staff: its bars there are written UNREAD -- the product's one unread
    mark (`_held_out_span`, built by 2.527: a red bracket and the word "unread" over a `<forward>`, no rest, no `measure="yes"`).
  - a system whose every staff is held out stays in the file: its held staves vote its length on the number line (the 2.527 rule,
    now for any join), so later bar numbers no longer slide.
  - the held staff's own notes go into no part; they stay counted `staff_not_identified` and are listed per system in the coverage
    report (`part_join.held_out_marked.systems`: the staves held, why, the notes they hold, the parts marked).
  - a tacet bar whose meter was never read (a part whose staff the print drops, on a system with no meter) is written unread
    instead of left out (`tacet_bars_unread_without_meter`), so every part has the movement's bar count.
  - a part that has its own staff on that system is not touched.
NEVER: a note or rest invented (the unread bar holds a `<forward>`, no rest); a held-out staff's notes written into a guessed part;
two staves of one system in one part (the join is unchanged); a whole rest on a system where a staff was held out; a part the join
itself could not name (the fragment path, Mozart without 2.527) marked or padded.

CONTROLS (`tools/omr/tests/test_held_out_is_marked_2_551.py`, 10 tests; `fixtures/held_out_is_marked_2_551.json` = the REAL header
verdict rows of the saved Tchaikovsky record for 136/0, 138/0, 140/2, 141/0, 143/0, evidence id lists emptied)
  - OFF shows the fault on those rows: 143/0 off the number line, parts shorter than the movement and unequal, whole rests padded.
  - ON: every part = the movement's bars; 143/0 on the line; 141/0 writes no rest that means silence; unread bars = the held places x
    their system's bars; a held staff reaches no part and no part holds two staves of a system; every own-staff bar byte-identical
    OFF/ON; 138/0's meterless tacet bars written unread; LilyPond writes the same counts; flag "0" = unset.
  - fragments (the REAL Mozart rows of 2.527's fixture, its flag off): ON writes the same MusicXML and LilyPond writes no unread bar.
  - Seen failing: with the flag forced off every ON test fails (4 checked); the fragment test was written after the whole-record
    run showed LilyPond writing 115,421 unread bars on Mozart's 395 fragments (MusicXML wrote none) -- fixed (`mark_unsized` only
    for a part the join named); the old guard would mark 1,057 on the fixture.
  Related files, single process: test_export, test_first_lineup_join_2_527, test_regather_report, test_staged_cli_pdf,
  test_staged_export_ledger_2_122_123, test_staged_legacy_constants_pinned, test_staged_lilypond, test_staged_measure_numbering,
  test_staged_narrowed_bar_2_97, test_staged_partial_bars_2_117, test_staged_printed_bar_number, test_staged_tacet_padding,
  test_staged_unread_bar_marks, test_flag_docs_match_predicates, test_counter_kinds_2_440, test_flag_triage: 627 passed, 2 failed (test_staged_cli_pdf's two underfull-bar tests; they fail identically on origin/main fd5d81ca7, checked in a scratch worktree -- not this lane).
  `python3 -m tools.omr.staged.check`: 247 (main 247).

THE MEASURE (re-export of the four saved records, OFF against ON, same tree, one process per record; EXPORT + LilyPond only; record
not re-adjudicated; traced export so every written note carries its glyph key)
  Tchaikovsky mvt1: bars per part 110/120/149 -> 159 x 17. Unread bars added: 244 held places (140/2: 16 parts x 10; 141/0: 14 x 6)
    + 468 meterless tacet bars = 712 (unread marks 127 -> 839). Whole rests 1,360 -> 1,276 (the 84 of 141/0 gone; none left on a
    held system). Notes written: stamped notes 2,336 -> 2,336, identical per part and in order; `<pitch>` 1,663 -> 1,663; the
    accounting balance unchanged (events written 2,335, not written 1,110). LilyPond: 29 -> 34 pages, exit 0, bar-check
    failures 1 -> 1.
  Tchaikovsky mvt2: bars per part 19/11/5 -> 41 x 17; number line 19 -> 41 (the four wholly held systems are back). Unread bars
    added 568 (14 -> 582). Stamped notes 296 -> 296 identical; `<pitch>` 109 -> 109. LilyPond 1 -> 3 pages, exit 0, bar-check
    failures 53 -> 53 (no meter; before this lane).
  Mozart, 2.527 OFF (fragments): MusicXML and LilyPond byte-identical OFF/ON (395 parts, unequal; not this lane's join).
  Mozart, 2.527 ON: byte-identical OFF/ON (2.527 already marks every held place; 9 x 299). LilyPond 5 pages, 170 -> 170 failures.
  Litolff and Brahms (the tuned plates): MusicXML and LilyPond byte-identical OFF/ON (no staff held out, every system has a meter).
    LilyPond exit 0 (Litolff 57 pages, 2 bar-check failures; Brahms 27 pages, 3; unchanged).
    `bar_truth compare`: Litolff p2 and p3, Brahms p1: right->wrong 0, unwritten->wrong 0 (every kind 0; single-note answers all
    held). `judged score-file --doc litolff` / `--doc brahms`: RIGHT -> WRONG 0, other changes 0. Expected none and saw none.
  The ON file engraves the unread bar in every part of a wholly held system (looked at: Tchaikovsky mvt2 page 1, every part's bars
  bracketed red "unread").

THE LANDING TEST, line by line
  every part the same number of bars as the movement, on every score: MET on Tchaikovsky (159 x 17, 41 x 17), Litolff, Brahms,
    Mozart with 2.527 ON. NOT MET on Mozart with 2.527 OFF (395 fragments; this lane does not pad a part the join could not name).
  0 bars of a printed system missing from the file: MET (Tchaikovsky mvt2 number line 41 of 41; the others already whole).
  0 whole rests written for a staff we could not name: MET (Tchaikovsky 84 -> 0; others 0).
  notes written identical: MET on all four (stamped notes per part identical in order; `<pitch>` counts equal).
  tuned plates' files identical: MET (byte-identical MusicXML and LilyPond).
  LilyPond compiles on all four: MET (exit 0 on every ON file; Mozart only with 2.527 ON -- the 395-part fragment file was not engraved).

NOT A QUESTION FOR SEAN, BUT THE MANAGER SHOULD SEE IT: 468 of mvt1's 712 new red bars are parts the print dropped on a system where
we did not read the meter (every staff on those systems is named): they are silent on the page, and we write them unread only because
we cannot size them. They disappear once the meter carries there (2.528's lost carry on 138/0, 139/0, 140/0). The alternative --
leave them out -- is what gave six different part lengths. Writing them unread is in the brief's own landing line; it is the lane's
choice, held under the same flag.

PROPOSALS (not built)
  1. 2.541 can now be re-measured ON with this flag: its narrowed 141/1-2 bars stay in every part, red.
  2. `__main__._print_accounting_summary`: say "bars written unread" for `unread_bar_marks.written` and print `bars_written_red`
     beside it as "bars written red, notes kept" -- the 141-vs-379 confusion was two kinds under one word.
  3. counter_kinds: `tacet_bars_unread_without_meter`, `unread_bar_marks.tacet_without_meter`, `tacet_padding.bars_unread_without_
     meter` and `part_join.held_out_marked` (and 2.527's `bars_unread_held_out_system`) appear only with the flags ON; the registry
     will need them when a night report first holds them.
  4. A held staff whose slot is NARROWED carries candidates; marking only the candidate parts would turn the other parts' bars back
     into tacet rests. Not built: on Tchaikovsky every held staff is `abstained` (no candidates); Mozart's held staves are 2.527's own.

BRANCH: lane-2.551, code at 504608eeb, this FINDINGS in the commit after it (sha in the push). Scratch folder 131M (0.13 GB) (the arm outputs; no copy of a record).
NOT RUN: the fast tier (coordinator's rule), any gather or re-adjudicate, tiles to Sean (no question his answers and the print do
not already settle: nothing on the tuned plates moved), the 395-part Mozart fragment file through LilyPond. No landing, no default
flipped, no push to main, no contact with Sean.
