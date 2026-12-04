#!/bin/bash
# ROADMAP 2.378 stage 6i: the runs still owed, queued AFTER the manager's gate (2026-12-04): wait until BOTH s6k's summary.txt and any file under s6c/report exist, or until 07:30
# (whichever is first); then the second Part 1 probe and the Litolff p2 sweep, one at a time, each taking the shared lock itself, with a 5-minute sleep after each release.
A=/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/a410a5170703a885d/out/lane-report/s6k/summary.txt
B=/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/aee90d7bb359af99a/out/lane-report/s6c/report
cd /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-abb96d4c4000e6aa3 || exit 9
export OMR_SURYA_KEEP_ALIVE=0
until { [ -e "$A" ] && [ -n "$(find "$B" -type f 2>/dev/null | head -1)" ]; } || [ "$(date +%H%M)" -ge 0730 -a "$(date +%H%M)" -lt 1200 ]; do sleep 60; done
benchmarks/claim-order-2026-12/stage6i_lockrun.sh out/lane-report/s6i/part1_trace2.log python3 benchmarks/claim-order-2026-12/stage6i_trace2.py litolff 4 out/lane-report/s6i/part1_trace2.json
sleep 300
python3 benchmarks/claim-order-2026-12/stage6i_sweep.py litolff 2 out/lane-report/s6i/sweep_litolff_p2 > out/lane-report/s6i/sweep_litolff_p2.log 2>&1
sleep 300
echo "gated runs done $(date)" > out/lane-report/s6i/gated_done.txt
