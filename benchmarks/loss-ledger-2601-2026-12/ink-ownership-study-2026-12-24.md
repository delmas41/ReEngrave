# Which ink belongs to which symbol: a study (2026-12-24, 21:28-22:25 MST)

A Fable agent, read-only, with Sonnet helpers. Asked for by Sean (DECISIONS 2026-12-24, "A FABLE AGENT ON WHOSE INK IS
WHOSE WHEN TWO MARKS TOUCH"): *"Let's put a fable agent on how to determine what ink belongs to which symbol. It seems
like we have a lot of issues when symbols touch each other. Could we use symbol types to determine what is what? Is there
another way? A tool that could help seperate out 2 symbols that get entangled or overlap?"*

Nothing was written in any checkout and nothing was run in the pipeline. Every mechanism named is STAGED unless marked.
The scratch folder (machine-local, may be cleared): `/private/tmp/claude-501/s/939606582134/scratchpad/ink-study/`.
What the MANAGER checked himself is in the ledger FINDINGS section "The ink study"; everything below is the agent's
report, with its own tags [mine] = the agent's own count or look, [helper] = a helper's verdict.

## Cause and process lesson

**Cause.** Where two marks touch, every reader today first decides whose the ink is (by a box rectangle, or by the
one-owner map) and only then measures what is left. Nothing asks the page's own question: what marks, laid over each
other, make this ink? The shape of the kind is never used to say which pixels are the join, so a touching mark is cut,
swallowed or refused.

**Lesson.** We kept asking "who owns this pixel". Ownership should fall out of the explanation instead: fit the shapes
the page prints, and the ink two shapes both cover is the shared ink. His rulings on shared ink (11-23, 12-01, 12-02,
12-11, 12-14 "take both of those together") already say who gets it. What was missing is a mechanism that says where
it is.

**Second lesson.** A box's kind is a hypothesis too. In the study's own "clean" controls, 8 of 116 held-out sign boxes
said flat or sharp where the ink is a natural [mine, by look].

## His three questions

1. **Could we use symbol types?** Yes, as a check and a separator, and only fitted together. Each named mark's shape,
   learned from this page's own clean examples, is laid on the ink, and all the ink at the place must be accounted for.
   Asked one kind at a time it is fooled: a flat's shape "fits" inside a black head. As a from-scratch namer it is not
   good enough to replace the detector's naming.
2. **Is there another way?** Separating without kinds (peel off thin strokes, or subtract what other marks claim and
   give crossings back) reads more than today, but cannot say which pieces make one mark and breaks some clean ones.
   Joining through a lifted staff line needs no separate step: in the fit, a staff line is "may be hiding ink" and never
   counts against the shape.
3. **A tool?** A prototype runs on the common set (`sep.py`). Its best proven use is the sign before a note that no box
   names: it read 13 of 17 lost ones and named nothing at 126 of 126 notes with nothing before them.

## The pairs (the pipeline's own per-pixel map; both ways at BAR level)

3,487 touching places on 11 pages [mine]. Places are Litolff / Brahms / Novello; bar counts are Litolff + Brahms.
"Looked" is two helpers' verdicts on the loss-bar places: A = the touching mark is the one lost, B = the box is not a
mark of the kind it names. Both helpers say A is loose: an upper bound.

| Pair | Places | Bars right | Bars with a loss | Looked A / B [helper] |
|---|---|---|---|---|
| head + head | 564 / 132 / 25 | 606 | 90 | 38 / 2 |
| dynamic letter cut by a staff line | 77 / 2 / 0 | 55 | 24 | 21 / 1 |
| head cut by a staff line | 259 / 7 / 37 | 249 | 17 | 17 / 0 |
| sign + barline | 46 / 12 / 1 | 42 | 16 | 15 / 1 |
| sign cut by a staff line | 75 / 54 / 31 | 113 | 16 | 16 / 0 |
| head + slur | 122 / 37 / 7 | 144 | 15 | 12 / 1 |
| letter + letter | 82 / 44 / 3 | 112 | 14 | 9 / 5 |
| head + sign | 30 / 29 / 0 | 48 | 11 | 11 / 0 |
| head + dynamic | 19 / 6 / 0 | 16 | 9 | 9 / 0 |
| sign + sign | 49 / 14 / 0 | 54 | 9 | 9 / 0 |

- **Totals:** 1,894 places in right bars, 305 in loss bars. Of 246 loss-bar places looked at: A 198, B 41, other 7
  [helper].
- **Family B is a cause of its own:** rest boxes on bare stems, f boxes on flags, time-signature digits boxed as whole
  notes, a 9-pixel "sharp" on a barline [mine, look_03 and ent sheets].
- **Twin boxes:** one mark boxed twice is a large share of "head + head" (871 Litolff and 244 Brahms head twins
  collapsed) [mine].
- **Today's reader at these places:** removes by box, or refuses at a quarter share (Probe CN; read, not redone).

## Test-set scores (114 entangled cases scored, 116 held-out clean controls) [mine]

| Method | Entangled read | Clean controls read |
|---|---|---|
| Today's blob + size check | 49 | 91 (25 broke) |
| (a-i) Explain and subtract, crossings restored | 74 | 106 (10 broke) |
| (b) Strokes, no kinds | 70 | 109 (7 broke) |
| (a-ii) Fit the kinds, alone | 53 | 90 |
| Fit, jointly | 71 | 93 |
| Fit, jointly, other marks' claims as excuses | 78 (+6 "shape here, un-named ink joined", 12 cannot tell, 18 not this kind) | 93 (+12 joined, 6 cannot tell, 5 refused) |

- **"Read" is not "right".** It is the method's own verdict. About 50 of the 114 were checked by look.
- **Head + head:** the joint fit reads both heads in 13 of 15; today's blob 2, subtract 9, strokes 6.
- **Refusals:** of 8 "not this kind" looked at, 7 were boxes of the wrong kind.
- **Clean controls not read (11):** at least 8 are the detector's box naming the wrong sign.
- **The control that failed, one kind asked at a time:** a wrong kind asked at a clean mark was accepted 16 of 116
  times (6 read, 10 joined). Five of the 6 reads were the box wrong and the fit right [the agent's look]; one is a real
  false flat inside a black head.
- **Kinds competing, no kind given:** named the box's kind at 91 of 116 clean marks (8 others were the naturals above,
  17 cannot tell). At 120 marks of kinds it has no shape for, it invented a kind 9 times, 7 of them on Novello.
- **Cannot tell:** natural versus sharp on Brahms p1 in 9 controls.
- **Publisher numbers:** the pass bars come from each page's own clean examples. The fixed constants are the agent's,
  tuned in one evening on two publishers, so they may only NARROW.

## The tool

- **Input:** the page ink, the detector's boxes (they say where to look and propose a kind), and the page's own shapes
  per kind (the "type case"), learned from clean examples with staff-line pixels marked "not seen".
- **Output per place:** each named mark as READ / shape here with un-named ink joined / CANNOT TELL / NOT THIS KIND /
  SAME INK AS ANOTHER BOX, plus its ink, its centre, the ink shared with a neighbour or line, and the ink left over.
- **Where:** GATHER, at the point the head readers run. It needs only ink and boxes, which exist then. Later claims
  (words, dynamics, arcs) arrive as excuses at ADJUDICATE; without them the joint fit still read 71.
- **Who asks it:** the head-place and head-extent readers, the far-head reader, the accidental own-ink reader, the
  three copy tests.
- **What it replaces:** blanking other marks' rectangles and the quarter-share refusals.
- **Its nevers:** never erases ink, and another mark's claim may excuse extra ink but never take it; never reads a mark
  out of ink a read neighbour accounts for; never answers where two kinds both fit; never uses another publisher's
  shapes; never names a mark where nothing proposed one.

## Recommendation

One mechanism: fit the page's own shapes jointly and account for all the ink. Build in this order.

**1. A sign before a note joined to a barline, a stem or another sign (best proof).**
- *Situation both ways:* 17 traced lost places, 13 sure [helper, Probes CM/CJ]; right-bar counts in the table. NOT yet
  counted by the sign reader's own refusal rule, so this proof-of-reach line is not fully met.
- *Rule (ours, not his):* "A sharp, flat or natural directly before a note, at that note's own line or space, is that
  note's sign when its whole shape as this page prints it is there, even with a barline, stem or staff line through it.
  Never out of another note's ink; never when two signs' shapes both fit."
- *Dry run (round 3):* reads 13 of 17 -- 10 plain with 0 wrong, 3 at the joined tier; 1 wrong at the joined tier (a
  sharp called natural, Litolff p5 Clarinet 149), 1 cannot tell, 2 nothing; invents 0 of 126 (three flagged
  "inventions" were real flats the control had misfiled, so the nothing-printed count is 84 + 42 rather than the 45
  neighbour cases the script filed); at 64 notes whose sign is read today: same kind 51, the box's kind wrong 3, cannot
  tell 8, missed 2.
- *Consequence:* as an ADD-ONLY reader it changes 0 right. As a replacement it would lose 10.
- *Rounds:* two earlier rounds failed their controls. Round 1 missed signs because their own short uprights were
  treated as stems. Rounds 1-2 invented signs inside the previous note until every boxed head was fitted first.

**2. Head + head (biggest row).** The fit separates the heads, but the fitted heads were NOT scored against his
pitches. This needs a probe first.

**3. Wrong-kind and twin boxes.** A cheap check using the "not this kind" and "same ink" verdicts.

**What it cannot do:** dynamic letters cut by staff lines (the second-biggest row), rests, flags, stem ends, slurs --
no shapes built, untested. Heads nobody boxed: it can only report head-sized leftover ink. Kinds with too few clean
examples on a page (half-note heads on Brahms p1, sharps on Litolff pp 1-2).

**Learned separator.** If a trained one is the honest best anywhere, it is letters and Novello. Not proposed.

## Questions for Sean (the agent checked page-facts and DECISIONS)

1. When a page has too few clean sharps or half-note heads to learn their shape from, may the reader use the clean ones
   from other pages of the same printing? (12-21 says "the page's own"; other pages are not ruled.)
2. One sheet, six lost signs and six right: "what makes these the same mark?" (The rule sentence the gate needs in his
   words.)

## Already tried, and how this differs

- Far-head templates (10-02/04, parked): one head, for placement only, badly aligned averages.
- Head reader 2.614 / Probe AY: one kind along a stem; it says no when heads touch.
- 2.294 shared crossing; Probe CN one-owner removal (breaks more than it reads); 2.516; 2.582; Probe CG; stroke map
  2.194.
- What is new here: all named marks are fitted together, staff lines are "not seen", claims are excuses and never
  erasers, and the fit itself marks the join.

## Ink or box

Kind: box proposes, ink confirms. Centre and place: ink (the box only starts the search). Which ink, shared ink,
leftover: ink. Sizes and pass bars: the page's own ink.

## Not verified (the agent's)

- Losses are linked at bar level only, never mark by mark against his bars.
- Helper A verdicts are loose.
- About 64 entangled "read" verdicts were not looked at; the 12 "other kind" results on entangled marks were not
  looked at.
- The ledger is from the morning tree 84faca515; Litolff truth is carried from the pocket edition.
- The prior-art digest is a helper's. It says 2.516 is ON, while the 12-14 DECISIONS line says not landed.
- Novello has no controls and no p8 dump.
- Time per page was not measured.

## Files (scratch folder above)

Sheets: `signq3_lost.png` (the 17 lost signs with the fitted shape laid on each; copy kept at
`out/print/questions-1224/ink_study_lost_signs.png`), `ent_00.png` (stacked heads separated; a 9-pixel "sharp" refused;
copy at `out/print/questions-1224/ink_study_touching_heads.png`), `compete_control.png` (boxes saying flat or sharp on
naturals), `signq_ctl_no_sign.png` (round 1's inventions inside another note), `type_case.png`, `look/look_00..20.png`.
Code: `sep.py`, `run.py`, `signq3.py`, `classify.py`, `census2.py`. Results: `run3.out`, `signq3.out`, `classify.out`,
`census2.out`.
