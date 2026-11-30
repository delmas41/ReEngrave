#!/bin/bash
cd /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-adc85d68bd29e9729
export OMR_SURYA_KEEP_ALIVE=0
G=out/2.258/g
O=out/2.258/r
for n in "$@"; do
  OMR_ARC_ONE_CURVE=1 python3 benchmarks/hairpin-reach-2026-11/readjudicate.py $G/$n.joins.gathered.record.json $O/$n.joins.readj.record.json > $O/$n.joins.readj.log 2>&1
  echo "$n joins rc=$? $(date)" >> $O/done
done
