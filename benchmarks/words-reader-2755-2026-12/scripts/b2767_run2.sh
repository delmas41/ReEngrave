#!/bin/zsh
# one heavy python at a time, each started only when the 1-minute load is under 20
export PYTHONPATH=/private/tmp/claude-501/s/856574397030/scratchpad/merge PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0 OMRNED_PYTHON=/Users/seanjohnson/Desktop/ReEngrave/.venv-omrned/bin/python
cd /private/tmp/claude-501/s/856574397030/scratchpad/merge
gate() { while [ $(sysctl -n vm.loadavg | awk '{print int($2)}') -ge 20 ]; do sleep 60; done; echo "$(date +%T) $(uptime)"; }
while kill -0 65563 2>/dev/null; do sleep 30; done
echo unset-sharp1 finished
for s in 0 1; do gate; python3 -u /Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-0101/l2767/replay.py lit03 store $s > /Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-0101/l2767/replay.lit03.store.sharp$s.log 2>&1; echo store $s rc=$?; done
for p in 1 2 3; do for pair in "unset.sharp0 unset.sharp1 unset" "store.sharp0 store.sharp1 store" "unset.sharp0 store.sharp1 all" "unset.sharp0 store.sharp0 words"; do a=(${=pair}); gate; python3 -m tools.omr.staged.bar_truth compare --plate litolff-fullsize --page $p --no-record /Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-0101/l2767/replay/lit03.$a[1].musicxml /Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-0101/l2767/replay/lit03.$a[2].musicxml --json /Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-0101/l2767/replay/lit03.p$p.$a[3].json > /Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-0101/l2767/replay/lit03.p$p.$a[3].txt 2>&1; done; done
echo ALLDONE
