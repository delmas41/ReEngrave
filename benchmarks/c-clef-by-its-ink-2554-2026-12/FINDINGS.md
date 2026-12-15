# 2.554 A C clef is read as a C clef (STAGED GATHER, `clef_pagewide`) -- flag `OMR_C_CLEF_BY_ITS_INK`, default OFF

**Sean's words, with what they answered.** 2026-12-15, on landing 2.539: *"We need to figure out the clef fix fully."* The manager's relay of his look at the 22 tiles (12:40): *"These clefs are incredibly clean and should be very easy to read well. Something is off. There are no dots and the shape is so different from bass clef..."* (what it answered: why a clean alto clef is read at all as bass.) Not confirmed by Sean: every cut below (four plates only).

## Cause and process lesson (first)
**Cause, in a musician's sentence:** the clef's two thick strokes are solid on the page, but the reader asks for a stroke with no white speck for three whole spaces and for a thin twin at least a tenth of a space wide, so a stroke with a pinhole or ragged edge counts as "too thin"; and the bass-clef test never asks for two separate dots, only for ink in two places, so the clef's bowls pass. STAGED, `c_bars` (unbroken-run test) and `f_dot_places`. Not the barline reader (no barline claim stands at the clef, the 14 abstentions carry none), not the crop (windows right), not the detector's class (it said tenor on alto clefs: the line comes from the bowls). **Lesson:** a test written as "an unbroken run" or "ink in a square" measures a drawing of the mark, not the ink; 2.539 refused the wrong reading but could not supply the right one, and the copy rule then made up clefs.

## Step 0 (pixels; crops in scratch `crops/`, `montage5.png`, `fd_*.png`)
| question | answer |
|---|---|
| 1 refusing test | Mozart 0/1/7: bar cols 240-248 solid (0.41 sp), strict run keeps 241-247 = 0.322 sp; twin 254-257, strict keeps 255-256 = 0.092 sp, under the 0.10 floor. Tchaik 136/0/14: bar 1061-1077 solid (0.5 sp), 1-2 px pinholes cut the unbroken run to 1, 4, 8 px. The detector box path runs the same `c_bars`: `c_no_bar_and_bowls`. |
| 2 ink seen | Right ink, right window, nothing claimed away (barline claims only at interior columns). Alto clefs of the print. The 2548 "alto" for trombones 136/0/9 and 145/0/9 is wrong: the print shows TENOR (reader says tenor). So 18 alto + 2 tenor. |
| 3 why bass | `f_dot_places` measured the rim of the upper bowl (fill 0.83-1.0 in two squares); no check of two separate dots; `f_dot_pairs` finds 2-4 "pairs" on the alto clefs too, and 0 pairs on 2 of 19 real Litolff F clefs, so it cannot be the F never (not built). Piccolo 142/0/0 (treble on the print, bass read): the squares sit on note heads beside the treble clef; Brahms 22/1/9 (bass on the print): see "not changed". |
| 4 clefs that read right | Litolff and Breitkopf C clefs (and 26 Mozart) pass the STRICT path (bar 0.7 sp wide, or Mozart's in-box rule). The new read is consulted only after the strict read fails, so they are unchanged by construction. |

## Built (STAGED GATHER; flag `OMR_C_CLEF_BY_ITS_INK`, default OFF, in `docs/flags-2026-09.md`)
After the strict C read fails, `c_bars(pinholed=True)` reads the C clef from its own ink: a bar column is ink for 60% of its height once a pinhole is closed; the thin twin is measured on the thick bar's own rows (35% ink, past the bar's ragged edge, at most 1.0 sp wide); both bowls at least 20% ink; alto or tenor by the existing outside-middle line. **NEVER:** a C clef without both uprights and both bowls; over a barline (a column running past the staff above and below); from the part or a copy; with the flag on a refused C reads abstain with candidate C (alto/tenor), never F. **Not built:** "never a bass without the F body and two separate dots" -- `f_dot_pairs` does not separate real F from alto (above); the alto case is now answered by the C read, the piccolo case is another cause (note heads beside a treble clef).
Cuts (0.12 sp pinhole, 0.6, 0.35, 1.0 sp, 0.2) come from four plates: they narrow, they do not confirm. Measured, real C clefs read by the new path: bar 0.37-0.53 sp, twin 0.06-0.28 sp (0.78 where the twin touches the bowls), bowl fill min 0.257. NOT measured on the other side: no header on the four scores is a bowls-only mass with no twin, so that side of the twin cut is a drawn control (unit test), not a real one.

