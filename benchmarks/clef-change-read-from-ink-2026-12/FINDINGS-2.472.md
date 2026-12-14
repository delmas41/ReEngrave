# 2.472 — a bass clef at the start of a line is never read as a treble clef (STAGED GATHER, `clef_pagewide.read_g`)

Manager-written from the lane report of 2026-12-13. Branch `lane-2.472` 2ea2d439e, not landed. No new flag: it narrows 2.453's branch
(under `OMR_CLEF_CHANGE_FROM_INK`, default ON). This file sits in 2.453's benchmark directory because it corrects that lane.

## Cause and lesson
- 2.453 (landed 2026-12-12) added a branch to `read_g` for a treble clef printed small inside a line: "its own ink runs past the staff
  above AND below and curls round line 2". On Brahms p22 system 1 staff 9 (cello) the ragged edge of the system's barline touches the bass
  clef on its left. A clef is one piece joined by ink, so the barline sliver joined the piece and ran 2.5 staff spaces past the staff both
  ways; with the 2 paper pockets the bass body encloses across line 2, that read as treble. 24 cello notes were written plain at the wrong
  pitch (2.467). The lane replayed the reader on the p22 raster with the night record's staff lines and reproduced the recorded claim box.
  This is NOT the cause 2.467 guessed (it had no replay).
- 2.453's tests had no clef touching a barline's edge (its negatives were dotted notes, stems, 9/8, quarter rests).
- **Lesson:** when a test measures a piece's extent, check what else the piece joined. Joining by ink includes a hair's width of ink.

## Rule
A treble clef's loop and tail are strokes as thick as the clef's own, never the hair-thin edge of a barline stuck to its side.
`own_stroke_reach`, stroke width `G_OWN_STROKE_MIN_SPACES` = 0.25 sp beside the rule: the barline edge is gone at 0.2 sp, the small treble
clefs' strokes survive past 0.25. MEASURED on three real places of ONE plate -- a cut-off, not a convention (CLAUDE s4); not tested on
another publisher.

## Control (real pixels)
`tools/omr/tests/test_bass_clef_at_line_start_2_472.py` on the pixels of that clef (`data_bass_clef_at_line_start_2_472.npz`, cut by
`make_fixture_2472.py` here): treble before the change, bass after. 587 clef-module tests pass (2.453's 34, the new 3). Manager re-ran
the new file: 3 passed.

## Landing test (fixed in the brief)
- PASS: p22 cello reads bass (one-page gather of p22, `--through adjudicate`: `staff/22/1/9` = bass).
- PASS: of the 22 clef verdicts on p22 the only difference from the 20261213 night is that staff.
- PASS by replay (not by gathering every page): the change can only take a treble read away, so all 611 treble reads in the 20261213
  records (Brahms 407, Litolff 204) are the whole population; 7 can reach the changed branch; each replayed old vs new; 6 unchanged, the
  7th (p26 s1 staff 5, the horn's small treble clef 2.453 was built for) still treble -- its reach goes 0.44 -> 0.40 sp against a 0.3 cut.
  THIN MARGIN: 0.10 sp on the one real small treble clef; watch it on a third publisher.
- PASS: 2.453's ten mid-line changes stay read (nine are F or C clefs, code untouched; the tenth is the p26 horn clef).
Every clef verdict that changed anywhere: ONE (Brahms p22 `staff/22/1/9`, treble -> bass). CHECKED RIGHT on the print by the lane's look
and the manager's (`out/print/2472/p22_staff9_after_bass_claim.png`: a bass clef, three flats after it); the 12-10 night also read bass.
No judged answer of Sean's covers it.

## Not done
No EVALUATE / EXPORT run at report time (a one-page file measure was asked for afterwards); no tiles (no question arose); `docs/data-flow.md`
not regenerated.

## What the fix changes in the file on p22 (matched one-page reads, added 2026-12-13)
Two one-page p22 gathers `--through infer`, same command and context, differing only in the clef test (OFF = the old box extent patched in
by a scratch runner, nothing committed; control: OFF reads `staff/22/1/9` treble, reproducing the night's wrong clef; ON reads bass).
- Staff 9 (cello): 96 pitched in both, 49 pitches differ (the 24 of 2.467 were only the ones written plain).
- Staff 8 (viola): 118 -> 156 pitched; 38 absent OFF, present ON; none differ.
- Staff 10 (bass): 72 -> 52 pitched; 23 differ; 20 present OFF, absent ON.
- All ~130 differences match what the 12-10 night wrote. Nothing differs outside staves 8, 9, 10 except 55 accidentals on staff 9 and the
  staff 9 clef verdict. Page totals: pitched notes 924 -> 942; unread marks 275 -> 275; empty-bar whole rests 275 -> 275. Blue not counted.
- Mechanism, from the record: ADJUDICATE `glyph_owner` (which staff a head belongs to). The wrong cello clef moved head ownership between
  the three staves -- staff 8: 38 heads abstained -> owned; staff 10: 20 heads owned by staff 9 -> abstained; staff 9: 68 owner verdicts
  flip -- and pitch follows ownership. The verdicts' reason text was not read (range check or ledger lines: unknown).
- So 2.453's wrong clef cost about 130 pitches on this page, not 24. NOT CHECKED: whether the 20 bass heads now abstained are right to be
  unwritten -- the ON state equals the 12-10 night, which nobody has checked against the print for that staff.
- Lesson: one wrong clef is not one staff's error; ownership between neighbouring staves reads the clef. A clef change is measured on the
  staves above and below as well.
