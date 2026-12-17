"""render LilyPond from a readj record with the three switches ON: ly.py RECORD OUT.ly"""
import os, sys
for n in ("OMR_NOT_DROPPED_FERMATA_ON_ITS_MARK", "OMR_NOT_DROPPED_FERMATA_ON_THE_BAR_REST", "OMR_NOT_DROPPED_ARC_OPEN_MARKED"):
    os.environ[n] = "1"
os.environ["OMR_SURYA_KEEP_ALIVE"] = "0"
ROOT = "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a3459c862559eb4af"
sys.path.insert(0, ROOT); os.chdir(ROOT)
from tools.omr.staged.record_io import load_record
from tools.omr.staged import lilypond as LY
res = load_record(sys.argv[1])
if "record" not in res: res = {"record": res, "summary": {}}
txt = LY.to_lilypond(res)
if isinstance(txt, tuple): txt = txt[0]
open(sys.argv[2], "w").write(txt)
print("arc words", txt.count("arc: tie or slur unread"))
