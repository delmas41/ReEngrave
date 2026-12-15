# 2.546 -- THE SECOND LOOK AS REACH: what a union of two detector passes would add on Sean's three pages (STAGED GATHER; a measurement from 2.535's saved arms, no product code, no flag, no gather)

Branch `lane-2.546` (from origin/main 1faa462bd). Scripts and result tables under `benchmarks/second-look-reach-2546-2026-12/` (`data/*.json`). Inputs are 2.535's saved
records / MusicXML / symbols (READ ONLY): BASE, +1, -1, +2 px for Litolff p2,p3 and Brahms p1.

## Cause, and the process lesson (first)
CAUSE. A union of two detector passes would reach little of what the shifted read gets, because most of what the shifted read gets does not come from a box BASE lacks.
Of the 80 unwritten printed things the +1 read writes RIGHT, only 27 (xp1; 36 for -1, 32 for +2) have a box the +1 pass gained, of the thing's own kind, standing next to it. The rest came
from three other places: 13 by the +1 read DROPPING a box BASE held (a union keeps it); 26 with no box differing near them (the crop moving reached the ink readers); 6 of a kind
no detector box feeds (hairpin, word, slash). And the first loss in BASE of the notes and rests the +1 read gains was almost never a missing box: BASE had a head/rest box on the same
ink in 61 of 63 (xp1; 64 of 74 for -1, 66 of 72 for +2) and stopped later (a reader abstained or narrowed, or the head was written at another beat). "No box was drawn" (CLAUDE §7) is not what
holds back his unwritten notes. What it is: marginal boxes (median confidence 0.31, 78% under 0.40) that flicker around the 0.25 floor from one crop to the next, gained and lost in equal numbers.
LESSON (ours). "Written in some shifted arm" prices a union wrongly: it credits the union with everything a different crop delivers. Attribute each gain to a box before pricing a union.
And a ledger correction: 2.535's "213 of 300 written in some arm" counted 43 extras (not printed) as printed; the right figure is 170 of 311 (the 300 unread plus 11 printed things with no row in BASE);
the 148 right in some arm and the 80 right in +1 stand.

## Step 0 (what was read from the tree)
2.535's FINDINGS / items / analyze.py; ROADMAP 2.543, 2.546; DECISIONS 2026-12-15 (build the second look off); CLAUDE §7, rule 5, rule 6. Prior art that is already a second detector pass inside GATHER, STAGED:
`gather.py` rescue passes -- `yolo_rescue_lowconf` (floor 0.10, notehead/rest only, only in a bar with no head, only inside a stem/tie/accidental witness window, RESCUE_CONF_FLOOR), `yolo_rescue_stem_head`,
`yolo_detector_view`, `yolo_letter_look`, `yolo_rescue_wedge` (BASE holds 26 / 90 / 25 / 6 such boxes on Litolff p1-3). A union at GATHER would stand beside these ("no old reader beside the new one").

