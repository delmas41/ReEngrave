"""Notes with no glyph (rg None): which hosts, in BASE vs TAG. usage: nonerg.py PLATE"""
import json,sys,collections
pl=sys.argv[1]
R="/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/overnight-20261208-night/compare/rank/"
A=json.load(open(R+pl+".base-all.symbols.json"));B=json.load(open(R+pl+".tag-all.symbols.json"))
def f(X): return [h for h in X["hosts"] if h["rg"] is None]
a,b=f(A),f(B)
print(len(a),len(b))
ka=collections.Counter((h["kind"],h["type"],h["pitch"],h["part"],h["measure"],h["onset"]) for h in a)
kb=collections.Counter((h["kind"],h["type"],h["pitch"],h["part"],h["measure"],h["onset"]) for h in b)
for k in sorted(set(ka)|set(kb),key=str):
    if ka[k]!=kb[k]: print(k,"base",ka[k],"tag",kb[k])
print(json.dumps(a[0]))
