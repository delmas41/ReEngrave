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
