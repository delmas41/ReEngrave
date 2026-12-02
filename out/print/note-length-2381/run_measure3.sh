#!/bin/zsh
# 2.381: both flags ON over all 23 pages (on2); OFF for the pages off1 lacks; one saved page at a time
cd "$(dirname $0)/../../.."
export OMR_SURYA_KEEP_ALIVE=0
D=out/print/note-length-2381
mkdir -p $D/on2
while ! grep -q ALLDONE2 $D/on1/run.log 2>/dev/null; do sleep 20; done
OMR_CHORD_STEM_COUNT=1 OMR_UNSEEN_STEM_IS_A_GUESS=1 python3 $D/probe.py brahms 2 $D/on2/brahms-p2.json glyph/2/1/10/0/7 glyph/2/1/10/0/8 glyph/2/1/10/0/9 >> $D/on2/run.log 2>&1
OMR_CHORD_STEM_COUNT=1 OMR_UNSEEN_STEM_IS_A_GUESS=1 python3 $D/probe.py brahms 3 $D/on2/brahms-p3.json glyph/3/0/9/4/8 glyph/3/0/1/3/6 >> $D/on2/run.log 2>&1
OMR_CHORD_STEM_COUNT=1 OMR_UNSEEN_STEM_IS_A_GUESS=1 python3 $D/probe.py brahms 4 $D/on2/brahms-p4.json glyph/4/0/9/9/7 glyph/4/0/1/10/10 >> $D/on2/run.log 2>&1
OMR_CHORD_STEM_COUNT=1 OMR_UNSEEN_STEM_IS_A_GUESS=1 python3 $D/probe.py brahms 5 $D/on2/brahms-p5.json glyph/5/1/9/6/8 glyph/5/1/9/7/7 >> $D/on2/run.log 2>&1
OMR_CHORD_STEM_COUNT=0 OMR_UNSEEN_STEM_IS_A_GUESS=0 python3 $D/probe.py brahms 10 $D/off1/brahms-p10.json glyph/10/0/6/2/5 >> $D/off1/run.log 2>&1
OMR_CHORD_STEM_COUNT=1 OMR_UNSEEN_STEM_IS_A_GUESS=1 python3 $D/probe.py brahms 10 $D/on2/brahms-p10.json glyph/10/0/6/2/5 >> $D/on2/run.log 2>&1
OMR_CHORD_STEM_COUNT=1 OMR_UNSEEN_STEM_IS_A_GUESS=1 python3 $D/probe.py brahms 12 $D/on2/brahms-p12.json glyph/12/1/0/0/15 >> $D/on2/run.log 2>&1
OMR_CHORD_STEM_COUNT=0 OMR_UNSEEN_STEM_IS_A_GUESS=0 python3 $D/probe.py brahms 15 $D/off1/brahms-p15.json glyph/15/1/9/5/4 >> $D/off1/run.log 2>&1
OMR_CHORD_STEM_COUNT=1 OMR_UNSEEN_STEM_IS_A_GUESS=1 python3 $D/probe.py brahms 15 $D/on2/brahms-p15.json glyph/15/1/9/5/4 >> $D/on2/run.log 2>&1
OMR_CHORD_STEM_COUNT=0 OMR_UNSEEN_STEM_IS_A_GUESS=0 python3 $D/probe.py brahms 16 $D/off1/brahms-p16.json glyph/16/0/11/1/1 >> $D/off1/run.log 2>&1
OMR_CHORD_STEM_COUNT=1 OMR_UNSEEN_STEM_IS_A_GUESS=1 python3 $D/probe.py brahms 16 $D/on2/brahms-p16.json glyph/16/0/11/1/1 >> $D/on2/run.log 2>&1
OMR_CHORD_STEM_COUNT=0 OMR_UNSEEN_STEM_IS_A_GUESS=0 python3 $D/probe.py brahms 18 $D/off1/brahms-p18.json glyph/18/1/9/6/9 >> $D/off1/run.log 2>&1
OMR_CHORD_STEM_COUNT=1 OMR_UNSEEN_STEM_IS_A_GUESS=1 python3 $D/probe.py brahms 18 $D/on2/brahms-p18.json glyph/18/1/9/6/9 >> $D/on2/run.log 2>&1
OMR_CHORD_STEM_COUNT=0 OMR_UNSEEN_STEM_IS_A_GUESS=0 python3 $D/probe.py brahms 19 $D/off1/brahms-p19.json glyph/19/1/2/2/9 >> $D/off1/run.log 2>&1
OMR_CHORD_STEM_COUNT=1 OMR_UNSEEN_STEM_IS_A_GUESS=1 python3 $D/probe.py brahms 19 $D/on2/brahms-p19.json glyph/19/1/2/2/9 >> $D/on2/run.log 2>&1
OMR_CHORD_STEM_COUNT=1 OMR_UNSEEN_STEM_IS_A_GUESS=1 python3 $D/probe.py brahms 21 $D/on2/brahms-p21.json glyph/21/0/4/3/7 >> $D/on2/run.log 2>&1
OMR_CHORD_STEM_COUNT=0 OMR_UNSEEN_STEM_IS_A_GUESS=0 python3 $D/probe.py brahms 22 $D/off1/brahms-p22.json glyph/22/0/3/1/3 >> $D/off1/run.log 2>&1
OMR_CHORD_STEM_COUNT=1 OMR_UNSEEN_STEM_IS_A_GUESS=1 python3 $D/probe.py brahms 22 $D/on2/brahms-p22.json glyph/22/0/3/1/3 >> $D/on2/run.log 2>&1
OMR_CHORD_STEM_COUNT=0 OMR_UNSEEN_STEM_IS_A_GUESS=0 python3 $D/probe.py brahms 23 $D/off1/brahms-p23.json glyph/23/1/3/3/24 >> $D/off1/run.log 2>&1
OMR_CHORD_STEM_COUNT=1 OMR_UNSEEN_STEM_IS_A_GUESS=1 python3 $D/probe.py brahms 23 $D/on2/brahms-p23.json glyph/23/1/3/3/24 >> $D/on2/run.log 2>&1
OMR_CHORD_STEM_COUNT=0 OMR_UNSEEN_STEM_IS_A_GUESS=0 python3 $D/probe.py brahms 24 $D/off1/brahms-p24.json glyph/24/1/0/8/8 >> $D/off1/run.log 2>&1
OMR_CHORD_STEM_COUNT=1 OMR_UNSEEN_STEM_IS_A_GUESS=1 python3 $D/probe.py brahms 24 $D/on2/brahms-p24.json glyph/24/1/0/8/8 >> $D/on2/run.log 2>&1
OMR_CHORD_STEM_COUNT=0 OMR_UNSEEN_STEM_IS_A_GUESS=0 python3 $D/probe.py litolff 3 $D/off1/litolff-p3.json glyph/3/0/2/4/4 glyph/3/0/2/4/6 >> $D/off1/run.log 2>&1
OMR_CHORD_STEM_COUNT=1 OMR_UNSEEN_STEM_IS_A_GUESS=1 python3 $D/probe.py litolff 3 $D/on2/litolff-p3.json glyph/3/0/2/4/4 glyph/3/0/2/4/6 >> $D/on2/run.log 2>&1
OMR_CHORD_STEM_COUNT=0 OMR_UNSEEN_STEM_IS_A_GUESS=0 python3 $D/probe.py litolff 6 $D/off1/litolff-p6.json glyph/6/1/0/9/9 glyph/6/1/1/10/7 >> $D/off1/run.log 2>&1
OMR_CHORD_STEM_COUNT=1 OMR_UNSEEN_STEM_IS_A_GUESS=1 python3 $D/probe.py litolff 6 $D/on2/litolff-p6.json glyph/6/1/0/9/9 glyph/6/1/1/10/7 >> $D/on2/run.log 2>&1
OMR_CHORD_STEM_COUNT=0 OMR_UNSEEN_STEM_IS_A_GUESS=0 python3 $D/probe.py litolff 8 $D/off1/litolff-p8.json glyph/8/0/2/5/0 glyph/8/0/0/15/4 >> $D/off1/run.log 2>&1
OMR_CHORD_STEM_COUNT=1 OMR_UNSEEN_STEM_IS_A_GUESS=1 python3 $D/probe.py litolff 8 $D/on2/litolff-p8.json glyph/8/0/2/5/0 glyph/8/0/0/15/4 >> $D/on2/run.log 2>&1
OMR_CHORD_STEM_COUNT=1 OMR_UNSEEN_STEM_IS_A_GUESS=1 python3 $D/probe.py litolff 9 $D/on2/litolff-p9.json glyph/9/0/0/2/1 glyph/9/0/0/2/4 >> $D/on2/run.log 2>&1
OMR_CHORD_STEM_COUNT=1 OMR_UNSEEN_STEM_IS_A_GUESS=1 python3 $D/probe.py litolff 12 $D/on2/litolff-p12.json glyph/12/0/2/5/3 >> $D/on2/run.log 2>&1
OMR_CHORD_STEM_COUNT=1 OMR_UNSEEN_STEM_IS_A_GUESS=1 python3 $D/probe.py litolff 13 $D/on2/litolff-p13.json glyph/13/1/6/9/6 glyph/13/0/3/1/2 glyph/13/0/3/1/7 >> $D/on2/run.log 2>&1
OMR_CHORD_STEM_COUNT=1 OMR_UNSEEN_STEM_IS_A_GUESS=1 python3 $D/probe.py litolff 14 $D/on2/litolff-p14.json glyph/14/0/4/8/1 glyph/14/0/4/4/0 >> $D/on2/run.log 2>&1
OMR_CHORD_STEM_COUNT=1 OMR_UNSEEN_STEM_IS_A_GUESS=1 python3 $D/probe.py litolff 15 $D/on2/litolff-p15.json glyph/15/0/1/9/1 >> $D/on2/run.log 2>&1
OMR_CHORD_STEM_COUNT=0 OMR_UNSEEN_STEM_IS_A_GUESS=0 python3 $D/probe.py litolff 16 $D/off1/litolff-p16.json glyph/16/0/0/5/2 glyph/16/1/10/1/3 glyph/16/1/10/1/1 glyph/16/0/0/5/1 >> $D/off1/run.log 2>&1
OMR_CHORD_STEM_COUNT=1 OMR_UNSEEN_STEM_IS_A_GUESS=1 python3 $D/probe.py litolff 16 $D/on2/litolff-p16.json glyph/16/0/0/5/2 glyph/16/1/10/1/3 glyph/16/1/10/1/1 glyph/16/0/0/5/1 >> $D/on2/run.log 2>&1
echo ALLDONE >> $D/on2/run.log
