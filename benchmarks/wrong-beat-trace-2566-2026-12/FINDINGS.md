# 2.566 -- a mark written at the wrong beat of its bar, and the earlier mark that moved it

2026-12-16, Opus. STAGED; a trace, nothing built. Filed here by the manager from the lane's returned report (a hook
refuses a lane's own write of this file). All counts are the lane's; the lane's own look at the print stands in for
Sean. Scripts (`bars.py`, `census.py`, `look.py`, `groups.py`, `flagrest.py`, `tiles2566.py`), `census.json`,
`groups.json` and the sheets (`out/print/2566/`) are on `origin/lane-2.566` (842958db2). Sheets A and B went to
Sean 2026-12-16 (`out/print/questions-1216/wrong_beat_sheet*.png`).

Records: Litolff p2, p3 from lane 2.563's slice of the 20261216-night record; Brahms p1 from the saved page record
`read3/on` (the night Brahms was not yet finished).

## Cause and process lesson

The 33 marks "written at another beat" (ledger 2.563) sit in 14 bars; across the three pages 21 bars have written
marks at beats his truth does not give them. IN 12 OF THOSE 21 BARS THE FIRST WRONG THING IS A REST, and those 12
bars hold 21 of the 33:
- A PRINTED REST NOT READ (4 bars): the small eighth rest that opens a Litolff bar gets no box, or is boxed as a
  double sharp and refused.
- A REST READ WHERE NONE IS PRINTED (4 bars): a note's FLAG is boxed as a quarter rest and written as one. Nothing
  refuses a rest box lying on a flag. On these pages 21 quarter-rest boxes sit on a flag: 17 were refused only by
  luck (cut by the crop edge, a stroke into a head, a page claim, a duplicate box), 1 was not written though
  nothing refused it, and the 3 that were written each slide a bar (8 of the 33).
- TWO PLAYERS WRITTEN AS ONE LINE (4 bars): the resting player's rest, printed under the other player's note, is
  written next in the same line.
Everything later in the bar then moves by that rest's length.

LESSON. The ledger filed these 33 as "written at another beat" and stopped. Walking each bar from the left shows
one mark moves the rest of the bar (Brahms Bassoon bar 11 carries 5 of the 33 from one flag read as a rest). Count
bars by their first wrong thing, not marks by where they ended up.

## The bars

21 bars with marks at the wrong beat: Brahms p1 11, Litolff p2 8, Litolff p3 2. Of the rest of his answered bars:
739 have every beat right, 19 are only missing marks, 1 is a wrong pitch at the right beat (excluded).

| group: the first wrong thing | bars (per plate) | of the 33 | stage that made it |
|---|---|---|---|
| E a rest read where none is printed (a note's flag; one head's ink) | 4 (Brahms 3, Litolff p2 1) | 8 | GATHER box, kept by ADJUDICATE |
| B two players written as one line | 4 (Brahms 3, Litolff p2 1) | 8 | ADJUDICATE voices / EXPORT |
| D a note or chord not written, so the line closes up (value never decided; heads taken by a page claim; one head boxed twice) | 3 (Brahms 2, Litolff p2 1) | 8 | ADJUDICATE / page claim / EXPORT drop |
| A a printed rest not read (opening eighth rest: no box or "double sharp"; a quarter rest refused as too narrow) | 4 (Litolff p2 3, p3 1) | 5 | GATHER detector |
| F a mark that is not a note written as a note (a 9/8 digit, a trill's closing grace notes, a mark on a stem) | 4 (Brahms 3, Litolff p3 1) | 3 | GATHER / ADJUDICATE |
| C a chord's value or grouping wrong | 2 (Litolff p2) | 1 | ADJUDICATE |

No single group carries most of it; the three REST groups A + E + B together are 12 of 21 bars and 21 of the 33.
Where his truth might have slipped, the lane's look at the print agrees with him (Litolff Flutes 18 and Oboes 18
open with a printed eighth rest; Brahms Bassoon 12 shows six eighth columns; pitches there not checked).

## Likenesses: the 21 slid bars against the 739 written right

| condition | slid | written right |
|---|---|---|
| two players on the staff | 48% | 8% (Brahms 8 of 11 against 18 of 92) |
| a run of two or more printed rests | 24% | 4% (all Brahms) |
| a rest of one player over the other player's note | 19% | 1% |
| a dotted value | 19% | 2% |
| a tie into the bar | 19% | 15% (does not hold) |
| compound meter (6/8, 9/8) | 52% | 12% (cannot be told apart from the plate) |
| one player has a whole-bar rest while the other plays | 10% | 3% |
| a value written blue | 48% | 12% |
| the bar opens with a printed rest | 33% | 6% |
| the bar opens with a lone flagged note | 38% | 17% |

Group E's own test, a quarter-rest box lying on a note's flag: 21 on these pages; all 3 that were WRITTEN are in
slid bars; 1 kept but not written; 17 refused by rules that are about something else.

## What the file shows

19 of the 21 bars are red. 2 are written PLAIN (nothing tells him to look): Litolff p2 Clarinets bar 18 (one head
boxed twice, the next head slides into its place) and Litolff p2 Viola bar 45 (one head's ink also written as an
eighth rest).

## Sheets

A (groups A + E, 8 tiles) and B (group B, 4 tiles): print only, the whole bar, the box on the FIRST WRONG THING.
Unsure: A8 (Litolff Cello & Bass 82: the box takes only the lower part of the quarter rest, just left of the clef
change); B3 (Brahms Horn 8: the boxed B4 sits close to the other player's G4).

## Not run

No gather, page read, OCR or movement load; no tests (no code changed). Groups D, F, C have no sheet. Wrong
pitches at the right beat were not traced.
