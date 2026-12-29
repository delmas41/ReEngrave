#!/bin/bash
# one.sh ARM SWITCHES PLATE:PAGE   (a brahms page waits for one of the shared read slots)
L=/private/tmp/claude-501/s/939606582134/scratchpad/l2719; S=$L/../proof-run-1227/slices; ED=/Users/seanjohnson/Desktop/ReEngrave/library/editions
export PYTHONPATH=${TREE:-/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-af6bf10a8e1ff65b1}
arm=$1; sw=$2; pl=${3%%:*}; p=${3##*:}; got=
if [ $pl = bra ]; then f=$ED/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf
  until [ -n "$got" ]; do if [ "$(df -g / | tail -1 | awk '{print $4}')" -lt 35 ]; then sleep 30; continue; fi; for n in 2 3; do k=$L/../read-slot-$n.lock.d; if mkdir $k 2>/dev/null; then got=$k; echo "lane 2.719 replay bra p$p $arm ($(date))" > $k/who; echo $$ > $k/pid; break; fi; done; [ -n "$got" ] || sleep 15; done
  trap 'rm -rf "$got"' EXIT
else f=$ED/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp575951.pdf; fi
python3 $L/arm.py $pl $f $p $S/$pl.p$p.slice.json.gz $L/arms $arm $sw > $L/log.$pl.$p.$arm 2>&1; tail -1 $L/log.$pl.$p.$arm
# both arms there: score, then drop the two mini-records (coordinator, 2026-12-28)
if [ "$arm" = on ] || [ "$arm" = base ]; then o=on; [ "$arm" = on ] && o=base
  if [ -s $L/arms/$pl.p$p.$arm.nm.json ] && [ -s $L/arms/$pl.p$p.$o.nm.json ] && [ -s $L/arms/$pl.p$p.$o.symbols.json ] && mkdir $L/tidy.$pl.$p.d 2>/dev/null; then
    cd /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-af6bf10a8e1ff65b1; python3 $L/score.py $pl:$p > $L/truth/score.$pl.p$p.txt 2>&1; $L/tidy.sh $pl $p base on; rmdir $L/tidy.$pl.$p.d; fi; fi
