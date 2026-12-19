#!/bin/zsh
S=/private/tmp/claude-501/s/939606582134/scratchpad
LOCK=$S/small-gather.lock.d
until mkdir $LOCK 2>/dev/null; do sleep 60; done
echo "lane-2.593-r16 proof" > $S/small-gather.owner
trap 'rmdir $LOCK; touch $S/r16/proof/DONE' EXIT
cd /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ad45538b60db3ee15
export OMR_SURYA_KEEP_ALIVE=0
/usr/bin/time -l python3 -u $S/r16/proof_drive.py $PWD $S/r16/proof > $S/r16/proof/drive.log 2>&1
