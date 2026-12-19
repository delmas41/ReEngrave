#!/bin/zsh
L=/private/tmp/claude-501/s/939606582134/scratchpad/small-gather.lock.d
until mkdir $L 2>/dev/null; do sleep 60; done
echo lane-2.602 > /private/tmp/claude-501/s/939606582134/scratchpad/small-gather.owner
cd /Users/seanjohnson/Desktop/ReEngrave
OMR_SURYA_KEEP_ALIVE=0 /usr/bin/python3 /private/tmp/claude-501/s/939606582134/scratchpad/r2602/run_moz.py > /private/tmp/claude-501/s/939606582134/scratchpad/r2602/moz/log.txt 2>&1
echo $? > /private/tmp/claude-501/s/939606582134/scratchpad/r2602/moz/exit
rmdir $L
touch /private/tmp/claude-501/s/939606582134/scratchpad/r2602/moz/DONE
