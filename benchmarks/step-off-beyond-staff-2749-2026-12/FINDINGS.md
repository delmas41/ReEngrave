# Probe EI, ROADMAP 2.749: notes beyond the staff written a step off (2026-12-30)

STAGED, read-only; nothing built in `tools/omr`. One agent's work and one agent's look at the crops.
case book: no -- a probe builds nothing; its dry run is its own check.

**CONVENTION ASSUMED:** on one staff, two notes printed alike at the same distance from the staff stand on the same line or space.
**WHAT WOULD FALSIFY IT:** two equal prints that Sean reads at two places (one candidate: Viola 168, below).
**NOT CONFIRMED** by Sean. It says nothing of sharps, flats or clefs.

## Cause and process lesson

- CAUSE: each head is read alone. A box lying across two touching heads, or a ledger line hidden by a head, a neighbour or a slur,
  gives one wrong count; clean copies of the same print stand beside it, read right, and nothing compares them.
- LESSON: about 40 attempts since September asked the SAME ink (this head and its own ledger lines) a better question. The
  witness not asked was the same note printed again nearby. It is the same scan but other ink, so it does not share the fault.

## 1. Already tried, by approach

Source: Probe DY's 39 rows (`benchmarks/loss-ledger-2601-2026-12/FINDINGS.md`, "PROBE DY"), Probe EF (branch `probe-EF`), ROADMAP rows
and a git-log search from 09-24. Numbers are those reports' own, not re-run here. "Broken" = right notes made wrong.

**Count the ledger lines from ink**
- 2.6d / 2.6g / 2.37: ledger lines from ink for the OWNER. 345 far notes looked at; used for owner only.
- 2.44e / 2.56 / 2.57c / 2.59: count outward from the note. Litolff right/wrong/silent 25/14/5 -> 40/3/1, Brahms 11/0/0. ON; today's reader.
- 2.217: count from the stroke map: wrong 9 of 9. Parked.
- 2.255 / 2.312 / 2.388 / 2.480: make the count succeed more often. ON.
- 2.575 trace: 246 of 305 right by count.
- 2.631 finder: 969 agree, 0 differ, 247 silent; 22 of 41 lost. Never built as such; re-run in 2.727 it broke 3 counted notes and
  passed only where the count had refused (3 Litolff, 0 Brahms).
- 2.662 count, then erase the lines: 14 read / 8 broken; the version at 14 / 0 was tuned. Not built.
- 2.727 line through the head's middle: fixes 3, breaks 0. Built, OFF.

**Snap to a grid, or measure distances** -- DEAD (Sean: "measurements don't work")
- 2.44, 2.44d, `omr-ledger-extrapolation-2026-09`: staff spacing carried outward. Litolff 31 of 47; its ledger gaps are 1.03-1.14 spaces.
- 2.48 traced staff lines: 11 read / 134 broken. Parked.

**The box, or the head's own ink**
- 2.39 / 2.39b / 2.41 box moved onto ink: place not wired. 2.248 head's extent: OFF; its blue mark ON.
- 2.454 / 2.469 / 2.494 / 2.502-2.505 re-place every head: best 9 read / 5 broken. Stopped (2.461, 2.469 ON).
- 2.593 head's place from its own ink, in the staff: 37 read / 1 broken. ON. 2.635 A staff edge: 13 / 0. ON.
- 2.515 / 2.579 retrain the box: closed. Head pictures and ovals, one head alone: 16/20/8 beyond the staff. Rejected.
- 2.667 A: 14 moved, 12 of 12 looked at right. ON. 2.688: 5 read. ON.

**Hollow heads**
- 2.50 / 2.212 middle of the white: rejected (broke 2). 2.252 one hole: 11 of 11 in the staff. ON.
- 2.557 / 2.576 hollow on the last ledger line: 3 of 7, 2 broken. Parked.
- 2.609 / 2.610 page's own half notes: in the staff 35 / 0, ON; beyond it 5 of 32 with 23 broken, dead.
- Probe DF 10-11, white cut on a slant: right on 187 of 187, but read only 2, then 0. Not built.

**Stacked heads as one shape**
- 2.516 shared ink: 5 of 8, 0 of 36 broken. ON. 2.582 / 2.584 stack as one shape: closed.
- Probe DF 13 touching heads are a third: 287 of 287 right, reads 4.
- Probe EF stacked-head fit about 5 of 350; "third plus a gap" 0 of 3.

