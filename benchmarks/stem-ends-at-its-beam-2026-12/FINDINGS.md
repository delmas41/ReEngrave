# 2.442 — a stem ends at its own beam (STAGED ADJUDICATE)

Built OFF behind `OMR_STEM_ENDS_AT_ITS_OWN_BEAM`. Written by the manager from the lane's report (the hook refused the
lane's own write). Branch `lane-2.442` at bd267efa0. Print crops `out/print/2442/` on the branch.

## Cause

The stem chain (`beam_strokes._chain`, 2.318) joins the next upright piece in the same column within 0.6 sp and never
asks what the stem has already met. A stem that reached its own beam stepped across a thin strip of PAPER past the beam's
outer edge into whatever stood in line (the next staff's stem, the upright of an `f` or `più`, another staff's beam); the
chained stem took the far piece's identity and `join_count` (2.402) read the beam count at the far end. Smaller form: where
the count had already cut the stem at its beam (an `ff` merged below), the join still read the page at the uncut end,
inside the letter. Found by 2.433 r3 (Litolff p4 4/1/2/4, 4/1/3/13).

**Process lesson:** a joining step must ask what lies between two pieces (ink or paper) and what the stem has already
met, not only how far apart they are.

## Size (20261210-night whole records)

Page joins read from a chained or cut stem: Litolff 166 of 9,991 (29 disagree with the cell's own count); Brahms 73 of
17,112 (13 disagree). All 140 chain steps on 188 heads (Litolff p2,4,6,7,8,9,10,12,15,16; Brahms p2,5,10,12,17,18,26),
classified by what the raw page shows between the pieces:

| between the pieces | Litolff | Brahms | fate |
|---|---|---|---|
| ink (crossing stroke, chord's heads, staff line) | 89 | 18 | the chain's job, left alone |
| paper, past the stem's own one-beam-thick beam | 11 | 0 | built |
| join reading a cut stem inside a letter | 5 | 0 | built |
| paper, from a free end or flag, no beam | 9 | 10 | NOT built: needs the gap's raw ink filed at GATHER (cell stroke views cannot tell an erased staff line from paper); all 13 Brahms disagreements are this kind |

## Rule

A stem runs from its head to its beam and stops at the beam's outer edge; an upright beyond it is another mark's unless
its own ink meets that same beam. Where the count cut the stem at its own beam, the reading past the tip is set aside.
Joining by the strokes' own ink touches, never by box (Sean 11-18). A beam here is a stroke one beam thick; thicker
slabs (a chord's row of heads) are still passed through. Never: a cut at a short slab (Litolff p4 0/2/0, 0/4/11, half
notes: the page's 0 stands). Code: `_chain_members`, `_beams_the_piece_meets`, `_past_its_beam`, `one_beam_shaped`
(`beam_strokes.py`); `join_count`, `read_at_its_tip`, `ends_at_its_own_beam` (`beam_ink.py`).

Controls (`test_stem_ends_at_its_beam_2_442.py`, real stroke rows of 12 heads): 5 heads wrong OFF, one beam ON
(Litolff 4/1/3/13, 12/1/2/9, 7/0/1/4, 7/1/1/7, 2/0/2/5); 7 never-heads unchanged (half notes, a chord stem through a row of
heads, flagged stems on both plates). 16 pass; 280 neighbouring beam tests pass. Not covered by a real control: a piece
beyond a one-beam stroke that meets that beam (none among the 140).

## Page read (`--from adjudicate`, Litolff 4,7,12 + Brahms 18)

- Litolff: 12 values quarter -> eighth (p7 0/1/4, 0/10/4, 1/1/7; p12 1/2/9, 1/2/10), every changed bar checked on the print
  (a rest or flagged eighth, then three beamed eighths). Beams +9 -1, flags +7 -4. Red bars 71 -> 66. p12 1/2/10 gains 6
  blue marks: its first eighth is still unwritten, so the bar is honestly GUESSED (OFF had a quarter at the wrong onset).
- p4: 4/1/2/4 reads 1 both ways (as the print); 4/1/3/13 narrowed -> 1, the file already right, so p4's file is unchanged.
- Brahms 18: nothing changed (1 of 1,725 verdicts off the record in both arms: the tree moved, not the flag).
- Judged right->wrong 0, unwritten->wrong 0, both plates. No OCR failure. No question for Sean arose.

## Not done

- 2.433 r2 on top of this on p4: needs a gather (its flags act at GATHER); not run.
- The free-end / flag case (19 steps) needs GATHER to file the gap's raw ink.
