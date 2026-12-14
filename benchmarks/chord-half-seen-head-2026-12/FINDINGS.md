# 2.461 — a chord's half-seen second note is read on its mate's stem (STAGED, GATHER; `OMR_CHORD_HEAD_AT_ITS_STEP`, built OFF, NOT landing)

Manager-written from the lane report (hook refused the lane's write). Branch `lane-2.461` 1533022f6. Code `dyad_head_rescue.py`
(`chord_heads_at_step`, `step_ladder`), `gather.py` (`gather_chord_heads_at_step`, end of `gather_dyad_head_rescue`). Reads
`out/lane-report/2461r2/litolff/`, `out/lane-report/2461/{litolff,brahms}/` (lane worktree; rescued under `archive/worktree-rescue-2026-12-13/`).

## Cause and lesson
The 2.268 dyad rescue measured a half-seen head's ink INSIDE the detector's own box; for a chord member that box spans the head and its touching
mate, two stems, or sits half a space off, so the ink test refused it (too_tall, too_wide, a_seen_head, stem_not_at_the_ink_edge) or the CV
stem finder missed the stem. The 0.10 low-confidence rescue looks only in bars with no head box at all -- a chord member's mate is always boxed,
so it never looked. 18 of the 19 notes from Sean's 2.454 sheets have a candidate scored 0.08-0.24. **Lesson:** an ink test built and checked on
lone heads was reused for chord members without being measured on them; the box was used to MEASURE, not only to say where to look.
## Built (OFF)
A sub-cut head candidate is read at a step counted off the printed staff and ledger lines, only where its ink touches the stem of a head
already read; written GUESSED (blue); the cut is never lowered page-wide. Never: across the stem; a barline taken for a stem; before the header
ends; over claimed ink or a read head; an accidental's upright stroke; an upright white; a far place without its ledger lines; closer to its mate
than a third on the mate's side or inside the mate's white; a place whose half away from the mate is paper. Tests: 15 real fail OFF / pass ON,
20 real never-cases (71 pass, 1 xfail: a Brahms sharp).
## Measures (GATHER, same short gather OFF vs ON)
Litolff p2/p3 final rules: notes +16 (all blue); red 17 -> 17; judged r->w 0. Sean's bar truth: missing 33 -> 24 (p2), 13 -> 8 (p3); pitch right
436 -> 445, 321 -> 322; pitch wrong 62 -> 62, 56 -> 60; extra 9 -> 10, 5 -> 5. CHECKED RIGHT (Sean) ~8; CHECKED WRONG (Sean) ~8: a step off (p2 Cl 47,
p3 Va 49), wrong pitch (p2 Fl 48), flat not carried to the new head (p3 Va 52, 55: G3 for Gb3), mate's offset shared (p3 Cl 50), extra note (p2 Vn2
47), a note in a rest bar (p2 Fl 18). Brahms p11/p12 (first rules): +2, judged 0, red flat; NOT CHECKED (1 dotted half looks real; 1 head read
twice, later refused by the a-third rule).
**Not landed:** checked wrong equals checked right (overnight test). Open: placing the step (3 one step off); binding the accidental to a newly
read head; the Brahms sharp; n1a, n3, n11, n15 unread.

## Round 2 on the full frozen sample, 2026-12-14 (manager-written from the lane's report; lane-2.469 08218b390)
Flag `OMR_CHORD_HEAD_AT_ITS_STEP` (reader `dyad_head_rescue.step_enabled()`), still OFF. STAGED GATHER.
**Reads.** Litolff 8 pages: both arms 0 OCR timeout lines; the far-head ledger reader fires in both (98 OFF / 100 ON on p2, the
night's 98), and OFF scores p2 pitch-wrong 37, the night's figure -- the baseline reproduces. Brahms 8 pages: the ON arm was
degraded twice by OCR timeouts (17, then 4 "worker silent for" lines -- each time a landing gate's pytest was running beside
it) and is NOT compared; the third run, alone on a quiet machine, has 0, as does OFF. Margin labels, roster and part names
identical between arms on both plates.
**Litolff (8 pages), OFF -> ON:** notes +48, blue +49 (all 66 heads the rule writes are blue, 0 plain), rests +1, accidentals
+2, flags +9, ties +16, slurs +10 / -12, pitches changed 9. Red bars 84 -> 84; marked bars 150 -> 149; notes not written
2046 -> 2050. Judged right->wrong 0, unwritten->wrong 0, of 348 tiles.
Sean's p2 bars (p3 is not in the sample): right 461 -> 473, unread 33 -> 23, pitch-wrong 37 -> 35 (2 wrong->right, 0
right->wrong). THREE FAULTS: an extra blue F5 in Horns bar 24 (a slur's end read as a head), extra 9 -> 10; a plain slur start
and stop at Horns 23-24 that Sean's bars do not have; Flutes bar 48 F6 written without its tie, plain (it was unwritten).
Off the truth pages, 12 added notes looked at on the print (the lane's look): 3 right; 2 wrong (Clarinet 116, 120: the step
is right, the natural printed before the head is not carried, B written Bb -- OFF had them a step off); 7 not called.
Some "added" notes are existing boxes whose step moved (Cl 116, 120, 191, 197; Ob 128; Va 191).
**Brahms (8 pages), OFF -> ON:** notes +2, blue +1, dots +1, ties +4, one pitch changed; red 74 -> 74; marked bars 107 -> 107;
not written 2889 -> 2890; judged right->wrong 0 of 263. Both added notes blue and right on the print (the lane's look): p8
Clarinet 69 Ab4, p12 Clarinet 73 C#5. Brahms p0 truth score identical OFF and ON (note 2 / 376 / 6 wrong / right / unread).
Brahms p1 (Sean's truth page) is not in the sample: NOT SEEN.
**Against the landing test:** judged right->wrong 0 PASS; red flat PASS; p2 pitch-wrong does not rise PASS; extra on p2 rises
9 -> 10 FAIL. Against Sean's "Land if it is clean" (CLEAN: DECISIONS 2026-12-13): NOT CLEAN on Litolff by the three faults
above; clean on Brahms. It goes to Sean with the gain and the three faults named.
