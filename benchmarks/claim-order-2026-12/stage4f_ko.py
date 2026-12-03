"""Print the key object's own detail per staff of a stage4f probe file: python3 stage4f_ko.py PROBE.json staff"""
import json
import sys

d = json.load(open(sys.argv[1]))
for k in sys.argv[2:]:
    s = d["staves"][k]
    for a in s["areas"]:
        dd = a["detail"]
        if a["reader"] == "cv_key_object" and dd.get("unit") == "area":
            print("== staff", k, a["value"], dd.get("standing"), dd.get("part"))
            for x, v in dd.items():
                if x in ("read_pieces", "pieces"):
                    for p in v:
                        print("    piece", {q: (round(w, 2) if isinstance(w, float) else w) for q, w in p.items()})
                elif x == "key_object":
                    for y, w in v.items():
                        if y == "read_pieces":
                            for p in w:
                                print("    read_piece", json.dumps({q: (round(r, 2) if isinstance(r, float) else r) for q, r in p.items()}))
                        else:
                            print("    ko.%s = %s" % (y, json.dumps(w)))
                else:
                    print("   ", x, "=", v)
