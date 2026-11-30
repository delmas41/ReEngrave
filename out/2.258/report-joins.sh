#!/bin/bash
# lane_report on saved readj records: report.sh SHORT NAME PLATE   e.g. l1011 litolff-p10-11 litolff
cd /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-adc85d68bd29e9729
export OMR_SURYA_KEEP_ALIVE=0
R4=/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a8ed964f5bc0cc9cf/out/2.252r4
s=$1; n=$2; p=$3
O=out/2.258/r
LANE_REPORT_SAMPLE=$R4/sample-$s.json python3 benchmarks/omr-arc-binding-2026-10/report_saved_gathers_r4.py \
  --saved $p:off=$O/$n.off.readj.record.json --saved $p:on=$O/$n.joins.readj.record.json -- \
  --from gather --plates $p --workers 2 --cell-map master --out $O/rep-$s-joins \
  --flag OMR_ARC_ONE_CURVE=0:1 > $O/rep-$s-joins.log 2>&1
echo "rep $s joins rc=$? $(date)" >> $O/done
