# 2.565 -- set the barline's ink aside for every reader of a bar? (a probe, STAGED GATHER, no pipeline change)

2026-12-16, Opus. Filed by the manager from the lane's returned report (a hook refuses a lane's own write of this
file); the lane's numbers and the lane's look at the crops. Scripts, summaries and crops (`out/print/2565/`) are on
`origin/lane-2.565` (6612ba51a).

Sean 2026-12-16: *"I'm wondering if we treated bar lines the same way we treat staff lines, where we can erase them
when we are looking at a particular measure ... what that might cost or how we would do that, and if it would
work?"*

## Answer

MOSTLY NO. The marks lost near a bar's edge are almost never touching the barline: of 2.561's 26 lost rests 2
touch it; of 2.559's 17 Litolff signs 5 touch it, and 3 of those are Bassoons 53-55 where no sign is printed (a
tie crosses the barline). They stand clear of it and are crowded by the next note's stem, a beam, a dynamic below,
or our own reader joining them to those (2.561). The 2 real cases (Viola bar 54 flat, Clarinets bar 21 sharp, both
printed hard against the barline) come out whole once the barline is set aside.

## Cause and process lesson

Lost edge places DO touch the barline more than marks read right (Litolff 21 of 92 against 12 of 564), and that
looked like a cause until the crops were opened. The touch measure was wrong four times before it was right, each
time because something other than the barline joined the mark to it: THE STAFF-LINE ERASER LEAVES SHORT STUBS OF
THE LINES (about a quarter to 0.4 space) ON BOTH SIDES OF EVERY BARLINE AND EVERY STEM, so on the erased picture
marks join the barline, and stems, along the lines. That eraser residue is a likeness the lost-note tracking should
test. A rise in a count is a place to look, not a cause.

## What each reader of a bar sees today

A bar's picture is cut at the barline's CENTRE (`measure_extractor._measure_x_boundaries` / `_build_measure_cell`,
no margin): every bar holds half of each barline, and a mark crossing the cut is split between two bars.
- The detector reads `cell.image`: the raw crop, staff lines and both barline halves in.
- The staff-erased picture (barline halves and the eraser's stubs in): `gather_unboxed_rest_ink`, `gather_ink` /
  `gather_cell_ink_pieces` / `_ink_components`, `gather_ledger_ink`, `gather_notehead_stem_cross_ink`,
  `gather_cv_lines` (stems, beams, stem tips, dot strokes), `gather_rest_ink_contact`, `gather_empty_bar_rest_search`.
- The whole page picture, barline whole: `gather_head_ink`, `gather_head_oval`, `gather_notehead_ink`, the ink
  extent in `gather_notehead_positions`, `gather_arc_ink`, `gather_mark_shapes`.
- Box geometry only: `gather_accidental_positions`, `gather_dot_positions`, `gather_rhythm_marks`.
- The barline mask (`barline_ink.py`, 2.376) is read only by `clef_pagewide`. The barline reaches the others only
  as the claimed area at ADJUDICATE (`claimed_by:barline`, `on_a_barline`).

## How many marks the barline touches (touch / cut by the crop)

| set | plate | touch | cut |
|---|---|---|---|
| lost rests (2.561) | Litolff | 2 of 26 | 7 |
| lost signs (2.559) | Litolff | 5 of 17 (2 real) | 2 |
| lost signs (2.559) | Brahms | 0 of 3 | 0 |
| detector boxes on a barline (2.560 group B) | Litolff | 8 of 19 | 5 |
| lost truth places at bar edges | Litolff | 21 of 92 | 20 |
| lost truth places at bar edges | Brahms | 5 of 13 | 1 |
| read right near a barline | Litolff | 12 of 564 | 65 |
| read right near a barline | Brahms | 0 of 57 | 9 |

## Reader by reader (raw -> barline set aside)

- INK PIECES (marks whose ink becomes a piece of its own): lost rests 19 -> 21; lost signs Litolff 6 -> 11; lost
  edge places Litolff 29 -> 36, Brahms 1 -> 3; right marks Litolff 85 -> 110. No mark stopped being its own piece;
  60 right places split into more pieces (line stubs coming away from the rule); tall leftover stubs at most 3 a set.
- UNBOXED-REST READER: lost rests filed 13 in every arm; NO REST GAINED. Signs 1 -> 2; lost edge places 1 -> 3;
  right marks 47 -> 47; empty edges unchanged.
- THE DETECTOR, barline painted white: right marks Litolff 557 -> 537 kept (21 lost, mostly half-note heads a space
  or two from the barline, none touching it), Brahms 57 -> 54. 86 new boxes and 81 gone (79 new ledger-line boxes);
  5 new boxes on 48 empty edges; lost rests +1 -2; no sign found; 6 of 19 false boxes on barlines go.
- White AND the crop cut one space past the barline: rests +4, Litolff signs +4, Brahms signs +1; right marks lost
  37 of 557 Litolff, 4 of 57 Brahms. CONTROL, the wider cut with the barline kept (200 right marks): rests +2, signs
  0, right lost 4 of 181, false boxes on barlines 19 -> 6, 16 new boxes on empty Litolff edges.

## How, and cost

The mask would be read in `_build_measure_cell` and in the page-picture readers: GATHER, so a full re-gather to
prove. It retires almost no workaround rule (the barline refusals guard DETECTOR boxes and stay unless the detector
is masked, and masking it does harm). Our ink readers only: a small lane, little gain. The detector: harm, not
recommended. Every reader honouring claimed ink is the ink-claiming architecture step, and this probe gives it
little reason from the barline alone. Worth a later small lane at most: the accidental-before-a-note search against
the barline (2 known marks).

## Not run

No gather or page proof; no ADJUDICATE on the clusters the unboxed-rest reader filed; no tests (nothing under
`tools/` changed); Brahms p1 only; the control arm on 200 of 621 right marks; the final touch measure checked on
about 6 crops; no tiles to Sean.
