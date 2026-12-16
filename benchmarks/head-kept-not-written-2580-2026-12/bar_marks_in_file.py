import json, sys, collections, re
sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a8f13950875e15ed0")
from tools.omr.staged import export as E
from tools.omr.staged.record_io import load_record
src, plate = sys.argv[1:3]
S="/private/tmp/claude-501/s/939606582134/scratchpad/"
R=json.load(open(S+"l2578/trace.json"))
kept=[b["subj"] for b in R["boxes"] if b["fate"]=="kept_not_written" and b["plate"]==plate]
result = load_record(src)
if 'record' not in result: result={'record':result,'summary':{}}
xml, report = E.to_musicxml(result)
open(S+"l2580/t4_%s.xml"%plate,"w").write(xml)
rows=collections.defaultdict(list)
def walk(o,path):
    if isinstance(o,dict):
        if all(k in o for k in ("page","system","staff","cell")) and "measure" in o:
            rows[(o["page"],o["system"],o["staff"],o["cell"])].append((path,o.get("part"),o["measure"]))
        for k,v in o.items(): walk(v,path+"/"+str(k))
    elif isinstance(o,list):
        for v in o: walk(v,path)
walk(report,"")
parts=re.split(r'(?=<part id=)',xml)
for g in kept:
    p,s,st,c,_=[int(x) for x in g.split("/")[1:]]
    rs=rows.get((p,s,st,c),[])
    if not rs: print(g,"NO ROW"); continue
    path,part,meas=rs[0]
    seg=[x for x in parts if x.startswith('<part id="%s"'%part)][0]
    m=re.search(r'<measure number="%s"[^>]*>(.*?)</measure>'%re.escape(str(meas)),seg,re.S)
    body=m.group(1) if m else ""
    words=re.findall(r'<words[^>]*>([^<]*)</words>',body)
    cols=set(re.findall(r'color="(#[0-9A-Fa-f]+)"',body))
    print(g,"part",part,"m",meas,[r[0].split("/")[1] for r in rs][:3],"words",words,"colors",sorted(cols),"bracket" ,"bracket" in body)
