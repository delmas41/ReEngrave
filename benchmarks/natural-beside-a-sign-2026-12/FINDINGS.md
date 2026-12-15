# 2.473 — a natural beside another sign before a chord (STAGED ADJUDICATE `adjudicate_accidental_owner`; flag `OMR_SIGN_COLUMN`, OFF)

Manager-written from the lane report of 2026-12-13 (a hook refuses lane writes here). Branch `lane-2.473` 1297904ba (code fd5d2f1cc), not
landed. Truth: Sean's 12 tiles of 2026-12-13, *"all of those boxed notes are naturals"* (`benchmarks/brahms-pitch-moved-2026-12/answers.json`).

## Cause and lesson
- OURS: the sign readers and the owner rule treat joined ink as one mark (a sign plus a neighbouring sign, a barline or a dynamic), and
  the owner rule has no idea of a COLUMN of signs before a chord.
- **Lesson:** round 1 passed every control built from Sean's 12 and still moved 9 correct signs on the frozen sample. Controls built only
  from the failing cases cannot show what a fix breaks; checking EVERY change on the print caught it. Round 2 added three guards, each
  tested on the real rows.
- Manager: 5 of the 12 are GATHER losses where a sign's ink is joined to a barline or to a second sign -- the same upstream cause as
  2.472's clef (a barline's edge joined to the mark). Sized by 2.476 before any build.

## Sean's 12 (cause; where; now with the flag ON)
1. p4 b65 E5: never boxed, not claimed by `page_accidental_ink` (why: not diagnosed); GATHER; still blue Eb.
2. p4 b66 E6: second column, beyond the 1.75-space reach; owner; NATURAL.
3. p5 b84 E3: ink grown into the "ff" below (height 10.6 against 9.1); owner, own-part height; NATURAL (blue).
4. p12 b217 B4: fused to the barline, boxed as a sharp; detector and shape reader; still blue B#.
5. p12 b226 E4: flat and natural column, owner said ambiguous; owner, one note one sign; NATURAL.
6. p19 b366 E5: second column, just past the reach; owner; NATURAL.
7. p19 b365 E5: fused to the barline, never boxed; GATHER; still PLAIN Eb.
8, 9. p19 b366 E5 / A5: two naturals merged, both boxed as flats; GATHER; still blue Eb (8) and PLAIN Ab (9).
10, 11. p19 b367 / b368 B4: ink grown into the sharp below; owner, own-part height; NATURAL (blue).
12. Litolff p2 b39 E5: the next note at the same height, owner said ambiguous; owner, nearer note; NATURAL.
7 of 12 natural. 2 still plain at a wrong pitch (7, 9) -- as before the change, not introduced by it.

## Rule (OURS; CONVENTION ASSUMED, NOT CONFIRMED by Sean -- to be put to him before it is a page fact)
Signs set side by side before a chord each belong to the note at their own height and reach it across the signs between. One note takes
one sign. Of two notes at a sign's height, the nearer is its note. A sharp or natural whose merged ink finds no note is measured from the
part one sign tall. NEVER: a column holds a note; a sign with no note at its height past the column joins a column (that is a key
signature); a sign already at a note's height is measured again.

## Census (the lane's look at seeded crops; OURS)
Brahms sample: 93 places with two signs side by side before a chord, about 85 real columns; at 29 at least one sign was refused. Brahms
single-box places: about 3 to 5 of 60 hide a merged or unboxed second sign. Litolff sample: 17 candidates, about 9 real columns.

## Measures (`lane_report --from adjudicate --tag 20261213-night`, round 2; manager read the report file)
- File: Litolff accidentals +4, pitches ~10; Brahms accidentals +10, pitches ~15, blue +13. Red bars 84 -> 84 and 74 -> 74; the control
  reproduces the record (0 of 9222 and 0 of 12364 verdicts differ).
- No tiles sent. Judged right->wrong 0 (Litolff 348 tiles, Brahms 263); unwritten->wrong 0.
- Bar truth pitch right/wrong/unread: Litolff p2 461/37/33 -> 463/35/33; p3 identical (old scorer, misaligned there); Brahms p1 and p0
  exported files identical (p0 stays 4 wrong / 31 right / 2 unread).
- Every other changed accidental, all 7 CHECKED RIGHT on the print by the lane (not by Sean): Litolff p10 st1 b9 A natural, p11 st1 b13
  B natural, p6 st0 b10 F#; Brahms p14 st0 b0 D#, p19 st0 b5 E natural, p19 st1 b5 D# (the B natural kept), p4 st0 b8 D#.
- Round 1 had moved these WRONG and round 2 restores them: three Brahms p25 flats, Brahms p12 b10 natural, Litolff p16 / p6 / p4 b3
  naturals, Litolff p4 Vcl. key-signature flats (read as a column, written E natural).

## Landing test (fixed in the brief)
1. At least 9 of the 12 natural: FAIL (7). 2. None plain at a wrong pitch: FAIL (7, 9). 3. Pitch-wrong does not rise on bar truth: PASS.
4. Brahms p0 no worse: PASS. 5. Every other changed accidental checked on the print: PASS (7, by the lane). 6. Judged right->wrong 0: PASS.

## Not done
The GATHER part (a natural fused to a barline: 1?, 7; two merged naturals: 8, 9; 4's barline-fused natural read as a sharp). Why
`page_accidental_ink` does not claim tile 1. Crops in the lane worktree `agent-a69cf727b7e043d01/out/print/2473-sign-column/`.
