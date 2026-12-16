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
