# 2.451 — a clef change is a clef (STAGED; census only, nothing built)

`lane-2.451` e3044c858, read against main 231fb5892. Written by the manager from the lane's report (hook refused the lane's write).
Crops of the 10 misses + the two scoreboard cases: `out/print/2451/` in the lane worktree (machine-local).

## Cause and process lesson
The row's fault ("a tenor or alto clef read as bass") does not exist: every system-start clef looked at is right. The 2.435 scoreboard's
two "tenor read as bass, written plain" notes (Litolff glyph/16/1/3/13/0 C4, Brahms glyph/5/1/3/1/11 G3) are RIGHT: each has a printed
mid-line bass clef just before it, which we read; the scoreboard's model print look saw only the line-start clef. The Litolff bassoon
bars 159-166 "file F4, print tenor" calls are the same mistake. **Lesson (CLAUDE rule 7):** the row was opened on an unchecked count from
a model's own look -- the manager's error. The 2.245 r2 case (Litolff p8 glyph/8/0/3/4/4) is already fixed (tenor claim at x878, nothing
written on it). The real fault: mid-system clef changes MISSED on Brahms (Breitkopf).

## Census (night 20261210 records + exports vs reference encodings aligned bar by bar; every mismatch checked on the print, ours)
- Litolff: 62 reference changes, all claimed except bar 111 (known, written red/blue, 2.251 parked). 12 wrong-clef notes, 4 plain. Bars
  126-128 are a printed change missing from the encoding; we read it right.
- Brahms: 84 reference changes (one per player part); 10 really missed. Our 38 change claims: none false among those looked at.
  Cost: 85 notes pitched from the wrong clef (46 plain, 39 blue) of ~15.9k; 5 more notes written on clef ink at missed clefs.
- No written note lies inside any claimed clef area on either plate: a clef is read as notes only where it was missed.
- Range witness catches only the horn case (p26 s1 staff 5); a bassoon/cello tenor-bass mix-up shifts a fifth and stays in range.

## The 10 misses, by cause (record's abstention rows)
1. F-clef change with no detector box and no candidate (5): p3s0 Fag x~4600, p6s1 Fag x~1150, p8s1 Fag x~2572, p11s1 Fag x~3334, p19s0 Vc
   x~2486. 33 notes plain-wrong, 4 blue, 2 on clef ink. = 2.251 step 3 parked ("no clean gap on Brahms"; resumes under ROADMAP 2.223).
2. F clef a strong candidate, not read (`f_read_near_its_cut`) (2): p2s1 Vc, p4s1 Fag. 34 notes, all blue (carry past an unread mark guesses).
3. C clef refused as a G clef (`g_clef_shape`) (2): p3s0 Fag + Vc bars 47-48; the "più f" under the clef passes the G-tail witness. 2 notes
   wrong, 3 on clef ink (2.447's 3/0/12 case). Cheapest fix: the tail must be the clef's own connected ink. Not built.
4. Horn G-clef change refused (`g_no_ink_past_the_staff`) (1): p26s1. 12 notes plain-wrong.

Nothing changed in the file; no flag; judged right->wrong 0. Not verified: our print look; 126 Brahms notes in mid-bar-change or
two-player bars not checked one by one; a missed change + return within 4 bars of a same-kind claim could hide from the event match.
Lane recommendation: close as census done; a build for cause 1 belongs with the parked joint body-and-dots fit (2.223).
