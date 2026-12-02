#!/bin/zsh
# 2.381 OMR_CHORD_STEM_COUNT: OFF then ON, one saved page at a time; then the stem classification v2 of every page
cd "$(dirname $0)/../../.."
export OMR_SURYA_KEEP_ALIVE=0
D=out/print/note-length-2381
mkdir -p $D/off1 $D/on1 $D/silent2
while ! grep -q ALLDONE $D/silent/run.log; do sleep 20; done
OMR_CHORD_STEM_COUNT=0 python3 $D/probe.py brahms 2 $D/off1/brahms-p2.json glyph/2/1/10/0/7 glyph/2/1/10/0/8 glyph/2/1/10/0/9 >> $D/off1/run.log 2>&1
OMR_CHORD_STEM_COUNT=1 python3 $D/probe.py brahms 2 $D/on1/brahms-p2.json glyph/2/1/10/0/7 glyph/2/1/10/0/8 glyph/2/1/10/0/9 >> $D/on1/run.log 2>&1
OMR_CHORD_STEM_COUNT=0 python3 $D/probe.py brahms 3 $D/off1/brahms-p3.json glyph/3/0/9/4/8 glyph/3/0/1/3/6 >> $D/off1/run.log 2>&1
OMR_CHORD_STEM_COUNT=1 python3 $D/probe.py brahms 3 $D/on1/brahms-p3.json glyph/3/0/9/4/8 glyph/3/0/1/3/6 >> $D/on1/run.log 2>&1
OMR_CHORD_STEM_COUNT=0 python3 $D/probe.py brahms 4 $D/off1/brahms-p4.json glyph/4/0/9/9/7 glyph/4/0/1/10/10 >> $D/off1/run.log 2>&1
OMR_CHORD_STEM_COUNT=1 python3 $D/probe.py brahms 4 $D/on1/brahms-p4.json glyph/4/0/9/9/7 glyph/4/0/1/10/10 >> $D/on1/run.log 2>&1
OMR_CHORD_STEM_COUNT=0 python3 $D/probe.py brahms 5 $D/off1/brahms-p5.json glyph/5/1/9/6/8 glyph/5/1/9/7/7 >> $D/off1/run.log 2>&1
OMR_CHORD_STEM_COUNT=1 python3 $D/probe.py brahms 5 $D/on1/brahms-p5.json glyph/5/1/9/6/8 glyph/5/1/9/7/7 >> $D/on1/run.log 2>&1
OMR_CHORD_STEM_COUNT=0 python3 $D/probe.py brahms 12 $D/off1/brahms-p12.json glyph/12/1/0/0/15 >> $D/off1/run.log 2>&1
OMR_CHORD_STEM_COUNT=1 python3 $D/probe.py brahms 12 $D/on1/brahms-p12.json glyph/12/1/0/0/15 >> $D/on1/run.log 2>&1
OMR_CHORD_STEM_COUNT=0 python3 $D/probe.py brahms 21 $D/off1/brahms-p21.json glyph/21/0/4/3/7 >> $D/off1/run.log 2>&1
OMR_CHORD_STEM_COUNT=1 python3 $D/probe.py brahms 21 $D/on1/brahms-p21.json glyph/21/0/4/3/7 >> $D/on1/run.log 2>&1
OMR_CHORD_STEM_COUNT=0 python3 $D/probe.py litolff 9 $D/off1/litolff-p9.json glyph/9/0/0/2/1 glyph/9/0/0/2/4 >> $D/off1/run.log 2>&1
OMR_CHORD_STEM_COUNT=1 python3 $D/probe.py litolff 9 $D/on1/litolff-p9.json glyph/9/0/0/2/1 glyph/9/0/0/2/4 >> $D/on1/run.log 2>&1
OMR_CHORD_STEM_COUNT=0 python3 $D/probe.py litolff 12 $D/off1/litolff-p12.json glyph/12/0/2/5/3 >> $D/off1/run.log 2>&1
OMR_CHORD_STEM_COUNT=1 python3 $D/probe.py litolff 12 $D/on1/litolff-p12.json glyph/12/0/2/5/3 >> $D/on1/run.log 2>&1
OMR_CHORD_STEM_COUNT=0 python3 $D/probe.py litolff 13 $D/off1/litolff-p13.json glyph/13/1/6/9/6 glyph/13/0/3/1/2 glyph/13/0/3/1/7 >> $D/off1/run.log 2>&1
OMR_CHORD_STEM_COUNT=1 python3 $D/probe.py litolff 13 $D/on1/litolff-p13.json glyph/13/1/6/9/6 glyph/13/0/3/1/2 glyph/13/0/3/1/7 >> $D/on1/run.log 2>&1
OMR_CHORD_STEM_COUNT=0 python3 $D/probe.py litolff 14 $D/off1/litolff-p14.json glyph/14/0/4/8/1 glyph/14/0/4/4/0 >> $D/off1/run.log 2>&1
OMR_CHORD_STEM_COUNT=1 python3 $D/probe.py litolff 14 $D/on1/litolff-p14.json glyph/14/0/4/8/1 glyph/14/0/4/4/0 >> $D/on1/run.log 2>&1
OMR_CHORD_STEM_COUNT=0 python3 $D/probe.py litolff 15 $D/off1/litolff-p15.json glyph/15/0/1/9/1 >> $D/off1/run.log 2>&1
OMR_CHORD_STEM_COUNT=1 python3 $D/probe.py litolff 15 $D/on1/litolff-p15.json glyph/15/0/1/9/1 >> $D/on1/run.log 2>&1
echo ALLDONE >> $D/on1/run.log
python3 $D/probe_silent.py brahms 2 $D/silent2/brahms-p2.json >> $D/silent2/run.log 2>&1
python3 $D/probe_silent.py brahms 3 $D/silent2/brahms-p3.json >> $D/silent2/run.log 2>&1
python3 $D/probe_silent.py brahms 4 $D/silent2/brahms-p4.json >> $D/silent2/run.log 2>&1
python3 $D/probe_silent.py brahms 5 $D/silent2/brahms-p5.json >> $D/silent2/run.log 2>&1
python3 $D/probe_silent.py brahms 10 $D/silent2/brahms-p10.json >> $D/silent2/run.log 2>&1
python3 $D/probe_silent.py brahms 12 $D/silent2/brahms-p12.json >> $D/silent2/run.log 2>&1
python3 $D/probe_silent.py brahms 15 $D/silent2/brahms-p15.json >> $D/silent2/run.log 2>&1
python3 $D/probe_silent.py brahms 16 $D/silent2/brahms-p16.json >> $D/silent2/run.log 2>&1
python3 $D/probe_silent.py brahms 18 $D/silent2/brahms-p18.json >> $D/silent2/run.log 2>&1
python3 $D/probe_silent.py brahms 19 $D/silent2/brahms-p19.json >> $D/silent2/run.log 2>&1
python3 $D/probe_silent.py brahms 21 $D/silent2/brahms-p21.json >> $D/silent2/run.log 2>&1
python3 $D/probe_silent.py brahms 22 $D/silent2/brahms-p22.json >> $D/silent2/run.log 2>&1
python3 $D/probe_silent.py brahms 23 $D/silent2/brahms-p23.json >> $D/silent2/run.log 2>&1
python3 $D/probe_silent.py brahms 24 $D/silent2/brahms-p24.json >> $D/silent2/run.log 2>&1
python3 $D/probe_silent.py litolff 3 $D/silent2/litolff-p3.json >> $D/silent2/run.log 2>&1
python3 $D/probe_silent.py litolff 6 $D/silent2/litolff-p6.json >> $D/silent2/run.log 2>&1
python3 $D/probe_silent.py litolff 8 $D/silent2/litolff-p8.json >> $D/silent2/run.log 2>&1
python3 $D/probe_silent.py litolff 9 $D/silent2/litolff-p9.json >> $D/silent2/run.log 2>&1
python3 $D/probe_silent.py litolff 12 $D/silent2/litolff-p12.json >> $D/silent2/run.log 2>&1
python3 $D/probe_silent.py litolff 13 $D/silent2/litolff-p13.json >> $D/silent2/run.log 2>&1
python3 $D/probe_silent.py litolff 14 $D/silent2/litolff-p14.json >> $D/silent2/run.log 2>&1
python3 $D/probe_silent.py litolff 15 $D/silent2/litolff-p15.json >> $D/silent2/run.log 2>&1
python3 $D/probe_silent.py litolff 16 $D/silent2/litolff-p16.json >> $D/silent2/run.log 2>&1
echo ALLDONE >> $D/silent2/run.log
