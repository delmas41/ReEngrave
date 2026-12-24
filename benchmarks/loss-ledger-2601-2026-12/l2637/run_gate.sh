#!/bin/zsh
L=/private/tmp/claude-501/s/939606582134/scratchpad/l2637; ARM=${ARM:-unset}; AD=${AD:-$L/arms}; OUT=${OUTD:-$L}
cd /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ab48fc2588ec9eb7e
export PYTHONHASHSEED=0
for t in f013 f0259 f078 br014; do
  [ -f $OUT/items.$t.$ARM.json ] || TAGS=$t python3 $L/items.py $AD $ARM $OUT/items.$t.$ARM.json > $OUT/items.$t.$ARM.log 2>&1
  TAGS=$t python3 $L/gate.py $AD $ARM $OUT/items.$t.$ARM.json $OUT/rows.$t.$ARM.json > $OUT/gate.$t.$ARM.log 2>&1
  python3 $L/classify.py $OUT/items.$t.$ARM.json $OUT/rows.$t.$ARM.json $OUT/cls.$t.$ARM.json > $OUT/cls.$t.$ARM.log 2>&1
  echo "$t done $(date +%T)" >> $OUT/gate.$ARM.STATUS
done
echo ALL >> $OUT/gate.$ARM.STATUS
