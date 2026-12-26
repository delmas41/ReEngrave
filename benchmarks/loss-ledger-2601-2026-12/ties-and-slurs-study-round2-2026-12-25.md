# Ties, slurs and a note one line or space off: round 2 (ROADMAP 2.659)

Read-only. Written 2026-12-25 12:22 MST (from `date`). Checkout: the manager's, main at a6aeeaecd; nothing in it was changed, no gather, no whole-movement record load.
Labels: **[counted by me]**, **[ledger, checked]**, **[ledger, not checked]**. Path and function beside every mechanism; **ink** or **box** beside every value.

What was measured on. The written files are today's main after landings 5 and 6: `/private/tmp/claude-501/s/939606582134/scratchpad/l2653r2/final3/*.on.musicxml` with their mini-records, scored by `bar_truth.score_file` (STAGED) against his bar truth. The curves and their bindings are Probe CZ3's capture of the binder on tree e006d9744 (`probe-CZ3/cap/*.json`): one day older than the files; a note is joined to a curve by its glyph id. Heads and curve ends were measured by me on the saved page rasters, outside the pipeline.

CONVENTION ASSUMED / WHAT WOULD FALSIFY IT / NOT CONFIRMED: Litolff full-size truth is CARRIED from the pocket edition and not approved by Sean. One of the fifteen cases I looked at (Bassoon bar 88) is the truth or its pairing being wrong, not our file.

Scripts and data: `r2.py` -> `r2.json`; `an.py`; `rules_test.py`; `sheets2.py`, all in `/private/tmp/claude-501/s/939606582134/scratchpad/ties-study/round2/`.

---

## The cause, and the lesson

**Cause.** Looked at on the page, the knot is one thing: on the Litolff plate, HOLLOW half-note heads in wind chords on ledger lines (Flutes bars 49-54, Oboe 289, Clarinet 158, Trumpet 251, Violin 156) are placed one line or space off, and each such head stands in a tied pair whose other head is level with it. The tie is printed, traced and bound to both heads; it is then refused or called a slur because the two heads were read at two places (`ownership._page_binding`, STAGED ADJUDICATE). Ten ties and ten notes on his seven pages. If the head's place were right, all ten ties come right untouched.

**It is much smaller than the count by kind said.** Of Litolff's 56 notes one place off, only 15 stand on a curve bound to two notes; the other 41 have no tie to help them. On Brahms the knot does not exist (0 such notes).

**Lesson.** "Notes one place off" and "ties lost on a misread note" were added together as if a tie rule could reach them all. Counted note by note and looked at, his rule reaches 6 to 8 of 56. A situation is sized by the cases a rule can touch, not by the kind of loss it sits beside.

---

## A. The size of the knot

### Notes [counted by me]

| written note against his | Brahms pp 1, 4 | Litolff, 7 pages |
|---|---|---|
| right | 1334 | 3635 |
| one line or space off | 1 | 56 |
| wrong only by its accidental | 4 | 71 |
| two or more off | 6 | 10 |

The manager's ledger has 61 + 40 hanging (Litolff) and 5 + 17 (Brahms) **[ledger, checked: Litolff agrees to within 5; Brahms does not — mine counts scored pitch items one place off, the ledger counts first losses; not reconciled]**.

### (i) One-place-off notes standing on a bound curve

Brahms 0. Litolff 15 **[counted by me; all 15 looked at on the page, sheets A and B]**:

| what the page shows | count |
|---|---|
| his tie, two level hollow heads; the SECOND read off, the first right | 6 |
| his tie; the FIRST read off, the second right | 3 |
| his tie; both read off | 1 |
| a slur between two different notes, one of them read off | 4 |
| not our error: the page shows a tie of one pitch, the carried truth says a step (Bassoon 88) | 1 |

His rule, "the first note and the tie set the second": sets 6 right, carries a wrong first note onto a right second in 3, leaves 1 wrong. Five of the ten lie in ONE chain of tied flute chords (bars 49-54), where the misread alternates from bar to bar; a wrong first note there would run the length of the chain.

### (ii) Ties and slurs lost on a misread note, on today's files [counted by me]

| | Brahms | Litolff |
|---|---|---|
| his ties | 187 | 488 |
| right | 162 | 390 |
| lost by the tie's own cause | 16 | 43 |
| hang on a note one place off | 0 | 25 |
| hang on a note's accidental | 0 | 19 |
| hang on another note fault | 9 | 11 |

