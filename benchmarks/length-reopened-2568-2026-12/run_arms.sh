#!/bin/sh
# 2.568: OFF then ON on each saved gathered record, one at a time.
S=/private/tmp/claude-501/s/939606582134/scratchpad; L=$S/l2568; A=$L/arms
export OMR_SURYA_KEEP_ALIVE=0
for pair in "litolff:$S/read3/on/litolff.on.gathered.record.json" "brahms:$S/read3/on/brahms.on.gathered.record.json" "mozart:$S/r3/moz/mozart.gather.gathered.record.json" "tch4:$S/r2/tch4_gather.record.json"; do
  n=${pair%%:*}; r=${pair#*:}
  env -u OMR_CANNOT_TELL_NEVER_OVERTURNS python3 $L/arm.py $r $A/$n.off > $A/$n.off.log 2>&1
  OMR_CANNOT_TELL_NEVER_OVERTURNS=1 python3 $L/arm.py $r $A/$n.on > $A/$n.on.log 2>&1
  echo "$n $(date +%T) $(tail -1 $A/$n.off.log) | $(tail -1 $A/$n.on.log)" >> $A/SUMMARY.txt
done
echo "ALLDONE $(date +%T)" >> $A/SUMMARY.txt
