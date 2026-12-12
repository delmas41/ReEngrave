# ROADMAP 2.430: the staff line is a mark -- what the eraser loses and fuses (STUDY, read-only; STAGED GATHER)

Branch `lane-2.430` (7f2119cc8), read on main 238dcd6ee. Pages Litolff 4, 10 + Brahms 4, 5, 20261210-night records. Written by the manager from the
lane's final report (the lane's hook refused this file; precedent 2.276, 2.421, 2.426, 2.428). Scripts `dev/`; print-only crops `out/print/2430/bc1-5.png`.
Sean asked: *"What are we missing on the beam vs staff line work? There has to be a better way."*

## Cause and process lesson
Nothing claims the staff line: the frozen cell eraser removes it first, and six readers on main re-derive it from what the eraser left
(`gather`, `header_ink` and `letter_look` `erase_staff_lines`; the `beam_ink` line functions; `page_strokes` line labels;
`stroke_map._restored_thickness`), plus 2.429's on its branch. Lesson: a count of re-derivations measures a missing claim, not a hard mark. By the
exported file the eraser costs almost nothing today -- the case for claiming the line first is architecture, not file gain.

## One line model (ours)
Per line, at every x, measured on the raw page, seeded from the cells' own line fits. Bare columns within 1 px of it: Litolff 99.8%, Brahms 97-98%.
The page-level line y is off by up to half a space at page edges; a first model seeded from it inflated "lost" ink ~8x on L4.

## LOST (ink beyond the line taken by the eraser)
Litolff 0.31% of erased ink, Brahms 0.73%. Mostly thin slur/tie pieces (L 89, B 283); heads L 16 / B 31; clefs L 6 / B 56; flats or keys L 3 / B 36;
beams L 2 / B 0. Cost: 37 of 48 heads that lost ink are decided; at most 3 refusals could be the eraser's (not verified); all 25 rests decided; 2.429's
31 recovered tails changed nothing in the file. Litolff's crushed flats (2.428) are not the eraser's (0 flat pieces lost on L4). Arc ends stopping on a
line with only line-thick ink running on: L 88, B 61 -- an upper bound (of 8 looked at, 2 were real tails).

## FUSED (line ink left in the canvas)
24% of Litolff's and 15% of Brahms's line ink stays, almost all inside crossing marks (right by Sean 12-01); the line kept alone only 44 / 15 times.
Beams along a line: L 146, B 39 stretches; 74 / 14 hang or stand on the line, adding its thickness (L 11 + 5 px, ~1.45 beams). `beam_ink` already takes
the line out: a line in the stack does not raise narrowed stem readings (L4 38% vs 60% without, L10 34 vs 70, B4 78 vs 85, B5 65 vs 75). Exception: B4
"open" readings 123 with a line vs 46 without; the 2 cropped were head ends, not shown to be the line's.

## Does one line model tell line from mark by "ink beyond the line at this x"?
- Yes: every lost piece, heads, rests, clefs, flats; one beam over a line; two beams with the line between (L 7); beams with >= 0.85 of a beam beyond
  the line (L 40, B 2).
- Only with the page's beam thickness: a beam overlapping vs touching the line (L 34, B 12, bc3); one thick beam vs two (L 21, B 3, bc4).
- Never by thickness: a tail lying IN a line (0-1 px excess, bc1/bc2) -- only the curve's path shows it. Path inferred under long beams: 27 of 146 L,
  28 of 39 B stretches (bc5).

