# Beams read on the page (ROADMAP 2.402 / 2.419 / 2.407) -- FINDINGS

Earlier rounds' findings are in the ROADMAP 2.407 and 2.419 rows (on their lane branches); this file starts at 2.407 r5.

## 2.407 r5 (2026-12-10) -- past a beam a stem crosses no paper (STAGED GATHER `beam_ink._own_end`)

Cause (print + r4 ON record): of r4's 9 lost beams, 5 (2/0/1/5 x3, 2/0/3/1/0 x2) were one GATHER cause: the stem-end walk crossed one or two
rows of paper past the beam into a letter (an ff's hook under the beam's corner; a p's bowl over the beam) and read a one-stem band or a
second level there. The export breaks a group where a written note carries no beam ink (`groups_sharing_beam_ink`), but the narrowing
that emptied it was wrong upstream. The other 4: 2/1/9/4/8 (a natural's bars stacked as beam levels, 2.419's), and three file-compare
artifacts (onset re-pairing at 13/0/10/5/0 and 13/0/1/8/1; a chord member at 2/0/10/1/7).

Rule: between the levels of its own stack the stem's stroke fills the gap, so paper on the stem's own line past a beam is where it ended;
beyond it only the stem's own stroke going on is still the stem. Stem ends, pp2/13/16 (12,116): rule off == r4 exactly; on, 9 tips
moved, 4 readings changed (all toward the print), 0 moved where nothing stands past the beam.

Read (Litolff 2+13+16, --from gather, tag 20261202-night, tree 7eb7d9ce8, `out/lane-report/2407r5`): red bars 49 -> 48, notes not written
1008 -> 1003, beams +5 -4 ~3, values ~4; judged right->wrong 0, right->narrowed 0, unwritten->wrong 0. Stop rule passed.
Not verified: Brahms, the frozen sample, 2/1/9/4/8.
