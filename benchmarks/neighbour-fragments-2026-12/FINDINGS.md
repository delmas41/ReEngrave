# 2.500 — a piece of the neighbouring staff's mark does not stop this bar. BUILT OFF; SMALL; LANDING TEST FAILS ON ITS COUNT.

Manager-written from the lane report of 2026-12-14. Branch `lane-2.500` 69085def6. Flag `OMR_NEIGHBOUR_FRAGMENT_NOT_UNPLACED`,
default OFF, STAGED EXPORT: `export.py` (`neighbour_fragment_enabled`, `_fragment_of_another_staff`, `_written_marks_by_staff`,
`Cell.neighbour_fragments`, the hook in `_attach_unplaced`, a report key). 73 tests in the touched modules pass; the whole fast
tier NOT run. Crop looks are the lane's, not Sean's.

## Cause, and the lesson
One bar's crop often cuts a piece out of a mark belonging to the staff above or below. ADJUDICATE refuses the piece ("a clipped
piece of a head", "a rest cut by the crop") BEFORE the page owner is asked, so it goes into `Cell.unplaced` though `glyph_owner`
has often already named the other staff; any glyph there blocks voice placing (`_place_items_in_time`). The owner's answer is
filed at ADJUDICATE, before EXPORT: no timing problem.
**Lesson (the lane's own): the fragments are real but one cause among several; the size rule was not applied after the count,
and a mechanism was built that reaches 1 checked-right bar on Sean's pages.**

## Count (re-adjudicated slices; "alone" = the rule empties the bar's unplaced list)
| pages | blocked-voice bars | fragments alone | both | own glyphs only |
|---|---|---|---|---|
| Brahms p0-1 | 9 | 3 | 1 | 5 |
| Brahms frozen sample (8) | 16 | 3 | 2 | 11 |
| Litolff p1-4 | 8 | 3 | 2 | 3 |
| Litolff frozen sample (9) | 17 | 6 | 2 | 9 |
Not Brahms-only.

## The rule
"A mark that stands on another staff's lines says nothing about this staff's bar." Filed apart only when: a piece or stroke
refusal; its owner is decided as another staff (or none decided and its ink stands on that staff's five lines and none on this
one's); it stands two or more spaces beyond this staff; and the other staff's own bar already writes the mark. Never a glyph
the owner names this staff's, one with ledger-line ink toward this staff (real case Litolff 4/1/0/14/12, in a test), ink nobody
wrote on the other staff, or one in the gap with no decided owner. Every filed fragment is listed with its owner.

## Result
- About 11 bars now place voices (Brahms 5, Litolff 6), 5 clear red; only 1 checked right against Sean's truth (Brahms p1
  Clarinet bar 10: pitch 2, value 1, extra 2 wrong -> right; red cleared). Litolff p2, p3: nothing moves. FAIL on "at least 10".
- Right -> wrong: 0 bars, 0 notes. ONE tie unwritten -> wrong with no mark: Clar bar 10 Bb4, tied in Sean's truth, now written
  not tied (it was a rest before; the arc is not bound -- not this lane's cause).
- Judged right -> wrong 0 (Brahms 249 tiles, Litolff 280). Red bars Brahms p0-1 18 -> 17, Litolff p1-4 54 -> 52.
- Danger side: of 335 fragments filed none within 2.16 spaces of its own staff; 24 looked at on the print, all another staff's.

## Where it goes
Held OFF: safe but small. The larger leftover blocker is the page owner's `distance` verdict naming THIS staff for pieces about
3.5 spaces from it and 1.5 from the neighbour -- the page owner's decision, not touched.
Crops: the lane's worktree `out/print/2500-neighbour-fragments/`.
