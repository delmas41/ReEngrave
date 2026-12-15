# 2.549 -- Two players on one staff, one holds or rests while the other moves (STAGED ADJUDICATE) -- STOPPED AT STEP 0

## Cause and process lesson
CAUSE: the 19 G1 items are not one fault, and almost none of the faults are in this lane's fence. On the night record (Brahms
12-13), `adjudicate_voices` already DECIDES two voices (`two_voices_same_beat`) in 4 of the 5 bars: Flute 11, Bassoon 12,
Bassoon 13 and Horn 8. The music is lost after that, in the EXPORT placer (lane 2.544's fence) or because a real rest was refused.
- Clarinet 10 alone fails in `adjudicate_voices`: it abstains `no_voice_convention_fits` with stream sums [3.5, 3.0] against 3.0.
  Rule 2 sums each player's line with EVERY rest in BOTH lines (`voicing.split_events_into_voices` puts every rest in both
  streams). 2.27c's step that moves a displaced rest into one voice runs only AFTER the count is decided. So the lower player's
  eighth rest is counted against the upper player's held B flat, and the bar can never come out as two voices. The order is
  backwards: rests are placed after the voices are counted, when they should be placed before.
- Bassoon 13 is the only bar where a real rest is refused. The upper player's three high eighth rests are refused twice as
  `rest_stroke_into_a_head` (margins 0.282 and 0.326) and once as `rest_outside_its_staff` (2.98 spaces past the band, limit 2.5).
- The page-wide census shows the refusals are almost never this case. On a seeded 16 of the refused "rests" on two-player wind
  staves, none is that staff's own rest: 15 are stems, flags or noteheads, and 1 is the whole rest of the staff below.

PROCESS LESSON: a census grouped by reason word measures where the reader REFUSED, not where the print has a REST. 2.545's G1
cause words came from one record (the 2.535 BASE). On the night record 4 of the 5 bars decide their voices correctly, so "the
voices abstain" was a description of one run, not of the page. Before a reason word opens a lane, look at the print behind it:
in this case the seeded 16 reversed the lane's premise in ten minutes.

## Why these bars still fail after 2.439, 2.519 / 2.520, 2.500 and 2.45
- 2.439 (landed) places voices by x, but only once a split exists.
- 2.519 (landed) tags only bars with heads together in a column. Clarinet 10 has none, so the abstained count leaves it one
  stream. Bassoon 12, Horn 8 and Flute 11 are split, but `_place_voices_in_time` refuses (2.545:
  `the_fuller_voice_does_not_come_to_the_bar`) or drops the lower player's rests (EXPORT; not this lane's).
- 2.500 (built OFF, not landed) clears the neighbour's clipped piece from Clarinet 10's unplaced list (a whole-rest fragment from
  the staff above, `rest_clipped_by_crop`). That is the one G1 bar it fixed, and it is OFF.
- 2.45 (EVALUATE `reinstate_rest_between_staves`) reinstates only a group refused `rest_outside_its_staff` that is contested
  with another staff. Bassoon 13's group is split across two reason words (two refused `rest_stroke_into_a_head`, which 2.45
  never reads). Its sum test also needs a decided meter, and in 2.45's own run the meter at that system had abstained.
None of the four put rests into their voices before the voices are counted, and none can tell a high rest touching a head
from a flag touching a head.

## The conventions (Sean, page-facts / DECISIONS)
- Woodwinds and brass: *"Woodwinds and brass can only play one note at a time. So whenever there are multiple notes, it has to
  be a different voice"* (12-14, shown Brahms p1 bar 9).
- *"One of the voices may not have stems if it has rests"* (11-14).
- In a bar of more than one voice a single note or rest is unison (11-19).
- Two silent voices share one whole rest (11-17).
- A rest between two staves belongs to the staff whose voice would otherwise be missing: *"If the 8th note rests didn't belong
  to the lower staff then it would be missing a voice"* (09-30).
- Displaced rests in multi-voice staves DO occur in this corpus and are to be wired (DECISIONS 09-29).

So 2.545's question to Sean ("are those always his rests?") is already answered. No question for Sean arose, so no sheet was
made.

