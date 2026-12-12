#!/bin/bash
# ROADMAP 2.432 page read, OFF vs ON (STAGED INFER, --from adjudicate). Brahms p10 p11 p12 (+ context p0).
WT=/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a3ac04b1027493b6f
OUT=$WT/out/lane-report/2432
cd "$WT" || exit 1
export OMR_SURYA_KEEP_ALIVE=0 OMRNED_PYTHON=/Users/seanjohnson/Desktop/ReEngrave/.venv-omrned/bin/python
while [ "$(ps -eo command | grep -cE '[t]ools.omr.staged.lane_report|[b]ycause_arm')" -ge 2 ]; do sleep 120; done
echo "tree $(git rev-parse HEAD) started $(date)" > $OUT/summary.txt
LANE_REPORT_SAMPLE=$OUT/sample.json python3 -m tools.omr.staged.lane_report --from adjudicate --plates brahms \
  --workers 2 --tag 20261210-night --flag OMR_FILL_KEEPS_OWN_KEY --out $OUT/A > $OUT/A.log 2>&1
echo "lane_report exit $?" >> $OUT/summary.txt
grep -v "^$" $OUT/A/report.txt 2>/dev/null | cut -c1-400 >> $OUT/summary.txt
for arm in off on; do
  f=$OUT/A/work/brahms.$arm.mini-record.json
  [ -f "$f" ] && { echo "-- judged score brahms $arm"; python3 -m tools.omr.staged.judged score "$f" --doc brahms 2>&1 | tail -8 | cut -c1-300; } >> $OUT/summary.txt
done
echo "finished $(date)" >> $OUT/summary.txt