**Walk along the stem**
- 2.614: 41 of 42, 0 of 312 broken, in the staff and at its edge. ON. 2.685: 8 read. ON, blue.
- Walk over the count for a lone head: 3 gained / 17 broken. EF, walk wherever it differs: 1 fixed / 22 broken.

**Two or more of these in agreement**
- Probes AA / AC / BM: 7 of 54; 6 of 46 with 39 broken; 9 of 37 with 44 broken. Failed. Probe DF 1-9: 1 to 215 broken. Dead.

**The tie to its neighbour**
- 2.651 / 2.625 / DV: a far tie names the second note, 6 pitches. ON. Curve shape: dead. Chain vote: 3 chains, dry run only.
- 2.744's repaired tie order changes no pitch on any page, so three gains seen with the earlier order are gone, with its one break.

**Other instruments at the beat** -- as a reason to call a place PLAIN, refused by Sean on 12-23 ("Keep it blue"). As a chooser in blue: untried.

**The same print again** -- only named: "the same figure again" (X2) was counted for signs, ties and slurs, never for place, never built.

## 2. The cases

Loss ledger with switches unset, Litolff (full size) p1, 2, 3, 5, 7, 8, 9 and Brahms p1, 4, 5, 14, 19. My later-stage arms for Litolff p7-9
and Brahms p14, p19 equal the full reads byte for byte. 20 first losses beyond the staff are a place read wrong: Litolff 15, Brahms 5.

**Fixed by a switch: 3**, all by `OMR_LEDGER_LINE_THROUGH_THE_HEADS_MIDDLE` (2.727): Horn 78, Trumpet 288, Viola 293. The box and lone-head
switches (2.737) and the same-side switch (2.730) fix none; 2.730 turns Flutes 54 and Viola 293 from plain to blue. None makes one worse.

**Still lost: 17** (Litolff 13 with 18 hanging, Brahms 4 with 3 hanging):
- FIRST CAUSE A, GATHER, the box is not on one head (lies across or half over touching or hollow heads) and the reader starts from it:
  Flutes 54 (plain, hang 4), Flutes 55, Oboe 102 (plain, 3), Flute 168 (1), Horn 169 (1), Violin 224 (plain), Bassoon 298 twice (plain, 4 and 2).
- FIRST CAUSE B, GATHER, the box is on the head and the ledger count refuses, so ADJUDICATE leaves the place to the box's middle, blue:
  Trumpets 48, Flutes 50 (2), Horn 104 (1), Flute 228.
- FIRST CAUSE C, GATHER, the box is on the head and the count is wrong: Viola 168 (plain), Brahms Horn 274 (plain, 2), Violin 277 (plain; a natural
  touches the ledger line), Flute 356 (1; two heads side by side), Flute 361 (blue).
- Nothing was moved later: EVALUATE, INFER and EXPORT carry the wrong place unchanged. Nine of the 17 are PLAIN, a leak by rule 4.1.
- Where the place is read: `far_head_reader` -> `ledger_grid.derive_note_first_step`: the count from INK, begun from the BOX's middle; when
  refused, the BOX's middle. Oboe 102: `head_place_ink`, ink inside the box's reach.

Set aside: clef carried (Oboe and Bassoon 111), letters boxed as notes (Cello 16, Viola 274), a sharp boxed as heads (Bassoon 263, 277).

## 3. The rounds: the same print beside it

WHY DIFFERENT: the evidence is OTHER notes' ink and OTHER notes' counts, not a better question to this head. Earlier picture work compared a head
alone with a model head; this compares the whole paper from the staff's edge line out to the head with another note on the same staff.

- ROUND 1, neighbours in the same or next bar, ties settled by the box. 9 set right, 8 right ones broken (at 0.94). The box cannot settle a tie.
- ROUND 2, every print on that staff in that system votes with its ledger count, no box; two must agree against a counted head, one against a
  refused one. 11 set right, 1 broken (Flute 274: one head of a touching chord compared alone).
- ROUND 3, a chord is the same print only when every head matches; a head set right may then vote. **11 set right, 0 of 1,839 changed.**
  Litolff 9: Flutes 50, 54, 55, Horn 104, Flute 168, Violin 224, Flute 228, Bassoon 298 twice. Brahms 2: Horn 274, Violin 277. 16 hang on them.
- ROUND 4, the frozen rule on pages it was not made on. Brahms p25 (answered): 191 right heads, 0 changed, no step loss there to read. Litolff p4 and
  p6 (not answered): fires 3 times, all 3 right by my look at the page, none by Sean. The other Brahms pages in that record are held only in small part: no evidence.

