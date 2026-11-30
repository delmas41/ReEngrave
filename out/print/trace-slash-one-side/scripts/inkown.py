import sys,json,collections
sys.path.insert(0,"/private/tmp/claude-501/trace-slash/tree")
from tools.omr.staged.ink_owner import InkOwners
R="/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-report-slices-20261127-night/"
G={"brahms":[(1,"glyph/11/1/9/0/13"),(2,"glyph/11/1/10/1/3"),(8,"glyph/16/0/10/7/6"),(9,"glyph/16/1/12/0/9"),(10,"glyph/11/1/9/0/10"),(11,"glyph/16/0/10/2/5"),(12,"glyph/16/0/11/1/9")],
   "litolff":[(3,"glyph/10/1/6/11/3"),(4,"glyph/13/1/2/11/7"),(5,"glyph/13/1/6/9/11"),(6,"glyph/13/1/10/11/5"),(7,"glyph/6/1/9/11/1")]}
for pl,gl in G.items():
    pages={g.split("/")[1] for _,g in gl}
    obs=collections.defaultdict(list);ver=collections.defaultdict(list)
    for line in open(R+pl+"/observations.jsonl"):
        i=line.find('"subject": "');
        s=line[i+12:i+30].split('"')[0].split("/")
        if len(s)>=2 and s[1] in pages and s[0]!="document": obs[s[1]].append(json.loads(line))
    sup=set()
    vv=[json.loads(l) for l in open(R+pl+"/verdicts.jsonl")]
    sup={v['supersedes'] for v in vv if v.get('supersedes')}
    for v in vv:
        s=str(v.get('subject')).split("/")
        if len(s)>=2 and s[1] in pages and s[0]!="document" and v['id'] not in sup: ver[s[1]].append(v)
    for p in pages:
        IO=InkOwners(obs[p],ver[p])
        for t,g in gl:
            if g.split("/")[1]!=p: continue
            bs=IO.box_strokes.get(g,[])
            ow=IO.of_box(g,marks_only=True)
            print(f"tile {t} {g}: cell strokes under box (ordinal,share)={[(o,round(s,2)) for o,s in bs]}")
            for o,w in ow.items(): print("     cell stroke",o,"owners",[(x.kind,x.source) for x in w],"page link",IO.link.get(("cell/"+"/".join(g.split('/')[1:5]),o)))
