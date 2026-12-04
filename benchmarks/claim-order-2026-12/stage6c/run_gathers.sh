#!/bin/bash
# ROADMAP 2.378 stage 6c: OMR_BRACKET_OWN_INK off and on, one page-gather at a time under the shared machine lock, then the shared lane report on what changed in the written file.
# Unattended (nohup). Brahms p8 + context p0 and Litolff p2 + context p1 (`out/lane-report/s6c/short-sample.json`: a development control, not the frozen sample).
# Each gather takes the lock with its OWN mkdir (polls every 30 s) and releases it right after; the adjudicate/export arms and the report run outside it (no OCR, no detector).
cd "$(dirname "$0")/../../.." || exit 1
L=/private/tmp/claude-501/reengrave-replay.lock
export OMR_SURYA_KEEP_ALIVE=0
export LANE_REPORT_SAMPLE=$PWD/out/lane-report/s6c/short-sample.json
D=out/lane-report/s6c; W=$D/work
mkdir -p $W
FL="--flag OMR_BRACKET_OWN_INK=0:1"
echo "$(date) started" >> $D/run.log
for P in "litolff 2" "brahms 8"; do set -- $P
  for ARM in off on; do
    until mkdir $L 2>/dev/null; do sleep 30; done
    echo "$(date) lock taken for $1 $ARM" >> $D/run.log
    python3 benchmarks/claim-order-2026-12/stage6c/gather_arm.py $1 $ARM >> $D/run.log 2>&1 || echo "GATHER $1 $ARM FAILED" >> $D/run.log
    rmdir $L
    echo "$(date) lock released after $1 $ARM" >> $D/run.log
  done
done
for P in "litolff 2" "brahms 8"; do set -- $P
  for ARM in off on; do
    python3 -m tools.omr.staged.lane_report arm --tag 20261029-night --work $W --from gather $FL --plate $1 --arm $ARM --pages $2 --gathered $W/$1.$ARM.gathered.record.json > $W/$1.$ARM.log 2>&1 || echo "ARM $1 $ARM FAILED" >> $D/run.log
  done
done
python3 -m tools.omr.staged.lane_report $FL --plates litolff,brahms --from gather --cell-map master --workers 1 --reuse --out $D/report > $D/report.log 2>&1
echo "EXIT $?" >> $D/report.log
echo FINISHED >> $D/run.log
