"""Classify every lost/gained NOTE of the 12-08 vs 12-02 export by what happened at its glyph.
usage: classify.py PLATE(lit|br)  -> /private/tmp/claude-501/scr/classified-PLATE.json + a summary.
Classes:  MOVE     same glyph, same pitch and value written in both files; only its onset/voice moved (an earlier mark in the bar changed)
          COPY     no glyph: the second part of a shared staff (Litolff P12 mirrors P11)
          REPLACED the glyph is written in the TAG as another kind of mark (a rest)
          GONE     the glyph is not written in the TAG at all
The 'why' is the tag-side verdict that moved at that glyph (reason words), see SWITCH in switch.py."""
import json,sys,collections,re
S="/private/tmp/claude-501/scr/"
pl=sys.argv[1]; plate={"lit":"litolff","br":"brahms"}[pl]
R="/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/overnight-20261208-night/compare/rank/"
A=json.load(open(R+plate+".base-all.symbols.json")); B=json.load(open(R+plate+".tag-all.symbols.json"))
va=json.load(open(S+pl+"-base.slim.json"))["verdicts"]; vb=json.load(open(S+pl+"-tag.slim.json"))["verdicts"]
def idx(V):
    d=collections.defaultdict(dict)
    for v in V: d[v[0]][v[1]]=v
    return d
VA,VB=idx(va),idx(vb)
def by(v):
    m=re.search(r'"claim_final": \{[^}]*?"by": "([^"]+)"',v[6]) if v else None
    return m.group(1) if m else ""
def st(v): return "ABSENT" if v is None else v[2]+"/"+v[4]+("["+by(v)+"]" if by(v) else "")
ha=collections.defaultdict(list); hb=collections.defaultdict(list)
for h in A["hosts"]: ha[h["rg"]].append(h)
for h in B["hosts"]: hb[h["rg"]].append(h)
ch=json.load(open(S+"changes.json"))[plate]
out=[]
for c in ch:
    if c["kind"]!="note" or c["side"] not in("lost","gained"): continue
    g=c["rg"]; side=c["side"]
    src,oth=(ha,hb) if side=="lost" else (hb,ha)
    r=dict(plate=plate,side=side,rg=g,page=c["page"],box=c["box"],value=c["value"])
    if g is None: r["cls"]="COPY"; r["trans"]=[]; out.append(r); continue
    mine=[h for h in src[g] if h["kind"]=="note" and "%s %s"%(h["type"],h["pitch"])==c["value"] or h["kind"]=="note" and h["type"]==c["value"]]
    other=oth.get(g,[])
    r["other_kinds"]=sorted(set((h["kind"],h["type"],h["pitch"],h["onset"],h["voice"]) for h in other))
    r["mine"]=sorted(set((h["kind"],h["type"],h["pitch"],h["onset"],h["voice"],h["measure"],h["part"]) for h in src[g] if h["kind"]=="note"))
    same=[h for h in other if h["kind"]=="note"]
    if same: r["cls"]="MOVE"
    elif other: r["cls"]="REPLACED"
    else: r["cls"]="GONE"
    tr=[]
    for q in sorted(set(VA.get(g,{}))|set(VB.get(g,{}))):
        x,y=VA.get(g,{}).get(q),VB.get(g,{}).get(q)
        if st(x)!=st(y): tr.append([q,st(x),st(y)])
    r["trans"]=tr
    out.append(r)
json.dump(out,open(S+"classified-%s.json"%pl,"w"),indent=1)
cnt=collections.Counter((r["side"],r["cls"]) for r in out)
print(plate,dict(cnt))
