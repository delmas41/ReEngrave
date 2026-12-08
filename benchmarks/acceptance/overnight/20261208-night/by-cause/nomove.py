"""For lost notes with no verdict transition at their glyph: show the BASE and TAG export hosts with the same rg.
usage: nomove.py PLATE(lit|br)"""
import json,sys
S="/private/tmp/claude-501/scr/"
pl=sys.argv[1]; plate={"lit":"litolff","br":"brahms"}[pl]
L=json.load(open(S+"lostnotes-%s-lost.json"%pl))
R="/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/overnight-20261208-night/compare/rank/"
A=json.load(open(R+plate+".base-all.symbols.json"));B=json.load(open(R+plate+".tag-all.symbols.json"))
def s(h): return {k:h[k] for k in ("kind","rg","type","pitch","blue","cx","cy","part","measure","chord","voice","onset") if k in h}
for c in L:
    if c["trans"]: continue
    g=c["rg"]
    if g is None:
        a=[h for h in A["hosts"] if h["rg"] is None and h["page"]==c["page"] and abs(h["cx"]-c["cx"])<1 and abs(h["cy"]-c["cy"])<1]
        b=[h for h in B["hosts"] if h["rg"] is None and h["page"]==c["page"] and abs(h["cx"]-c["cx"])<30 and abs(h["cy"]-c["cy"])<30]
        print("NONE page",c["page"],[s(h) for h in a][:1],"TAGnear",[s(h) for h in b][:2]);continue
    a=[s(h) for h in A["hosts"] if h["rg"]==g]; b=[s(h) for h in B["hosts"] if h["rg"]==g]
    print(g,"BASE",a,"\n    TAG",b)
