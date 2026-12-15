# 2.474 — each note of a chord carries its own tie (STAGED ADJUDICATE; flag `OMR_ARC_CHORD_NOTE_OWN_TIE`, OFF). LANDING TEST: FAIL

Manager-written from the lane report of 2026-12-13. Branch `lane-2.474` 2b6258734, not landed. Truth: Sean's answered bars and p0 labels.

## Cause and lesson
- The ROADMAP row (from 2.470's grouping) assumed the binder ties only one note of a two-note chord. THAT IS NOT THE MECHANISM. The binder
  (`closest_binder`) already sends a dyad's upper arc to the top note and the lower arc to the bottom note. Traced one by one in the
  record, most of the ~20 missing dyad ties are not binding faults: head boxes sitting off their ink, notes of a second never read, arc
  runs cut or never read, one export drop. Two Litolff misses were refused by the "end too far past its note" limit; one is fixed.
- **Lesson (lane):** the label "DYAD: the other note is tied" grouped cases by what they LOOKED like, not by where each was lost. Trace
  each case's refusal in the record before sizing a lane.
- **Lesson (manager):** I opened this build on 2.470's grouping after looking only at whether both ties are PRINTED (they are) -- not at
  where each was lost. CLAUDE s2 rule 7 (check a count before it opens a lane) and "small test before a lane" (Sean 2026-11-16) both
  applied and I skipped them. The upstream source is the chord's HEADS (2.454: chord member never boxed 24, one step off stacked heads 22;
  2.470: ~67 arcs wait on an unwritten note), not the arc binder.

## Cases (OURS, from the record and plain print crops)
- Litolff p2 Bassoons 45 C3, lower tie: refused by 0.03 space past its note. NOW A TIE.
- Litolff p2 Flutes 46 C6, lower: still refused; with the other arc as witness the two notes read as different pitches -- the head boxes
  on this ledgered dyad sit about half a space off the ink.
- Litolff p2 Clarinets 44, 46 A4: the two notes' positions read as different steps (position reader); cell 13's upper head not boxed.
- Litolff p2 Oboes 44, Horns 44; p3 Oboes 50: the end lands on ink no note was read from (`unread_ink_at_end`). Cannot tell; left.
- Litolff p2 Bassoons 46 Eb3: no arc read at all (GATHER).
- Litolff p3 Flutes 49, 52, Horns 49: the arc is cut at the staff lines, or a chord's lower note is unread.
- Brahms p1 Flute 11: both ties bound and marked written; EXPORT drops one (outside the fence).
- Brahms p0 P185 / P189: one head boxed twice, half a space apart, so the two ends read as different steps (head identity).
- Litolff p3 Clarinets 50-51, 54-55: tied dyads that were written as slurs across the two pitches. NOW HELD UNREAD ("arc: tie or slur unread").

## Rule built (a musician's words)
Where two arcs leave one two-note chord for the same next two-note chord, one above and one below, the upper arc is the upper note's and
the lower arc the lower note's; the other arc is the second witness, so a lower tie that hangs a little farther under its note than a lone
arc may still binds -- written only if the two notes then read as a tie. NEVER: one tie for both notes; a tie joining two pitches; a second
tie on notes already tied; a chord of three or more notes; across two different chords or with both arcs on one side; where the end hangs
more than 0.25 space past the lone-arc limit or its other end was reached from far off.

## Measured (20261213-night records, adjudicate only, no gather)
- Litolff p2: one tie gained. Per note ties right 44 -> 45; official scorer ties 50 / 4 / 17 unchanged, slurs 14 / 1 / 1 unchanged.
- Litolff p3: extra slurs 8 -> 6 per note; official slurs wrong 16 -> 12 (right 67, unread 31); ties 44 / 7 / 20 unchanged.
- Brahms p1 and p0: exported file identical (p0 ties 0 wrong / 37 right / 7 unread; slurs 3 / 33 / 6; notes 2 / 376 / 6).
- Frozen sample (shared lane report): Litolff ties +3, slurs -7, words +8 -1; Brahms ties +2. Red bars 84 -> 84, 74 -> 74; unread bars
  30 -> 30, 6 -> 6; blue 883 -> 883, 466 -> 466; notes not written 2046 -> 2046, 2889 -> 2889.
- Judged right->wrong 0 on the final build. The FIRST build turned one of Sean's answers right->wrong (his Brahms p1 bar 11 clarinet slur
  bound as a second tie onto the bassoon chord below); the reach limit and "never a second tie" fix it.
- Off the truth pages 11 arcs changed: 3 ties gained (Litolff p8 Flutes, p10 Oboes; Brahms p8 Oboe), 1 uncertain (Brahms p19 Flute), 7
  slurs held unread (Litolff p4 Clarinets, p6 Trumpets, p10 Bassoons, p10 Horns x3, p11 Oboes), 1 relabel. CHECKED RIGHT by the lane on the
  print: 9 of the 10 printed. CHECKED WRONG: none. NOT CHECKED: Brahms p19, the p11 relabel. Sean checked nothing. Not a seeded 12.

## Landing test (fixed in the row)
Ties right +12 on truth pages: FAIL (+1 per note, +0 official). Ties wrong do not rise: PASS. Extra slurs do not rise: PASS. The 6 Litolff
p3 extra slurs go: FAIL (2 went). No truth slur becomes a tie: PASS. Judged right->wrong 0: PASS. Changed arcs listed and a seeded 12
checked: PARTLY.

## Where the real fixes are (outside this lane)
Head position and identity on ledgered dyads and seconds (ADJUDICATE position reader); chord notes never read (GATHER; 2.469's ground);
the Brahms p1 Flute 11 tie EXPORT drops. Crops in the lane worktree `agent-acdb25a71eb56b700/out/print/2474/`. 285 arc tests pass (12 new,
from real record numbers); `staged.check` 251.
