#!/bin/sh
# 2.568: the four ON arms again on the final code (rule 2 now acts only after both stem searches; claimed ink at a joined tip narrows)
export OMR_SURYA_KEEP_ALIVE=0
for pair in "tch4:/private/tmp/claude-501/s/939606582134/scratchpad/r2/tch4_gather.record.json" "litolff:/private/tmp/claude-501/s/939606582134/scratchpad/read3/on/litolff.on.gathered.record.json" "brahms:/private/tmp/claude-501/s/939606582134/scratchpad/read3/on/brahms.on.gathered.record.json" "mozart:/private/tmp/claude-501/s/939606582134/scratchpad/r3/moz/mozart.gather.gathered.record.json"; do
  n=${pair%%:*}; r=${pair#*:}
  for f in musicxml fates.json dur.json report.json log; do [ -f /private/tmp/claude-501/s/939606582134/scratchpad/l2568/arms/$n.on.$f ] && mv /private/tmp/claude-501/s/939606582134/scratchpad/l2568/arms/$n.on.$f /private/tmp/claude-501/s/939606582134/scratchpad/l2568/arms/$n.on1.$f; done
  OMR_CANNOT_TELL_NEVER_OVERTURNS=1 python3 /private/tmp/claude-501/s/939606582134/scratchpad/l2568/arm.py $r /private/tmp/claude-501/s/939606582134/scratchpad/l2568/arms/$n.on > /private/tmp/claude-501/s/939606582134/scratchpad/l2568/arms/$n.on.log 2>&1
  echo "$n rerun $(date +%T) $(tail -1 /private/tmp/claude-501/s/939606582134/scratchpad/l2568/arms/$n.on.log)" >> /private/tmp/claude-501/s/939606582134/scratchpad/l2568/arms/SUMMARY.txt
done
echo "RERUNDONE $(date +%T)" >> /private/tmp/claude-501/s/939606582134/scratchpad/l2568/arms/SUMMARY.txt
