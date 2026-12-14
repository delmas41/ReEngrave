# 2.511 -- the hollow-only second detector (OMR_SECOND_HOLLOW_DETECTOR) on Sean's bars. STOPPED.
**CORRECTION (round 2): the round-1 lines "unwritten->right 0" and "9 second_only_hollow rows, 9 refused by ink" below are WRONG. The bar_truth table omits the unwritten->right column; counted from the compare rows the one-third arm has unwritten->right 2 chord members (Clarinets bar 55 Ab4, Trumpets bar 52 C5, plain, right) and the 9 second-only rows are 3 refused by ink, 4 narrowed, 2 owned by another staff. Verdict unchanged (STOPPED). Round-2 trace: `per_box_table.tsv`; the text is in the lane's final report.**
Lane-written 2026-12-14. Tree 78b66c876. Pages: Litolff p2+p3 (context p1), Brahms p1 (context p0), `--from gather --cell-map master --tag 20261213-night`.
Weights: oct = scale2110-OLD896 (2.114's), third = 2509-third-s1-revB (pointed by a worktree-local symlink at the flag's DEFAULT_WEIGHTS path; no code changed).
## Cause / lesson
A box counted is not a note written: the second detector's boxes mostly never become notes. In ADJUDICATE a second-only head needs an independent stem or dot witness
(`second_only_no_independent_evidence`), and a hollow box over ink that reads filled is refused (`second_hollow_refuted_by_ink`); with the one-third weights the record
holds 9 `second_only_hollow` rows, 9 refused by ink, 3 with no witness, 0 `second_hollow_confirmed`. Lesson: a detector's recall gain is capped by the downstream witness rule, so measure through the pipeline before building on a box count.
## Litolff p2+p3, OFF -> ON (clean reads, no "worker silent for")
| | oct | third (clean re-run) |
|---|---|---|
| file | rests -1, accidentals -1, pitches ~2, words +1 | notes +2 -1, rests -1, ties +4, slurs -6, words +7 |
| first losses, chord member missing (30 OFF) | 30 | 27 |
| notes one step off (71) | 71 | 70 |
| note missing alone (15) | 15 | 17 |
| extra notes (8) | 8 | 8 |
| pitch unwritten->right / wrong->right | 0 / 0 | 0 / 0 |
| pitch right->wrong | 2 (both blue, Violin II bars 27/28 B3 -> Bb3) | 0 |
| unwritten->wrong plain / blue / marked | 0 / 0 / 0 | 0 / 0 / 0 |
| ties / slurs | tie right->gone 1 (hidden) | tie wrong->right 1 (blue); value right->gone 1 (marked bar); slur gone 4 (marked), right 2 |
| red bars | 17 -> 17 | 17 -> 17 |
| judged right->wrong | 0 of 260 | 0 of 260 (right->gone 1) |
## Brahms p1: oct arm NOTHING CHANGED (845 notes+rests), judged 0. Third arm: the first run's OFF was degraded (752 notes; "worker silent for" in 2 gathers) so its +70 notes etc. are OCR noise, NOT a result. Clean re-run was still going at the time limit (`third2-brahms` in scratch, not read).
## Verdict against the brief: STOPPED. Gains needed >= 10 chord members unwritten->right; measured 0 (at most 3 chord-member first losses fewer, none a note written right on a pitch Sean answered). Plain-unwritten->wrong share is moot (0 gains, 0 wrong). Writing a second-only head BLUE would catch nothing: there is nothing to catch.
## Not run: the print sheet (nothing unwritten->wrong and no unwritten->right exist to look at; the 2 oct right->wrong are blue and listed above); Brahms third clean read; the `compare` first-loss per-item listing beyond totals. The first (degraded) third Litolff OFF gather had 1 silent-worker line, so only the clean re-run is used.
