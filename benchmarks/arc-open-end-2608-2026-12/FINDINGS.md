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