## Step 0 table (saved records, no code)
Scope: staves named woodwind or brass by `part_name` (`staff_unison_family`), minus the single players (Piccolo, Contrabassoon,
Tuba; Mozart's one Flute). Only 6 Mozart staves carry a name, so Mozart is effectively not covered. The Tchaikovsky record holds
a slice only. "Marks of two" (ours, not checked on the print): decided stems up and down; or a rest standing within 0.3 space of
a note's x; or a rest 1.5 steps off the middle line in a bar with notes. A bar counts when it holds marks of two and its voices
abstain or are decided one voice. A one-voice bar whose single stream adds up is left out (Litolff 79, Brahms 269).
First cause, by bar:

| cause | Litolff | Brahms | Tch | total |
|---|---|---|---|---|
| a rest refused `rest_outside_its_staff` (by presence in the bar) | 4 | 67 | 0 | 71 |
| a rest refused `rest_stroke_into_a_head` | 28 | 28 | 0 | 56 |
| a rest refused `rest_has_a_stem` | 27 | 10 | 0 | 37 |
| voices abstain: rests counted in both voices; by height, each voice fills (Clarinet 10 here) | 6 | 5 | 0 | 11 |
| voices abstain: rests counted in both voices, and one voice still short | 5 | 13 | 1 | 19 |
| voices abstain: a value not decided | 20 | 62 | 0 | 82 |
| voices abstain: sums do not close / no meter | 4 | 33 | 2 | 39 |
| one voice decided, a value not decided | 69 | 172 | 1 | 242 |
| one voice decided, sums open | 12 | 29 | 2 | 43 |
| one voice, the other player has only rests (they do not fill) | 4 | 2 | 0 | 6 |

Bars that also hold a neighbour's clipped piece (2.500's ground): Litolff 10, Brahms 63. On two-player staves the refused rests
by reason are: Brahms, 936 of 4728 rest boxes refused (duplicate box 387, clipped by crop 236, outside 127, barline 103,
stroke into head 34, stem 11); Litolff, 285 of 1775 refused.

Measure (b): of Brahms's 127 `rest_outside_its_staff` boxes, 42 are the same ink read as a rest on the neighbouring staff (right
there). Of the rest, only 3 stand ABOVE the staff's own heads within 1.5 spaces: the G1 shape is rare. The same measure on rests
that are READ: 3724 read on Brahms two-player staves, 35 above the top line. For the stroke rule, Sean-judged rests (Bassoon 13)
sit at margins 0.282 and 0.326. The seed's #10, a FLAG (Brahms p1 Horn bar 9, not a rest), sits at 0.271. For the window rule,
the judged rest is 2.98 spaces past the band. The seed's stems #9 and #15 sit at 2.68. Neither axis has a boundary with marks on
both sides. A number on either would admit stems and flags before it admitted the real rests.

Measure (c), seeded 16 (seed 2549, from the 207 refused outside / stroke / stem boxes on two-player staves with no twin read as
a rest; crops for myself only, `seed16.json`):
- noteheads: #1, 2, 5, 8 (the staff below), 11 (the staff below), 13 (on a ledger line)
- stems: #3, 6, 7, 9, 12, 14, 15
- a beam or ledger fragment: #4
- a flag: #10
- the staff below's own whole rest: #16

Real rest of this staff: 0 of 16. The refusals are right.

STOP: no cause in the fence reaches 40 bars as a real rest or a real voice failure. The refusal groups (71 / 56 / 37) are
refusals the print agrees with (0 of 16 real). The fence's real cause, "rests counted in both voices", is 11 to 30 bars. The
large groups are a value not decided (Q.DURATION, 324 bars, not traced) and the placer (EXPORT).

## Built
Nothing: no flag, no code, no test. The smallest real fix in the fence was not built, because it is under the brief's 40-bar
bar. It would be: in `adjudicate_voices` rule 2, a rest standing 1.5 steps off the middle line is counted only in the voice on
its side BEFORE the two lines are summed (never a rest invented, never a centred rest moved, never on a one-player staff). It
fits 11 bars outright, Clarinet 10 among them. Clarinet 10 then still needs the placer and 2.500's neighbour-piece rule to be
written right.

## Controls
- The extractor keeps every row of the chosen quantities. Its counts match the record's own per-quantity totals (Tchaikovsky
  `voices` 1321 = `cell_box` 1321).
- The census's last verdict honours `supersedes` (EVALUATE reinstatements).
- Clarinet 10's counterfactual reproduces the record's own detail: streams [3.5, 3.0], target 3.0; lower rest 0.5 at step 0.02.
- The census can fail: the first pass let a correctly refused neighbour box (a duplicate whole rest at step 15.6) name Clarinet
  10's cause. It was caught against the bar's own voice detail, and corrected (refusal reasons that cannot be this staff's rest no
  longer pre-empt).

## The measure / landing test
Not reached:
- G1 items right: not measured. 3 of the 5 bars are EXPORT's.
- right -> wrong: n/a (nothing changed).
- red bars: unchanged.
- no rest invented: n/a.

## Branch
`lane-2.549` (FINDINGS, scripts, seed list only). Sha in the commit below.

## Not run
- No gather, no page read, no re-adjudicate, no export, no tests, no `staged.check` (no code changed).
- No sheet for Sean (no real question; 2.545's question is answered by DECISIONS 09-29 and page-facts).
- Mozart not covered (staff names missing).
- "Marks of two" was not checked on the print.
- The 324 "value not decided" bars were not traced.
- The ROADMAP row was not edited (the manager owns it).
