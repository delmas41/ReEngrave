#!/bin/zsh
# 2.589 r2: wait for lane 2.588's small gather driver (pid 79851) to exit, then run this lane's OFF/ON small gather.
while kill -0 79851 2>/dev/null; do sleep 30; done
cd /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a59c7d1f19ab8a823
ONLY_ARM=off OMR_SURYA_KEEP_ALIVE=0 python3 -u /private/tmp/claude-501/s/939606582134/scratchpad/l2589/r2/run_r2.py /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a59c7d1f19ab8a823 /private/tmp/claude-501/s/939606582134/scratchpad/l2589/r2 OMR_HAIRPIN_REACH_ISOLATED_WITHOUT_POINT_MARKS,OMR_HAIRPIN_TIP_NOT_BLOCKED_BY_BARLINE_INK > /private/tmp/claude-501/s/939606582134/scratchpad/l2589/r2/driver.off.log 2>&1 &
ONLY_ARM=on OMR_SURYA_KEEP_ALIVE=0 python3 -u /private/tmp/claude-501/s/939606582134/scratchpad/l2589/r2/run_r2.py /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a59c7d1f19ab8a823 /private/tmp/claude-501/s/939606582134/scratchpad/l2589/r2 OMR_HAIRPIN_REACH_ISOLATED_WITHOUT_POINT_MARKS,OMR_HAIRPIN_TIP_NOT_BLOCKED_BY_BARLINE_INK > /private/tmp/claude-501/s/939606582134/scratchpad/l2589/r2/driver.on.log 2>&1 &
wait

