**Question 6 in brief:** the record does not close this road. The part of the detector that decides where a box's edges go has never been trained on its own. The smallest honest test: train only that part of production at the size the detector actually sees (16 px per staff space). Everything else stays fixed, so no class can be lost. Then measure the upper box on Sean's 77 chords. If the upper box is still 0.15 staff space or more too high, retraining on our labels cannot fix it, and the question is closed for good. Expect little from it: two of today's lanes (2.506, 2.509) point away from both the size and the labels.

---

# 2.514: what it would take to retrain where the detector places and completes a box, without losing any class

Read-only study, 2026-12-14, branch `lane-2.514` off `origin/main` 64c86e6ba. "Not found" means a search of `benchmarks/`, `docs/`, ROADMAP, DECISIONS, `tools/omr/training/` and the named lane branches found nothing.

**Words used below:**
- **Box part** (`model.22.cv2.*`): decides where a box's four edges go. It is one shared piece used for every kind of mark.
- **Class rows** (`model.22.cv3.{0,1,2}.2`): decide what kind of mark a box is. There is one row per kind.
- **Features**: everything before those two parts, that is, how the model "sees" the ink.
- **Graft**: copy some kinds' class rows from one weights file into another, with no training.
- **Fine-tune**: more training on our labelled cells.
- **Epoch**: one pass over those cells. Ours are about 10–31 training steps.
- **Freeze**: hold some parts fixed while the rest trains.
- **BN statistics**: running averages the model keeps of its own inputs. A plain freeze still lets them drift.
- **Staff space shown**: how many pixels one staff space is in the picture the model actually receives.

## Cause and process lesson

**The class loss has never been explained, only worked around.** Fifteen experiments each changed one knob, and every one lost classes:
- number of epochs
- learning rate
- warm-up
- freezing
- teacher boxes
- real DeepScores rehearsal
- BN statistics
- the staff space shown

None changed what they all shared: the class rows keep learning on cells where most of the ink is unlabelled.

The graft works by putting class rows back by hand. But a graft can only swap per-kind rows, and the box part has none. So the box part has never been retrained on its own. That is the one road the record leaves open.

**Process lesson: the weights file outranks a lane's notes.** 2.509 step 0 says production's box part comes from the 09-03 ship. The weights file says it comes from `round5-sweep/distill25/epoch0` (DECISIONS 2026-09-29, 2.34; checked again today, see §2). 2.509's conclusion still holds, because the labels that actually trained the box part also sit on the step. Its stated reason does not.

**A second out-of-date line, not edited here (read-only lane; for the manager):** `docs/detector.md` says the class loss is "in the last layer only."
- That was measured on a fine-tune of the pre-hollow base (DECISIONS 2026-09-29).
- For fine-tunes started from production it is false. Putting production's class rows back restores nothing (the 2.4b re-assembly). In 2.509's `damage.txt`, every arm with production's class rows put back scores the same as the plain fine-tune, within 1–2 boxes.
- Every future tune starts from production (DECISIONS 2026-09-29, option A). So a full fine-tune can no longer be rescued by a graft.

## 1. The class loss: experiments, findings, withdrawals, never tried

