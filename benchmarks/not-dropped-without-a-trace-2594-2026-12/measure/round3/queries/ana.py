"""2.594 r3 analysis: per arc END, the ink geometry against its note(s). ana.py PLATE PAGES OUT.json"""
import json, sys, statistics, collections, math
S = "/private/tmp/claude-501/s/939606582134/scratchpad/l2594"
PL, PAGES, OUT = sys.argv[1], [int(x) for x in sys.argv[2].split(",")], sys.argv[3]
P = json.load(open("%s/r3/probe_%s.json" % (S, PL)))
truth = collections.defaultdict(list)
for pg in PAGES:
    for i in json.load(open("%s/r2/score_on2_%s_%d.json" % (S, PL, pg)))["items"]:
        if i["kind"] in ("tie", "slur") and "extra" not in i["sub"]:
            truth[(i["page"], i["system"], i["staff"], i["cell"])].append(i)
def page_of(call):
    for h in call["heads"]:
        return int(h["key"].split("/")[1])
calls = collections.defaultdict(list)
for c in P["calls"]:
    calls[(page_of(c), c["ord"])].append(c)
# page units from clean heads (usable, not tips) seen by the binder
unit = {}
for pg in PAGES:
    ws = [h["w"] for c in P["calls"] if page_of(c) == pg for h in c["heads"] if not h["tip"] and h["usable"]]
    sps = [c["sp"] for c in P["calls"] if page_of(c) == pg]
    unit[pg] = (statistics.median(ws), statistics.median(sps))
def hx(h): return (h["ink"][0], h["ink"][1]) if h.get("ink") else (h["cx"], h["cy"])
def gap_head(h, x, y):
    cx, cy = hx(h); dx = max(0, abs(cx - x) - h["w"] / 2); dy = max(0, abs(cy - y) - h["h"] / 2)
    return math.hypot(dx, dy)
def seg(px, py, x, y0, y1):
    lo, hi = min(y0, y1), max(y0, y1); dy = 0 if lo <= py <= hi else min(abs(py - lo), abs(py - hi)); return math.hypot(px - x, dy)
def note_measure(call, key, side):
    heads = {h["key"]: h for h in call["heads"] if not h["tip"]}
    h = heads.get(key)
    if h is None: return None
    pg = int(key.split("/")[1]); W, sp = unit[pg]
    ex, ey = call["ends"][side]
    tip = next((t for t in call["heads"] if t["tip"] and t["key"] == key), None)
    cx, cy = hx(h)
    g_head = gap_head(h, ex, ey)
    g_stem = seg(ex, ey, tip["cx"], cy, tip["cy"]) if tip else None
    # side: the end on the stem side = vertically on the stem's side of the head
    stem_dir = (tip["cy"] - cy) if tip else None
    on_stem_side = (stem_dir is not None and (ey - cy) * stem_dir > 0)
    # tangent of the last stretch (ink), pointing outward from the arc
    tr = call["trace_l"] if side == "left" else call["trace_r"]
    pts = tr[:5] if side == "left" else tr[-5:]
    aim = None
    if len(pts) >= 3:
        (x0, y0), (x1, y1) = (pts[-1], pts[0]) if side == "left" else (pts[0], pts[-1])
        vx, vy = x1 - x0, y1 - y0; n = math.hypot(vx, vy) or 1
        # closest approach of the ray from the end onward (up to 3 spaces) to the note's ink (head extent or stem)
        best = 1e9
        for k in range(0, 31):
            t = k * 0.1 * sp; px, py = ex + vx / n * t, ey + vy / n * t
            best = min(best, gap_head(h, px, py), seg(px, py, tip["cx"], cy, tip["cy"]) if tip else 1e9)
        aim = best / sp
    return dict(key=key, gap_head_sp=round(g_head / sp, 2), gap_stem_sp=(round(g_stem / sp, 2) if g_stem is not None else None),
                gap_sp=round(min(g_head, g_stem if g_stem is not None else 1e9) / sp, 2), across_hw=round((ex - cx) / W, 2), along_sp=round((ey - cy) / sp, 2),
                stem_side=on_stem_side, has_stem=tip is not None, aim_sp=(round(aim, 2) if aim is not None else None), head_src="ink" if h.get("ink") else "box")
last = {}
for r in P["runs"]:
    last[(r["page"], r.get("row"), r.get("ordinal"), str(r.get("piece")), str(r.get("x_range")))] = r
out = []
for r in last.values():
    pg = int(r["page"].split("/")[1])
    if pg not in PAGES: continue
    cs = calls.get((pg, r.get("ordinal")), [])
    if not cs: continue
    call = next((c for c in cs if c["b"].get("left") == r.get("left") and c["b"].get("right") == r.get("right")), cs[0])
    rec = dict(page=pg, row=r.get("row"), status=r.get("status"), why=r.get("why"), kind=r.get("kind"), wit=bool(r.get("witnesses")), ends={})
    judged = None
    if r.get("status") == "written" and r.get("start"):
        p = [int(x) for x in r["start"].split("/")[1:5]]
        its = [i for i in truth.get(tuple(p), []) if i["kind"] == r.get("kind")]
        judged = ("right" if its and all(i["verdict"] == "right" for i in its) else "wrong" if its else "no_truth_arc")
    rec["judged"] = judged
    for side in ("left", "right"):
        e = r.get(side) or {}
        if e.get("head"):
            rec["ends"][side] = dict(state="bound", notes=[note_measure(call, e["head"], side)])
        elif e.get("unbound"):
            cands = []
            stack = list(e.get("candidates") or [])
            while stack:
                c = stack.pop(0)
                if isinstance(c, list): stack[0:0] = c
                elif isinstance(c, str) and c.startswith("glyph/") and c not in cands: cands.append(c)
            rec["ends"][side] = dict(state=e["unbound"], notes=[m for m in (note_measure(call, k, side) for k in cands) if m])
        elif e.get("edge"):
            rec["ends"][side] = dict(state="edge", notes=[])
    out.append(rec)
json.dump(dict(unit=unit, runs=out), open(OUT, "w"))
print(PL, "units (head width px, space px)", unit, "runs", len(out), collections.Counter((x["status"], x["judged"]) for x in out))