CONTROL THAT CAN FAIL: each of the right notes beyond the staff (Litolff 882, Brahms 866) treated as refused is put back in 682 and 658, given a wrong
place in 7 and 2; treated as miscounted it is put back in 524 and 489.

HOW THIN THE MARGIN IS: the likeness score that passes (0.93) was chosen on these pages. At 0.94 it reads 8, at 0.95 reads 5, both 0 broken; at 0.92 and
0.91 it reads 11 and breaks 1 (Flute 99). Two truly different prints score up to 0.939. What protects right notes is that two prints must agree, not the score.
Five of the 11 rest on one print each or on a corrected one, because their own count had refused.

## 4. Rule 6.8

1. THE SITUATION, BOTH WAYS: a head beyond the staff whose print stands again on the same staff in the same system with a different ledger count, two against one,
   or one against a refused count. Lost 11 (Litolff 9, Brahms 2); right 0 of 1,839. Ink claims: section 5.
2. THE RULE: "The same print on the same staff is the same line or space. Where a note's ledger lines cannot be counted, it takes the place of the note printed
   like it; where they were counted and two like it say otherwise, it takes theirs. Written blue. NEVER when the like prints disagree among themselves, never
   on one print against a counted note, never from another staff or system, never for a sharp, flat or clef, and a chord only when every head matches."
3. DRY RUN: reads 11, changes 0 of 1,839 right, invents 0 (it adds no notes).

**Size 11 and a clean dry run, but line 1 does not meet the rule as worded:** 6.8 wants the situation from ink claims, never a measure the probe
builds, and the claims do not show this one (section 5). Whether the print comparison may stand in is the manager's to rule. If yes it is a lane: an INFER-side choice in blue among places read on the staff. First thing to measure in it: the two-print and one-print cases apart on Brahms p8 and
p25 and Novello, with the score taken from the page's own spread instead of 0.93. The dry run was outside the pipeline; the file was not re-exported.

## 5. Ink claims (`claim_readout`)

Read with `claim_readout`'s own page build, on the paper between the staff's edge line and the place we wrote, for every head of section 3.
- It is claimed as head, ledger line and stem; almost nothing foreign. Among the 11 the exceptions are a curve (Flutes 50, 55) and the natural on Violin 277.
- THE CLAIMS DO NOT TELL LOST FROM RIGHT. No ledger line claimed there at all: 360 of 926 right heads on Litolff and 339 of 791 on Brahms (p1 not run), as well as
  Violin 277 and one Bassoon 298 head among the 11. Unclaimed ink: 0.15 of the ink for right heads on Litolff, 0.16 for lost ones.
- So the situation in rule 6.8 line 1 is counted by comparing prints, a measure this probe built, and NOT by an ink claim.

## 6. Still lost after 2.727 and this rule: 6

- Oboe 102 and Flute 356: ONE like print beside them disagrees, both counted. One of the two is certainly wrong and both are written plain. Writing both blue would
  mark 3 lost plain notes at the cost of 12 right plain ones turning blue; not proposed.
- Flute 361: one like print (bar 352) disagrees with a counted head. Horn 169: its twin (168) scores under the bar, and is hollow with a line through it.
- Trumpets 48: no like print on the staff; two clear ledger lines and the head hanging from the second.
- Viola 168: NOT A READER'S LOSS BY THE PRINT. His answer is B-flat; the head is printed like the three C's after it.

## 7. New ways forward, ranked by how many of the 17 each could reach

1. The same print beside it: 11, measured above.
2. Other staves at the same beat choosing between the count's place and the box's place, blue only: could touch the 5 left besides Viola 168. NOT MEASURED.
3. The tied chain takes the place most of its notes stand at: at least 7 stand in a chain by my look (Flutes 50, 54, 55, Bassoon 298 twice, Oboe 102, Flute 356); two
   (Oboe 102, Flute 356) are not reached by 1. Three chains dry-run before.
4. Re-box: where two hollow heads touch, start the count from the ink's own two heads and not the box: 8 of cause A, but every earlier try here broke right notes.
5. Ledger lines before the head is touched, read from the grey scan: 9 of causes B and C at most. NOT MEASURED.

## 8. One question for Sean (not asked)

Litolff p5, Viola bar 168: "Is the first low note the same note as the three after it?" Crop `out/print/step-off-1230/6_viola_168_question.png`.

## 9. Not verified

