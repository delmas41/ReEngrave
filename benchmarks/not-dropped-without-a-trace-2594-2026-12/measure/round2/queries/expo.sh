#!/bin/zsh
# export-only arms from the round-2 OFF readj records: TAG then env assignments (switches); scores, hid, newmarks vs off
cd /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a3459c862559eb4af
export OMR_SURYA_KEEP_ALIVE=0
TAG=$1; shift
for pl in litolff brahms; do OUTX=/private/tmp/claude-501/s/939606582134/scratchpad/l2594/r2/$pl.$TAG.musicxml env $@ python3 /private/tmp/claude-501/s/939606582134/scratchpad/l2594/tools/tr.py /private/tmp/claude-501/s/939606582134/scratchpad/l2594/r2/$pl.off.readj.record.json /private/tmp/claude-501/s/939606582134/scratchpad/l2594/tools/q_save.py > /private/tmp/claude-501/s/939606582134/scratchpad/l2594/r2/$pl.$TAG.log 2>&1; done
for pp in litolff:2 litolff:3 brahms:1; do pl=${pp%%:*}; pg=${pp#*:}
python3 -m tools.omr.staged.bar_truth score /private/tmp/claude-501/s/939606582134/scratchpad/l2594/r2/$pl.$TAG.musicxml --plate $pl --page $pg --json /private/tmp/claude-501/s/939606582134/scratchpad/l2594/r2/score_${TAG}_${pl}_$pg.json > /private/tmp/claude-501/s/939606582134/scratchpad/l2594/r2/score_${TAG}_${pl}_$pg.txt 2>&1
if [[ $TAG != off ]]; then
python3 /private/tmp/claude-501/s/939606582134/scratchpad/l2594/tools/hid.py /private/tmp/claude-501/s/939606582134/scratchpad/l2594/r2/score_off_${pl}_$pg.json /private/tmp/claude-501/s/939606582134/scratchpad/l2594/r2/score_${TAG}_${pl}_$pg.json > /private/tmp/claude-501/s/939606582134/scratchpad/l2594/r2/hid_${TAG}_${pl}_$pg.txt
python3 /private/tmp/claude-501/s/939606582134/scratchpad/l2594/tools/newmarks.py /private/tmp/claude-501/s/939606582134/scratchpad/l2594/r2/score_off_${pl}_$pg.json /private/tmp/claude-501/s/939606582134/scratchpad/l2594/r2/score_${TAG}_${pl}_$pg.json > /private/tmp/claude-501/s/939606582134/scratchpad/l2594/r2/newmarks_${TAG}_${pl}_$pg.txt
python3 -m tools.omr.staged.bar_truth compare /private/tmp/claude-501/s/939606582134/scratchpad/l2594/r2/$pl.off.musicxml /private/tmp/claude-501/s/939606582134/scratchpad/l2594/r2/$pl.$TAG.musicxml --plate $pl --page $pg > /private/tmp/claude-501/s/939606582134/scratchpad/l2594/r2/cmp_${TAG}_${pl}_$pg.txt 2>&1
fi; done
echo EXPDONE $TAG
