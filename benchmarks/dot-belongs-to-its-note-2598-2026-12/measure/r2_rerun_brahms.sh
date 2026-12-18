#!/bin/zsh
# 2.598 r2: re-run the Brahms ON arms only (after the word/notehead owners were taken out); run from the worktree root.  zsh r2_rerun_brahms.sh OUT_RUN OUT_PAGES BRAHMS_GATHERED_058
set -u
ROOT=$PWD; export OMR_SURYA_KEEP_ALIVE=0; export NOT_DROPPED_ON=OMR_DOT_NEVER_ANOTHER_MARKS_INK
A=$ROOT/benchmarks/not-dropped-without-a-trace-2594-2026-12/measure/arm.py
python3 $A $ROOT $HOME/Desktop/ReEngrave-manager-briefs/2026-12-14/data_2594/brahms.on.gathered.record.json brahms on 1 ${1:A} readj > ${1:A}/on.brahms.log 2>&1
python3 -m tools.omr.staged.bar_truth score ${1:A}/brahms.on.musicxml --plate brahms --page 1 --json ${1:A}/score_on_brahms_1.json > ${1:A}/score_on_brahms_1.txt 2>&1
OMR_DOT_NEVER_ANOTHER_MARKS_INK=1 python3 $ROOT/benchmarks/dot-belongs-to-its-note-2598-2026-12/measure/readj_pages.py ${3:A} 0,5,8 ${2:A}/brahms058.on.readj.record.json > ${2:A}/brahms058.on.log 2>&1
echo DONE > ${1:A}/rerun.txt
