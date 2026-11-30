#!/bin/bash
# re-adjudicate each saved gather on THIS tree: arms off (OFF gather, flag unset), trace (ON gather, binder flag unset), on (ON gather, flag set)
cd /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-adc85d68bd29e9729
export OMR_SURYA_KEEP_ALIVE=0
G=out/2.258/g
O=out/2.258/r
mkdir -p $O
for n in "$@"; do
  python3 benchmarks/hairpin-reach-2026-11/readjudicate.py $G/$n.off.gathered.record.json $O/$n.off.readj.record.json > $O/$n.off.readj.log 2>&1
  echo "$n off rc=$? $(date)" >> $O/done
  python3 benchmarks/hairpin-reach-2026-11/readjudicate.py $G/$n.on.gathered.record.json $O/$n.trace.readj.record.json > $O/$n.trace.readj.log 2>&1
  echo "$n trace rc=$? $(date)" >> $O/done
  OMR_ARC_ONE_CURVE=1 python3 benchmarks/hairpin-reach-2026-11/readjudicate.py $G/$n.on.gathered.record.json $O/$n.on.readj.record.json > $O/$n.on.readj.log 2>&1
  echo "$n on rc=$? $(date)" >> $O/done
done
echo ALLDONE >> $O/done
