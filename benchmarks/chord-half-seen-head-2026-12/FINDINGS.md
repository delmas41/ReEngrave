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
