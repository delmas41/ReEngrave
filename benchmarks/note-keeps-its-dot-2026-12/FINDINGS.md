# 2.456 — a note keeps the dot printed beside its own head (STAGED; `OMR_OWN_DOT_SURVIVES_THE_STEM`, OFF) — round 1

Manager-written from the lane report (hook refused the lane's write). Branch `lane-2.456` 7bff5585c. Census on main bac955929; page read
on that tree + e0b4b7870 (2.453). Scripts here (census.py, probe.py, crops.py, mkitems.py, cut_fixture.py, sample_r1.json); machine-local
evidence `/private/tmp/claude-501/s/885800263654/scratchpad/2456/`. All print checks are OURS (no Sean answer).

## Cause and lesson
EVALUATE `consequences.share_stem_value`: ADJUDICATE read the head plain, then saw a dot beside its own ink and narrowed {plain, dotted}
(`dot_seen_beside_a_plain_note` / `dot_ink_no_box`); the stem value, decided before the dot was seen, says plain and overwrote the narrowing.
2.447's string rule reaches DECIDED heads only. Lessons: a rule that overrides a head must read the head's narrowings, not only its decided
value; holding is not resolving -- a held {plain, dotted} becomes an UNREAD note, not a dotted one; 2.452's "5 A" mixed three disagreements.

## Census (whole Brahms 27 pp + Litolff 1-16, re-adjudicated on main)
Brahms 19 chains (4 unwritten twins): A dot-only, printed dot, stem = undotted candidate 8; narrowed with no dot printed 4; other 2
(8/0/2/7/0 black quarter + dot vs half stem; 16/0/11/4/0 DECIDED dotted 16th vs half stem: a stem-value fault). B (dot bound to a refused twin
/ ambiguous role / ghost copy) 4; C (dot read as staccato `centred_and_offset_from_a_head` though right of the head; refused `on_a_stroke`) 2;
~3 more dots never boxed. Litolff 5 chains, none with a printed dot. Real printed-dot cases ~16 (A 10, B 4, C 2). The print probe finds 82% of
dots on a control (undercounts).

## Built (OFF): `_own_dot_survives_the_stem` — a head narrowed for its own dot, stem = its undotted candidate, is held, not overwritten.
## Measures (adjudicate, Brahms 3,4,6,7,10-14,18,22,23; Litolff 3,7,8,10; OFF vs ON)
Litolff notes -3 (words +4, 3 "unread note"); Brahms notes -9, flags -5, ties -6 (words +12, 7 "unread note"). No dot gained; red 0->0.
Judged right->wrong 0 (L 227, B 222). Of 17 held: 8 printed a dot (plain was wrong -> now marked unread: honest, not fixed); 9 printed none
(plain was right -> now unread: pure loss). Net no gain: NOT recommended to land as is.
## What would fix it
The dot-role reader upstream: a round dot right of the head in its own space must win over `centred_and_offset` (C, and A's ambiguity); or an
INFER bar-sum collapse of a held {plain, dotted} to GUESSED blue. B's twins and the half-stem-vs-dotted-black case are separate.

## Round 2 (lane-2.456 7c3cf4cbf; manager-written) -- `OMR_DOT_OWN_SPACE_BEATS_STACK`, built OFF, NOT landing
**Cause:** the dot role is decided at ADJUDICATE (`rhythm.adjudicate_dot_role`, Q.DOT_ROLE). `_dot_page_context` sets `stacked` when any head of
this or the neighbouring staff sits in the dot's column (within 0.5 sp of centre, up to 2 sp above/below), and then SKIPS the augmentation loop
entirely -- the dot can only be a staccato. **Lesson:** a test meant to catch staccatos was applied as a VETO on augmentation, not as one witness,
and was never run where it could fail on a real augmentation dot.
**Built:** a round dot right of ONE head, level with it, in that head's own dot space (position gate clear) is that head's augmentation dot even
with a note above/below in its column. Never where two heads fit; never above/below the head's extent; never past 0.6 sp right of the head's edge
(measured on 3 cases: 0.28, 0.28, 0.34); never where the position is unclear (Brahms p26 26/0/0/2/5 and 26/0/2/2/11 stay staccato, rule 8).
Test `test_dot_own_space_beats_stack_2_456.py` (5 pass; real-pixel fixture; ~20 real staccatos stay).
**Measures** (adjudicate, case pages only): Brahms p14, 16, 26 dots +1, articulations -1; Litolff p4 dots +2, articulations -2; nothing else; judged
r->w 0. CHECKED by us: Brahms 16/0/10/5/1 right (dotted quarter). NOT CHECKED: Litolff 4/1/7/0/8 and 4/1/7/8/8 -- dot or staccato unclear to the
lane and to the manager (crops `/private/tmp/claude-501/s/885800263654/scratchpad/2456/crops_stl/`). Size 1 real (+2 unclear) vs the stop rule.
**Not landed** (overnight test: doubtful). Question for Sean in the morning: the two Litolff p4 dots. The 17 held narrowings (r1) are a different
cause (`dot_role_ambiguous` / `dot_ink_no_box`), untouched; 18/0/10/6/2 stays abstained `on_a_stroke` (rule 8).
