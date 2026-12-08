cd /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-adab97cc315f50845
export OMRNED_PYTHON=/Users/seanjohnson/Desktop/ReEngrave/.venv-omrned/bin/python OMR_SURYA_KEEP_ALIVE=0
while [ "$(ps -eo command | grep -c '[t]ools.omr.staged.lane_report')" -ge 2 ]; do sleep 120; done
LANE_REPORT_SAMPLE=/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-adab97cc315f50845/out/lane-report/n398/sample.json python3 -m tools.omr.staged.lane_report --from adjudicate --cell-map master --plates brahms --workers 2 --tag 20261202-night --flag OMR_OTHER_STEM_IS_ANOTHER_EVENT --out /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-adab97cc315f50845/out/lane-report/n398/A > /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-adab97cc315f50845/out/lane-report/n398/A.log 2>&1
echo done > /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-adab97cc315f50845/out/lane-report/n398/done
