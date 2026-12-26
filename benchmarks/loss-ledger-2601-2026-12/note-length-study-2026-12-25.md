# The note-length holdouts: why the last wrong and open lengths are not being read

ROADMAP 2.660. A read-only study, 2026-12-25, on main `06b265a99`. Nothing in the repository was changed; nothing was gathered.
Every mechanism below is on the **STAGED** path (`tools/omr/staged/`) unless it says LEGACY. No LEGACY code is involved in any holdout.

**CONVENTION ASSUMED / WHAT WOULD FALSIFY IT / NOT CONFIRMED.** The full-size Litolff truth (pp 1, 2, 3, 5, 7, 8, 9 of imslp575951) is CARRIED from the
pocket edition and is not approved by Sean. Every Litolff "right" and "wrong" below leans on it. I looked at all 26 Litolff holdouts on the page image and
found none where the carried truth disagrees with the print [counted by me: 0 of 26]; a second look by Sean on any tile would falsify that.

Number labels: `[counted by me]` = from the saved records and his truth files by my scripts in this folder; `[ledger, checked]` = the 12-25 ledger's
figure, reproduced by me; `[ledger, not checked]` = taken from the ledger or a probe's FINDINGS as written.

How "right" is counted: `heads.json` (my file) gives every head on a truth page its ADJUDICATE verdict, its later verdicts, what the written file holds
for it (from the traced reads `l2653r2/final3/*.on.symbols.json`), and a label against his bar by pitch and value. The match is order-free inside a bar,
so two notes of one pitch in one bar can swap labels (holdouts 29, 30, 34 show "right" there; I count them as lost, by the ledger's row).

---

## The cause, and the process lesson

**Cause.** 19 of the 26 Litolff holdouts are one fault in four places: **a weaker reading is allowed to overrule a stronger one without the two being
weighed** — (A) the page band reader's "nothing at this stem end" throws away a beam the stroke reader counted on that very stem; (B) a white streak
a hair over the cut turns a black head into a half; (C) a speck a fifth the size of a dot is taken as a dot; and then (S) the stem rule copies the
wrong half or the wrong dot onto the stem-mate that was read right. The other 16 (10 flags, 4 beams, 1 dot, 1 scrap) are **another mark's ink at the
stem end or the dot, where the detector drew no flag or dot box and the ink fall-back reader was asked** — 6 of the 9 Brahms holdouts are this.

**Process lesson.** The ledger's reader word hid it. `head_and_marks` is the catch-all return at the bottom of `adjudicate_duration`
(`adjudicators/rhythm.py`), so "decided to another value: head_and_marks 17" is five unrelated ink situations under one word; and "changed by a rule
after it was decided: `bar_disagrees_with_decided` 3" is not a change at all — that rule only marks the note blue (value before = value after in all
three [counted by me]; Probe AE said the same on 12-20). A loss has to be counted by the reading that was overruled, not by the last word the reader
printed. Second lesson: two rulings of Sean's that would have stopped 11 of these were ruled and never wired where the decision is made
(2026-10-17 "if there are 2 and they disagree then it can't be decided"; rule 8, a fall-back never converts "cannot tell" into an answer).

---

## PART 1 — Everything tried before, against the tree

Switch defaults below were read by me from the tree with every `OMR_*` unset (`switches.sh` in this folder) unless marked [history sweep], which is
a sub-agent's check I did not repeat.

