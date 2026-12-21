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
