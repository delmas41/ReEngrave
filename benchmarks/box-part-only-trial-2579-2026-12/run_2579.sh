#!/usr/bin/env bash
# 2.579: 2.514's smallest experiment, run on a COPY of production in scratch -- the same recipe and hook as 2.515 (train_box_only.py,
# copied unchanged from origin/lane-2.515), the same built data (runs/2.515/data, copied into scratch with paths rewritten), a NEW seed (1;
# 2.515 ran seed 0 only).  Order: control A (production through the 77-chord scorer must give 27 of 77, upper -0.21, else STOP);
# train 5 epochs (2-hour watchdog); assemble each epoch onto the copy (only model.22.cv2.* replaced); control B file check on raw and
# assembled; D (77 chords) and C (damage, Brahms p0 IoU .3/.5 + Litolff p2 counts) on every epoch; keep only the best epoch's file
# (control B passes; upper box median nearest 0; tie -> more chords boxed) and delete the rest.  Nothing written under omr-weights/.
#   nohup bash run_2579.sh > $S/run.log 2>&1 &
set -uo pipefail
MAIN=/Users/seanjohnson/Desktop/ReEngrave
WT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"; cd "$WT"
B=benchmarks/box-part-only-trial-2579-2026-12
S=/private/tmp/claude-501/s/939606582134/scratchpad/l2579
PRODSRC=$MAIN/omr-weights/deepscoresv2-yolov8l-hollow-graft-shift09-2026-09-04.pt
PROD=$S/prod_copy.pt
SEED=${SEED:-1}; RUN=s$SEED
mkdir -p $S
echo "start $(date) prod sha $(shasum -a 256 $PRODSRC | cut -c1-16)"
[ -f $PROD ] || cp $PRODSRC $PROD
echo "copy sha $(shasum -a 256 $PROD | cut -c1-16)"
# ---- control A
PYTHONPATH="$WT" nice -n 10 python3 $B/score_curve.py $S/cA PROD=$PROD > $S/cA.log 2>&1
cat $S/cA/summary.txt
if ! grep -q "^PROD both(all) heads boxed: 27 of 77" $S/cA/summary.txt || ! grep -q "^PROD upper box centre minus head centre (sp): n=51 median -0.21" $S/cA/summary.txt; then
  echo "CONTROL A DOES NOT REPRODUCE -- STOP"; exit 2; fi
echo "CONTROL A reproduces"
# ---- data: 2.515's built set, copied, paths rewritten
if [ ! -f $S/data/catalog.yaml ]; then
  mkdir -p $S/data; cp -R $MAIN/runs/2.515/data/images $MAIN/runs/2.515/data/labels $S/data/
  for f in train.txt val.txt catalog.yaml; do sed "s#$MAIN/runs/2.515/data#$S/data#g" $MAIN/runs/2.515/data/$f > $S/data/$f; done
fi
echo "data: train $(wc -l < $S/data/train.txt) val $(wc -l < $S/data/val.txt) images $(ls $S/data/images | wc -l)"
( cd $MAIN/runs/2.515/data && find images labels -type f | sort | xargs shasum | shasum ) > $S/data_hash_2515.txt
( cd $S/data && find images labels -type f | sort | xargs shasum | shasum ) > $S/data_hash_copy.txt
echo "data identical to 2.515's: $(cmp -s $S/data_hash_2515.txt $S/data_hash_copy.txt && echo yes || echo NO)"
# ---- train (2-hour watchdog)
t0=$(date +%s)
rm -rf "$S/train/$RUN"
PYTHONPATH="$WT" nice -n 10 python3 $B/train_box_only.py --data $S/data/catalog.yaml --weights $PROD --project $S/train --name $RUN \
  --epochs 5 --imgsz 640 --batch 4 --seed $SEED &
TP=$!
( sleep 7200; kill $TP 2>/dev/null && echo "WATCHDOG: training killed at 2 hours" ) &
WD=$!
wait $TP; rc=$?
kill $WD 2>/dev/null
echo "trained rc=$rc minutes=$(( ($(date +%s) - t0) / 60 ))"
W=$S/train/$RUN/weights
rm -f $W/last.pt $W/best.pt
ARGS="PROD=$PROD"
for f in $(ls $W/epoch*.pt | sort -V); do
  e=$(basename $f .pt | sed 's/epoch//'); OUT=$S/cand-$RUN-e$e.pt
  echo "== epoch $e raw file check"; python3 $B/tdiff.py $PROD $f
  python3 $B/assemble.py $PROD $f $OUT
  echo "== epoch $e assembled file check"; python3 $B/tdiff.py $PROD $OUT
  rm -f $f
  ARGS="$ARGS $RUN-e$e=$OUT"
done
PYTHONPATH="$WT" nice -n 10 python3 $B/score_curve.py $S/score $ARGS > $S/score.log 2>&1
PYTHONPATH="$WT" nice -n 10 python3 $B/damage.py $S/score $ARGS > $S/damage.log 2>&1
echo "end $(date) minutes=$(( ($(date +%s) - t0) / 60 )) prod sha $(shasum -a 256 $PRODSRC | cut -c1-16) copy sha $(shasum -a 256 $PROD | cut -c1-16)"
