#!/bin/zsh
# 2.381: re-run Brahms p2/p3 OFF and ON with the mini-records (judged score), after the stem classification v2
cd "$(dirname $0)/../../.."
export OMR_SURYA_KEEP_ALIVE=0
D=out/print/note-length-2381
while ! grep -q ALLDONE $D/silent2/run.log 2>/dev/null; do sleep 20; done
for pg in 2 3; do
  G=$(python3 -c "import json; print(' '.join(t['glyph'] for t in json.load(open('$D/targets.json')) if t['plate']=='brahms' and t['page']==$pg))")
  OMR_CHORD_STEM_COUNT=0 python3 $D/probe.py brahms $pg $D/off1/brahms-p$pg.json ${=G} >> $D/off1/run.log 2>&1
  OMR_CHORD_STEM_COUNT=1 python3 $D/probe.py brahms $pg $D/on1/brahms-p$pg.json ${=G} >> $D/on1/run.log 2>&1
done
echo ALLDONE2 >> $D/on1/run.log
