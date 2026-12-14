# 2.499 — one ink, one mark. STOPPED AFTER THE CENSUS (20 minutes; nothing built, no flag).

Manager-written from the lane report of 2026-12-14 (Opus). Branch `lane-2.499` c2d36c76b: census scripts, rows under `census/`,
crop sheets. All crop looks are the lane's, not Sean's.

## Cause, and the lesson
THE CLAIM SYSTEM WORKS. In none of 2.498's four cases did a later reader take ink an earlier mark had claimed: wherever a rest,
tremolo or dynamic claim held a head's ink, the head reader obeyed and refused the head. The fault each time is in the EARLIER
reader's own check for "is this ink really a note", which exists and was passed:
- a REST box over a note's stem and flag (Bsn 11, 13): `family_precision._rest_stroke_into_head_refusal` (2.150b) let it through
  by -0.26 (the flag beside the stem widens the rows; the thin stretch measures 0.74 sp against a cut of 1.0). The page-wide
  pass (`page_claim_names.rest_standing`, 2.288) had already marked both weak (`touches_a_head`, `hangs_from_a_stem_with_a_
  head`); ADJUDICATE reads that finding only for accidentals (2.340); 2.361 found `touches_a_head` wrong on 32 of 42 judged marks.
- a TREMOLO slash over a second's two heads (Bsn 12): `gather.stem_slashes`'s `at_a_head` veto looks for a head box only at the
  stem's END; here the stem runs about 3 sp past the heads. 31.6 px thick against about 17 px for real slashes.
- a DYNAMIC `f` box holding a whole eighth note (Horn2 8): 2.401's rule (a stem running OUT of the letter's box) cannot fire --
  the box holds head, stem and flag.
- the 9 of a line-start 9/8 written as a half note (Horn 8): no meter claim is filed at the line start (the 9/8 is read by
  template on four staves; claims are filed only for the mid-line 6/8); `on_a_read_meter` refuses whole-note boxes only.
**Lesson: "one ink read as two kinds" is what the fault looks like, not where it is lost. A shared fix would mean reading the
heads BEFORE the readers that claim first -- a claim-order change (2.378), not one more guard.**

## Census by ink (S = Sean's three pages, F = the 16 frozen-sample pages; a seeded 10 per pair on the print)
| pair | S | F | on the print (the lane's look) |
|---|---|---|---|
| decided rest joined to a decided head | 5 | 18 | 5 false rests over a note (4 on Brahms p1), 2 both real, 2 the head is false, 1 unclear |
| rest claim took a head | 14 | 112 | 8 claim right, 2 unclear |
| dynamic claim took a head | 11 | 45 | 9 right (top of the f boxed as a head), 1 fault |
| tremolo claim took a head | 2 | 19 | 3 faults, 6 likely real slashes, 1 unclear |
| page claim (slashes) took a head | 20 | 126 | 8 right, 2 unclear |
| word claim took a head | 3 | 34 | 10 right |
| accidental ink took a head | 6 | 22 | 8 right, 2 unclear |
| meter digit decided as a head | 3 | 3 | 1 written fault (Horn 8) |
| dynamic box shares a stroke with a decided head | 47 | 53 | 10 both real (Litolff's merged strokes) |
| arc claim holds a head's stroke | 23 | 46 | 10 both real |
Rests the page pass marked weak and ADJUDICATE still decided: `hangs_from_a_stem_with_a_head` 4 on S (one a real block rest),
9 on F; `touches_a_head` 7 and 44.

## Size rule: STOP
Largest pair on Sean's pages: false rests over a note, 4 rests costing about 7 notes. It is the trap 2.361 stopped on (a
Breitkopf quarter rest looks like a stem with a blob at its foot; Sean: a real rest can touch a note).

## Where it goes
- A false rest over a stem and flag, by SHAPE (a quarter rest is a zigzag; a stem is one straight thin line), both sides measured
  on Sean's judged quarter rests (2.361's 42; the 25 in `benchmarks/rests-claim-first-2026-11/real_cases.json`): 4 on his pages.
- Owed to the meter lane (2.477): a meter claim at every line start where the template reads one.
Not checked: accidental boxes and articulations are outside the census; bar truth not rescored; none of the crops by Sean.
Crops: the lane's worktree `out/print/2499-one-ink-one-mark/` (blue = the first mark, red = the notehead box).
