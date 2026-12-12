# 2.445 — an unread bar is a bar of music we could not read (STAGED EXPORT)

Built OFF, landed ON 2026-12-12 (Sean "Both") behind `OMR_FOUND_REST_PAST_REST_BOXES`. Written by the manager from the lane's report (the hook refused the
lane's own write). Branch `lane-2.445` at 9d6fc4384, read on main d468199c5.

## Cause

31 whole rests found by the empty-bar search and DECIDED at ADJUDICATE never reached the file (Litolff 15, Brahms 16):
lost in EXPORT `_place_found_whole_rests`. Its 2.315 gate writes a found rest only when every box in the bar is
"positively not this bar's mark", and that list misses the two ways a REST box is refused: the rest's own block left
narrowed whole|half (Litolff 11), and the next staff's rest seen at the cut's edge -- clipped by the crop (Brahms 11,
Litolff 5) or outside its staff (Brahms 5). The rest was blocked by itself or by its neighbour.

**Process lesson:** a guard written against "a refusal that may be a real note" was worded over every refusal, so it
caught copies of the very mark it was about to write. A guard must name what it guards against.

## Recount (whole movements, night verdicts re-exported on this tree)

(a) Slots that are not bars: Brahms 2, Litolff 0.
- m40 (p3 s0 c2): a 0.61 sp gap between the thick and thin strokes of ONE start-repeat sign; the barline pass joins
  strokes within 12 px, these are 17 px apart, so two barlines. (The manager's look called it a key-change sliver; the
  print says repeat sign.) The only cell under one staff space on either plate.
- m216 (p11 s1 c10): a key-change tail cell; the 2.47b vote fails on staff/beam/edge boxes (the 2.86 failure). A replayed
  vote ("signature box and no head/rest box says not-a-bar") moves exactly this system and nothing else on either plate.
- Together 27 of Brahms's 64 unread bars, and printed bar numbers off by 1-2 on 31 systems (file 503 bars vs printed 501).

(b) Whole-bar rests on the page not written: EXPORT blocked by a rest box Litolff 14, Brahms 15; by a head box 1 + 1;
not found by the GATHER search (lane's look) Litolff ~1-2, Brahms ~7. None lost at the detector, ADJUDICATE or owner staff.

## Built (b), OFF

A found rest (written blue) passes rest boxes refused as outside its staff; refused as clipped by the crop 3+ spaces beyond
the staff with no ledger line between (2.315's own test); a narrowed whole|half block whose box holds the found ink
(page-facts s1: two whole-rest readings in one bar are one rest seen twice). Helper
`_rest_box_is_the_found_rest_or_the_next_staffs` in `export.py`. NEVER: a head box, a short rest clipped close to the staff,
a narrowed block away from the found ink -- those bars stay unread. 2.443's diff does not touch these functions.
Controls: real bars from both records, 8 fail OFF / pass ON, 4 never-cases unread both ways, a ledger-only bar written both
ways; 24 tests pass.

## File change (whole movements, OFF vs ON)

Only rests added, and only the unread marks of those bars removed. Litolff +14 rests, unread bars 102 -> 88; Brahms +13,
64 -> 51. Red bars 218/276 unchanged; measure counts unchanged. All 27 looked at on the print by the lane and the Brahms 13
by the manager (`gains_*.png`): each a whole rest hanging from the 4th line, alone on its staff in that bar.
Page read (`--from adjudicate`, Litolff p6 p10, Brahms p12 p13): rests +7/+4, words -7/-4, red bars unchanged; no OCR
failure; Brahms neither arm reproduces the night (16 of 3291 verdicts, the tree moved, same in both arms).
Judged right->wrong 0, unwritten->wrong 0 (229 + 210 tiles). No question for Sean arose.

## Not built

- (a) false bars (27 part-bars + bar numbering): GATHER barline clustering (needs a master cell-map rebuild; indices shift)
  and the ADJUDICATE tail vote in `structure.py`.
- (b) remainder: 2 rests blocked by head boxes; ~9 the search misses (cause not split).
