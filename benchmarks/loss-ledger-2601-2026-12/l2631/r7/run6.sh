#!/bin/zsh
# usage: run6.sh TAG  (env switches passed through); runs fs then bra, scores both
cd /private/tmp/claude-501/s/939606582134/scratchpad/l2631/r6
T=$1
for PL in fs bra; do R5_STUB=1 R5_KIND=1 R5_ENDALWAYS=1 nice -n 10 python3 s6.py $PL $T 2>/dev/null; done
for PL in fs bra; do python3 sc6.py $PL $T ../r6/run.$PL.C0.json > score.$PL.$T.txt 2>&1; done
echo finished $T
