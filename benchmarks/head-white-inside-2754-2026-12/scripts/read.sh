#!/bin/zsh
D=/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-1231/l2754
T=${0:A:h:h:h:h}
M=$D/maintree   # git archive origin/main | tar -x -C $M
LOCK=/Users/seanjohnson/Desktop/ReEngrave/library/_heavy-job.lock.d
LIT=/Users/seanjohnson/Desktop/ReEngrave/library/editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp575951.pdf
source /Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-1230/allon/env.sh
until mkdir $LOCK 2>/dev/null; do sleep 60; done
trap 'rm -f $LOCK/who; rmdir $LOCK' EXIT
echo "lane 2.754 p5/p7 reads pid $$ ($(date))" > $LOCK/who
echo locked
for spec in "lit45 4-5" "lit69 6-7"; do
  w=(${(z)spec})
  for arm in off on main; do
    sw=(); [ $arm = on ] && sw=(OMR_HEAD_WITH_WHITE_INSIDE_IS_MEASURED_AS_A_HALF_NOTE=1)
    tree=$T; [ $arm = main ] && tree=$M
    (cd $tree && PYTHONPATH=$tree nice -n 5 python3 -u $D/full_on.py $LIT $w[2] $D/$w[1].$arm $sw) > $D/$w[1].$arm.log 2>&1
    echo "$w[1] $arm rc=$? $(date)"
  done
done
echo ALLDONE
