#!/bin/zsh
S=/private/tmp/claude-501/s/939606582134/scratchpad; D=$S/l2637; O=${OUT:-$D/arms}; ARM=${ARM:-unset}; mkdir -p $O
WT=/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ab48fc2588ec9eb7e
log() { echo "$* $(date +%T)" >> $O/STATUS.txt }
KEEP_TIE=$OMR_TIE_OR_SLUR_JUDGED_BY_INK
for v in ${(k)parameters[(I)OMR_*]}; do unset $v; done
[ -n "$KEEP_TIE" ] && export OMR_TIE_OR_SLUR_JUDGED_BY_INK=$KEEP_TIE
export OMR_SURYA_KEEP_ALIVE=0 PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0 PYTHONPATH=$WT
cd $WT
until mkdir $S/readj.lock.d 2>/dev/null; do sleep 30; done
log "lock taken; tree $(git rev-parse --short HEAD) arm $ARM tie=$OMR_TIE_OR_SLUR_JUDGED_BY_INK"
R1=$S/fs-title-1222
for spec in "f013 $R1/f013.gathered.json" "f0259 $R1/f0259.gathered.json" "f078 $R1/f078.gathered.json" "br014 $S/probe-AY/records/br014.gathered.record.json"; do
  set -- ${=spec}
  free=$(df -g / | tail -1 | awk '{print $4}'); [ $free -lt 30 ] && { log "disk $free GB < 30: STOP"; rmdir $S/readj.lock.d; exit 5 }
  nice -n 10 python3 -u $D/arm.py $1 $ARM $2 $O > $O/$1.$ARM.log 2>&1
  log "$1 exit $? $(tail -1 $O/$1.$ARM.log)"
  rm -f $O/$1.$ARM.mini-record.json.big
done
rmdir $S/readj.lock.d
log "DONE"
