#!/bin/bash
# tidy.sh PL P ARM... : once the page's score and every named arm's judged score parse, remove exactly those arms' mini-records (mine). MusicXML and the JSON stay.
L=/private/tmp/claude-501/s/939606582134/scratchpad/l2719; W=/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-af6bf10a8e1ff65b1; export PYTHONPATH=$W; cd $W
pl=$1; p=$2; shift 2; doc=litolff-fullsize; [ $pl = bra ] && doc=brahms
for a in "$@"; do
  r=$L/arms/$pl.p$p.$a.mini-record.json; [ -f "$r" ] || continue
  j=$L/truth/judged.$pl.p$p.$a.json; python3 -m tools.omr.staged.judged score $r --doc $doc --json $j > $L/truth/judged.$pl.p$p.$a.txt 2>&1
  c=on; [ $a = mainun ] && c=mainun
  if python3 -c "import json,sys;[json.load(open(f)) for f in sys.argv[1:]]" $j $L/truth/cmp.$pl.p$p.$c.json $L/arms/$pl.p$p.$a.symbols.json $L/arms/$pl.p$p.$a.nm.json && [ -s $L/arms/$pl.p$p.$a.musicxml ]; then rm "$r"; echo "removed $pl.p$p.$a"; else echo "KEPT $pl.p$p.$a: $(tail -1 $L/truth/judged.$pl.p$p.$a.txt | cut -c1-150)"; fi
done