Round 1 had 505 Litolff ties on the CZ3 files; today's scorer pairs 488 (not explained). Of his tied notes written one place off (13 mapped), the file ties none; of those wrong by accidental only (14), the file ties 9 — the tie is there, the scorer hangs it on the note.
Bound pairs that are his ties: Litolff 453 — written tie 434, refused 15 (`step_unread` 7, `step_conflict` 4, `step_between` 3, accidental unknown 1), slur 4. Brahms 155 — tie 153, slur 1, refused 1. So the kind decision loses 19 bound ties on Litolff, 2 on Brahms. (Round 1's "about 24" was a bar-level join and too high.)
Slurs: not re-counted this round; round 1 stands (5 of 50 lost slurs hang on a note).

### (iii) Accidental losses on a tied-to note [counted by me]

Litolff: 17 of the 71 accidental-only notes are the second note of his tie. In 16 the tie IS written and the FIRST note has the same fault: the tie carried the first note's wrong pitch faithfully. 1 is refused (`step_conflict`). Brahms: 0 of 4. The manager's "accidentals not carried through a tie 5 + 13" **[ledger, checked: not confirmed — in 16 of 17 the carry worked and the origin is the first note's sign]**.

### (iv) The pairs that must be left alone [counted by me]

Slurs read RIGHT between two notes one place apart, over a barline: Brahms 24, Litolff 39 (4 of them under 6 spaces wide). By my head-ink measure every one is at least half a space apart (Brahms: all at least 0.7 of a half-space unit; Litolff: 2 between 0.5 and 0.7). Also: bound pairs where his two notes are at the SAME place and he marks no tie: Brahms 8, Litolff 12 (not looked at; any "level means tie" rule would touch them).

---

## B. The ideas, each dry-run

The measure used in ideas 1 and 4 (mine, outside the pipeline): the head's centre is the mean of the ink rows inside its box that are at least 45% black (**ink**; the **box** only says where to look); the staff's five lines are found from the ink in a strip at the head's own x (**ink**, local); the place is the centre's height below the top line in half-spaces.

**1. Level by ink, pair by pair.** *Two heads joined by a curve are level when their own ink sits at one height against their own staff lines; level and next to each other is a tie, and the second note has the first's pitch. Never where the second note prints its own sign; never where the heads are half a space apart.*
His ties: Brahms 152 of 153 measured pairs under 0.5 (150 under 0.3); his one-apart slurs: 0 of 54 under 0.7. A clean gap on Brahms. Litolff ties: 382 of 448 under 0.5; one-apart slurs: 5 of 76 under 0.5 — the simple centre is fooled by hollow heads in chords.
Dry run, level under 0.5, no sign on the second **[counted by me]**: Litolff reads 8 new right ties (3 also set the second note right), carries a wrong first note in 5, makes 5 NEW wrong ties out of pairs today refused, touches 5 same-place pairs he does not tie. Brahms reads 1, changes 0. **Does not pass on Litolff with this measure** (reads 8, invents 5). It needs the proper hollow-head ink finder (2.609 / 2.631 / 2.635) before it can be judged.

**2. The curve as the witness.** *A tie's two ends stand at one height; a slur between notes one place apart slopes.* Measured from the saved trace ends (**ink**): his ties, Brahms 28 of 147 within 0.3, 76 beyond 1.3; the one-apart slurs spread the same way. Also counted (outside manuals' rules): both tips beside the heads — ties 4 of 154 (Brahms), 30 of 390 (Litolff); curve height — Litolff ties are DEEPER than slurs (238 of 390 over 1.5 spaces; 22 of 56 slurs under 0.6). **No separation by any of them. Dead as measured.** It matches 2.591 / 2.593 r6.

**3. Which note is wrong.** *Where the two notes of a tie were read at two places, the note read plainly sets the one read as a guess, whichever comes first; where both were read plainly, the first sets the second and both are written blue. Never a plain note moved by a blue one.*
On the ten looked-at ties **[counted by me]**: the wrong note is the blue one in 5 (A-2, A-4, A-6, B-5, B-10) and the right note is never the blue one. Plain sets blue: reads 5, changes 0 right, invents 0. Both plain (4): first sets second gives 3 right and 1 right note made wrong (B-6, Flutes 52). Both wrong (1) stays wrong. Ten cases on one plate with carried truth: a small sample.
Not done: the chain vote (every note of a chain is one pitch) — the flute chain is the test for it.

**4. The tie sends us back to look.** *Where a curve and its two heads disagree, read the doubtful head again from its own ink before anything is written.* With my simple re-read (place from the head's ink rows, the staff's offset taken from that staff's right notes) **[counted by me]**: of the 56 one-off notes it gives his place in 25, our wrong place in 29, another in 2. Control: it moves 346 of 3443 RIGHT Litolff notes (10%) and 31 of 1256 on Brahms. On the ten ties: the wrong head comes out at his place in 7, and 2 right heads are disturbed. **Does not pass with a simple reader.** What it shows: for 29 of 56 the ink the box points at really sits at our place — the box is on other ink (the next head of the chord, a ledger line) or the truth is off. That agrees with the ledger's 34 "box at our height" against 20.

**5. A tie and a slur stacked (Sean, today: "The tie is always the one closest to the notes and the slur is on the outside above or below.").** Brahms: 55 notes carry two or more curves on one side; where his note is tied (49), the curve whose TIP is nearer the head is our written tie in 39, the outer one in 8, neither in 2 **[counted by me; tip height against the head's box centre — box]**. In 7 of the 8 the nearer-by-tip curve is the LONGER one: a slur's tip tucks in beside the head while the tie starts next to it. So nearness has to be read between the two heads, over their span, not at the tip; I did not measure that. Litolff: my count is inflated by run pieces and is not used; his Litolff truth has 6 ties with a slur on the same notes.
Where the code says something else today: `arc_claim.py:9` quotes "the tie is always closer to the staff than the slur"; `arc_claim.py:482-489` rests the chord end on the 10-09 top/bottom rule; `ownership._stacked_tie_and_slur` (2.595) acts only on exactly two curves bound to the same PAIR (not re-read this round for what it measures). Each should read nearness from the curves' and heads' ink.

**6. The accidental through the tie.** The carry itself works (16 of 17). What stops the note being right is the FIRST note of the chain: its sign not read, or read wrong. Ideas 1 and 3 do not reach these; the first note's sign does. His words today ("the second note does not have an accidental") are already the binder's test across a break (`page_arc_bind._one_pitch_across_a_break`).

**7. From outside.** Every reader we found decides tie or slur from the two notes' pitch (Audiveris: same step, octave and accidental) and has the same weakness. No shape rule in the manuals separates them on our plates (idea 2). See the last section.

---

## C. How it fits together

One cause upstream: the place of a hollow head on ledger lines in a chord (Litolff). Right there, 10 ties and 10 notes follow with no tie rule at all, and it is the ledger's largest loss (61 + 40). The 16 accidental chains have a different single cause: the first note's sign. The 43 ties lost by their own cause and the line-end losses of round 1 are separate from both.

Order, largest reach first:
1. **The head's place by ink for hollow heads on ledger lines in chords** (the existing finders). Proof of reach still needed on both plates; size is the ledger's, not mine.
2. **Round 1, step 1: one curve across a line break, made once, from ink.** 16 lost of 35 on his pages.
3. **His rule with a direction** (idea 3 over idea 1): in ADJUDICATE, after the heads are read. Plain sets blue either way; both plain, first sets second, both blue. Reach 8 to 10 ties and as many notes on Litolff, none on Brahms. Replaces the `step_conflict` / `step_unread` / `step_between` refusals for level pairs. Still needs: a level measure that passes on Litolff chords (idea 1 failed with mine), and question 1 below.
4. **Round 1, step 2: the curves at one note read together**, with today's ruling (nearest the notes is the tie), nearness read over the span.

Not to do: tip positions, flatness or end heights as a tie-or-slur witness (all counted, none separates); a general re-read of every head by a simple centre (moves 10% of right notes); "first sets second" applied blindly (3 right notes made wrong in 10); any "level means tie" without adjacency and the 63 right slurs as a standing control.

---

## D. Questions only Sean can answer

1. (New; his words today give "the first note sets the second".) When the FIRST note of the tie is the one we are unsure of and the second was read plainly: (a) the sure note sets the unsure one, in either direction; (b) always the first sets the second; (c) write both blue and change neither.
2. (New.) In a chain of ties — one chord held across several bars — where our readings differ from bar to bar: (a) the pitch most of the chain's notes were read at sets the whole chain; (b) only the first note sets it; (c) no vote, each pair alone.

Sheets (prepared, not sent; key apart in `sheets_key_round2.json`):
- `/private/tmp/claude-501/s/939606582134/scratchpad/ties-study/round2/sheetA_first_note_sets_second.png` — six pairs his rule sets right.
- `/private/tmp/claude-501/s/939606582134/scratchpad/ties-study/round2/sheetB_first_note_is_the_wrong_one.png` — ten tiles: the four ties whose first note is the wrong one (B-5, B-6, B-7, B-10), four slurs, one stray fragment (B-1), and B-3, where the page and the carried truth disagree. Before it goes to him the sheet should be cut to the four ties.

---

## Engraving rules on ties and slurs (Sean's request, 2026-12-25)

A Sonnet research agent collected 101 rules with sources: `/private/tmp/claude-501/s/939606582134/scratchpad/ties-study/round2/engraving-rules-research.md`. It could NOT reach Gould, Ross, Read, Stone or any house style book; what it attributes to them is second-hand. Read at source: Audiveris `SlurInter` / `SlursBuilder`, LilyPond notation and internals, MusicXML 4.0, Coulon's list of notation mistakes, MuseScore and Dorico pages. It found nothing on tremolo with ties and nothing specific to Litolff, Breitkopf or Novello.

I read and checked sections 1-4, 6, 7 and 11 (about 55 rules). Sections 5, 8, 9, 10, 12, 13 are **NOT CHECKED this round**. A rule from a manual is an outside convention, not a fact about our plates; where it differs from Sean's words both are listed and no winner is picked.

| subject and rule | mark | on his pages / in our reader |
|---|---|---|
| 1. A tie runs head to head beside the heads; a slur starts over or under the head centre (Coulon 3.1; Ross, Powell second-hand) | NOT TRUE OF OUR PLATES | both tips beside the heads: ties 4 of 154 Brahms, 30 of 390 Litolff **[counted by me; box edges]** |
| 2. Outer ties of a chord point outward; upper half up, lower half down (Dorico; Gould second-hand) | RULED BY SEAN (10-09, 12-12) / USED | `arc_claim._bind_end_by_rule`, `page_arc_bind.closest_binder`: the side picks the outer note |
| 3. One tie per chord note; older epochs sometimes one tie for a whole chord (Coulon) | USED / the old practice NOT SEEN | each chord note has its own curve on the tiles looked at; never asked of Sean |
| 3. A tie joins only heads of equal pitch (LilyPond) | RULED BY SEAN / USED | `ownership._page_binding` |
| 4. Of two stacked curves the tie is nearer the heads | RULED BY SEAN (today) / USED IN PART | see idea 5: the code still carries "closer to the staff" and a tip measure |
| 4. A slur starts on the first and ends on the LAST note of a tied group; older editions end it on the FIRST | NOT USED / our plates follow the OLD practice | Brahms: slur starts on the first note of a tied group 72 times, ends on the first note 4 times, on the last 0 **[counted by me, from his truth]** |
| 6. Across a line break a tie is two half-pieces; the second starts after clef and key | RULED BY SEAN (11-13) / USED | `page_arc_bind.piece_at_system_edge`, EXPORT `_across_system_spans` |
| 6. The second half is sometimes not printed in old editions | USED | EXPORT `_edge_to_next_first_note`; pieces with no pickup: 12 (Litolff), 34 (Brahms) per movement **[ledger, not checked]** |
| 6. Audiveris joins an ending and a beginning piece when the staves match and the heads differ by at most 4 spaces | USED in another form | ours pairs by part, run order and height; see round 1 for where it fails |
| 7. No new accidental on a tied note in the next bar | RULED BY SEAN / USED | `export._record_tie_spans` |
| 7. At a new line the accidental is restated as a courtesy | RULED BY SEAN (11-24: a restatement is never a reason for a slur) / USED | `page_arc_bind._one_pitch_across_a_break` |
| 7. The carried accidental does not hold for later notes in that bar | NOT CHECKED against DECISIONS:91 (within-bar carry) | LISTED: may differ from what we do; not looked at |
| 11. A tie is flatter and lower than a slur (LilyPond: 1 space against 2) | NOT TRUE OF OUR PLATES | Litolff ties are deeper than its short slurs **[counted by me]** |
| 11. A tie never slopes; its tips are at one height | NOT USABLE as measured | trace ends do not separate (idea 2) |
| 11. Pitch equality decides, not the drawing (MuseScore, MusicXML, Audiveris) | RULED BY SEAN / USED | and it is the knot: a head one place off flips the kind |
| 11. A curve between two notes of one pitch is not always a tie (CCARH, second-hand) | DIFFERS FROM SEAN'S WORDS — LISTED | Sean 10-29 / 11-24: two adjacent notes of the same pitch joined are a tie. His pages hold 8 (Brahms) and 12 (Litolff) bound same-place pairs he does not tie; not looked at |
| 11. A tie joins only adjacent notes; nothing of the voice stands between | RULED BY SEAN (10-01) / USED | `adjudicate_tie_pair`, `same_pitch_heads_between` |

Conventions we were missing that would help: **none that tells a tie from a slur.** Two smaller ones: a slur that ENDS at a tied group ends on its first note on our plates (the binder should expect a slur end on a note that also starts a tie); and one tie for a whole chord exists in old engraving (ask Sean only if a case turns up).

---

## Not verified

- The Litolff truth is carried; at least one looked-at case is its fault.
- The curve capture is one tree older than the scored files.
- My head and staff-line measures are simple ones built for this count; ideas 1 and 4 failed with THEM, which does not close the ideas.
- The chain vote, the mid-span nearness of stacked curves, and what `_stacked_tie_and_slur` measures.
- The 41 one-off notes with no bound curve, and the 20 same-place pairs he does not tie, were not looked at.
- Slur losses were not re-counted on today's files.
- Research sections 5, 8, 9, 10, 12, 13; every rule attributed to a printed manual is second-hand.
- Sheet B needs cutting to its four tie tiles before use.
