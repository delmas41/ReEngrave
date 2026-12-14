# 2.515: the box-placing part trained on its own. VERDICT: CLOSED, OUR LABELS CANNOT RETRAIN IT.

Control 1 was clean on all 5 epochs. On the best epoch the upper box is still **-0.22 staff space** (production -0.21). Every epoch sits between -0.22 and -0.25, all worse than the -0.15 cut. The upper box never improved, so the "shared part cannot be tuned" verdict does not apply.

Lane report, 2026-12-14. Branch `lane-2.515` at 0554f079c, off origin/main d6a82830b. Code and results are in `benchmarks/box-part-alone-2026-12/`. Sean: *"Run it"*.

## Cause and lesson

**Cause.** Only production's box part (`model.22.cv2.*`) was trained. Everything else was held fixed, checked tensor by tensor. Training used 16 px per staff space, Sean's stacked pairs and the distill25 mix. In those labels the upper box sits on the step: median -0.03 sp (2.509 step 0).
- The box part did learn. Its weights moved (largest change 0.005 to 0.012), the box loss fell 1.90 to 1.83, and it boxed both heads on 33 to 35 of the 77 chords, against production's 27, losing none.
- But the upper box did not come down. It went up slightly, from -0.21 to between -0.22 and -0.25.
- So the high upper box is not set by the box part's training data or by the training scale. Together with the 2.514 side check (the DeepScores base already sits at -0.20), the bias comes from what the fixed features show the box part at a stacked upper head. Retraining the box part on our labels cannot remove it.
- The fix belongs to reading the head's place from its own ink and the staff lines (2.510's approach), as the study said.

**Lesson.** An experiment that can only move the box part settled in 16 minutes of machine time what seven whole-network tunes could not separate. Those tunes always mixed class loss and box change, so neither could be read alone. When a question is about one part of a model, train only that part and check the file, so nothing else can explain the result.

## What ran
- **Hook** (`train_box_only.py`):
  - `requires_grad` is on only for `model.22.cv2.*` (861,120 parameters); 42.9 M parameters are held.
  - All 97 BatchNorm layers run in eval mode with momentum 0, set at train start, at each epoch and at each batch (the 2.4b pattern). The BatchNorms inside cv2 are held too.
  - Each saved epoch was assembled onto production's file, replacing only the cv2 tensors (`assemble.py`).
  - Production was read only. Its sha256 was 2cb6eb3e00c2e96e… before and after.
- **Data** (`build_data.py`):
  - The distill25 mix: v1-v4 twice (250) plus v13-v22 (314), and 120 pair entries from 39 pair cells (47 pairs).
  - Never-train pages were removed by page. That took out 44 cells: the held-out pages and the frozen sample, with Litolff idx 1 added to be safe.
  - Both page sources agree on every cell (0 disagreements, 0 cells unplaced).
  - **Departure:** 2 of 2.509's 49 "usable" pairs sit on Litolff 984073 idx 4, a frozen-sample page, so they were removed. 47 pairs were used.
- **Leak guard** (`leak_check.py`, using `leakage_guard.py`):
  - 559 source cells, 0 on a never-train page.
  - `check_leak` against 986 cells cut by STAGED from Brahms p0/p1 and Litolff p2/p3: exact 0, same-key 0, near 0. **CLEAN.**
  - Simrock 405834 idx 4 has no cell map, so it was checked by page key only.
- **Scale:**
  - Each cell was resized by 16 over its own measured staff space (the 2.110 ruler; it agrees with the manifest lines, ratio 1.0 for p10, median and p90).
  - Cells narrower than 500 px were dropped (29).
  - The pieces were shelf-packed onto 206 canvases of 640 x 640, trained at imgsz 640.
  - Staff space of the pieces: p10 15.8, median 16.0, p90 16.0 px; 100% fall in 8-22 px.
  - Real loader (`verify_loader.py`): resize ratio 1.0 on every canvas. Black-head box height after augmentation against packed is 0.97 (median 16.7 vs 17.2 px).
- **Recipe departures, so the shown scale stays 16 and the steps count:**
  - `scale=0`, because the default ±50% would show 8-24 px.
  - `nbs=batch=4`, giving 52 optimizer steps per epoch, 260 in all.
  - AdamW at lr 1e-4 with no warm-up.
  - Mosaic left on, flips and hue off as in 2.509.
