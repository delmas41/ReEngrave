#!/bin/zsh
# 2.602 r2 B, second batch: Brahms ON re-adjudicated after the duplicate/staff-below fix; then the pages whose arcs moved read with the
# switches OFF on the SAME page sets as the ON read (alone to alone). Holds the heavy-job lock (and the small-read lock for the OCR reads).
S=/private/tmp/claude-501/s/939606582134/scratchpad
O=$S/r2602/proof
T=/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a575f3812c5637000
H=$S/heavy-job.lock.d; L=$S/small-gather.lock.d
GOT_H=0; GOT_L=0
cleanup() { [ $GOT_L = 1 ] && rmdir $L; [ $GOT_H = 1 ] && rmdir $H; touch $O/DONE2; }
trap cleanup EXIT
until mkdir $H 2>/dev/null; do sleep 60; done; GOT_H=1; echo lane-2.602 > $S/heavy-job.owner
cd $T
export PYTHONPATH=$T OMR_SURYA_KEEP_ALIVE=0 PYTHONDONTWRITEBYTECODE=1
python3 benchmarks/words-and-dynamics-2602-2026-12/readjudicate.py $O/brahms.on.record.json $O/brahms.on2.musicxml > $O/brahms.readj.log 2>&1
echo "brahms readj $?" > $O/exit2
until mkdir $L 2>/dev/null; do sleep 60; done; GOT_L=1; echo lane-2.602 > $S/small-gather.owner
export OMR_DETECTOR_CACHE=/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/detector-cache
LIT=/Users/seanjohnson/Desktop/ReEngrave/library/editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf
BRA=$(ls /Users/seanjohnson/Desktop/ReEngrave/library/editions/brahms/symphony-1-op68/*imslp317803.pdf)
CM=/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/cell-maps
python3 -u -m tools.omr.staged $LIT --pages 1,2,3 --dpi 600 --weights auto --route-weights --cell-map $CM --out $O/litolff.off123.record.json > $O/litolff.off.gather.log 2>&1
echo "litolff off $?" >> $O/exit2
python3 -u -m tools.omr.staged $BRA --pages 0,1,4 --dpi 600 --weights auto --route-weights --cell-map $CM --out $O/brahms.off014.record.json > $O/brahms.off.gather.log 2>&1
echo "brahms off $?" >> $O/exit2
rmdir $L; GOT_L=0
for p in litolff.off123 brahms.off014; do
  python3 -c "
from tools.omr.staged.record_io import load_record
from tools.omr.staged import export as E
from tools.omr.staged.lane_report import traced_export
r = load_record('$O/$p.record.json')
if 'record' not in r: r = {'record': r, 'summary': {}}
with traced_export():
    xml, rep = E.to_musicxml(r)
open('$O/$p.musicxml', 'w').write(xml)
" > $O/$p.export.log 2>&1
  echo "export $p $?" >> $O/exit2
done
