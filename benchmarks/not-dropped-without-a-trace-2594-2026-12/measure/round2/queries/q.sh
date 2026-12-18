#!/bin/zsh
# q.sh PLATE QUERY [env...]: run a trace query on the round-2 OFF readj record
pl=$1; q=$2; shift 2
cd /private/tmp/claude-501/s/939606582134/scratchpad/l2594 && env $@ python3 /private/tmp/claude-501/s/939606582134/scratchpad/l2594/tools/tr.py /private/tmp/claude-501/s/939606582134/scratchpad/l2594/r2/$pl.off.readj.record.json /private/tmp/claude-501/s/939606582134/scratchpad/l2594/tools/$q 2>&1 | grep -v -i warn
