"""Per lost/gained note: the verdict transitions at its glyph (BASE=12-02 -> TAG=12-08).
usage: lostnotes.py PLATE(lit|br) SIDE(lost|gained)"""
import json,sys,collections,re
S="/private/tmp/claude-501/scr/"
pl,side=sys.argv[1:3]
plate={"lit":"litolff","br":"brahms"}[pl]
a=json.load(open(S+pl+"-base.slim.json")); b=json.load(open(S+pl+"-tag.slim.json"))
def idx(V):
    d=collections.defaultdict(dict)
    for v in V: d[v[0]][v[1]]=v
    return d
A=idx(a["verdicts"]); B=idx(b["verdicts"])
ch=[c for c in json.load(open(S+"changes.json"))[plate] if c["kind"]=="note" and c["side"]==side]
def by(v):
    m=re.search(r'"claim_final": \{[^}]*?"by": "([^"]+)"',v[6]); return m.group(1) if m else ""
def st(v): return "ABSENT" if v is None else v[2]+"/"+v[4]+("["+by(v)+"]" if by(v) else "")
out=[];sigc=collections.Counter()
for c in ch:
    g=c["rg"]; qa=A.get(g,{}); qb=B.get(g,{})
    tr=[]
    for q in sorted(set(qa)|set(qb)):
        va,vb=qa.get(q),qb.get(q)
        if st(va)!=st(vb): tr.append("%s: %s -> %s"%(q,st(va),st(vb)))
        elif va and vb and va[3]!=vb[3] and q in("duration","pitch","stem_direction"): tr.append("%s VALUE %s -> %s"%(q,va[3][:30],vb[3][:30]))
    c["trans"]=tr
    out.append(c)
    sigc[tuple(tr)]+=1
json.dump(out,open(S+"lostnotes-%s-%s.json"%(pl,side),"w"),indent=1)
for k,n in sigc.most_common(): print(n,"|"," ; ".join(k)[:420])
