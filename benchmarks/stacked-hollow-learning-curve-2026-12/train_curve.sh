#!/usr/bin/env bash
# 2.509 learning curve -- one 1-epoch fine-tune per arm FROM PRODUCTION, the train_2.4b.sh recipe (imgsz 896 / batch 8 / workers 2 / mps /
# nice 10 / fliplr 0 flipud 0 hsv_h 0 hsv_s 0 / default mosaic+scale aug / save_period 1), seed 0, then the REVERSE graft arm B (production's
# class rows put back for every class except the hollow heads, idx 28-39) -> omr-weights/candidates/2509-<arm>-revB.pt.
# Production weights are read, never written.  One training at a time (lock + trap).  Writes runs/2.509/summary.txt.
#   ARMS="all third twothirds zero" nohup bash train_curve.sh > runs/2.509/train.log 2>&1 &
set -uo pipefail
MAIN=/Users/seanjohnson/Desktop/ReEngrave
WT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$WT"
R=$MAIN/runs/2.509
PROD=$MAIN/omr-weights/deepscoresv2-yolov8l-hollow-graft-shift09-2026-09-04.pt
MC=$WT/benchmarks/omr-labeling-survey-2026-09/merge_class_head.py
LOCK=$MAIN/library/_shared-records/.training-2.509.lock
ARMS="${ARMS:-all third twothirds zero}"
trap 'rm -f "$LOCK"' EXIT
trap 'rm -f "$LOCK"; kill 0; exit 143' INT TERM
echo "2.509 pid $$ $(date -u +%FT%TZ)" > "$LOCK"
SUM=$R/summary.txt
sha_before=$(shasum -a 256 "$PROD" | cut -c1-16)
echo "start $(date) prod sha $sha_before arms: $ARMS" >> $SUM
KEEP=$(python3 -c "
import json; n=json.load(open('$WT/tools/omr/training/deepscoresv2_208_classes.json'))
print(' '.join(sorted(set(n) - {n[i] for i in range(28, 40)})))")
SEEDS="${SEEDS:-0}"
for SEED in $SEEDS; do
for ARM in $ARMS; do
  t0=$(date +%s)
  RUN=$ARM-s$SEED
  rm -rf "$R/train/$RUN"
  PYTHONPATH="$WT" nice -n 10 python3 -m tools.omr.training.train_yolo \
    --data "$R/$ARM/catalog.yaml" --weights "$PROD" \
    --epochs 1 --imgsz 896 --batch 8 --workers 2 --device mps --patience 99 \
    --fliplr 0 --flipud 0 --hsv_h 0 --hsv_s 0 \
    --extra-kwargs '{"save_period": 1, "seed": '"$SEED"', "val": false, "plots": false}' --project "$R/train" --name "$RUN"
  rc=$?
  FT="$R/train/$RUN/weights/last.pt"
  OUT="$MAIN/omr-weights/candidates/2509-$RUN-revB.pt"
  if [ $rc -eq 0 ] && [ -f "$FT" ]; then
    python3 "$MC" --ft "$PROD" --base "$PROD" --out /dev/null --export-rows "$R/rows-prod-B.npz" --keep $KEEP > "$R/graft-$RUN.log" 2>&1
    python3 "$MC" --base "$FT" --import-rows "$R/rows-prod-B.npz" --out "$OUT" >> "$R/graft-$RUN.log" 2>&1
    cp "$FT" "$MAIN/omr-weights/candidates/2509-$RUN-raw.pt"
    rm -f "$R/train/$RUN/weights/epoch0.pt"
  fi
  echo "$RUN rc=$rc minutes=$(( ($(date +%s) - t0) / 60 )) out=$(ls -la "$OUT" 2>/dev/null | awk '{print $5}')" >> $SUM
done
done
echo "end $(date) prod sha $(shasum -a 256 "$PROD" | cut -c1-16) (before $sha_before)" >> $SUM
