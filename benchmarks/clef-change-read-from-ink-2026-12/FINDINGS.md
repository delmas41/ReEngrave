# 2.453 — a clef changed mid-line is read from its own ink (STAGED GATHER, `OMR_CLEF_CHANGE_FROM_INK`, OFF)

Manager-written from the lane report (hook refused the lane's write). Branch `lane-2.453` 8954aba67. Code `tools/omr/staged/clef_pagewide.py`,
`gather.py` (`_clef_f_from_ink`). Read output (machine-local): lane worktree `out/lane-report/2453/read1/`. Census of the 10: 2.451
(`benchmarks/clef-change-is-a-clef-2026-12/FINDINGS.md`).

## Cause
Breitkopf prints a mid-line clef change small and crowded, and each reader tested one part of the clef alone: an F clef's curve is crossed by
the rest before it and its dots touch the next natural/head/chord, so the separate dot-pair test fails and the body alone (touching ink
counted against it) scores 0.35-0.45; a C clef's bowls fuse to the next chord with "più f" under it, which passed as a G clef's tail; a small
horn G clef reaches only 0.44 sp above the staff, short of the full-size band.
**Lesson:** test a mark as a musician sees it -- the whole printed shape (an F clef is its body AND its two dots), fitted with the page's own
clefs, so ink touching it from outside falls outside its outline; never test parts the print's crowding separates or joins.

## Built (OFF): all 4 causes, all 10 places
1 (5 F clefs, no box): joint fit of the page's own F clefs, body + dots, read plain at 0.674-0.793. Never over a stem (longest upright run
<= 2.9 sp; clefs 1.4-2.64, stems >= 3.0); never without both dots; never on G or C ink; never on a held key or meter. 2 (2 F clefs "near their
cut"): same fit, both plain. 3 (2 C clefs): two bars of one height side by side outrank ink past the staff. 4 (1 horn G clef): own ink >= 0.3 sp
past both top and bottom lines, curling round line 2.
Whole-plate probe (every staff, Brahms 0-26, Litolff 1-16): no non-clef reads plain; highest non-clef fit passing the stem and dot tests
0.583 Brahms, 0.61 Litolff; candidate cut 0.62, read cut 0.65 -- margin 0.04, measured on two plates only (CLAUDE s4: a cut-off is a
measurement). Extra finds (NOT CHECKED): Brahms p9 s0 st9 viola small G clef; p18 s1 st3 x5422 and p25 s1 st3 x4501 unclaimed F clefs.
Controls: `tools/omr/tests/test_clef_change_from_ink_2_453.py` + `data_clef_change_from_ink_2_453.npz` (`make_fixture.py` here): 34 pass,
each case fails OFF / passes ON; negatives dotted notes, chords on stems, 9/8 meter, quarter rests, barline after a clef, Litolff falses.
Existing clef/barline tests 598 pass. `docs/data-flow.md` NOT regenerated.

## Page read (`--from gather --cell-map master --tag 20261210-night`, main 9c89a0c85 with d443688aa merged; Brahms p2,3,4,6,8,11,19,26 + Litolff p4)
Litolff p4: no change (red 23, blue 329, notes 701, not written 416). Brahms OFF -> ON: red 92 -> 90; blue 588 -> 549; notes 4417 -> 4413;
not written 3449 -> 3453. All 10 clefs enter at their own bar (P4 bars 30, 31, 61, 73, 99, 123; P13 bars 18, 31, 131; P6 bar 163); five late
header restatements drop; key/meter count changes are the same value re-written. Judged right->wrong 0, unwritten->wrong 0 (L 184, B 245).
- CHECKED RIGHT (clef; 5 of 10 clefs against the reference encoding via 2.451 -- 3/0/3 x4600, 3/0/3 x4820, 3/0/12 x4823, 4/1/3 x4018,
  8/1/3 x2572; other 5 ours): 50 plain notes re-pitched; 38 blue -> plain same pitch (cause-2 staves); 2 blue -> plain moved; 4 blue -> blue moved.
- CHECKED WRONG (ours): p3 tenor clef and the head above the staff after it share one detector box; with the clef claimed, 2 real heads
  (cello C4 dotted half, bassoon D4) go plain-wrong-pitch -> unwritten; cello bar 31 then blue (1 note, 2 rests), dot lost, crescendo lost.
- Right by definition: 2 notes written on clef ink removed (p19 cello, p3 bassoon).
- NOT CHECKED: re-pitched heads' positions; clefs 2/1/12, 6/1/3, 11/1/3, 19/0/12, 26/1/5 (ours only); 8/1/3 one value + flag + slur change;
  14 "clef?" guess words dropped. p0 not on the read pages (no p0 truth score).
