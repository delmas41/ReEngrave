#!/usr/bin/env bash
# 2.509: after train_curve.sh writes its "end" line, score every candidate: Sean's 77 chords (specialist: hollow boxes only) and the
# class-deletion box counts (whole model, Litolff p2 + Brahms p0).  CPU, nice 10.  Writes runs/2.509/score/.
set -uo pipefail
MAIN=/Users/seanjohnson/Desktop/ReEngrave; R=$MAIN/runs/2.509
WT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"; cd "$WT"
until grep -q "^end " $R/summary.txt; do sleep 60; done
C=$MAIN/omr-weights/candidates
ARGS="PROD=$MAIN/omr-weights/deepscoresv2-yolov8l-hollow-graft-shift09-2026-09-04.pt"
for f in $(ls $C/2509-*-revB.pt | sort); do n=$(basename $f .pt); ARGS="$ARGS ${n#2509-}=$f"; done
DARGS="$ARGS"
for f in $(ls $C/2509-all-s*-raw.pt $C/2509-zero-s0-raw.pt 2>/dev/null); do n=$(basename $f .pt); DARGS="$DARGS ${n#2509-}=$f"; done
PYTHONPATH="$WT" nice -n 10 python3 benchmarks/stacked-hollow-learning-curve-2026-12/score_curve.py $R/score $ARGS > $R/score.log 2>&1
PYTHONPATH="$WT" nice -n 10 python3 benchmarks/stacked-hollow-learning-curve-2026-12/damage.py $R/score $DARGS > $R/damage.log 2>&1
echo "scored $(date)" >> $R/summary.txt
