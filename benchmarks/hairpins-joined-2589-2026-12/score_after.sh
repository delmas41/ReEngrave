#!/bin/zsh
# 2.589 r2: when this lane's small gather says DONE, score OFF vs ON with the shared commands into r2/RESULT.txt.
S=/private/tmp/claude-501/s/939606582134/scratchpad/l2589/r2
until [ "$(grep -c DONE $S/SUMMARY.txt 2>/dev/null)" = "2" ]; do sleep 60; done
cd /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a59c7d1f19ab8a823
{
  for p in 2 3; do python3 -m tools.omr.staged.bar_truth compare --plate litolff --page $p $S/off/litolff.off.musicxml $S/on/litolff.on.musicxml; done
  python3 -m tools.omr.staged.bar_truth compare --plate brahms --page 1 $S/off/brahms.off.musicxml $S/on/brahms.on.musicxml
  python3 -m tools.omr.staged.judged score-file --doc brahms $S/off/brahms.off.musicxml $S/on/brahms.on.musicxml | tail -1
  python3 -m tools.omr.staged.judged score-file --doc litolff $S/off/litolff.off.musicxml $S/on/litolff.on.musicxml | tail -1
  for a in off on; do for pl in brahms litolff; do echo "$pl $a blue=$(grep -c 'color="#1F6FEB"' $S/$a/$pl.$a.musicxml) wedges=$(grep -c '<wedge ' $S/$a/$pl.$a.musicxml) red=$(python3 -c "import json;print(json.load(open('$S/$a/$pl.$a.symbols.json')).get('red_bars'))")"; done; done
  grep -l "worker silent" $S/*/*.gather.log
  echo SCORED
} > $S/RESULT.txt 2>&1
rm -f $S/*/*.gathered.record.json $S/*/*.mini-record.json
