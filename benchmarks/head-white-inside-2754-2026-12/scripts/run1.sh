#!/bin/zsh
# usage: run1.sh : the remaining 2.754 reads, the heavy-job lock taken and released around each one
D=/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-1231/l2754
T=/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a4097a5264b0b83bc
M=$D/maintree
LOCK=/Users/seanjohnson/Desktop/ReEngrave/library/_heavy-job.lock.d
LIT=/Users/seanjohnson/Desktop/ReEngrave/library/editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp575951.pdf
source /Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-1230/allon/env.sh
while pgrep -f "l2754/scripts/read.sh" >/dev/null; do sleep 30; done
release() { rm -f $LOCK/who; rmdir $LOCK 2>/dev/null; held=0 }
held=0
trap '[ $held = 1 ] && release' EXIT
trap 'exit 9' INT TERM HUP
for spec in "lit45 4-5 on" "lit45 4-5 main" "lit69 6-7 off" "lit69 6-7 on"; do
  w=(${(z)spec}); n=$w[1]; arm=$w[3]
  sw=(); [ $arm = on ] && sw=(OMR_HEAD_WITH_WHITE_INSIDE_IS_MEASURED_AS_A_HALF_NOTE=1)
  tree=$T; [ $arm = main ] && tree=$M
  until mkdir $LOCK 2>/dev/null; do sleep 60; done
  held=1; echo "lane 2.754 $n $arm read pid $$ ($(date))" > $LOCK/who
  echo "$n $arm start $(date)"
  (cd $tree && PYTHONPATH=$tree nice -n 5 python3 -u $D/full_real.py $LIT $w[2] $D/$n.$arm $sw) > $D/$n.$arm.log 2>&1
  echo "$n $arm rc=$? $(date)"
  release
  sleep 90   # let a waiting lane take the lock
done
echo ALLDONE
