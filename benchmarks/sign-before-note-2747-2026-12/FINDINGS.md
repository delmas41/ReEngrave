# Probe EG (ROADMAP 2.747): the sign before a note -- why is it read wrong, not read, or given to the wrong note?

STAGED path. Read-only; nothing built in `tools/omr`. 2026-12-30. Branch `probe-EG` off main `0438d309a`.
All counts are this probe's own, not checked by the manager. "What the sign is" is my look at the print plus his
pitch in the bar truth; no sign tile was shown to Sean.

**Verdict: not a lane.** The biggest single cause is found on both publishers, but no rule tried reads it without
changing right notes.

**Cause:** where two signs stand one above the other before a chord, one box (or one reading) stands for both, so
the second sign is missed, named wrong, or left tied to no note. **Process lesson (ours):** the loss ledger files
this under four different reasons ("never boxed", "read as another sign", "owner left open", "no staff position"),
and three earlier probes (BF, BU, DG) each found it and it is still lost, because each tried to read or place the
signs from what the boxes left, not from a way of cutting the column that had passed on the right cases.

## What was tried before (read first)

- 2.559, 2.577, 2.599 (accidental lanes and traces; the filled natural landed; "a sign touching its note" dead).
- 2.621/BF (12-22): flagged "one box over two stacked signs" (14 tall boxes).
- BU (12-23), two rounds: the same group (20 Litolff, 2 Brahms then). Cutting the column by ink read 6 of 22 lost and
  put a wrong sign on 14 right notes. Box stand-in: 6 read, 2 broken. Not a lane.
- CE (12-24) -> 2.638 (landed ON): a sign whose own ink reads a kind and place is tied. Litolff's fused columns
  stayed out of reach.
- 2.653 (ON): signs before notes read from the page's own shapes. DN round 2: shapes at chord heights 7 of 27, silent
  on 62 of 167 printed. Not a lane.
- DG, five rounds (12-26): "two inks in one box" (Clarinet 101, 155, 296, 302; Bassoon 170, 221 -- all but 101
  still lost today). Height from the open middle failed on Litolff. Dead: the whole shape alone.
- 2.669, 2.690 (ON): other-staff witness; a flat with too tall a bowl / a sharp with too short uprights is blue.
  2.669 rule 3, `OMR_SIGN_HEIGHT_FROM_INK`, built OFF.
- 2.720: sign and note sharing ink, 1 of 38 -- saved for later by Sean.

## Coverage

