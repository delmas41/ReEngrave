"""2.381: write run_measure4.sh -- after measure3, re-run ON (on2) for the pages measure3 ran before rule 2's not-one-head change (c8a3c6f90)."""
import collections
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).parent
redo = [tuple(x.split(":")) for x in sys.argv[1:]]
tg = json.loads((HERE / "targets.json").read_text())
gl = collections.defaultdict(list)
for t in tg:
    gl[(t["plate"], str(t["page"]))].append(t["glyph"])
L = ["#!/bin/zsh", 'cd "$(dirname $0)/../../.."', "export OMR_SURYA_KEEP_ALIVE=0", "D=out/print/note-length-2381",
     "while ! grep -q ALLDONE $D/on2/run.log 2>/dev/null; do sleep 20; done"]
for pl, pg in redo:
    L.append("OMR_CHORD_STEM_COUNT=1 OMR_UNSEEN_STEM_IS_A_GUESS=1 python3 $D/probe.py %s %s $D/on2/%s-p%s.json %s >> $D/on2/run.log 2>&1"
             % (pl, pg, pl, pg, " ".join(gl[(pl, pg)])))
L.append("echo ALLDONE4 >> $D/on2/run.log")
(HERE / "run_measure4.sh").write_text("\n".join(L) + "\n")
print(len(redo))
