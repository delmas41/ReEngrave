#!/bin/zsh
cd /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a79f9ec0c13bddf1d
export OMRNED_PYTHON=/Users/seanjohnson/Desktop/ReEngrave/.venv-omrned/bin/python OMR_SURYA_KEEP_ALIVE=0 LANE_REPORT_SAMPLE=/private/tmp/claude-501/s/939606582134/scratchpad/r2511/sample.json
ln -sfn /Users/seanjohnson/Desktop/ReEngrave/omr-weights/candidates/2509-third-s1-revB.pt omr-weights/candidates/scale2110-OLD896-raw-2026-10-13.pt
for p in litolff brahms; do
echo "rerun $p start $(date +%H:%M)" >> /private/tmp/claude-501/s/939606582134/scratchpad/r2511/status.txt
python3 -m tools.omr.staged.lane_report --from gather --cell-map master --plates $p --workers 2 --tag 20261213-night --flag OMR_SECOND_HOLLOW_DETECTOR --out /private/tmp/claude-501/s/939606582134/scratchpad/r2511/third2-$p > /private/tmp/claude-501/s/939606582134/scratchpad/r2511/third2-$p.log 2>&1
echo "rerun $p exit $? $(date +%H:%M)" >> /private/tmp/claude-501/s/939606582134/scratchpad/r2511/status.txt
done