| where | started from | what was varied | found | standing |
|---|---|---|---|---|
| Phase 3.4 (`omr-phase3.4b/comparison-trained-v4.md`) | DSv2 base | 208 → 214 classes | the class part was reset by a class-count mismatch | explained; `train_yolo.py` now refuses it |
| July clef tune, v5/v6 (`catalog-versions.txt` header) | base | clef-heavy cells | dense-page noteheads 2506 → 114 | v5/v6 kept out |
| 09-03 hollow ship (`SHIP_RESULTS.md`) | pre-hollow `imgsz2048-ft-30ep` | 1 epoch, imgsz 896, v1–v4 doubled + v7 + v8 | half notes 8 → 27; 28 classes kept | shipped; it survived "because of what v7/v8 CONTAINED" (ROUND5 §2) |
| Round 3 (`ROUND3_COMPLETENESS.md`; chronicle) | 09-03 ship | completed labels (+114% boxes) | moved the result about 3% | labels ruled out as the main cause |
| Round 4 (`ROUND5_METHOD` §1; `FORGETTING_2026-09-04.md`) | 09-03 ship | 3 / 5 / 10 epochs; imgsz 512 | tie, slur, beam, dot, flat, whole rest drop to exactly 0; median confidence rose | stands |
| Round 5, eleven arms (`ROUND5_METHOD` §2; `run_method_sweep.sh`) | pre-hollow base | warm-up off; lr 1e-5; backbone frozen (`freeze=10`); teacher boxes at .50 / .25 (up to 3,417 boxes, 450 of them beams); dense ratio | 10–12 classes left in every arm | stands |
| Round 5 graft (ROUND5 §3, §3b; commit c20928c57) | – | base class rows put back for 201 classes, plus a confidence floor | 28 classes, 0 lost; passed all three gates | **shipped 09-04 = today's production** |
| DSv2 rehearsal (`omr-dsv2-rehearsal-2026-09/FINDINGS.md`) | base and 09-03 ship | real DeepScores pages mixed in (69,016 labelled beams), 5 epochs | same classes at 0 after one epoch, while training on labelled beams; hollow gain undone | stands |
| Round 6 specialists (`ROUND6_SPECIALISTS`) | base / ship, `freeze=22` | one detector per symbol | "each loses its own class because the labels are incomplete" | **WITHDRAWN 2026-09-29** (DECISIONS; `REST_SPECIALIST_EXPERIMENT.md`) |
| Round 7, `freeze=22` (`ROUND7_FREEZE22`, commit 74fcb3f70) | 09-03 ship | only `model.22` trainable, both box part and class part, 5 epochs | 8 classes at 0 | retires every freeze setting: "the head must be edited, not trained" |
| Rest re-run (`REST_SPECIALIST` §1) | ship, `freeze=22` | completed / painted labels | rests do not collapse; the graft tool never restores the box part | stands; flagged, not fixed |
| 09-29 weights question (DECISIONS; `omr-weights-ab-2026-09` §5) | – | file comparison, production vs distill25 e0 | only the six class-row tensors differ; 127 vs 0 beams | true for a tune of the base only |
| 2.4b (`omr-labeling-hollow4-2026-10/FINDINGS.md`) | production | + v24; grafts; class rows put back; BN statistics put back; BN statistics frozen | graft gains 0; plain tune 91.5% hollow but beams 63 → 11; putting rows back restores nothing; frozen statistics is worse (beams 0), "the class loss lives in the trained conv weights" | KILLED 10-13 |
| 2.110 scale (`origin/lane-2.110-train-scale:…/FINDINGS.md`) | production | staff space shown 48 vs 16, 1 epoch | at 16 px beams kept (0.78 vs 0.80); ledger lines 0.45 vs 0.71, time signatures 0.38 vs 0.79, hollow 34% vs 74% | "NOT SUPPORTED" as the single cause; 1 seed, about 10 steps |
| 2.509 learning curve (`origin/lane-2.509:…/results/damage.txt`) | production | 0 / 16 / 34 / 49 pairs, 2 seeds | every arm, including zero pairs: beam 40 → 20–23 of 50, ledger lines 177 → 139–165 of 248, time signatures 40 → 23–28 of 50 | stands: the recipe causes the loss, not the data |

**What is ruled out:**
- It is a real loss, not a confidence shift (ROUND5 §1).
- Not warm-up, learning rate, a backbone freeze, label completeness, teacher boxes, real rehearsal, BN statistics alone, or the staff space alone.

**Where it lives:**
- For a tune of the base, in the class rows.
- For a tune of production, in the conv weights.
- What every arm shared: the class part trains on cells with 41–61% unboxed ink (`UNBOXED-AUDIT.md`). The DSv2 rehearsal arm shows it happens even when the class is labelled.

