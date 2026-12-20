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

## Round 2 (2026-12-20; Opus; `origin/lane-2.604` 883484397, which holds `lane-2.603` 54b24fbd4 and main e56c4c8ce; fresh small gathers, no stall in any log; the page rows below were re-scored by the manager on the lane's traced files and agree)
- CAUSE: both faults decided something without reading the mark's own ink. The p2 slur was chosen by comparing BOX places
  where the kept head's own place is unread; the hairpin passed as rungs because the rung test asked only that ink crosses the
  head's width, not where the stroke stops. LESSON (the manager's): the ruling in the brief ("a kept head never takes an arc
  end a read note held") was drawn from one case; tried on every page it brings back p4's wrong OFF slur. A ruling gets that
  try on all pages before it is built. That half was WITHDRAWN.
- A, Litolff p2 Flutes 44-45: OFF the bar is red and the arc is marked "tie or slur unread"; round 1 wrote a blue E flat with a
  PLAIN slur to 45 (he has a tie); now the blue E flat with the arc marked unread. The kept head took an end that was OPEN; the
  slur came from two box places 0.56 of a space apart. Rule: where a kept head's place is unread, different box places leave the
  arc's kind unread, never a slur (`ownership._page_binding` -> `stem_end_ledger_ink.arc_relation_at_kept_head`). The kept
  head's end of an arc is blue (`export._stem_facts_of`), as 2.603's found heads. Control from the real row.
- B, the never, in words: a ledger line is a short level stroke that stops a little past its head on both sides; it never runs
  on far past the head, as a hairpin's strokes do. Longest side from the head's centre: right-today far heads Litolff (199
  heads, 338 lines) at most 2.41 spaces, Breitkopf (139 heads, 236 lines) 2.04, kept heads 1.59; the hairpin tip 3.35, a beam
  piece 8. Cut 2.75 spaces (a number tuned on two plates: it only refuses); changes 0 of 574 right heads. Control from the real
  tip's pixels; on a fresh Brahms p1 the tip reads "runs on past the head".
- SMALL: p4 Oboe 94's doubled box was left unwritten by luck (a box-overlap rule paired it with another note); now dropped by
  its ink -- its place equals the read A flat on the same stem, the same head seen again. p9's lost D is right (blue).
  Both switches ON on p10: no head kept or found twice; the 14 moved rows are exactly the 14 that 2.604 alone moves.
- PAGES, OFF -> ON (right -> wrong 0 and right -> gone 0 on every page): Litolff p2 one note unwritten -> right, one tie
  unwritten -> wrong blue (Flutes 44, arc kind unread); p4 one note unwritten -> right, a slur wrong -> right, one tie
  unwritten -> wrong blue (Bassoon 94); p8 one head kept, blue A flat where he has A; p9 one note unwritten -> right, a tie
  wrong -> right; p10 five notes unwritten -> right, two ties and a slash unwritten -> right, one tie unwritten -> wrong blue
  (Bassoon 296). Brahms p1 and p4: files identical. Nine heads kept, eight at his pitch.
- Fast tier 14,211 passed ON and unset; `staged.check` 246, ok; an old record identical ON and OFF.
- INK OR BOX: rungs, the doubled head's place, the stem -- ink; the arc's kind is no longer decided by box places. NOT INK: a
  kept head's STEP is still today's reader's (box centre), written blue -- Study AC: not readable from the ledger ink on this
  scan; to the ledger with the far-head step.
- LANDING READ QUEUED (`scratchpad/l2604r2/land.sh`: after the shared reading of main e56c4c8ce and 2.603's read).
