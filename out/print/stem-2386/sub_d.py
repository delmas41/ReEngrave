"""2.386: what the free uprights of cause D (refused by the search) look like. python3 out/print/stem-2386/sub_d.py STEP0_DIR"""
import collections
import glob
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import sort0  # noqa: E402
import sort_all  # noqa: E402

c = collections.Counter()
for f in sorted(glob.glob(sys.argv[1] + "/*-p*.json")):
    if f.endswith(".all.json"):
        continue
    for x in json.load(open(f)):
        x["plate"] = pathlib.Path(f).name.split("-")[0]
        if not sort_all.note_like(x) or not sort0.cause(x).startswith("D_"):
            continue
        ink = [e for e in (x["page"] or {}).get("ink") or () if e["kind"] == "vertical" and e["len"] >= 2.0]
        why = x["cell"]["why"] or ("stemless" if x["cell"]["stemless"] else "")
        sd = x["cell"]["side"]
        if sd == "up" and ink and all(e["up_past"] < 0.75 and e["down_past"] >= 1.0 for e in ink):
            k = "verdict up, the ink hangs down"
        elif sd == "down" and ink and all(e["down_past"] < 0.75 and e["up_past"] >= 1.0 for e in ink):
            k = "verdict down, the ink rises"
        elif any(e["len"] > 9.0 for e in ink):
            k = "longer than one stem (>9 sp)"
        elif any(min(e["up_past"], e["down_past"]) > 0.75 for e in ink):
            k = "runs past the head both ways"
        else:
            k = "other"
        c[(k, why)] += 1
        print(x["plate"], x["glyph"], x["written"] and x["written"][0].get("type"), x["fate"], why, k,
              [(e["len"], e["up_past"], e["down_past"]) for e in ink])
print(dict(c))
