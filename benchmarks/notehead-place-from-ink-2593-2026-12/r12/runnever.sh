#!/bin/zsh
S=/private/tmp/claude-501/s/939606582134/scratchpad/r12
until grep -q "rc=" $S/B4OFF.txt 2>/dev/null; do sleep 20; done
rm -f $S/NEVER.txt
cd /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a9032957f80b2958c
OMR_SURYA_KEEP_ALIVE=0 OMR_HEAD_PLACE_FROM_INK=1 OMR_ARC_KIND_FOLLOWS_GUESSED_HEAD=1 OMR_OPEN_ARC_CHORD_MEMBERS=1 OMR_CLEF_CHANGE_BAR_FROM_ITS_INK=1 \
  python3 -u $S/replay_never.py $S/never > $S/never.log 2>&1
echo rc=$? >> $S/NEVER.txt
