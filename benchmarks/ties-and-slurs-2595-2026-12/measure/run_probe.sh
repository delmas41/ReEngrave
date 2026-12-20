#!/bin/zsh
# 2.595 r1: the instrumented re-adjudication (probe.py) of both saved records, one after the other.  zsh run_probe.sh OUTDIR DATA
set -u
ROOT=$PWD; OUT=${1:A}; DATA=${2:A}; M=${0:A:h}; export OMR_SURYA_KEEP_ALIVE=0; mkdir -p $OUT
for pl in litolff brahms; do python3 $M/probe.py $ROOT $DATA/$pl.on.gathered.record.json $OUT/probe_$pl.json > $OUT/probe_$pl.log 2>&1; echo "$pl rc=$?" >> $OUT/summary.txt; done
echo DONE >> $OUT/summary.txt
