# ROADMAP 2.604 -- a hollow head beyond the staff, found at a stem's end, is kept when its ledger lines are printed

The gate's three lines are in the ROADMAP row; the probe that opened the lane is "Probe AB" in
`benchmarks/loss-ledger-2601-2026-12/FINDINGS.md`, and "Study AC" there says why this lane never moves a head's step.

## Round 1 (2026-12-20 morning; Opus; `origin/lane-2.604` d14aec7da; the lane's numbers, from one ON gather of each page re-adjudicated OFF and ON beside the full re-gather; no gather failures)
- CAUSE: the `unladdered` refusal asked the detector's BOXES whether a ledger line is printed; the detector boxes no line that
  runs through or against a hollow head, so real far heads were refused for "no rung". LESSON: a refusal about ink reads the
  ink. The probe also under-sized the reach: 4 of its 9 `unladdered` heads come from the chord-head rescues (the dyad rescue
  and the chord rings), not the stem-end reader -- the lane covers all three; 2.603's page-own heads are left out.
- EARLIER WORK: 2.255 (`OMR_LEDGER_READ`, OFF) dropped for moving right heads; 2.575: an ink count where the reader already
  reads broke 7 right notes; the 2026-11 ledger-count study: rung boxes miss lines. So this rule only ADDS a head, never a step.
- BUILT, OFF: `OMR_STEM_END_HEAD_KEPT_BY_ITS_LEDGER_INK`. `stem_end_ledger_ink.read` + `gather.gather_stem_end_ledger_ink` file
  `Q.STEM_END_HEAD_LEDGER_INK` after the three head rescues (rungs printed, rungs needed, the weakest rung's length, why the
  count stopped); `notehead_precision._stem_end_ledger_ink_kept` lets the `unladdered` refusal stand down only where the printed
  rungs reach the number today's step needs; a kept head is written blue. Head place, staff lines and rungs: ink; step: today's.
- CONTROLS (real pixels, each shown failing): 6 lost heads refused OFF and kept ON; a Brahms p1 beam piece (kept once "a rung is
  short" is loosened); a Litolff p8 head filed on the wrong staff (a rule asking only "a rung-like row at the head" keeps it);
  a right head unchanged. Fast tier 14,137 passed ON; unset one failure from a page regenerated mid-run, passing on re-run.
  `staged.check` 246, ok. An old record identical ON and OFF.
- PAGES: Litolff p10 notes unwritten -> right 5, ties 2 and a slash unwritten -> right, one tie unwritten -> wrong in blue
  (Bassoon 296); p2 one note unwritten -> right, one tie unwritten -> wrong blue, ONE SLUR RIGHT -> WRONG in a marked bar
  (Flutes 44-45: his tie arrives as a slur once the new head lets the arc bind); p4 one note unwritten -> right, a slur wrong
  -> right, a tie unwritten -> wrong blue; p8 one head kept, blue A flat where he has A (the natural is not read).
  Brahms p1 and p4: files byte-identical. 8 of the 8 `unladdered` lost heads on these pages kept, 7 at his pitch; 0 extra.
- NOT READY: (1) the p2 slur right -> wrong (the arc at a kept head; the arc binding is 2.603's fence this morning); (2) on
  Brahms p1 a hairpin's closed tip reads as 2 printed rungs -- an earlier beam-piece refusal saves it today, but the rule's
  "a rung is short" does not; the never is owed in the reader. The three `disagrees` heads stay refused: the per-box head-ink
  reader calls the ink too wide or tall with the rung in it -- to the ledger ("a head measured with its rung's rows set aside").
  Not read: Litolff p9 (one lost head).
