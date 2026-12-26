# Ties and slurs, round 3 (ROADMAP 2.659)

Read-only. Written 2026-12-25 12:42 MST (from `date`). Manager's checkout untouched (main 03fcef2c5 at the end); no gather, no whole-movement load; everything is under `/private/tmp/claude-501/s/939606582134/scratchpad/ties-study/round3/`.
Labels: **[counted by me]**, **[looked at]** (on the page image), **[ledger, checked]**, **[ledger, not checked]**. **ink** or **box** stands beside every value.

What was measured on.
- Written notes and their verdicts: today's files `l2653r2/final3/*.on.musicxml` scored by STAGED `bar_truth.score_file` (round 2's `r2.json`).
- Curves and bindings: Probe CZ3's capture of the binder, tree e006d9744 (one day older).
- Every head-place reading of the pipeline: the rows of the saved GATHER records those files were re-read from (`fs-title-1222/*.gathered.json`, gathered 12-22 on 1f1e09d05 / 95b5a1cd3; Brahms `probe-AY/records/br014.gathered.record.json`, 1a9789611). They predate 2.635 A.
- The far-head finder of 2.631: its own saved rows of round 7 (`l2631/r7/run.fs.K1.json`, `run.bra.K1.json`), built outside the pipeline.

CONVENTION ASSUMED / WHAT WOULD FALSIFY IT / NOT CONFIRMED: the Litolff full-size truth is carried from the pocket edition and not approved by Sean. Two places where the print sides against it are named below (Bassoon bars 88-91; Horn bar 101).

---

## The cause, and the lesson

**Cause.** The gate of Sean's rule — "it can only be known to be a tie if it is on the same line or space" — CAN be read from ink today wherever the pipeline's own ink readers speak: where both heads are read, every one of his ties is level and every one of his one-apart slurs is not (one exception, where the print sides with the reader). What stops it is silence, not error: the far-head finder of 2.631 is not in the pipeline (only its staff-edge part, 2.635 A, is), and on three of the nine misread tie heads it is silent because the BOX it starts from is not on one head — in the flute chords the detector drew a box half a head high, a sliver, or across the join of two touching heads. So door 1 waits on the head's place for chords of touching heads on ledger lines; for a single head on ledger lines it is ready.

**Lesson.** Round 2 judged "level by ink" with a measure of my own and called it not passing. The tree already held three ink readers for a head's place; none had been asked. An idea is tested with the tool the tree has before it is called weak.

---

## 1. Door 1: level by ink, with the pipeline's own head readers

### Which reader reads what

| reader (STAGED unless said) | reads | from |
|---|---|---|
| `gather._notehead_positions` -> `Q.NOTEHEAD_STAFF_POSITION` | every head's place | **box** centre against the local staff lines |
| `head_place_ink.head_place` -> `Q.NOTEHEAD_STAFF_POSITION_INK` (2.593) | a head inside the staff | **ink** of the head; refuses every head outside the staff ("placed as every reader places it") |
| `head_extent.ink_extent` / `ink_centre_position` -> `ink_centre_position_float` (2.248 r3) | a far head's ink centre, a candidate only | **ink** extent found from the **box** |
| reader `ledger_farhead` -> `Q.FAR_HEAD_LEDGER_POSITION` (`ledger_grid.find_note_line`; 2.635 A `find_note_line_on_ink` at the staff edge) | a far head by its ledger lines | **ink** rungs looked for at heights set by the **box** |
| `half_note_heads_along_stem` (2.614) | half-note heads along a stem | **ink**; refuses every head beyond the staff |
| the 2.631 finder (outside the pipeline, `l2631/r7/finder6.py`) | a far head by its own ink and ledger stubs | **ink**; starts from the **box** to find the head |

### On the notes [counted by me]

Each reader against his place, Litolff (Brahms in brackets where it matters).

