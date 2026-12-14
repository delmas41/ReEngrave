#!/usr/bin/env bash
# 2.515: train the box part alone (train_box_only.py), assemble every saved epoch onto production (assemble.py), file-check both
# the raw epoch and the assembled candidate (tdiff.py), then score every candidate: Sean's 77 chords (score_curve.py) and every class
# on Brahms p0 at IoU 0.3 and 0.5 + Litolff p2 counts (damage.py).  Production is read only (sha before/after).  One training at a time.
#   SEED=0 nohup bash run_2515.sh > runs/2.515/run-s0.log 2>&1 &
set -uo pipefail
MAIN=/Users/seanjohnson/Desktop/ReEngrave
WT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"; cd "$WT"
B=benchmarks/box-part-alone-2026-12
R=$MAIN/runs/2.515; SEED=${SEED:-0}; RUN=s$SEED
PROD=$MAIN/omr-weights/deepscoresv2-yolov8l-hollow-graft-shift09-2026-09-04.pt
C=$MAIN/omr-weights/candidates
LOCK=$MAIN/library/_shared-records/.training-2.515.lock
trap 'rm -f "$LOCK"' EXIT
echo "2.515 pid $$ $(date -u +%FT%TZ)" > "$LOCK"
echo "start $(date) prod sha $(shasum -a 256 $PROD | cut -c1-16)"
t0=$(date +%s)
rm -rf "$R/train/$RUN"
PYTHONPATH="$WT" nice -n 10 python3 $B/train_box_only.py --data $R/data/catalog.yaml --weights $PROD --project $R/train --name $RUN \
  --epochs 5 --imgsz 640 --batch 4 --seed $SEED
echo "trained rc=$? minutes=$(( ($(date +%s) - t0) / 60 ))"
ARGS="PROD=$PROD"
for f in $(ls $R/train/$RUN/weights/epoch*.pt | sort -V); do
  e=$(basename $f .pt | sed 's/epoch//'); OUT=$C/2515-$RUN-e$e.pt
  echo "== epoch $e raw file check"; python3 $B/tdiff.py $PROD $f
  python3 $B/assemble.py $PROD $f $OUT
  echo "== epoch $e assembled file check"; python3 $B/tdiff.py $PROD $OUT
  ARGS="$ARGS $RUN-e$e=$OUT"
done
PYTHONPATH="$WT" nice -n 10 python3 $B/score_curve.py $R/score-$RUN $ARGS > $R/score-$RUN.log 2>&1
PYTHONPATH="$WT" nice -n 10 python3 $B/damage.py $R/score-$RUN $ARGS > $R/damage-$RUN.log 2>&1
echo "end $(date) minutes=$(( ($(date +%s) - t0) / 60 )) prod sha $(shasum -a 256 $PROD | cut -c1-16)"