| lane / probe | what it tried | what it measured | today, and who closed it |
|---|---|---|---|
| 2.65 (Oct) | Sean's blind check of 22 beam/flag heads | 12 right, 2 wrong, 8 open | closed by Sean's tiles; fed 2.69–2.74 |
| 2.69 | count the flag HOOKS at a stem tip (`gather.stem_tip_hooks`; `hooks_counted`, `flag_ink_unread`) | landed on Sean's "Land 2.69" | LIVE. Today on truth pages: 21 right, 2 wrong (holdouts 30, 40), 3 left open (28, 39 + 1) [counted by me] |
| 2.71 | a tremolo slash is not a beam or flag (`Q.STEM_SLASH`, `_not_a_slash`) | Sean "land" | LIVE |
| 2.73 | a hollow head cut by a line | Sean "Land" | LIVE |
| 2.74 | a beam joins two stems, is straight, is thicker than a hairpin (`Q.BEAM_STROKE_INK`) | Sean "Land it" | the October bar-crop beam reader it fed was deleted by `cf9fd89a8` (2.319 step 3) [history sweep]; its rule lives on in the page band reader (2.419/2.423) |
| 2.78 | one stem, one value (`adjudicate_stem_value`, `share_stem_value`) | Sean 10-09 "no exceptions"; 14 tiles | LIVE. His 10-17 ruling (two heads that disagree cannot be decided) was never built into it — see Part 2 |
| 2.82 | a real beam refused as too thin | root cause was stems (37 of 170 heads under his beams had no stem) | landed, Sean "yes" |
| 2.447 | a decided note keeps its length on a STRING staff | census: 139 changes by EVALUATE, 32 wrong, 17 on strings | LIVE (`OMR_STRING_NOTE_KEEPS_ITS_LENGTH` default on). Wind staves were left out by design |
| 2.455 | different lengths printed together on a wind staff are voices | counter only | landed, no reader change |
| 2.459 | why ADJUDICATE narrows a stemmed note | 5 causes, none ≥ 10 | STOPPED after two rounds (ours); `OMR_NO_STEM_NOTE_BY_THE_BAR` is not in the tree (0 files) |
| 2.518 | where a wrong rest length is first lost | the safe rest rule does too little | held off, not landed (ours) |
| 2.568 | a length once read is not reopened by a reader that cannot tell | Sean 12-16, Timpani bar 8 | LIVE (`OMR_CANNOT_TELL_NEVER_OVERTURNS`). It protects the count only when the band reader's state is not "read"; the "clean tip" answer of group A goes straight past it |
| 2.583 | trace of Flutes bar 9's A-flat | the flag is above the bar's crop (crop stops 6 spaces above the staff, the stem tip is 7.9 up); a cut-stem marker is filed and nothing reads it | trace only, nothing built; holdout 29 is still this |
| 2.596 | what would the 11-09 ruling write for an open length | 10 notes on three pages; the counter had inflated it | stopped at the count (ours) |
| 2.597 | the bar settles a note of two possible lengths (Sean 10-17, 12-09) | built OFF; counter fix landed | both bar-rule switches default OFF today; closed 12-21 by review (ours), not by Sean |
| 2.615 | a lone eighth's flag read from its own ink at the tip of the ink-joined stem | reach 17 lost / 9 right (Probe AQ) | LIVE, blue. Today 6 right on Litolff truth pages; it refuses holdouts 25/26 ("no ink at the tip"), 29 ("stem shorter than a stem"), 34 ("ink left of the stem") [counted by me] |
| 2.634 | a beam on the stem keeps the head black unless a tremolo | Probe BV: 8 targets | LIVE. It asks the beam count AFTER `join_count`, so where group A zeroes the beam it has nothing to act on |
| Probe AE (12-20) | looked at 49 length rows | groups by crop look; corrected "the bar changed it" | no rule-checked sort; nothing built |
| Probe AP (12-21) | wrong/open lengths on black heads | likeness: stem joined by BOX in one reader, by INK in another | NOT A LANE (ours) |
| Probe AQ (12-21) | the box join of stem to head | 5 lost against 140 right where box and ink joins disagree | NOT A LANE (ours); its lone-eighth count opened 2.615 |
| Probe BU | cutting stacked signs apart | broke 14 right notes | NOT A LANE (ours) |
| Probe BV r1–r3 (12-23) | head by head: "the head is read before the beam and wins"; "one wrong head overwrites its stem-mates" | r2 Job 1, `share_stem_value` never overwrites a decided mate: loses 14 right pitches and 3 right ties because decided heads in conflict leave the file; Job 2 → 2.634 | Job 1 NOT A LANE (ours). The source of the conflict was never fixed |
| Probe BW, BX (12-23) | not note length: a head not written because another mark took its ink (BW); a dynamic's letters counted by boxes (BX) | sent out with BV; the manager's likeness across them was "one reading silences another before both are weighed" | headlines read by me, bodies not; [ledger, not checked] |
| Probe CS (12-24) | a note held back with its length open between two values | "another mark's ink touches the stem end"; a widened bar rule reads 6 of 10 and invents 1 on Novello | NOT A LANE, door closed with its count (ours) |
| ledger recounts 12-23, 12-25 | by cause | today: 26 + 9 first losses | [ledger, checked]: I reproduce 26 and 9 |

**Ideas tried more than once** [history sweep, with my reading]: the flag at the stem tip (about ten lanes from 2.69 to 2.615); the bar settling a
value (about thirteen, ending OFF in 2.597); sharing a value along a stem (seven, from 2.78 to 2.447); the head fill against the beam (2.43, 2.148,
2.220, 2.414, 2.634); dots (twelve or more). Each round patched the reader that spoke LAST. None asked which of two readings of the same note should
be believed when they differ — the one question that joins 19 of today's 26 Litolff holdouts.

**Named and never tried**: 2.149 (one reading order for every note decision); claiming other marks' ink before the flag and beam count (Probes CS,
CN); the tip reader on the ink-joined stem (AQ dry run only); a per-voice bar sum (2.308); the 10-17 two-heads ruling inside `adjudicate_stem_value`;
reading a dot's SIZE from its ink (the ink is measured at GATHER and nobody reads it — see C below); the cut-stem marker of 2.583.

**Documents against the tree** [history sweep]: `docs/flags-2026-09.md` still lists dead switches as ON (`OMR_BARE_STEM_BAR`, `OMR_ONE_BEAM_COUNT` —
my grep: no switch constant of either name is left in `tools/omr`); ROADMAP statuses for 2.365–2.368, 2.447, 2.568, 2.598 are stale against main.

---

## PART 2 — How a note's length is read today (STAGED), stage by stage

"ink" = the value is read from the mark's own pixels; "box" = from a detector box's class, edge, centre or overlap.

