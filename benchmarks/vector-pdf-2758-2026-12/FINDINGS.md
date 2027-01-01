# 2.758 — a computer-made PDF is read from its own shapes

**Cause.** A PDF exported from Finale was being turned into a picture and read like a scan, although it holds every note
as a music-font character and every stem, beam, ledger line, barline and staff line as an exact drawn shape.

**What it does.** `tools/omr/vectorpdf`: `glyphs` names a character by its OUTLINE and ink area (never its code: `!` is
a whole rest, a 16th rest or a tremolo slash depending on the file); `page` finds staves and lines; `music` joins heads
to the stems they touch, counts beams and flags, reads pitch, places voices; `marks` binds curves, dynamics, words;
`score` parts movements; `musicxml` writes; `route` decides. The bar sum and the other staves only check or place.

CONVENTION ASSUMED: a dynamic up to 0.65 of the way down a gap belongs to the staff above, past it to the one below; near
the middle (0.5-0.8) never to a staff with no note there when the other has one. WHAT WOULD FALSIFY IT: a dynamic past 0.65
printed for the staff above. NOT CONFIRMED by Sean. The second half was added after looking at the marks between 0.60 and
0.76 in Mozart 39 (both editions) and 40: it moves 2 of 2,789 in four scores, both Mozart 40 (pages 33, 51), both to the only
staff with a note. Tried and dropped: "the nearer note owns it", which moved 36, of which 34 sat under their own staff.

## Measured 2026-12-31 (staff-bars)

| score | read | second voice's rests unprinted | blue | red |
|---|---|---|---|---|
| Mozart 39, Gory (IMSLP 25865) | 7634 | 84 | 0 | 0 |
| Mozart 39, Babcock (946326) | 8438 | 66 | 18 | 0 |
| Mozart 40, Gory (25866) | 8539 | 262 | 0 | 28 |
| Mozart 29, Gory (25855) | 3282 | 68 | 0 | 46 |
| Mozart 32, Gory (25858) | 2917 | 85 | 0 | 12 |

"Read" means the written values fill the bar and the onsets agree with the other staves. It is OUR check, not truth.

**Evidence from outside.** (1) Babcock prints bar numbers: all 189 in movements 1-3 equal our count; in the finale the
only 4 that differ are the second half of split bar 104, which we label 104b. (2) Gory and Babcock were entered by
different people: of 7,718 staff-bars compared by onset, length and sounding pitch, 7,203 (93.3%) are identical. Of the 515
others, 269 sound the same and are written differently, 81 differ only in a doubled unison, 33 are silent in one edition.
The remaining 132 (other notes 46, more notes 34, octave 34, lengths 18) were ALL looked at beside both prints (the agent's
look): Gory is read as printed in every one; Babcock is wrong in one, a tie drawn like a slur (Andante bassoon 94, F sharp
read F). The 269, 81 and 33 were not looked at. Slurs, dynamics and words were not compared.

**Two wrong readings that had passed as "read", found by that look.** An earlier look at 20 bars had found none. Both are
fixed, with tests. (a) An accidental after a barline on ONE staff was taken for a key change and held to the end of the line:
32 staff-bars in Gory 39, 48 in Babcock, 58 in Gory 40. Both editions of 39 went wrong in some of the SAME bars, so the
comparison alone hid those. Now a change inside a line needs every staff that has a key signature to print it; the signs of
a key stand within 2 spaces of each other (measured 0.96-1.30; the strays 3.5 or more) and line up down the page (3,991 of
3,991 at 0.0 spaces; the one stray 4.5). (b) In tight notes a head touched the next note's stem and was written twice: one bar
in Gory 39 (Andante, violin I, 104), 22 in Babcock. Now a stem rises from the right side and falls from the left.

The bar sum saw neither: "read" says the values fill the bar, not that the pitches are right.

**Against the Dover (a scan; the agent's look).** Sean 2026-12-31: *"follow the Dover where they differ"*. All 165 staff-bars
where the two editions differ in notes, octave, length or silence were looked at in the Dover: Gory agrees with it in 143; 22
were changed in the delivered score, not in the reader. 48 staff-bars drawn at random from those not in dispute all
matched. The rest, and slurs, dynamics and dots, were not compared.

**Three more faults of ours, found on the finished page.** (a) A curve between two pitches on one line of the staff (C to C
flat, F sharp to F) was written as a tie: seven in Gory 39. It is a slur; the C flat is now checked after all accidentals
are known. (b) A trill line that runs over a line end was cut in two and the second half never ended, so a dashed line ran
on for pages: three trills. (c) LilyPond stops a trill line where its last note starts; it now runs to that note's end.

**One more, found while laying the score out like the Dover.** Dynamics close together were run into one mark ("mfpp", "pff",
"fsf"): 16 in the minuet, and one place each in movements I and IV. Letters are one mark only when side by side on one line; and one
glyph was misnamed (it is *mf*, not *mfp*). No note changed.

**Routing.** Over the 1,158 PDFs in `library/editions`: 1,065 scans, silent, old way; 73 computer-made in a font we do
not know, old way, said so; 3 others refused with a reason; 17 taken. About 0.01 s for a scan, 0.3 s for a made PDF.

## Known limits

- Red bars in 29, 32 and 40: two voices a second apart on one stem, two whole notes side by side.
- Piano concertos: a cadenza line with no barlines is NOT written; the command says which pages. Cross-staff beams untested.
- Music fonts other than Maestro and Engraver (LilyPond, Sibelius, MuseScore) go to the picture reader.
- Hairpins and the slash of a grace note are not read. None of the hairpin kind was seen in Mozart 39.
- Mozart 39: 3 slurs not written (PDF pages 60, 68, 79; the first is a speck in the source).
- The web app does not call this reader; its review and export need a staged record.

**Process lesson.** Ask what the file already knows before recognising anything.