- **Length:** 5 epochs, seed 0, weights saved every epoch. No second seed, because control 2 failed on every epoch (as the brief directs).

## Controls per epoch

| | C0 / C1 file check | C2 Brahms p0, IoU 0.3 | C2 Brahms p0, IoU 0.5 | C2 Litolff p2 counts | C3 both boxed | C3 lost | upper box (sp) | lower box (sp) |
|---|---|---|---|---|---|---|---|---|
| production | C0 reproduces: 27/77, -0.21, damage-prod line exact | (line) | beam 38, timeSig 38, hollow 29, tie 46, others = IoU 0.3 | beam 164, hollow 92, … | 27 | – | -0.21 (n 51) | +0.04 (n 33) |
| e0 | PASS (only cv2 differs: 24/42) | all equal | hollow 27 (-2) ok | hollow 102 (+10.9%) **FAIL** | 33 | 0 | -0.23 | +0.01 |
| e1 | PASS | all equal | hollow 26 (-3) **FAIL** | hollow 101 (+9.8%) ok | 33 | 0 | **-0.22** (best) | +0.04 |
| e2 | PASS | all equal | hollow 27 ok, beam 39 | hollow 103 (+12%) **FAIL** | 35 | 0 | -0.25 | +0.03 |
| e3 | PASS | all equal | hollow 27 ok | hollow 103 **FAIL** | 35 | 0 | -0.24 | +0.04 |
| e4 | PASS | all equal | hollow 27 ok | hollow 102 **FAIL** | 34 | 0 | -0.23 | +0.05 |

- **Control 2 at IoU 0.3:** every family is identical to production on every epoch.
- **Other Litolff families:** all within 3% of production.
- **Brahms timeSig box count:** 64 rose to 68-72, but recall did not change.
- **Control 2 fails narrowly on every epoch.** Either Litolff hollow boxes rise past the 10% limit (+11-12%), or hollow recall at IoU 0.5 drops by 3 (e1).
- **Control 3 counts pass on every epoch:** at least 27 chords boxed, 0 lost.
- **Chords completed against production:** e0 6, e1 6, e2 8, e3 8, e4 7 (of 50). Lost: none. Listed per chord in `results/chords77-s0.tsv`.
- **Upper box on the 27 chords both boxed:** -0.20 to -0.23, against production's -0.21.

## Timings
- Start 15:48, end about 16:35.
- Data build: 2 min (run twice).
- Control 0: about 6 min.
- Waited for the running `tools.omr.staged` read (lane_report pid 88217) until 16:13.
- Training: 11 min for 5 epochs at about 1.5-2.3 min each, on MPS.
- File checks plus scoring of 5 epochs: 5 min.

## Files
- **Sheet:** `/Users/seanjohnson/Desktop/ReEngrave-manager-briefs/2026-12-14/2515-sheets/chords8-prod-red-e1-blue.png`
  - 8 of Sean's chords: 4 that e1 completes, and 4 that both production and e1 box.
  - Hollow boxes only: production red, e1 blue. Green ticks mark his rows.
  - Blue sits where red sits: the upper box is high in both.
- **Candidates (machine-local):** `omr-weights/candidates/2515-s0-e{0..4}.pt`
- **Raw run:** `runs/2.515/train/s0/`
- **Results:** `benchmarks/box-part-alone-2026-12/results/`
- **Branch:** `lane-2.515` at 0554f079c (pushed).

## Not run
- A second seed (control 2 failed on every epoch).
- A larger learning rate or more epochs. The weights did move and the box loss fell, yet the upper box went the wrong way at every epoch, so a stronger push is not expected to reverse it. Untested.
- Unfrozen BatchNorm statistics inside cv2.
- Any pipeline run or `--through adjudicate` A/B.
- The NEAR leak check on the Simrock idx 4 cells (it has no cell map).
- No weights were routed, no default was flipped, and nothing was pushed to main.

## Round 2 (manager, 2026-12-14): the side gain. STOPPED at the 10-box look: none of e3's new boxes is a new head.

**Step 1: the extra Litolff p2 hollow boxes.** Script `extra_hollow.py`: detector alone, conf 0.25, the cells STAGED hands the detector.
- Production has 92 hollow boxes and `2515-s0-e3` has 103.
- I matched them one to one (greedy, IoU ≥ 0.5). 11 of e3's boxes have no production partner; no production box is lost.
- A first run with a plain overlap test (IoU ≥ 0.3) found 0 new boxes. That was the clue: every extra box sits on top of a box production already has.

