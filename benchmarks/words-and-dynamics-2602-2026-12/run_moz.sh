#!/bin/zsh
L=/private/tmp/claude-501/s/939606582134/scratchpad/small-gather.lock.d
until mkdir $L 2>/dev/null; do sleep 60; done
echo lane-2.602 > /private/tmp/claude-501/s/939606582134/scratchpad/small-gather.owner
cd /Users/seanjohnson/Desktop/ReEngrave
mkdir -p /private/tmp/claude-501/s/939606582134/scratchpad/r2602/moz/cell-maps
OMR_SURYA_KEEP_ALIVE=0 PYTHONPATH=/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a575f3812c5637000 /usr/bin/python3 -m tools.omr.staged.cell_map build library/editions/mozart/symphony-40-in-g-minor-k550/mozart--symphony-40-in-g-minor-k550--barenreiter-neue-mozart-1957--imslp273434.pdf --pages 0,6,7 --root /private/tmp/claude-501/s/939606582134/scratchpad/r2602/moz/cell-maps > /private/tmp/claude-501/s/939606582134/scratchpad/r2602/moz/build.txt 2>&1
OMR_SURYA_KEEP_ALIVE=0 /usr/bin/python3 /private/tmp/claude-501/s/939606582134/scratchpad/r2602/run_moz.py > /private/tmp/claude-501/s/939606582134/scratchpad/r2602/moz/log.txt 2>&1
echo $? > /private/tmp/claude-501/s/939606582134/scratchpad/r2602/moz/exit
rmdir $L
touch /private/tmp/claude-501/s/939606582134/scratchpad/r2602/moz/DONE
