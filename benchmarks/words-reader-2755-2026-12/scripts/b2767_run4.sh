#!/bin/zsh
T=/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-af7fde66124c61fcc
W=/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-0101/l2767
export OMRNED_PYTHON=/Users/seanjohnson/Desktop/ReEngrave/.venv-omrned/bin/python PYTHONDONTWRITEBYTECODE=1 OMR_SURYA_KEEP_ALIVE=0
cd $T
gate() { while [ $(sysctl -n vm.loadavg | awk '{print int($2)}') -ge 20 ]; do sleep 60; done; echo "$(date +%T) $(uptime)"; }
F=($(cat $W/testfiles))
gate; python3 -m pytest -q -m "not slow" --durations=5 -p no:cacheprovider $F > $W/tests.unset.log 2>&1; echo unset rc=$?
gate; OMR_SHARP_WITH_A_BROKEN_UPRIGHT_IS_NO_FLAT=1 python3 -m pytest -q -m "not slow" --durations=5 -p no:cacheprovider $F > $W/tests.on.log 2>&1; echo on rc=$?
gate; python3 -m tools.omr.staged.check > $W/check.unset.log 2>&1; echo check rc=$?
gate; OMR_SHARP_WITH_A_BROKEN_UPRIGHT_IS_NO_FLAT=1 python3 -m tools.omr.staged.check > $W/check.on.log 2>&1; echo check-on rc=$?
echo ALLDONE
