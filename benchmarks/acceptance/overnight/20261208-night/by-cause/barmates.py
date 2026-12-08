"""For lost/gained notes with no own verdict transition (and for MOVEs): the verdict transitions of the OTHER glyphs in the same bar
(glyph/page/system/staff/cell). usage: barmates.py PLATE [CLS,...]"""
import json, sys, re, collections
S = "/private/tmp/claude-501/scr/"
pl = sys.argv[1]; classes = (sys.argv[2] if len(sys.argv) > 2 else "GONE,MOVE").split(",")
rows = json.load(open(S + "classified-%s.json" % pl))
V = {n: json.load(open(S + "%s-%s.slim.json" % (pl, n)))["verdicts"] for n in ("base", "tag")}
def by(v):
    m = re.search(r'"claim_final": \{[^}]*?"by": "([^"]+)"', v[6]); return m.group(1) if m else ""
def st(v): return "ABSENT" if v is None else v[2] + "/" + v[4] + ("[" + by(v) + "]" if by(v) else "")
idx = {n: collections.defaultdict(dict) for n in V}
bar = collections.defaultdict(set)
for n in V:
    for v in V[n]:
        idx[n][v[0]][v[1]] = v
        m = re.match(r"glyph/(\d+/\d+/\d+/\d+)/", v[0])
        if m: bar[m.group(1)].add(v[0])
def bk(g): return re.match(r"glyph/(\d+/\d+/\d+/\d+)/", g).group(1)
VAL = {"duration", "pitch"}
out = {}
for r in rows:
    if r["cls"] not in classes or not r["rg"]: continue
    k = bk(r["rg"]); tr = []
    for g in sorted(bar[k]):
        for q in sorted(set(idx["base"][g]) | set(idx["tag"][g])):
            a, b = idx["base"][g].get(q), idx["tag"][g].get(q)
            if st(a) != st(b) or (q in VAL and a and b and a[3] != b[3]):
                if q in ("stem_value", "head_stem", "stem_direction", "dot_role", "notehead_position"): continue
                tr.append("%s %s:%s>%s" % (g.replace("glyph/", "").split("/", 4)[-1] if False else g[len("glyph/"):], q, st(a).replace("decided/", "d/").replace("abstained/", "a/"), st(b).replace("decided/", "d/").replace("abstained/", "a/")))
    r["barmates"] = tr
    print(r["side"], r["cls"], r["rg"], r["value"], "|", "; ".join(tr)[:520])
json.dump(rows, open(S + "classified-%s.json" % pl, "w"), indent=1)
