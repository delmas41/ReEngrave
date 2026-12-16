import json, sys, collections, re
sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a8f13950875e15ed0")
from tools.omr.staged import export as E
from tools.omr.staged.record_io import load_record
from tools.omr.staged import lane_report as L
src, plate, out = sys.argv[1:4]
S="/private/tmp/claude-501/s/939606582134/scratchpad/"
R=json.load(open(S+"l2578/trace.json"))
kept=[b["subj"] for b in R["boxes"] if b["fate"]=="kept_not_written" and b["plate"]==plate]
result = load_record(src)
if 'record' not in result: result={'record':result,'summary':{}}
with L.traced_export():
    xml, report = E.to_musicxml(result)
# walk the report for bar-keyed rows
bars=collections.defaultdict(list)
def walk(o,path):
    if isinstance(o,dict):
        if all(k in o for k in ("page","system","staff","cell")):
            bars[(o["page"],o["system"],o["staff"],o["cell"])].append(path)
        for k,v in o.items(): walk(v,path+"/"+str(k))
    elif isinstance(o,list):
        for v in o: walk(v,path)
walk(report,"")
for g in kept:
    p,s,st,c,_=[int(x) for x in g.split("/")[1:]]
    print(g, (p,s,st,c), sorted(set(bars.get((p,s,st,c),[]))))
json.dump({k:sorted(set(v)) for k,v in [(str(k),v) for k,v in bars.items()]},open(out,"w"))
