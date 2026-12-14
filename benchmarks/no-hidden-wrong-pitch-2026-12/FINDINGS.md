# 2.486 — no hidden wrong pitch: a cross-staff contradiction is written as doubt. BUILT OFF (`OMR_CROSS_STAFF_LETTER_DOUBT`).
Landing test PASSES on Litolff; on Brahms it raises real false alarms. A CONVENTION NOT YET PUT TO SEAN: not landed.

Manager-written from the lane's two reports of 2026-12-14. Branch `lane-2.486` 50d05c5b9. STAGED EXPORT pass
(`tools/omr/staged/cross_staff_letters.py`, hooked in `export.to_musicxml`); LilyPond does not show this blue. Manager checked: the
branch's file list, the flag's default (allow-list, OFF), its test file (8 passed).

## Cause, and the lesson
Of the 42 hidden wrong pitches on Litolff p2 + p3 (12-13 night), 7 are the scorer's (a chord with one member unwritten pairs the
truth note with the other; one is a rest). Of the 35 real: 17 are a printed natural or flat never bound to its note (about 13 of
the signs never boxed by the detector), 18 a note one or more steps off. For almost all the record holds NO sign of doubt: small
residual, one box, nothing disagreeing.
**Lesson: the second witness for a pitch is the rest of the orchestra at the same instant, not more measurements of the same ink.**

## Step 0: no signal in the record separates them (hidden wrong marked / plain right marked, of 35 / 686)
box residual >= 0.25: 12 / 145 · detector confidence < 0.5: 19 / 187 · head ink in more than one piece: 16 / 287 · stacked-head
fit disagrees with the box: 14 / 171 · head clipped by a stack: 10 / 60 · unbound accidental box beside the head: 5 / 15 ·
ANOTHER STAFF SOUNDS THE SAME LETTER WITH A DIFFERENT ACCIDENTAL AND THIS NOTE HAS NO SIGN READ OF ITS OWN: 16 / 0 (after leaving
out staves that print no key signature: the first version turned 19 right trumpet and timpani notes blue).

## The rule built (ours; CONVENTION ASSUMED, NOT CONFIRMED)
Instruments sounding the same letter at the same moment sound it with the same accidental. Where two staves overlapping in time
disagree, a note whose own accidental was not read on the page (key signature only, or nothing) is written BLUE with both
spellings as candidates. NEVER: a pitch moved; a note whose own sign was read or carried in its bar; a staff with no key signature
in a keyed movement; a horn, trumpet or timpani in a keyless one; a not-printed unison copy.
WHAT WOULD FALSIFY IT: music where two parts really sound different accidentals on one letter at once -- found (below).

## Measured (re-adjudicated night slices, OFF and ON from one run; no gather)
Litolff p2 + p3: 16 of the 35 turn blue (14 accidentals, 2 step errors); 1 right pitch turns blue (Bassoons B2, p3 bar 50, against
the Violin I's misread B-flat). 0 pitch, duration or glyph differences OFF vs ON anywhere. `bar_truth` OFF -> ON: right->wrong 0,
unwritten->wrong 0. Judged right->wrong: by construction only (a colour changes); `staged.judged` not run.
Blue added, frozen sample: Litolff 146 (p2 4, p4 44, p6 28, p8 14, p9 5, p10 25, p11 8, p16 18); Brahms 199 (p0 9, p4 27, p5 18,
p8 1, p12 31, p14 27, p19 74, p25 12).
BRAHMS, by the lane's look at 600 dpi crops of both staves (ours, not Sean's): p19, seeded 20 of 74 -- we misread one of the two
notes 11, a real clash 0, unclear 9; almost all a printed flat or natural beside the blue note that was never bound, or one
carried in its bar and not applied; the 74 are 9 instruments in a chromatic passage (bars 117-133), not one bad staff. p0 + p1,
all 13 -- misread 3, REAL CLASH 7 (the opening: violins and cellos rise C to C-sharp over the C pedal), unclear 3.
Where we misread: the blue note is the misread one in 13 of 14.
NARROWER VARIANT (the other staff's sign must be READ): Litolff p2 + p3 15 of 35 blue, 0 right turned blue; blue added Litolff
138, Brahms 140 (p19 51); it keeps 2 of the 7 opening false alarms.

## Where it goes
The doubt is a net. The cause under it is upstream: accidentals never read or never carried (2.495, both plates) and notes one
step off (2.494). Crops: `out/print/2486-cross-staff-letters/` in the lane's worktree (`sheet.png`, `seeded12/`, `brahms/`).
