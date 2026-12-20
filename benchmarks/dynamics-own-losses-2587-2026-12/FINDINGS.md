# 2.587 -- the dynamics' own losses on Sean's three pages: round 1, trace and count (2026-12-16)

Lane 2.587 (Sonnet, 16 minutes; nothing built, branch empty; scripts and one crop per item under
`scratchpad/l2587/`). The lane's numbers; filed by the manager. The manager looked at the `sf` montage only.

## Cause
All 30 first losses sit on ink the dynamic does not have to itself: staff lines, the `s` tucked into the hook of the
`f`, a neighbour letter, another mark's letters. ADJUDICATE and the detector count BOXES (class, overlap, width),
not ink. Two causes, not many small ones:
(a) THE LETTERS CANNOT BE COUNTED FROM BOXES WHERE THE INK IS MERGED, 20 items. `sf` 9 (Litolff p2 Flutes 39-42,
    Bassoons 39, 42: no `s` box, one `f` box covers the whole `sf`; Trumpets 43: the `s` boxed as `f`, written
    `ff`; Viola 39: the `f` boxed twice, abstained); `ff` written `fff` 2 (Oboes 22, Clarinets 22: three boxes on
    two interlocked `f`; `_drop_union_boxes` skips them, the inner box is 3.05 spaces wide against a cap of 2.9);
    `pp` written `ppp` 1 (Brahms Violin 21); a printed `p` never boxed or withheld 8 (Litolff Oboes 32, Clarinets
    32: inside the staff lines; Brahms Flute 9, Oboe 9: withheld as "inside an unread line", see 2.588; Clarinet 9:
    no box, and whose `p` it is needs a tile; Bassoons 18: the `p` of "p cresc." goes to the staff above; Bassoon
    13 and Horn 22: in the gap, 2.558's open case).
(b) LETTERS OF UNCLAIMED TEXT ARE WRITTEN AS DYNAMICS, 9 items: a dynamic-class box on `espr.` (Brahms Viola 11
    `fp`, Violin 11), `dim.` (Flute 19), `tr` (Viola 8), a flag's hook (Horn 8), rehearsal "A" (Flute 20), the
    player number (Clarinet 15), a bar number and "a 2." (Litolff p3). No score cut separates them (wrong 0.28-0.86,
    right down to 0.29).
One bar-truth slip: Brahms Flute 13 `p` is real (DECISIONS 2026-12-15).

## Sean's closer look (DECISIONS 2026-12-16), step (i), counted
Of the 24 lost items with a printed truth, another staff of the same system reads a dynamic right at the same place
for 18. Not reachable: Horn 22, Violin II 26, and the 10 extras. The other side: 31 places have a right dynamic,
and the look would also be sent to 162 answered staff-places where nothing is printed (about 9 chances of a false
dynamic per reachable item). For about 11 of the 18 the ink is a `p` inside the staff lines or an `s` in the hook,
so the same detector at a lower bar may not see it. Step (ii), the look itself on the print, was NOT run in round 1.

## Process lessons
Group by cause, not by symptom (the manager's three groups by eye were symptoms). A replay with a GATHER flag set
at ADJUDICATE is not a control (`OMR_UNREAD_WORD_SIBLING=0` changed nothing because it acts at GATHER).

## Round 2 (2026-12-16; the lane's count from the record; the reader test was NOT run)
Of the 18 reachable losses, the right letters are ALREADY BOXED in the saved record for 10 and lost afterwards (by
ownership, by box counting, or by the unread-line gate): Brahms Flute 9, Oboe 9, Clarinet 9, Bassoon 13 `p` #1,
Violin 21; Litolff Oboes 22, Clarinets 22, Bassoons 18, Viola 39, Flutes 40 (a 0.05 box only). No box for 8: the
`s` of `sf` at Flutes 39, 41, 42, Bassoons 39, 42, Trumpets 43 (boxed `F`); the in-staff `p` at Oboes 32,
Clarinets 32. Lesson (the lane): before asking for a second look, count what the first look already holds.
BRAHMS BAR 9 (tile `out/print/2587-clarinet-bar9/` on `origin/lane-2.587`, print only; the manager looked): every
woodwind staff has an `f` under its first chord and a `p` at its tied notes; on Flute, Oboe and Clarinet the bar
holds two voices and the `p` stands ABOVE the staff beside the upper voice's notehead. The gap rule gives it to the
staff above, so it is lost; the owner's bars have it on the staff below. This is the two-voice case the page facts
call not built -> ROADMAP 2.590. The Clarinet 9 truth stands; no tile question arose (his bars answer it).
NOT DONE in round 2: none of the three readers was run on a crop (the lane's ink counter shattered letters by
taking out long horizontal runs); the same-ink box rule was not built (the record holds boxes, not ink; it needs
the ink at GATHER). -> round 3, a fresh agent, the reader test alone.

## Round 3 (2026-12-16; a fresh Opus agent; THE READER TEST, nothing built; `origin/lane-2.587` d9d176f4c; scripts and raw output `scratchpad/l2587/r3/`)
Sean's question: *"Are we more likely to find something if we know where to look for it?"* Three readers on crops
of the three page rasters at (A) 12 named losses, (B) 140 dynamics the file writes right, (C) 161 answered
staff-places with no dynamic where a sibling staff has one. The look is a band at the sibling's x, 3.5 spaces
either side, from 1 space above the top line to 5 below the bottom line (the staff is in the band because on
Litolff p2 the `sf` and `p` stand inside the lines). Cut 0.25.

| reader, band at the sibling's place | (A) 12: right / wrong / nothing | (B) 140 right | (C) 161 empty, hits |
|---|---|---|---|
| detector at 16 px a space (working scale) | 2 / 5 / 5 | 127 | 8 |
| detector at 24 | 1 / 5 / 6 | 76 | 9 |
| detector at 32 | 0 / 4 / 8 | 41 | 9 |
| detector at 10 (letter_look's scale) | 5 / 5 / 2 | 129 | 8 |
| detector at 10, staff lines out by the record's rows | 5 / 5 / 2 | 125 | 7 |
| Tesseract + Surya through the lexicon | 0 | 0 | 0 |
| ink counter (the lane's) | 1 / 9 / 2 | 30 | 26 |

- Right at 16: Viola 39 `sf`, Brahms Violin 21 `pp`. At 10 also Bassoons 39 and 42 `sf` (the `s` at 0.71, 0.79)
  and Oboes 32 `p` (0.39). At 0.5 the look at 10 drops to 3 right.
- ON THE DYNAMIC'S OWN BOX, lines out, at 10: 7 of 12 right, both `ff` included -- but that needs the box known.
- NO READER AT ANY SCALE reads the `sf` printed inside the staff lines (Flutes 39, 41, 42) or the Trumpets 43 `sf`
  lying on the next staff's top line.
- The 8 hits at empty places: 3 FALSE, all letters of `espr.` on Brahms bar 11 (2 of them the file already writes
  today; 1 new); 5 REAL printed dynamics the bar truth does not hold (Litolff p2 Flutes 18 `p`, 19 `f`, 22 `ff`;
  Oboes 18 `p`, 19 `f`: "p cresc. f" under both staves; sheet `out/print/2587-r3-flutes-oboes-bars18-22/` on the
  branch) -- bar-truth slips or ownership questions.
- The words path cannot read a bare dynamic: `direction_lexicon.lookup` refuses `p`, `sf`, `ff`, `pp`; Surya is
  empty on nearly every tight crop. The ink counter failed its control and answers nothing.
ANSWER (the lane): a look at a named place reads 2 of the 12 the page-wide read missed at the usual scale and 5 at
a smaller one, at the cost of 1 new false dynamic in 161 empty places. What it cannot reach is ink that is not a
letter on its own: the `s` in the hook, a letter inside the staff lines.
LESSONS: count a reader against its control before reading its answer (a spelling rule that dropped a letter boxed
inside another hid the `s` of every `sf`); the words path was never a reader for bare dynamics.
MANAGER (OURS): on the (B) control the crop look reads 125-129 of 140 that the page-wide read has right, so it can
only ADD to the page read, never replace it. A build would be a second look by the production detector at 10 px a
space (as `letter_look`, 2.107) -- on each dynamic's own box, and on the band at a sibling's place -- filing its
letters under its own reader name; ADJUDICATE refuses letters inside a word. Not built; GATHER slot taken.

## Round 3 follow-up: the own-box look on the control (2026-12-16; saved results only) -- NOT CLEAN, LANE CLOSED, NOTHING BUILT
The same own-box look (detector at 10 px a space) on the 140 dynamics the file writes right: lines out 127 same /
4 different / 9 nothing; lines in 130 / 3 / 7. The disagreements: Litolff p2 Cello & Bass 18 `p` read `mp`,
Violin II 40 `sf` read `f`, p3 Trumpets 52 `ff` read `f`, Brahms p1 Violin 21 `pp` read `p` -- three of the four
are the look losing a letter in merged ink, the same fault it fixes elsewhere. On all 152: right->wrong 4,
wrong->right 7, 12 places would be written blue (4 of them right and plain today). The 7 wins also rest on a box
hand-placed for the 12 named places. MANAGER: three rounds, nothing built; closed.
