#!/bin/zsh
S=/private/tmp/claude-501/s/939606582134/scratchpad/r12
cd /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a9032957f80b2958c
for v in allon arckind openarc; do
  a=1; o=1; [ $v = arckind ] && a=0; [ $v = openarc ] && o=0
  OMR_SURYA_KEEP_ALIVE=0 OMR_HEAD_PLACE_FROM_INK=1 OMR_ARC_KIND_FOLLOWS_GUESSED_HEAD=$a OMR_OPEN_ARC_CHORD_MEMBERS=$o OMR_CLEF_CHANGE_BAR_FROM_ITS_INK=1 \
    python3 -u $S/readj.py $S/radj-$v > $S/radj-$v.log 2>&1
  echo "$(date +%H:%M:%S) $v rc=$?" >> $S/RADJ.txt
done
echo "$(date +%H:%M:%S) RADJ DONE" >> $S/RADJ.txt
