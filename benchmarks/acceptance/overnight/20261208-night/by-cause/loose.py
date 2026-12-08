"""Loose (unanchored) notes lost/gained between BASE and TAG. usage: loose.py PLATE"""
import json,sys,collections
pl=sys.argv[1]
R="/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/overnight-20261208-night/compare/rank/"
A=json.load(open(R+pl+".base-all.symbols.json"));B=json.load(open(R+pl+".tag-all.symbols.json"))
k=lambda d:(d["kind"],d["value"],d["part"],d["measure"])
ca=collections.Counter(k(d) for d in A["loose"]); cb=collections.Counter(k(d) for d in B["loose"])
for x in sorted(set(ca)|set(cb),key=str):
    if ca[x]!=cb[x] and x[0] in("note","rest"): print(x,"base",ca[x],"tag",cb[x])
ex=[d for d in A["loose"] if d["kind"]=="note"][:2]
print(json.dumps(ex)[:600])