**GATHER** (decides nothing)
- Head and its kind: the detector's box and class — **box** (`glyph_box`, `Q.NOTEHEAD_CLASS`). Beside it two ink readings of the head's inside:
  `Q.HEAD_INTERIOR_WHITE` (`rows_share`, the share of the head's rows that show white; 2.148) — **ink**; `Q.HEAD_INK` (`head_ink.py`, 2.220) — **ink**.
- Stems: `Q.STEM` and the stroke map's verticals (`Q.STROKE`) — **ink**.
- Beams: the stroke map's horizontals (`beam_stroke`, `beam_stroke_ink`, `beam_stem_join`, `beam_stem_levels`) — **ink**; and once per page the band
  reader `beam_ink.gather_beam_ink` → `read_end` files, for both ends of every stem-long vertical stroke, how many beam bands stand there
  (`Q.BEAM_INK_AT_STEM`) — **ink**. A band that joins only one stem is recorded as "not a beam" (`_not_a_beam`, 2.423) and the end is filed
  `state "read", certain 0, possible 0, why "no_band_at_tip"` (`beam_ink.py:1049`).
- Flags: the detector's flag boxes (`Q.FLAG`) — **box**; and `gather.stem_tip_hooks` counts hooks in a window at the stem tip (`Q.STEM_TIP_INK`) —
  **ink inside a box-placed window** (the window comes from the stem's box end in the bar crop; a stem that leaves the crop has no tip).
- Dots: the detector's dot boxes (`Q.AUG_DOT`) — **box**; their place on the staff (`dot_staff_position`, local ink) — **ink**; `dot_stroke_ink`
  files the dot's ink pixel count — **ink, and nothing reads the count as a size**.

**ADJUDICATE** — `adjudicators/rhythm.py:adjudicate_duration` (lines 5064–6089). Value = head base ÷ 2^levels × dots. In order:
1. A rest goes to `_rest_ruling`.
2. Head kind: `_head_class` — **box**. Then the fill is asked FIRST (`_head_reads_hollow_first`, **ink**): `rows_share ≥ 0.18` → hollow; a
   black-class head read hollow with a stem becomes a half here (`settled: half_on_a_stem`), before any beam or flag is read. `_head_ink`
   (**ink**) is the second fill reading; where the two differ the note is blue (`head_reads_disagree`) or narrowed (`head_fill_from_ink`).
3. Stems: `_stems_on` — **box overlap**; `page_own_stems`, `_stem_joined` (2.306/2.386) — **ink**.
4. Beams: `_one_beam_count` → `beam_strokes.beam_count` counts the beam strokes the stem's ink meets — **ink** (which stroke is the stem is picked
   from the head's **box** side). Then `beam_ink.join_count` (`beam_ink.py:1375–1410`) REPLACES each stem's count with the page band reading at its
   tip whenever that reading's state is "read". 2.568 keeps the stroke count only when the band reader's state is not "read". 2.634
   (`beam_keeps_the_head_black`) is asked after this, on the replaced count.
5. Flags: `_attached_flags` (detector flag boxes joined through stems — **box**), `_flags_on_reach_stem`, `_flags_on_ink_stem`, 2.615
   `_flag_from_its_ink_at_joined_stem` (**ink**, written blue), `_stem_tip_flag_ink` + `_stem_tip_hook_count` (**ink in a box-placed window**):
   a counted hook decides (`hooks_counted`), an uncounted one narrows over one or more flags (`flag_ink_unread`), flag boxes that disagree narrow
   (`flags_disagree`).
6. Dots: `_attached_dots` — the nearest head to the dot's left by `dx + 2·|dy|` of the **boxes**; 2.437 joins by **ink**; 2.598
   (`aug_dot_join.dot_is_another_marks_ink`) refuses a dot whose **ink** is already a rest's, an arc's, a letter's or a head's. Nothing asks how big
   the dot is.
7. The return word: `flags_disagree`, `beams_ambiguous`, `hooks_counted`, `flag_ink_unread`, `hollow_head_bare_stem`, `head_reads_disagree`,
   `head_fill_from_ink`, `no_stem_joined`, `beam_joined_to_its_stem`, … and for everything else **`head_and_marks`**.
- Value shared along a stem: `adjudicators/stem_value.py:adjudicate_head_stem` says which stem a head stands on (**box** reach/flush, then
  `_head_stem_by_ink`, **ink**); `adjudicate_stem_value` gives the stem ONE value: **any** decided hollow head makes the stem a half
  (`stem_value.py:1437`), **any** decided dot makes it dotted (`:1503–1511`). The only guard is 2.414(b): a hollow that is itself a blue guess does
  not outvote a decided black head. Voices: `adjudicate_voices`, `adjudicate_unison_voices`.

**EVALUATE** — `consequences.py`
- `share_stem_value` (reason `stem_value_follows`) writes the stem's value over every head on it, **including a head already DECIDED to another
  value**. Its own docstring says why it thinks it may: "one stem, one value is forced, so a head that disagrees with its stem is wrong by
  construction". The convention is forced; **which of the two heads is wrong is not** — that was chosen upstream by "any hollow, any dot wins", a
  BEST answer executed as if it FOLLOWED. This is how a DECIDED note is moved against "a DECIDED note is never moved" and against his 10-17 ruling.
  2.447 exempts string staves only. On his truth pages it overwrote a decided value 6 times and was wrong 6 times [counted by me].
- `reconcile_chord_duration`: a narrowed head takes its decided chord-mate's value.
- `reconcile_duration` (reason `bar_disagrees_with_decided`): the bar does not fit the meter; it **marks** the note blue and lists the bar's
  alternative. It does not change the value.
- `size_measure_rest` and the other rest sizers.

**INFER** — `inferences.py`: `collapse_duration_by_column`, `collapse_duration_to_barline`, `collapse_narrowed_by_bar` (2.97), the lone-event rule,
`_two_length_guesses` (2.597, OFF), `_missed_dot_guesses`. Only among a reader's own candidates; all written blue. [named by `flow_map --quantity
Q.DURATION`; I read the docstrings, not every body]

**EXPORT** — `export.py:_place_notes`; `guess_of`, `head_ink_guess_of`, `no_stem_guess_of` draw blue. A length still NARROWED is not chosen for:
the note is held out and its bar is red. A chord's length is the mode of its heads' (`_events`); `_settle_by_stem` writes a string stop.
[named by `flow_map`; bodies not read by me]

---

## PART 3 — Every holdout followed

n = my trace number (`trace35.json`). Litolff = full size, truth carried. "→" = his value → what we wrote.

### Litolff (26)

| n | where | his → ours | what is printed, and where the reading went wrong |
|---|---|---|---|
| 1, 2 | p1 Oboes bar 18, D5 and F5 | eighth → quarter, plain, red bar | Three beamed chords, beam below; these two are the LAST chord. The stroke reader counted 1 beam joined to the stem; the page band reader filed "nothing at this end"; `join_count` took the band reader. **A** |
| 3 | p1 Oboes bar 33, Eb5 | quarter → half, plain | Black head with a white streak from wear, then a quarter rest. Fill reader: hollow by 0.055 over its cut. **B** |
| 4 | p1 Trumpets bar 44, C5 | quarter → half, blue | Black, squarish head, then a quarter rest. Detector class "half"; the ink reader agreed by 0.012. **B** |
| 5 | p3 Horn bar 88, C4 | half (tied) → dotted half | The tie's arc is broken; its loose end sits beside the head and was boxed as a dot (score 0.41, a fifth of a head). **C** |
| 6 | p3 Horn bar 88, C5 | half → dotted half | Read right (half), then given its stem-mate's false dot. **S** (source: 5) |
| 7, 8 | p3 Violin bar 109 (two staves), Bb3 | eighth → quarter, blue | FIRST note of a beam, below the staff. Stroke reader: 1 beam joined. Band reader: saw the band, found it joined to one stem only, called it "not a beam", filed "nothing here". **A** |
| 9 | p2 Flutes bar 56, A5 | quarter → half, blue | Black head on ledger lines with a white speck; hollow by 0.001. **B** |
| 10 | p2 Flutes bar 56, Gb6 | quarter → half | Read right, then given the half of 9. **S** |
| 11 | p2 Bassoons bar 52, Eb3 | half (tied) → dotted half | Read right; its stem-mate A3 took a speck as a dot (score 0.36, a tenth of a head). **S** (source: a **C** dot) |
| 12 | p2 Violin I bar 50, D5 | eighth → dotted eighth, plain | The next note's natural sign is printed in broken pieces; one piece boxed as a dot (0.40). **C** |
| 13 | p5 Violin bar 156, G5 | eighth → not written | An eighth rest, then three beamed notes, beam below; this is the first. No stem found touching the head. **E** |
| 14 | p5 Violin bar 168, A4 | eighth → not written | A LONE flagged eighth; its flag stands against the next chord's sharp. No flag box, no stem found. **D** |
| 15, 17 | p5 Violin bar 169, A4 and F#5 | half with a slash → dotted half, blue | The tremolo slash under the chord was boxed as a third notehead (C4, 0.62); a speck beside it was boxed as its dot (0.39); the chord took that length. **C** (first cause: the slash read as a head) |
| 19 | p5 Viola bar 167, F3 | eighth → dotted eighth | A speck above-right of the head boxed as a dot (0.26). **C** |
| 20 | p5 Viola bar 168, C4 | eighth → not written | Chord in a beamed group; the stem was read with beams on both sides, one or two below. **E** |
| 21 | p9 Bassoon bar 278, Ab4 | eighth → quarter | Read right from its beam, then overwritten from its stem-mate F4, which was open. **S** (source: an **E** note) |
| 22 | p9 Bassoon bar 279, F4 | quarter → half | Two black heads fused, then a quarter rest; hollow by 0.005. **B** |
| 23 | p9 Bassoon bar 279, Ab4 | quarter → half | Read right, then given the half of 22. **S** |
| 24 | p9 Viola bar 284, Ab4 | eighth → quarter, blue | First note of a beam, very short stem, "sf" beside. As 7 and 8. **A** |
| 25, 26 | p9 Viola bar 296, Eb3 and A3 | eighth → quarter, plain | A chord with one clear flag. No flag box; the ink reader says "no ink at the tip". I did not find why. **D** |
| 27 | p7 Viola bar 228, D4 | eighth → not written | Last chord of the bar, stem against the barline; "several stems". **E** |
| 28 | p8 Cello bar 273, C3 | eighth → not written | One clear flag; hooks counted "one or two". **D** |

### Brahms (9)

| n | where | his → ours | what is printed, and where the reading went wrong |
|---|---|---|---|
| 29 | p1 Flute bar 9, Ab6 | eighth → quarter | Clear flag high above the staff, above the bar's crop (2.583's finding, still true). **D** — cannot be read from the crop; the ink is on the page |
| 30 | p1 Flute bar 11, Ab5 | quarter → eighth | A slur begins at the stem's end and was counted as a hook. **D** |
| 32 | p1 Timpani bar 8, C3 | eighth → not written | The beam lies along the top staff line; no stem found touching the head. **E** |
| 33 | p1 Violin bar 12, F4 | eighth → not written | One flag, boxed twice by the detector as one flag and as two; the two boxes "disagree". **D** |
| 34 | p1 Viola bar 11, Ab3 | eighth → quarter | The tie's arc crosses the flag; ink reader: "ink left of the stem". **D** |
| 36 | p1 Horn bar 22, E4 | dotted half → half | A clear dot where the tie starts; the detector drew no dot box there (its neighbour's dot was boxed and read). **F** |
| 38 | p4 Viola bar 63, Ab4 | dotted quarter → double dotted | One dot, and a small dash of ink right of it boxed as a second dot (0.30). **C** |
| 39 | p4 Cello bar 78, F2 | eighth → not written | One flag; a slur begins at the stem end; hooks "one or two". **D** |
| 40 | p4 Contrabass bar 78, F2 | eighth → sixteenth | The same figure; the slur start counted as a second hook. **D** |

### The groups, counted both ways

All counts in this section are [counted by me] from `heads.json`, `beamrows.json`, `dotrows.json` on the nine truth pages.

**A — the note at the END of a beam: the beam was counted on its stem, then thrown away (5; Litolff 1, 2, 7, 8, 24).**
Situation, by the reader's own rows: the stroke reader counted one beam or more joined to this stem with nothing against it, and the page band
reader filed "read: nothing at this end". That happens on 13 heads: 5 lost; 2 right only because a later, weaker reader rescued them in blue
(Viola p1 — a lone flagged eighth whose flag the stroke reader took for a beam — by flag ink; Cello p5 by the bar); 6 where dropping the beam was right (4 Oboe heads on Litolff p8 and 2 Bassoon heads on Brahms p4 — his
notes there are quarters and halves, the stroke was not a beam). Where the two readers agree: 3,755 Litolff and 1,347 Brahms heads right.
What tells the 7 from the 6: in 6 of the 7 (all but the lone flagged eighth) the SAME beam stroke is read as a beam by the band reader at three or more other stems; in none of the 6.
In 7, 8, 24 the band reader's own first answer was "doubt: a band here, joined to one stem" — a cannot-tell turned into "none".
All five are the first or last note under the beam. Hanging in those bars: 11 rows.

**B — a black head with a white streak read as a half (4; Litolff 3, 4, 9, 22).** Every one is "quarter, then a quarter rest" in 2/4.
The fill reader's hollow on a black-class head: by less than 0.06 over its cut — 3 heads, 3 wrong, 0 right; by 0.10 or more — 10 heads, of them
1 right, 2 right in value, 0 wrong, 7 not judged (not written or pitch off). Black read black: 2,622 Litolff and 1,301 Brahms right. Holdout 4 came
by the other door (detector class "half", ink margin 0.012). Hanging: the ledger's four "extra rest written" rows on Litolff (Oboes 33, Trumpets 44,
Flutes 56, Bassoon 279) are these four bars — the half fills the bar and the printed rest becomes extra — plus 5 rows.

**C — a speck read as a dot (6; Litolff 5, 12, 19, 15, 17; Brahms 38).** On the Litolff truth pages 7 dots were joined to a note: 5 false, 1 real, 1 not
judged (Cello p9, its note is not written). The 5 false have detector scores 0.26–0.41 and are 0.10–0.19 of a head across; the real one scores 0.80
and is 0.44 of a head. On Brahms 265 joined dots are right and 1 is wrong; 19 of the right ones also score under 0.45, so the SCORE does not separate, the SIZE does: every real dot on both
publishers is 0.25 of a head or more. Holdout 38's scrap is 0.29 — size alone does not catch it. The same fault outside the 35: Litolff p8 Trumpet
bar 250, an eighth rest written dotted from a speck (score 0.36, 0.18 of a head), filed by the ledger under rests with 12 hanging rows.
Hanging in the six bars: 20 rows.

**S — read right, then overwritten from the stem-mate (5; Litolff 6, 10, 11, 21, 23).** `share_stem_value` wrote over a DECIDED value 6 times on
the truth pages (these 5 and Trumpets bar 44's second head): 6 wrong, 0 right; the value it destroyed was his value 6 of 6. Where it only filled an
OPEN mate: 5 right, 1 wrong. Where both heads already agreed: 5, no effect. The sources of the six: a hair-margin hollow (B) three times, a false
dot (C) twice, an open beam (E) once. Hanging: 9 rows.

**D — a flag (or a false hook) where another mark's ink meets the stem end and the detector drew no good flag box (10; Litolff 14, 25, 26, 28;
Brahms 29, 30, 33, 34, 39, 40).** Flagged notes with a detector flag box: 131 Litolff and 336 Brahms right. With no flag box, read by the ink
fall-backs: 14 Litolff and 15 Brahms right, against these 10. What meets the stem end, by my look: a slur or tie (30, 34, 39, 40), the top of the bar
crop (29), a sharp (14), a second detector box (33); nothing that I can see (25/26, 28). Hanging: 27 rows (18 Brahms).

**E — a beam is in the bar but the note's stem was not found, so the beam count stays open (4; Litolff 13, 20, 27; Brahms 32).** `beams_ambiguous`
on truth pages: 19 heads; 6 end right after later stages, 1 wrong, 12 not written. Reader's words: no vertical stroke touches the head (13, 32),
several stems (27), beams read on both ends of one stroke (20). This is Probe CS's population. Hanging: 5 rows.

**F — a dot the detector never boxed (1; Brahms 36).** I tried to join it to C and to D (the tie starts at the dot, as arcs do in D); it joins D by
situation — another mark's ink at the mark — but not by reader, so it stands alone. Hanging: 0.

Sum: A 5 + B 4 + C 6 + S 5 + D 10 + E 4 + F 1 = 35. Litolff 26 = A 5, B 4, C 5, S 5, D 4, E 3. Brahms 9 = C 1, D 6, E 1, F 1.
Rows in the same bars that are not first losses: Brahms 24 [ledger, checked]; Litolff 51 by my key (page and bar), against the ledger's 35 — mine
also counts rows in those bars that hang on a tie or a slash.

**Likenesses across both publishers.** (1) A, B, C and S are one likeness — a weaker reading overrules a stronger one unweighed — and it is the
ledger's own "LIKENESS A: one reading silences another before both are weighed" (12-23) seen in four more places. It is almost all Litolff (19 of 26;
Brahms 1) because the full-size Litolff plate is worn: streaks in heads, specks, broken ties and broken natural signs. (2) D, E and F are the other
likeness — another mark's ink at the stem end or the dot, no detector box, the ink fall-back asked — on both publishers (Litolff 7, Brahms 8).

**Length losses the ledger files under other causes** [counted by me]: Bassoon 278 F4 and Brahms p1 Violin Ab4 ("extra note"); the four Litolff
"extra rest" rows (they are B); Trumpet 250's dotted rest (it is C); Brahms Horn bars 8, 21 and p4 bar 75 (rest lengths; not followed here).
Three Brahms p4 violin chord notes written quarter (blue) against his dotted quarter have no ledger row; I did not look at them on the page.

---

## PART 4 — What would read them

Dry runs: (i) on the records — the rule applied by script to every lost and every right case of the situation, counts above; (ii) on the real
path — the four saved gathers re-adjudicated through all five stages with rules A, B and C patched in at call time
(`dry/czdry.py`, `dry/run.sh`; results in the last section of this file).

### 1. S, B and C together at their sources (15 holdouts + 4 extra rests + Trumpet 250)

**Cause upstream.** Three readers each give a firm answer from evidence that cannot bear it, and the stem rule then spreads it.

**B. Rule, in a musician's words:** a half note's head is open — an oval of paper inside a ring. A white streak or speck in a black head is wear.
Where the white in a head is only a hair over what makes a head open, the head is NOT read as a half from that alone: it is a quarter-or-half, and
the bar may confirm the quarter (blue) — as in all four bars here, where a read quarter rest completes the bar. **Never**: a head is made a half on
a hair's margin; a head whose white is plainly a hole is never made black by this.
Page fact that owns it: DECISIONS 2026-10-28 (a black head the fill reader READ is never overturned) and CLAUDE §4.7 (a cut-off tuned on our plates
may only NARROW). Stage: ADJUDICATE narrows (FOLLOWS nothing — it is cannot-tell); INFER's bar rule chooses → **blue**.
Replaces: the bare `rows_share ≥ 0.18` test in `rhythm._head_reads_hollow_first` and its `half_on_a_stem` settle.
Record dry run: reads 3 (3, 9, 22), changes 0 right, invents 0. Real path: 3 and 9 read, and 10 with 9; **22 and 23 are NOT read** — with the
first fill reader silenced, the second (`_head_ink`, hollow by 0.053 on two fused heads) still makes 22 a half. So the margin has to hold on BOTH
fill readers (holdout 4 is the same: second reader, margin 0.012), or the black stem-mate has to be weighed (rule S).

**C. Rule:** an augmentation dot is a round blot about a third of a notehead across, in the space beside its note. A speck a fifth of a head or
less is not a dot, whatever the detector says. **Never**: a mark of a dot's size is refused for being small. The size is read from the dot's own
ink (GATHER already counts it in `dot_stroke_ink`; nobody reads it).
Page fact: page-facts §dots (lines 120–128) and Sean 12-17 "a single dot should not be able to be read that far away from the note head" — his
facts speak of place, not size; the size is OURS until he has seen sheet 3 (no question is needed: his truth already says none of the six is a dot).
Stage: ADJUDICATE, in `_attached_dots` beside 2.598's test → the dot is simply not joined (FOLLOWS: plain).
Record dry run (box size as a stand-in for the ink): refuses 5 of 5 false Litolff dots; changes 0 of 266 real dots; invents 0. Trumpet
250's speck is the same size, but a rest's dot goes through the joiner with this test off — a lane must cover rests too.
Real path: reads 5, 6, 11 and takes the false dot off the slash "head" of 15/17; **12 and 19 go from a wrong dotted eighth to OPEN, not to an eighth** —
a second reader (`dot_seen_beside_a_plain_note`) sees the unjoined speck beside the note and narrows it. The refusal must reach that reader too.
Holding 5's dot out is close: it is 0.21 of its head against a cut of 0.22 — the lane must measure the ink, not the box. Does not read 38.

**S. Rule (his, 2026-10-17):** two heads on one stem that read differently cannot be decided from the stem; three or more, the odd one out is the
misreading. So the stem's value is never "the hollow one wins" or "the dotted one wins". Written per his 2026-11-09 ruling: blue, at its pitch,
with the most likely value. **Never**: a DECIDED head is overwritten by a single stem-mate.
Stage: ADJUDICATE `stem_value.adjudicate_stem_value` (the base and dot choice at lines 1437 and 1503–1511), so that `share_stem_value` has no
decided-against-decided case left to execute. Record dry run: 6 overwrites stopped, 6 values right again, 0 right changed.
**What I would NOT do:** Probe BV's Job 1 (stop `share_stem_value` only): it leaves decided heads in conflict and EXPORT drops them — 14 right
pitches lost. Fix B and C first; then 5 of the 6 conflicts never arise, and S is the guard for the next one.

### 2. A — the note at the end of a beam (5, and 2 blue notes become plain)

**Cause upstream.** `beam_ink._not_a_beam` (2.423: "a beam has stems joined front and behind") turns "a band here, joined to one stem" into
"read: none", and `join_count` lets a "read: none" replace a counted beam. At the first or last note of a beam the band under that stem end is the
part most often cut off from the rest.
**Rule:** a beam joins its stems. Where a note's stem meets a stroke that is read as a beam at the group's other stems, that note is on the beam —
most of all the first and last note. A reader that finds nothing at a stem end does not take away a beam the stem's own ink was counted meeting.
**Never**: a stroke read as a beam at no other stem is kept on this ground (the Oboe p8 and Brahms Bassoon strokes).
Page fact: Sean 2026-10-09 (2.74), 2026-12-10 (2.419), 2026-12-16 (2.568, "if we've read every other eighth note in that bar…"). Stage: ADJUDICATE,
FOLLOWS → plain. Replaces: the `else` branch of `beam_ink.join_count`.
Record dry run: reads 5 of 5 lost, changes 0 right, invents 0; the 6 rightly dropped stay dropped. Real path: the same 5 read, nothing else moves.

### 3. D — flags met by another mark (10): no rule proven

I dry-ran "an arc that starts at the stem end is not a hook" from the page's arc rows: it separates nothing — an arc end stands at the stem side on
5 right hook counts and 52 right boxed flags, and at only 2 of the 10 lost; for 39 and 40 the slur at the stem end is not in the arc rows at all.
**Not a lane.** What is honest today: 30 and 40 are written plain and wrong; a hook count where no flag box agrees is right 21 of 23 — below the
bar for plain — so it should be **blue** (one line in `adjudicate_duration`'s `hooks_counted` return; changes no value). 29 cannot be read from the
bar's crop at all: the flag is on the page above it; until the tip reader looks at the page (2.583's unread cut-stem marker), the honest writing is
a blue quarter-or-eighth, not a plain quarter. 33 is two boxes on one flag: they are one reading, not two that disagree (§4.7, same ink counts once).

### 4. E — beam in the bar, stem not found (4) and F (1)

E is Probe CS's closed door and I add no rule. It needs Sean's answer to question 2 below. F (36) is a box the detector never drew.

### What I would not do, in one place
Another round on the flag-tip reader by itself (ten rounds so far); a rule keyed on the detector's SCORE for dots (fails on Brahms); stopping
`share_stem_value` without fixing its sources; any bar rule that shortens a note before Sean answers question 2.

### Questions only Sean can answer (each checked against his past words)

1. **A black notehead with a white streak** (sheet 2, tiles 1–4). "These heads are black in the print, with a white streak from wear. Is a half
   note's opening always a clean oval hole — so a streak or a speck in a head never makes it a half?" (a) yes, always an oval; (b) no — sometimes a
   worn half looks like this (then please mark which tile). Asked of him twice in question files (12-23), no answer on record.
2. **The first or last note under a beam, when we cannot join its stem** (sheet 1, tiles 6–9). "We see the beam over the group and read every
   other note in the bar; this one note is open between a quarter and an eighth, and only the eighth fills the bar. May the bar choose the eighth,
   written blue?" (a) yes, when a beam is seen over the group and the rest of the bar is read; (b) no — only ever the longer (your 10-17 rule);
   (c) leave it red. His 10-17 words allow only the LONGER; 12-09 allowed either for a head with no stem; this case was never put to him. Probe CS's
   wider form of it invented 1 note on Novello.

---

## The ledger-line group (handed to ROADMAP 2.662; counted here, no reader designed)

Length holdouts whose head stands on or beyond a ledger line (`notehead_staff_position`, first ledger line outward): **9 lost | 1,156 right**
(Litolff 7 | 862 — holdouts 5, 7, 8, 9, 10, 21, 23; Brahms 2 | 294 — holdouts 29, 30) [counted by me].
What the ledger line did to the LENGTH reading: in two of the nine (Flutes bar 56, holdouts 9 and 10) a BLACK head on a ledger line above the staff
was read at the very edge of hollow (white share 0.0006 over the cut, and 0.0067 under it with the second reader saying hollow) — the reverse of
"a ledger line fills a hollow head's hole"; I did not measure whether the white rows are the gap beside the unerased ledger line. In the other
seven the fill was read right (black as black in 7, 8, 21, 23, 29, 30; a half as hollow in 5) and the length was lost elsewhere (beam end, stem-mate,
flag, speck). A hollow head read black because the line fills its hole: 0 among the 35. Black-box heads on a ledger line read hollow by the fill
reader, both ways: Litolff 1 lost (9), 1 right, 5 not judged; Brahms 2 not judged; read black: 629 Litolff and 286 Brahms right.
Holdouts 9 and 10 stay counted in B and S above; the ledger line's part in them is 2.662's.

## Files

- Sheets (blind; a number and a thin box only): `sheet1.png` (the end of a beam; beam with no stem found), `sheet2.png` (white streak), `sheet3.png` (speck as a dot),
  `sheet4.png` (flag met by another mark) — neutral file names, nothing of ours on a tile; key kept apart in `sheets_key.json`. All in
  `/private/tmp/claude-501/s/939606582134/scratchpad/length-study/`.
- Data: `trace35.json` (the 35 traced), `heads.json` (9,174 heads labelled), `beamrows.json`, `dotrows.json`, `arcs.json`; scripts `trace35.py`,
  `labels.py`, `beamrows.py`, `dots2.py`, `arcs_at_tip.py`, `sheets.py`, `switches.sh`; dry run `dry/czdry.py`, `dry/run.sh`, `dry/compare.py`.

## NOT VERIFIED

- The carried Litolff truth (not approved by Sean) under every Litolff count.
- Probes BW and BX were not re-read; the history table's rows marked [history sweep] are a sub-agent's reading of ROADMAP, FINDINGS and git, of
  which I re-checked the switch defaults and the code sites I quote.
- Why the ink reader finds "no ink at the tip" on 25/26 and "one or two hooks" on 28.
- INFER and EXPORT function bodies (named from `flow_map`, docstrings read).
- Holdout 4's second-reader margin rule and rule S were dry-run on the records only, not on the real path.
- The three Brahms p4 violin chord notes with no ledger row; the Brahms horn rest rows.

---

## Real-path dry run (appended when the arms finished)

Arms: `dry/lsarm.py` (a copy of Probe CZ's proof arm) on today's main with every `OMR_*` unset, the four saved gathers (Litolff pp 1+3, 2+5+9, 7+8;
Brahms pp 1+4), all five stages, rules A, B and C patched in at call time by `dry/czdry.py`. Baseline: my own unpatched arm on Litolff pp 1+3
reproduces Probe CZ round 3's saved baseline byte for byte (written file, verdicts and rows identical), so that probe's saved baselines stand for the
other three records. Compared: the standing length of every head, base against dry (`dry/out/*.compare.json`). All [counted by me].

| record | heads | changed | what changed |
|---|---|---|---|
| Litolff pp 1, 3 | 2,363 | 7 | holdouts 1, 2, 3, 5, 6, 7, 8 now his value |
| Litolff pp 2, 5, 9 | 2,946 | 8 | holdouts 9, 10, 11, 24 now his value; 2 other heads dotted half → half (Bassoons 52's second head; the slash "head" of Violin 169); 12 and 19 from wrong to open |
| Litolff pp 7, 8 | 1,964 | 0 | — |
| Brahms pp 1, 4 | 3,348 | 0 | — |

**Reads 11 of the 35 (A all 5; B 2 of 4; S 3 of 5), should also clear 15 and 17 (their chord's third "head" is now a half — the written chord was
not opened by me), turns 2 wrong plain notes into open ones (12, 19), changes 0 right lengths, invents 0, on 10,621 heads of both publishers.**
Not reached, as said above: 4, 22, 23 (second fill reader), 21 (its mate is an E note), all of D, E, F, and 38.
The rules fired on more heads than changed (B on 14 heads for 2 changes): the rest already ended at the same length by another road.
Not checked: blue against plain in the dry files; the red-bar and hanging-row counts after the change (the bar-truth scorer was not run on the dry files).