| reader | the 56 one-off notes | right notes |
|---|---|---|
| box, rounded | his 17, ours 36, other 3 | his 3212, other 423 |
| in-staff ink (2.593) | ours 13, refuses 43 | his 2535, other 68, refuses 1032 (Brahms 1025 / 10 / 299) |
| far head's ink centre | his 12, ours 5, silent 39 | far heads: his 411, other 167, silent 274 |
| ledger count (saved rows) | his 4, ours 17, other 3, silent 13, not asked 19 | far heads: his 638, other 187, silent 15 |
| 2.631 finder | his 22, ours 5, other 1, silent 19, not asked 9 | his 949, other 4, silent 241 (Brahms 390 / 0 / 33) |
| 2.614 along the stem | refuses 22 as beyond the staff, not asked 23 | not scored |

Read: the in-staff ink reader and the ledger count are the readers that WROTE most of these notes wrong (13 and 17 at our place). The ink centre is no finder (167 right far heads elsewhere). Only the 2.631 finder passes: 22 of 56 at his place, and it differs on 4 of 953 right Litolff heads (Bassoon 106 and 281, Flute 230 and 250 — NOT looked at; 2.631's own round 6 reported 0, so this is today's labels against its 12-23 run and is not reconciled) and 0 of 390 on Brahms. The 5 "ours" (Flutes 18, Oboes 32 twice, Bassoon 89, Oboe 249) are among the truth questions 2.631 rounds 6-7 already put to Sean **[ledger, not checked]**.

### On the pairs [counted by me]

A head's place = the 2.631 finder where it speaks, else the 2.593 in-staff ink place; "level" = both heads read and at one place.

| his truth for the bound pair | level | not level | silent |
|---|---|---|---|
| Litolff, his tie (390) | 239 | 7 | 144 |
| Litolff, notes one apart (63) | 1 | 58 | 4 |
| Brahms, his tie (154) | 144 | 0 | 10 |
| Brahms, notes one apart (55) | 0 | 51 | 4 |

- The one "level" among the one-apart pairs is Bassoon bar 88, where the page shows two heads on one line joined by a curve and the carried truth says Cb4 to D4 **[looked at, round 2 tile B-3]**. So: right one-apart slurs that come out level: Brahms 0, Litolff 0 that I can call a slur on the page.
- The 7 "not level" ties are all inside the staff, read by the 2.593 ink reader one place apart on two level heads (Trumpet 94, Horns 53 and 54, Clarinet 158 and 296, Bassoon 243). Three of them are written as ties today. So "not level" must never take a tie away; the door may only ADD.
- Of the 15 Litolff ties in the knot (adjacent pair, refused as `step_*` or our two notes one place apart): level 5, silent 7, not level 3. Brahms has none.

### The ten ties, head by head [looked at: `why_ten_heads.png`, red = detector box, green = the ink extent the pipeline trimmed]

Nine distinct misread heads.

| head (tile) | what the page shows | finder |
|---|---|---|
| Oboe 86, second (A-1) | box on the head; the ledger line touching its lower edge counted as through it | his |
| Violin 156, second (A-5) | the same: box right, ledger line at the edge read as through | his |
| Trumpet 251, second (A-6) | the end of a curve sits on top of the head inside the box; box centre high | his |
| Oboe 289, first (B-10) | box taller than the head at the staff's edge, no ledger line; centre a quarter space high | his |
| Flutes 52, first (B-6) | chord of touching heads: the box is a sliver (26 px against a 41 px head) on the lower part | his |
| Flutes 54, second (B-7) | the same: sliver box, low | his |
| Flutes 50, the head shared by A-2 and B-5 | chord: the box stands half a head above the head's ink; ledger count "does not fit" | silent ("box middle on paper") |
| Flutes 54, first (A-3, B-7) | chord of three boxes on two heads; this box lies across the join of two touching heads | silent ("hole and stubs disagree") |
| Clarinet 158, second (A-4) | inside the staff; a black head joined to its stem and beam, read on the line by the 2.593 ink reader | not asked |

So the finder reads 6 of 9; the three it cannot read are two chord heads whose box is not on one head, and one in-staff head that is the in-staff reader's own miss. That is the cause the head lanes need: **in a chord of touching heads the box is not a head, and every ink reader starts from the box.**

---

## 2. The chain vote [counted by me]

Chains of three or more notes joined by ties; the vote is on the line or space only (plain readings outvote guesses; a tied vote decides nothing; cut at a printed sign on a later note).