## Proposed order (each step its own flag, built OFF)
S1 a page-wide line claim, first in CLAIM_ORDER (line-only ink; shared rows stay the crossing mark's). S2 `beam_ink` reads band ink from the raw page
minus that claim and claims its beams (retires `staff_line_rows`, `staff_line_thickness`, `restore_on_lines`, the line half of `_thicker_than_line`).
S3 `STAFF_LINE_BIT` labels from S1. S4 the three `erase_staff_lines` use S1's band. S5 `page_arcs` tails follow the curve over S1's band. S6 last: the page
canvas from the raw page minus S1 (moves every reader's input; print each reader's thresholds first, 2.206 s6). File gain measured ~0; it removes a
re-derivation per reader and gives later readers a beam claim to ask.

## Question that would settle two boundaries (not yet asked; needs a tile, bc3)
"Here a beam lies along the bottom staff line. Is the line part of the beam's own thickness, or is the beam printed just under it, touching it?"
page-facts (2.419) holds "where a beam lies ON a staff line, the ink thicker than the line is the beam's"; it does not say how engravers place a beam
against a line (sit / straddle / hang), which decides the overlap and one-vs-two cases above.

## Not verified
No pipeline run (costs by verdicts, not counterfactual); kinds are box-overlap guesses (some Brahms sharps filed as flats); the 0.4 sp bare cut and
3 sp window are ours; 4 pages only.

## ROADMAP 2.433 -- S1 the staff line claims its ink first; S2 beams read from the raw page (STAGED GATHER, both built OFF)

Branch `lane-2.433`, read on main a22bb5562 (2.423, 2.428 ON; Sean's 12-11 beam-on-a-line ruling). Page read `out/lane-report/2433/` (OFF vs S1+S2,
Litolff 4, 10 + Brahms 4, 5, `--from gather`, 20261210-night, tree 01be57752).

**Built.** S1 `staff_line_claim.py` (`OMR_STAFF_LINE_CLAIM`): first in `CLAIM_ORDER`, called before the barline claim; per line its path at every x on the
raw render (seeded from the cells' own fits; 2.430's model, vectorised, 0.5 s a page), ONE thickness per line (the bare columns' median; a second pass
caps "bare" at that thickness +1 px each side -- Brahms 0.4 sp is 11 px, the line 6), the claim = columns whose run lies within the line's rows +-1 px.
Files `Q.STAFF_LINE_CLAIM` per staff (path RLE + claimed intervals; the pixels re-derive exactly from the row and the render). S2 (`OMR_BEAMS_FROM_THE_RAW_PAGE`,
needs S1): in the lines' rows the band ink is the render less the line claim (the canvas elsewhere, a carved barline stays out); nothing given back,
nothing taken out (Sean 12-11: overlap is both marks' and counts in the beam's thickness); `_thicker_than_line` reads the claim's rows; a read band files
`holds` + `ink_runs` on its `Q.PAGE_BEAM_INK` row (`beam_claim_mask`). Retired under S2: `staff_line_rows`, `restore_on_lines`, `staff_line_thickness`.

**Controls (real pixels, `test_staff_line_claim_2_433.py`, 76 pass).** bc1-5: the claim holds <= 2 px of a crossing mark's runs where the eraser takes
625-1839; bc3 (the tile Sean answered): S2 holds the line rows inside the beam as one run, today's path splits it. 2.419 (6) and 2.423 (14) controls read
identically with S2. Sean's 2.402 judged counts: never wrong, but the two beams that only TOUCH a line (L12 6/0/8/0/3 Sean "8th", 6/1/9/9) go read 1 ->
open 1-2 (line rows now in the thickness; never seen apart, 2.393).

**Page read: the gate FAILS on Litolff.** Litolff: notes -15 (14 beamed eighths -> unread), beams -18 ~7, flags +2 -1, values ~3 (4/1/2/4 two eighths
written quarters; 4/1/3/13 a 16th written an eighth), blue -9, red bars 0 -> 0, notes not written 618 -> 632. Brahms: notes -1, beams -1 ~1, red 0 -> 0.
Judged right->wrong 0 both plates (191 + 178 tiles; none of the changed places judged). The print (A/tiles/sheet.png) shows the lost notes are real
beamed eighths whose beam lies ON or along a staff line (tiles 1, 3, 4, 5, 8, 12).
Stem-end readings changed: Litolff 507 ends, Brahms 565. Two causes: (1) THE RULING AS WE READ IT -- read 1 -> open 1-2 (L 81, B 199): a beam lying on a
line, its rows counted, reads thicker than one beam and is never seen apart; (2) NOT DIAGNOSED -- read >= 1 -> read 0 `no_band_at_tip` (L 80: 42 one-beam,
30 two, 8 three) and band_joins_one_stem shifts (B 144): the band ink in the lines' rows differs from the eraser-plus-restore band (one Litolff p4 case
reproduced without claims: OFF's restore put line rows into the band beside a 6 px beam; S2's band there is the beam alone, read no beam).

**Cause and lesson.** The eraser was not only a cost: `restore_on_lines` encoded a thickness decision (line out where a whole beam is left) that the
reader's one-vs-two rule leans on. Counting overlap rows in the beam (Sean's ruling, our reading) moves every beam lying along a line across the
one-vs-two boundary on Litolff, where beams sit on lines. A control set of 2.402/2.419/2.423 crops (two of which changed) did not predict a page loss of 14.

**Open question (for the manager / Sean, not asked).** Sean: "any ink that overlaps belongs to both but is necesarry for the beam". Does the line's ink
count in a beam's thickness only where the beam NEEDS it (thinner than a beam without it, 2.419's case), or always? "Always" (built) costs 14 Litolff
eighths on 2 pages; "where needed" is today's take-out. Tile: `out/lane-report/2433/A/tiles/tile_04.png`.

