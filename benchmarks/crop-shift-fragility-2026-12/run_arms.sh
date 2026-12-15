#!/bin/bash
# ROADMAP 2.535: read arms one after another, unattended. Usage: run_arms.sh WORK plate:arm:dx [plate:arm:dx ...]
# Each arm: a fresh page gather (no detector cache, detector timed) through the shifted launcher, then the lane_report
# arm export (traced MusicXML + symbols) of that record. Writes WORK/summary.txt, one line per arm.
set -u
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
WORK="$1"; shift
mkdir -p "$WORK"
cd "$ROOT"
export OMR_SURYA_KEEP_ALIVE=0 OMR_DETECTOR_TIMING=1 OMRNED_PYTHON="$ROOT/.venv-omrned/bin/python"
unset OMR_DETECTOR_CACHE
LIB=/Users/seanjohnson/Desktop/ReEngrave/library
for spec in "$@"; do
  IFS=: read plate arm dx <<< "$spec"
  if [ "$plate" = litolff ]; then
    pdf="$LIB/editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf"; gp=1,2,3; cp=2,3
  else
    pdf="$LIB/editions/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf"; gp=0,1; cp=1
  fi
  rec="$WORK/$plate.$arm.gathered.record.json"
  t0=$(date +%s)
  CROPSHIFT_DX="$dx" python3 -u benchmarks/crop-shift-fragility-2026-12/shifted_gather.py "$pdf" --pages "$gp" --dpi 600 \
      --weights auto --route-weights --out "$rec" > "$WORK/$plate.$arm.gather.log" 2>&1
  rc=$?
  t1=$(date +%s)
  python3 -u -m tools.omr.staged.lane_report arm --tag 20261213-night --work "$WORK" --from gather --plate "$plate" \
      --arm "$arm" --pages "$cp" --gathered "$rec" > "$WORK/$plate.$arm.arm.log" 2>&1
  rc2=$?
  t2=$(date +%s)
  det=$(grep -h "detector (no cache)" "$WORK/$plate.$arm.gather.log" | tail -1)
  cs=$(grep -h "^cropshift:" "$WORK/$plate.$arm.gather.log" | tail -1)
  echo "$plate $arm dx=$dx gather_rc=$rc export_rc=$rc2 gather_s=$((t1-t0)) export_s=$((t2-t1)) | $det | $cs" >> "$WORK/summary.txt"
done
echo DONE >> "$WORK/summary.txt"
