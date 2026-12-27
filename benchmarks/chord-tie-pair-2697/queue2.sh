#!/bin/bash
S=/private/tmp/claude-501/s/939606582134/scratchpad/lane-2697
until grep -q "^QUEUE DONE" $S/runs/queue.log; do sleep 20; done
export LANE_DUMP=1
$S/drive.sh "f013:3 f078:8" "both"
echo QUEUE2 DONE
