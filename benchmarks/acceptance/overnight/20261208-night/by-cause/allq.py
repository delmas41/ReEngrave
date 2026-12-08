"""All verdict rows (quantity, outcome, reason, value) for glyphs in BASE and TAG. usage: allq.py PLATE GLYPH..."""
import json, sys
S = "/private/tmp/claude-501/scr/"
pl = sys.argv[1]; want = set(sys.argv[2:])
for name in ("base", "tag"):
    for v in json.load(open(S + "%s-%s.slim.json" % (pl, name)))["verdicts"]:
        if v[0] in want: print(name.upper(), v[0].replace("glyph/", ""), v[1], v[2], v[4], v[3][:90])
