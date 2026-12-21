#!/bin/zsh
# usage: ra.sh plate page [arms]  -> re-adjudicate the r2 saved gather OFF/ON on the r4 tree, one process per arm; then bar_truth compare
S=/private/tmp/claude-501/s/939606582134/scratchpad
D=$S/l2608r4; G=$S/l2608r2
T=/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ac35652de2987738c
P=$1; PG=$2; ARMS=${3:-"off on"}; REC=$G/$P.p$PG.gathered.record.json; OUT=$D/out
mkdir -p $OUT; cd $T
for A in ${=ARMS}; do
  ( for v in ${(k)parameters[(I)OMR_*]}; do unset $v; done
    export OMR_SURYA_KEEP_ALIVE=0 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$T
    EXTRA=""; [ $A = on ] && EXTRA="OMR_ARC_OPEN_END_FROM_ITS_LINE=1"
    /usr/bin/time -l env SAVE_RESULT=$OUT/$P.p$PG.$A.result.json python3 -u $D/tr.py $P.p$PG $A $REC $PG $OUT $EXTRA > $OUT/$P.p$PG.$A.log 2>&1
    echo "ra $P $PG $A exit $? maxrss $(grep 'maximum resident' $OUT/$P.p$PG.$A.log | awk '{print $1}') $(date +%T)" >> $D/status.txt )
done
python3 -m tools.omr.staged.bar_truth compare --plate $P --page $PG $OUT/$P.p$PG.off.musicxml $OUT/$P.p$PG.on.musicxml > $OUT/$P.p$PG.compare.txt 2>&1
echo "compare $P $PG done $(date +%T)" >> $D/status.txt
