"""2.493: tracks in the arrival window of a line start. usage: window_2493.py plate page system [staff]
Reads starts-<plate>.json (starts_2493.py) and r2493/<plate>-p<page>.json (replay_2493.py). For each staff at the line start prints every judged track
(verdict, size in staff spaces, where) whose box lies in [hdr_x - 0.5 sp, first head right + 0.5 sp] x [staff top - 3.5 sp, bottom + 3.5 sp].
"""
import json, sys
R = "/private/tmp/claude-501/s/939606582134/scratchpad/r2493"
plate, page, system = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
only = int(sys.argv[4]) if len(sys.argv) > 4 else None
starts = [r for r in json.load(open(__import__("os").environ.get("STARTS", "starts-%s.json" % plate))) if r["page"] == page and r["system"] == system]
d = json.load(open("%s/%s-p%d.json" % (R, plate, page)))
sp = d["sp"]
log = d["log"]
for r in starts:
    if only is not None and r["staff"] != only:
        continue
    head = r.get("head"); hx = r.get("hdr_x")
    if not head or not hx:
        print("t%d: no head / header" % r["staff"]); continue
    spr = r["sp"]
    x0, x1 = hx - 0.5 * spr, head[2] + 0.5 * spr
    y0, y1 = r["lines"][0] - 2.5 * spr, r["lines"][-1] + 2.5 * spr
    print("t%d hdr=%.0f head=[%.0f..%.0f] window %.1f sp wide" % (r["staff"], hx, head[0], head[2], (x1 - x0) / spr))
    # hugs follow their judge entry
    last_judge = None
    for e in log:
        if e["ev"] == "judge":
            last_judge = e
            if e["x1"] < x0 or e["x0"] > x1 or e["y1"] < y0 or e["y0"] > y1:
                continue
            w = (e["x1"] - e["x0"]) / spr
            if w < 0.4:
                continue
            e["_seen"] = True
            print("   track x %.0f-%.0f (%.1f sp) y %.0f-%.0f  verdict=%s" % (e["x0"], e["x1"], w, e["y0"], e["y1"], e["v"]))
        elif e["ev"] == "hug" and last_judge is not None and last_judge.get("_seen") and last_judge["v"] == "arc":
            if abs(e["x0"] - last_judge["x0"]) < 3 and abs(e["x1"] - last_judge["x1"]) < 3:
                print("      -> claimed/hug: %s" % e["r"]) if e["r"] else None
    for rr in d["runs"]:
        b = rr["box"]
        if b[2] < x0 or b[0] > x1 or b[3] < y0 or b[1] > y1:
            continue
        print("   RUN x %.0f-%.0f y %.0f-%.0f width %.1f sp" % (b[0], b[2], b[1], b[3], rr["width_sp"]))