First losses from `loss_ledger`, switches-off reads of 12-30 (lane 2.726's): full-size Litolff pp 1, 2, 3, 5, 7, 8, 9;
Brahms pp 1, 4, 5, 14. Brahms p19 from the older 2.743 arm. NOT covered: Brahms 8 and 25 (no read on today's code).
The all-switches-ON read did not exist yet (`allon/summary.txt` still "waiting for SHARED_UNSET.txt" at 15:30).
Of the switches built OFF, only `OMR_BOX_KEEPS_ONLY_ITS_OWN_INK` (2.737) is known to fix a sign-related loss here
(Brahms Viola 370's natural, set aside).

## Round 1: every sign-related first loss, by first cause

First losses (+ marks hanging on them).

| first cause | Brahms | Litolff |
|---|---|---|
| A. two signs standing one above the other before a chord | 10 (+0) | 8 (+10) |
| B. one sign run into other ink (barline, "ff", "piu f") | 2 (+3) | 2 (+0) |
| C. one clean sign not read, or read as another sign | 2 (+1) | 2 (+1) |
| D. a sign invented (from "a 2", a speck, a stem, an eighth rest) | 2 (+1) | 3 (+3) |
| total | 16 (+5) | 15 (+14) |

- A, by where it first goes wrong (both publishers, 18): second sign never boxed 3; named as the wrong sign (mostly a
  natural written as sharp or flat) 7; boxed but never tied to its note (no line or space filed, "either of two
  notes", called a key mark, or bound to the other note) 8.
- A, cases: Brahms Bassoon 276, 362; Oboe 274, 365, 366 (two notes); Viola 263, 276; Violin 362, 363. Litolff
  Bassoon 170, 221; Clarinet 149, 155, 296, 302; Violin 168, 170.
- B: Brahms Bassoon 84 ("ff" claims the natural), Contrabassoon 364 ("piu f"); Litolff Clarinet 283, Oboe 283
  (against the barline, written flat).
- C: Brahms Cello 9 (natural read flat), Violin 9 (natural never read); Litolff Viola 54 (flat never boxed),
  Bassoons 81 (flat read double flat).
- D: Brahms Bassoon 352 (the "a 2" read as a double sharp), Bassoon 62 (a speck); Litolff Horns 32 (a "natural" box
  over a stem and head: the note is lost), Violin I 25 (an eighth rest written as a sharp, two rows -- the known gap
  of `OMR_ACCIDENTAL_ON_A_REST`).

Set aside, NOT the sign before a note (the ledger's wording points at a sign):
- tie carry, 6 first losses (Contrabass / Contrabassoon 361, Violin 355, Flute 357; Litolff Violin 232, Oboe 298) and
  one unbound tie (Clarinet 94);
- Brahms Violin 277-278 (3 rows): the first C6 is read a step low as B5, its natural is then carried to the B5s and
  borrowed by the other violin staff. A pitch cause.
- Litolff p7 Violin bars 241, 243, 245, 246: A-flat written A natural with no sign anywhere; the record holds no key
  alteration for those notes (`position_and_clef`, no accidental verdict). A KEY loss (+8 hanging), filed by the
  ledger as "no sign read before the note". Not traced further.
- Viola 288, 295; Bassoon 263: notes never boxed or two heads in one box (note causes).

## Round 2: the one situation counted both ways, and what the ink claims say

Signs standing in a column of two (by box: another sign box within 1.8 spaces sideways and 0.7-4 up or down; this
population count is box-based and mine, not an ink claim) against signs standing alone, on the pages with a saved
record (Brahms 4, 5, 14; Litolff 1, 2, 3, 5, 7, 8, 9):

- in a column: Litolff 68 tied signs not lost against 8 lost; Brahms 157 against 10.
- alone: Litolff 340 against 4; Brahms 306 against 4 (clean and run-into-ink losses, A and D left out).
- about 5 to 9 times as likely to be lost in a column, on both publishers. The two sides are counted differently
  (right = tied boxes, lost = ledger rows), so read the ratio as rough.

`claim_readout` ink (`run_ink`, per-pixel kinds in a window 2.6 spaces left of the note; `claim_windows_read.txt`;
Litolff p7 has no cell map and Brahms p19 no saved record): over most columns the ink is claimed ONCE as
"accidental" (Bassoon 276 0.98, Viola 263 0.98, Clarinet 296 0.93, Bassoon 170 0.89), so nothing downstream knows a
second sign stands there. Exceptions: Clarinet 149's two sharps are claimed as barline 0.49 and stem 0.36, never as
a sign; Viola 54's flat is barline 0.56 and unclaimed 0.44; Violin 9's natural dynamic 0.39, unclaimed 0.58. The
window takes in any barline beside the sign, so "barline" there is partly the real barline.

## Round 3: rules that would not read the sign but stop it being written plain (his 12-24 ruling), dry run

"Where the signs before a chord cannot be read, the chord's other notes are guesses (blue)." On the saved records,
lost / right notes it would newly turn blue:

- any column of two sign boxes before the chord: 4 / 38. Fails.
- only an over-tall box: 3 / 29. Fails.
- only a column holding a sign box tied to no note: 3 / 12. Fails.

## The three 6.8 lines

1. Situation: two or more signs standing one above the other before the notes of one stem. Both ways: not lost 225 /
   lost 18 (above).
2. Rule in a musician's words: "where two sharps, flats or naturals stand one above the other before a chord, each is
   its own sign, for the note level with it." Never one sign read off both; never the key's spelling written plain
   on a note whose sign was seen and not read.
3. Dry run: **none passes.** Cutting by ink was tried (BU: 6 of 22 read, 14 right broken) and shape fitting (DN: 7 of
   27). The blue-only forms above change 12 to 38 right notes. So: **not a lane.**

Not measured: BU named a next step (the same cut on each sign's ink taken before the staff lines are lifted); I did
not find out whether it was ever run, and did not run it.

## Where a seen or boxed sign is dropped with no red mark and no note

Accidental-class boxes on the answered pages with a record (Litolff 745, Brahms 847 boxes; several boxes per printed
sign, so "left open" is not all loss):

- GATHER `gather.file_accidental_position` returns False where the strokes cannot name the sign: no row, no
  abstention, nothing later -- Litolff 15, Brahms 11 boxes. Bassoon 276 and Bassoon 221 are lost here.
- ADJUDICATE `accidental_is_not_an_accidental` refuses: note-stem ink 49 / 7, another reader's claim 18 / 47,
  barline 12 / 6, eighth-rest shape 3 / 6, lone double sharp 1 / 1.
- ADJUDICATE `accidental_owner` leaves it open: one ink absorbed 114 / 172, another staff's 101 / 78, no candidate
  56 / 24, "a key mark" 53 / 23, either of two heads 6 / 3.
- EXPORT: these are counted in the coverage census (`export._accidental_census`) only; nothing is written at the spot.
  Of the 31 sign losses, 11 are written plain and wrong (no blue).
- A sign never boxed and unread by the ink reader leaves nothing at all.

## Crops

`out/print/sign-before-note-1230/` (local, not committed; a thin box on the sign; the staff's clef and key pasted at
the left of a grey bar; clef and kind in the file name).

## Not verified

No rule run through the pipeline. No tile to Sean. The two sides of the both-ways count use different units.
`scripts/` are scratch and carry absolute scratch paths. No question for Sean: whether each sign in a column belongs
to the note level with it follows from what he has already said (a sign goes with its note).
