# 2.579: the box part trained alone, a SECOND SEED on a copy. The box does not move onto its step.
`origin/lane-2.579` 5f0f6151b (`results/`: `controlA-chords-prod.txt`, `chords77-s1.{txt,tsv}`, `damage-s1.txt`,
`ef.{txt,json}`, `run-s1.txt`, `train-s1-results.csv`; `run_2579.sh`). Weights in scratch only
(`/private/tmp/claude-501/s/939606582134/scratchpad/l2579/cand-s1-e2.pt`), nothing under `omr-weights/`, nothing
routed, no pipeline read. Filed by the manager from the lane's text (Opus, 2026-12-17). The lane's numbers.

## Cause and lesson
THIS REPEATS 2.515 (Sean 2026-12-14 "Run it"; closed the same day: upper box still -0.22 to -0.25). MANAGER'S SLIP:
the brief was written from `docs/detector.md`, whose line "it has never been trained on its own" went stale when 2.515
closed, and Sean was told this kind of retraining "has never been tried". Lesson: when a lane closes a "never tried"
line the doc line changes in the same commit; a brief is written from the tree (`git log`, the ROADMAP row after the
one cited), not from a doc. Doc line corrected in this commit.

## Recipe
2.515's `train_box_only.py`, `assemble.py`, `tdiff.py`, `score_curve.py`, `damage.py` and built data, unchanged (hashes
identical). Seed 1 (2.515: seed 0), 5 epochs, cells at 16 px a staff space, AdamW lr 1e-4, BN statistics held; from a
scratch copy of production. Data: distill25 mix (564 cells) + 47 stacked pairs (2 of the 49 sit on a frozen-sample
page); 44 never-train cells removed.

## Controls, against production
- A: reproduces (27 of 77, upper box -0.21).
- B: only `model.22.cv2.*` conv and BN weight/bias differ (24 of 42 tensors); 0 BN running statistics; 0 outside. All
  5 epochs. Production sha unchanged.
- C: Brahms p0 identical on every family at IoU 0.3, every epoch; at IoU 0.5 hollow 26-27 against 29 (the minus-2
  limit), beam 38 / 38. Litolff p2 hollow boxes +10-13% (second boxes on heads already boxed, per 2.515).
- D, Sean's 77 chords: both heads boxed 34 / 35 / 36 / 35 / 34 (e0-e4) against 27, 0 lost; upper box -0.23 to -0.24
  against -0.21; lower +0.03 to +0.05 against +0.04.
- E, his 264 Litolff pp 2-3 notes of a half or longer, detector alone at 0.25 (boxed = a one-mark box covering half
  the ink): production 190 hollow / 21 black / 53 not boxed; e2 187 / 23 / 54; 2515-e1 187 / 24 / 53.
- F, 2.576's 22 one-step-off heads, box centre against the true step (0.10 floor): within half a step production 9,
  e2 7, 2515-e1 7; mean offset 0.74 / 0.75 / 0.75 steps; far heads 5 / 4 / 4; stacked 2 / 1 / 2.

## Verdict
On two seeds the box part learns (box loss 1.89 -> 1.79) and neither the upper box nor the one-step-off heads come
onto their step; the label does not improve either (E). WITH THE LABELS WE HAVE, RETRAINING IS CLOSED for where the
box sits (2.515, this) and for the label and score (2.509's eight tunes; 2.511 through the pipeline, +2 notes). What
is left for these heads is reading the head's place and kind from its ink after the detector.

## Side fact worth keeping (E)
The detector alone, at its normal bar, does not box 53 of his 264 hollow notes on these pages and labels 21 black; the
written file has 249 of 289 right (2.578's matching). Most of that distance is already made up by the readers after
the detector.

## Lane's own slips
First E pass used the bar-truth cell index (differs from the record's on 117 of 264); fixed by placing each mark by
the cell its ink sits in (production's boxes then reproduce on 153 of 157 cells). One `pgrep -f` wait loop was used.
