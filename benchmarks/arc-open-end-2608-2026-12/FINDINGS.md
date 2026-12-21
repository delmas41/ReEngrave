# A slur's open end from the slur's own line (ROADMAP 2.608)

The rule is Sean's (2026-12-20, `docs/page-facts.md`): continue the curve of the slur past its tip; it runs into the note it
belongs to -- *"No, trust it."* Opened on Probe AK's three lines (`benchmarks/loss-ledger-2601-2026-12/FINDINGS.md`).
STAGED path only. Switch `OMR_ARC_OPEN_END_FROM_ITS_LINE`, OFF.

## Round 1 (2026-12-20; Opus; `origin/lane-2.608` f45c9d0ea, main not merged; one ON gather each of Litolff p4 and Brahms p4, re-adjudicated OFF and ON on the same gather; files in the manager's scratchpad `l2608/out/`, scored by the manager with `bar_truth compare`): built, and stopped on its stop rule -- three slurs bound one note too far
- CAUSE of the open ends, in the code: the binder answers "is the note reached?" from head BOXES and box-joined stem tips
  (STAGED ADJUDICATE), and takes a run's end from where the tracker carried the line on through claimed ink (STAGED GATHER
  `_extend_through_claims`), not from where the slur's own line ends.
- BUILT (OFF): `staged/arc_open_end.py`; GATHER files the arc's own tip beside the old ends (`page_arcs.read_runs`, `tip_ends`,
  `tip_why`, `tip_ink` -- ink); ADJUDICATE names the notes at the tip by ink -- head ink, stem ink, beam -- from the page
  stroke map (`notes_of_page`, `witness_of_run`); which member of a chord is bound is ink centre, else BOX centre (not
  finished by the rule "boxes identify"); a separate pass after every other binding rule (`ownership._open_ends_after_all`),
  only for ends the others left open; a curve-only end is written blue with the words "slur end: its curve carried on".
  Controls on real pixels for three run-on tips (Horn 84, Horn 88, Cello 90-93) and the two-notes-in-reach silence. Fast tier
  14,134 passed unset and ON; check 246. The lane added its phrase to `bar_truth.OUR_BLUE_REASON_WORDS` (the truth
  session's file: to be told at landing).
- WHAT IT DID ON HIS BARS (manager's score). Litolff p4: no note, tie, pitch or value moved; slurs unwritten -> right 2 (both
  in marked bars); UNWRITTEN -> WRONG 4 -- three written plain (Violin 100, Violin 104, Viola 107: his slur joins two
  eighths, beat 0 to 0.5; ours runs on to beat 1) and one in a marked bar (Violin 101-102); right -> wrong 1 blue (an extra
  slur Violin 94 -> 95 where he has none). Brahms p4: one slur unwritten -> right (marked bar), nothing wrong. The file gained
  11 slurs on Litolff p4 and 1 on Brahms p4.
- WHY THE THREE: the new rule asks "touches" (ink within 0.7 of a staff space) before "stands over"; on a short slur over a
  pair of eighths the tip ends between two notes and the next head is within reach (bar 100 at 0.699). The rule as built is a
  reach, not his rule -- his is the DIRECTION of the curve at its tip.
- PROCESS LESSON: Probe AK's dry run ("reads 53, changes 0 right") used the probe's own finding of heads, not the pipeline's
  page stroke map, and did not carry over. A dry run that opens a lane names the notes with the pipeline's own ink.
- NEXT (round 2, bringing what is built to a landing): the end is the note the continued curve runs into -- "stands over" and
  the curve's direction before any reach; real-pixel controls from the three; then every one of his answered pages both ways.

## Round 2 (2026-12-20 night; Opus; `origin/lane-2.608` a17f497ed, main merged; switch OFF; nine truth pages each gathered once with the switch ON and re-adjudicated OFF and ON on the same gather; the lane's table, not yet re-scored by the manager): two of the three mended; the count on every answered page; one real question
- CAUSE of round 1's three, corrected: not only the order of the tests. On Violin 100 and Viola 107 the slur's own ink curls
  on past where the tracker stopped; that upturn was filed as a separate stroke, so the look straight up from the tip stopped
  on it. And on Litolff one blob of ink can hold two noteheads and was credited to one. PROCESS LESSON: account for ALL of a
  mark's own ink, and say whose each piece is, before reading where it points.
- THE RULE AS BUILT: (1) the tip on its note's ink -- READ; (2) else the first ink straight over or under the tip, if it is
  one note's -- READ; (3) else the first ink the carried curve meets, if it is one note's -- GUESSED, blue. Open whenever two
  notes, ink two heads share, ink that is no note's, or a chord met at its stem. Round 1's 0.7-space reach chooses nothing;
  a chord's member is read by ink (the box-centre fallback is gone). Controls on the real pixels of six cases (24 tests).
- TWO NUMBERS REMAIN AND ONE DOES NOT HOLD: "straight over" may reach 2.0 spaces -- on Brahms p1 right ends (1.08, 1.14, 1.59,
  1.78) and wrong ends (1.31, 1.63, 1.69) INTERLEAVE: a distance does not separate them (wrong axis; not tuned). The curve
  is carried up to 4.0 spaces: right ends to 1.40; the wrong ones (0.83 to 2.22) are all blue.
- THE COUNT, nine truth pages (his slurs 249, his ties 676): slur ends unwritten -> right 14, wrong -> right 1; unwritten ->
  wrong 2 (Litolff p3 Viola 77 plain: both ends at his beats, the start note itself blue at a wrong pitch; Brahms p1, one in
  a marked bar); right -> wrong 4 (three blue extras: a flag read as an arc, a curve that misses its own unread hollow note,
  ink that is no slur; one plain, Brahms p1 Viola 18, two stacked slurs on one figure); ties +5, -2 (Brahms p1 Viola 17 and
  Flute 12, the tie's end over a two-note chord). No note, pitch or value moved. Fast tier 14,146 ON and unset; check 246.
  THE LANE'S SIZE IS ABOUT TWENTY ENDS ON NINE PAGES, not Probe AK's 53 on five.
- A REAL QUESTION FOR SEAN (asked 2026-12-20 night with a crop of the full-size scan, `out/print/questions-1220/`): Litolff p4
  Violin bar 104 (and 106, the same shape). His answer: "slur over the first 2, staccato over the next". The slur's tip has
  passed just beyond the second note's head, and its continued curve runs down into the THIRD note. His rule's recorded scope
  is a slur that STOPS SHORT of any note; this one does not stop short. Left open and unwritten until he says what on the
  page tells him.

## Round 3 (2026-12-20 late night; Opus; `origin/lane-2.608` 526977bbc, main merged, NO pipeline change; the lane's numbers by its own scripts in `benchmarks/arc-open-end-2608-2026-12/r3/` on the pipeline's own tips and note ink, from the nine saved single-page gathers; not re-run by the manager): Sean's narrowing measured before anything is built
- WHAT WAS ASKED: Sean, shown Violin 104, said a slur over close-set notes just covers them, that this one "only barely just goes past the second note", and that the cases where the curve is continued go "significantly more past the note"; our three-line reading was confirmed by him the same night (DECISIONS). The manager's brief turned "barely" into a SHARE OF THE WAY to the next note. That was the manager's axis, and it is the wrong one.
- MATCHED: 198 of his 224 one-page slurs and 422 of 467 ties, 1,146 ends (37 with no note of ours at his beat, 34 with no arc of ours; 26 ties run into the next system or an unanswered bar). His notes are matched to ours BY ORDER IN THE BAR: our written beats are wrong at Violin 106 (two notes at beat 0). 55 ends fell back to the box (Litolff merges neighbouring heads into one piece of ink) and are flagged.
- THE SHARE OF THE WAY INTERLEAVES on Litolff slurs: ends on the note just passed reach 0.49 (Violin 106); ends that go on start at 0.38 (Violin 90-93) and 0.41 (Cello 88-89, his first "continue the curve" case). Brahms is clean but for two (0.85, 0.93). Ties interleave on both plates.
- HOW FAR THE TIP HAS GONE PAST THAT NOTE'S OWN INK, in staff spaces, SEPARATES SLURS ON BOTH PLATES: ends on the note at most 0.25 (Litolff) and 0.48 (Breitkopf); going on from 0.57 and 0.64. This is what he said in plain words -- barely past, against well past. The gap between the two sides is 0.09 of a space across both plates, two wide-set covering ends sit above it (0.68, 1.09), and the number is fitted on our two plates: it may narrow, never decide (CLAUDE.md section 4). TIES DO NOT SEPARATE on it (Breitkopf Clarinet 10, two voices, 0.17): a tie's end is not this rule's.
- HIS OTHER WITNESSES, both ways: the next note carries a mark of its own where the slur stops before it, Litolff 32 of 139, Breitkopf 26 of 166; the end note itself marked inside the slur, 3 of 160 and 15 of 183. In Litolff's doubtful band a marked next note stood outside the slur 16 times and inside 2; 16 of 19 covering ends there had close-set notes (under 2.5 spaces), 43 of 50 going-on ends wider. Witnesses, as he said; neither decides.
- DRY RUN on the ends the binder left open (right / wrong / open), round 2 -> "past its ink by at most half a space": Litolff slurs 15/4/11 -> 18/2/10; Litolff ties 4/0/10 -> 4/2/8; Breitkopf slurs 6/0/10 -> 6/1/9; Breitkopf ties 4/1/2 -> 3/1/3. Asked also of ends the binder had ALREADY bound, 19 right ends would go wrong, 18 of them through the carried curve: the rule is for open ends only.
- THE TWO LOST TIES OF ROUND 2 HAVE ONE CAUSE: the "straight over or under the tip" look bound a TIE's run to the wrong head (Breitkopf p1 Viola 17: D4 in place of the tied F3; Flute 12: the A-flat of a second in place of B5), the run was written as a slur, and export (`export.py` near line 5785) replaced the detector's tie with it.
- MANAGER (ours): the lane is small and known -- about twenty slur ends on nine pages. What is left to bring it to its landing read is one round: (1) the straight-over look goes; a slur's open end that has passed a note's ink by a little ends on that note, GUESSED; (2) the carried curve only for a tip out in the gap, GUESSED; (3) a tie's run is never re-bound by this reader. The twelve-tile sheet the lane made is not sent to Sean: its crops do not say which slur is meant, and his words already name the axis the measurement found.

## Round 4 (2026-12-21 night; Opus; `origin/lane-2.608` c234e7a63, main merged, switch OFF; the nine pages re-adjudicated OFF and ON on the round-4 tree from the round-2 saved gathers; the table below RE-SCORED BY THE MANAGER with `bar_truth compare` on the lane's written files): the rule Sean confirmed, built; the landing bar met on nine pages
- CAUSE AND LESSON (the lane's): round 2's look "straight over or under the tip" had no boundary -- it re-bound TIE runs to the wrong head and export wrote slurs over the detector's ties. A reader names, up front, the marks it will not touch, and reads that from a fact filed BEFORE it: here the detector's class at GATHER. Reading the decided arc kind or tie pair at the binding closed a loop with `settle_page_arc_by_sounding` (the fast tier caught it: `test_staged_cause_reads_effect_2_356`).
- THE RULE AS BUILT: a slur's open end whose tip has run a little past a note's own ink ends on that note -- GUESSED (blue), the next note kept as its other choice. Where the tip stands out in the gap the curve is carried on. NEVER where two notes stand at that place; never where the note has no ink of its own; a tie is not this reader's (a run whose witness box the detector read as a tie, or that re-binds to one pitch on neighbouring notes, is left as the binder left it). The number beside the rule: 0.5 of the arc's own staff space (ends on the note up to 0.25 Litolff, 0.48 Breitkopf; goes on from 0.57 and 0.64 -- round 3). INK OR BOX (the lane's): the tip, how far past, and the note's own ink are ink; WHICH note was just passed is found by box centre -- a box used to look, no value read from it.
- THE COUNT, nine truth pages, OFF -> ON (manager's re-score): slurs unwritten -> right 6 (Litolff p4 two, p9 one, p10 two; Breitkopf p4 one), wrong -> right 1 (Breitkopf p1); unwritten -> wrong 1, blue (Litolff p3 Viola 77: both ends at his beats, the start note itself blue at a wrong pitch Eb4 -- upstream of this reader); right -> wrong 3, all blue extras where he has no slur (Breitkopf p1 Viola 18, two slurs stacked on one figure; Breitkopf p1 Violin 16, ink that is no slur; Litolff p6 Horn 168, the curve carried into the next note). Nothing plain wrong; ties 0 gained 0 lost; no note, pitch, value or rest moved. Round 2 gained 15 and lost two ties: the tie guard leaves about 90 runs exactly as the binder left them (Violin 90-93 among them) -- that is the price of losing no tie.
- TWO CONTROLS NOT MET: Litolff p4 Violin 104 and 106 (the case Sean ruled on) stay OPEN, not blue on the second note: Litolff's merged ink leaves the second note no ink of its own, and the box is never used. This is the pocket scan's fault, to be re-read on the full-size plate (2.606), not patched here.
- CONTROLS (43 tests on real pixels, each failing with its guard removed): Violin 100, Viola 107, Violin I 38 end on the note just passed; Cello 88-89 and Violin 90-93 go on, and widening the number takes the wrong note; Violin 94 and 101-102 stay open; Viola 17 is left alone by the tie guard; Flute 12 (the detector called its tie a slur) stays open on its own.
- GATES (the lane's runs): fast tier 14,235 passed with the switch ON and unset; check 246; `flow_map --check` current. NOT DONE: no crops looked at; the full frozen page sample not read (that is the landing read); GATHER still files the unused "over" look (removing it is a GATHER change, left).
- MANAGER (ours): the lane's own bar (nothing plain wrong, no tie lost) is met; the 12-14 general criteria as written are NOT (three right -> wrong, though blue), so its landing is Sean's to say once the frozen sample is read. Seven slurs right for four blue wrongs on nine pages: a small lane, as sized in round 2. It added a phrase to `bar_truth.OUR_BLUE_REASON_WORDS` -- the truth session is told at landing.

