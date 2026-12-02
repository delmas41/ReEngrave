#!/bin/zsh
# 2.381 step 0: one saved page at a time on this tree; TAG names the output folder
cd "$(dirname $0)/../../.."
export OMR_SURYA_KEEP_ALIVE=0
TAG=${TAG:-main}
mkdir -p out/print/note-length-2381/$TAG
python3 out/print/note-length-2381/probe_silent.py brahms 2 out/print/note-length-2381/$TAG/brahms-p2.json >> out/print/note-length-2381/$TAG/run.log 2>&1
python3 out/print/note-length-2381/probe_silent.py brahms 3 out/print/note-length-2381/$TAG/brahms-p3.json >> out/print/note-length-2381/$TAG/run.log 2>&1
python3 out/print/note-length-2381/probe_silent.py brahms 4 out/print/note-length-2381/$TAG/brahms-p4.json >> out/print/note-length-2381/$TAG/run.log 2>&1
python3 out/print/note-length-2381/probe_silent.py brahms 5 out/print/note-length-2381/$TAG/brahms-p5.json >> out/print/note-length-2381/$TAG/run.log 2>&1
python3 out/print/note-length-2381/probe_silent.py brahms 10 out/print/note-length-2381/$TAG/brahms-p10.json >> out/print/note-length-2381/$TAG/run.log 2>&1
python3 out/print/note-length-2381/probe_silent.py brahms 12 out/print/note-length-2381/$TAG/brahms-p12.json >> out/print/note-length-2381/$TAG/run.log 2>&1
python3 out/print/note-length-2381/probe_silent.py brahms 15 out/print/note-length-2381/$TAG/brahms-p15.json >> out/print/note-length-2381/$TAG/run.log 2>&1
python3 out/print/note-length-2381/probe_silent.py brahms 16 out/print/note-length-2381/$TAG/brahms-p16.json >> out/print/note-length-2381/$TAG/run.log 2>&1
python3 out/print/note-length-2381/probe_silent.py brahms 18 out/print/note-length-2381/$TAG/brahms-p18.json >> out/print/note-length-2381/$TAG/run.log 2>&1
python3 out/print/note-length-2381/probe_silent.py brahms 19 out/print/note-length-2381/$TAG/brahms-p19.json >> out/print/note-length-2381/$TAG/run.log 2>&1
python3 out/print/note-length-2381/probe_silent.py brahms 21 out/print/note-length-2381/$TAG/brahms-p21.json >> out/print/note-length-2381/$TAG/run.log 2>&1
python3 out/print/note-length-2381/probe_silent.py brahms 22 out/print/note-length-2381/$TAG/brahms-p22.json >> out/print/note-length-2381/$TAG/run.log 2>&1
python3 out/print/note-length-2381/probe_silent.py brahms 23 out/print/note-length-2381/$TAG/brahms-p23.json >> out/print/note-length-2381/$TAG/run.log 2>&1
python3 out/print/note-length-2381/probe_silent.py brahms 24 out/print/note-length-2381/$TAG/brahms-p24.json >> out/print/note-length-2381/$TAG/run.log 2>&1
python3 out/print/note-length-2381/probe_silent.py litolff 3 out/print/note-length-2381/$TAG/litolff-p3.json >> out/print/note-length-2381/$TAG/run.log 2>&1
python3 out/print/note-length-2381/probe_silent.py litolff 6 out/print/note-length-2381/$TAG/litolff-p6.json >> out/print/note-length-2381/$TAG/run.log 2>&1
python3 out/print/note-length-2381/probe_silent.py litolff 8 out/print/note-length-2381/$TAG/litolff-p8.json >> out/print/note-length-2381/$TAG/run.log 2>&1
python3 out/print/note-length-2381/probe_silent.py litolff 9 out/print/note-length-2381/$TAG/litolff-p9.json >> out/print/note-length-2381/$TAG/run.log 2>&1
python3 out/print/note-length-2381/probe_silent.py litolff 12 out/print/note-length-2381/$TAG/litolff-p12.json >> out/print/note-length-2381/$TAG/run.log 2>&1
python3 out/print/note-length-2381/probe_silent.py litolff 13 out/print/note-length-2381/$TAG/litolff-p13.json >> out/print/note-length-2381/$TAG/run.log 2>&1
python3 out/print/note-length-2381/probe_silent.py litolff 14 out/print/note-length-2381/$TAG/litolff-p14.json >> out/print/note-length-2381/$TAG/run.log 2>&1
python3 out/print/note-length-2381/probe_silent.py litolff 15 out/print/note-length-2381/$TAG/litolff-p15.json >> out/print/note-length-2381/$TAG/run.log 2>&1
python3 out/print/note-length-2381/probe_silent.py litolff 16 out/print/note-length-2381/$TAG/litolff-p16.json >> out/print/note-length-2381/$TAG/run.log 2>&1
echo ALLDONE >> out/print/note-length-2381/$TAG/run.log