Not verified: S1 alone (rows only, nothing reads them; obs ids shift uniformly); cause (2) beyond one case; the full frozen sample.

## ROADMAP 2.433 r2 -- the 80 `no_band_at_tip`, and the line in a beam's thickness only where the beam needs it (STAGED GATHER, built OFF)

Branch `lane-2.433`, merged origin/main 178fa9d51 (Sean's 12-11 beam-thickness ruling: *"Whichever gets us more right answers"*).

**Cause of r1's ~80 (diagnosed off a dump of the beam reader's own inputs, `dev`-style replay, no page read).** A Litolff p4+p10 gather (S1 on) dumped
every input `gather_beam_ink` takes (canvas, render, earlier claims, S1 lines, stem ends, head boxes); the reader was replayed offline OFF / r1 / r2.
r1's population reproduces exactly: 80 ends OFF read >= 1 beam that S2 reads `no_band_at_tip`. They are NOT losses: of all 163 ends OFF read a beam
at (incl. narrowed) that S2 reads clean, OFF's band at the tip lies on the eraser's line rows in 147, and 112 stand at a notehead box (the stem's foot).
On the print, 12 drawn at random (seed 2433) of the 80: 12/12 show NO beam at that stem end -- OFF read the staff line itself (the row the eraser left,
or the rows `restore_on_lines` gave back, joined to heads into a long run touching two stems) as a beam; 4 of the 12 are the upright of a treble clef.
S1 claims the line, so S2 sees paper. Lesson: a reading that changes against OFF is not a loss until the print says so; r1 counted OFF as truth.
(Tried and dropped: a give-back of the eraser's cut beyond S1's rows and a narrower rule for the earlier claims' share of the line rows -- built on
one example that the print then showed is a notehead on a line, not a beam.)

**Built (r2).** Sub-switch `OMR_BEAM_LINE_ONLY_WHERE_NEEDED`, read only under S2 (S2 OFF): unset = ON (r2), 0 = r1. The overlapping rows stay both
marks' -- the beam's claim (`band_ink_runs`, from `Page.band_whole`) holds them -- but count in the beam's THICKNESS only where the beam without them is
thinner than one beam: today's take-out rule (`line_out_where_not_needed`, factored out of `restore_on_lines`, unchanged OFF) on S1's rows.
Controls: Sean's two judged "8th" beams that touch a line (L12 6/0/8/0/3, 6/1/9/9) read 1 on r2, open 1-2 on r1 (the control fails on r1);
bc1-5, 2.419, 2.423 and every judged 2.402 count as before. Offline on L p4+p10: ends changed vs OFF r1 507, r2 306; "read 1 -> open 1-2 or more"
fall from 89 (r1) to 7 (r2).

**Page read r2 (tree b94da20dd, `--from gather`, L4,10 B4,5, S1+S2 with r2 vs OFF; `out/lane-report/2433r2/`).** Litolff: notes -2, beams -5 ~1,
flags +2 -1, values ~2, blue -2, red bars 0 -> 0, notes not written 618 -> 619. Brahms: notes +1, red 0 -> 0, not written 1014 -> 1013. Judged
right->wrong 0 both plates (191 + 178 tiles; judged score totals identical OFF/ON). No OCR failure. r1 on the same pages: Litolff notes -15, beams -18 ~7.
On the print (all 18 changed places, 3 bars -- fewer than 12 exist; `print/`): L4 4/1/2/4 a beamed chord (beam along a staff line) written a quarter
-- WRONG (r1 also); L4 4/1/3/13 three eighths under one beam, the middle one unread and the last given a flag -- WRONG (r1 also changed this bar);
B4 4/1/13/8 a stemmed black head with no flag or beam, OFF unread, r2 writes a quarter -- RIGHT. So r2 keeps r1's 14 real eighths and wins over r1;
against OFF it is 1 right, 2 bars wrong. r1's 80 corrected ends do not reach the file (OFF's false beam at a stem's foot writes nothing).
Not diagnosed: why the two Litolff bars still move (at 4/1/3/13 r2 reads the head end of two stems `narrowed 0-1 doubt` where OFF read 1).

## ROADMAP 2.433 r3 -- the two Litolff bars r2 still gets wrong: the stem's reading is asked at another mark's end (STAGED ADJUDICATE join; nothing built)

Branch `lane-2.433`, merged origin/main 41b627028 (2.437, 2.438 ON); re-adjudicated on the merged tree, both bars read as on r2 (2.437 does not touch them). Diagnosed off a dump of `gather_beam_ink`'s inputs (one Litolff p4 gather, S1+S2 on; replayed OFF / r1 / r2 offline,
reproducing the record's readings exactly) and r2's records (`out/lane-report/2433r2/A/work`). No code changed.

**Cause (both bars, one mechanism; not in `beam_ink`, not S1/S2).** ADJUDICATE's stem chain (`beam_strokes._chain`, 2.318) runs a stem past its own
beam into another mark's stroke, and the chained stem takes the FAR piece's identity -- with it the far piece's page reading (`join_count` reads
`by_o[stem.ordinal].page_beam`, 2.402). The page reading is then asked where the stem does not end:
- 4/1/2/4 (chord 1, stem down; the beam lies along staff 2's bottom line, cell stroke 9, read 1 by the cell): the stem stroke (375008) runs through the
  beam 1.6 sp into slanted strokes below the staff, and the chain steps on to 375011 (0.6 sp thick, 76 deg) whose bottom end is 2.4 sp past the beam
  (page y 2576). OFF walked from there to y 2649 and read STAFF 3's bottom line as a beam (band 1482, 9 px: the eraser's restore) -- right by accident;
  r2 (S1 claims that line) reads no beam there -> quarter.
