# 2.598 -- a dot belongs to its note: A DESK STUDY, no build

Written here by the manager from the lane's returned report (a hook refuses the lane's own write of this file).
The numbers are the lane's; the judgments named are Sean's. Scripts and data: `origin/lane-2.598` cc1299316,
`benchmarks/dot-belongs-to-its-note-2598-2026-12/{measure,data}/`; sheets `out/print/2598-r1/`.

## Round 1 (2026-12-17, Sonnet): THE DOT READERS NEVER ASK WHETHER THE INK IS ALREADY ANOTHER MARK'S
STAGED, main at its defaults, saved records and page ink only, no gather. Every gap and size below is INK.
Sean's diagnosis after his six dot tiles (DECISIONS 2026-12-17): *"it feels like a dot and arc reader issue. Arc
reader should claim all of that ink and a single dot should not be able to be read that far away from the note
head.... not to mention a clear 8th rest should be read as one..."* -- all three hold.
CAUSE: the dot readers take three kinds of evidence by place or box centre (`_attached_dots`,
`_dots_boxed_as_heads`, `dot_ink_no_box`) and none asks whether the ink already belongs to another mark.
`_dots_boxed_as_heads` never consults `notehead_is_an_eighth_rest` (the manager's check: no mention of a rest or
a claim anywhere in that function). The arc claim (`system_arc`) stops short of a tie's tip cut by a staff line.
Main is safe only by luck: a head step with residual 0.5 makes `mark_head_compatible` answer None, so the
place-only rule stays asleep; 2.593's clean ink place woke it.
PROCESS LESSON: a guard that holds only because a neighbouring reader is unsure is not a guard.

A. THE SIX JUDGED BARS
 1. Litolff p11 Oboe 212 (no dot): CONFIRMED. The speck is 4 x 4 px of ink above a 0.32 sp staff line, in line
    with the tie's body that comes out below the line. Its stroke (1523) is unclaimed and so is the tie's first
    piece (1542): the arc's claim stops about 1.3 sp short of the tip. (`page_arcs` tracer not run.)
 2. Brahms p5 Cello 45 (no dot): CONFIRMED. The "dot" is the knob of the eighth rest, 1.9 head widths away,
    decided `notehead_is_an_eighth_rest` True and written as the rest: one ink read twice. Written dotted PLAIN
    because the value is DECIDED and the bar sum only marks the bar red.
 3. Brahms p8 Clarinet 46 (a dot): lost on main because the dot bound to a refused twin box (`.../2/0/12`);
    `head_oval_from_ink` returns None on a twin, so the test fell back to the head BOX centre, about 17 px above
    the ink.
 4. Brahms p8 Bassoon 51 (a dot): `dot_role` abstains on main (`dot_role_ambiguous`), head step 3.5, residual
    0.5. Not fully traced.
 5. Brahms p8 Violin 58 (a dot, lost with the switch ON): hypothesis only (the ON rows were not saved) -- main
    reads the unboxed blob by `dot_ink_no_box`; ON drops it, probably through the head step. Viola 56 is the same
    path, gained with ON.
B. HOW FAR A REAL DOT STANDS (34 judged: 28 real, 4 not; the rest unplaced)
   real dots:  gap from the head's right ink edge 0.11-0.63 sp = 0.07-0.42 head widths; height -0.70..+0.58 sp
               from the head's centre; 0.40-0.80 sp across. Brahms tops out at 0.55 sp; the one Litolff real dot
               is 0.63 sp.
   not dots:   Oboe 212 speck 0.25 sp (0.14 hw); Litolff bar 50 speck 0.82 sp (0.52 hw; small: 0.25 sp high);
               2.151 tile 11 1.83 sp (1.85 hw); Cello 45 knob 2.73 sp (1.90 hw).
   An empty band 0.63-0.82 sp, but its far side is ONE speck and both plates tuned it. Third publisher (Mozart,
   Baerenreiter, 53 attached dots, NO truth): gap median 0.47 sp, 95th percentile 0.69, max 0.82; of 21 with
   head-ink edges, 4 stand beyond 0.42 hw (max 0.62). So distance alone is not a deciding rule yet.
C. TODAY ON HIS THREE TRUTH PAGES (main)
                    printed  right  false       missed
   Litolff pp2-3       2       1    1 (bar 50)    0
   Brahms p1          24      22    0             1 (Horn 22, the lower dot)
   13 Brahms notes are unread; Clarinet bar 10 counted right (an onset shift in the lane's matching).
D. DOTS ON INK ANOTHER MARK ALSO READS (saved pages; box overlaps only identify): Brahms pp0-1 173 attached, 3
   (2 a rest, 1 a word); Brahms pp5/8 392 attached, 3 (an arc); Litolff p3 1 (an arc); Mozart 218 attached, 2
   (a head).
THE THREE NEVERS, on 4 not-dots and 28 real dots Sean has judged:
   (2) ink read as, or claimed by, another mark is never a dot:  stops 3, costs 0 (not Oboe 212: unclaimed)
   (3) an arc claims its tip through a staff line:               stops 1 (Oboe 212), costs 0
   (1) a dot stands close beside its note, cut at 0.45 hw:       stops 3, costs 0 (0.40 hw would cost 4)
THE LANE'S RECOMMENDATION: (2) first, at ADJUDICATE -- the stroke claims (`claimed_area`) are filed at GATHER
before the dot is read and the eighth-rest verdict at ADJUDICATE; then (3) at GATHER; distance only as a
narrowing until a third publisher is judged. One question for Sean: does a real dot ever stand more than about
half a notehead's width from its note?
NOT VERIFIED (the lane's): `page_arcs` not run; the ON-arm rows of tiles 2 and 5 inferred; the older saved gather
(11-05) stands in for 12-17 on tiles 1-4; Litolff 2.151 tile ids not placed; D is on saved pages, not all sample
pages; Mozart has no judged truth; tile 4's abstain reason; populations are small throughout.
