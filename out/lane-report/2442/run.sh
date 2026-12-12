#!/bin/bash
# ROADMAP 2.442 page read: OFF vs OMR_STEM_ENDS_AT_ITS_OWN_BEAM=1, Litolff 4, 7, 12 + Brahms 18, --from adjudicate, tag 20261210-night (STAGED).
WT=/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a3d3d7f39b431882d
OUT=$WT/out/lane-report/2442
cd "$WT" || exit 1
export OMR_SURYA_KEEP_ALIVE=0 OMRNED_PYTHON=/Users/seanjohnson/Desktop/ReEngrave/.venv-omrned/bin/python
while [ "$(ps -eo command | grep -cE '[t]ools.omr.staged.lane_report|[b]ycause_arm')" -ge 1 ]; do sleep 30; done
echo '{"what": "2.442 read", "seed": 1212, "n_per_plate": 3, "record_tag": "20261210-night", "plates": {"litolff": {"candidates": [1,4,7,12], "pages": [4,7,12], "context_pages": [1]}, "brahms": {"candidates": [0,18], "pages": [18], "context_pages": [0]}}}' > $OUT/sample.json
echo "tree $(git rev-parse HEAD) started $(date)"
LANE_REPORT_SAMPLE=$OUT/sample.json python3 -m tools.omr.staged.lane_report --from adjudicate --plates litolff,brahms --workers 2 --tag 20261210-night \
  --flag OMR_STEM_ENDS_AT_ITS_OWN_BEAM --out $OUT/A > $OUT/A.log 2>&1
echo "lane_report exit $?"
grep -v "^$" $OUT/A/report.txt 2> /dev/null | cut -c1-400
for p in litolff brahms; do for arm in off on; do
  f=$OUT/A/work/$p.$arm.mini-record.json
  [ -f "$f" ] && { echo "-- judged score $p $arm"; python3 -m tools.omr.staged.judged score "$f" --doc $p 2>&1 | tail -3 | cut -c1-300; }
done; done
echo "finished $(date)"