- 4/1/3/13 (notes 1 and 2 of three beamed eighths, stems up; this beam stands in the gap, not on a line): the chain crosses the 3 px between this beam's
  top edge (y 2535) and staff 2's beam hanging from its bottom line (y 2521-2534) to a 0.8 sp piece of THAT beam (375035, 375029), and reads its top end.
  There r2 reads two beams stacked (staff 2's + this one: right for that place); OFF read nothing at note 2 (the eraser took staff 2's line and the
  beam's top rows with it) -> eighth by accident, and read 2 at note 1 -> a 16th, wrong in BOTH arms. r2's 2 at note 2 against the down stem's 1 ->
  `beams_ambiguous` -> unread; the last note then loses its beam partner and is written with a flag (downstream).
- The head-end readings the brief names (`narrowed 0-1 doubt` at the bottom of stems 375028/375034, OFF 1) are the FEET of up-stems: the join reads
  the tip end only; they decide nothing. (OFF's 1 there is the staff line through the heads, restored into the band.)
At the stems' own tips my reader reads the print in every arm: 375034 top read 1, 375028 top read 1 (4/1/3/13); 375008 bottom open 1-2 (4/1/2/4: the
stroke runs past the beam into the slanted marks, so a scrap below it is in the stack -- unread, not wrong).

**What it teaches.** Not the beams-along-a-line case r2 handles, and not a line through a head: a stem's reading is only as good as the place it is
asked. r2 read both places right; OFF was right at both bars by two OLD line faults (a staff line read as a beam; a beam along a line lost to the
eraser), so "r2 vs OFF" counted luck as truth again (r2's own lesson, one level down: the join, not the reader). Process: when a reading changes, check
WHERE it was read before asking whether it is right.

**Size.** On the 4 read pages, stem readings the join takes from a chained stem: Litolff 37 of 1,431, Brahms 3 of 1,580; r2's only file changes at
chained stems are these 2 bars (3 note-stems); its 11 + 8 changed readings at unchained stems change nothing in the file. Whole movement (20261210-night,
OFF): Litolff 164 of 9,991 joined readings come from a chained stem, 29 of them disagree with the cell's own count (examples 2/0/2/5, 4/0/2/0, 4/0/4/11,
6/1/8/11, 7/0/10/4, 7/1/1/7). Brahms whole movement not measured (2.4 GB record).

**Not fixed (brief: the cause is not in this lane's reader).** The fix belongs where the chain is made (`beam_strokes._chain`, no live lane): a stem
ends at its beam (page-facts; 2.407 r4 reads it so on one stroke) -- the chain never steps past the outer edge of a beam the stem's ink meets, OR the
chained stem carries the page reading of the piece that meets its beam, never the far piece's. A scratch prototype (re-adjudicating the p4 record with the join
taking the reading of the innermost chain piece whose tip carries a beam) reads 4/1/3/13 as the print (three eighths, one beam -- fixing OFF's wrong
16th too); it found the pieces BY BOX inside the stem's box (against Sean's 11-18 ink rule), missed 4/1/2/4 (the stem box is trimmed at the tip) and
moved another chord there to unread: dropped, kept in no code. Read at the stem's own piece, 4/1/2/4 chord 1 would be open 1-2 (unread, not wrong). Needs its own ROADMAP row; r2 (S1+S2, sub-switch) unchanged, still built OFF.
