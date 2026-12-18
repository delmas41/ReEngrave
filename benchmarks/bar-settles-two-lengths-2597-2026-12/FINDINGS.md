# 2.597 -- the bar settles a note of two possible lengths (built OFF); the red-bar counter counts only notes the bar owns

Written here by the manager from the lane's returned report (a hook refuses the lane's own write of this file).
The numbers are the lane's. Code, scripts and data: `origin/lane-2.597` 0cff43eaa (commits 488bbb6e8, 2d781f54c,
0cff43eaa), `benchmarks/bar-settles-two-lengths-2597-2026-12/{measure,data}/`. NOT landed; both switches OFF.

## Round 1 (2026-12-17, Sonnet): THE STOP RULE FIRED -- THE RULED RULE SETTLES ONE OF HIS NOTES, NOT FOUR
STAGED, INFER, on the saved page records of Litolff pp 2-3 and Brahms p1 (re-adjudicated record against
re-adjudicated record), no gather.
CAUSE: 2.596 counted four "longer fills" notes with a script that did the bar's arithmetic and not the rule's
own nevers. With them applied only Litolff Viola bar 18 qualifies. The other three: Cello & Bass bar 19 is a chord
whose other head is already read (`event_mixes_decided_and_narrowed`); Brahms Violin bar 12 holds a refused rest
box (`rest_clipped_by_crop`) -- "anything else unsure" in his words; Violin I bar 52 is declined on the voices
verdict (`not_one_voice`).
PROCESS LESSON: a population count has to run the rule's own guards, not just its arithmetic. THE MANAGER'S OWN
(OURS): "right 4 of 4" was told to Sean off that script before any guard had been applied -- the second count on
this subject in one day that shrank when checked.

WHAT CHANGED IN THE EXPORTED FILE (`OMR_BAR_FILLS_WITH_THE_LONGER` on against off):
  Litolff p2: +1 note, a blue eighth D4, Viola bar 18 -- right by his bar truth. Notes not written 415 -> 414.
  Litolff p3: nothing.   Brahms p1: nothing.
  `OMR_BAR_SETTLES_STEMLESS_BLACK_HEAD` alone: nothing anywhere; both on = the first alone.
JUDGED right -> wrong 0. `bar_truth compare`: right->wrong, unwritten->wrong, wrong->right, right->gone all 0 on
all three pages. Judged score unchanged (Litolff 93 right / 5 wrong; Brahms 76 / 8). Red bars unchanged 17 / 9.
Check 246 (= main).
THE SWITCHES: `consequences.bar_fills_with_the_longer_enabled`, `bar_settles_stemless_black_head_enabled`, both
default OFF (only 1/true/yes/on turn them on); the rule is `inferences.two_lengths_decline` and
`_two_length_guesses`, called from `collapse_narrowed_by_bar` beside the lone-event rule. The two lengths are
chosen among the note's own candidates (neither ink nor box); "stemless" is the stem reader's own abstention.
THE NEVERS: each has a test in `test_staged_bar_two_lengths_2_597.py` (25 pass; the manager ran it with the
red-bar, lone-event and flag-docs tests: 55 pass). Nevers 1 (a guessed neighbour, a refused box), 5 (tuplet),
6 (voices) and 7 (a dot nobody placed) each also have a test that shows the bad move with the guard removed;
2, 3, 4, 8 are structural (refusal tests only).
WHY THE STEMLESS SWITCH NEVER FIRES: on Litolff p1 `glyph/1/0/8/0/7` and p2 `glyph/2/1/7/1/3` the event grouping
and the one-voice verdict themselves rest on the stemless head's own narrowing
(`a_witness_rests_on_the_marked_note`); firing would be a cycle.
TWO THINGS THE LANE BRINGS BACK, NOT BUILT: (i) Brahms Timpani C3 (`glyph/1/0/8/0/13`, {quarter, eighth}, his
value an eighth, a stem found): only the SHORTER fills -- does unclear beam ink count as a beam "seen"? One case on
his pages. (ii) Violin I bar 52: the voices verdict says not one voice; his truth has one voice; with that guard
dropped the longer fills and is right -- a fault of the voices reader, not of this rule.

THE COUNTER (piece B): `red_bar_reasons._narrowed` / `first_loss` say `value_narrowed` only for a note or rest
the bar owns. Counted offline on the 12-17 sample's saved mini-records (`count_b.py`; a count, not a re-run):
  Litolff: 60 bars said it; 18 keep it (21 with three chord-vote bars the export keeps); 42 lose it.
  Brahms:  47 bars said it; 15 keep it (17 with two chord-vote bars); 32 lose it.
2.596 expected 17 and 13: Litolff's extra one is an open rest of the bar's own; Brahms is one more than that and
not traced. Which reason each dropped bar falls to was not counted (export fates are not saved).
SIZE ON THE SAMPLE (piece A): an upper bound only -- 28 Litolff and 10 Brahms narrowed notes pass the structural
guards; meter, voices and the fill could not be tested from the saved files.
NOT VERIFIED (the lane's): no real-record control inside pytest (the real cases are in the probe and arm
scripts); the full fast tier not run; export-time fates of the bar's other notes are not seen at INFER; pitch
guesses on neighbours are not treated as unread; Brahms beyond p1 not scored; Brahms' 15 unexplained by one bar.
THE MANAGER'S READING (OURS): the rule is right and nearly idle -- one note on three pages -- because the bars
that hold such a note almost always hold something else unsure, which is exactly the condition he set. More
notes come from the readers that leave the bar unsure (voices, refused rest boxes, chord mates), not from
loosening this rule. The counter fix is the piece worth having on main.
