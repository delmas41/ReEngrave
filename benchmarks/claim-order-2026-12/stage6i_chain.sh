#!/bin/bash
# ROADMAP 2.378 stage 6i: the order sweep over the five sample pages, one page after another (each takes and releases the shared replay lock itself).
cd /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-abb96d4c4000e6aa3 || exit 9
export OMR_SURYA_KEEP_ALIVE=0
for pp in "litolff 2" "brahms 8" "litolff 4" "litolff 8" "brahms 5"; do
  set -- $pp
  python3 benchmarks/claim-order-2026-12/stage6i_sweep.py "$1" "$2" "out/lane-report/s6i/sweep_$1_p$2" > "out/lane-report/s6i/sweep_$1_p$2.log" 2>&1
done
echo "chain done $(date)" > out/lane-report/s6i/chain_done.txt
