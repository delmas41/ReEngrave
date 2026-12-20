# 2.564 -- read and then dropped: where candidate notes and rests leave the pipeline (Litolff, whole movement)

2026-12-16, Opus. STAGED; a funnel, nothing built. Record: `beethoven5-litolff-mvt1-whole-20261216-night.record.json`
(main 04641790c, pages 1-16). Filed here by the manager from the lane's returned report (a hook refuses a lane's
own write of this file); the numbers are the lane's and the real / not-real calls are the lane's own look at the
600 dpi print, not Sean's. Scripts, `run_funnel.sh`, `litolff-20261216-night.funnel.json`, `.truth_match.json`,
`print_look.json`, 156 print crops and `seed.json` (`out/print/2564/`) are on `origin/lane-2.564` (d5dcba70b).

## Cause and process lesson

Almost everything the pipeline drops is a SECOND COPY of a mark it already wrote, or ink that is not a note or
rest. Of 4,425 dropped candidates 2,458 sit under a written box of the same family. The refusal rules for barline,
clef, a rest with a stem, unboxed shapes and key-signature ink drop nothing real in their samples (0 of 12 each).
The real losses are small and come from three places, each a box that never got its own written twin: the
neighbour-staff copy (a head shared between two staves is kept for one, and the staff it belongs to never boxed
it); clipped slivers of heads whose whole head was never boxed; the duplicate box over chord heads. Together about
35-40 real heads in the movement. About 170 more are real marks read and then HELD BACK FOR VALUE
(`duration_narrowed` 89, `bar_rest_not_placed` 50, `chord_value_undecided` 34): value questions, not reading
questions. On Sean's answered bars (pp 2-3) more than half of the missing notes and rests have no dropped box
anywhere in their bar: they were never drawn.

LESSON. A first narrow look (8 spaces either side, no written boxes shown) called 9 of 12 page-claim drops real
heads lost; on a wider crop with the written boxes drawn all 12 were tremolo slashes, dynamic letters or accidental
ink. His bar truth agrees with the wide look (20 of 24 page-claim drops on pp 2-3 sit in bars missing nothing). A
drop judged without seeing what was written beside it is not a judgement.

## The funnel (all staves)

| step | survives | leaves |
|---|---|---|
| 1 drawn | 15,867 (12,286 head boxes, 2,980 rest boxes, 415 unboxed rest ink, 186 empty-bar rests) | |
| 2 kept by the page-wide claims | 14,661 | 1,206 |
| 3 owned by a staff | 13,267 | 1,394 (`owned_by_another_staff` 1,351) |
| 4 decided a note or rest | 11,968 | 1,299 (clipped 341, duplicate box 222, stacked head 170, shape cannot tell 132, ...) |
| 5 given pitch and value | 11,844 | 124 (`duration_narrowed` 89, `chord_value_undecided` 34) |
| 6 placed in a voice and a written bar | 11,442 | 402 (`mark_group_duplicate` 352, `bar_rest_not_placed` 50) |
| 7 written | 11,442: plain 9,407, blue 1,424, inside a red bar 611 | |

