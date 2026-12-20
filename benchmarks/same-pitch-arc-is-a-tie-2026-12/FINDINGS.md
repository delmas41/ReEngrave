# 2.460 — an arc between two notes of the same pitch is a tie (STAGED; `OMR_ARC_EQUAL_STEPS_ONE_POSITION`, built OFF)

Manager-written from the lane's two reports (hook refused the lane's write). Branch `lane-2.460` 8355629f5; read on main 62c23e29c. Crops
`out/print/2460/` (01-16, sheet1-4). Test `test_arc_equal_steps_2_460.py` + `tests/data/arc_equal_steps_2_460.json` (25 real refusals, p2+p3).

## Cause and lesson
The brief's premise was mostly wrong: of ~10 arcs written as slurs on Litolff p3 (17 marks), ~9 sit on chord heads we misread or dropped, so the
ends really are different notes in our file -- the half-seen chord heads lane (2.461). Only Hn 62-64 is an arc-kind fault (two ties meeting
under a middle head; no page-ink run for the short arc under the sf; the box path fused it into one slur over three notes).
The one cause built: ADJUDICATE `ownership._page_binding._relation` called two ends that read to the SAME step but whose boxes sit 0.25-0.435 sp
apart `conflict`; the run was refused and nothing was written or marked red (old tie pairing retired under the page pass). Page-facts called
0.168-0.435 sp an "empty" interval -- OUR measurement (Sept 2026, `omr-arc-grammar-2026-09`), not a Sean ruling; on Litolff 8 of 8 equal-step
refusals on p2+p3 are ties in Sean's truth. **Lesson:** a measured empty interval from two plates is not a boundary; a refusal that writes and
marks nothing is a hidden loss and needs a census against truth. Adjacent steps (`step_between`: 7 ties and 6 slurs in truth) cannot be told by
position and are untouched.

## Built: equal steps at both ends, box and local position both under 0.435 sp -> one note (`page_arc_bind.equal_steps_one_position`).
Never: adjacent steps, ledger steps differing by one, equal steps >= 0.435 sp, unread steps.
## Measures
Sean's bar truth (fixed scorer dc53176df; OFF reproduces 66/17/32 slurs, 38/12/21 ties): p2 ties 45 -> 46 right, wrong 6 -> 5 (Va 36);
p3 ties 38 -> 43, wrong 12 -> 7 (Hn 66, 67; Fl 52 x2; Vc 49); slurs, pitches, values, rests unchanged.
Frozen sample (adjudicate, Litolff 2,4,6,8-11,16; Brahms 0,4,5,8,12,14,19,25): Litolff tied 582 -> 612 (+14 ties... 30 tie elements), slurs
198 -> 202 (+2); red 86, red marks 640, unread 348, blue 821, notes 6690, rests 1918 all unchanged. Brahms: nothing changed. Judged r->w 0
(L 347, B 263).
CHECKED RIGHT by Sean: 6. CHECKED by us on the print (16 unjudged): 14 right, 0 wrong, 2 cannot tell (03 p4 s0 st1 c1-2; 13 p16 s0 st3
c14-15: same-height ledger heads, arc above ending at the stem -- tie or same-pitch slur). Remaining wrong ties: end far beyond head 2,
continues in another curve 2, ledger step off by one 2, system edge 1, no page-ink run 1, other 1.