**Never tried (not found):**
1. Training the box part alone, with the class part, features and BN statistics all fixed.
2. Changing the loss: a lower class-loss weight, weights per class, or not counting unlabelled ink as background. `train_yolo.py` has `--cls` and `--box` (lines 319–322), but no run in the benchmarks used them.
3. Using the teacher's class scores everywhere as soft targets, instead of teacher boxes above a cut.
4. More than one epoch at 16 px, or sizes varied around 16; rehearsal at imgsz 2048.
5. Measuring where any fine-tune places each kind's boxes, not just whether a box is present.

## 2. The graft: which part of production comes from which run

I compared every tensor in production against the two candidate sources:

| part | vs distill25 epoch0 | vs 09-03 ship |
|---|---|---|
| features, layers 0–21 (510 tensors) | 0 differ | 348 differ |
| **box part** `cv2.*` (42) | **0** | **30** |
| DFL (1) | 0 | 0 |
| class part, hidden layers (36) | 0 | 24 |
| class rows `cv3.*.2` (6) | 6 | 6 |

- **Features, box part and the class part's hidden layers** come from distill25 epoch 0 (`weights-lineage.json`; `run_method_sweep.sh` lines 147–149). It is one epoch from the pre-hollow `imgsz2048-ft-30ep`, at imgsz 896, on:
  - v1–v4 (doubled) and v13–v22
  - plus every production box at confidence 0.25 that no human box overlaps
- **Class rows**: 201 kinds come from the 09-03 ship, and 7 notehead kinds from distill25 with a confidence floor (ROUND5 §3b).
- So 2.509's lineage note (`step0.py` lines 4–8) is wrong. But distill25 holds 19 upper stacked pairs whose boxes sit on the step (median −0.01 staff space, `step0.txt`). So "the labels do not teach the high box" still stands.

**Why a graft carries class scores but never box placement:**
- Class rows are one per kind, so a single kind can be swapped.
- The box part has no per-kind rows. One predictor draws every box.
- Swapping it moves every kind's boxes at once, and puts it on features it was never trained with (2.4b caveats; REST_SPECIALIST §1).
- The 09-29 "intended graft" also swapped the features. It read 17 hollow heads against production's 31 (DECISIONS 09-29, option A).

**Was the box part ever tuned alone, at the inference size? Not found.** The nearest runs:
- `freeze=22` trained the box part and the class part together at about 48 px; it lost classes through the class part.
- 2.110 trained the whole network at 16 px for one epoch; it never measured where stacked upper heads are boxed.
- 2.509 trained the whole network at 896; the upper box stayed −0.20 to −0.26 staff space in every arm.

## 3. The scale: 48 px in training against 16 px in use

**Training side (measured):**
- Cells are cut with the staff spanning 400 px, so a staff space of 100 px, and cells are about 12 spaces tall (`omr-detector-scale/RESULTS.md`).
- The training loader shrinks the longest side to 896.
- 2.110 measured the result with the real loader: 28 / 48.2 / 72.7 px (10th percentile / median / 90th percentile). Only 5.5% of cells fall in 8–22 px (`verify_shown.json`).
- Random resizing during training multiplies that by 0.5–1.5. No training code mentions staff space.

**Inference side (measured):**
- `yolo_detector.imgsz_for_cell` sets 16 px per staff space (`TARGET_STAFF_SPACE_PX`), measured at 16.0 on both plates.

**The DeepScores base:**
- Trained on whole pages at imgsz 2048, at "a couple of dozen pixels" per staff space (an estimate, not measured).
- It reads well at 8–22 px and breaks into fragments above about 25 px (measured; `RESULTS.md` response curve; `yolo_detector.py` lines 195–217).

So production's features and box part were tuned for one epoch at about three times the size they are used at. That is measured. That this causes the class loss or the high box is inferred, and both tests went against it:
- 2.110: at matched size, beams are kept but other classes are lost.
- 2.506: shown larger at inference (20 / 24 / 32 px), the upper box stays −0.17 to −0.21 staff space. This is weak evidence against scale owning the high box.

`docs/detector.md` says nothing about training scale (not found). The round-5 imgsz-512 arm, about 27 px by my arithmetic, lost the same classes.

