#!/bin/zsh
cd /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a3459c862559eb4af
export OMR_SURYA_KEEP_ALIVE=0
for p in brahms:1 litolff:2,3; do pl=${p%%:*}; pg=${p#*:}
python3 /private/tmp/claude-501/s/939606582134/scratchpad/l2594/arm.py $PWD /Users/seanjohnson/Desktop/ReEngrave-manager-briefs/2026-12-14/data_2594/$pl.on.gathered.record.json $pl off $pg /private/tmp/claude-501/s/939606582134/scratchpad/l2594/r2 readj > /private/tmp/claude-501/s/939606582134/scratchpad/l2594/r2/off.$pl.log 2>&1; echo "$pl rc=$?" >> /private/tmp/claude-501/s/939606582134/scratchpad/l2594/r2/run.log; done
echo R2DONE >> /private/tmp/claude-501/s/939606582134/scratchpad/l2594/r2/run.log
