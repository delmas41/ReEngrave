#!/bin/bash
cd /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a2c66351c07609188 || exit 1
export OMR_SURYA_KEEP_ALIVE=0 OMP_NUM_THREADS=1
LOCK=/private/tmp/claude-501/reengrave-replay.lock
S=out/lane-report/s6h/control_summary.txt
for set in new old; do
  if [ $set = new ]; then SL=library/_shared-records/lane-2.378-slices-20261203; else SL=library/_shared-records/lane-2.369-r3-slices; fi
  until mkdir "$LOCK" 2>/dev/null; do sleep 30; done
  python3 -m tools.omr.staged.claim_order replay litolff 4 --slices /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a2c66351c07609188/$SL --env OMR_WORD_OWN_INK=0 --out out/lane-report/s6h/control_$set > out/lane-report/s6h/control_$set.log 2>&1
  echo "$set rc=$?" >> $S
  rmdir "$LOCK"
done
echo DONE >> $S
