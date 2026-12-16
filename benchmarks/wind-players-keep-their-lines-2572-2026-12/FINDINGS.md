# 2.572 Wind players keep their own lines (`OMR_WIND_PLAYERS_KEEP_THEIR_LINES`, OFF)

Filed by the manager from the lane's report (Opus, 2026-12-16). STAGED ADJUDICATE `adjudicate_voices` + EXPORT.
`origin/lane-2.572` c09dfbba1. Built OFF. In its final (gated) form it changes NOTHING on his pages; not landed.

## Cause and lesson
On Brahms p1, every bar where two wind players divide at a printed rest also has an upstream mark missing or misread:
Oboe 9 an unboxed G5 and a clipped rest; Flute 9 an Ab6 decided a quarter where an eighth is printed (2.520's bar);
Bassoon 13 one quarter rest detected for two printed eighths; Clarinet 10 the rule is exact but its tie runs into bar
11, which has unplaceable clipped boxes. The rest rule is right (Sean 2026-12-16) and cannot gain where the bar's own
marks are not read.
LESSON: before building a rule for a convention, read his truth bars for that convention through GATHER and
ADJUDICATE; a rule that needs the whole bar read fires only where the reads are already clean.

## Rule (ours, under his convention)
On a woodwind or brass staff only: at a printed rest that shares its beat with notes of one decided stem direction, the
rest is the other player's and the notes are their stem's player's (reason `players_apart_at_a_rest`). Every other
lone note takes the line that is free at its place in time: unison where both are free. A bar is kept as two marked
lines, when its lines cannot be placed in time, only if ADJUDICATE decided two players and named every lone note.
NEVER: strings, timpani, harp, keyboard, an unknown instrument; an unread stem; a refused head or rest; a bar with a
lone note no rest names; a tie into a bar written as today. Never invents a rest; no reader of "a1", "1.", "Solo",
"Soli".

## Rounds
- r1: fired on Clarinet 11 through a refused phantom fragment (fixed: only marks not refused); Clarinet 10 lost its
  ties (fixed: a bar given back for its tie is written as today).
- r2 (every two-player bar that cannot be placed is kept as two marked lines): Brahms p1 wrong -> right 3 pitches, 2
  values, 2 rests, 13 extras, 3 ties; unwritten -> right 27; right -> wrong 1 (Flute 9: an extra B5 at beat 2.5 in a
  marked bar; line 1 overfills because the Ab6 value is misread). WITHDRAWN BY THE LANE for the one right -> wrong.
  (Manager: this is the form that pays; asked the lane to restore it behind its own switch and re-measure, so the one
  known loss can be put to Sean.)
- r3-r6 (after his ruling; the gated form above): both plates byte-identical ON against OFF; OFF identical to main.

## Measures (r6, re-adjudicated Brahms p1 and Litolff pp 2-3 records)
File changes none; red bars Brahms 12/12, Litolff 17/17; bar truth nothing moved; judged right -> wrong 0.
Mozart: only Oboe bar 16 (two half notes at one beat on crossed stems go from a chord to two voices; red in both
arms; no truth). Tchaikovsky identical (red 168/168).
Check 249 against main 246: three new KNOWN_GAPS rows (`adjudicate_voices` declares `Q.INSTRUMENT`, `Q.SLOT_INDEX`,
`Q.CLEF` with `subject=` the staff); status ok. Tests 215 passed OFF and ON (17 voice/divisi/unison files + the new).

## Single-player marking count
Bars where the rule fired and a lone note stands unnamed: Brahms 2 (Flute 13, Clarinet 10), Litolff 0, Mozart 0,
Tchaikovsky 1. No "a1", "1.", "Solo" or "Soli" read on those staves (elsewhere: Mozart "Soli" once).

## Open (what would make the gated rule pay)
The Oboe 9 G5 box; the Flute 9 Ab6 value; the Bassoon 13 eighth rests; the clipped boxes in Clarinet bar 11.

## Round 2 restored behind its own switch (2026-12-17; `origin/lane-2.572` 1886856c1): `OMR_WIND_BARS_KEEP_TWO_LINES`, OFF
A wind or brass bar parted by two heads at one beat (2.519) or by the rest rule, whose lines cannot be placed in time,
is written as two marked lines instead of folded into one; every note goes to its stem's line. (Departure the lane
names: this does not wait for a printed rest of the other player, so in such a bar a lone note is one player's, which
Sean's 2026-12-16 unison ruling gives to both. On his page it costs nothing measured; it is part of the question.)
Three arms on one tree: both OFF = main byte for byte; rest flag only = OFF byte for byte; both ON:
| Brahms p1 | OFF | both ON |
|---|---|---|
| red / partial bars | 12 / 4 | 11 / 5 |
| blue marks | 111 | 114 |
| notes / rests written | 616 / 230 | 616 / 230 |
Bar truth Brahms p1, OFF against both ON (the shared command): pitch wrong->right 3, unwritten->right 10; value
wrong->right 2, unwritten->right 9, unwritten->wrong 1, right->gone 1; rest wrong->right 2, unwritten->right 2,
unwritten->wrong 1 (blue); extra right->wrong 1, wrong->right 13; tie wrong->right 3, unwritten->right 6; slur
unwritten->wrong 1. Every loss is in a marked bar or blue. Litolff pp 2-3: right->wrong 0, unwritten->wrong 0 (file:
flags -6, beams +6 only). Judged right->wrong 0 on both plates.
Losses named: Flute 9 beat 2.5 an extra B5 (right->wrong; bar bracketed in every arm); Flute 9 beat 1.5 Ab6 a quarter
for an eighth; Bassoon 12 a slur starting at 0.5 for 1; Bassoon 13 beat 0.5 a rest a quarter for an eighth (blue);
the one right->gone value NOT NAMED (untraced).
Bars (right / wrong / unwritten), OFF -> both ON: Flute 9 6/8/7 -> 14/3/4; Bassoon 11 8/14/16 -> 17/8/9; Bassoon 12
15/6/12 -> 20/4/7; Bassoon 13 6/6/11 -> 16/1/3. Oboe 9, Clarinet 10, Oboe 11 unchanged.
No truth: Mozart 8 bars change, red 17 -> 20, blue 47 -> 57; Tchaikovsky 7 bars change, red 168 -> 168.
Check 249 (three declared scope rows; main 246), status ok. Tests 217 passed OFF and ON.
PUT TO SEAN 2026-12-17 with the print of Flute bar 9 (`out/print/questions-1216/two_lines_brahms_p1_flute_bar9.png`).

## RE-SCORED ON TODAY'S MAIN 2026-12-17 (manager; the round-2 numbers above were against a main WITHOUT 2.567 / 2.556)
The lane branch was cut before `OMR_REST_NEVER_ON_A_FLAG` and the two key defaults went ON, and 2.567 had already put
right part of what the table above counts (Bassoon 13). On a merge of main a8e6daaec + lane-2.572 (2.568 r2's tree,
its cannot-tell switch OFF; files `scratchpad/l2568r2/out/brahms.{off,two}.musicxml`), the shared command, Brahms p1:
  pitch  wrong->right 2 | unwritten->right 5
  value  unwritten->right 4 | unwritten->wrong 1 | right->gone 1
  rest   wrong->right 2 | unwritten->right 2
  extra  right->wrong 1 | wrong->right 7
  tie    unwritten->right 2
  slur   unwritten->wrong 1
= 24 PUT RIGHT (11 wrong->right, 13 unwritten->right), NOT 50; losses: Flute 9 extra B5 at 2.5 (right->wrong), Flute 9
Ab6 at 1.5 a quarter for an eighth, Bassoon 12 slur from 0.5 for 1 (both unwritten->wrong), Flute 9 B5 at beat 2 value
gone (the one the lane left unnamed). All in marked bars. The Bassoon 13 blue-rest loss is gone. Red bars 9 -> 9, blue
111 -> 113. Litolff: no bar-truth change. MANAGER'S SLIP: the 50 was given to Sean against a baseline that no longer
reproduced (CLAUDE.md section 6); corrected to him 2026-12-17.
