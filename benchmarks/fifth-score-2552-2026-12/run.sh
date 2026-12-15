#!/bin/bash
# lane 2.552: Mahler 5 mvt 1 (Peters 1904), pdf pages 0-9, one serial gather through export
set -uo pipefail
W=/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a96c9d10cbac0ec62
M=/Users/seanjohnson/Desktop/ReEngrave
cd $W
export OMR_SURYA_KEEP_ALIVE=0 OMRNED_PYTHON=$M/.venv-omrned/bin/python
D=$W/out/2552-run
REC=$M/library/_shared-records/mahler5-peters-mvt1-whole-20261215-fifth.record.json
PDF=$M/library/editions/mahler/symphony-5-gmw-44/mahler--symphony-5-gmw-44--peters-1904--imslp111956.pdf
echo "commit $(git rev-parse HEAD) start $(date +%FT%T)" > $D/summary.txt
python3 -u -m tools.omr.staged "$PDF" --pages 0-9 --dpi 600 --weights auto --route-weights --progress --out "$REC" --musicxml $D/out.musicxml --lilypond $D/out.ly --pdf $D/out.pdf > $D/run.log 2>&1
echo "exit $? end $(date +%FT%T)" >> $D/summary.txt
ls -l "$REC" $D >> $D/summary.txt 2>&1
