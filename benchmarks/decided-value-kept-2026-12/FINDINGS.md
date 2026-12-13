# 2.447 — a decided note keeps its length (STAGED EVALUATE)

Built OFF behind `OMR_STRING_NOTE_KEEPS_ITS_LENGTH` on `lane-2.447` d60bf594d. Written by the manager from the lane's report (hook
refused the lane's write). Scratch (machine-local): `/private/tmp/claude-501/s/885800263654/scratchpad/2447/` (census `*rows.json`,
checks `checks_*.json`, crops, `read_r1/report.txt`).

## Cause
EVALUATE `share_stem_value` gives every head on a stem the stem's value. Sean 2026-11-21 limited "one stem, one value" to winds and brass
("it doesn't work for strings"); that limit reached only ADJUDICATE (`OMR_STRING_STOPS_OWN_VALUE`, never landed alone; 2.375, stems joined
by ink only). So the undotted lowest note of a Brahms violin triple stop still takes its stem-mates' dot. EXPORT `_settle_by_stem` already
writes string chords with each note's own length, but EVALUATE changed the note first.
**Process lesson:** a ruling that narrows a rule needs one ROADMAP row per piece of code that reads that rule; the 11-21 DECISIONS line said
every lane would re-test, but no row owned it, so this EVALUATE reader was never re-tested.

## Census: every DECIDED length EVALUATE changes, whole movements, today's main (night records re-adjudicated) — 139
| | right (Sean / ours) | wrong (Sean / ours) | not a note | can't tell |
|---|---|---|---|---|
| Litolff share_stem_value (41) | 6 / 18 | 5 / 2 | 4 | 7 |
| Litolff reconcile_duration (9) | 1 / 3 | 0 | 0 | 5 |
| Brahms share_stem_value (88) | 1 / 45 | 0 / 25 | 11 | 6 |
| Brahms reconcile_duration (1) | 0 / 1 | 0 | 0 | 0 |
Winds/brass mostly right; strings 17 wrong (16 B + 1 L). Every reconcile move is 2.165's one-note correction (approved, written blue);
none wrong. The fix covers 15 of the 32 wrong (14 Brahms string + Litolff 4/0/6/0/1, Sean "not a half"); it costs 2 Brahms notes
(16/0/10/5/1, 18/0/10/6/2: own dot printed, our dot reader misses it; the stem's dot made them right by accident).

## Built (OFF)
`consequences._string_note_keeps_its_length` + `_dot_read_by_its_second_box`; `staff_family.family_on_log`. Rule: on a string staff a
note on a shared stem keeps the length its own head and dot show; beams stay the stem's. Never on wind/brass/unknown staves, where beams or
flags differ, on a blue fill guess, against the head's own ink, or where a second box on the same line/space read the dot (8/1/9/5/9,
11/1/11/5/9, 16/1/9/1/14: one printed dotted note boxed twice). 20 real-row tests fail OFF / pass ON (never-cases include Sean's "half
note" at Litolff 5/1/3/8/1); 105 with touched modules.

## Page read (`--from adjudicate`, Brahms 3/5/11/16, Litolff 4)
Judged right->wrong 0, unwritten->wrong 0. Litolff 4/0/6/0/1 now a quarter; red 22 -> 21. Brahms red 64 -> 64; dots -15/+1; blue +14;
notes +2; rests +2; beams -2; values ~2.
- Checked right: 9 false dots removed on triple stops (written blue plain quarters); 11/1/10/4/1 back to a dotted quarter.
- Checked wrong: the 16/0/10/5/1 dot loss; notes +2 are boxes on a mid-bar C clef (3/0/12/9/17, 21) now written as halves (OFF held the bar).
- EXPORT re-voices 2 bars: 3/0/10/4 loses a 16th beam; 5/1/10/6 writes two eighth rests twice.
- Not checked: 11/1/10/5, rest boxes given a new value.
Control: neither arm reproduces the night record (12 OFF verdicts differ, main moved); OFF vs ON same tree. Brahms p0 truth score not run
(no p0 change in the census).

## Not landing yet (lane)
1. EXPORT's layout for a string stem with mixed lengths (2.375 territory) must stop duplicating rests and dropping beams.
2. The clef-ink heads at 3/0/12/9 need their upstream fix, or the cost accepted.
Not built (own lanes): black heads made halves by a "hollow" stem-mate that is not a head (B 7 wind/brass, L 4); staccatos read as dots
and a stem value read off a beam box (3/0/10/4/3); quarter rests boxed as heads (11, GATHER); own-dot misses.
