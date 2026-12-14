#!/bin/bash
# ROADMAP 2.488 confirming read (manager's ask): Simrock p4+p6, arm OFF = main defaults, arm ON = grid + C-bar flags. One small read at a time.
set -uo pipefail
WT=/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a8747536611ee856d
OUT=$WT/out/2488/gather
SIM=/Users/seanjohnson/Desktop/ReEngrave/library/editions/dvorak/symphony-9-op95/dvorak--symphony-9-op95--simrock-1894--imslp405834.pdf
cd "$WT" || exit 2
export OMR_SURYA_KEEP_ALIVE=0 OMRNED_PYTHON=/Users/seanjohnson/Desktop/ReEngrave/.venv-omrned/bin/python
echo "$(date -u +%FT%TZ) start off $(git rev-parse HEAD)" >> $OUT/run.log
env OMR_FIRST_BAR_AT_OPENING_RULE=0 OMR_C_CLEF_BAR_IN_ITS_BOX=0 python3 -m tools.omr.staged "$SIM" --pages 4,6 --weights auto --out $OUT/sim46-off.record.json > $OUT/off.stdout.txt 2> $OUT/off.stderr.txt
echo "$(date -u +%FT%TZ) exit $? off" >> $OUT/run.log
env OMR_FIRST_BAR_AT_OPENING_RULE=1 OMR_C_CLEF_BAR_IN_ITS_BOX=1 python3 -m tools.omr.staged "$SIM" --pages 4,6 --weights auto --out $OUT/sim46-on.record.json > $OUT/on.stdout.txt 2> $OUT/on.stderr.txt
echo "$(date -u +%FT%TZ) exit $? on" >> $OUT/run.log
echo ALLDONE >> $OUT/run.log
