#!/bin/zsh
L=/private/tmp/claude-501/s/939606582134/scratchpad/l2637; AD=$L/arms3
cd /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ab48fc2588ec9eb7e
export PYTHONHASHSEED=0
for t in f013 f0259 f078 br014; do
  until grep -q "^$t exit" $AD/STATUS.txt 2>/dev/null; do sleep 20; done
  python3 $L/heights4.py $t > $L/h4.$t.log 2>&1
  TAGS=$t python3 $L/gain.py > $L/gain.$t.txt 2>&1
  rm -f $AD/$t.unset.mini-record.json
  echo "$t done $(date +%T)" >> $L/r3.STATUS
done
echo ALL >> $L/r3.STATUS
