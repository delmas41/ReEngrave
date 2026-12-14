# 2.477 — the meter at the start of a line, on a third publisher: BUILT, three flags OFF. Landing test passes BY REPLAY; no gather yet.

Manager-written from the lane report of 2026-12-13. Branch `lane-2.477` b5f72d3c8. Scripts beside this file (`trace.py`, `probe_all.py`,
`patch_record.py`, `readj_meter.py`, `replay_mvt.py`, `sheet.py`). Held-out records `library/_shared-records/held-out-2471/`.
Manager checked: the branch's code changes are `time_signature_locator.py`, `key_signature_template.py`, `staged/gather.py`,
`adjudicators/rhythm.py`, `adjudicators/movement.py`, two test files, flags doc; `OMR_METER_LINE_START` reads default "0"; 7 fast tests
pass (4 slow deselected); `sheet_novello.png` seen -- p4 prints C on every staff, p5-p7 print no meter.

## Cause and lesson
- Only 2 of the 16 held-out line starts PRINT a meter (Simrock p4/0: 4 over 8; Novello p4/0: C). The other 14 print none and need it
  carried. Each of the two was lost to its own fault, so the carry had nothing to pass on; and a false movement cut stopped the carry
  at Simrock p7.
- The shared cell grid (2.478 / 2.479) is NOT the first loss for the meter: the header window is measured from the line's own left
  edge, not from cell 0. The false cut IS the grid family: Simrock p7/0's staff extent starts about 1250 px late, the "indent" reads
  wide and the OCR took the music in the "margin" for 15 instrument labels.
- **Lesson:** a September refusal to add 4/8 ("changes nothing") was measured when the header window covered only the bracket. The
  window was fixed since; the refusal no longer held. A refusal's reason is re-measured once its cause is fixed.

## Step 0 (first loss per line start; print by the lane's look at crops; the Dvorak 9 dossier agrees: 4/8 from bar 1, 2/4 from bar 24)
| line start | print | first loss | grid |
|---|---|---|---|
| Simrock p4/0 | 4/8 on 15 staves | 4/8 not a candidate; digits score 0.43-0.50 as 7/8 or 4/4, under the 0.5 floor | stub |
| Simrock p5/0, p6/0 | none | nothing to carry from | true cell 0 |
| Simrock p6/1 | none at the start; 2/4 mid-line | opening had nothing to carry; the 2/4 change WAS read | true cell 0 |
| Simrock p7/0 - p10/1 (8) | none | carry stopped by the false movement cut at p7/0 | no cell / stub |
| Novello p4/0 | C on 17 staves | the meter slot's clef search matched the C itself on 10 staves (~11 spaces in); 7 of 17 read, under half | true cell 0 |
| Novello p5/0 - p7/0 | none | nothing to carry from | stub |

## The rules (a musician's words; the number beside)
1. A line may open in 4 over 8. Never 4/8 where 4/4 or C is printed: the boundary is the lower digit's shape (Simrock reads 0.57-0.74
   against runners-up 0.46-0.50).
2. The clef is the first sign on a line; a clef-shaped match further right (a C meter) is never the clef. Looked for within 8.0 spaces
   of the line's start (Litolff clefs start up to 7.4 in; at 6, five Litolff staves read a C where none is printed; the Novello C starts
   at 10.9). A number from three plates: it may only narrow where the clef is looked for.
3. A change holds until it is printed back: a line whose opening was carried but which READ a change on its own staves is the source
   for the lines after it. A carried opening is still never a source.
4. A new movement reprints the instruments' names; margin text that names no instrument is never a movement cut. (OURS; its only real
   case is caused by the grid fault 2.479 owns -- a downstream guard.)

## Built
`OMR_METER_LINE_START` (GATHER header read: rules 1, 2); `OMR_METER_CARRY_FROM_A_READ_CHANGE` (ADJUDICATE `_carry_meter`: rule 3; rule 1
NEEDS it -- with the first flag alone Simrock p7-p10 carried 4/8 over the printed 2/4); `OMR_MOVEMENT_NEEDS_NAMES` (ADJUDICATE
`adjudicate_movement_start`: rule 4). All default OFF.

