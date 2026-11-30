#!/bin/bash
# 2.258: 2-page gathers on THIS tree, one at a time. ARG1 = arm tag (off|on); ON sets OMR_ARC_ONE_CURVE=1.
cd /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-adc85d68bd29e9729
arm=$1
export OMR_SURYA_KEEP_ALIVE=0 OMR_DETECTOR_CACHE=/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/detector-cache
LIB=/Users/seanjohnson/Desktop/ReEngrave/library
L=$LIB/editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf
B=$LIB/editions/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf
CM=$LIB/_shared-records/cell-maps
O=out/2.258/g
mkdir -p $O
if [ "$arm" = on ]; then export OMR_ARC_ONE_CURVE=1; fi
if [ "$arm" = joins ]; then export OMR_ARC_ONE_CURVE=1; fi
for spec in litolff-p2-3:L:2,3 litolff-p10-11:L:10,11 brahms-p0-5:B:0,5; do
  IFS=: read name which pg <<< "$spec"
  if [ "$which" = L ]; then pdf=$L; else pdf=$B; fi
  out=$O/$name.$arm.gathered.record.json
  [ -f "$out" ] && continue
  python3 -u -m tools.omr.staged "$pdf" --pages "$pg" --dpi 600 --weights auto --route-weights --cell-map "$CM" --out "$out" > $O/$name.$arm.log 2>&1
  echo "$name $arm rc=$? $(date)" >> $O/gather.done
done
echo ALLDONE-$arm >> $O/gather.done
