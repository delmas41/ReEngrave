#!/bin/bash
# ROADMAP 2.407 r3 page read (STAGED GATHER --from gather): Litolff 2, 13, 16; same tag/arms as 2.419's read.
# OFF = main defaults; ON = OMR_BEAMS_READ_ON_THE_PAGE + OMR_DYNAMIC_HOLDS_ITS_LETTERS_BY_INK.
WT=/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a5262d29db14f1fd0
BASE=$WT/out/lane-report/2407r3
cd "$WT" || exit 1
export OMR_SURYA_KEEP_ALIVE=0
export OMRNED_PYTHON=/Users/seanjohnson/Desktop/ReEngrave/.venv-omrned/bin/python
echo "tree $(git rev-parse HEAD) queued $(date)" > $BASE/progress.txt
echo '{"what": "2.407 r3", "seed": 1210, "n_per_plate": 3, "record_tag": "20261202-night", "plates": {"litolff": {"candidates": [2,13,16], "pages": [2,13,16], "context_pages": [1]}}}' > $BASE/sample.json
while [ "$(ps -eo command | grep -cE '[t]ools.omr.staged.lane_report|[b]ycause_arm')" -ge 2 ]; do sleep 120; done
echo "started $(date)" >> $BASE/progress.txt
LANE_REPORT_SAMPLE=$BASE/sample.json python3 -m tools.omr.staged.lane_report --from gather --cell-map master --plates litolff --workers 2 \
    --tag 20261202-night --flag OMR_BEAMS_READ_ON_THE_PAGE --flag OMR_DYNAMIC_HOLDS_ITS_LETTERS_BY_INK --out $BASE/A > $BASE/A.log 2>&1
rc=$?
{
  echo "lane_report exit $rc"
  grep -v "^$" $BASE/A/report.txt 2> /dev/null | cut -c1-400
  for arm in off on; do
    f=$BASE/A/work/litolff.$arm.mini-record.json
    [ -f "$f" ] && { echo "-- judged score litolff $arm"; python3 -m tools.omr.staged.judged score "$f" --doc litolff 2>&1 | tail -8 | cut -c1-300; }
  done
  if [ "$rc" != "0" ]; then tail -40 $BASE/A.log | cut -c1-300; fi
} > $BASE/summary.txt 2>&1
echo "done $(date) exit $rc" >> $BASE/progress.txt
