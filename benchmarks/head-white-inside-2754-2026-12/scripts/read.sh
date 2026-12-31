#!/bin/zsh
D=/private/tmp/claude-501/s/856574397030/scratchpad/l2754
T=/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a57af8a6628761d3c
LOCK=/private/tmp/claude-501/s/939606582134/scratchpad/heavy-job.lock.d
LIT=/Users/seanjohnson/Desktop/ReEngrave/library/editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp575951.pdf
source /Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-1230/allon/env.sh
until mkdir $LOCK 2>/dev/null; do sleep 30; done
trap 'rm -f $LOCK/who; rmdir $LOCK' EXIT
echo "lane 2.754 p5/p7 reads pid $$ ($(date))" > $LOCK/who
echo locked
cd $T
for spec in "lit45 4-5" "lit69 6-7"; do
  w=(${(z)spec})
  for arm in off on; do
    sw=(); [ $arm = on ] && sw=(OMR_HEAD_WITH_WHITE_INSIDE_IS_MEASURED_AS_A_HALF_NOTE=1)
    PYTHONPATH=$T nice -n 5 python3 -u $D/full_on.py $LIT $w[2] $D/$w[1].$arm $sw > $D/$w[1].$arm.log 2>&1
    echo "$w[1] $arm rc=$? $(date)"
  done
done
echo ALLDONE
