#!/bin/zsh
cd /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a1525fb55ea258946
export OMR_SURYA_KEEP_ALIVE=0 NOT_DROPPED_ON=""
A=benchmarks/not-dropped-without-a-trace-2594-2026-12/measure/arm.py
O=/private/tmp/claude-501/s/939606582134/scratchpad/l2595
OMR_ARC_TWO_AT_ONE_NOTE=1 python3 $A $PWD /private/tmp/claude-501/s/939606582134/scratchpad/data/brahms.on.gathered.record.json brahms on 1 $O/on readj > $O/on.brahms.log 2>&1
python3 -m tools.omr.staged.bar_truth score $O/on/brahms.on.musicxml --plate brahms --page 1 --json $O/on/score_brahms_1.json > $O/on/score_brahms_1.txt 2>&1
python3 benchmarks/ties-and-slurs-2595-2026-12/measure/count.py $O/on/brahms.on.musicxml $O/on/score_brahms_1.json $O/on/items_brahms_1.json > $O/on/count_brahms_1.txt 2>&1
python3 -m tools.omr.staged.judged score $O/on/brahms.on.readj.record.json --doc brahms > $O/on/judged_brahms.txt 2>&1
python3 -m tools.omr.staged.judged score $O/base/brahms.base.readj.record.json --doc brahms > $O/base/judged_brahms.txt 2>&1
python3 -m tools.omr.staged.check > $O/check.txt 2>&1
python3 -m pytest -q -p no:cacheprovider tools/omr/tests -k "arc or tie or slur" > $O/arc_tests.txt 2>&1
echo ALLDONE2 > $O/summary2.txt