- The read with all switches ON together was not there by 17:00; switch effects are from each lane's own files.
- Brahms p8 is not covered; p25 comes from a record of 12-28 on an older tree, switches unset.
- The likenesses and the three held-out fires are one agent's look. Rounds 1-3 ran on switches-unset reads; the rule was not run together with 2.727.
- Hanging counts are the loss ledger's. Heads whose bar has no written note to pair with his answer (26 on both plates) are outside the count.

# LANE 2.752: a note printed like its neighbours takes their place, in blue (2026-12-31)

STAGED. Switch `OMR_NOTE_PRINTED_LIKE_ITS_NEIGHBOURS`, built OFF. Rule: Sean 2026-12-30 on Litolff Violin II 224, "That is what blue is for - a good
guess. Do it". Code: `tools/omr/staged/same_print.py` (GATHER files `Q.SAME_PRINT`; `rule`), `position._same_print_contests` (ADJUDICATE narrows),
`consequences._same_print_pitch` (two pitches), `inferences.same_print_same_place` (INFER chooses), `export.same_print_guess_of` (blue).

## Cause and process lesson

CAUSE: a head beyond the staff is placed from its own ledger lines, beginning from its box; where the box is off or a line touches something, nobody asks
the same print standing beside it. PROCESS LESSON: score the written FILE, sound and sign, not the place. The dry run called Violin II 224 right on its
place; the first pipeline run wrote A FLAT where the plate prints A NATURAL, because the printed sign is applied before INFER has chosen the pitch. All three
moved notes with a sign lost it. The existing connection that brings the sign rules back over notes INFER pitched named one INFER rule only; it now names this
one too (`_carry_pitched`). `far_chord_third_by_stem_walk` (2.685, ON) is not named there either: read in the code, not measured.
A second leak, also closed: a head boxed twice went from blue to plain because the box we moved now agreed with the other (Flutes 46, Brahms p18).

## What was run

The page's saved gathers (9 record sets) with this lane's own GATHER reader run on the page's pixels, then all later stages, unset against ON; for
Litolff p4-5 also once through `claim_order_replay`. `gather()`'s own call was not run (no page reads); it is the call the replay makes.

## The answered pages (Litolff 1, 2, 3, 5, 7, 8, 9; Brahms 1, 4, 5, 8, 14, 19, 25)

- Right to wrong 0, on every kind of mark. Notes added 0, notes gone 0. Right plain notes turned blue 0. Judged tiles the same.
- Litolff, wrong to right 6: Flutes 50 (F), Horn 104 (G), Violin II 224 (A natural), Flute 228 (D), Bassoon 298 (C and E flat). Ties: 2 to right, 3 now written.
- Brahms, wrong to right 6: Horn 274 (G), Violin 277 (C natural), and four B flats after it (Violins I and II 277, 278) that had taken the natural.
  Ties: 1 to right, 3 now written.
- Of the probe's 11, NOT reached: Flutes 54 (one like note against a counted note: a never), Flutes 55 (its neighbour's own place is contested, so it
  has no vote), Flute 168 (three boxes lie on two heads).

## Pages Sean has not answered: MY LOOK, not Sean's

Litolff p0 Bassoon 10 D to C; p4 one C to B flat; p6 none. Brahms p7 one A flat to B flat; p13 one E flat to D flat; p18 none written. All four right on the print.
A second p4 note is moved in the record on a staff with no name, so it is not written.

## Ink or box

INK: the staff's edge line at the note, the paper compared, the likeness, the neighbours' places (their own ledger counts), the sign's shape.
BOX: which heads there are, and where along the staff and how far out to cut the paper. The place itself is never a box's. The second pitch in the blue
label is the note's own count, or the box's middle where that count refused.

## Thin, and not verified

- The likeness cut, .93, was chosen on these pages. At .90 and .91 two right Litolff notes go wrong; at .92 to .97 none; .95 reads 7, .96 reads 5, .97 reads 4.
  It only NARROWS; the choice is a labelled guess. No other publisher was tried.
- Two of the eight notes set right (Flutes 50, Horn 104) rest on ONE like note, their own count having refused.
- Case book: not run. It runs no GATHER and this rule needs a new GATHER fact; the replay above decided all the bars it fires on.
- `staged.check` is 256 open against 255 on the base, unset and ON: the one more is this new fact being filed only behind an off switch.
- Unset: MusicXML and LilyPond byte for byte the same as main 8b5650f72 on Litolff p4-5 and Brahms p7-8. After the second leak was closed, only the two
  record sets it touches (Litolff p0-3, Brahms p18-19) were read again; the other arms are from the commit before.







































