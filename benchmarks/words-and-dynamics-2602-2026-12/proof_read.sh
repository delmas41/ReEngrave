#!/bin/zsh
# 2.602 r2 B: the truth pages read ONCE with the round-2 switches ON (whole pipeline, master cells, shared detector cache), then exported.
S=/private/tmp/claude-501/s/939606582134/scratchpad
O=$S/r2602/proof
T=/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a575f3812c5637000
L=$S/small-gather.lock.d
until mkdir $L 2>/dev/null; do sleep 60; done
echo lane-2.602 > $S/small-gather.owner
cd $T
export OMR_SURYA_KEEP_ALIVE=0 PYTHONDONTWRITEBYTECODE=1
export OMR_DETECTOR_CACHE=/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/detector-cache
export OMR_KEEP_REFUSED_WORD_READINGS=1 OMR_WORD_NEAR_MISS_CATALOG=1 OMR_NO_WORD_OUTSIDE_SCORE_LANGUAGES=1 OMR_NO_LONE_A=1 OMR_BASSO_ON_THE_LOWEST_STAFF=1
LIT=/Users/seanjohnson/Desktop/ReEngrave/library/editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf
BRA=$(ls /Users/seanjohnson/Desktop/ReEngrave/library/editions/brahms/symphony-1-op68/*imslp317803.pdf)
CM=/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/cell-maps
python3 -u -m tools.omr.staged $LIT --pages 1,2,3,4,6,8,9,10 --dpi 600 --weights auto --route-weights --cell-map $CM --out $O/litolff.on.record.json > $O/litolff.gather.log 2>&1
echo "litolff $?" > $O/exit
python3 -u -m tools.omr.staged $BRA --pages 0,1,4 --dpi 600 --weights auto --route-weights --cell-map $CM --out $O/brahms.on.record.json > $O/brahms.gather.log 2>&1
echo "brahms $?" >> $O/exit
rmdir $L
for p in litolff brahms; do
  python3 -c "
import sys
from tools.omr.staged.record_io import load_record
from tools.omr.staged import export as E
r = load_record('$O/$p.on.record.json')
if 'record' not in r: r = {'record': r, 'summary': {}}
xml, rep = E.to_musicxml(r)
open('$O/$p.on.musicxml', 'w').write(xml)
" > $O/$p.export.log 2>&1
  echo "export $p $?" >> $O/exit
done
touch $O/DONE
