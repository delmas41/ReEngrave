# 2.503 — a labelling batch for stacked hollow heads. BUILT, NOT OFFERED: the labelling question to Sean was withdrawn.

Manager-written from the lane's reports of 2026-12-14 (the lane's Write of this file was refused by a hook). Branch `lane-2.503`.
No file under `tools/` changed; no weights, no flag.

## Cause, and the lesson
2.502 found the detector's box for the UPPER of two stacked hollow heads sits short and high, and the manager concluded "the
labels own it" and asked Sean to label. **That was an inference, not a measurement.** Tested here against Sean's own boxes:
the upper box sits high even on cells the detector was TRAINED on with his full-height boxes. Lesson (DECISIONS 2026-12-14):
before Sean is asked for labelling hours, measure the fault where the detector already has such labels; CLAUDE.md section 4
already says the rest -- measure the mark, not its box.

## The batch (kept, unoffered)
`~/Desktop/ReEngrave-manager-briefs/2026-12-13/2503-batch/` (22 MB): `cells/` 70 PNGs, `cells.json`, empty `detections/`,
empty `verdicts/`, `batch_config.json`, `START.txt`, `SAMPLE_SHEET.png`. 64 cells with a stacked hollow pair by the lane's
finder (73 pairs counted; the finder misses about half and has false ones -- true count unknown, short of the 150 aimed for),
6 with no hollow head. 36 pages: Litolff 1870, Brahms (Breitkopf), Schumann 3 (Peters 1887), Mozart 40 (Breitkopf). None a
measured page (checked against `sample.json`, `held-out.json`). The lane looked at 48 of the 64 and dropped 12 false ones.
Inference match: three cells re-cut with `prepare_pages` match the batch PNGs byte for byte; the full `run_staged` recorder
passed on the first build and stalled on the rebuilt one (machine load) -- NOT re-verified. Blank canvas: an ink finder reached
27 of 90 of Sean's own hollow heads and 27 of its 81 suggestions sat on one, so no pre-fill. NOT verified:
`batch_config.json` against the labelling server (`_parse_batch_config` needs `known_classes`).
Open, never put to Sean: where two heads fuse at the rim, do the two boxes overlap on the rim (the batch note assumes this) or
split it.

## The test: production detector against Sean's existing boxes (`label_vs_detector.py`, `.tsv`, `summary.txt`)
Pairs from the label files (two `noteheadHalf*` boxes, x-centres within 0.8 mean widths, y-centres 0.7-2.2 mean heights apart):
24 in trained-on cells, 14 validated, 41 in neither list (v24: 7). The manager's count and the lane's agree; 9 of 10 looked at
are two hollow heads on one stem. Tested: 30 pairs (16 trained-on, 7 validated, 7 never-seen), 14 single heads as the control.
Production graft, CPU, conf 0.25, `imgsz_for_cell`; boxes matched one to one by overlap; unit = staff space (Sean's box
height / estimate = 1.00). Detector minus Sean, median, staff spaces:
| head, split | n | no box | top | bottom | centre |
|---|---|---|---|---|---|
| upper, trained-on | 16 | 2 | -0.26 | -0.16 | -0.24 |
| upper, validated | 7 | 4 | -0.04 | 0.00 | +0.04 |
| upper, never-seen | 7 | 3 | -0.21 | +0.01 | -0.07 |
| lower, all | 29 | 4 | -0.08 | +0.12 | +0.03 |
| single, all (control) | 14 | 2 | -0.12 | +0.06 | -0.04 |
READ (manager): a quarter of a space is half a step. On trained cells the upper box is that high; labels of this kind do not
own it. The upper head goes unboxed in 2 of 16 trained against 7 of 14 unseen: finding the head follows the labels. Small n.

## Retrain recipe (written by the lane, NOT RUN; nothing here is verified)
`verdicts_to_yolo_labels` (dry run first; never re-run on an existing version) -> recompute OnLine/InSpace
(`benchmarks/omr-labeling-hollow4-2026-10/recompute_line_space.py`) -> `complete_with_teacher.py` (production teacher, conf
0.25, human hollow boxes win) -> train from production as `train_2.4b.sh` (imgsz 896, 1 epoch) -> `build_reverse_graft.py`.
Known from 2.4b: a 1-epoch fine-tune deleted beams, ledger lines and ties in the conv weights; row grafts moved 0 boxes.
Fixed test if ever run: `--through adjudicate` against a copy of production on Litolff p2 + p3 and Brahms p1 -- at least 60 of
Sean's 77 chords right (39 now), no chord right -> wrong, judged right -> wrong 0, no class lost.