Nothing was held out of a bar and nothing written was lost on the way into the XML. Looked at by GATHER but never
drawn (glyph-box abstentions): 14,083, counted, not judged. By staff kind (drawn -> written): strings 6,268 -> 4,659;
wind 6,387 -> 4,542; brass 2,172 -> 1,670; timpani 1,040 -> 571 (313 at step 3: boxes drawn from the neighbouring
staff's view, the twin is written).

## The rules ranked by REAL drops (the lane's look, wide crops, a seeded 12 each)

| rule | n | no written twin | real on print | est. real lost |
|---|---|---|---|---|
| `owned_by_another_staff` | 1,351 | 29 | 12/12 real heads; 4 of 8 no-twin have nothing written on them | ~15 |
| `clipped_fragment` (a cut piece of a head at the crop edge) | 341 | 50 | 9/12 head pieces; 2 of 8 no-twin lost | ~12 |
| `notehead_is_a_duplicate_box` | 222 | 12 | 10/12 real; 3 of 8 no-twin lost (chord heads) | ~5 |
| `mark_group_duplicate` | 352 | 26 | 11/12 real; 0 of 8 lost, 2 cannot tell | 0-7 |
| `stacked_head_duplicate` | 170 | 4 | 12/12 real; 2 of 4 lost | ~2 |
| `claimed_by:page_claim` (heads) | 226 | 226 | 0/12 | 0 |
| `claimed_by:rest` (heads) | 86 | 85 | 1/12 real, written by another box | 0 |
| unboxed `shape_cannot_tell` | 132 | 132 | 0/12 | 0 |
| `rest_has_a_stem` | 128 | 128 | 0/12 (heads, all written as notes) | 0 |
| `claimed_by:barline` (heads / rests) | 100 / 100 | all | 0/12 each | 0 |
| `claimed_by:clef` | 93 | 93 | 0/12 | 0 |
| rest `claimed_by:page_claim` | 63 | 63 | 0/12 | 0 |

Not looked at on the print: 1,061 other drops (919 with no twin), among them the three value hold-backs above.

## Boxed-then-dropped against never drawn (the owner's question), on his pp 2-3 with the real exported slices

39 notes or rests missing (32 heads, 7 rests). At most 18 (46%) are in a bar that also holds a dropped box of the
same family with nothing written on it -- the ceiling for "boxed then dropped". At least 21 (54%) are in a bar with
no such drop: never drawn, or lost to a cause this funnel does not count. 108 no-twin drops on those pages sit in
bars missing nothing.

## Overlap, barline and bar-sum facts (drop rate with / without)

another box over it 0.46 / 0.097 (n 7,878); within 1 space of a barline 0.42 / 0.26; within 0.3 space of a barline
0.85 / 0.26 (431: the barline claims, right on the print); bar written short 0.37 / 0.28; bar written over
0.33 / 0.28. SHORT BESIDE OVER: of 5,343 bars 97 are short and 87 over; only 2 short bars have a neighbour over by
the same amount (shuffled mean 0.9, p = 0.24): not more than chance. (Note: 97 short and 87 over in the REAL file,
against census 2.560's 90 + 80 + others from its copy of the rules.)

Every fate comes from the real EXPORT, one two-page slice at a time (page 3 exported with {2,3} against {1,2,3}:
fates differ 0 of 649, written notes 3 of 546).

## To run on another record

`nohup sh benchmarks/read-then-dropped-2564-2026-12/run_funnel.sh RECORD.json OUTDIR FIRST_PAGE LAST_PAGE > OUTDIR.log 2>&1 &`
(one streaming pass, 64 s and 1.5 GB for Litolff; then the real export page by page; then the funnel).

## Not run

Brahms (the night record was not finished); no tiles to Sean; bar truth on pp 2-3 only; 1,061 smaller-rule drops
and the 14,083 GATHER abstentions not judged on the print.

# Brahms, 20261216-night (pp 0-26, main 04641790c) -- the same funnel, run unchanged (Sonnet, 2026-12-16)

Filed by the manager from the agent's report. NOBODY LOOKED AT THE PRINT for Brahms: no real / not-real call below.
Outputs on `origin/brahms-funnel-1216` (a16786a56), `benchmarks/read-then-dropped-2564-2026-12/brahms-1216/`.

| step | survives | leaves |
|---|---|---|
| 1 drawn | 33,986 (24,468 head boxes, 8,877 rest boxes, 469 unboxed rest ink, 172 empty-bar rests) | |
| 2 kept by the page-wide claims | 29,414 | 4,572 |
| 3 owned by a staff | 26,084 | 3,330 (`owned_by_another_staff` 3,097) |
| 4 decided a note or rest | 23,597 | 2,487 |
| 5 given pitch and value | 23,463 | 134 |
| 6 placed in a voice and a written bar | 23,347 | 116 (`mark_group_duplicate` 108, `bar_rest_not_placed` 8) |
| 7 written | 23,347: plain 21,010, blue 1,156, inside a red bar 1,181 | |

Rules by drops (n / no written twin): `owned_by_another_staff` 3,097 / 36; `claimed_by:barline` heads 2,468 / 2,468;
rest duplicate box 785 / 73; `clipped_fragment` 496 / 71; rest clipped by crop 406 / 310; `claimed_by:page_claim`
heads 366 / 366; `claimed_by:rest` heads 324 / 322; `too_narrow` 240 / 230; `claimed_by:bracket` 222 / 222;
`claimed_by:barline` rests 212 / 212; unboxed `shape_cannot_tell` 181 / 181; rest outside its staff 179 / 107;
`claimed_by:dot` 152 / 152; rest stroke into a head 120 / 120; `mark_group_duplicate` 108 / 5;
`notehead_is_a_duplicate_box` 89 / 10; `stacked_head_duplicate` 32 / 3; `rest_has_a_stem` 43.
Value hold-backs: `duration_narrowed` 101, `chord_value_undecided` 25, `bar_rest_not_placed` 8, small ones 8.

Drop rate with / without: another box over it 0.44 / 0.172; within 1 space of a barline 0.919 / 0.242; within 0.3
space 0.989 / 0.249 (n 2,994); bar written short 0.393 / 0.313; over 0.356 / 0.313. Bars in the real file: 6,685,
106 short, 154 over; 1 short bar beside a bar over by the same amount (shuffled mean 0.9, p 0.56): chance.

HIS PAGE (Brahms p1, 105 of 105 answered bars found): pitch right 512, wrong 16, unread 25; value wrong 8; rests
right 117, wrong 6, unread 14. Missing 39 (25 heads, 14 rests): AT MOST 27 (69%) boxed then dropped (a dropped box
of the same family in the bar), AT LEAST 12 (31%) never drawn. `duration_narrowed`: 9 of 9 drops on p1 sit in a bar
missing a mark.

WHERE BRAHMS DIFFERS FROM LITOLFF: written plain 90% / blue 5% / in a red bar 5% (Litolff 82 / 12 / 5);
`claimed_by:barline` heads 2,468 against 100 -- the largest no-twin rule here, NOT LOOKED AT; rest drops far
larger (duplicate 785, clipped by the crop 406, outside its staff 179); `mark_group_duplicate` 108 against 352;
`bar_rest_not_placed` 8 against 50; more bars over (154) than short (106).

Census 2.560 on the same record (its own copy of the export rules: a ceiling, not a count): one line short 75, one
line over 145, value undecided 99 bars (121 notes: stroke at the stem tip maybe a beam 35, flag readers disagree
28, a dot beside a note no head took 21, stem joined by box with no stroke 7, rest box taller than one rest 7),
two voices one not filling 110, voices abstain not filling 102, every box refused 18, wind chord two values 13,
nothing boxed 23.

PRINT LOOK AT BRAHMS'S TWO LARGEST NO-TWIN RULES (the agent's look, wide crops with the written boxes drawn; seed
1216; `origin/brahms-funnel-1216` 0f85628ca, 36 crops and KEY.txt): `claimed_by:barline` heads 24 of 24 are BARLINE
INK ONLY -- a sliver about a third of a space wide on the barline stroke, all from the detector at low confidence
(median 0.35), spread over every page (6 to 209 a page); no real notehead lost. Rest `clipped_by_crop` with no
twin: 0 of 12 are lost rests (stem or flag pieces 4, written noteheads carrying a rest class 4, staccato wedges 2,
a whole rest that IS written 1, a blob 1); the funnel's "no twin" test overstates for this rule. Not looked at:
`claimed_by:rest` 322, `too_narrow` 230, bracket 222, barline on rests 212, page claim 366.

THE BARLINE SLIVERS BY SIZE (manager, from the Brahms funnel's `candidates.jsonl`, after Sean 2026-12-16: *"it makes
me wonder how the Yolo reader is boxing them as note heads in the first place that seems like there's room to dial
that in"*): the 2,464 detector boxes of class black notehead refused `claimed_by:barline` are 6.5-13 px wide
(median 8) and 11-38 px tall; the 15,277 WRITTEN black-notehead detector boxes are 34-44 px wide (median 38.4). A
width cut at 0.4 of a head removes 2,455 of 2,464 slivers and 0 of 15,277 written heads (at 0.5: 2,458 and 3). So
they are separable at the detector's door by shape alone; today the barline claim removes the same boxes at
ADJUDICATE, so the written file would not change. WHY THEY ARE DRAWN is not measured. OURS, a guess: a bar's
picture is cut through the middle of its barline (2.565), leaving a few-pixel black strip at the picture's edge
that looks like a notehead clipped by the crop; 2.565 saw false boxes on barlines fall 19 -> 6 when the cut was
moved one space past the barline (and 4 of 181 right marks lost). Not known: why Brahms draws 25 times as many as
Litolff; the confidence of real heads beside the slivers' (median 0.35, floor 0.25).
