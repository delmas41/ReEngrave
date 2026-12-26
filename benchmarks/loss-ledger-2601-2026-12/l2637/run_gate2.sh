#!/bin/zsh
L=/private/tmp/claude-501/s/939606582134/scratchpad/l2637; AD=$L/arms2
cd /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ab48fc2588ec9eb7e
export PYTHONHASHSEED=0
for t in f013 f0259 f078 br014; do
  until grep -q "^$t exit" $AD/STATUS.txt 2>/dev/null; do sleep 15; done
  TAGS=$t python3 $L/gate2.py $AD unset $L/items.$t.unset.json $L/rows2.$t.json > $L/gate2.$t.log 2>&1
  python3 $L/classify.py $L/items.$t.unset.json $L/rows2.$t.json $L/cls2.$t.json > $L/cls2.$t.log 2>&1
  echo "$t done $(date +%T)" >> $L/gate2.STATUS
done
echo ALL >> $L/gate2.STATUS
