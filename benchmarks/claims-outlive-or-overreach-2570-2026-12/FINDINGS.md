# 2.570 -- claims that outlive their mark, and claims wider than the mark's ink (2026-12-16, Sonnet; STAGED GATHER / claim order; a count, nothing built)

Filed by the manager from the lane's report. Scripts and crops: `origin/lane-2.570`. NOT A LANE: about 22 real
unwritten notes on the two movements, on the brief's stop line of 25.

Data: lane 2.564's per-page row slices (verdicts, observations, abstentions) of the two 20261216-night records. The
look is the lane's own at 600 dpi, not Sean's.

## Cause and process lesson
The cost is mostly OVERREACH (a mark's claim reaches a note's stem), not claims outliving a refused mark. Of the real
notes held back through a claimed stem, 3 trace to a claim whose claimer was later refused and 18 to a claimer that
stands but is not the note's own; 13 of the 18 are accidental claims. Refused boxes do hold ink (4.0% of Litolff
box-claimed strokes, 3.6% of Brahms), but it is nearly all junk.
LESSON. The stroke-owner verdict is filed once per cell, before the box-refusal rules, and never re-filed, so an early
guess about whose ink it is survives its own refusal. An accidental's shape test (`acc_stem`, any vertical stroke up
to 3.7 sp) cannot tell its own stem from a note's.

## How claims work (STAGED)
GATHER files page-wide AREA rectangles (`Q.CLAIMED_AREA`), detector boxes with the strokes they cover
(`Q.GLYPH_STROKES`, 0.5 of a stroke's ink), and page-ink claims (page heads, accidental ink, arc and hairpin traces).
A claim is a rectangle, a list of stroke ids or a page-ink component, never a mask. `adjudicate_stroke_owner` settles
it once per cell before `glyph_owner` and the precision rules: an area owns every stroke whose centre it holds (no
shape test); a box owns strokes its family's shape fits (`clear`/`could`), plus "attached" strokes (partly inside, at
least 0.15 share, touching two or more owned strokes). Readers: the stem and beam views mask owned and contested
strokes; `claimed_by` and `ink_owner` refuse other boxes as `claimed_by:<kind>`; duration reads claimed ink at a tip
as open. The precision rules that later refuse a box never hand its strokes back.

## Count A -- a claim outlives its mark
Strokes whose owners are ALL boxes later refused (not copies; no standing co-owner, no area): Litolff 1,186 strokes /
505 sp2 (head 590, ledger-inside-staff 196, rest 116, mark 103, accidental 102, arc-on-staff-line 62); Brahms 3,136
strokes / 4,539 sp2 (arc-on-staff-line 1,454 strokes / 4,016 sp2; head 1,043; rest 328; accidental 185). Junk by
nature: staff-line arcs and ledger "inside the staff".
Turned away: heads refused `claimed_by:<box kind>` whose claimer is refused, no written twin within 0.9 sp: Litolff
20, Brahms 21. Notes held for value whose joined stem is a refused box's stroke: Litolff 2, Brahms 1 (rest).
Sample (seed 2570, 12): the 3 held notes are real (Brahms p1 Timpani eighth is one); heads 1 of 9 real; in 7 of 9 the
head box sits on a real rest that is itself unwritten, which is the rest's own refusal, not claim cost.
Real, written by no route: about 3 notes + about 4 heads (range 0 to 9).

## Count B -- a claim wider than the mark's ink
A standing note's joined stem held by another mark: Litolff 58 notes (15 held for value), Brahms 9 (4 held). Held
notes by claimer (18): accidental 5, page accidental ink 8, word 2, barline 1, dynamic 1, another head 1.
Sample (4 held notes): 3 real, 1 unclear. Heads refused `claimed_by` a standing mark (538): 0 real of 8, and 0 of the
5 on his pages; the upper bound is about 20%, so these are not excluded.
Real, not written: 13 to 18 notes.

## Total and the change
About 22 real unwritten notes (21 to 26). If ever built: "an accidental (and the page accidental-ink claim) claims
only its own ink" (13 of 21), at ADJUDICATE `adjudicate_stroke_owner`; second, "a box that is not a rest gives its ink
back" (3 notes), needing a re-file after the refusal. Owning rules: the 2.205 claim order, Sean 2026-10-22
(accidental one family), CLAUDE.md section 4 on joining by ink. It overlaps 2.568's stem pair.
A SIDE FINDING NOT FOLLOWED: in 7 of 9 sampled refused heads the head box sits on a real rest that is itself not
written.

## Not run
Gather, OCR, project loader, pytest, `judged_claims`. Truth matched per bar, not beat. Area-claim refusals (about
2,190 on Litolff) untouched. Whether lifting a claim makes the held lengths right was not tested.