| | chains | readings agree, all right | agree, all wrong by accidental | readings differ |
|---|---|---|---|---|
| Litolff, linked by his truth | 87 | 79 | 3 | 5 |
| Litolff, linked by the pipeline (tie written today, or level by ink) | 84 | 77 | 4 | 3 |
| Brahms, either way | 6 | 6 | 0 | 0 |

Linked by the pipeline, the three differing chains all come right and nothing right moves: Flutes 49-51 (F6, G6 guessed, F6 -> F6; this sets the shared head of A-2 and B-5), Violin 153-157 (five notes, the last read Eb6 -> D6), Oboe 289-291 (first guessed Ab5 -> G5). Reads 3 chains (3 notes), changes 0 right, invents 0. Chains today all right stay right (a vote on agreeing readings changes nothing).
Out of reach: the flute C6 chain, bars 52-55 — ours reads Bb5, C6, D6, Bb5: three plain readings at three places, the vote is tied, and the pipeline cannot link it (the ink readers are silent on two of its heads). Oboe 88-92 (five A5, ours A5, A5, Ab5, Ab5, Ab5) agrees on the place; taking the accidental from the first note would set it right — not dry-run in the file. Note: the Flutes 49 links are ties the binder wrote from BOX places; door 1 by ink is silent there.

---

## 3. Door 2 and nearness over the span (proof-of-reach count for round-1 step 2) [counted by me]

Measure: two curves of one staff on the same side, the other covering at least 60% of this one's length and not shorter; over the common stretch, which runs nearer the heads — **ink** of both curves (their traced points), side taken from the curve's own bow. No box, no tip.

- Brahms pp 1, 4: 86 inner curves with a curve outside them; 78 bound to two notes his truth names. The inner one is his tie in 73, and the binder writes all 73 as ties today. The round-2 "8 where the outer is our tie" was an artefact of measuring at the tip: over the span there are 0.
- Controls (inner curve not his tie): 5 **[looked at, `look_door2.png`]** — two true nested slurs (Viola 18 C4 to B-natural, the second note prints its sign; Violin 18 Eb4 to F4, a two-note slur with a longer curve just outside it); three where the scorer's pairing is odd (Flute 11, Bassoon 12 twice).
- Litolff: no pair with a second curve outside it on the same side. Its wind chords carry one tie over and one under.

Door 2 on the pairs the binder refuses or calls a slur: Litolff 0 of 79 have an outer curve; Brahms 2 of 54, both true slurs. **Door 2 reads 0 on his pages, and alone it would invent a tie at Violin 18.** With door 1's "not level" as a bar to it, it invents 0. It stays a rule with no case to prove it on here.

What the code measures today:
- `ownership._stacked_tie_and_slur` (ADJUDICATE, 2.595): exactly two WRITTEN TIES on the same two notes, same side; which is nearer is read from both curves' **ink** over their common stretch (`page_arc_bind.stacked_apart`, traced points and stroke thickness). It already agrees with his ruling. Its limits: both must already be ties, exactly two, the same pair; an outer curve ending more than one space past the tie is left unread (`stacked_outer_ends_past_the_tie`, Brahms Bassoon 11).
- `arc_claim.py:9`: a comment quoting his 10-29 words "the tie is always closer to the staff than the slur". No code in `tools/omr/staged` measures "closer to the staff" (grep). LISTED: the 10-29 wording and today's "closest to the notes" differ for curves hanging under notes above the staff; the comment and page-facts section 1 carry the older words.
- `arc_claim.py:482-489` (`_bind_end_by_rule`): at a chord, a curve above joins the top note, below the bottom (10-09). Reads the curve's end (**ink**) against head **boxes**. It picks the note, not the kind; his ruling does not change it.

---

## 4. Pairs of one pitch joined by a curve that his truth does not tie [looked at: `look_same_no_tie_1.png`, `_2.png`; 19 by curve]

