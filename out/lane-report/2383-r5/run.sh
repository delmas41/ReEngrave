#!/bin/bash
W=/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-af299f48b4c121a78
D=$W/out/lane-report/2383-r5
cd $W
LOCK=/private/tmp/claude-501/reengrave-replay.lock
MINE=0
trap 'if [ $MINE = 1 ]; then rmdir $LOCK; fi' EXIT
while true; do
  if [ ! -d $LOCK ] && ! ps ax -o command | grep -v grep | grep -E 'loving-hellman-5d6a6a.*scratchpad/run_' >/dev/null; then
    if mkdir $LOCK 2>/dev/null; then MINE=1; break; fi
  fi
  echo "waiting $(date)" >> $D/progress.txt
  sleep 300
done
echo "lock taken $(date)" >> $D/progress.txt
export OMR_SURYA_KEEP_ALIVE=0
export OMRNED_PYTHON=/Users/seanjohnson/Desktop/ReEngrave/.venv-omrned/bin/python
LANE_REPORT_SAMPLE=$D/sample.json python3 -m tools.omr.staged.lane_report --from gather --cell-map master --plates litolff --workers 2 --tag 20261202-night --flag OMR_INK_GATE_NAMED_INK --flag OMR_INK_GATE_MORE_DECIDERS --out out/lane-report/2383-r5/A > $D/run.log 2>&1
echo "exit $?" >> $D/progress.txt
echo DONE >> $D/progress.txt
