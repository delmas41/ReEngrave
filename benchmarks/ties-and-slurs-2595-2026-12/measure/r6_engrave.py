# 2.595 r6 item 3: the real STAGED LilyPond path (lilypond.to_lilypond) on an all-ON re-adjudicated record; every bar number shown so the bars can be found
import sys, os, re, json
sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a1525fb55ea258946")
for k in ("OMR_ARC_END_WHERE_ITS_INK_ENDS", "OMR_ARC_TWO_AT_ONE_NOTE", "OMR_ARC_UNREAD_KIND_DRAWN", "OMR_ARC_TWO_RUNS_ONE_PAIR_MARKED", "OMR_ARC_EDGE_TO_NEXT_FIRST_NOTE"):
    os.environ[k] = "1"
from tools.omr.staged.record_io import load_record
from tools.omr.staged import lilypond as L
res = load_record(sys.argv[1]); res = res if "record" in res else {"record": res, "summary": {}}
ly, rep = L.to_lilypond(res)
ly = ly.replace("\\layout {", "\\layout {\n  \\context { \\Score barNumberVisibility = #all-bar-numbers-visible \\override BarNumber.break-visibility = ##(#t #t #t) }", 1)
open(sys.argv[2], "w").write(ly)
print("ly written", len(ly), "has layout", "\\layout {" in ly)
