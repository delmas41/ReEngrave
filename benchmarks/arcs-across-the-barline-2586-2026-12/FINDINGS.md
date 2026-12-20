# 2.586 -- ties and slurs that cross a barline: traced and grouped, nothing built (2026-12-16)

Lane `origin/lane-2.586` 4d6ba6fa7 (Opus, about 40 minutes; no code, no flag). The lane's numbers, from its own
re-adjudication of the saved records on main 9c1782f55 (ties: Litolff p2 + p3 wrong 23, unread 24; Brahms p1 wrong
10, unread 12; within 1-4 per row of the manager's `now/` score). Filed by the manager. Sheets on the branch, print
only: `out/print/2586-arc-under-the-chord/` (8 tiles), `2586-arc-across-the-line/` (4 pairs),
`2586-next-note-lost/` (4); trace scripts and per-item data in `2586-arc-under-the-chord/trace/`.

## Cause
Of 69 lost ties, 51 are THE NOTE'S LOSS, not the arc's: 36 have their own start note unwritten or a step off
(2.584 / 2.516 / 2.557's ground: the touching hollow heads), and 15 more have the far note unwritten or a step off
(2 because the far page is not in the record); there the arc is usually read and bound, then dropped or written as
a slur (the 4 extra slurs on Litolff p3: Oboes 49, Horns 49 / 50 / 62).
The remaining 18 are the arc's own loss, and its cause is at GATHER: the arc's ink is not read whole where it
crosses printed lines.
- END LOST AT THE BARLINE, 10: 7 Litolff, every one the LOWER arc of a tied two-note wind chord (Flutes 46 / 49 /
  50, Horns 44, Oboes 50, Clarinets 46, Bassoons 46): it runs down into the staff lines and meets the barline, its
  ink merges, and the reader cuts the end short, splits the arc or fuses it with the next bar's; the binder refuses
  with `end_far_beyond_head`, `continues_in_another_curve` or `unread_ink_at_end`. The arc OVER the chord is read
  and written. Clarinets 46 and Bassoons 46 live only as old box pairings retired by 2.305 r9 with no page binding
  in their place. 3 Brahms single-note ties stop beside the barline (Viola 11, Violin 16, Flute 11).
- ACROSS A LINE OR PAGE BREAK, 6: the pickup piece after the clef and key is not read, or two pieces on one side
  make the join ambiguous (2.493's finding).
- NO ARC INK READ AT ALL, 2: Litolff Oboes 44, Horns 62.
Slurs from one bar's first note to the next: 6 of the Litolff p3 losses are `step_between` -- held unread under the
one-step rule (2.460), a known held question.

## Micro test (the lane's; not built)
"An arc that leaves a note and reaches the barline, with the same note first after it, is that note's tie; never to
a different note." Proposes 8 on the three pages: 3 newly right (Litolff Horns 44, Flutes 50 D6, Brahms Viola 11),
1 already tied, 1 WRONG (Brahms Violin I bar 8, not tied in his truth), 1 onto an unwritten note, 1 onto a blue
extra head. Three gained against one wrong: not built.

## Process lessons
The lane's: check the far note before sizing an arc lane. The manager's (OURS): the list showed 47 ties lost at
beat 0 on the wind staves and the crops showed stacked hollow heads; the brief sized the lane on the ARC when the
crop was already showing the NOTE. Third lane today sized on a symptom (2.585, 2.587, 2.586): before a brief, ask
of each item whether the thing it hangs on is written.

## Follow-up asked (see below when filed)
Whether a tie read at one right note can serve as the place to look for its other note, of that pitch (Sean
12-16: knowing where to look).

## Follow-up count: does a tie read at one right note point at the lost note? (the lane, 2026-12-16; `origin/lane-2.586` 47dab8737; matched by place -- an arc end within the lost note's bar and within 3 staff spaces of the right note's height -- not checked on the print)
Of 50 lost ties whose own or far note is unwritten or a step off (Brahms Horn 8 is an extra tie, not a lost one):
ABOUT 30 have an arc in the record from a note the file writes right to the lost note's place. Own note lost (36):
Litolff 15 of 24 (3 only the piece at a line break), Brahms 5 of 12. Far note lost (14): Litolff 10 of 11, Brahms 0
of 3. Of the 20 with no such arc, 12 have no right note to start from (whole chords lost: Litolff Flutes 44, Oboes
49; the Bassoons A3 chain in bars 52-54; Brahms bars 8 and 12, red).
What the about 30 are: 14 the second head of a two-note chord whose other head is right (almost all a step off:
the touching hollow heads), 8 a step-off head with no chord partner, 8 an unwritten note or a rest in its place.
Chains, bars 44-54: the two heads of a chord take turns being lost, each with its right tied partner one bar away;
a chain carries one link and stops where both heads of a bar are lost.
The other side: ties bound today at two different written pitches 0 of 201 (refused as `step_conflict` /
`step_between`); ties with one end on a note the file does not write 9 (4 point at a note in his truth, 5 not
checked). His right ties: Litolff 95, Brahms 99.
MANAGER (OURS): large enough to open (ROADMAP 2.591), but the count is circular at the one-step boundary the page
facts already name (7 ties, 6 slurs where the ends read a step apart): the lane measures what says the arc IS a
tie before anything is built.
