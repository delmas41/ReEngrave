#!/bin/zsh
cd /private/tmp/claude-501/s/939606582134/scratchpad/l2594/r4/moz
W=/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a3459c862559eb4af
export OMR_SURYA_KEEP_ALIVE=0
true
python3 $W/benchmarks/not-dropped-without-a-trace-2594-2026-12/measure/round3/queries/probe.py $W $PWD/moz_1_11.gathered.json $PWD/probe_moz_stem.json OMR_ARC_END_AT_ITS_STEM=1 > probe.log 2>&1
echo "probe rc=$?" > summary.txt
tail -3 probe.log >> summary.txt
