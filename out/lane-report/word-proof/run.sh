#!/bin/bash
# word-proof: ON arm = HEADER 1, LEDGER 1, WORD 1 ; OFF arm = saved two-on arm (word 0) copied as <plate>.off.*
cd /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a882368a901b877a8
L=/private/tmp/claude-501/reengrave-replay.lock
export OMR_SURYA_KEEP_ALIVE=0
export LANE_REPORT_SAMPLE=$PWD/out/lane-report/word-proof/short-sample.json
D=out/lane-report/word-proof; W=$D/work
FL="--flag OMR_HEADER_OWN_INK=1:1 --flag OMR_WORD_OWN_INK=0:1 --flag OMR_GATHER_LEDGER=1:1"
for P in "litolff 2,4,8" "brahms 5,8"; do set -- $P
  until mkdir $L 2>/dev/null; do sleep 120; done
  echo "$(date) lock taken for $1" >> $D/run.log
  python3 $D/gather_on.py $1 >> $D/run.log 2>&1 || echo "GATHER $1 FAILED" >> $D/run.log
  python3 -m tools.omr.staged.lane_report arm --tag 20261029-night --work $W --from gather $FL --plate $1 --arm on --pages $2 --gathered $W/$1.on.gathered.record.json > $W/$1.on.log 2>&1 || echo "ARM $1 FAILED" >> $D/run.log
  rmdir $L
  echo "$(date) lock released after $1" >> $D/run.log
done
python3 -m tools.omr.staged.lane_report $FL --from gather --cell-map master --reuse --out $D/report > $D/report.log 2>&1
echo "EXIT $?" >> $D/report.log
echo FINISHED >> $D/run.log
