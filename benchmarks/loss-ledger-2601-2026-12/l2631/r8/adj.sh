#!/bin/zsh
# round 8: adjudicate each saved record ONCE on this tree (default switches), keep the result for the round
W=/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a05e008ccf64705bb
S=/private/tmp/claude-501/s/939606582134/scratchpad
O=$S/l2631/r8/adj
cd $W
for spec in "f013:$S/fs-title-1222/f013.gathered.json:0,1,3" "f0259:$S/fs-title-1222/f0259.gathered.json:0,2,5,9" "f078:$S/fs-title-1222/f078.gathered.json:0,7,8" "br014:$S/probe-AY/records/br014.gathered.record.json:0,1,4"; do
  n=${spec%%:*}; rest=${spec#*:}; rec=${rest%:*}; pg=${rest##*:}
  [ -f $O/$n.r8.result.pkl ] && continue
  until [ $(df -g / | tail -1 | awk '{print $4}') -gt 30 ]; do sleep 60; done
  PYTHONPATH=$W nice -n 10 python3 benchmarks/loss-ledger-2601-2026-12/l2631/r8/tr.py $n r8 $rec $pg $O > $O/$n.log 2>&1
done
echo done > $O/ALLDONE
