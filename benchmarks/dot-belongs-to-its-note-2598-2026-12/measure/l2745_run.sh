#!/bin/zsh
# usage: l2745_run.sh NAME... -- re-decide saved gathers on this tree (not page reads) and count 2.745's firings.
# Outputs (pickled logs, logs, run.summary) under library/_manager-reads-1231/l2745/. The gathers are the copies saved 12-31.
HERE=${0:A:h}; TREE=${HERE:h:h:h}
L=/Users/seanjohnson/Desktop/ReEngrave/library
W=$L/_manager-reads-1231/l2745; mkdir -p $W
A=$L/_scratch-saved-1231/manager-856574397030; C=$L/_scratch-saved-1231/prev-manager-939606582134/casebook-v2
typeset -A G=(bra1419u $A/l2737/rec/bra1419.unset.record.json bra01 $A/l2737/rec/bra01.unset.record.json
  bra35 $A/l2726/reads/saved/bra35.rec.json lit03 $A/l2726/reads/saved/lit03.rec.json lit45 $A/l2726/reads/saved/lit45.rec.json
  lit789 $A/l2722/rec/lit789.on.record.json bra1226 $C/bra1226.gathered.json lit1226 $C/lit1226.gathered.json)
for k in ${(k)parameters[(I)OMR_*]}; do [ $k = OMRNED_PYTHON ] || unset $k; done
export PYTHONHASHSEED=0
for n in "$@"; do
  [ -f $W/$n.pkl ] || PKL_ONLY=1 python3 -u $HERE/l2745_replay.py $TREE $G[$n] $W/$n > $W/$n.log 2>&1 || { echo "$n FAILED" >> $W/run.summary; continue }
  echo "== $n" >> $W/run.summary
  python3 $HERE/l2745_census.py $W/$n.pkl >> $W/run.summary 2>&1
done
echo ALLDONE >> $W/run.summary
