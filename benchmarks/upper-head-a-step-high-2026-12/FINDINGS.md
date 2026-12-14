# 2.502 — of two heads stacked on one stem, the upper is written a step too high. STOPPED AFTER THE TRACE (22 minutes; Opus).

Manager-written from the lane report of 2026-12-14. Branch `lane-2.502` 795bd4ca6: `offsets.tsv` (every stack, both boxes, gap,
hole, refusal), `night77.tsv` (the 77 as written on the night), replay scripts. Nothing under `tools/` changed. Crops:
`~/Desktop/ReEngrave-manager-briefs/2026-12-13/2502-sheets/` (red = the lower head's box, blue = the upper's, green ticks = where
Sean's pitch puts each head). Crop judgements are the lane's; Sean's pitches are the truth throughout.

## Cause (STAGED GATHER, `gather_notehead_positions`: a head's position is its detector box's centre)
In a stack the detector's box for the UPPER head stops short of the head's lower edge -- it ends at the staff line under the head,
or where the lower head's ink begins, and the lower head's box takes the shared line. So EVERY stacked upper head is read about a
third of a step too high and the lower is not. The wrong chords are the far end of one bias, not a separate shape:
| heads (two-head stacks, not far heads; 12-13 night) | n | box centre minus Sean's position, in steps | range |
|---|---|---|---|
| upper head, written high (lower right) | 8 | -0.64 | -0.90 to -0.50 |
| upper head, written right | 36 | -0.35 | -0.66 to -0.02 (7 pulled back by the hole reader) |
| lower head | 44 | +0.02 | -0.46 to +0.56 |
Every reader that looks only inside the box inherits the cut: the hole reader (2.252) finds the right hole on p2 Clarinets 45 and
is refused by its second witness, the ink centre measured inside the same cut box -- two witnesses off one box, not two; on a
line the slit is open into the lower head's rim; on or above the top line no closed hole is read.
**Lesson: a bias that lives in the box is fixed in the box (detector labels), not by another reader inside it. And two witnesses
measured inside one box are one witness.**

## Correction to 2.497's count (the manager's, told to Sean as 43 and 14)
`truth77.tsv` was built on a 3-page lane read, where far heads fall back to their box (ROADMAP 2.480). On the 12-13 WHOLE-MOVEMENT
night record (`night77.tsv`, the manager's sort): right 39, wrong 38 -- one head missing 17, upper one step high 8, accidental
only 6, other 3, extra head 2, both shifted 1, nothing 1. Two of the short read's 14 are far heads owned by the ledger-line rule.
**Lesson: a Litolff pitch census is read on the whole-movement record before it opens a lane.**

## Tried by replay, not built
Box top plus one head height: no better (box tops are also high under a line or slur). Holes read across both boxes: 1 of 8.
Upper box carried down over unbroken ink to the lower head's box: 5 of 8 on Sean's stacks, 0 of 36 broken; over every written
pair on pages 1-3: 7 move, 5 fixed, 1 broken (p3 Bassoons 69), 1 cannot be judged; the 3 where the boxes touch are not reached.

## The convention is NOT usable on this plate
All 6 seconds are on opposite sides of the stem, as assumed. But the 5 fourths (p3 Bassoons 52-55 Eb3 A3; 79 Ab3 Db4) sit on one
side and their ink MEETS through the staff line between them, exactly as a third in two spaces does. "Ink touches" cannot tell a
third from a fourth here (the manager saw the sheet). Withdrawn as a rule; nothing was decided on it.

## Where it goes
Detector labels for stacked hollow heads: one box per head, taking in the head's lower rim. That also owns the 17 "one head
missing" (a partner never boxed). `sites.tsv` on lane-2.497 lists candidate sites; Sean's 77 chords give exact positions.
Not checked: Brahms; Litolff beyond pages 1-3; any gather.