| what the page shows | Brahms | Litolff |
|---|---|---|
| a slur over several notes that starts and ends on one pitch | 2 | 7 |
| a slur over five REPEATED notes of one pitch (cello and bass, bars 11 and 15) | 4 | 0 |
| one line, two pitches: the second note prints its own sign (Bb to B-natural; Eb to E-natural) | 1 | 1 |
| not a curve: a ledger-line stub traced as one (Clarinet and Violin 103) | 0 | 2 |
| looks like a tie on the page; a question for the carried truth (Horn 101) | 0 | 1 |
| two voices on the staff, cannot tell (Flute 11) | 1 | 0 |

No pair of ADJACENT notes of one pitch, with no sign on the second, is anything but a tie. The outside rule "a curve between two notes of one pitch is not always a tie" has no two-note case on these plates; its only case is the bowing slur over five repeated notes, which his own rule already calls a slur (it spans several notes). Bassoon 12 is our error: a tie written where the second note prints a natural.

---

## 5. The one-off notes that stand on no curve: 42 (41 Litolff, 1 Brahms) [counted by me from the record's rows; **looked at** as one sheet, `look_41_notes.png`, key `notes41_key.json`]

| by the record | count |
|---|---|
| beyond the staff / inside it | 31 / 11 |
| filled / hollow / kind not read | 20 / 16 / 6 |
| in a chord / alone | 25 / 17 |
| box at his place, the ledger count moved it | 9 |
| box a quarter space or more off its own ink | 6 |
| box on the ink, and the reading still at our place | 27 |

For the 27 the finder says: his 9, ours 3, silent 10, not asked 5. By what the page shows, three groups (approximate, from the sheet): a single head on ledger lines whose line count is off (through or touching), about 18; a head in a chord or stack of touching heads where the box is not on one head, about 13; a head at the staff's edge (on the top line, above it, or on the first ledger line), about 8; three I could not place. They are more often black than hollow: "hollow heads" was true of the ten ties, not of the whole loss.

Reconciled:
- Ledger "head placed a step or more off" 61 | 5 **[ledger, checked]** = my one-off 55 + two-or-more-off 6 (Litolff); 1 + 4 (Brahms). One more one-off note of mine is not a first loss in the ledger.
- Ties 505 (round 1) against 488 (today): the scorer gives 17 fewer tie items on today's files, 16 of them "right" on the CZ3 files (Oboes, Clarinets, Bassoons, Horns bar 23; Trumpet 94, 102; Bassoon 274, 275; ...). Why they are not scored today is NOT traced.

---

## 6. The whole rule, as Sean worded it

**The three proof-of-reach lines.**

1. THE SITUATION, both ways, by the binder's own state: a curve bound to two ADJACENT notes that the binder refuses as `step_conflict` / `step_unread` / `step_between`, or whose two notes we write one line or space apart. Litolff 75: his ties 15, his one-apart slurs 55, further apart 4, one-pitch-no-tie 1. Brahms 54: ties 0, one-apart slurs 54.
2. THE RULE (his words 12-25, ours in the reading): two notes joined by a curve are tied when their heads' own ink stands on one line or space, or when a slur already stands outside the curve; then the note read plainly sets the one read as a guess, in either direction; where both were read plainly and disagree, the first sets the second and both are written blue. NEVER on two readings one place apart alone; never where the second note prints its own sign; never taking away a tie written today; never door 2 where the ink says the heads are not level.
3. THE DRY RUN [counted by me]: reads 5 of the 15 ties (door 1; A-1, A-5, A-6, B-6, B-10), 4 with both notes right; in the fifth (Flutes 52, both read plainly, the FIRST is the wrong one) the tie is right and a right second note is made wrong, written blue. Changes 0 right slurs: all 60 pairs that are not his ties are left alone (53 one-apart by the door, 2 by the printed sign, 4 further apart, 1 of one pitch); invents 0. Door 2 reads 0. Brahms: nothing moves (36 not level, 14 own sign, 4 silent).

One finding beside the rule: where door 1 opens, the ink reading that says "level" also says WHERE — both heads take that place and all 5 come out right, the Flutes 52 pair too. That is a design choice for Sean's rule to allow or not (a plain note moved by an ink reading that is not in the pipeline today), named here, not assumed.

