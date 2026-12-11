"""2.422 scratch: crops of the print for each no-pickup piece: the end of system A on its staff, and the start of the next system on the part's staff.
Thin green box = the traced run (ours, a place to look). usage: crops.py PLATE SLICE NOPICK OUTDIR"""
import json, sys, os
sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a86748cbeba37aab0")
import cv2, numpy as np
from tools.omr.preprocessing import render_page
LIB = "/Users/seanjohnson/Desktop/ReEngrave/library/"
PDF = {"litolff": LIB + "editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf",
       "brahms": LIB + "editions/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf"}
plate, sl, npk, od = sys.argv[1:5]
os.makedirs(od, exist_ok=True)
res = json.load(open(sl))
obs = res["record"]["observations"]
po = {o["id"]: o for o in obs if o.get("quantity") == "page_arc"}
cells = {}
for o in obs:
    if o.get("quantity") == "cell_box" and isinstance(o.get("value"), list):
        p = o["subject"].split("/")
        cells.setdefault("staff/%s/%s/%s" % (p[1], p[2], p[3]), []).append(o["value"])
rows = json.load(open(npk))
cache = {}
def img(p):
    if p not in cache:
        cache.clear(); cache[p] = render_page(PDF[plate], p).rgb
    return cache[p]
for i, r in enumerate(rows):
    if r["gap_sp"] is not None and r["gap_sp"] > 4.0:
        continue
    cid = r["curve"].split("/", 1)[1]
    o = po.get(cid)
    d = (o or {}).get("detail") or {}
    e = d.get("core_ends") or d.get("ends")
    pa = int(r["head"].split("/")[1])
    im = img(pa)
    xs = [pt[0] for pt in e]; ys = [pt[1] for pt in e]
    sb = cells.get(r["run"]) or []
    y0 = min([b[1] for b in sb] + ys) - 60; y1 = max([b[3] for b in sb] + ys) + 60
    x1 = int(max(xs) + 120); x0 = int(x1 - 900)
    c = im[max(0, int(y0)):int(y1), max(0, x0):x1].copy()
    pts = d.get("points") or []
    if e:
        cv2.rectangle(c, (int(min(xs)) - max(0, x0), int(min(ys)) - 12 - max(0, int(y0))), (int(max(xs)) - max(0, x0), int(max(ys)) + 12 - max(0, int(y0))), (0, 160, 0), 1)
    tiles = [c]
    if r["next_run"]:
        pb = int(r["next_run"].split("/")[1])
        imb = img(pb)
        nb = cells.get(r["next_run"]) or []
        if nb:
            yy0 = min(b[1] for b in nb) - 60; yy1 = max(b[3] for b in nb) + 60
            xx0 = int(min(b[0] for b in nb)) - 40
            c2 = imb[max(0, int(yy0)):int(yy1), max(0, xx0):xx0 + 900].copy()
            tiles.append(c2)
    h = max(t.shape[0] for t in tiles)
    tiles = [np.pad(t, ((0, h - t.shape[0]), (0, 10), (0, 0)), constant_values=255) for t in tiles]
    out = np.concatenate(tiles, axis=1)
    name = "%s_%02d_%s_to_%s.png" % (plate, i, r["run"].replace("/", "-"), (r["next_run"] or "none").replace("/", "-"))
    cv2.imwrite(os.path.join(od, name), cv2.cvtColor(out, cv2.COLOR_RGB2BGR) if out.shape[2] == 3 else out)
    print(name, r["head"])
