"""Print a stage4f probe file compactly: python3 benchmarks/claim-order-2026-12/stage4f_show.py PROBE.json [staff ...]"""
import json
import sys

d = json.load(open(sys.argv[1]))
only = set(sys.argv[2:])
for k, s in d["staves"].items():
    if only and k not in only:
        continue
    print("=== staff", k, "flag", d["flag"])
    for a in s["areas"]:
        dd = a["detail"]
        print(" area", a["reader"], [round(v, 1) for v in a["value"]], {x: dd.get(x) for x in ("owner", "source", "standing", "slots", "cell", "unit", "how") if x in dd})
        for x in ("own_slots", "placed_slots", "system_count", "extra_pieces", "clef_edge", "clef_measured", "page_strokes", "refused_near", "held_by"):
            if x in dd:
                print("     ", x, dd[x])
    for v in s["verdicts"]:
        print(" verdict", v["subject"], v["outcome"], v["value"], v["decider"], v["reason"], v.get("supersedes"))
        if v.get("detail"):
            print("    detail", json.dumps(v["detail"], default=str)[:700])
    for x in s.get("abstentions", []):
        print(" abstention", x)
    print(" markers", len(s["markers"]), [m["value"] for m in s["markers"]][:6])
