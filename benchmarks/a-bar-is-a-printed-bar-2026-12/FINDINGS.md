# 2.446 — a bar is what the print numbers as a bar (STAGED; GATHER + ADJUDICATE)

Built OFF on `lane-2.446` 1fec64c40. Written by the manager from the lane's report (hook refused the lane's write).
Census scripts and the page-read sample are in this directory.

## Cause
- **Brahms m40 (p3 s0):** a start-repeat's thick and thin strokes are 17 px (0.61 sp) apart. The barline pass keeps one stroke per staff
  (thick on some staves, thin on others) and joins staves' strokes into one column only within a FIXED 12 px: 0.44 sp on Brahms, 0.76 sp
  on Litolff. So on Brahms the sign became two barlines with a 0.6 sp sliver bar; on Litolff signs always joined (why Litolff has none).
- **Brahms m216 (p11 s1):** the 2.47b vote on the slot after the last barline asks that EVERY box on a staff be clef/key/meter; the
  detector also boxes staff, tie and beam ends and naturals there, so only 1 of 14 staves voted "no bar".
- **Process lesson:** a pixel constant not in staff spaces is a rule for one publisher. A sign is found by its own ink, not by how votes
  fall; a vote over boxes asks about the music (is there a note or rest), not about every box.

## Census (whole movements)
Litolff 502 cells, none narrower than 4.13 sp. Brahms: the only false bars are m40 and m216 (the cautionary 9/8 on p0 s0 already demoted).
Gaps: inside a real double barline / repeat sign 0.38-0.76 sp; barline to the next note's stem 0.95-1.43 sp; narrowest real bar 4.13 sp
(L), 6.87 sp (B). Cut 0.85 sp; paper between a real sign's strokes at most 0.33 ink vs cut 0.5. No mark printed between two strokes that
close exists on either plate, so that side of the cut is OUR reading, not confirmed. Over every barline pair in both movements the join
fires once (B p3 s0) and the new vote once (B p11 s1).

## Fix (both OFF; flags-doc rows)
- `OMR_ONE_SIGN_ONE_BARLINE` (GATHER, shared barline pass `measure_extractor.py`, STAGED only): two strokes side by side with paper
  between are one barline.
- `OMR_SIGNATURE_SLOT_IS_NO_BAR` (ADJUDICATE, `structure.py`): a staff's slot after the last barline votes "no bar" when it holds a
  clef/key/meter box and no note or rest box.
Real-pixel controls fail OFF / pass ON; real double barlines (incl. final), barline+stem and the narrowest real bars unchanged. 433 tests
across 31 files pass.

## Page read (Brahms p3, p11; Litolff p5; fresh gather both arms, 76 min)
- Litolff: nothing changed; red 22 -> 22.
- Brahms: exactly the two false bars leave, on all 14 parts (51 -> 49 bars on these pages); both were red; red 21 -> 19; a spurious eighth
  rest in the key-change slot gone.
- One other bar moved: Fl. 2 m40 (cell edge 5 px): ON gains D6 dotted quarter + C6 16th (printed), loses the F#5 dotted half (printed);
  neither arm has both voices.
- Dynamics/words/wedges churn in the lane report is renumbering (directions keyed by bar number); a bar-by-bar MusicXML compare shows no
  other bar differs.
- Judged right->wrong 0 (173 L, 212 B tiles).
- Bar numbers vs print (computed from the night export): Brahms 1 agree / 31 disagree -> 32 / 0; Litolff 27 / 0 unchanged.

## Re-keying and landing cost
ADJUDICATE fix moves no cell. GATHER fix shifts Brahms p3 s0 cells 3+ down by one; Brahms judged tiles there sit in cells 0-1. Older
doc-less tiles keyed to p3 s0 cells 2+ (2.71, 2.78, 2.105 reviews) carry a page box: place-matching fine, key-only matching would be one
cell off; nothing rewritten. Landing needs a master cell-map rebuild: with it ON only Brahms p3 moves (141 cell rows).
Not done: `docs/data-flow.md` not regenerated.
