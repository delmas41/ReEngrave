#!/bin/zsh
# 2.592 baseline: re-adjudicate + export the saved page records on this tree, then score against Sean's bars.
cd ${0:A:h}/../..
S=/private/tmp/claude-501/s/939606582134/scratchpad
OUT=$1; mkdir -p $OUT/score
for p in litolff brahms; do
  python3 benchmarks/loss-ledger-2592-2026-12/dump.py $p $S/read3/on/$p.on.gathered.record.json $OUT >> $OUT/dump.log 2>&1
done
python3 -m tools.omr.staged.bar_truth score --plate brahms --page 1 --json $OUT/score/brahms_p1.json $OUT/brahms.musicxml > $OUT/score/brahms_p1.txt 2>&1
for pg in 2 3; do python3 -m tools.omr.staged.bar_truth score --plate litolff --page $pg --json $OUT/score/litolff_p$pg.json $OUT/litolff.musicxml > $OUT/score/litolff_p$pg.txt 2>&1; done
echo DONE >> $OUT/dump.log
