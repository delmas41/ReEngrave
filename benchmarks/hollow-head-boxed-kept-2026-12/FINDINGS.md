# 2.441 — a hollow head the detector boxed is kept (STAGED ADJUDICATE)

Built OFF behind `OMR_TWO_HEADS_ON_ONE_STEM`. Written by the manager from the lane's report (the hook refused the
lane's own write). Branch `lane-2.441` at 44ae085bf, origin/main 41b627028 (2.437, 2.438 ON) merged.

## Cause

`notehead_precision._stacked_head_duplicate_refusal`: two heads on one stem a step or more apart were treated as one
head, and the box with less ink refused `stacked_head_duplicate`, whenever either box was taller than 1.6 sp -- a cap
measured on black heads. Hollow heads' boxes run taller: 12% of the night record's half-note boxes are over 1.6 sp,
against 1.4% of quarters. So the second half note of an octave or fifth on one stem was thrown away.
Whole Litolff movement: 20 such refusals, 19 real heads on the print (the lane's crop look). Brahms: 1.

**Process lesson:** a cut measured on one population (black heads) was used as a gate on another (hollow heads)
without re-measuring it -- rule 7's "a rate from another population is not a rate on ours", applied to a size cut.

## Fix

Two heads a step apart on one stem, each boxed no taller than two heads (2.2 sp), are two notes. Boxes over a head and
its stem, and slivers narrower than a head, compete as before. Both sides of 2.2 sp measured on every such refusal in
both records: real second heads 1.27-2.05 sp (20); boxes over head+stem 2.48-4.56 sp (44, all still refused).
Controls from real night-record rows: four fail OFF and pass ON (incl. Sean's tile 19, 9/0/3/5/9); four never-cases stay
refused; lifting the cap lets every never-case through. Tests: 8 new, plus judged 96 and stacked-head 64 pass.

## Counter fix (DECISIONS 2026-12-12: a lane that finds a counter misleads fixes it)

About 10 of Sean's 26 judged-wrong hollow tiles were scored by box id on a twin box refused while the note was written
half from the other box. `judged.duplicate_twins` now scores such a box on the note written from a twin covering the
same ink (at least half the smaller box inside the other). Night record: Litolff 10 wrong->right, 1 wrong->abstained;
Brahms 1 wrong->narrowed; right->wrong 0 both. A real second head a step away still scores wrong.

## Page read (`--from adjudicate`, 20261210-night)

- Litolff p4/9/14: notes +7, all real half notes on the print (lane's look); 9/0/3/13/1 Bb -> B natural, carried by the
  restored tie from a printed natural. Red bars 44 -> 44. Judged right->wrong 0, wrong->right 1. OFF reproduces the record.
- Brahms p8: file unchanged; its one case 8/1/5/6/5 is kept ON but neither it nor its stem mate is written in either arm
  (cause further down). Neither arm reproduces the record (2.437/2.438 landed after the night gather).
- No OCR needed. No question for Sean arose.

## Size against the theme, and what is left

Restores ~20 of ~60 real half notes lost on Litolff. Rest, largest first: far halves owned by another staff ~11;
stem-end boxes (2.438's area) ~11; EXPORT dropping halves already decided at 2 beats ~9-14; value from a black box class
~5 (slit 0.25-0.57 vs 0.21-0.33 for black heads -- no slit cut separates them; needs another witness); nearer staff ~3;
`head_ink` width cap 2.

**Whole notes** (Sean asked): none are printed in either movement (2/4 and 6/8), so lost whole notes are 0. Litolff's
Whole-class boxes are half heads, whole rests and clef pieces; on Brahms 3 dotted halves boxed Whole-class are written
"whole" -- the same "value from the box's class" item.

Files in this dir: `page_read_r1_litolff_brahms.report.txt`, `new_heads_r1.png`, `sample_r1.json`.
