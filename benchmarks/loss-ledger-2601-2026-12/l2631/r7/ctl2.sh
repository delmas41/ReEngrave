#!/bin/zsh
cd /private/tmp/claude-501/s/939606582134/scratchpad/l2631/r7
T=$1; export R7_OWNFIRST=${R7_OWNFIRST:-0} CTAG=${CTAG:-a}
for PL in fs bra; do R5_STUB=1 R5_KIND=1 R5_ENDALWAYS=1 R5_TOUCH=1 R6_STEMSIDE=1 R6_NOTIP=1 R6_LINEGAP=1 R6_CARRY=1 R6_OUTERMOST=1 nice -n 10 python3 s6.py $PL $T 2>$PL.$T.err; done
for PL in fs bra; do python3 sc6.py $PL ../r7/run.$PL.$T.json ../r6/run.$PL.E1.json > score.$PL.$T.txt 2>&1; done
echo finished $T
