"""Print the BASE/TAG verdict rows (reason + detail) for given glyph subjects at given quantities.
usage: detail.py PLATE(lit|br) QUANTITY GLYPH [GLYPH...]"""
import json,sys
S="/private/tmp/claude-501/scr/"
pl,q=sys.argv[1:3]
a=json.load(open(S+pl+"-base.slim.json"))["verdicts"]; b=json.load(open(S+pl+"-tag.slim.json"))["verdicts"]
want=set(sys.argv[3:])
for name,V in(("BASE",a),("TAG",b)):
    for v in V:
        if v[0] in want and v[1]==q: print(name,v[0],v[2],v[4],v[5],v[6][:600])