With the chain vote added: the shared flute head of A-2 and B-5 comes right. Seven of the ten ties. Left: the two flute-chord heads the box misses (A-3, B-7's first note) and the in-staff black head (A-4).

**Order, unchanged from round 2 but sharper:** (1) the head's place in chords of touching heads on ledger lines — the box is the cause; (2) the far-head finder into the pipeline for single heads (it is the gate of door 1; proof of reach above); (3) the tie rule through door 1, then the chain vote; (4) round-1 step 1, one curve across a line break; (5) round-1 step 2, the curves at one note — its reach is on the slur side (below), not in choosing the tie.

---

## 7. A slur at a tied group (Sean 12-25: "The one small convention is good") [counted by me, his truth; verdicts from the CZ3 files]

| his slurs that touch a tied note | Brahms | Litolff |
|---|---|---|
| END on the FIRST note of a tied group | 4 (3 right) | 0 |
| end on the LAST note | 0 | 1 |
| end on a MIDDLE note of a chain | 0 | 1 |
| START on the first note of a tied group | 72 (57 right) | 2 (0 right) |
| START on the last note of a tied group | 0 | 2 (1 right) |

- Litolff departs twice at the END (Bassoon 88-89 on the last note, Bassoon 90-91 on a middle note). Both are in the bars where the print and the carried truth disagree, so they are not counter-examples I can stand on. Litolff has no case FOR the convention on these pages either.
- Novello has no bar truth. In OUR binding of its pp 4, 5, 8 (not evidence): 52 written slurs, none ends on a tied note, 1 starts on a tie's first note. Not countable.
- In the reader: I found NO place in the binder or the export that refuses or moves a slur's end BECAUSE the note also starts a tie (grep and the functions read in rounds 1-3). The nearest:
  - `ownership._stacked_tie_and_slur` -> `stacked_outer_ends_past_the_tie` (**ink**): an outer slur starting at the tied note and running past it is left unread — 1 on Brahms (Bassoon 11).
  - `export._with_across_system_joins` (export.py:6214): across a line break a note may hold one span per end "of this kind"; for a slur either end held refuses — slur against slur, not against a tie. Reads the bound notes, no ink.
  - `export` `voice_of` (export.py:3851): a tie or slur whose two ends stand in two voices is refused.
- So the convention is already allowed: in our binding Brahms shows 3 written slurs ending on a tie's first note, his 3 right ones. Slur losses it explains: 0. The one lost (Clarinet 71-72) is unread at both ends; its cause is not traced.
- Dry run of "a slur's end may stand on a note that also starts a tie": reads 0, changes 0 right, invents 0 — nothing forbids it today.
- Where the slur losses at tied notes ARE: slurs that START on the first note of a tied group — Brahms 15 not right of 72 (6 unread, 5 wrong end, 4 seen), Litolff 2 of 2. That is round-1 step 2's reach: 17.

---

## 8. Engraving rules on ties and slurs — the rest

Second research pass (Sonnet): `/private/tmp/claude-501/s/939606582134/scratchpad/ties-study/round3/engraving-rules-research-2.md`, 69 rules. It read Gerou and Lusk's "Essential Dictionary of Music Notation" (1996) from archive.org text, Gehrkens 1914, an early primer, Dorico's help pages, the LilyPond essay, the MOLA guidelines (nothing on ties or slurs), the Rebelo survey and MUSCIMA++. Still NOT reached: Gould, Ross, Read, Stone, Gamble 1923, any German engraver's manual, any house style book. Nothing found on tremolo, or on Litolff / Breitkopf / Novello by name.

First report, the sections left in round 2:

| subject and rule | mark | on our plates / in our reader |
|---|---|---|
| 5. A chain is separate ties, each its own pair; a middle note ends one and starts the next | RULED BY SEAN / USED | `export._with_across_system_joins` ("for a tie only the same end counts"); 87 Litolff chains, 6 Brahms |
| 5. Direction stays the same along a chain | NOT USED, not counted | — |
| 8. A slur ends on notes, never on a rest | USED | the binder binds ends to heads only |
| 8. Nested slurs: the inner nearer the notes, they do not cross | NOT USED; TRUE OF BRAHMS | 2 nested slurs on pp 1, 4 (Viola 18, Violin 18) — the control door 2 must pass |
| 8. Grace-note slurs; dashed or dotted slurs; double slurs for chords | NOT USED, not counted | none seen on the tiles looked at |
| 9. Laissez vibrer; a tie into a second ending shown as a hanging tie | NOT USED | export writes a curve with no partner as seen-not-joined; no case counted |
| 10. Tremolo and ties | NO SOURCE | not counted |
| 12. Slurs cut by hand vary plate to plate; fine curves fade in reprints | NOT USED; plausible | 9 Litolff ties with no curve traced (round 1); not tied to this cause |
| 12. One tie for a whole chord in old prints | NOT SEEN | every chord note has its own curve on the tiles looked at |
| 13. Audiveris: tie = same step, octave, accidental; at most one bar apart; nothing between | RULED BY SEAN / USED | same test; same weakness (the knot) |
| 13. Audiveris: one head may hold a tie and a slur on one side; two slurs of one kind collide | USED IN PART | `_stacked_tie_and_slur`; nested slurs are legal on Brahms, so "two slurs collide" is NOT TRUE OF OUR PLATES |
| 13. Audiveris: pieces across systems pair by staff and at most 4 spaces of height | USED in another form | round-1 step 1 |

Second report, what is new:

| rule (Gerou and Lusk unless said) | mark | on our plates |
|---|---|---|
| A tie starts right of the first head and ends left of the next, touching neither; a slur is centred over the heads | NOT TRUE OF OUR PLATES | both tips beside the heads: 4 of 154 ties (Brahms), 30 of 390 (Litolff) [counted, round 2; box edges] |
| A tie's ends are level; a slur between notes one apart slopes | NOT USABLE as traced | trace ends do not separate [round 2] |
| A tie curves on the head side, opposite the stem; a one-pitch curve on the stem side is a slur | NOT TRUE OF OUR CHORDS; not counted for single notes | a two-note chord carries one tie over and one under (Sean 10-09, 12-12), so one is always on the stem side |
| A tie's middle sits in a space and its ends avoid touching a line | NOT TESTED | — |
| Across a line break a tie's two pieces stand at one height; a slur's pieces leave and arrive at an angle; a time signature at the break interrupts a tie | NOT TESTED — the one outside rule worth a count | belongs in the probe of round-1 step 1 (35 line-end pairs) |
| The accidental is not repeated on a tied note across a barline, but is at a new line or page (early primer) | RULED BY SEAN (11-24) / USED | `page_arc_bind._one_pitch_across_a_break` |
| A slur ends on the first note of a tied group in older editions (Dorico) | RULED BY SEAN (12-25) | section 7 |
| A very short slur looks like a tie and only its function tells them apart (Gehrkens); old tie-shaped curves can mean re-striking (secondary) | DIFFERS FROM SEAN'S WORDS — LISTED | no two-note case on our pages (section 4) |
| A triplet's grouping curve is shorter than a tie and is not a tie | NOT CHECKED | his rule: a tuplet only where its marking is seen |
| MUSCIMA++: a slur is linked to every head under it, a tie to its two; Rebelo: the two notes' pitch is needed | USED | — |

Conventions we were missing that would help: still none that tells a tie from a slur. One to count next: the height and angle of the two pieces at a line break.

---

## Not verified

- The Litolff truth is carried; Bassoon 88-91 and Horn 101 look like its faults, not ours.
- The curve capture and the saved gather rows are older than the scored files (before 2.635 A); the ledger-count row of a head may differ today.
- The 2.631 finder's rows are its own run of 12-23; its 4 disagreements with right heads were not looked at, and it is not in the pipeline, so "door 1 passes" is a dry run outside it.
- 2.610's hollow-head pictures (`hollow_head_picture_finds`) were not scored.
- The three page groups of the 42 notes are approximate; each note was seen once at small size.
- Why 17 tie items are not scored today; the cause of the lost slur at Clarinet 71-72.
- Door 2 and the convention of section 7 have no countable case on Litolff, and Novello has no truth: both rest on Brahms alone.
- The Bassoon 12 tie written over a printed natural was seen, not traced.
- Every rule attributed to a manual other than Gerou and Lusk, Gehrkens and the primer is second-hand; no nineteenth-century engraver's manual was read.
