"""2.372 r3: every verdict on given glyph keys, off vs on, from r3_work page verdicts. python3 r3_verdicts.py PAGE glyph..."""
import json
import sys

page, gl = sys.argv[1], set(sys.argv[2:])
for a in ("off", "on"):
    v = json.load(open("out/print/size-rules-2372/r3_work/p%s.%s.verdicts.json" % (page, a)))
    print("=====", a)
    for x in v:
        if x.get("subject") in gl:
            y = {k: x[k] for k in ("subject", "quantity", "outcome", "value", "decider", "reason") if k in x}
            print(json.dumps(y, default=str)[:260])