## Controls (page binaries, flag OFF against ON on 1551 header clef reads: 328 Litolff, 688 Brahms, 385 Mozart, 150 Tchaikovsky; `data/batch_all3.json`)
- Litolff, Brahms: 0 reads changed. (One intermediate version changed a Litolff treble clef to tenor via the g_shape twin clause; found by this control, fixed: the clause is not used in the by-ink mode.)
- Real F header reads: 0 changed. Real G header reads: 1 changed, Tchaikovsky 136/0/9 treble -> tenor, which the print shows (trombone, tenor clef).
- C clefs the record already read: 0 changed kind (alto/tenor); 3 Mozart alto clefs (3/0/7, 10/0/7, 17/1/7) still abstain as C in the by-ink pass (twin 0.28 sp against bar 0.37-0.42: under the 1.5 ratio); the record read them alto by the box path.
- Unit tests `tools/omr/tests/test_c_clef_by_its_ink_2554.py` (6) plus the 2.539, 2.324 r11, 2.488, 2.324 page-only and 2.472 files: 177 pass. A control that failed: no-twin bar passed the twin test through the bowls (fixed by the twin width cut).

## Measure: reader level, then injection (the changed header claims edited into the saved gather rows, re-adjudicated + inferred on this tree; NOT a re-gather)
Reader level on the 22 wrong clefs: **18 of 20 decided correctly from their own ink** (16 alto of 18, 2 of 2 tenor); the other 2 (Tchaik 139/0/2, 139/2/2: bar blotchy or 0.29 sp) abstain as C. Piccolo 142/0/0 and Brahms 22/1/9: unchanged (other causes).
Injection, `data/tch.compare.txt`, `data/moz.compare.txt` (OFF = the 2.539 refusal, rows narrowed):
- Tchaikovsky: clef verdicts changed 13 staves + 2 more rows; none bass; 11 alto and 2 tenor read by ADJUDICATE from the ink; 4 staves (138/0/2, 138/2/2, 145/0/14 alto; 145/0/9 tenor) are still decided by INFER `fill_clef_gap` (not from their own row: not traced). 139/1/2 tenor -> alto and 140/2/4 treble -> alto (both now the ink's, correct on the print). Verdicts changed: pitch 351, accidental 171, key_signature 13, system_key 9.
- Mozart: 8 clefs change, all from INFER `fill_clef_gap` alto to ADJUDICATE alto (same value; the copy rule is no longer needed); pitch 0 changed; accidental 32, key_signature 8.
- `fill_clef_gap` still copies a clef on 4 Tchaikovsky staves (above); not counted elsewhere.
- Litolff, Brahms: 0 reads changed, so the exported file is unchanged by construction; `bar_truth` and `judged score-file` NOT RUN (no claim on a tuned plate changes).

## Landing test, line by line
- At least 18 of 20 printed alto decided alto from their ink, none otherwise: **18 of 20 decided correctly** (16 alto + the 2 tenor the print shows); 0 decided anything else; 2 abstain as C. MET as counted by the print (the "20 alto" list held 2 tenor).
- 0 clefs changed on Litolff or Brahms: MET (reader level, 1016 reads).
- 0 real F and G header reads changed: F MET; G: 1 (trombone treble -> tenor, correct on the print).
- Alto vs tenor right on every C clef: no read disagrees with the record's kind or the print on the four scores (149 C reads in the records; 0 disagree).
- `check`: 247 = main. MET.

## Not run
Full fast tier; a real gather ON on any page; `bar_truth`; `judged score-file`; the F-never (not buildable on `f_dot_pairs`); tiles to Sean (no question: his ruling "fix it fully" plus the print settle the 22); tracing why 4 Tchaik staves still go through `fill_clef_gap`; piccolo and Brahms cello causes.
Branch `lane-2.554`; scratch folders 9.1 GB (`.../scratchpad/2554`, includes four 0.2-0.5 GB records) + 2.5 GB (`.../scratchpad/2488` raster cache).
