#!/bin/zsh
# 2.381: the one beam count's inputs for chosen heads, one page at a time (after the main probes)
cd "$(dirname $0)/../../.."
export OMR_SURYA_KEEP_ALIVE=0
D=out/print/note-length-2381/stems
mkdir -p $D
while [ $(grep -c ALLDONE out/print/note-length-2381/main/run.log) -lt 2 ]; do sleep 20; done
python3 out/print/note-length-2381/probe_stems.py litolff 6 $D/litolff-p6.json glyph/6/0/0/10/6 glyph/6/0/0/10/4 glyph/6/0/1/10/2 glyph/6/1/1/9/1 glyph/6/1/3/8/2 glyph/6/1/8/10/5 glyph/6/1/2/10/3 >> $D/run.log 2>&1
python3 out/print/note-length-2381/probe_stems.py litolff 12 $D/litolff-p12.json glyph/12/0/0/6/0 glyph/12/0/0/7/3 glyph/12/0/9/13/4 >> $D/run.log 2>&1
python3 out/print/note-length-2381/probe_stems.py litolff 3 $D/litolff-p3.json glyph/3/0/2/4/4 >> $D/run.log 2>&1
python3 out/print/note-length-2381/probe_stems.py brahms 10 $D/brahms-p10.json glyph/10/0/6/2/5 >> $D/run.log 2>&1
python3 out/print/note-length-2381/probe_stems.py brahms 2 $D/brahms-p2.json glyph/2/1/10/0/8 >> $D/run.log 2>&1
echo STEMSDONE >> $D/run.log