**My look** (ours, not Sean's), from the crops and from each box's centre in staff spaces against the boxes production already has in the same cell:

| category | count | boxes |
|---|--:|---|
| real second head of a chord | 0 | – |
| real head elsewhere | 0 | – |
| a SECOND box on a head that already has a hollow box (a duplicate) | 11 | all of them |

How the duplicates look:
- **Same head, two classes:**
  - box 00 (s0 st0 c7): HalfOn at 0.00 beside HalfIn at -0.26;
  - box 02 (s0 st9 c7): HalfIn at 3.71 beside HalfOn at 4.00 and a black box at 3.73.
- **Same head, two HalfIn boxes 0.15 to 0.3 sp apart:**
  - box 01 (5.43 / 5.63);
  - box 03 (0.40 / 0.61);
  - box 04 (-0.21 / 0.18);
  - box 05 (1.28 / 1.58);
  - boxes 06 and 07 (0.25 / 0.47 and 1.39 / 1.55);
  - boxes 08 and 09 (0.95 beside 1.29 / 1.57);
  - box 10 (-2.39 / -2.16).
- **Why they survive:** the retrained box part shrinks and shifts the boxes slightly. The two boxes then overlap below the detector's own cut for merging overlapping boxes (IoU 0.7), so both are kept. Inferred, not measured.
- **By the brief's rule this is a STOP:** 11 of the +11 are not new heads (the rule stops at 4 or more false). No pipeline read was run.

**What the "33-35 of 77 both boxed" actually was** (the 8 chords e3 completes; each head's row and box centres in sp from the upper head):

| page, bar | heads at | production | e3 |
|---|---|---|---|
| p2 b47 Bsn | 0 and 1 | -0.24, 0.90 | -0.26, 1.03 |
| p3 b72 Bsn | 0 and 1 | -0.32, 0.84 | -0.35, 1.06 |
| p3 b78 Bsn | 0 and 1 | -0.24, 0.96 | -0.32, 0.52, 1.00 |
| p2 b44 Bsn | 0 and 1 | -0.10, 0.30, 0.61 | -0.21, 0.09, 0.78, 1.00 |
| p2 b46 Hn | 0 and 1 | -0.17, 0.67 | -0.22, 0.46, 0.79, 1.07 |
| p3 b67 Bsn | 0 and 1 | 0.23, 0.58 | 0.12, 0.72, 1.01 |
| p3 b74 Bsn | 0 and 1 | -0.15, 0.45, 0.80 | -0.18, 0.50, 0.79, 1.06 |
| p3 b49 Hn | 0 and 0.5 | 0.51 | 0.29, 0.45 |

- **Production did not miss the lower head in these chords.** It boxed it about 0.1 to 0.3 sp too high, so the 77-chord scorer, with its ±0.15 sp tolerance, did not count it.
- e3 moves that lower box down onto the row (p2 b47, p3 b72), or adds a duplicate box lower down (p2 b44, b46, p3 b67, b74, b78).
- So the side gain is mostly the scorer's tolerance plus duplicate boxes. It is not missing heads being found.
- Whether the pipeline already reads production's slightly high lower box as the right note was not measured: no pipeline read. Only p3 b49 (production one box, e3 two, a second apart) looks like a possible real second head, and that is my reading.
- **Lesson:** "both heads boxed" is a scorer count with a 0.15 sp tolerance. Before a box-count gain opens a pipeline test, count the boxes per head (one-to-one) and look at the crops; an overlap test hid 11 duplicates.

**Files:**
- Crops: `/Users/seanjohnson/Desktop/ReEngrave-manager-briefs/2026-12-14/2515-sheets/litolff-p2-new-hollow-boxes-e3.png`. Blue is e3's new box, red is production's hollow boxes, and boxes are numbered 00-10.
- Table: `benchmarks/box-part-alone-2026-12/results/round2-litolff-p2-new-hollow-e3.tsv`.

**Production weights sha256:** 2cb6eb3e00c2e96e… before and after; never written.

**Not run:**
- the whole-pipeline OFF/ON reads on Litolff p2+p3 and Brahms p1;
- `bar_truth` and `judged` scoring;
- the list of upper notes that moved a step.
All of these were stopped by the 10-box rule. No weights were routed and nothing was pushed to main.
