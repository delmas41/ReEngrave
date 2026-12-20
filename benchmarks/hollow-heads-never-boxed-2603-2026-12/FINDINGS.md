# ROADMAP 2.603 -- a hollow head the detector never boxes is read from its own ink

Sean, 2026-12-19: *"Put an opus agent on exploring ways to read the slight curve of the broken hollow noteheads."* Shown the
study's twelve tiles: *"1-11 hollow heads 12 is an 8th note and a slur"* (`answers/answers-2603-sheet1.json`, key in
`answers/sheet-key.json`). The study that opened the lane is "Study Z" in `benchmarks/loss-ledger-2601-2026-12/FINDINGS.md`;
its scripts are in the manager's scratchpad `study-curve/`. The gate's three lines are in the ROADMAP row.

## Round 1 (2026-12-20; Opus; `origin/lane-2.603` eb4eb98c7, main merged in; the lane's numbers, the scoring re-run by the manager with `bar_truth compare` on the lane's traced files -- same counts)
- CAUSE: the detector draws no box for these hollow heads and no later reader files a note without one. PROCESS LESSONS: (1) a
  picture learned from a page is checked on the OTHER publisher before it is trusted -- learned from Breitkopf p1's own
  half-note boxes it took 22 flats for heads (a flat's bowl has the shape); (2) a reader that ADDS heads is checked against
  what binds to heads downstream (arcs, beats, dots, accidentals) before a page is read with it on.
- BUILT, OFF: `OMR_HOLLOW_HEAD_LIKE_THE_PAGES_OWN`; the rule in `tools/omr/staged/page_own_hollow_heads.py` (`learn_page`,
  `read_page`), wired by `gather.gather_page_own_hollow_heads` right after the chord-ring rescue (2.444's path: the found head
  enters the bar's box list under the stem-end reader's name, source `page_own_hollow_head`, so ADJUDICATE refuses it where a
  claim holds its ink and writes the rest GUESSED). It runs BEFORE arcs, words and the header claim (its box must exist before
  the per-box readers); those claims are met at ADJUDICATE. Place: ink, through `head_place_ink.place_rows`. Kind: ink (likeness,
  and never as thick as the page's filled heads). Stem: ink, by the existing joiners. The flat never is BY BOX, not ink (a find
  inside a detector accidental box is refused; an ink measure did not separate a flat's bowl) -- it costs one real head
  (Litolff p4 Clarinet 88, inside a sharp's box). NOT FINISHED by the ink rule.
- CONTROLS (real pixels, each shown failing): his tiles 1, 3, 5, 7, 9, 11 found; tile 12 refused as thick as a filled head; a
  clef loop (Litolff p9), a tremolo slash (Mozart p6, refused at 0.65, in at 0.55), a flat (Breitkopf p1), a boxed head. 17 tests.
  Fast tier 14,136 passed with the switch ON and unset; an old record reads identical ON and OFF; `staged.check` ok but TOTAL
  247 (one declared wiring gap: the refusal's "how close" detail, which nothing reads yet).
- LITOLFF pp 4, 6, 10, OFF against ON from GATHER: 30 heads found (his tiles 6 and 10 too, which the study missed); 22 right;
  3 at the right step without their accidental (Clarinet 296, 299 G for G sharp; Violin 94 B for B flat), blue; 1 at the wrong
  beat (Bassoon 168), blue; 4 not written (one refused by the claim test; Clarinet 168, Cello 169, Contrabass 169); 0 not in his
  truth. GAINED: pitch unwritten -> right 23, value 24, ties wrong -> right 12 and unwritten -> right 8, slurs wrong -> right 5.
  LOST: p10 EIGHT moves right -> wrong written plain (2 ties, 5 slurs, 1 extra note: Horn 292/294, Oboe 292-294, Clarinet 298)
  -- where the found head makes a second with its stem mate it gets no tie, and the second arc binds to the mate as a slur; Oboe
  294's G moved to beat 2; Bassoon 289 a dotted value written plain (a dot joined the new chord; not traced); p6 Cello 169's
  value right -> gone in a marked bar.
- BRAHMS p4: ONE head found and it is an INVENTION -- a half rest on the Timpani staff, bar 72, likeness 0.656 against the 0.65
  cut; written blue, but four plain extra notes follow from it: right -> wrong 6, right -> gone 3. The reader has no "never
  over a rest" (crop `out/print/2603-r1/brahms_p4_timpani_bar72.png`).
- NOT READY. Round 2 brings what is built to its landing: the rest never, the arc at a found head in a second, the accidental
  and the dot at a found head, the flat never from the accidental's own ink, check back to 246.
