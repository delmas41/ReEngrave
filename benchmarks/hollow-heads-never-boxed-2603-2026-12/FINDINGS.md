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

## Round 2 (2026-12-20 early morning; Opus; `origin/lane-2.603` 7e4030921; the lane's numbers, from fresh small gathers read beside the full re-gather)
- CAUSE: a head found from the ink alone was still treated as fully read in three places downstream -- alone in a bar nothing
  could sum it pushed the notes after it; a dot beside it was decided by it and handed plain to its read stem mate; at a second
  an arc end could bind to it. PROCESS LESSON: ADJUDICATE writes "this head is a guess", but every later rule that counts heads
  has to ask that question itself.
- FIXED, by ink: (1) the half rest (Brahms p4 Timpani 72): a head has ink both above and below its middle; a solid block on
  one line with ink on one side only is refused (`page_own_hollow_heads.rims`, reason `a_solid_block_on_one_line_like_a_rest`;
  control from the real rest's pixels, found again with the cut at 0). The four plain extra notes came from the found half
  note pushing the bar two beats late with no meter to judge it; notes after a lone guessed note in an unjudged bar are now
  written blue (`export._mark_onsets_after_a_guessed_note`). (5) the flat never is read from the ink (`flat_upright`: the
  upright stands on the left; rise 1.81-2.19, foot <= 0.81, right side <= 0.63 measured on Breitkopf's flats; no Litolff head
  passes) and the accidental-box refusal is gone; Clarinet 88 is kept (blue B flat where he has B: a natural boxed as a sharp).
  (4) a dot is never decided by a found head (`rhythm.py`); Bassoon 289 is two plain halves again.
- NOT OURS, to the ledger: Clarinet 296 (its sharp swallowed inside an `ff` box); Clarinet 299 (its sharp arrives over a tie
  lost to the arc fault); Violin 94 (INFER's part majority overrode its own key reading); Cello and Contrabass 169 (a found head
  joins a chord with a quarter head, the bar marked red); Bassoon 168 (its sharp is boxed as two black heads that take beat 0;
  the found head, real -- Sean's tile 10 -- goes to beat 0.5 in blue).
- STILL OPEN: (2) LITOLFF p10, EIGHT right -> wrong (7 ties and slurs plain, Oboe 294's G blue). The binder sorts arc ends into
  columns by x; at a second the heads on either side of the stem become two columns, and a shared stem tip lets it skip its
  "two equally near columns" refusal. The lane stopped under the brief's stop rule (a binder change, not "a guessed head is a
  candidate like any head"). Brahms p1: two "heads" found on the `3` of the 3/8 time signature -- not written, but found.
- PAGES (his truth; u = unwritten): Litolff p2 nothing moved; p4 notes u -> right 1, pitch u -> wrong 2 (blue), ties/slurs +3;
  p6 u -> right 6, one extra in blue (Bassoon 168), ties/slurs +4; p10 u -> right 16, u -> wrong 2 (blue), 8 right -> wrong,
  ties/slurs +18 and -7; Brahms p4 nothing moved (the invention is gone). Brahms p1: not a valid compare (an OCR timeout in
  the OFF gather lost the Horn label). Found: Litolff 31 (28 written; 23 at his pitch, 4 wrong in blue, 2 he lacks at that beat).
- Checks: `staged.check` 246, ok (the refusal's "how close" detail is read by an export census); fast tier 14,149 passed, 2
  failed (a counter registry and the stale data-flow page; fixed, 66 tests re-run; the whole tier not re-run after); old
  record identical ON and OFF.
- MANAGER'S RULING ON FAULT 2 (OURS): the binder is not redesigned inside this lane. Where a found head makes a second with a
  READ head on its stem, it is withheld from the arc ends' columns -- the arcs there bind exactly as with the switch OFF, the
  found head keeps no tie of its own, counted by reason. "Arc ends at a second on one stem: one chord, each arc to the note on
  its own side" goes to the ledger with its both-ways count owed (how many tied seconds we read right today, how many lost).

## Round 3 (2026-12-20 morning; Opus; `origin/lane-2.603` 1043889fb; the lane's numbers, re-adjudicated saved gathers and fresh small gathers beside the full re-gather)
- CAUSE: round 2 placed a found head well and then let it act on what it does not own -- arcs, beats and the meter's ink. One
  gap behind all three: the reader decides a head EXISTS and every later stage treated it as READ. LESSON: a new source of heads
  is checked at every place a head is USED, not only where it is read.
- A, Litolff p10: seven of the eight right -> wrong are back. A found head a step from a read head, both touching one stem by
  ink, is withheld from arc ends (`ownership._found_heads_withheld_from_arcs`, `page_own_hollow_heads.second_on_one_stem`;
  the found head placed by its own reading, `found_head_step`, since the joined ink of two heads gave both one place). Oboe
  294's G was a GROUPING fault: the found F stood as its own event and pushed the G to beat 2; a found head on a read head's
  stem now joins that chord (`export._found_head_joins_its_stem_mate`). Controls from the real stroke maps of three p10 bars.
  LEFT under the stop rule: Clarinet 298 -- the slur 298 -> 299 binds the found G in bar 299, whose stem mate is a far head
  with no step read, so "a second" cannot be told; written blue.
- B, Brahms p1: the two "heads" were the lower bowl of the 9 of 9/8 at a system start, kept out of the file by luck (the key
  signature's claim reached over the numeral). Now refused from the ink: a mark with less than 2.5 spaces of stem is refused
  where numeral ink stands a third above or below it (`stem_run`, `numeral_partner`); control from the real 9's pixels. A fresh
  Brahms p1, OFF and ON, no stall in either log: 0 found, 0 moved.
- C, Bassoon 168 (p6): OFF a plain eighth rest at beat 0 (he has F sharp), a blue F half, a plain slur to 169; ON the same rest,
  the F blue, the found A flat blue in a chord with it, its tie to 169 blue, the slur gone. Every tie or slur on a found head's
  note is now blue (`_with_found_head_arcs`).
- PAGES, OFF -> ON: Litolff p2 nothing; p4 one note unwritten -> right, two pitches unwritten -> wrong blue (Clarinet 88,
  Violin 94: the sign), a tie and a slur gained; p6 six notes unwritten -> right, ONE right -> wrong (Bassoon 168's A flat,
  blue), Cello 169's value right -> gone in a marked bar, three ties and a slur gained; p10 sixteen notes unwritten -> right,
  ONE right -> wrong (the Clarinet 298 slur, blue), two pitches and four ties unwritten -> wrong blue (Clarinet 296, 299 G for G
  sharp; the ties at Oboe 293, 294 and Horn 292, 294 -- what the withholding costs), 14 ties and 2 slurs gained; Brahms p1, p4
  nothing. Found: Litolff 31 (27 at a note he has); Breitkopf 0.
- Fast tier 14,173 passed ON and unset; old record identical; `staged.check` 248 (two new scope findings for the binder's
  stroke-map reads) -- must be 246. ROUND 4 (short): the check, Clarinet 298 (withhold where the stem mate's step is unread:
  "cannot tell" is not "not a second"), what exactly is written at the four blue ties, the LilyPond side; then the landing read
  against a fresh shared reading of main e56c4c8ce.

## Round 4 (2026-12-20 morning; Opus; `origin/lane-2.603` 54b24fbd4, which holds main e56c4c8ce; the lane's numbers, re-adjudicated saved gathers)
- CAUSE: round 3's rule asked only "is this a second?" and skipped the case it could not answer -- where the stem mate's place
  is unread the skip turned "cannot tell" into "not a second". And the colour of an arc on a found head was set by the MusicXML
  writer alone, so LilyPond drew it plain. LESSON: a rule's "cannot tell" branch needs its own control; a colour rule lives
  where both writers read it.
- THE CHECK: the page arc decision declared the stroke map though strokes are filed per bar, excused in round 3 by a known-gaps
  entry. The stroke map is now read at the found head through the head-stem decision's glyph-scope reads, as every other reader
  of it does; the entry is gone (`ownership._found_heads_withheld_from_arcs`). `staged.check` 246, ok; nothing suppressed.
- CLARINET 298: in bar 299 the found G shares a stem, by ink, with a head below the staff read at the stem's end whose place is
  unread; that found head is now withheld from arc ends under its own reason
  (`a_found_head_on_the_stem_of_a_note_whose_place_is_unread_arcs_left_as_read`; `page_own_hollow_heads.arcs_withheld_why`,
  `may_be_a_second`). The slur 298 -> 299 and the G tie are back exactly as OFF. Control from bar 299's real cell (round 3's
  rule lets it through; fails with the stem removed or the mate a third away). Ties and slurs gained unchanged (p4 3, p6 4,
  p10 16); every other scored row as round 3.
- THE FOUR BLUE TIES (Oboe 293, 294; Horn 292, 294): the found head is written blue and carries NO tie; each mate's tie is plain
  and exactly as OFF. The "wrong" is his tie on the found head, not written -- what withholding costs. Side effect left: at Oboe
  294 and Horn 294 the chord's own slur sits on the found head (the chord's first note): blue at Oboe 294, dashed red at Horn 294.
- LILYPOND: ties and slurs on found heads now blue there too (`lilypond._lily_event_marked`), test and control; the Litolff ON
  export compiles.
- PAGES, OFF -> ON: Litolff p2 nothing; p4 one note unwritten -> right, two pitches unwritten -> wrong blue (Clarinet 88, Violin
  94), ties/slurs +3; p6 six notes unwritten -> right, ONE right -> wrong blue (Bassoon 168's A flat), one right -> gone in a
  marked bar (Cello 169's length), +4; p10 sixteen notes unwritten -> right, right -> wrong 0, two pitches blue (Clarinet 296,
  299) and the four ties, +16, lost 0; Brahms p1 and p4 nothing.
- Fast tier 14,179 passed ON and unset; old record identical. LANDING READ QUEUED against the shared reading of main e56c4c8ce
  (`scratchpad/l2603r4/land.sh`; waits for the baseline, then the heavy lock). Open for the landing: Bassoon 168's A flat (a
  real head, his tile 10, scored wrong at its beat in blue; the bar's sharp is boxed as two black heads -- ledger).

## The landing read of round 4 (2026-12-20, 14:05-17:12; `scratchpad/l2603r4/read`; switch ON from GATHER on the frozen sample against the shared reading of main e56c4c8ce; 11,216 s; no word-reader stall in its log; both check pages IDENTICAL): clean on his answers, NOT LANDED -- two side effects on a Brahms page he has not answered
- `lane_report`'s numbers. Litolff (pocket): notes +35 -2, ties +42, slurs +10 -16, red bars 82 -> 79; judged right -> wrong 0;
  his bars (pp 2, 4, 6, 8, 9, 10): pitch unwritten -> right 24, value unwritten -> right 28, ties wrong -> right 11 and unwritten
  -> right 7, slurs wrong -> right 4, a slash 1; right -> wrong 1 (Bassoon 168's real head half a beat late, blue -- accepted by
  Sean, *"Land it"*); unwritten -> wrong 8, all blue (4 pitches, 4 ties). Brahms: notes +5 (dotted halves, blue), red bars
  69 -> 69, his p4 unchanged. Companion pages (Litolff p3, Brahms p1) still to run.
- THE MANAGER'S LOOK at the Brahms changes no answer covers (crops by a helper, `scratchpad/l2603r4-look/`; a manager's look is
  not the print): p8 `8/0/8/7` is a GAIN (OFF had invented a staccato quarter from a tremolo stroke; ON writes the printed dotted
  half with its flat and tremolo, blue); p8 `8/1/0/11` adds the chord's second hollow head, blue. But on p19, where no head is
  found: `19/0/13/4` LOSES A PRINTED FLAT and writes D natural PLAIN where OFF had D-flat (blue), and `19/0/4/9` turns a plain bar
  blue and moves its note to a second voice. A wrong note written unmarked is what he cannot fix; one in eight sample pages is
  several in a movement.
- So "otherwise clean" does not hold and his "Land it" is not used. ROUND 5 (fresh Opus): the cause of both, how often it
  happens in the read's own files, the fix at the cause, proof by re-adjudicating the read's saved ON gathers (no new read).
- LESSON (manager): a landing read's "not judged" list is opened on the plate the lane said little about, before the truth
  numbers are believed; the landing check only sees his answered pages.

## Round 5 (2026-12-20 evening; Opus; `origin/lane-2.603` 4408902d0; no new gather -- the landing read's saved ON gathers re-adjudicated on the fixed and the unfixed tree; the manager re-scored the fixed files and diffed them bar by bar): a refused candidate still acted as a head in two readers
- CAUSE of the two Brahms p19 side effects, both this lane's code. (A, STAGED GATHER) a candidate was found on the bowl of a
  printed flat (bar 118); the accidental reader kept the bowl's ink away from the flat, the flat shrank to its upright and moved
  two steps, nothing owned it and the D was written plain -- the candidate's refusal came later. (B, STAGED ADJUDICATE) a
  candidate at a quarter rest's tail (bar 123) was refused but still counted among the bar's notes: a second voice of rests, F4
  in voice 2, the bar not adding up, blue. PROCESS LESSON: a reader that counts heads by box or class instead of by verdict
  sees a refused candidate as a head; every reader of heads is checked for it when a new kind of candidate is added.
- FIX: `gather.gather_accidental_family` no longer lets a found head block an accidental's strokes
  (`page_own_hollow_heads.mark_found`); `rhythm.adjudicate_event` leaves a refused found head out of the bar's notes. The
  stroke-map cut at a found head's box STAYS (a dry run over every found-head cell: dropping it loses a natural at Litolff p11
  bar 210). Controls on the real pixels and record rows (`test_found_head_takes_no_ink_2603r5.py`, 7, each fails with its fix
  out). Fast tier 14,186 passed with the switch ON and unset; check 246.
- PROOF (manager's own diff and score): the fixed replay differs from the landing read's ON file in ONE bar on Brahms (P5 bar
  123, now equal to OFF) and in none on Litolff; his bars exactly as in the landing read (Litolff pitch unwritten->right 24,
  values 28, ties wrong->right 11 and unwritten->right 7, slurs wrong->right 4; unwritten->wrong 8, seven blue and one in a
  marked bar; right->wrong 1 blue, Bassoon 168; Brahms p4 zeros).
- THE COMPANION PAGES of the round-4 read (manager's score, against the shared companion; 0 stall lines): Brahms p1 nothing
  moved; Litolff p3 pitch and value unwritten->right 3 each, a tie wrong->right 1 (blue), and Oboes bar 49: the G5's tie is
  now drawn as an arc marked "tie or slur unread" and counted not tied (blue) -- the scorer counts the arc as an extra slur in
  a marked bar (right->wrong 1, marked).
- NOT YET PROVEN: fault A in the written file -- the cut-down flat is saved inside the ON gather, so bar 118 needs a fresh read
  of Brahms p19 (round 6). Brahms 25/0/7/1 (an "unread note" word lost beside a found head on the staff below) unexplained.

## Round 6 (2026-12-20 evening; Opus; no code change, lane-2.603 still 4408902d0; one fresh read of Brahms p19 with p0 as context, switch ON then OFF, master cell map; files in the manager's scratchpad `l2603r6/`; the manager diffed the two written files): the page-19 proof passes; one more leak found at arcs
- PAGE 19: P14 bar 118 carries its printed flat again -- D-flat 3 dotted quarter, flat printed, blue, equal to OFF (the landing
  read's ON had D3, no accidental, plain). P5 bar 123 equal to OFF. The fresh ON file equals the fresh OFF file in every mark
  of page 19 (one trace line differs in a witness box's coordinates); OFF equals the landing read's OFF. No stall lines; staff
  names unchanged.
- Brahms `25/0/7/1` is CORRECT: the OFF "unread note" was a detector box on the tremolo stroke of the cello's C3 dotted half
  (bar 135), filed under the staff above. ON finds the half note, its tremolo claims the stroke, the false mark goes.
- A THIRD FACE OF ROUND 5'S CAUSE (ours, at ADJUDICATE): round 3 withholds a found head that sits a second from its stem mate
  from the tie and slur binder, but `ownership._unread_head_ink` still lets the withheld head's box hide its ink from the
  "unread ink at the arc's end" guard. The binder then takes the next head: Litolff p3 Oboes bar 49, the G5's tie is written
  as a PLAIN SLUR on the F5's duplicate box; p10 Oboe, two arcs written as ties on the stem mate. (p10 Horn 292 / 294 is the
  binder's own limit, unread in both reads.) Counted: arcs ending at a found head that IS offered to the binder have their
  kind read 27 of 28 times, against 588 of 743 at boxed hollow heads; 8 found heads are withheld, at 3 the arc moves.
- LESSON: a candidate withheld from a reader is withheld from every list that reader checks -- its heads AND its ink guards.
- NOT LANDED: a plain slur where the print has a tie is "unwritten -> wrong, written plain". Round 7 builds the one change
  (a withheld found head leaves the guard's boxes too) and proves it on the saved gathers and a fresh read of Litolff p3.

## Round 7 (2026-12-20 night; Opus; `origin/lane-2.603` 46b8171f3, main merged in; the saved ON gathers re-adjudicated and a fresh companion read of Litolff p3; files in the manager's scratchpad `l2603r7/`, scored and diffed by the manager): a withheld found head stays unread ink for the arc binder
- CAUSE (STAGED ADJUDICATE, ours; round 6's account corrected): the withheld head's box had already left the guard; its own
  oval claim on the page ink (`page_head_one`, the found head its only member) still marked the ink as claimed, so the guard
  saw no unread ink at the arc's end and the binder took the next head. FIX: a head claim whose read members are all withheld
  claims nothing (`ownership._claim_of_a_withheld_head`); a withheld head is also no other-staff note. LESSON: a withheld
  candidate is withheld from every CLAIM it made, not only from the reader's lists of heads. (Left as it was, and not on any
  case seen: the old detector-curve path `adjudicate_arc_kind` / `_flank_search` never withheld.)
- CONTROLS from real record rows (Litolff p10 Oboe 293-294; p3 Oboes bar 49): disarmed, p10 writes both arcs as ties on the
  stem mate and p3 a plain slur; armed, the arc ends at unread ink.
- PROOF (manager's diff and score): against round 5's fixed files Brahms changes in 0 bars and Litolff in 1 (the "arc: tie or
  slur unread" mark returns at the p10 Oboe bar, as OFF has it); his bars exactly as round 5 -- Litolff pitch unwritten->right
  24, values 28, ties wrong->right 11 and unwritten->right 7, slurs wrong->right 4, a slash 1; right->wrong 1, blue (Bassoon
  168, accepted by Sean 2026-12-20 "Land it"); unwritten->wrong 8, seven blue and one in a marked bar, none plain; Brahms p4
  zeros. Litolff p3 beside its neighbours: pitches and values unwritten->right 3 each, a tie wrong->right 1; Oboes bar 49 the
  G5 written blue, NO plain slur, its arc unread and marked as OFF has it (tie unwritten->wrong 1, blue); right->wrong 0. No
  word-reader stall. Fast tier 14,192 passed with the switch ON and unset; check 246.
- READY TO LAND by the general criteria and his "Land it": nothing right->wrong but the accepted blue Bassoon 168; nothing
  unwritten->wrong written plain; judged right->wrong 0 (round 4's read); Brahms p19 proven by a fresh read (round 6).
