# 2.501 -- a printed tremolo slash is written: STOPPED AT THE TRACE (no cause reaches 10; the landing test is unreachable by slash fixes)

Lane lane-2.501 (Sonnet), base main 989413f9f. STAGED GATHER (page finder, 2.276) and ADJUDICATE (tremolo_binding, 2.458). Nothing built, no flag.
Inputs: the 12-13 night export `overnight-20261213-night/compare/rank/litolff.tag-all.musicxml` scored with the fixed `bar_truth`, the night record,
the finder replayed on the master cell map (2.489's `replay.json`, which reproduces the record's 6 + 9 page claims box for box). Crops (ours, NOT CHECKED by Sean): `out/print/2501/`.

CAUSE / LESSON. "15 of 32 slashes not written" is 15 scorer ITEMS (one per chord member), not 15 lost slashes. Sorted by stem: 20 slashed stems on Litolff p2+p3, 14 carry `<tremolo>`
in the file, 6 do not. In 4 more stems the slash IS written, on a note that is wrong or half of a chord whose other member was never written, so the item scores "unread" for a
reason that is 2.469/2.490's (pitch, missing chord member), not the slash's. Even if every one of the 6 lost slashes were found, only 7 of the 15 items could turn right
(V47's other member and V55's other member are still not written; V54's G3 is written at the wrong pitch): the landing test's "10 of 15" cannot be met inside this fence.
The 6 lost stems split over 4 mechanisms (largest 3), so no source mechanism of about 10 exists. Process lesson: a scorer count in items hides how many STEMS and how many of them
are the mark's own fault; sort by stem and by "is the slash in the file at all" before sizing (same lesson as 2.489).

STEP 0 (by where each is first lost; every row looked at on the print, OURS, none confirmed by Sean; thickness 10.6-12.7 px = 0.7-0.8 sp, length 28-43 px, angle 13-31 deg for the 14 right ones,
both reaches >= 0.38 sp):
| stem (bar, staff) | items | first lost | numbers (sp) | print |
| Viola 47 p2 (box x2361) | 1 right-able (C3; Eb3 member not written) | FINDER one_sided: short side 0.317 vs cut 0.35 | L .508 R .317, angle 28.5, thick 3.08x | real slash |
| Cello&Bass 54 p3 (x1387) | 1 (bar already red) | FINDER one_sided: short side 0.317 vs cut 0.35 | L .317 R .762, angle 24.2, thick 3.19x | real slash |
| Timpani 52 p3 (x1045) | 1 | FINDER one_sided + angle 2.4: slash fused with the `ff` tail beside it | L .889 R .317 | real slash, ff touches it |
| Viola 54 p3 (x1390) | 1 (G3 at wrong pitch) | FINDER one_sided: left reach 0.127, fused with the flat on its left | L .127 R .571, angle 25.6 | real slash |
| Viola 55 p3 (x1561) | 1 (Gb3 member not written) | read by the finder, then refused `encloses_paper` 0.105 sp2 vs cut 0.10 (2.389) | L .635 R .508, angle 31.5 | real slash |
| Cello&Bass 52 p3 (x1049) | 1 | claimed (page claim obs:090775), BINDER count_not_told: the `ff` letter's stroke lies on the stem line (unclaimed twin 1102) | normal slash | real slash, ff on the stem top |
| Viola 45, 46, 48 p2; Viola 49 p3 | 6 | NOT the slash: slash is claimed, bound and written (`<tremolo>` in the file) on a note that is wrong (D3, G3) or the chord's other member never written | -- | real, written |
| Brahms p1 Timpani 21 | 1 | claimed, BINDER count_not_told: a dotted line (words continuation) touches the stem top (unclaimed twins 5139, 5149) | angle 22.9, thick 2.9x | real slash, dots on it |
By mechanism (stems): reach cut just under 0.35 = 2 (V47, C54) (+T52 if its fusion with `ff` were also read: 3); other ink within the binder's reach counted as a second slash = 2 (Litolff C52 `ff`, Brahms
timpani 21 dots); fused with an accidental = 1; paper-enclosed threshold 5% over = 1. Not the slash = 4 stems / 6 items.
Controls it would need (not built): the reach cut lowered to 0.30 gains V47, C54, T52 and ONE FALSE claim (a black notehead, p2 system 0, box [1003,1505,1033,1527]) -- 2.489's replay; that is the greedy reader the brief forbids.

WHAT I WOULD BUILD NEXT (not now): the binder's `count_not_told` treating ink of a different decided mark (a dynamic letter, a dotted word line) as no twin of a slash: 2 stems on Sean's
pages (1 Litolff, 1 Brahms), needs the page's claim order to say whose ink it is -- 2.499's ground. Hold until the count of such stems on the frozen sample is known.
NOT CHECKED: Sean has not seen the crops; no gather; no frozen-sample slashes counted; Litolff p2/p3 only for the table (night record, not re-adjudicated: the 6 lost stems come from the night file and 2.489's replay).
