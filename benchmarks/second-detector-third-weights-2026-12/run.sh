#!/bin/zsh
cd /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a79f9ec0c13bddf1d
export OMRNED_PYTHON=/Users/seanjohnson/Desktop/ReEngrave/.venv-omrned/bin/python OMR_SURYA_KEEP_ALIVE=0 LANE_REPORT_SAMPLE=/private/tmp/claude-501/s/939606582134/scratchpad/r2511/sample.json
S=/private/tmp/claude-501/s/939606582134/scratchpad/r2511
L=omr-weights/candidates/scale2110-OLD896-raw-2026-10-13.pt
for arm in oct third; do
  if [ $arm = oct ]; then W=/Users/seanjohnson/Desktop/ReEngrave/omr-weights/candidates/scale2110-OLD896-raw-2026-10-13.pt; else W=/Users/seanjohnson/Desktop/ReEngrave/omr-weights/candidates/2509-third-s1-revB.pt; fi
  ln -sfn $W $L
  echo "$arm start $(date +%H:%M) $(git rev-parse --short HEAD) weights $(readlink $L) $(shasum $W | cut -c1-12)" >> $S/status.txt
  python3 -m tools.omr.staged.lane_report --from gather --cell-map master --plates litolff,brahms --workers 2 --tag 20261213-night --flag OMR_SECOND_HOLLOW_DETECTOR --out $S/$arm > $S/$arm.log 2>&1
  echo "$arm exit $? $(date +%H:%M)" >> $S/status.txt
done