## 1. Box level, BASE against each shifted arm (both plates counted pages; boxes matched by place and overlap, never id; both boxes grown 1.5 px, IoU 0.3; staff/brace excluded)
Arm boxes with no same-class BASE box (xp1, Litolff / Brahms): same 4106 / 3507; other class on the same ink (a relabel: notehead black/half, accidental kinds) 201 / 163; inside a bigger BASE box 67 / 86; NEW (no BASE box on the ink) 397 / 304.
Symmetric: BASE boxes the arm lacks: new 432 / 286. So a pass gains about 8% new boxes and loses about the same number: flicker, not extra reach.
GAINED NEW boxes, xp1 both plates (663): ledger 224, notehead 144, tie/slur 84, arpeggiato 61, beam 40, rest 35, accidental 34, time-sig digit 10, articulation 8, flag 7, dynamic 6, dot 4, clef 4.
By confidence: 0.25-0.30 267, 0.30-0.40 261, 0.40-0.50 77, 0.50-0.70 47, 0.70+ 9. Median 0.30-0.33 in every arm (the BASE boxes the arm lost: median 0.31).
Relabel TWINS (the same ink under another class; a union would hold both): 363 in xp1 (notehead 129, accidental 57, tie/slur 43, beam 28 ...) -- a cost a +1 file never shows.
Unclaimed ink (BASE's own stroke_owner verdict per cell; a BASE stroke counts under a box when it overlaps >= 30% of the box; weak for ledger/arc/beam which are not plain strokes, so read the stroke-borne kinds):
  gained notehead (144): 118 on ink BASE ALREADY CLAIMED, 11 on unclaimed ink, 10 mixed, 5 no ink; gained rest (35): 20 claimed, 13 unclaimed; accidental (34): 4 claimed, 8 unclaimed, 21 no stroke under; dot 1/2/1.
  Control (BASE boxes the arm also holds): heads 1442 claimed / 109 unclaimed of 1944 -- so a gained head is on already-claimed ink about as often as any head is (the twin of a head BASE read), and only ~16% of gained core boxes
  (heads, rests, accidentals, dots, articulations: 36 of 225 in xp1) sit on ink BASE left unclaimed. CAUTION: 21 of 34 accidentals and 179 of 224 ledger lines have no stroke under them in BASE's strokes: this test cannot see them.
Same-box test controls that can fail: arm boxes displaced 40 px match BASE only 27% of the time (real 86%), and give 3111 / 1965 "new" against the real 397 / 304; BASE read twice (Litolff, 2.535) differs in 0 observations.

## 2. File level: the 311 printed things BASE leaves unwritten (300 unread + 11 with no row), per second pass
| arm | written | right | wrong | of the right: a gained box of its own kind near it (tight / wide) | gained by the arm DROPPING a BASE box | no box differs near it | no detector class |
|---|---|---|---|---|---|---|---|
| +1 | 94 | 80 | 14 | 27 / 35 | 13 | 26 | 6 |
| -1 | 114 | 97 | 17 | 36 / 47 | 15 | 25 (+1 unplaced) | 9 |
| +2 | 108 | 90 | 18 | 32 / 43 | 17 | 21 | 9 |
("tight" = a gained head/rest on the host, or a gained ledger / accidental / beam / flag / tie / dot / articulation within 1 staff space sideways and 2.5 up or down of it, or for slur/dynamic/fermata/clef/staccato/trill a gained box of that class in the cell; "wide" adds any other gained box in the window.)
By kind, tight, +1 (right gains / all right gains): value 11/31, tie 8/11, pitch 6/21, dynamic 1/2, slur 1/3, rest 0/3, fermata 0/3, hairpin 0/4, word 0/1, slash 0/1. The kinds a union feeds are the supporting boxes (beam/flag/dot behind a value, a tie, a ledger line or accidental behind a pitch); heads and rests, the hairpins and words, are not.
Where the cell holds only extra boxes (+1's boxes are a superset of BASE's: "SUBSET", the one place the union file is the +1 file up to the crop): 152 of 873 cells, 20 of the 311 things, +4 right gained, against 13 right turned wrong, 13 right lost to unwritten and 3 extras. 379 cells (43%) are MIXED (each pass has boxes the other lacks) and hold 246 of the 311: there the union is neither file and cannot be known without building it.

COST, +1 (all against what BASE wrote right, 3787 printed things):
- extras (written where his bar has nothing): +44 (Litolff 30, Brahms 14); 16 have a gained box near them (21 wide), 8 are blue in the +1 file.
- printed things written WRONG that BASE left unwritten: +14 (8 with a gained box near).
- BASE-right things turned wrong: 77 (31 with a gained box near, 43 wide); turned unwritten: 109 (40 near, 51 wide). BASE-wrong things the +1 read fixed: 36.
-1: extras 38, printed-wrong 17, right->wrong 65 (34 near), right->unwritten 103 (25 near). +2: extras 60, printed-wrong 18, right->wrong 72 (33 near), right->unwritten 127 (29 near).
The +1 file alone is a net loss (+80 right, +36 wrong fixed, against -77 turned wrong, -109 lost, +44 extras +14 wrong). A union keeps every BASE box, so it avoids the cost the +1 arm pays for DROPPING boxes (the "only lost near" 8-14 of the 65-77 right->wrong) and the cost the crop move puts on the ink readers (23 / 12 / 15 of the right->wrong have no box differing near them), and keeps the cost of every box it ADDS.

## 3. Where BASE first lost the note/rest things the +1 read gains (pitch / value / rest items; a note counts twice, its pitch and its value)
xp1 (63 located): no head/rest box on that ink in BASE 2; BASE wrote a host at that beat but not this one (written elsewhere) 25; box refused as not a notehead 5 (claimed_by / stem-end ink); box kept, a reader abstained or narrowed 20 (stem_value abstained: lone_head 9;
duration narrowed: flags/beams disagree 6; head_stem 3; duration abstained 2); no refusal on the box, dropped after gather or at export 11. -1: 10 / 32 / 2 / 15 / 15. +2: 6 / 34 / 0 / 20 / 12.
So at most 3-14% of the gained notes and rests are a missing box; a union cannot reach the other 86-97%.

## 4. Would LOWERING THE CONFIDENCE FLOOR give the same boxes? (the saved data cannot say for sure)
The records hold no box under 0.25 except the guided rescue rows (0.10-0.25, notehead/rest, bars with no head), so BASE's sub-floor boxes are not saved: that part CANNOT be known without a gather at a lower floor.
What the data does say. (a) Gained boxes sit near the floor: 87% (Litolff) / 76-81% (Brahms) under 0.45, median 0.31; the BASE boxes lost to the arm sit at the same place (median 0.31) -- floor crossings in both directions.
(b) A prediction that can fail: pass-to-pass confidence noise measured on pairs far from the floor (both >= 0.45: sigma 0.059-0.074) predicts 1454 arm boxes with a BASE twin under 0.25 over the six plate-arm pairs; observed arm boxes with no box of ANY class in BASE: 2323.
By band, predicted/observed: 0.25-0.30: 1059/901; 0.30-0.40: 386/922; 0.40-0.50: 8/302; 0.50+: 0/198. So the floor explains the lowest band (even over-explains it) and about 63% of the total; 500 of 2323 (22%) are at 0.40 or more where a floor crossing cannot be the cause (class competition between
neighbouring boxes, or the crop moving what the net sees). (c) Persistence: a box +1 gained is present in -1 22%, in +2 49-59%, in either 58-65% -- against 91-95% for a box BASE and +1 both hold: gained boxes are a sampling of a sea of marginal boxes, not a stable hidden set.
ANSWER: a lower floor would give most of the 0.25-0.40 gained boxes (about 78% of them) but not the 22% above; and it would give many boxes no pass ever drew (all of 0.10-0.25), which is a different, larger, unmeasured set. A union and a lower floor are NOT the same boxes; which is cheaper to read at is unknown.

## 5. Controls (each can fail)
- Gained boxes are not a random draw from the arm: share of gained-new boxes under 0.40 is 0.72-0.86 against shuffled-within-family 0.32-0.55 (max 0.63 of 1000): 0 of 1000 reach it, in all six plate-arm pairs.
- Displacement control (above): 40 px displaced boxes give "new" for 65% / 49% against the real 8%: the matching can say no.
- Right-rate of the gained things against truth swapped within a kind (1000 shuffles; +1, -1, +2): pitch 0.62-0.87 right against 0.06-0.09 shuffled (0 of 1000 reach); value 0.94-1.0 against 0.39-0.71 (0-3 of 1000); REST 0.8-1.0 against 0.50-0.68 shuffled, 38-370 of 1000 reach it: for rests the control cannot tell the reading from chance (the printed rest is nearly always a whole rest); TIE: every printed tie is "tied", so the control cannot fail and says nothing.
- BASE twice (Litolff): 0 differences, so the gains above are not run noise. Brahms BASE twice: not run.

## The three numbers (his three pages, 311 printed things unwritten, per one second pass added to BASE; ranges are the three shifted arms standing in for "the second pass")
1. RIGHT things a union could add: AT MOST 27-36 (tight; 35-47 wide), and nothing provable as a floor (lower bound 0: every one still has to be read by the later stages on its own evidence; 2.535's +1 file wrote 80-97). That is 9-12% of the 311.
2. WRONG things it would add: AT MOST 52-64 (tight; 70-79 wide), lower bound 0: printed-but-wrong 8-10, extras 9-21, right things turned wrong 31-34 (and 25-40 more right things turned unwritten, not counted as wrong). Not computable closer without building the union: the bar sum and the voice placing would see a different bar.
3. Share a marking rule (2.543: a pitch or rest resting on a box not seen again) would turn blue: of the right additions 15-33% (4 of 27, 12 of 36, 9 of 32); of the wrong additions 44-48% (25 of 55, 23 of 52, 31 of 64). Values, ties, slurs and marks are out of 2.543's scope, and they are 21 of the 27 right additions (+1: value 11, tie 8, slur 1, dynamic 1).

## Is this a lane? (ours; for the manager and Sean)
Not as stated. A union of two detector passes at GATHER would add at most about a tenth of the unwritten things, mostly values, ties and ledger/accidental support, while adding up to twice as many wrong things as right ones, and under half of the wrong would be blue under 2.543 (and a sixth to a third of the right). The first loss of his unwritten notes is mostly a reader that stopped on a head BASE did draw (reader_abstained 20, written elsewhere 25 of 63), and the gained heads sit on ink BASE had already claimed 82% of the time. Where reach exists it is narrow: the supporting boxes (ledger line, accidental, tie/slur end, beam/flag) near a bar whose head BASE read but could not place, and rests on unclaimed ink (13 of 35).
If anyone builds, build that narrow thing, at GATHER (the detector pass, fenced with 2.543), the way the 2.55 rescue already is: the same detector asked again, at a lower floor, on ONE cell, for the supporting classes only, only inside a witness window (a head BASE read, a stem end, a tie end), every gained box filed under its own reader name so it never enters as a DECIDED box. NEVER: over blank paper; on ink another reader has already claimed (82% of gained heads); a second box on a head BASE read (the relabel twins); in a way that changes a DECIDED reading (nothing is overturned, only GUESSED, blue); and no gained box is read as a head or rest at all. That is a second look as a guess-marker (2.543's half) plus guided support rescue, and the first measure is a lower-floor re-read of ONE cell on a copy, because the saved data cannot say what the lower floor gives.

## Not run / cannot be known
No gather, no page read, no OCR, no new flag. The union itself is not built: the later stages (bar sum, voices, ledger owner, tie pairing) read a different bar, so the numbers above are bounds from the +1/-1/+2 FILES, which carry the crop move too. BASE's sub-floor boxes are not saved. The 4-pass union (BASE + all three shifted arms) was not attributed (148 right in some arm stands as 2.535's figure). The attribution window (1 space sideways, 2.5 up/down; 6 to the right for ties) is ours. The ink test cannot see ledger lines, accidentals or arcs. Pitch and value of one note count as two things. Not traced: ties/slurs/marks' first loss reader by reader. No tiles to Sean (none needed; the 2.543 page is the question). Fast tier and `check` not run (no code changed). Commits end with the Sonnet 5.5 attribution line the harness gives; the common rules name another model.
