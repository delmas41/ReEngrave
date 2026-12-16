#!/bin/zsh
R=/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-aa01d195eebb42c4f
S=/private/tmp/claude-501/s/939606582134/scratchpad/2562
cd $R
python3 -u $S/variant.py $R litolff off
python3 -u $S/variant.py $R litolff on OMR_NEIGHBOUR_HEAD_NOT_A_VOICE
echo ALLDONE
