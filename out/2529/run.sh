#!/bin/bash
M=/Users/seanjohnson/Desktop/ReEngrave
WT=$M/.claude/worktrees/agent-ad0fcca848d200c9c
PDF=$M/library/editions/mozart/symphony-40-in-g-minor-k550/mozart--symphony-40-in-g-minor-k550--barenreiter-neue-mozart-1957--imslp273434.pdf
cd $WT
export OMR_SURYA_KEEP_ALIVE=0 OMRNED_PYTHON=$M/.venv-omrned/bin/python
for arm in off on; do
  if [ $arm = on ]; then export OMR_STAFF_COURSE=1; else unset OMR_STAFF_COURSE; fi
  D=$WT/out/2529/$arm; mkdir -p $D
  python3 -m tools.omr.staged $PDF --pages 5-6 --weights auto --out $D/rec.json --musicxml $D/o.musicxml > $D/run.log 2>&1
  echo "$arm rc=$?" >> $WT/out/2529/summary.txt
done
echo ALLDONE >> $WT/out/2529/summary.txt
