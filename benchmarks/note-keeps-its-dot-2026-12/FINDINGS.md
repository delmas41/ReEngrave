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
