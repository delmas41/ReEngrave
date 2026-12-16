import json, sys, collections, inspect, re
sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a8f13950875e15ed0")
from tools.omr.staged import export as E
from tools.omr.staged.record_io import load_record
from tools.omr.staged.review.rerun import export_with_subjects
from tools.omr.staged import lane_report as L
src, plate, out = sys.argv[1:4]
S="/private/tmp/claude-501/s/939606582134/scratchpad/"
R=json.load(open(S+"l2578/trace.json"))
kept=[b["subj"] for b in R["boxes"] if b["fate"]=="kept_not_written" and b["plate"]==plate]
WHY={}
src_fn=inspect.getsource(E._file_dropped_heads)
src_fn=re.sub(r'(\n(\s+))out\["(\w+)"\] \+= 1', lambda m: '%sout["%s"] += 1%sWHY[sub]="%s"'%(m.group(1),m.group(3),m.group(1),m.group(3)), src_fn)
src_fn=src_fn.replace("if not _dropped_head_may_be_a_note(reason):\n            continue","if not _dropped_head_may_be_a_note(reason):\n            WHY[sub]='not_may_be_a_note:'+str(reason)\n            continue")
ns=dict(E.__dict__); ns["WHY"]=WHY
exec(src_fn, ns)
E._file_dropped_heads=ns["_file_dropped_heads"]
result = load_record(src)
if 'record' not in result: result={'record':result,'summary':{}}
with L.traced_export():
    xml, report, refusals, placed = export_with_subjects(result)
dh=report.get("dropped_head_marks")
print("mode", dh and dh["mode"], "filed", dh and dh["filed"], "bars", dh and dh["bars"], "spots", dh and dh["spots_marked"])
lst=dh["list"] if dh else []
print("sample list entry", json.dumps(lst[:1],default=str)[:600])
ref=collections.defaultdict(list)
for s,r in refusals: ref[s].append(r)
for g in kept:
    print(g, ref.get(g), WHY.get(g))
json.dump(dict(WHY=WHY,list=lst,kept=kept),open(out,"w"),default=str)
open(out+".xml","w").write(xml)
