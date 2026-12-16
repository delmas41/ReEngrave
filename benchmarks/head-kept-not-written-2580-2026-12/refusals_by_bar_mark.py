import json, sys, collections
sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a8f13950875e15ed0")
from tools.omr.staged.record_io import load_record
from tools.omr.staged.review.rerun import export_with_subjects
src, plate = sys.argv[1:3]
result = load_record(src)
if 'record' not in result: result={'record':result,'summary':{}}
xml, report, refusals, placed = export_with_subjects(result)
marked=set()
def walk(o,path):
    if isinstance(o,dict):
        if all(k in o for k in ("page","system","staff","cell")) and any(x in path for x in ("red_bar_reasons","dropped_head_marks","unread_empty_bars","bars_written_red")):
            marked.add((o["page"],o["system"],o["staff"],o["cell"]))
        for k,v in o.items(): walk(v,path+"/"+str(k))
    elif isinstance(o,list):
        for v in o: walk(v,path)
walk(report,"")
c=collections.Counter()
for s,r in refusals:
    p,sy,st,ce,_=[int(x) for x in s.split("/")[1:6]]
    c[(r.split(":")[0] if r.startswith("not_a_notehead") else r, "marked" if (p,sy,st,ce) in marked else "PLAIN")]+=1
print(plate,"heads written:",len(set(g for g,_ in placed)) if False else len(placed))
for k,v in sorted(c.items()): print(" ",v,k)
