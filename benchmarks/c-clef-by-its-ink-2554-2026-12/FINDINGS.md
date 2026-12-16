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

---

# Round 2 (2.554, commits on top of 568d09ded; same flag `OMR_C_CLEF_BY_ITS_INK`, default OFF)

**Owner's words stand:** *"We need to figure out the clef fix fully."* (2026-12-15). Round 1 is going to landing as 568d09ded; round 2 is new commits only.

## Cause and process lesson (first)
Of the clefs still not read, **one cause was in the reader's own test and is fixed; two are the print; two are not in `clef_pagewide`.**
- The three Mozart viola clefs (3/0/7, 10/0/7, 17/1/7): the reader asked the thick bar to be 1.5 times its thin twin; Bärenreiter's ragged bar (0.37-0.42 sp) beside a twin 0.28-0.33 sp misses it by a hair. A musician's test is the convention (thick stroke left, thin line right of it, two bowls), not a ratio. FIXED: by ink, the thick stroke is at least as wide as the thin one and at least 0.30 sp (real 0.37-0.53). **Lesson:** a ratio of two ragged edge measurements is noisier than either; state the rule as the printed shape.
- Tchaikovsky 139/0/2 and 139/2/2: the print itself: the thick bar is broken into flecks (fill 0.64-0.72 on the best columns; 139/2/2's measured bar 0.29 sp); no thick stroke is read, so they abstain as C (alto/tenor candidates), which is right for ink that does not show the clef. NOT built.
- `fill_clef_gap` copying (item 2) and the piccolo (item 3) are outside what a clef-ink test can fix cleanly: see below. Brahms 22/1/9 (item 4) is already fixed on the tree.
**Lesson across items:** a round-1 injection that edits only existing READ rows hides which staves had no row at all; every number below says what the harness did.

## 1. The five clefs near the twin cut (pixels: `crops/r2_montage.png`, `r2_139.png`)
- Mozart 3/0/7, 10/0/7, 17/1/7: clean clefs, solid bar (9 columns), a twin 0.28-0.33 sp, both bowls; same print as the four that read in round 1. Ratio 1.33 against a cut of 1.5: the ratio was the wrong measure. Now read alto by ink; real-pixel controls (the three header crops, `tools/omr/tests/data_c_clef_real_2554.npz`) read alto with the flag and NOT alto without it (a control that can fail). They replace the drawn control for the twin test (the width-cap side still has only the drawn one; no real header shows a bowls-only mass).
- Tchaikovsky 139/0/2 and 139/2/2: degraded print (bar and bowls broken into flecks and holes); abstain as C. Real-pixel control: 139/0/2 abstains with candidate C only.
- Full 1551-read control, flag ON against OFF (`data/batch_all4.json`): Litolff 0 changed, Brahms 0 changed, real F 0 changed; the changes are the 15 Mozart and 12 Tchaikovsky alto, 1 tenor (G read as tenor) and 1 tenor (abstain), all correct on the print.

## 2. `fill_clef_gap` and the four copies
- 138/0/2, 138/2/2, 145/0/14, 145/0/9: the record's own header gather for these staves holds NO `clef_pagewide` READ row (the detector boxes narrowed and `c_no_bar_and_bowls` abstained; 138/0/2 holds a `clef_slot` READ row without a kind). Round 1's injection edited only existing READ rows, so for them it supplied no own read: the copy was the harness's gap, not a bypass of a read. Round 2's injection adds the read row where there is none: 145/0/14, 145/0/9 and 138/2/2 now come from `adjudicate_clef`; 138/0/2 still does not (its row is the `clef_slot` one; the injection edit lands on the header_ink page row only) -- a harness limit, a real gather ON writes the row.
- **A copy must never answer where the staff's own clef ink was read and refused: today it does NOT hold.** 139/0/2 and 139/2/2 (own read: C refused, NARROWED, no kind) are decided alto by `infer:fill_clef_gap` (tally alto 11, treble 2 over 13 systems; prior_outcome narrowed / abstained). Here the copy happens to be right; with the C-only refusal it could be treble. The rule lives in `inferences.py` (`clef_gap_census`): another module and INFER, outside this lane's fence. STOP on this item, written down for the manager: the census should skip a staff whose own header read is a refused C (family C, no kind) and leave it abstained (red) or let only alto/tenor copies in.

## 3. Piccolo 142/0/0 (STAGED GATHER, `read_mid_f` / `f_dot_places`)
Cause: the best-fill column of the dot test sits on a notehead beside the treble clef (squares fill 1.0/1.0); the ink pieces there are 1.08 x 1.4 and 1.17 x 0.85 sp (area 0.59, 0.50 sp2). Real dots, measured BY INK COMPONENT (lines cleared, whole piece, `fcomp.py`, 299 header F reads of the four scores with dot fill 0.7 or more): 0.15-1.02 wide, 0.06-0.79 tall, 0.02-0.36 sp2 (the big ones are dots fused to the clef's curve or a stem); the alto bowls read as F: 0.47-0.89 tall. Why `f_dot_pairs` missed 2 of 19 real Litolff F clefs: their two dots are wide and low (0.8 x 0.3 sp, merged with the neighbouring ink), so a pair count under a size cut fails; the component measure passes them.
**Built, measured, NOT KEPT:** a never "a bass clef's two dots are two separate small pieces of their own ink" in `read_header_ink`: it refused the piccolo (target) but also 9 real bass clefs on the first cut and, after widening, 1 clean real bass clef (Tchaikovsky 142/1/5, upper dot fused to the clef's curve, piece 0.87 tall) -- a real F lost breaks "0 real F changed", so the hook was removed from the reader; the measure stays in `fcomp.py` and `data/fcomp.json`. The musician's never stands, not implemented: *the two dots of a bass clef are two separate small marks of their own ink, right of the clef's body, in the top two spaces; a notehead's ink is not a dot.* The margin is one negative example (piccolo) against real dots: 0.50 against 0.36 sp2. Needs a dot measure that separates a dot fused to the body from a notehead (e.g. measure after cutting the body at its core): next lane.

## 4. Brahms 22/1/9 (tuned plate)
In the 12-13 night record the header holds ONE read: `clef_pagewide` READ G treble (witnesses clef_column + g_curl) on box [672, 6687, 774, 6815], whose ink is the bass clef; the G test saw a "curl past the staff" because a barline's hair-thin edge fused to the clef (the F reader never ran: G comes first). That is the cause 2.472 (f314e6aae, 12-13) fixed ("a treble clef's ink past the staff is measured on strokes as thick as its own"): on today's tree both flag states read F bass (dots 0.89/0.89, pieces 0.37 x 0.37 sp, real dots). So the record is stale for this staff, not a reader fault today; the injection does not touch it (the stale G row stays in the Brahms record: its export still shows the old clef, in both arms).

## B. Proofs for the landing
1. **Tchaikovsky** (injection v2: changed claims edited in place, rows added where none; re-adjudicate + infer; `data/tch.r2.compare.txt`): 15 clef verdicts change (none decided bass; 13 alto, 2 tenor, 1 of them via `fill_clef_gap`: 139/0/2, 139/2/2, 138/0/2 are copies, see item 2). **Pitch verdicts changed 448 (round 1 said 351: round 1 left 139/0/2 and 139/2/2 decided bass), of which 383 on the 15 staves whose clef changed and 65 on 18 neighbouring staves (e.g. 137/2/3 15, 139/0/3 7, 137/0/3 7): not all on the clef-changed staves; the 65 were not traced (a neighbour's note next to a changed clef is the 2.539 pattern; not verified).** Spot check, 10 notes on 2 viola staves (137/1/2 x5, 140/1/2 x5; my look, labelled mine): the printed clef is an alto clef on both; in each of the 10 the written pitch equals the pitch the staff geometry gives an alto clef (bottom line F3: 10 of 10 match; it was C5-type treble pitches a sixth too high before). The look at the notes themselves (stem, accidentals) is mine and not Sean's.
2. **Mozart:** 11 clefs change, all copy -> read from ink, same value alto; pitch verdicts changed 0; accidentals 43, keys 11.
3. **Litolff** (injection v2 re-adjudicate + infer, then traced export, OFF against ON once each; no clef claim of Litolff changes, "staves changed 0" in both arms): the two exported MusicXML files are **byte-identical** (`cmp`); hosts 11673, red 203, blue 1676 in both. `judged score-file` OFF -> ON: right -> wrong 0, right -> marked 0, right -> not written 0, wrong -> right 0, other changes 0. `bar_truth compare --plate litolff` (pages 2, 3): right->wrong 0, unwritten->wrong 0. **Brahms: NOT RUN** (see below).
4. `check` once at the end: TOTAL open=247, status ok (equal to main).

## Not run in round 2
- **Brahms re-adjudicate + re-export OFF against ON, `judged score-file --doc brahms`, `bar_truth compare --plate brahms` (p1):** NOT RUN. The 2.4 GB record's two jobs (inject + export, each) did not fit before the 18:00 heavy-job limit after the machine throttle suspended my jobs for about 2 hours (Tchaikovsky, Mozart, Litolff ran first). What stands in its place, labelled as reader-level and by construction: the reader OFF against ON on all 688 Brahms header clef reads: 0 changed (`data/batch_all4.json`); the injection edits the same single stale staff in both arms (22/1/9 is NOT edited: it reads F bass on both sides and stays G treble in the saved record), so the two Brahms files would be identical. This is an argument, not the measurement the manager asked for.
- Fast tier; a real gather ON; Sean's tiles; a real fix for the piccolo and for `fill_clef_gap` (other module, stopped); the cause of the 65 neighbouring pitch verdicts; the F-dot-by-piece never (measured, not kept).
- Scratch: see the report message (round 2 injected records kept in `.../scratchpad/2554/inj2`).

## Round 2, page proof (replaces the whole-movement Brahms injection)

**Why not the injection.** The whole-movement Brahms inject ran 3 hours on its first of four jobs while the machine swapped, and was stopped (pids 36466, 36472; partial outputs left in scratch). A real page read is also the better evidence for a GATHER reader.

**Arms.** MAIN = the `read3/on` run (origin/main 9138a50c2, no flags, 600 dpi, gathered and exported with symbols; read only). LANE = this branch with `origin/main` merged (clean merge, no conflicts; lane head carrying the merge `7f9210ed8` plus this commit), NO flag set (main's defaults: `OMR_C_CLEF_BY_ITS_INK` is ON when unset), the same driver (`read3/run_read3.py`, ON arm only). So the two trees differ only by round 2 (the `thick_thin` convention clause). Pages: Litolff 1,2,3 (counted 2,3), Brahms 0,1 (counted 1).

**Read-noise rule (DECISIONS 12-14).** Count of `worker silent for / surya failed / crop abandoned` in the gather log: main Litolff 0, main Brahms 0, lane Litolff 0, lane Brahms FIRST run 3 (degraded; killed, kept as `brahms.on.gather.DEGRADED.log`, NOT compared), lane Brahms RE-RUN 0. Only clean arms are compared.

**Result (lane against main).**
- Header clef verdicts, every staff on the pages: Litolff 53 of 53 unchanged; Brahms 41 of 41 unchanged. 0 changed, so no change to be right or wrong.
- Exported MusicXML: byte-identical (`cmp`) on both plates.
- `bar_truth compare`: Litolff p2 right->wrong 0, unwritten->wrong 0; Litolff p3 0 and 0; Brahms p1 0 and 0.
- `judged score-file` (each arm's `.symbols.json`): Litolff and Brahms right->wrong 0, right->marked 0, right->not written 0, wrong->right 0, other changes 0.

**What this proves and does not.** It proves round 2 moves nothing on the two plates Sean has judged (a C clef is never read where there is none, no F or G is touched). It cannot show round 2's gain: neither plate prints a ragged-bar C clef. That gain stays the Mozart (3 staves) and Tchaikovsky injection proofs above (Mozart 3/0/7, 10/0/7, 17/1/7 read alto from ink; 15 Tchaikovsky clef verdicts change, none to bass; spot check 10 of 10 notes match alto geometry, my look not Sean's).

**The 65 neighbouring Tchaikovsky pitch verdicts (sampled 10 of 29 on three staves; not fully traced).** Cause: notes the owner rule moved or re-owned between a viola staff and its neighbour are counted from the clef-changed staff's clef, so they move with that clef (decider `move_glyph`, reasons `position_and_clef_ledger_unread` / `reowned`).

**Landing test, line by line.**
- 18 of 20 printed alto/tenor clefs decided from ink: MET (reader level; the other 2 abstain as C, the print is degraded).
- 0 changed on Litolff and Brahms: MET (reader 1551-read control; page proof above, 0 of 94 clef verdicts, files byte-identical).
- 0 real F changed: MET; real G: 1 change, the correct trombone treble->tenor.
- Alto vs tenor right on every C clef decided: MET.
- `check` not above main (246): MET, TOTAL open=246 on the merged tree.
- Piccolo 142/0/0 F-dot never: NOT BUILT (the piece measure lost a real F, Tchaikovsky 142/1/5); wording and measure kept in this file and `fcomp.py`.
- `fill_clef_gap` never "a copy never answers where own clef ink was read and refused": NOT MET, in `inferences.py`, outside this lane's fence, noted for its own lane.
- Whole-movement Brahms injection: NOT RUN to completion (replaced by this page proof).
