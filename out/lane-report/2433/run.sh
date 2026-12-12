#!/bin/bash
# ROADMAP 2.433 page read: OFF vs S1+S2 ON, Litolff 4, 10 + Brahms 4, 5, --from gather, tag 20261210-night (STAGED).
WT=/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a8c090dbdf0b069da
OUT=$WT/out/lane-report/2433
cd "$WT" || exit 1
export OMR_SURYA_KEEP_ALIVE=0 OMRNED_PYTHON=/Users/seanjohnson/Desktop/ReEngrave/.venv-omrned/bin/python
while [ "$(ps -eo command | grep -cE '[t]ools.omr.staged.lane_report|[b]ycause_arm')" -ge 2 ]; do sleep 120; done
echo '{"what": "2.433 read 1", "seed": 1211, "n_per_plate": 2, "record_tag": "20261210-night", "plates": {"litolff": {"candidates": [4,10], "pages": [4,10], "context_pages": [4]}, "brahms": {"candidates": [4,5], "pages": [4,5], "context_pages": [4]}}}' > $OUT/sample.json
echo "tree $(git rev-parse HEAD) started $(date)"
LANE_REPORT_SAMPLE=$OUT/sample.json python3 -m tools.omr.staged.lane_report --from gather --cell-map master --plates litolff,brahms --workers 2 --tag 20261210-night \
  --flag OMR_STAFF_LINE_CLAIM --flag OMR_BEAMS_FROM_THE_RAW_PAGE --out $OUT/A > $OUT/A.log 2>&1
echo "lane_report exit $?"
grep -v "^$" $OUT/A/report.txt 2> /dev/null | cut -c1-400
for p in litolff brahms; do for arm in off on; do
  f=$OUT/A/work/$p.$arm.mini-record.json
  [ -f "$f" ] && { echo "-- judged score $p $arm"; python3 -m tools.omr.staged.judged score "$f" --doc $p 2>&1 | tail -8 | cut -c1-300; }
done; done
echo "finished $(date)"
