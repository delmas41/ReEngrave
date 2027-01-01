# Lane 2.762 -- the sign another part prints, and the leg beside the chord's stem (built OFF, 2027-01-01)

## Cause
A sign we see but cannot name is blue because only our own ink was asked. Rule A asks one more witness: another staff's own
printed sign, on the same sounding letter, at the same beat. Rule B: a note was blue for a doubt between two stems where the
second upright is a leg of the sharp or natural beside the chord.
Process lesson: the one "wrong" note is a scorer row about the rest before it; read the bar before calling a sign wrong.

## The rules
A. `OMR_SIGN_FROM_ANOTHER_PART` (OFF). Stage EVALUATE (`confirm_sign_by_another_part`); EXPORT drops the which-sign doubt.
Never: another beat; no sign on our note; a guessed or undecided partner; two partners that disagree; the same ink; an unknown
transposition; after 1900 or year unknown; against our own decided reading. Names the page fact: docs/page-facts.md section 1,
2027-01-01. Why the witness counts: it is a different staff's own sign in different ink; it is read by the same reader from the
same raster, so it is not a second source in the page-facts sense.
Values: sign = ink; beat = box (head x); letter = the pipeline's pitch verdict; transposition = staff identity; year = catalog
publisher year (Litolff 1870) or dossier composer period (Brahms: "romantic", no engraving year on file).
B. `OMR_SIGN_LEG_IS_NOT_THE_CHORDS_STEM` (OFF). Decided where the guess is assembled (EXPORT); the stem chosen does not change.
Never: another head on that upright; an upright not the length of the sign's own legs; a kept stem that only nearly touches.
Upright, join, length = ink; the sign's box only says where to look.

## Measure (14 answered pages, saved records re-decided, no page read, ON against unset)
Judged right->wrong 0 and unwritten->wrong 0 on all 14 pages, each switch alone and both. No pitch or accidental changed.
Nothing outside a <note> changed. Unset export equals origin/main's (rg attributes aside for Brahms) on Litolff p4-5 slice and
Brahms p1.

Blue to black, right / wrong / not judged:
A alone: Brahms 87 / 1 / 2 (p1 10, p4 18, p5 5, p8 0+2 not judged, p14 11+1 wrong, p19 33, p25 10); Litolff 19 / 0 / 0
(p1 1, p2 9, p3 5, p5 3, p9 1).
B alone: Brahms 13 / 0 / 0 (p1 2, p4 5, p14 1, p19 4, p25 1); Litolff 2 / 0 / 0 (p1 1, p5 1).
Both: Brahms 100 / 1 / 2; Litolff 21 / 0 / 0.
Some further notes lose this doubt and stay blue for another reason (both on: Brahms 2, Litolff 6; all on right bars).

Wrong: Brahms p14 Viola bar 273, B natural: the sign is right by his bar ("Bn4"); the scored error is the eighth rest before
it, which we do not write. The note was blue before and is black now.
Not judged: Brahms p8 two G flats (parts 1 and 8, bar 45).

Octave: the rule takes the same sounding letter in ANY octave. Of the changed notes, partners only in another octave: Brahms 27,
Litolff 13, none judged wrong. Litolff p2 Violin II (the probe's lead case) is one of them. NOT put to Sean yet.

## Tried before
2.669 rule 2 supplies a BLUE sign where none is seen (ON); this confirms a SEEN one and writes it black. 2.486 letter doubt;
2.751/2.752 sign at the note's height / same print. His warnings: 12-15 "Not always", 12-23 "Keep it blue" (harmony), 12-25
chromatic music must work.

## Tests and checks
`tests/test_sign_from_another_part_2_762.py` (19, real record rows). 78 files with both switches ON: 1748 passed, 2 failed
(data-flow page stale; evaluate order list), both fixed and re-run. `staged.check` with switches ON: open 254, ok; a copy of
origin/main also counts 254.

## Not checked
No gather or page read. Brahms p25 was replayed from the 12-30 all-switches record, so its base differs from the other pages.
`judged score` not run (the rule changes no value in the record). The whole fast tier not run. No answered pages exist outside
these 14 (the pocket pages are not used). Litolff string staves with no name in a slice have no known transposition, so A does
not fire on them there; how many notes that or a disagreeing partner blocked was not counted.