## Landing test (METHOD: the header reader replayed on the same rasters into a copy of each record, re-adjudicated through the meter
decision; the OFF replay matched the saved records row for row. NOT a gather.)
- Simrock meter read and right at >= 10 of 12 line starts: PASS, 12/12 (the lane's look + dossier).
- Novello >= 3 of 4: PASS, 4/4 (the lane's look).
- No meter or movement verdict changes on Litolff or Brahms: PASS, 0 of 32 and 0 of 54; header reads unchanged on every staff of 16
  Litolff and 27 Brahms pages.
- False Simrock p7 cut gone: PASS (through rule 4).
- Judged right->wrong 0; bar truth right->wrong 0: PASS BY COMPUTATION, NOT RUN (no acceptance verdict or header read changes).

## Not done
No confirming gather (asked for 2026-12-13, flags 1 + 2 only). The bar of the p6/1 change (record: cell 4) not checked. No never-case
for a 4/4 printed in digits exists on our plates. No exported-file delta. No tiles.

## Confirming gather, 2026-12-14 (flags OMR_METER_LINE_START + OMR_METER_CARRY_FROM_A_READ_CHANGE; names flag out)
Real pipeline reads, OFF and ON, same tree (10c0cdd13): Simrock p4-6, Novello p4-5 (`run_confirm.sh`; records and files in
`library/_shared-records/lane-2477/`; compared by `confirm_compare.py`, `confirm_export_diff.py`).
- Line starts, against the print (our look): Simrock 4/0 4/8, 5/0 4/8, 6/0 4/8, 6/1 4/8 then 2/4 at cell 4; Novello 4/0 C, 5/0 C.
  OFF: all abstain except Simrock 6/1 (2/4 change only, opening unknown). ON: all 6 right (4/0 voted, the rest carried).
- Header rows: the ON gather equals the replay row for row (Simrock 60/60, Novello 34/34, 0 differ).
- Exported files: a known meter writes whole-bar rests as bar rests (Simrock 157, Novello 115 whole -> measure rest), turns on
  the bar-sum check (red bars Simrock 17 -> 122, Novello 0 -> 27: bars that do not add up, newly marked, not newly misread),
  blue +156 / +17 (bar-sum confirmations), notes not written +18 / +2 (chord_value_undecided, read_head_between_unread_marks).
  Not caused by the flags: Simrock staff 4/0/3's Surya label read "Fagotti" OFF, nothing ON (OCR run-to-run), so its clef, key
  and name came from other systems ON; record ids shift (head_stem etc. differ only by obs id).
- Names flag OFF, p7-p10 by replay: the false cut at 7/0 stays; 7/0-10/1 abstain exactly as on main today. The only harm is the
  carry stopping.

## The notes the ON file dropped, checked on the print (2026-12-14; our look; `lost_notes.py`, `red_sample.py`)
Read noise first: the ON arms hold Surya timeouts (2 Simrock, 1 Novello). The only staff whose instrument / part name / clef
source / key source verdict differs is Simrock 4/0/3 (Bassoon label lost). On the other 14 p4/0 staves the label was read by
tesseract instead of Surya, with the same name and no verdict change. Novello: none. No dropped note sits on 4/0/3.
Of the 36 rows the diff matched as lost (34 notes/rests + 2 chord heads), 10 are still written ON (the two files differ only in
an unprinted copy or its place). The other 26 are not written ON: Simrock 24, Novello 2. All 11 heads newly not written
(`chord_value_undecided`) are among them; the other 15 fall inside a bar ON writes partly, as an "unread" span.
Every one of the 26 sits in a bar marked red ON ("unread" or "does not add up"). OFF value against the print:
right 13 (Simrock 11, Novello 2), wrong 12 (mostly rest values in the p5 intro figure, two half notes with black heads), 1 not sure.
Counts: right and lost in a red bar 13; right and lost in an unmarked bar 0; wrong and lost 12; not a note 0; not sure 1.
New red bars, 12 seeded (9 Simrock, 3 Novello): in all 12 the meter is right, the printed bar adds up, and our read does
not (two voices summed, chord or rest values misread). 12 real misreads now marked; 0 false alarms.
