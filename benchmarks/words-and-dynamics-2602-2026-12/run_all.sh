#!/bin/zsh
S=/private/tmp/claude-501/s/939606582134/scratchpad
L=$S/small-gather.lock.d
until mkdir $L 2>/dev/null; do sleep 60; done
echo lane-2.602 > $S/small-gather.owner
cd /Users/seanjohnson/Desktop/ReEngrave
export OMR_SURYA_KEEP_ALIVE=0
mkdir -p $S/r2602/moz/cell-maps
(cd /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a575f3812c5637000 && /usr/bin/python3 -m tools.omr.staged.cell_map build library/editions/mozart/symphony-40-in-g-minor-k550/mozart--symphony-40-in-g-minor-k550--barenreiter-neue-mozart-1957--imslp273434.pdf --pages 0,6,7 --root $S/r2602/moz/cell-maps > $S/r2602/moz/build.txt 2>&1)
/usr/bin/python3 $S/r2602/run_moz.py > $S/r2602/moz/log.txt 2>&1; echo moz $? > $S/r2602/all_exit
/usr/bin/python3 $S/r2602/run_nt.py > $S/r2602/run_nt.log 2>&1; echo nt $? >> $S/r2602/all_exit
rmdir $L
touch $S/r2602/ALL_DONE
