# 2.517 report (lane-2.517, STAGED; four built-OFF flags merged onto main bddb8ae21, read together)

CAUSE / LESSON. Together the four flags give 23 things wrong or unwritten -> right on Sean's three truth pages (the bar is 15), but two of the eleven Brahms moves are wrong and written plain, and BOTH are 2.500's. All eleven Brahms p1 moves are 2.500 (Clarinet bar 10); the other three flags touch only Litolff (12 moves, 0 bad). Lesson: reading together showed no collisions between the four (disjoint kinds and disjoint pages). The only blocker is the one defect 2.500 already had alone: once bar 10 is written, a tie and a slur in it are written plain, not marked. The merged gain is real; one line in 2.500 stands between it and the landing test.

THE MERGE. Real merges of origin/lane-2.473, 2.474, 2.487, 2.500, in that order, onto origin/main bddb8ae21. Only doc conflicts: ROADMAP.md (took main's side each time: main already holds every row) and docs/flags-2026-09.md (kept both rows). No code conflict; ownership.py (2.473+2.474) and export.py auto-merged. Nothing left out. All four flags default OFF. No 2.496, 2.486, 2.456.
Fixes after the merge (docs only): the OMR_SIGN_COLUMN flags-doc cell said "on" and "OFF" in one cell so the predicate/doc test could not read it (reworded: "enabled by 1, true or yes"); added the missing flags-doc row for OMR_DYNAMIC_LETTER_SPELLING; regenerated docs/data-flow.md.

FAST TIER (flags OFF, -n 2): first run "3 failed, 13308 passed, 16 skipped, 6 xfailed in 1403.79s". The 3 failures were exactly the generated-doc freshness tests above (test_flag_docs_match_predicates undocumented, test_flag_triage every-flag-documented, test_flow_map fresh build). After the doc fixes those three files were re-run alone: 12 passed + 14 passed. No second full run (nothing in tools/ changed). The lanes' own tests passed in the full run.

READ. lane_report --from gather, --cell-map master, --workers 1 (arms one at a time), custom sample = Sean's bar-truth pages: Litolff 984073 pages 2,3 (context 1); Brahms 317803 page 1 (context 0). No "worker silent for" in any of the 8 logs. OFF = main defaults, ON = four flags. 4473 s.

TABLE PER PLATE (OFF -> ON)
Litolff p2+3: notes 1310 -> 1311 (+1); accidentals +2; ties +2; pitches ~5; blue marks +3; dynamics +6 -2; words -5. Red bars 17 -> 17. Every red bar (by first-loss reason) 24 -> 23 (partial 6 -> 5). Judged: right->wrong 0, unwritten->wrong 0, wrong->right 0.
Brahms p1: notes 845 -> 845; words -1. Red bars 14 -> 13. Every red bar 18 -> 17. Judged: right->wrong 0, unwritten->wrong 0.
Sean's bars (lane_report):
Litolff: pitch wrong->right 5 (hidden); tie wrong->right 1; dynamic wrong->right 2, unwritten->right 4; everything else 0. right->wrong 0, unwritten->wrong 0, right->gone 0. His 12 naturals: 1 of the 1 on these pages now a natural.
Brahms p1: pitch w->r 2, u->r 1; value w->r 1, u->r 1; rest u->r 1; extra w->r 2; tie u->r 2, UNWRITTEN->WRONG 1; slur (each) w->r 1, RIGHT->WRONG 1. right->gone 0.
Wrong or unwritten -> right: Litolff 12 + Brahms 11 = 23.

NAMED BAD MOVES (both Brahms p1 Clarinet bar 10, hidden = no mark)
1. RIGHT->WRONG slur: a slur from bar 10 beat 0.5 to bar 11 beat 0; Sean has none there. (OFF had a different wrong slur from beat 3.5; ON removed it, wrong->right, and wrote this one from the start note that OFF did not write.)
2. UNWRITTEN->WRONG tie: bar 10 beat 0 Bb4, Sean tied, ON writes not tied. Still there, as 2.500 found alone.
Which flag: 2.500. Settled by an export-only isolation, not by a new gather: re-exporting Brahms p1 from the same ON gathered record with only OMR_NEIGHBOUR_FRAGMENT_NOT_UNPLACED off gives bar-truth right->wrong 0, unwritten->wrong 0 and every other Brahms move 0 (so all eleven Brahms moves are 2.500's). The other three flags are adjudicate-side and are baked into the record, so they cannot be switched off at export; their attribution below is by kind (each flag's own FINDINGS), NOT isolated by a read.
What would mark it: the bar is already marked red ("does not add up: should hold 3, counted 6") but the tie and slur are written plain inside it. A tie or slur whose note sits in a bar written red, or in a bar made readable only by 2.500's neighbour-fragment rule, should be written blue/unread, not plain. That is a change in 2.500's export path; not built here (no new mechanism in this lane).

COMBINED TEST, line by line
- at least 15 wrong/unwritten -> right: PASS, 23 (Litolff 12, Brahms 11). Note 11 of them are in a "marked" bar; the Litolff 12 alone would not reach 15.
- right -> wrong 0: FAIL, 1 (Brahms p1 Clarinet bar 10 slur, 2.500).
- nothing unwritten -> wrong plain: FAIL, 1 (Brahms p1 Clarinet bar 10 Bb4 tie, 2.500).
- judged right -> wrong 0: PASS (0 on 260 + 249 tiles; unwritten->wrong 0).
- red bars not above OFF: PASS (Litolff 17 -> 17, Brahms 14 -> 13).
- fast tier with flags OFF + lanes' own tests: PASS after the three doc fixes (see above).
Without 2.500 (three flags, Litolff only, same read): 12 wrong/unwritten -> right, 0 bad, so the 15 line then FAILS (12 < 15) but every safety line passes.

PER FLAG on his bars (by kind; not isolated by separate reads)
- OMR_SIGN_COLUMN (2.473): Litolff pitch wrong->right 5 (Violin I bar 39 E5 x2 (page 2), bar 55 A4 x3 (page 3)), 0 bad. Consistent with its own finding (naturals beside a sign).
- OMR_ARC_CHORD_NOTE_OWN_TIE (2.474): Litolff tie wrong->right 1 (Bassoons bar 45 C3 tied, page 2), 0 bad. Brahms p1 bar 11 clarinet slur not wrongly bound (its round-1 failure stays fixed).
- OMR_DYNAMIC_LETTER_SPELLING (2.487): Litolff dynamics wrong->right 2 (Violin I bar 22 ff for fff; Clarinets bar 52 ff), unwritten->right 4 (sf: Oboes 43, Clarinets 40, Violin I 42, Violin II 42), 0 bad.
- OMR_NEIGHBOUR_FRAGMENT_NOT_UNPLACED (2.500): Brahms 11 moves in Clarinet bar 10 (pitch 3, value 2, rest 1, extra 2, tie 2, slur 1 wrong->right); and the 2 bad ones above.
Subtotal: 5 + 1 + 6 = 12 from the three Litolff flags; 11 from 2.500 of which 9 good, 2 bad.

BRANCH. origin/lane-2.517 @ 3de0390e8abe6d582e0c1a60bbbcd2d32f466d9f (merged on bddb8ae21; main has since moved to bc878797c, not merged). Not landed, no default flipped.

NOT RUN. A second full fast tier after the doc fixes (the three affected test files re-run alone and pass). Any separate per-flag gather (isolation of the three adjudicate-side flags). The frozen 16-page sample (Sean's three truth pages only, per brief). No tiles cut for Sean (--unjudged-tiles not asked; 24 Litolff changed places are not covered by any judged tile: accidental 2, blue 3, dynamic 7, note 1, pitch 5, tie 2, words 4; the -5 words on Litolff and +3 blue marks / note +1 were not looked at on the print). Not re-merged with main after bddb8ae21. Read artifacts: /private/tmp/claude-501/s/939606582134/scratchpad/r2517/out (report in report.log, unjudged.txt, tiles/), isolation arm in .../r2517/iso_OMR_NEIGHBOUR_FRAGMENT_NOT_UNPLACED.
