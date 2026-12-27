#!/bin/bash
# lane 2.697 unattended queue: ONE process at a time. Ink-claim pages take the shared heavy-job lock (mkdir), one page each, and give it back.
S=/private/tmp/claude-501/s/939606582134/scratchpad/lane-2697
LOCK=/private/tmp/claude-501/s/939606582134/scratchpad/heavy-job.lock.d
F=/private/tmp/claude-501/s/939606582134/scratchpad/fresh-1225
NIGHT=/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/brahms1-breitkopf-mvt1-whole-20261226-night.record.json
cd /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ae2cfa10eb66d0e71
until grep -q "^exit" $S/runs/drive_d.log; do sleep 10; done
echo "Q1 stale Brahms read br014 (12-25), page in context"; export LANE_DUMP=1
$S/drive.sh "br014:1" "both unset one two"
$S/drive.sh "br014:4" "both unset"
locked() {   # locked LABEL cmd...
  until mkdir $LOCK 2>/dev/null; do sleep 30; done
  echo "lane 2.697 ink claims ($1), pid $$" > $LOCK/owner; echo $$ > $LOCK/pid
  shift; "$@" 2>&1 | grep -v Warning | tail -3
  rm -f $LOCK/owner $LOCK/pid; rmdir $LOCK
}
echo "Q2 ink claims, one page at a time under the heavy-job lock"
for rp in f013:3 f0259:2 f0259:9 f013:1 f0259:5 f078:7 f078:8; do
  r=${rp%%:*}; p=${rp#*:}
  locked "$r p$p" python3 $S/ink_page.py $F/$r.gathered.json $p $S/ink/$r.p$p.json
done
locked "cut the fresh Brahms night record + pages 0,1,4" python3 $S/mk_brn.py $NIGHT $S/brn.gathered.json
for p in 1 4; do locked "brahms night p$p" python3 $S/ink_page.py $NIGHT $p $S/ink/brn.p$p.json; done
echo "Q3 fresh Brahms (night 20261226), page in context"
$S/drive.sh "brn:1 brn:4" "both unset one two"
echo QUEUE DONE