**For a box-only tune at 16 px to be safe for every class, all four must hold:**
1. Every tensor except `cv2.*` stays identical to production, BN statistics included. A plain freeze lets the statistics drift; in 2.4b they alone moved ledger lines 27 → 128.
2. Every kind the pipeline uses has a box target. Without one, its boxes drift freely. The distill25 mix supplies production's own boxes as targets.
3. Each kind's box placement on Sean's truth must not move, checked at IoU 0.5 and not only 0.3. Box counts per kind must hold too, because moved boxes change which overlapping boxes survive.
4. Cells are shown at 16 px without white padding. 2.110's padded arm was worse on every class.

## 4. Data already in hand, with no new labelling

| set | cells | boxes | status |
|---|--:|--:|---|
| v1–v4 | 161 | 1,340 | in the training catalog |
| v13–v21 + v22 | 430 | 2,531 | in the training catalog |
| catalog total | 591 (495 train / 96 check) | 3,871 by hand | `_catalog_summary.json` |
| `user-labeled-distill25` | same cells | + production's own boxes | trained production's features and box part |
| v24 | 100 | 90 hollow heads + production boxes | not admitted (2.4b) |
| v5/v6, v7/v8, v9–v12, v23 | – | – | kept out on purpose (`catalog-versions.txt`) |

- **Stacked pairs**: 51 in all label sets, 49 usable, in 40 cells (Litolff 12, Simrock 10, Tchaikovsky v12 8, Mahler 4). Sean's upper boxes sit on the step (median −0.03 staff space) (2.509 `step0.txt`).
- **2.503's 70-cell batch** is cut but unlabelled, so it is not in hand.
- **2.510's cutter** labels 95.1% of the 1,474 truth heads (88.8% clean). But its only bar truth is on test pages: Litolff p2, p3 and Brahms p1 (`DO_NOT_TRAIN.txt`).
  - It needs Sean's bar truth on other pages: per bar, each head's pitch and whether it is hollow or black.
  - Litolff candidates: p13, p5, p7, p12, p15.
- **Pages that never train:**
  - Sean's held-out test pages (`held-out.json`, 2026-10-08): Brahms 317803 idx 0 and 1, Litolff 984073 idx 2 and 3, Simrock 405834 idx 4.
  - The frozen sample, per 2.510: Litolff 4, 6, 8–11, 16; Brahms 4, 5, 8, 12, 14, 19, 25. Whether these pages already sit in v1–v22 is not checked and is open.
- **Known leaks:**
  - Production trained on 19 cells of Brahms idx 1 and 7 cells of Litolff idx 3 (2.112; `INVENTORY.json`).
  - 9 Litolff idx 1 test cells are in v13 (2.110).
  - 2.504 missed the idx 3 leak; 2.509 found it.
  - Brahms idx 0 and Litolff idx 2 are clean.
  - The guard is `benchmarks/omr-second-detector-2026-10/leakage_guard.py`.

## 5. The control before new weights touch a page

Run in this order, cheapest first. Each can fail:

