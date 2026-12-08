#!/bin/bash
# stage 6h: re-save slices, one plate at a time, under the replay lock (released between plates)
cd /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a2c66351c07609188 || exit 1
export OMR_SURYA_KEEP_ALIVE=0 OMP_NUM_THREADS=1
LOCK=/private/tmp/claude-501/reengrave-replay.lock
S=out/lane-report/s6h/resave_summary.txt
for plate in litolff brahms; do
  waited=0
  got=0
  while [ $got -eq 0 ]; do
    if mkdir "$LOCK" 2>/dev/null; then got=1; else
      sleep 30; waited=$((waited+30))
      if [ $waited -ge 5400 ]; then break; fi
    fi
  done
  if [ $got -eq 0 ]; then echo "$plate: LOCK NOT FREE in 90 min; owed" >> $S; continue; fi
  echo "$plate: lock taken after ${waited}s, $(date +%H:%M:%S), load $(uptime | sed 's/.*averages: //')" >> $S
  t0=$(date +%s)
  python3 benchmarks/claim-order-2026-12/stage6h_resave.py $plate > out/lane-report/s6h/resave_$plate.log 2>&1
  rc=$?
  rmdir "$LOCK"
  echo "$plate: rc=$rc, $(( $(date +%s)-t0 )) s, lock released $(date +%H:%M:%S)" >> $S
  tail -3 out/lane-report/s6h/resave_$plate.log >> $S
done
echo DONE >> $S
