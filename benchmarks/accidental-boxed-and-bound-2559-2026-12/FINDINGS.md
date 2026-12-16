# 2.559 -- a printed accidental is read and given to the note it stands before: STOPPED AT THE COUNT

2026-12-16, Opus, 12 minutes. Nothing built, no flag. STAGED (GATHER: the ink reader that finds signs, the head and
word claims; ADJUDICATE: `adjudicate_accidental_owner`). Written here by the manager from the lane's returned report
(a hook refused the lane's own write of this file); the numbers are the lane's. Scripts, the two replay dumps and
the 19 print crops (`out/print/2559/`, `KEY.txt`) are on `origin/lane-2.559` (8f95763da).

## Cause and process lesson

On Sean's three pages no printed sign is boxed and left unbound, and none is applied and then lost. What is left
is 12 printed signs the reader never sees, and they are not one fault. Litolff is a 1-bit scan at about 16 pixels
per staff space (Brahms about 27); all 12 stand 0 to 0.45 spaces from their note, which is normal engraving; in
that scan the sign loses the hairline joining a flat's bowl to its upright, or runs into the note's ink, or into a
word's letters. Standing right after the barline is NOT the cause: 28 of the 49 signs the detector does read on
Litolff p2 + p3 also stand within 0.6 spaces of the bar's start.

LESSON (the manager's mistake): the brief came from 2.486's 12-13 ledger line ("about half ... never boxed or never
bound"). 2.495 had already traced these signs on 12-14 and stopped at a five-way split, and work landed since has
removed the "never bound" kind on these pages. Before a lane on a symbol opens, read the NEWEST lane on that symbol
and re-score on the current records.

## The count

Sources: Sean's bar truth on the clean-main page records (`read3/on`, main 9138a50c2, no flags), every case looked
at on the 600 dpi page, the ink reader replayed stroke by stroke.

Notes where an accidental is the first thing lost: 21 (Litolff p2 5, p3 13, Brahms p1 3).

- NEVER BOXED: 12 (Litolff p2 3, p3 8; Brahms p1 1)
  - 5: a flat whose bowl is cut off from its upright, or runs into the note -- Clarinets 56; Viola 52, 54, 55, 56
    (four of the five are one viola passage, the same flat repeated).
  - 3: a natural pressed against its note, its ink held by a confident notehead box drawn over sign and note
    together -- Oboes 21, Violin II 21, Violin I 50.
  - 2: a sign under a word -- the Clarinets 18 sharp under *cresc.*, the Brahms Violin 9 natural under the *f*.
  - 2: a natural refused by our own shape limits -- Violin II 49 (uprights staggered), Bassoons 77 (measured too
    tall).
- BOXED, NEVER BOUND: 0 (2.495's two cases, Violin I 39 and 55, are now bound and right).
- BOUND, WRONG KIND: 4, all already written blue -- Clarinets 21 (a sharp boxed as a natural); Bassoons 56 and
  Viola 77 (naturals boxed as flats); Brahms Cello 9 (a natural our ink reader read as a flat).
- APPLIED AND THEN LOST: 0 (every bound sign is applied: 63 on Litolff p2 + p3, 127 on Brahms p1).
- NOT A SIGN BEFORE ITS NOTE: 5 -- Bassoons 53-55 (the A is tied in from bar 52, whose note was read one step
  high); Cello & Bass 18 (the natural stands before the cellos' B; his truth gives it to the basses' B an octave
  lower: 2.545's open question for Sean); Brahms Bassoon 12 (a natural is printed before the note, his truth says
  B-flat: possibly a slip in the truth).
- Signs read right on the same pages: about 60 of 71 on Litolff p2 + p3, 126 of 127 on Brahms p1.
- HIDDEN: on Litolff p2 + p3, 13 accidental-only wrong pitches are written plain in unmarked bars: 10 from the
  never-boxed signs, 3 from the tied bassoon bars.

## Stop decision

Never-boxed holds 12 but splits four ways (5 / 3 / 2 / 2). The largest group, the broken flat, could fix at most 5
of the 10 hidden wrong pitches a sign causes; the landing test asked for 10. Stopped under the brief's rule (more
than two mechanisms share the cases).

Where it could go next, none sized as a lane:
- the broken flat: count the danger side on the print first -- the replay calls 343 seeds "one stem, no bowl",
  most probably note stems, none looked at;
- the natural under a notehead box: the head box's width and the claim order, not the sign reader;
- the sign under a word: the 2.390 case of a sign touching a word's letters.

## Not run

No gather, OCR, pipeline page read or whole-movement load. Two page-level replays of the ink reader, one at a
time, about 2 GB each. No `staged.check`, tests, `judged` or `bar_truth compare` (no code changed).

After the re-gather, the only useful command is a re-count on the new night export:
`python3 -m tools.omr.staged.bar_truth score --plate litolff --page 2 <night export> | grep "accidental only"`
(and `--page 3`; `--plate brahms --page 1`).