1. **File check (seconds).** Compare the new weights with production. Only `cv2.*` may differ. Any other tensor different, BN statistics included, is a fail.
2. **Every class, detector only (about 10 min, 2.509 `damage.py`).** Use Brahms 317803 idx 0, Sean's full hand truth (1,566 boxes, never trained on). Production's line from `control/damage-prod.txt`:
   - beam 40/50, ledgerLine 177/248, tie 47/84, slur 63/69, flag 39/42
   - augmentationDot 130/131, accidental 41/41, rest 16/16, timeSig 40/50
   - black heads 378/378, hollow 33/33

   **Pass:** every family at production minus 2 matches or better, at IoU 0.3 and at IoU 0.5 (production's IoU-0.5 line computed in the same run). Litolff p2 box counts per family within 10% of production (beam 164, ledgerLine 613, tie 114, …). This check can fail: every 2.509 arm fails it.
3. **The stacked chords (about 10 min, 2.509 `score_curve.py`).** On Sean's 77:
   - both heads boxed on at least 27 chords
   - at most 3 lost
   - upper box from −0.21 to −0.07 staff space or better (−0.07 is the share 2.509's rough ink probe gives the print itself)
4. **Sean's test.** Run GATHER and ADJUDICATE (`--through adjudicate`) with the new weights against a copy of production (DECISIONS 09-29), on Litolff p2 + p3 and Brahms p0. Score by first loss against his bar truth. No answer that was right may become wrong.

## 6. The smallest experiment

**What trains:** only production's box part.

**What is held fixed:** everything else, with BN statistics held as well (the pattern of 2.4b's `train_bnfrozen.py`). `train_yolo.py` has no switch for one part of `model.22`, so this needs a small training hook under `benchmarks/`.

**Data:**
- the distill25 mix, so every kind of mark has a box target
- plus the 49 usable pairs
- held-out and frozen-sample pages removed, checked by `leakage_guard.py`
- cells shown at 16 px using 2.110's `build_packed.py`

**How long:**
- Several epochs. One epoch is about 10–31 steps and moved nothing in 2.509. With the class part fixed, more epochs cannot lose a class.
- 2.509's one-epoch arms took 8–31 minutes each on this Mac. The 16 px pictures are smaller, so 5 epochs is about an hour (an estimate).
- Plus about 20 minutes for controls 1–3.

**What closes the question for good:**
- Control 1 clean and the upper box still at −0.15 staff space or worse on Sean's 77: the high upper box cannot be retrained from our labels. The fix then belongs to reading the head's place from its ink and the staff lines (2.510's approach).
- Control 2 fails: one shared box part cannot be tuned for one shape, and the road is closed for that reason instead.

**Optional 15-minute side check, no training:** run the same chord scorer with the pre-hollow `imgsz2048-ft-30ep` weights. It tells whether the high box was already in the DeepScores base, or came in with our 896 tune.

**What it cannot fix:**
- The missing second head: 17 of the 43 wrong chords. That is a class-score question; 2.267 found the partner head is seen just under the 0.25 cut.
- Tchaikovsky's partial head boxes (2.508): there are no Tchaikovsky 4 labels, and v12 is excluded.
- It targets only the "one step too high" rows: 14 + 4 of Sean's 43 wrong chords (2.497).

## The file comparison I ran (read-only)

The script is `tdiff_2514.py` (beside this file). Tensors differing, by part (features / box part / DFL / class hidden layers / class rows):

| production vs | features | box part | DFL | class hidden | class rows |
|---|---|---|---|---|---|
| distill25 e0 | 0/510 | 0/42 | 0/1 | 0/36 | 6/6 |
| 09-03 ship | 348/510 | 30/42 | 0/1 | 24/36 | 6/6 |
| pre-hollow | 349/510 | 30/42 | 0/1 | 24/36 | 6/6 |

## Side check (run 2026-12-14)
Scorer: 2.509 `score_curve.py`, CPU, conf 0.25, hollow-class boxes. One copy in `scratchpad/s2509/` adds the lower-box median and the same measure for any notehead class. Control reproduces: production 27 of 77, upper -0.21. Production sha 2cb6eb3e before and after; nothing written under `omr-weights/`. Output: `scratchpad/s2509/out/`, `run.log`.
- production: both heads boxed 27 of 77; upper box centre minus head row median -0.21 sp (n 51); lower +0.04 (n 33). Any notehead class: upper -0.20 (n 53), lower +0.04 (n 38).
- pre-hollow `imgsz2048-ft-30ep`: both heads boxed 5 of 77; upper -0.20 (n 18); lower +0.02 (n 12). Any notehead class: upper -0.12 (n 35), lower +0.07 (n 23).
- 09-03 ship: both heads boxed 22 of 77; upper -0.20 (n 42); lower +0.06 (n 30). Any notehead class: upper -0.18 (n 47), lower +0.06 (n 33).
Reading: the high upper box was already in the DeepScores base before any of our 896 tunes (-0.20 on its few hollow boxes, n 18). It is inherited, not brought in by our training. Counting its black-class boxes too, the base sits a little less high (-0.12), so our tunes may have added a few hundredths at most.
