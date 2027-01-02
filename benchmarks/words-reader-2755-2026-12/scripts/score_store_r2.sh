#!/bin/zsh
# bar_truth per answered page: main (unset) -> words, main -> store, words -> store. usage: zsh score.sh
W=/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-0101/l2756r2
T=/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ab65d6c90dbc14882
export PYTHONPATH=$T PYTHONDONTWRITEBYTECODE=1 OMRNED_PYTHON=/Users/seanjohnson/Desktop/ReEngrave/.venv-omrned/bin/python
for v in ${(k)parameters[(I)OMR_*]}; do [ $v = OMRNED_PYTHON ] || unset $v; done
mkdir -p $W/score
cd $T
for spec in "bra01 brahms 1" "bra35 brahms 4 5" "bra78 brahms 8" "bra1314 brahms 14" "bra1819 brahms 19" "bra2425 brahms 25" "lit03 litolff-fullsize 1 2 3" "lit45 litolff-fullsize 5" "lit69 litolff-fullsize 7 8 9"; do
  a=(${(z)spec}); n=$a[1]; plate=$a[2]
  for p in ${a[3,-1]}; do
    for pair in "unset words" "unset store" "words store"; do
      x=${pair% *}; y=${pair#* }
      [ -f $W/replay/$n.$x.musicxml -a -f $W/replay/$n.$y.musicxml ] || continue
      [ -f $W/score/$n.p$p.$x-$y.txt ] && continue
      python3 -m tools.omr.staged.bar_truth compare --plate $plate --page $p --no-record $W/replay/$n.$x.musicxml $W/replay/$n.$y.musicxml --json $W/score/$n.p$p.$x-$y.json > $W/score/$n.p$p.$x-$y.txt 2>&1
    done
  done
done
