#!/bin/bash
# 2.382: the shared lane report (exported-file changes + judged right->wrong) on the pages the count touched, under the machine lock.
cd /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a103d4ab5dbab17ce || exit 1
LOCK=/private/tmp/claude-501/reengrave-replay.lock
until mkdir "$LOCK" 2>/dev/null; do sleep 60; done
trap 'rmdir "$LOCK"' EXIT
LANE_REPORT_SAMPLE=out/print/flat-stem-2382/sample_touched.json OMR_SURYA_KEEP_ALIVE=0 python3 -m tools.omr.staged.lane_report \
  --flag OMR_FLAT_ON_A_HEAD_IS_ITS_STEM --from adjudicate --tag 20261127-night --workers 2 --out out/print/flat-stem-2382/lr_touched \
  > out/print/flat-stem-2382/lr_touched.log 2>&1
echo "DONE $(date +%T)" >> out/print/flat-stem-2382/lr_touched.log
