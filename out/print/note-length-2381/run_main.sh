#!/bin/zsh
# 2.381 step 0: one saved page at a time on this tree; TAG names the output folder
cd "$(dirname $0)/../../.."
export OMR_SURYA_KEEP_ALIVE=0
TAG=${TAG:-main}
mkdir -p out/print/note-length-2381/$TAG
python3 out/print/note-length-2381/probe.py brahms 2 out/print/note-length-2381/$TAG/brahms-p2.json glyph/2/1/10/0/7 glyph/2/1/10/0/8 glyph/2/1/10/0/9 >> out/print/note-length-2381/$TAG/run.log 2>&1
python3 out/print/note-length-2381/probe.py brahms 3 out/print/note-length-2381/$TAG/brahms-p3.json glyph/3/0/9/4/8 glyph/3/0/1/3/6 >> out/print/note-length-2381/$TAG/run.log 2>&1
python3 out/print/note-length-2381/probe.py brahms 4 out/print/note-length-2381/$TAG/brahms-p4.json glyph/4/0/9/9/7 glyph/4/0/1/10/10 >> out/print/note-length-2381/$TAG/run.log 2>&1
python3 out/print/note-length-2381/probe.py brahms 5 out/print/note-length-2381/$TAG/brahms-p5.json glyph/5/1/9/6/8 glyph/5/1/9/7/7 >> out/print/note-length-2381/$TAG/run.log 2>&1
python3 out/print/note-length-2381/probe.py brahms 10 out/print/note-length-2381/$TAG/brahms-p10.json glyph/10/0/6/2/5 >> out/print/note-length-2381/$TAG/run.log 2>&1
python3 out/print/note-length-2381/probe.py brahms 12 out/print/note-length-2381/$TAG/brahms-p12.json glyph/12/1/0/0/15 >> out/print/note-length-2381/$TAG/run.log 2>&1
python3 out/print/note-length-2381/probe.py brahms 15 out/print/note-length-2381/$TAG/brahms-p15.json glyph/15/1/9/5/4 >> out/print/note-length-2381/$TAG/run.log 2>&1
python3 out/print/note-length-2381/probe.py brahms 16 out/print/note-length-2381/$TAG/brahms-p16.json glyph/16/0/11/1/1 >> out/print/note-length-2381/$TAG/run.log 2>&1
python3 out/print/note-length-2381/probe.py brahms 18 out/print/note-length-2381/$TAG/brahms-p18.json glyph/18/1/9/6/9 >> out/print/note-length-2381/$TAG/run.log 2>&1
python3 out/print/note-length-2381/probe.py brahms 19 out/print/note-length-2381/$TAG/brahms-p19.json glyph/19/1/2/2/9 >> out/print/note-length-2381/$TAG/run.log 2>&1
python3 out/print/note-length-2381/probe.py brahms 21 out/print/note-length-2381/$TAG/brahms-p21.json glyph/21/0/4/3/7 >> out/print/note-length-2381/$TAG/run.log 2>&1
python3 out/print/note-length-2381/probe.py brahms 22 out/print/note-length-2381/$TAG/brahms-p22.json glyph/22/0/3/1/3 >> out/print/note-length-2381/$TAG/run.log 2>&1
python3 out/print/note-length-2381/probe.py brahms 23 out/print/note-length-2381/$TAG/brahms-p23.json glyph/23/1/3/3/24 >> out/print/note-length-2381/$TAG/run.log 2>&1
python3 out/print/note-length-2381/probe.py brahms 24 out/print/note-length-2381/$TAG/brahms-p24.json glyph/24/1/0/8/8 >> out/print/note-length-2381/$TAG/run.log 2>&1
python3 out/print/note-length-2381/probe.py litolff 3 out/print/note-length-2381/$TAG/litolff-p3.json glyph/3/0/2/4/4 glyph/3/0/2/4/6 >> out/print/note-length-2381/$TAG/run.log 2>&1
python3 out/print/note-length-2381/probe.py litolff 6 out/print/note-length-2381/$TAG/litolff-p6.json glyph/6/1/0/9/9 glyph/6/1/1/10/7 >> out/print/note-length-2381/$TAG/run.log 2>&1
python3 out/print/note-length-2381/probe.py litolff 8 out/print/note-length-2381/$TAG/litolff-p8.json glyph/8/0/2/5/0 glyph/8/0/0/15/4 >> out/print/note-length-2381/$TAG/run.log 2>&1
python3 out/print/note-length-2381/probe.py litolff 9 out/print/note-length-2381/$TAG/litolff-p9.json glyph/9/0/0/2/1 glyph/9/0/0/2/4 >> out/print/note-length-2381/$TAG/run.log 2>&1
python3 out/print/note-length-2381/probe.py litolff 12 out/print/note-length-2381/$TAG/litolff-p12.json glyph/12/0/2/5/3 >> out/print/note-length-2381/$TAG/run.log 2>&1
python3 out/print/note-length-2381/probe.py litolff 13 out/print/note-length-2381/$TAG/litolff-p13.json glyph/13/1/6/9/6 glyph/13/0/3/1/2 glyph/13/0/3/1/7 >> out/print/note-length-2381/$TAG/run.log 2>&1
python3 out/print/note-length-2381/probe.py litolff 14 out/print/note-length-2381/$TAG/litolff-p14.json glyph/14/0/4/8/1 glyph/14/0/4/4/0 >> out/print/note-length-2381/$TAG/run.log 2>&1
python3 out/print/note-length-2381/probe.py litolff 15 out/print/note-length-2381/$TAG/litolff-p15.json glyph/15/0/1/9/1 >> out/print/note-length-2381/$TAG/run.log 2>&1
python3 out/print/note-length-2381/probe.py litolff 16 out/print/note-length-2381/$TAG/litolff-p16.json glyph/16/0/0/5/2 glyph/16/1/10/1/3 glyph/16/1/10/1/1 glyph/16/0/0/5/1 >> out/print/note-length-2381/$TAG/run.log 2>&1
echo ALLDONE >> out/print/note-length-2381/$TAG/run.log
