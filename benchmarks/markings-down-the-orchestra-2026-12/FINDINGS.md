# 2.496 — a marking printed down the orchestra, read on every staff. BUILT OFF; LANDING TEST FAILS (7 of 15; false alarms 1 in 5).

Manager-written from the lane report of 2026-12-14. Branch `lane-2.496` b52760942 (on `lane-2.487`). Flag `OMR_DYNAMIC_ORCHESTRA`,
default OFF (allow-list), at ADJUDICATE: `adjudicators/text.py::_orchestra_dynamic_extras` from `adjudicate_direction`; the blue
write in `export.py::_place_direction_words`. Flag OFF is byte-identical on Litolff p2 + p3; 14 tests in the three touched files
pass; the whole fast tier and `staged.judged` NOT run.

## Cause, and the lesson
The `sf` losses are a staff's own copy read short: the `s` is fused into the `f` box or never boxed, and the record holds nothing
that tells that `f` from a real plain `f`. The orchestra's agreement alone is NOT enough: the timpani at Litolff p2 bar 43 really
prints plain `f` among nine `sf` staves (Sean's truth agrees), and on p10 the brass and timpani print plain `f` against woodwind
`sf`. The independent evidence needed is the ink of the `s` on this staff, and the only copy in the record is the page strokes,
which note stems fool.
**Lesson: the rest of the orchestra is a witness to WHERE a marking is printed, not to WHICH marking this staff prints; composers
mark brass and timpani differently from woodwind at one moment.**
The `cresc.` losses are a different cause: 2.303's sibling witness takes a witness only if its word is about as wide as the unread
line; at p2 bar 18 only the timpani's `p cresc. f` qualifies. Not built.

## Result
- Sean's pages: 7 of the 15 right (all 7 `sf`: Flutes 39-42, Bassoons 39, 42, Trumpets 43) + Viola 39; 0 of the 8 `cresc.`.
  Dynamics right 103 -> 111, wrong 12 -> 6, unread 5 -> 3. `bar_truth compare`: right->wrong 0, unwritten->wrong 0. Brahms p1: 0.
- Frozen Litolff sample outside p2: 12 changes, 4 FALSE by the lane's look (p10 Horns, Trumpets, Timpani turned to blue `sf`
  where plain `f` is printed; p9 the `p` of `pizz.` written as a dynamic). Brahms p0-p1: 0 changes; beyond NOT measured.
- The 0.30 ink-share cut is from Litolff p2 alone: it narrows only (CLAUDE s4).
Crops: the lane's worktree `out/print/2496-orchestra/` (three sheets).

## Where it goes
Held OFF. Not chased: the remaining gain (about 3 `cresc.`) and the false alarms both need a reader of the `s` by ink.
