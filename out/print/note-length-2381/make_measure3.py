"""2.381: write run_measure3.sh -- both flags ON over all 23 pages (on2); OFF for the pages off1 lacks; one saved page at a time."""
import collections
import json
import pathlib

HERE = pathlib.Path(__file__).parent
tg = json.loads((HERE / "targets.json").read_text())
gl = collections.defaultdict(list)
for t in tg:
    gl[(t["plate"], t["page"])].append(t["glyph"])
done_off = {("brahms", p) for p in (2, 3, 4, 5, 12, 21)} | {("litolff", p) for p in (9, 12, 13, 14, 15)}
L = ["#!/bin/zsh", "# 2.381: both flags ON over all 23 pages (on2); OFF for the pages off1 lacks; one saved page at a time",
     'cd "$(dirname $0)/../../.."', "export OMR_SURYA_KEEP_ALIVE=0", "D=out/print/note-length-2381", "mkdir -p $D/on2",
     "while ! grep -q ALLDONE2 $D/on1/run.log 2>/dev/null; do sleep 20; done"]
for (pl, pg) in sorted(gl):
    g = " ".join(gl[(pl, pg)])
    if (pl, pg) not in done_off:
        L.append("OMR_CHORD_STEM_COUNT=0 OMR_UNSEEN_STEM_IS_A_GUESS=0 python3 $D/probe.py %s %d $D/off1/%s-p%d.json %s >> $D/off1/run.log 2>&1" % (pl, pg, pl, pg, g))
    L.append("OMR_CHORD_STEM_COUNT=1 OMR_UNSEEN_STEM_IS_A_GUESS=1 python3 $D/probe.py %s %d $D/on2/%s-p%d.json %s >> $D/on2/run.log 2>&1" % (pl, pg, pl, pg, g))
L.append("echo ALLDONE >> $D/on2/run.log")
(HERE / "run_measure3.sh").write_text("\n".join(L) + "\n")
print(len(L))
