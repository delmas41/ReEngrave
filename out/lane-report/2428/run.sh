#!/bin/bash
# ROADMAP 2.428 page read, OFF vs ON (STAGED, --from adjudicate). Litolff p2 p4, Brahms p0 p1.
WT=/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-af4680eed49ced522
OUT=$WT/out/lane-report/2428
cd "$WT" || exit 1
export OMR_SURYA_KEEP_ALIVE=0 OMRNED_PYTHON=/Users/seanjohnson/Desktop/ReEngrave/.venv-omrned/bin/python
while [ "$(ps -eo command | grep -cE '[t]ools.omr.staged.lane_report|[b]ycause_arm')" -ge 2 ]; do sleep 120; done
echo "tree $(git rev-parse HEAD) started $(date)" > $OUT/summary.txt
LANE_REPORT_SAMPLE=$OUT/sample.json python3 -m tools.omr.staged.lane_report --from adjudicate --cell-map master --plates litolff,brahms \
  --workers 2 --tag 20261210-night --flag OMR_KEY_READ_BEFORE_FILL --out $OUT/A > $OUT/A.log 2>&1
echo "lane_report exit $?" >> $OUT/summary.txt
grep -v "^$" $OUT/A/report.txt 2>/dev/null | cut -c1-400 >> $OUT/summary.txt
for p in litolff brahms; do for arm in off on; do
  f=$OUT/A/work/$p.$arm.mini-record.json
  [ -f "$f" ] && { echo "-- judged score $p $arm"; python3 -m tools.omr.staged.judged score "$f" --doc $p 2>&1 | tail -8 | cut -c1-300; } >> $OUT/summary.txt
done; done
echo "finished $(date)" >> $OUT/summary.txt
