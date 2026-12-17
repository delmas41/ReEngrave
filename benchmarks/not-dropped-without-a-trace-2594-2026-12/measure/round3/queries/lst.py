import json, sys
S = "/private/tmp/claude-501/s/939606582134/scratchpad/l2594/r3"
states = sys.argv[1].split(",")
for pl in ("litolff", "brahms"):
    A = json.load(open("%s/ana_%s.json" % (S, pl)))
    for r in A["runs"]:
        for side, e in r["ends"].items():
            if e["state"] in states:
                other = r["ends"].get("right" if side == "left" else "left", {})
                on = (other.get("notes") or [{}])[0].get("key") if other.get("state") == "bound" else other.get("state")
                for i, n in enumerate(e["notes"]):
                    print("%-7s %-26s %-5s %-24s n%d %-20s ss=%-5s gh=%5.2f gs=%5s ac=%5.2f al=%5.2f aim=%5s | other=%s wit=%s kind=%s" % (
                        pl, r["row"], side, e["state"][:24], i, n["key"], n["stem_side"], n["gap_head_sp"], n["gap_stem_sp"], n["across_hw"], n["along_sp"], n["aim_sp"], on, r["wit"], r["kind"]))
