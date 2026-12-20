#!/bin/zsh
# 2.594 r3: OMR_ARC_END_AT_ITS_STEM re-adjudicated on top of the three round-1 switches, against them (on2)
S=/private/tmp/claude-501/s/939606582134/scratchpad/l2594; O=$S/r3/stem
cd /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a3459c862559eb4af
export OMR_SURYA_KEEP_ALIVE=0
export NOT_DROPPED_ON=OMR_NOT_DROPPED_FERMATA_ON_ITS_MARK,OMR_NOT_DROPPED_FERMATA_ON_THE_BAR_REST,OMR_NOT_DROPPED_ARC_OPEN_MARKED,OMR_ARC_END_AT_ITS_STEM
for p in brahms:1 litolff:2,3; do pl=${p%%:*}; pg=${p#*:}
python3 $S/arm.py $PWD /Users/seanjohnson/Desktop/ReEngrave-manager-briefs/2026-12-14/data_2594/$pl.on.gathered.record.json $pl stem $pg $O readj > $O/$pl.log 2>&1; echo "$pl rc=$?" >> $O/run.log; done
for pp in litolff:2 litolff:3 brahms:1; do pl=${pp%%:*}; pg=${pp#*:}
python3 -m tools.omr.staged.bar_truth score $O/$pl.stem.musicxml --plate $pl --page $pg --json $O/score_${pl}_$pg.json > $O/score_${pl}_$pg.txt 2>&1
python3 $S/tools/hid.py $S/r2/score_on2_${pl}_$pg.json $O/score_${pl}_$pg.json > $O/hid_${pl}_$pg.txt
python3 -m tools.omr.staged.bar_truth compare $S/r2/$pl.on2.musicxml $O/$pl.stem.musicxml --plate $pl --page $pg > $O/cmp_${pl}_$pg.txt 2>&1
done
for pl in litolff brahms; do python3 -m tools.omr.staged.judged score-file --doc $pl $S/r2/$pl.on2.musicxml $O/$pl.stem.musicxml > $O/judged_$pl.txt 2>&1; done
echo STEMDONE >> $O/run.log
