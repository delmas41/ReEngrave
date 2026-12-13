# 2.465 — in a bar of two voices a tie bends away from the middle (STAGED, ADJUDICATE; `OMR_ARC_OTHER_VOICE_IS_NOT_BETWEEN`, built OFF)

Manager-written from the lane report (hook refused the lane's write). Branch `lane-2.465` afa0b3fc9 (merged with 2.460 and main carrying Sean's
"side never decides" ruling). Test `test_arc_other_voice_2_465.py` (5 pass). Read output `out/lane-report/2465/` in the lane worktree.

## Cause and lesson
Case A (Litolff p4 s0 st1 cells 1-2; Sean: a tie) was not an end-binding or side fault: both ends bind right (4/0/1/1/7 -> 2/3, same step).
The slur came from the two-note rule: `heads_between` counted the LOWER voice's head 4/0/1/1/9 (5.4 sp under the arc, no stem read) and fired
`page_binding_same_pitch_notes_between`. "A note between" ignored voices. **Lesson:** the recorded verdict (`rule`, `between_heads`) named the
cause; read the verdict detail before theorising about geometry. Case B (p16) is already a tie on the merged tree (no-change control).
## Fix: `page_arc_bind.drop_other_voice` / `stem_directions`, from `ownership._page_binding`
Both ends heads of one voice (same stem direction), arc on that voice's side: a between head is dropped if its stem points the other way, or its
stem is unread and it stands farther under the arc than a stem is long (`arc_claim.TIP_MAX_SPACES` 4.5 sp -- measured on this one case only,
NOT CONFIRMED). Never: a between head on the ends' own stem direction; ends whose stems differ or are unread; an arc on the far side of the stems.
## Measures (frozen sample, adjudicate, 2.460 ON both arms)
Litolff: one arc slur -> tie (case A); nothing else. Brahms: no arc or note change. Red 86 / 74 unchanged. Judged r->w 0 (L 347, B 263).
CHECKED RIGHT by Sean 1, WRONG 0, NOT CHECKED 0. Census: 1 real arc on both sample plates (under the stop rule; built for Sean's controls).
## Side tests in the arc path (Sean's ruling) -- listed, not changed
No place decides tie vs slur by side (`arc_claim.kind_from_ends` uses steps, between and accidentals). Side is read by staff-ownership guards:
`arc_claim.bind_end` `head_on_the_arcs_far_side` (2.305 r7, "an arc is OVER its notes"; guards other-staff binding, Brahms p0 r6 tile 8) -- raw
occurrences 16 L / 26 B; `page_arc_bind.far_side_ends` rebinds those on the neighbour staff; `nearer_note_on_another_staff` 26 / 30;
`ownership` grammar `s4_stem_position` recorded, never acted on. Open: whether `head_on_the_arcs_far_side` should be lifted for a tie (needs its
own measure on a whole movement).
