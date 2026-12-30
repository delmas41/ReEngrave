# Probe EF (ROADMAP 2.746): notes that share a stem -- why is one lost or wrong?

STAGED path. Read-only; nothing built in `tools/omr`. 2026-12-30.

**Verdict: not a lane.** No single cause belongs to sharing a stem.

## What was tried before, and where it stopped

- Probe DF, 15 rounds (2.673): chord losses split into six first causes. Built from it: 2.685, the stem walk for two
  notes a third apart beyond the staff (ON). Octaves, wide intervals and single far heads came out unsafe. A rule
  that ADDS a missing head invented more than it put right.
- 2.614: the half-note reader along the stem (ON). "No box left" is a refusal, not an added head.
- Probe DN (2.693): the Litolff chord gap is mostly the sign before a chord note; touching heads do not carry it.
- 2.662 / 2.667 ledger-line rules; the one-head-or-several reader (probe AY rounds, not a lane beyond the staff).
- Dead for this: the box's centre or size as the place; overlap as ownership.

## Coverage

Litolff (full size) pages 1, 2, 3, 5, 9; Brahms pages 1, 4, 5, 14, 19. NOT covered: Litolff 6, 7, 8 and Brahms 8,
18, 25 (their switches-off reads were not finished or not planned). Litolff 9 and Brahms 19 use the older 2.743
arms. Count = `loss_ledger` first losses (totals agree with `bar_truth` on every kind and page); the four replays
made or reused for pages with a full read were byte-identical to it.

## Round 1: is a note on a shared stem lost more often?

First losses of his notes per 1,000 of his notes (beats with two or more notes against beats with one):

- Brahms: sign 7.4 against 5.6; step 4.2 against 2.5; missing 4.8 against 5.6; value 0.5 against 6.9. No excess.
- Litolff: sign 7.7 against 0.6; step 10.0 against 3.2; missing 10.0 against 3.8; value 4.6 against 0. About double
  or more. Made of the separate things below.

## The first causes: 74 first losses on beats with two or more notes

(first losses, +what hangs on them; L = Litolff, B = Brahms)

- **Step read wrong: 15 (+27).** L 10, B 5. Eleven are beyond the staff. This is the far-head ledger reading, which
  single notes share. Largest once the hanging notes are counted (42).
- **The sign before the note read wrong or not read: 24 (+10).** L 10, B 14. Largest by first losses. Not a stem
  cause; it is the crowding before a chord (Probe DN). Owned by GATHER's sign box and height.
- **Head boxed, then refused by a rule: 10 (+16).** Ten cases, ten different refusals (cut piece, given to another
  staff twice, nearer staff, stem-end ink twice, tremolo crossing, too narrow, an EXPORT value disagreement, a dot).
- **No head box of its own: 6 (+10).** Boxed as a fermata or a dynamic, one box over two heads, or none.
- **Value spread along the stem: 7 (+5).** L 6, B 1.
- **Time slid: 2.**
- **Already fixed by a switch that is built and OFF: 10 (+15).** `OMR_BOX_KEEPS_ONLY_ITS_OWN_INK` (2.737) 6;
  `OMR_LEDGER_LINE_THROUGH_THE_HEADS_MIDDLE` (2.727) 2; curve lanes 2.726/2.728/2.734 1;
  `OMR_WORDS_READ_OFF_THE_UNTOUCHED_PAGE` (2.722) 1. Checked only on the six pages of the 2.743 arms.

## Rounds 2 to 4: rules that would use the shared stem, dry run on lost and right

- **Keep every refused head box that stands on a stem carrying a written note.** About 2 of the 10 refused cases
  match; about 110 Litolff boxes (and 17 Brahms) that stand alone at their height would be written too. Fails.
- **Take the place from the stem walk (the 2.685 reader) wherever it differs.** Multi-head stems: 1 lost right,
  22 right notes broken. Only where the heads come out a third apart and match the box within 0.4 space: 0 fixed,
  3 broken. The stacked-head fit: about 5 fixed, about 350 broken. Both agreeing: 1 fixed, 4 broken. Fails.
- **Head-sized ink on a read stem that `claim_readout` gives to nobody is a head.** 30 pieces on 3,958 read stems;
  from the sheet most are flags, words, slurs and clefs; 1 is at a lost head (Flute bar 109). Fails.

## Cause and process lesson

Cause: the stem is not where these notes go wrong. Each is lost by the same reader that loses notes elsewhere (the
ledger count, the sign, a box rule); on Litolff pressed ink makes chords meet those readers' limits more often.
Process lesson (ours): a group named by the kind of mark ("heads on one stem", 2.743's 45) is not a cause; compare
its loss rate with single notes before opening it.

## Not verified

The groups come from the ledger's stage and reason, checked on contact sheets, not each on a single tile. The
expected place of a lost head is estimated from its mate's box and the interval (four could not be placed). No
rule was run through the pipeline. `OMR_SAME_SIDE_STEP_NEVER_BOTH` was not measured. `scripts/` are scratch and
carry absolute scratch paths.

## Crops

`out/print/one-stem-1230/` (six; a red box on the lost note).
