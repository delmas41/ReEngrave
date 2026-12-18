#!/bin/zsh
cd /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a3459c862559eb4af
export OMR_SURYA_KEEP_ALIVE=0
export NOT_DROPPED_ON=OMR_NOT_DROPPED_FERMATA_ON_ITS_MARK,OMR_NOT_DROPPED_FERMATA_ON_THE_BAR_REST,OMR_NOT_DROPPED_ARC_OPEN_MARKED,OMR_ARC_END_BY_INK
for p in brahms:1 litolff:2,3; do pl=${p%%:*}; pg=${p#*:}
python3 /private/tmp/claude-501/s/939606582134/scratchpad/l2594/arm.py $PWD /Users/seanjohnson/Desktop/ReEngrave-manager-briefs/2026-12-14/data_2594/$pl.on.gathered.record.json $pl ink $pg /private/tmp/claude-501/s/939606582134/scratchpad/l2594/r2/ink readj > /private/tmp/claude-501/s/939606582134/scratchpad/l2594/r2/ink/$pl.log 2>&1; echo "$pl rc=$?" >> /private/tmp/claude-501/s/939606582134/scratchpad/l2594/r2/ink/run.log; done
for pp in litolff:2 litolff:3 brahms:1; do pl=${pp%%:*}; pg=${pp#*:}
python3 -m tools.omr.staged.bar_truth score /private/tmp/claude-501/s/939606582134/scratchpad/l2594/r2/ink/$pl.ink.musicxml --plate $pl --page $pg --json /private/tmp/claude-501/s/939606582134/scratchpad/l2594/r2/ink/score_${pl}_$pg.json > /private/tmp/claude-501/s/939606582134/scratchpad/l2594/r2/ink/score_${pl}_$pg.txt 2>&1
python3 /private/tmp/claude-501/s/939606582134/scratchpad/l2594/tools/hid.py /private/tmp/claude-501/s/939606582134/scratchpad/l2594/r2/score_on2_${pl}_$pg.json /private/tmp/claude-501/s/939606582134/scratchpad/l2594/r2/ink/score_${pl}_$pg.json > /private/tmp/claude-501/s/939606582134/scratchpad/l2594/r2/ink/hid_${pl}_$pg.txt
python3 -m tools.omr.staged.bar_truth compare /private/tmp/claude-501/s/939606582134/scratchpad/l2594/r2/$pl.on2.musicxml /private/tmp/claude-501/s/939606582134/scratchpad/l2594/r2/ink/$pl.ink.musicxml --plate $pl --page $pg > /private/tmp/claude-501/s/939606582134/scratchpad/l2594/r2/ink/cmp_${pl}_$pg.txt 2>&1
done
echo INKDONE >> /private/tmp/claude-501/s/939606582134/scratchpad/l2594/r2/ink/run.log
