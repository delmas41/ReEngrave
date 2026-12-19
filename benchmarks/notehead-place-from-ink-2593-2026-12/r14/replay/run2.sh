#!/bin/zsh
S=/private/tmp/claude-501/s/939606582134/scratchpad/r14/replay
until [ -f $S/DONE ]; do sleep 30; done
cd /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a9032957f80b2958c
export OMR_SURYA_KEEP_ALIVE=0 OMR_HEAD_PLACE_FROM_INK=1 OMR_ARC_KIND_FOLLOWS_GUESSED_HEAD=1 OMR_OPEN_ARC_CHORD_MEMBERS=1 OMR_CLEF_CHANGE_BAR_FROM_ITS_INK=1
/usr/bin/time -l python3 -u $S/readj14.py litolff ink $S/litolff-ink2 > $S/litolff-ink2.log 2>&1
echo "$(date +%H:%M:%S) litolff ink2 rc=$?" >> $S/STATUS.txt
touch $S/DONE2
