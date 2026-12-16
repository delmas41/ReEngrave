# 2.567 -- a rest stands free (STAGED ADJUDICATE, `OMR_REST_NEVER_ON_A_FLAG`) (2026-12-16)

Filed by the manager from the lane's report (the hook refuses a lane's write of this file). Code, controls and crops:
`origin/lane-2.567` db452f05d. The manager re-scored the lane's saved OFF and ON Brahms files against Sean's page.

CAUSE. Breitkopf prints a flag as its own stroke, so the detector sometimes boxes the flag hanging from a stem as a
quarter or eighth rest. ADJUDICATE kept that box, it was written as a rest, and every later mark in the bar sat a
beat late (the "rest on a flag" group of 2.566). The note carrying the flag was already read as an eighth; the
damage is only the bogus rest.
PROCESS LESSON. The existing check `_rest_has_a_stem_refusal` covers block rests only, and GATHER's weak claim ("hangs
from a stem with a head") governs the claim, not ADJUDICATE's verdict: a rule added at one stage never reached the
other. A refusal's reads must be declared on the decision itself (`wants`).

THE RULE: a rest stands free -- ink that hangs from the free end of a note's stem is that note's flag, never a rest.
NEVER: a rest is not refused for standing near a stem, for its own upright stroke, for a beam, or for ink joined to
the middle of a stem; there the reader says it cannot tell and files how close it came (`detail["rest_flag"]`).
CONVENTION (page-facts): Sean 2026-10-09 "a flag hook hangs from ONE side of the stem tip"; Sean 2026-12-02 a
flat-shaped mark joined by ink to a notehead is that note's stem and flag; rule (c) a rest never has a stem.
NOT CONFIRMED: the one-space tip cut on another publisher (every touching flag measured sat 0.38-0.65 sp from the tip).

HOW IT READS. `tools/omr/staged/rest_flag.py` (pure) + `family_precision._rest_is_the_flag_of_a_stem`, after the
slashed-stem refusal in `adjudicate_rest_is_not_a_rest`; refusal word `rest_is_the_flag_of_a_stem`, margin axis
`flag_tip_gap`. Refused only when the box's own ink is a blob or curve stroke that TOUCHES (page stroke map ink
contact, never box edges) a vertical stem of 1.5 sp or more carrying a decided notehead's ink, within 1.0 sp of the
stem's free end and nearer it than the head. Whole and half rests are skipped. `Q.PAGE_STROKE` declared.

BOTH SIDES (real pixels: `real_rows.json` from the saved Brahms p1 and Litolff p2, p3 records)
| side | boxes | the rule says |
|---|---|---|
| the 3 written flag-rests on Brahms p1 (Oboe c3, Bassoon c3, c5) | 3 | flag 3 of 3; tip 0.52-0.65 sp |
| all 21 flag-box rests on Brahms p1 (Litolff p2, p3 have none) | 21 | flag 6, abstain 13, free 2 |
| written rests where Sean's bar truth has a rest, three pages | 465 | free 463, abstain 2, flag 0 |
| nearest a real rest's stroke comes to a head-carrying stem's free end without touching | 10 | 0.94 sp nearest, then 1.16, 1.47 |
Touch is what separates the sides: no real rest touches a head-carrying stem at all. Controls that fail: cutting the
contact, dropping the head, shutting the tip cut, or a beam's shape each stops the refusal; a box-overlap test
refuses real rests his bar truth names.

HOW BIG (one streaming pass over the 20261216-night records): Brahms 10 written rest boxes on a flag (p1 3, p3 2,
p4 1, p5 2, p6 1, p17 1; the 7 off p1 looked at in print by the lane: flags); Litolff 0. 62 Brahms and 32 Litolff
written rests abstain, none refused. Mozart gather (266 written rests) 0 refused; Tchaikovsky 0 refused (no verdicts
on that gather, so "written" is unmeasured there).

WRITTEN FILE, OFF -> ON (re-adjudicated saved page records, same process and tree): Brahms p1 three bars change
(Oboe 11, Bassoon 11 and 13); all three red marks go. Litolff pp 1-3: byte-identical.
SEAN'S BARS (`bar_truth compare`; re-scored by the manager): Brahms p1 right->wrong 0, unwritten->wrong 0,
right->gone 0; pitch right 512 -> 521, value 512 -> 524, rests 117 -> 122, ties 90 -> 97, extras wrong 31 -> 19.
Litolff p2, p3: nothing moves. ONE THING NOW UNMARKED: Bassoon bar 13 -- every note right with the rule on (5 of
his notes wrong or unwritten before), but the second bassoon's three eighth rests (beats 0.5, 1, 1.5) are still
unwritten and the bar is no longer red (two players written as one line; before, the bar was red for the bogus
rest). Bassoon 11 and 13 still hold one chord written as a single stacked pitch.
JUDGED: right->wrong 0 on both plates. CHECK: 246 ok OFF and ON. TESTS: new file 45; with seven neighbouring rest,
stem and flag files 195 pass OFF and ON.
NOT RUN by the lane: a gather, the frozen sample, the full fast tier, re-adjudication on Mozart or Tchaikovsky. The
mid-stem boundary of the cut beyond 0.65 sp is unmeasured: no such real mark exists in the data.
