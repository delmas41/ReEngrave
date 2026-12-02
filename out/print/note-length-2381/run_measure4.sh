#!/bin/zsh
cd "$(dirname $0)/../../.."
export OMR_SURYA_KEEP_ALIVE=0
D=out/print/note-length-2381
while ! grep -q ALLDONE $D/on2/run.log 2>/dev/null; do sleep 20; done
OMR_CHORD_STEM_COUNT=1 OMR_UNSEEN_STEM_IS_A_GUESS=1 python3 $D/probe.py brahms 10 $D/on2/brahms-p10.json glyph/10/0/6/2/5 >> $D/on2/run.log 2>&1
OMR_CHORD_STEM_COUNT=1 OMR_UNSEEN_STEM_IS_A_GUESS=1 python3 $D/probe.py brahms 12 $D/on2/brahms-p12.json glyph/12/1/0/0/15 >> $D/on2/run.log 2>&1
OMR_CHORD_STEM_COUNT=1 OMR_UNSEEN_STEM_IS_A_GUESS=1 python3 $D/probe.py brahms 15 $D/on2/brahms-p15.json glyph/15/1/9/5/4 >> $D/on2/run.log 2>&1
OMR_CHORD_STEM_COUNT=1 OMR_UNSEEN_STEM_IS_A_GUESS=1 python3 $D/probe.py brahms 16 $D/on2/brahms-p16.json glyph/16/0/11/1/1 >> $D/on2/run.log 2>&1
OMR_CHORD_STEM_COUNT=1 OMR_UNSEEN_STEM_IS_A_GUESS=1 python3 $D/probe.py brahms 18 $D/on2/brahms-p18.json glyph/18/1/9/6/9 >> $D/on2/run.log 2>&1
OMR_CHORD_STEM_COUNT=1 OMR_UNSEEN_STEM_IS_A_GUESS=1 python3 $D/probe.py brahms 19 $D/on2/brahms-p19.json glyph/19/1/2/2/9 >> $D/on2/run.log 2>&1
OMR_CHORD_STEM_COUNT=1 OMR_UNSEEN_STEM_IS_A_GUESS=1 python3 $D/probe.py brahms 2 $D/on2/brahms-p2.json glyph/2/1/10/0/7 glyph/2/1/10/0/8 glyph/2/1/10/0/9 >> $D/on2/run.log 2>&1
OMR_CHORD_STEM_COUNT=1 OMR_UNSEEN_STEM_IS_A_GUESS=1 python3 $D/probe.py brahms 21 $D/on2/brahms-p21.json glyph/21/0/4/3/7 >> $D/on2/run.log 2>&1
OMR_CHORD_STEM_COUNT=1 OMR_UNSEEN_STEM_IS_A_GUESS=1 python3 $D/probe.py brahms 3 $D/on2/brahms-p3.json glyph/3/0/9/4/8 glyph/3/0/1/3/6 >> $D/on2/run.log 2>&1
OMR_CHORD_STEM_COUNT=1 OMR_UNSEEN_STEM_IS_A_GUESS=1 python3 $D/probe.py brahms 4 $D/on2/brahms-p4.json glyph/4/0/9/9/7 glyph/4/0/1/10/10 >> $D/on2/run.log 2>&1
OMR_CHORD_STEM_COUNT=1 OMR_UNSEEN_STEM_IS_A_GUESS=1 python3 $D/probe.py brahms 5 $D/on2/brahms-p5.json glyph/5/1/9/6/8 glyph/5/1/9/7/7 >> $D/on2/run.log 2>&1
OMR_CHORD_STEM_COUNT=1 OMR_UNSEEN_STEM_IS_A_GUESS=1 python3 $D/probe.py brahms 22 $D/on2/brahms-p22.json glyph/22/0/3/1/3 >> $D/on2/run.log 2>&1
echo ALLDONE4 >> $D/on2/run.log
