import json, sys, collections
sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a8f13950875e15ed0")
from tools.omr.staged.record_io import load_record
from tools.omr.staged.review.rerun import export_with_subjects
from tools.omr.staged import lane_report as L
src, plate, out = sys.argv[1:4]
S="/private/tmp/claude-501/s/939606582134/scratchpad/"
R=json.load(open(S+"l2578/trace.json"))
kept=[b["subj"] for b in R["boxes"] if b["fate"]=="kept_not_written" and b["plate"]==plate]
allh=[b["subj"] for b in R["boxes"] if b["plate"]==plate]
result = load_record(src)
if 'record' not in result: result={'record':result,'summary':{}}
with L.traced_export():
    xml, report, refusals, placed = export_with_subjects(result)
ref=collections.defaultdict(list)
for s,r in refusals: ref[s].append(r)
pl=collections.defaultdict(list)
for s,c in placed: pl[s].append(c)
res={}
for g in allh:
    res[g]=dict(refused=ref.get(g,[]), placed=pl.get(g,[]), written=('rg="%s"'%g) in xml)
json.dump(dict(res=res,kept=kept,notes_not_written=report.get("notes_not_written")),open(out,"w"))
for g in kept: print(g,res[g])
